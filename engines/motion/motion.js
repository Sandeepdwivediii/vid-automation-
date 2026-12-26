// Media Studio motion engine — deterministic Canvas2D renderer for motion-graphics / illustrated / diagram / map videos.
// Same contract as the blocky engine: window.ENGINE = { info(), events(), frame(i), frameAt(t), sheet(times, cols, tw), capabilities() }
import { clamp, lerp, E, rng, hashStr, css, parseMarkup, plain } from './util.js';
import { LAYERS, LAYER_NAMES, SKY } from './layers.js';
import { SIL_NAMES, PART_NAMES } from './shapes.js';
import { loadWorld, countryNames } from './geo.js';
import { LOOKS, defaultCam, micro, atmosphere, grade } from './looks.js';

const Q = new URLSearchParams(location.search);
const PROJECT = (Q.get('project') || '/project/').replace(/\/?$/, '/');
const warnings = []; const warn = (m) => { if (!warnings.includes(m)) warnings.push(m); };
async function getJSON(url, optional) { const r = await fetch(url); if (!r.ok) { if (optional) return null; throw new Error('Cannot load ' + url); } return r.json(); }

const story = await getJSON(PROJECT + 'story.json');
const timingFile = await getJSON(PROJECT + 'build/timing.json', true);
const FPS = Number(Q.get('fps') || story.fps || 30);
const SCALE = Number(Q.get('scale') || 1);
const BW = story.width || 1080, BH = story.height || 1920;
const W = Math.round(BW * SCALE), H = Math.round(BH * SCALE);
const U = Math.min(W, H) / 1080;
const JPEG_Q = Number(Q.get('q') || .92);
const LOOK = LOOKS[story.look] ? story.look : null;   // category identity (looks.js); null = legacy plain look
const theme = { ink: '#f5f1e8', accent: '#ffb400', accent2: '#45b7ff', grain: .05, vignette: .35, serif: false, transition: 'fade', ...(LOOK ? { grain: LOOKS[LOOK].grain, vignette: LOOKS[LOOK].vignette } : {}), ...(story.theme || {}) };
const F = { head: theme.serif ? "'Serif Black', 'Nirmala UI', serif" : "'BS Black', 'Nirmala UI', sans-serif", body: "'BS Bold', 'Nirmala UI', sans-serif", serif: "'Serif Black', 'Nirmala UI', serif" };   // Nirmala UI: Devanagari (Hindi) glyphs

// ---------------------------------------------------------------- timeline
const SCENES = []; { let t = 0; for (const [i, s] of (story.scenes || []).entries()) { const start = s.start ?? t, end = s.end ?? (start + (s.dur ?? 3)); if (end <= start) warn(`scene ${s.id || i}: end <= start`); if (start > t + 1e-3 && i) warn(`scene ${s.id || i}: gap ${(start - t).toFixed(2)}s before it`); SCENES.push({ ...s, i, id: s.id || `s${i + 1}`, start, end, seed: hashStr(s.id || `s${i}`) }); t = end; } }
if (!SCENES.length) throw new Error('story.json has no scenes');
const DURATION = story.duration ?? SCENES[SCENES.length - 1].end;
const FRAMES = Math.ceil(DURATION * FPS - 1e-6);
for (const s of SCENES) for (const L of s.layers || []) if (!LAYERS[L.type]) warn(`scene ${s.id}: unknown layer type "${L.type}"`);

// captions: story.captions.words || timing.words
const CAP = { enabled: story.captions?.enabled ?? false, y: .7, size: 74, maxWords: 4, ...(story.captions || {}) };
const WORDS = (CAP.words || timingFile?.words || []).map(w => ({ w: w.w ?? w.word, start: +w.start, end: +w.end })).filter(w => w.w && isFinite(w.start));
const CHUNKS = []; { let cur = []; for (const [i, w] of WORDS.entries()) { cur.push(w); const nx = WORDS[i + 1]; if (cur.length >= CAP.maxWords || /[.!?,;:…]$/.test(w.w) || !nx || nx.start - w.end > .35) { CHUNKS.push({ words: cur, start: cur[0].start, end: cur[cur.length - 1].end }); cur = []; } } }
if (CAP.enabled && !WORDS.length) warn('captions enabled but no word timings (build/timing.json words) — captions skipped');

// images
const IMAGES = {}; for (const s of SCENES) for (const L of s.layers || []) if (L.type === 'image' && L.src && !IMAGES[L.src]) { const img = new Image(); img.src = PROJECT + L.src; await img.decode().catch(() => warn(`image failed to load: ${L.src}`)); IMAGES[L.src] = img; }
if (SCENES.some(s => (s.layers || []).some(L => L.type === 'map'))) await loadWorld();

// ---------------------------------------------------------------- canvases
const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return [c, c.getContext('2d')]; };
const [out, ctx] = mk(); const [bufA, cA] = mk(); const [bufB, cB] = mk();
const GRAIN = Array.from({ length: 4 }, (_, k) => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const id = g.createImageData(256, 256); const r = rng(9000 + k); for (let i = 0; i < id.data.length; i += 4) { const v = r() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); return ctx.createPattern(c, 'repeat'); });

// ---------------------------------------------------------------- scene rendering
function camAt(s, lt) {
  const dur = s.end - s.start; const cam = s.camera || (LOOK ? defaultCam(LOOK, s.i, dur) : {}); const e = (E[cam.ease] || E.ioQ)(clamp(lt / dur));
  const z = cam.zoom ? lerp(cam.zoom[0], cam.zoom[1], e) : 1 + .05 * e; const pan = cam.pan ? [lerp(cam.pan[0][0], cam.pan[1][0], e), lerp(cam.pan[0][1], cam.pan[1][1], e)] : [0, 0];
  const sh = cam.shake ? cam.shake * Math.exp(-lt * 3) : 0; const m = LOOK && story.micro !== false ? micro(LOOK, s.start + lt, s.seed % 97) : [0, 0];
  return { z, px: pan[0] + m[0] + Math.sin(lt * 53) * sh, py: pan[1] + m[1] + Math.cos(lt * 47) * sh };
}
const DEFAULT_DEPTH = { sky: .1, particles: .6, terrain: 0, sea: .3, label: 0, shade: 0 };
function renderScene(c, s, t) {
  const lt = t - s.start, sdur = s.end - s.start, cam = camAt(s, lt);
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  for (const [li, L] of (s.layers || []).entries()) {
    const fn = LAYERS[L.type]; if (!fn) continue;
    const llt = lt - (L.at ?? 0); const end = L.dur ?? (sdur - (L.at ?? 0)); if (llt < 0 || llt > end + 1e-6) continue;
    const k = clamp(llt / (L.inDur ?? .45)), ko = L.out === false ? 1 : clamp((end - llt) / (L.outDur ?? .3) + (L.type === 'sky' || L.type === 'terrain' || L.type === 'map' || L.type === 'sea' ? 1 : 0));
    const d = L.hud ? 0 : (L.depth ?? DEFAULT_DEPTH[L.type] ?? 1); const zd = 1 + (cam.z - 1) * d;
    c.save(); c.translate(W / 2, H / 2); c.scale(zd, zd); c.translate(-W / 2 + cam.px * U * d, -H / 2 + cam.py * U * d); c.globalAlpha = L.alpha ?? 1;
    fn(c, L, { lt: llt, sdur, k: L.in === 'none' ? 1 : E.outC(k), ko, t, W, H, U, F, warn, theme, seed: s.seed + li * 131, images: IMAGES, camX: cam.px * U });
    c.restore();
  }
  if (LOOK && story.atmosphere !== false && s.atmosphere !== false) { c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; atmosphere(c, LOOK, { t, W, H, U, seed: s.seed, par: [cam.px * U, cam.py * U], sky: (s.layers || []).find(l => l.type === 'sky')?.preset || (s.layers || []).find(l => l.type === 'map')?.style || '' }); }
}
function drawCaptions(t) {
  if (!CAP.enabled || !CHUNKS.length) return;
  const ch = CHUNKS.find(c => t >= c.start - .05 && t < c.end + .25) || null; if (!ch) return;
  const size = CAP.size * U; ctx.font = `900 ${size}px ${F.head}`; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const space = size * .38, maxW = W * (CAP.maxW ?? .82); const ws = ch.words.map(w => ({ ...w, txt: CAP.upper ? w.w.toUpperCase() : w.w, width: 0 })); ws.forEach(w => w.width = ctx.measureText(w.txt).width);
  const lines = [[]]; let lw = 0; for (const w of ws) { if (lines[lines.length - 1].length && lw + space + w.width > maxW) { lines.push([]); lw = 0; } lines[lines.length - 1].push(w); lw += w.width + space; }
  const pop = E.outBack(clamp((t - ch.start + .05) / .18)); let y = CAP.y * H - (lines.length - 1) * size * .6;
  for (const ln of lines) {
    const tw = ln.reduce((a, w) => a + w.width, 0) + space * (ln.length - 1); let x = W / 2 - tw / 2;
    for (const w of ln) {
      const on = t >= w.start && t < w.end + .02; const sc = (.85 + .15 * pop) * (on ? 1.04 : 1);
      ctx.save(); ctx.translate(x + w.width / 2, y); ctx.scale(sc, sc); ctx.lineWidth = size * .2; ctx.strokeStyle = 'rgba(0,0,0,.9)'; ctx.strokeText(w.txt, -w.width / 2, 0);
      ctx.fillStyle = on ? (CAP.highlight || theme.accent) : (CAP.color || '#ffffff'); ctx.fillText(w.txt, -w.width / 2, 0); ctx.restore(); x += w.width + space;
    }
    y += size * 1.2;
  }
}
function drawHUD(t, s) {
  if (story.brand) { const b = story.brand, size = (b.size || 30) * U; ctx.font = `900 ${size}px ${F.head}`; const w = ctx.measureText(b.text).width + size * 1.2; const x = W * (b.x ?? .06), y = H * (b.y ?? .05); ctx.fillStyle = css(b.bg || '#000', .55); ctx.beginPath(); ctx.roundRect(x, y - size * .75, w, size * 1.5, size * .75); ctx.fill(); ctx.fillStyle = b.color || theme.accent; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(b.text, x + size * .6, y + size * .04); }
  if (s.source) { const size = 24 * U; ctx.font = `800 ${size}px ${F.body}`; ctx.fillStyle = 'rgba(255,255,255,.78)'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 6 * U; ctx.fillText(s.source, W * .06, H * (story.brand ? .05 : .03) + 52 * U, W * .8); ctx.shadowBlur = 0; }
  if (story.progress) { ctx.fillStyle = 'rgba(255,255,255,.18)'; ctx.fillRect(0, H - 8 * U, W, 8 * U); ctx.fillStyle = theme.accent; ctx.fillRect(0, H - 8 * U, W * t / DURATION, 8 * U); }
}
function post(i) {
  if (theme.vignette) { const g = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * .35, W / 2, H / 2, Math.max(W, H) * .75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${theme.vignette})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
  if (theme.grain) { ctx.save(); ctx.globalAlpha = theme.grain; ctx.globalCompositeOperation = 'overlay'; ctx.fillStyle = GRAIN[i % 4]; ctx.fillRect(0, 0, W, H); ctx.restore(); }
}
const sceneAt = t => SCENES.find(s => t >= s.start && t < s.end) || SCENES[SCENES.length - 1];
function render(i) {
  const t = Math.min(i / FPS, DURATION - 1e-4); const s = sceneAt(t); const prev = SCENES[s.i - 1];
  const tr = s.transition || theme.transition, td = s.transitionDur ?? .4, k = prev ? clamp((t - s.start) / td) : 1;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  renderScene(cB, s, t);
  if (k < 1 && tr !== 'cut') {
    renderScene(cA, prev, Math.min(t, prev.end + td));
    const e = E.ioQ(k);
    if (tr === 'wipe') { ctx.drawImage(bufA, 0, 0); ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W * e, H); ctx.clip(); ctx.drawImage(bufB, 0, 0); ctx.restore(); ctx.fillStyle = theme.accent; ctx.fillRect(W * e - 6 * U, 0, 12 * U, H); }
    else if (tr === 'zoom') { ctx.save(); ctx.globalAlpha = 1 - e; ctx.translate(W / 2, H / 2); ctx.scale(1 + e * .35, 1 + e * .35); ctx.drawImage(bufA, -W / 2, -H / 2); ctx.restore(); ctx.save(); ctx.globalAlpha = e; ctx.translate(W / 2, H / 2); ctx.scale(1.15 - .15 * e, 1.15 - .15 * e); ctx.drawImage(bufB, -W / 2, -H / 2); ctx.restore(); }
    else if (tr === 'flash') { ctx.drawImage(k < .5 ? bufA : bufB, 0, 0); ctx.fillStyle = `rgba(255,255,255,${1 - Math.abs(k - .5) * 2})`; ctx.fillRect(0, 0, W, H); }
    else { ctx.drawImage(bufA, 0, 0); ctx.globalAlpha = e; ctx.drawImage(bufB, 0, 0); ctx.globalAlpha = 1; }
  } else ctx.drawImage(bufB, 0, 0);
  if (LOOK && story.grade !== false) grade(ctx, LOOK, W, H);
  if (story.fadeIn !== false && t < .35) { ctx.fillStyle = `rgba(0,0,0,${1 - t / .35})`; ctx.fillRect(0, 0, W, H); }
  if (story.fadeOut !== false && DURATION - t < .5) { ctx.fillStyle = `rgba(0,0,0,${1 - (DURATION - t) / .5})`; ctx.fillRect(0, 0, W, H); }
  post(i); drawHUD(t, s); drawCaptions(t);
}
const frame = (i) => { render(i); return out.toDataURL('image/jpeg', JPEG_Q); };

function events() {
  const ev = []; const add = (t, sfx, gain = 1, why = '') => ev.push({ t: +t.toFixed(3), sfx, gain, why });
  for (const s of SCENES) {
    for (const e of s.sfx || []) add(s.start + (e.at || 0), e.name, e.gain ?? 1, 'scene');
    const tr = s.transition || theme.transition; if (s.i && (tr === 'wipe' || tr === 'zoom') && theme.autoSfx !== false) add(s.start, 'whoosh', .35, 'transition'); if (s.i && tr === 'flash' && theme.autoSfx !== false) add(s.start, 'flash', .5, 'transition');
    for (const L of s.layers || []) if (L.sfx) { const o = typeof L.sfx === 'string' ? { name: L.sfx } : L.sfx; add(s.start + (L.at || 0) + (o.at || 0), o.name, o.gain ?? .7, 'layer ' + L.type); }
  }
  return ev.sort((a, b) => a.t - b.t);
}
await document.fonts.load(`900 50px 'BS Black'`); await document.fonts.load(`800 50px 'BS Bold'`); await document.fonts.load(`900 50px 'Serif Black'`); await document.fonts.load(`700 50px 'Serif Bold'`);
render(0); // warm-up + surface layer warnings
window.ENGINE = {
  info: () => ({ engine: 'motion', fps: FPS, frames: FRAMES, duration: DURATION, width: BW, height: BH, renderWidth: W, renderHeight: H, timing: timingFile ? (timingFile.source || 'file') : 'none',
    shots: SCENES.map(s => ({ i: s.i, id: s.id, start: +s.start.toFixed(3), end: +s.end.toFixed(3), set: s.kind || (s.layers || [])[0]?.preset || 'motion', lines: [s.text || ''] })), lines: CHUNKS.map(c => ({ text: c.words.map(w => w.w).join(' '), start: c.start, end: c.end })), warnings }),
  capabilities: () => ({ layers: LAYER_NAMES, silhouettes: SIL_NAMES, parts: PART_NAMES, sky: Object.keys(SKY), transitions: ['fade', 'cut', 'wipe', 'zoom', 'flash'], countries: countryNames() }),
  events, frame, frameAt: (t) => frame(Math.round(t * FPS)),
  // early QA: per-time dark-pixel fraction + mean luma on a small copy of the final composited frame (same rule as ffmpeg blackdetect pix_th=.08)
  luma: (times, tw = 0) => { tw = tw || W; const th = Math.round(tw * H / W); const c = document.createElement('canvas'); c.width = tw; c.height = th; const g = c.getContext('2d', { willReadFrequently: true });
    return times.map(tt => { render(Math.round(tt * FPS)); g.drawImage(out, 0, 0, tw, th); const d = g.getImageData(0, 0, tw, th).data; let dark = 0, sum = 0; for (let i = 0; i < d.length; i += 4) { const y = .299 * d[i] + .587 * d[i + 1] + .114 * d[i + 2]; sum += y; if (y < 20.4) dark++; } const n = d.length / 4; return [tt, +(dark / n).toFixed(3), +(sum / n).toFixed(1)]; }); },
  sheet: (times, cols = 6, tw = 240) => {
    const th = Math.round(tw * H / W), rows = Math.ceil(times.length / cols); const c = document.createElement('canvas'); c.width = cols * tw; c.height = rows * th; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height);
    times.forEach((tt, k) => { render(Math.round(tt * FPS)); const x = (k % cols) * tw, y = Math.floor(k / cols) * th; g.drawImage(out, x, y, tw, th); g.fillStyle = 'rgba(0,0,0,.7)'; g.fillRect(x, y, 70, 22); g.fillStyle = '#ffdc1f'; g.font = 'bold 15px sans-serif'; g.fillText(tt.toFixed(2) + 's', x + 5, y + 16); });
    return c.toDataURL('image/jpeg', .85);
  },
};
window.READY = true;
