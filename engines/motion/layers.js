// Layer renderers. Signature: (c, L, X) where X = {lt, sdur, k, ko, t, W, H, U, F, warn, theme, seed, images}
// Coordinates: x,y normalised to frame (0..1); sizes in design px (1080 short side) * U.
import { clamp, lerp, E, rng, fbm, noise1, css, mix, shade, parseMarkup, plain } from './util.js';
import { SIL, PARTS, SPANS } from './shapes.js';
import { drawMap } from './geo.js';

export const SKY = {
  dawn: ['#1d2b53', '#7e4b8b', '#f29e6d'], day: ['#3a7bd5', '#8ec5fc', '#e6f3ff'], dusk: ['#141e3c', '#5b3a70', '#e0795a'],
  night: ['#03050d', '#0b1430', '#1c2950'], storm: ['#15191f', '#333b45', '#56606b'], sepia: ['#2b1d12', '#6b4a2b', '#c9a26b'],
  parchment: ['#e9dcc0', '#e2d2b0', '#d4c094'], deep: ['#000814', '#001d3d', '#003566'], space: ['#000000', '#05051a', '#160c33'],
  ink: ['#0d0f14', '#141821', '#1b2130'], blueprint: ['#0a2747', '#0e3560', '#134a80'], studio: ['#10131c', '#1a2030', '#262f45'],
  fog: ['#5d6670', '#8a939c', '#b7bec4'], desert: ['#3f6fb5', '#9cc3e6', '#f3d9a4'],
};
const pos = (L, X) => [(L.x ?? .5) * X.W, (L.y ?? .5) * X.H];

function wrapWords(c, words, maxW, space) {
  const lines = [[]]; let w = 0;
  for (const wd of words) { const ww = c.measureText(wd.w).width; if (lines[lines.length - 1].length && w + space + ww > maxW) { lines.push([]); w = 0; } const ln = lines[lines.length - 1]; wd.width = ww; w += (ln.length ? space : 0) + ww; ln.push(wd); }
  return lines;
}

export const LAYERS = {
  sky(c, L, X) {
    const cols = L.colors || SKY[L.preset || 'night'] || SKY.night; if (!SKY[L.preset] && L.preset) X.warn(`sky: unknown preset "${L.preset}"`);
    const g = c.createLinearGradient(0, 0, 0, X.H); cols.forEach((col, i) => g.addColorStop(i / (cols.length - 1), col)); c.fillStyle = g; c.fillRect(-X.W, -X.H, X.W * 3, X.H * 3);
    if (L.stars) { const r = rng(X.seed + 11); c.fillStyle = '#fff'; for (let i = 0; i < L.stars; i++) { const x = r() * X.W, y = r() * X.H * (L.starsTo ?? .65), s = (.8 + r() * 2.2) * X.U, tw = .55 + .45 * Math.sin(X.t * (1 + r() * 3) + i); c.globalAlpha = tw * (L.starAlpha ?? .9); c.fillRect(x, y, s, s); } c.globalAlpha = 1; }
    const body = L.sun || L.moon; if (body) { const [x, y] = [(body.x ?? .7) * X.W, (body.y ?? .25) * X.H], r = (body.r || 90) * X.U, col = body.color || (L.moon ? '#f4f1e1' : '#ffd27a');
      const g2 = c.createRadialGradient(x, y, r * .5, x, y, r * 4); g2.addColorStop(0, css(col, .45)); g2.addColorStop(1, css(col, 0)); c.fillStyle = g2; c.beginPath(); c.arc(x, y, r * 4, 0, 7); c.fill(); c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
  },
  terrain(c, L, X) {
    const n = L.layers || 3, kind = L.kind || 'mountains', base = L.base ?? .72, col = L.color || '#0d1322', haze = L.haze || '#3a4a6b', seed = X.seed + 101;
    for (let i = 0; i < n; i++) {
      const f = n === 1 ? 1 : i / (n - 1), depth = .25 + .75 * f; const y0 = X.H * (base - (1 - f) * (L.spread ?? .09)); const amp = X.H * (L.amp ?? .12) * (.6 + .4 * (1 - f));
      c.fillStyle = css(mix(haze, col, .35 + .65 * f)); const drift = X.t * (L.drift ?? 8) * depth * X.U; const ox = (X.camX || 0) * depth;
      c.beginPath(); c.moveTo(-X.W * .5, X.H * 2);
      if (kind === 'city') { const r = rng(seed + i * 7); let x = -X.W * .5 - (drift % 200); while (x < X.W * 1.5) { const w = (40 + r() * 90) * X.U, h = amp * (.4 + r() * 1.4); c.lineTo(x, y0); c.lineTo(x, y0 - h); c.lineTo(x + w, y0 - h); c.lineTo(x + w, y0); x += w + 4 * X.U; } }
      else for (let s = 0; s <= 140; s++) {
        const x = -X.W * .5 + X.W * 2 * s / 140, u = (x + drift + ox) / X.W * (L.freq ?? 2.2) * (kind === 'dunes' ? .5 : 1) + i * 3.7;
        let h = kind === 'mountains' ? Math.pow(fbm(u, seed + i, 5), 1.6) * 2.2 - .25 : kind === 'waves' ? .5 + .5 * Math.sin(u * 6 + X.t * (1.5 + i * .4)) * .4 + fbm(u * 2 + X.t * .2, seed + i) * .3 : fbm(u, seed + i, 3);
        if (kind === 'forest') h = fbm(u, seed + i, 2) * .5 + (Math.abs(((u * 9) % 1) - .5) < .25 ? .5 - Math.abs(((u * 9) % 1) - .5) * 2 : 0);
        c.lineTo(x, y0 - h * amp);
      }
      c.lineTo(X.W * 1.5, X.H * 2); c.closePath(); c.fill();
      if (kind === 'city' && L.windows !== false && i === n - 1) { const r = rng(seed + 999); c.fillStyle = css(L.windowColor || '#ffd27a', .7); for (let k = 0; k < 90; k++) { if (Math.sin(X.t * .5 + k * 13.1) > .7) continue; c.fillRect(r() * X.W, y0 - r() * amp * 1.3, 6 * X.U, 9 * X.U); } }
    }
  },
  sea(c, L, X) {
    const y0 = (L.y ?? .7) * X.H, col = L.color || '#0b2240', col2 = L.color2 || '#1c4f7a';
    const g = c.createLinearGradient(0, y0, 0, X.H); g.addColorStop(0, col2); g.addColorStop(1, col); c.fillStyle = g; c.fillRect(-X.W, y0, X.W * 3, X.H * 2);
    c.strokeStyle = css(L.foam || '#cfe8ff', .25); c.lineWidth = 3 * X.U;
    for (let k = 0; k < (L.lines || 14); k++) { const yy = y0 + Math.pow(k / (L.lines || 14), 1.6) * (X.H - y0); c.beginPath(); for (let s = 0; s <= 60; s++) { const x = -X.W * .2 + X.W * 1.4 * s / 60; const y = yy + Math.sin(s * .7 + X.t * (1 + k * .15) + k) * (2 + k * .6) * X.U; s ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); }
  },
  particles(c, L, X) {
    const r = rng(X.seed + 31), n = L.count || 80, kind = L.kind || 'dust', col = L.color || (kind === 'embers' ? '#ff9a3c' : '#ffffff');
    for (let i = 0; i < n; i++) {
      const x0 = r() * X.W, y0 = r() * X.H, s = (L.size || (kind === 'fog' ? 260 : kind === 'rain' ? 2 : 4)) * X.U * (.5 + r()), sp = (L.speed || 1) * (.5 + r()); let x = x0, y = y0, a = (L.alpha ?? .6);
      const t = X.t;
      if (kind === 'snow') { y = (y0 + t * 60 * sp * X.U) % X.H; x = x0 + Math.sin(t + i) * 20 * X.U; }
      else if (kind === 'rain') { y = (y0 + t * 1400 * sp * X.U) % X.H; c.strokeStyle = css(col, a * .5); c.lineWidth = s; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 8 * X.U, y + 40 * X.U); c.stroke(); continue; }
      else if (kind === 'embers') { y = X.H - ((X.H - y0) + t * 90 * sp * X.U) % X.H; x = x0 + Math.sin(t * 1.5 + i) * 30 * X.U; a *= .5 + .5 * Math.sin(t * 6 + i); }
      else if (kind === 'bubbles') { y = X.H - ((X.H - y0) + t * 70 * sp * X.U) % X.H; x = x0 + Math.sin(t * 2 + i) * 12 * X.U; c.strokeStyle = css(col, a); c.lineWidth = 2 * X.U; c.beginPath(); c.arc(x, y, s * 1.5, 0, 7); c.stroke(); continue; }
      else if (kind === 'fog') { x = ((x0 + t * 12 * sp * X.U) % (X.W + 2 * s)) - s; const g = c.createRadialGradient(x, y, 0, x, y, s); g.addColorStop(0, css(col, a * .25)); g.addColorStop(1, css(col, 0)); c.fillStyle = g; c.beginPath(); c.arc(x, y, s, 0, 7); c.fill(); continue; }
      else { x = (x0 + t * 10 * sp * X.U) % X.W; y = y0 + Math.sin(t * .6 + i) * 25 * X.U; a *= .4 + .6 * noise1(t * .8 + i, 3); }
      c.fillStyle = css(col, a); c.beginPath(); c.arc(x, y, s, 0, 7); c.fill();
    }
  },
  silhouette(c, L, X) {
    const f = SIL[L.shape]; if (!f) { X.warn(`silhouette: unknown shape "${L.shape}"`); return; }
    const p = L.move ? E.ioQ(clamp(X.lt / (L.move.dur ?? X.sdur))) : 0; const [x, y] = pos(L, X); const sz = (L.size || 400) * X.U * (L.pop ? E.outBack(X.k) : 1);
    c.save(); c.translate(x + (L.move?.dx || 0) * X.W * p, y + (L.move?.dy || 0) * X.H * p + (L.bob ? Math.sin(X.t * 1.4) * L.bob * X.U : 0)); if (L.rock) c.rotate(Math.sin(X.t * 1.1) * L.rock); c.scale(sz * (L.flip ? -1 : 1), sz);
    c.fillStyle = L.color || '#05070c'; if (L.glow) { c.shadowColor = L.glow; c.shadowBlur = 40 * X.U; } f(c, X.t, L); c.restore();
    if (L.reflect) { c.save(); c.globalAlpha *= .25; c.translate(x, y); c.scale(sz, -sz * .6); c.fillStyle = L.color || '#05070c'; f(c, X.t, L); c.restore(); }
  },
  text(c, L, X) {
    const size = (L.size || 96) * X.U, font = L.font === 'body' ? X.F.body : L.font === 'serif' ? X.F.serif : X.F.head; c.font = `${L.weight || 900} ${size}px ${font}`;
    const words = parseMarkup(L.text), space = size * .28, maxW = (L.maxW ?? .84) * X.W; const lines = wrapWords(c, words, maxW, space); const lh = size * (L.lh ?? 1.1);
    let [x, y] = pos(L, X); const anim = L.anim || 'words'; y -= (lines.length - 1) * lh / 2; let wi = 0; const nW = words.length;
    if (L.box) { const bw = Math.min(maxW, Math.max(...lines.map(ln => ln.reduce((s, w) => s + w.width, 0) + space * (ln.length - 1)))) + size * .8; c.fillStyle = css(L.box.color || '#000', (L.box.alpha ?? .55) * X.k); c.beginPath(); c.roundRect(x - bw / 2, y - lh * .62, bw, lh * lines.length + size * .25, size * .2); c.fill(); }
    c.textBaseline = 'middle'; c.textAlign = 'left'; c.lineJoin = 'round';
    for (const ln of lines) {
      const lw = ln.reduce((s, w) => s + w.width, 0) + space * (ln.length - 1); let cx = L.align === 'left' ? x : x - lw / 2;
      for (const wd of ln) {
        const stagger = L.stagger ?? Math.min(.09, .6 / nW); const kk = anim === 'words' ? E.outBack(clamp((X.lt - wi * stagger) / .35)) : anim === 'type' ? (X.lt * (L.cps || 18) > plain(L.text).split(' ').slice(0, wi).join(' ').length ? 1 : 0) : X.k;
        if (kk <= 0) { cx += wd.width + space; wi++; continue; }
        c.save(); c.globalAlpha *= clamp(kk) * X.ko; const yy = y + (anim === 'rise' ? (1 - kk) * 40 * X.U : 0); c.translate(cx + wd.width / 2, yy); const sc = anim === 'words' ? .6 + .4 * kk : 1; c.scale(sc, sc);
        if (L.stroke !== false) { c.lineWidth = size * .14; c.strokeStyle = L.strokeColor || 'rgba(0,0,0,.85)'; c.strokeText(wd.w, -wd.width / 2, 0); }
        c.fillStyle = wd.hl ? (L.hl || X.theme.accent) : (L.color || X.theme.ink); c.fillText(wd.w, -wd.width / 2, 0); c.restore();
        cx += wd.width + space; wi++;
      }
      y += lh;
    }
  },
  label(c, L, X) {
    const KIND = { reconstruction: '#c98b2b', hypothesis: '#8e6cff', verified: '#2fbf71', fiction: '#e0567a', unverified: '#e4572e', simplified: '#3fa7ff', forecast: '#ff9f1c', analysis: '#5ec8c8', reported: '#9aa7b6', illustrative: '#c98b2b' };
    const text = (L.text || L.kind || '').toUpperCase(), col = L.color || KIND[L.kind] || X.theme.accent, size = (L.size || 34) * X.U; const [x, y] = pos(L, X);
    c.font = `900 ${size}px ${X.F.head}`; const w = c.measureText(text).width + size * 1.4 + size * .6; c.save(); c.globalAlpha *= X.k * X.ko; c.translate(x, y); c.scale(.8 + .2 * E.outBack(X.k), .8 + .2 * E.outBack(X.k));
    const left = L.align === 'left' ? 0 : -w / 2; c.fillStyle = css(col, .95); c.beginPath(); c.roundRect(left, -size * .8, w, size * 1.6, size * .8); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(left + size * .9, 0, size * .22, 0, 7); c.fill();
    c.fillStyle = '#fff'; c.textBaseline = 'middle'; c.textAlign = 'left'; c.fillText(text, left + size * 1.4, size * .04); c.restore();
  },
  counter(c, L, X) {
    const p = E.outC(clamp(X.lt / (L.countDur ?? 1.6))), v = lerp(L.from ?? 0, L.to ?? 100, p), d = L.decimals ?? 0;
    let s = v.toFixed(d); if (L.sep !== false) { const [a, b] = s.split('.'); s = a.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (b ? '.' + b : ''); } s = (L.prefix || '') + s + (L.suffix || '');
    const size = (L.size || 200) * X.U; const [x, y] = pos(L, X); c.save(); c.globalAlpha *= X.k * X.ko; c.font = `900 ${size}px ${X.F.head}`; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.lineWidth = size * .1; c.strokeStyle = 'rgba(0,0,0,.6)'; c.strokeText(s, x, y); c.fillStyle = L.color || X.theme.accent; c.fillText(s, x, y);
    if (L.label) { c.font = `800 ${size * .26}px ${X.F.body}`; c.fillStyle = L.labelColor || X.theme.ink; c.fillText(L.label, x, y + size * .72); } c.restore();
  },
  bars(c, L, X) {
    const bx = (L.x ?? .1) * X.W, by = (L.y ?? .3) * X.H, bw = (L.w ?? .8) * X.W, bh = (L.h ?? .4) * X.H, data = L.data || [], n = data.length; if (!n) { X.warn('bars: no data'); return; }
    const max = L.max ?? Math.max(...data.filter(d => d.value != null).map(d => d.value)) * 1.1, U = X.U, ink = X.theme.ink, d = L.decimals ?? 0;
    c.save(); c.globalAlpha *= X.ko;
    if (L.title) { c.font = `900 ${(L.titleSize || 54) * U}px ${X.F.head}`; c.fillStyle = ink; c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillText(L.title, bx, by - 40 * U, bw); }
    c.strokeStyle = css(ink, .3); c.lineWidth = 2 * U; c.beginPath(); c.moveTo(bx, by + bh); c.lineTo(bx + bw, by + bh); c.stroke();
    const gap = bw / n * .28, w = bw / n - gap;
    data.forEach((it, i) => {
      const kk = E.outC(clamp((X.lt - .15 - i * (L.stagger ?? .18)) / .9)); const x0 = bx + i * (w + gap) + gap / 2;
      if (it.value == null) { c.strokeStyle = css(ink, .45); c.setLineDash([8 * U, 8 * U]); c.lineWidth = 3 * U; c.strokeRect(x0, by + bh * .55, w, bh * .45); c.setLineDash([]); c.fillStyle = css(ink, .75); c.font = `800 ${24 * U}px ${X.F.body}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(L.nullLabel || 'no data', x0 + w / 2, by + bh * .78, w + gap); c.font = `800 ${(L.labelSize || 34) * U}px ${X.F.body}`; c.textBaseline = 'top'; c.fillText(it.label, x0 + w / 2, by + bh + 14 * U, w + gap); return; }
      const h = bh * it.value / max * kk, x = bx + i * (w + gap) + gap / 2;
      c.fillStyle = it.color || (i === L.highlight ? X.theme.accent : css(X.theme.accent2 || '#45b7ff', .85)); c.beginPath(); c.roundRect(x, by + bh - h, w, h, [10 * U, 10 * U, 0, 0]); c.fill();
      c.textAlign = 'center'; c.fillStyle = ink; c.font = `900 ${(L.valueSize || 44) * U}px ${X.F.head}`; c.textBaseline = 'bottom';
      if (kk > .05) c.fillText((L.prefix || '') + (it.value * kk).toFixed(d) + (L.suffix || ''), x + w / 2, by + bh - h - 10 * U);
      c.font = `800 ${(L.labelSize || 34) * U}px ${X.F.body}`; c.textBaseline = 'top'; c.fillStyle = css(ink, .85); c.fillText(it.label, x + w / 2, by + bh + 14 * U, w + gap);
    });
    sourceLine(c, L, X, bx, by + bh + 80 * U, bw); c.restore();
  },
  line(c, L, X) {
    const bx = (L.x ?? .1) * X.W, by = (L.y ?? .3) * X.H, bw = (L.w ?? .8) * X.W, bh = (L.h ?? .4) * X.H, U = X.U, ink = X.theme.ink, series = L.series || []; if (!series.length) { X.warn('line: no series'); return; }
    const all = series.flatMap(s => s.values).filter(v => v != null); const min = L.min ?? Math.min(...all), max = L.max ?? Math.max(...all); const yOf = v => by + bh - (v - min) / (max - min || 1) * bh;
    c.save(); c.globalAlpha *= X.ko;
    if (L.title) { c.font = `900 ${(L.titleSize || 54) * U}px ${X.F.head}`; c.fillStyle = ink; c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillText(L.title, bx, by - 40 * U, bw); }
    c.strokeStyle = css(ink, .14); c.lineWidth = 2 * U; c.font = `800 ${28 * U}px ${X.F.body}`; c.fillStyle = css(ink, .7); c.textAlign = 'right'; c.textBaseline = 'middle';
    for (let k = 0; k <= 4; k++) { const v = min + (max - min) * k / 4, y = yOf(v); c.beginPath(); c.moveTo(bx, y); c.lineTo(bx + bw, y); c.stroke(); if (L.yTicks !== false) c.fillText((L.prefix || '') + v.toFixed(L.decimals ?? 0) + (L.suffix || ''), bx - 10 * U, y); }
    const p = E.ioQ(clamp((X.lt - .2) / (L.drawDur ?? 2)));
    series.forEach((s, si) => {
      const n = s.values.length, pts = s.values.map((v, i) => [bx + bw * i / (n - 1), v == null ? NaN : yOf(v)]); const upto = p * (n - 1), m = Math.floor(upto), fr = upto - m;
      const vis = pts.slice(0, m + 1); if (m < n - 1) vis.push([lerp(pts[m][0], pts[m + 1][0], fr), lerp(pts[m][1], pts[m + 1][1], fr)]);
      if (L.area && si === 0) { const g = c.createLinearGradient(0, by, 0, by + bh); g.addColorStop(0, css(s.color || X.theme.accent, .35)); g.addColorStop(1, css(s.color || X.theme.accent, 0)); c.fillStyle = g; c.beginPath(); c.moveTo(vis[0][0], by + bh); vis.forEach(([x, y]) => c.lineTo(x, y)); c.lineTo(vis[vis.length - 1][0], by + bh); c.closePath(); c.fill(); }
      c.strokeStyle = s.color || X.theme.accent; c.lineWidth = (s.width || 8) * U; c.lineJoin = 'round'; c.lineCap = 'round'; c.beginPath(); let pen = false; vis.forEach(([x, y], i) => { const isNull = s.values[Math.min(i, n - 1)] == null || (i > 0 && s.values[i - 1] == null && i <= m); if (isNull || !isFinite(y)) { pen = false; return; } pen ? c.lineTo(x, y) : c.moveTo(x, y); pen = true; }); c.stroke();
      const [hx, hy] = vis[vis.length - 1]; c.fillStyle = s.color || X.theme.accent; c.beginPath(); c.arc(hx, hy, 12 * U, 0, 7); c.fill();
      if (p >= 1 && s.endLabel) { c.font = `900 ${40 * U}px ${X.F.head}`; c.textAlign = 'right'; c.textBaseline = 'bottom'; c.fillStyle = s.color || X.theme.accent; c.fillText(s.endLabel, hx, hy - 20 * U); }
    });
    if (L.xlabels) { c.font = `800 ${28 * U}px ${X.F.body}`; c.fillStyle = css(ink, .75); c.textAlign = 'center'; c.textBaseline = 'top'; const n = L.xlabels.length; L.xlabels.forEach((s, i) => s && c.fillText(s, bx + bw * i / (n - 1), by + bh + 14 * U)); }
    sourceLine(c, L, X, bx, by + bh + 70 * U, bw); c.restore();
  },
  map(c, L, X) { drawMap(c, L, X.lt, X.sdur, X.W, X.H, X.U, X.warn, X.F.body); },
  diagram(c, L, X) {
    // resolve meshing gears: {shape:'gear', meshWith:<index>, angle:<rad>} -> position, speed ratio and tooth phase
    const parts = (L.parts || []).map(p => ({ ...p, _sdur: X.sdur - (p.at ?? 0) }));
    for (const p of parts) if (p.shape === 'gear' && p.meshWith != null) {
      const g = parts[p.meshWith]; if (!g || g.shape !== 'gear') { X.warn('diagram: meshWith must reference an earlier gear'); continue; }
      const r1 = (g.r || 120), r2 = (p.r || 120), a = p.angle ?? 0, d = (r1 + r2) * .9 * X.U; // 0.9: teeth overlap
      p.x = (g.x ?? .5) + Math.cos(a) * d / X.W; p.y = (g.y ?? .5) + Math.sin(a) * d / X.H;
      const ratio = r1 / r2; p.speed = -(g.speed ?? .25) * ratio; p.teeth = p.teeth || Math.max(6, Math.round((g.teeth || 12) * r2 / r1));
      p.phase = -((g.phase || 0) - a) * ratio + a + Math.PI + Math.PI / p.teeth;
    }
    for (const [i, p] of parts.entries()) {
      const k = clamp((X.lt - (p.at ?? 0)) / (p.dur ?? .5)); if (k <= 0) continue; const P = (q) => [q[0] * X.W, q[1] * X.H];
      c.save(); c.globalAlpha *= p.shape === 'arrow' || p.shape === 'label' ? 1 : E.outC(k);
      if (PARTS[p.shape]) { c.translate((p.x ?? .5) * X.W, (p.y ?? .5) * X.H); if (p.rot) c.rotate(p.rot); const s = p.pop === false ? 1 : .7 + .3 * E.outBack(k); c.scale(s, s); PARTS[p.shape](c, p, X.lt - (p.at ?? 0), X.U, X.F.head); }
      else if (SPANS[p.shape]) { const pts = (p.points || []).map(P); SPANS[p.shape](c, p, X.lt - (p.at ?? 0), X.U, k, p.from ? P(p.from) : [(p.x ?? .5) * X.W, (p.y ?? .5) * X.H], p.to ? P(p.to) : null, X.F.head, pts); }
      else X.warn(`diagram: unknown part "${p.shape}" (#${i})`);
      c.restore();
    }
  },
  timeline(c, L, X) {
    const items = L.items || [], x0 = (L.x ?? .1) * X.W, w = (L.w ?? .8) * X.W, y = (L.y ?? .5) * X.H, U = X.U, ink = L.color || X.theme.ink, acc = L.accent || X.theme.accent;
    const p = E.ioQ(clamp(X.lt / (L.progressDur ?? X.sdur * .85))); c.save(); c.globalAlpha *= X.k * X.ko;
    c.strokeStyle = css(ink, .35); c.lineWidth = 6 * U; c.lineCap = 'round'; c.beginPath(); c.moveTo(x0, y); c.lineTo(x0 + w, y); c.stroke();
    c.strokeStyle = acc; c.beginPath(); c.moveTo(x0, y); c.lineTo(x0 + w * p, y); c.stroke();
    items.forEach((it, i) => { const f = items.length === 1 ? .5 : i / (items.length - 1), x = x0 + w * f, on = p >= f - 1e-3; const up = i % 2 === 0;
      c.fillStyle = on ? acc : css(ink, .5); c.beginPath(); c.arc(x, y, (on ? 16 : 11) * U, 0, 7); c.fill();
      c.textAlign = items.length > 1 && i === 0 ? 'left' : items.length > 1 && i === items.length - 1 ? 'right' : 'center'; c.globalAlpha = (on ? 1 : .45) * X.k * X.ko; c.fillStyle = on ? acc : ink; c.font = `900 ${(L.yearSize || 48) * U}px ${X.F.serif}`; c.textBaseline = up ? 'bottom' : 'top'; c.fillText(String(it.year), x, y + (up ? -30 : 30) * U);
      c.fillStyle = ink; c.font = `800 ${(L.labelSize || 30) * U}px ${X.F.body}`; c.fillText(it.label || '', x, y + (up ? -86 : 86) * U, w / Math.max(2, items.length) * 1.6); c.globalAlpha = X.k * X.ko; });
    c.restore();
  },
  document(c, L, X) {
    const [x, y] = pos(L, X), w = (L.w ?? .78) * X.W, U = X.U, size = (L.size || 44) * U; c.save(); c.globalAlpha *= X.k * X.ko; c.translate(x, y + (1 - X.k) * 60 * U); c.rotate(L.tilt ?? -.025);
    c.font = `700 ${size}px ${X.F.serif}`; const words = parseMarkup(L.text || ''); const lines = wrapWords(c, words, w - size * 2, size * .28); const h = lines.length * size * 1.35 + size * (L.title ? 3.6 : 2);
    c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 40 * U; c.shadowOffsetY = 16 * U; c.fillStyle = L.paper || '#efe2c2'; c.fillRect(-w / 2, -h / 2, w, h); c.shadowColor = 'transparent';
    const r = rng(X.seed + 5); c.fillStyle = 'rgba(120,90,40,.06)'; for (let i = 0; i < 60; i++) { c.beginPath(); c.arc(-w / 2 + r() * w, -h / 2 + r() * h, (4 + r() * 30) * U, 0, 7); c.fill(); }
    let yy = -h / 2 + size * 1.5; c.textBaseline = 'middle'; c.textAlign = 'left';
    if (L.title) { c.fillStyle = '#7a2e1f'; c.font = `900 ${size * 1.05}px ${X.F.serif}`; c.fillText(L.title, -w / 2 + size, yy); yy += size * 1.7; c.font = `700 ${size}px ${X.F.serif}`; }
    const total = plain(L.text).length, shown = L.typing === false ? total : X.lt * (L.cps || 26); let cnt = 0;
    for (const ln of lines) { let xx = -w / 2 + size; for (const wd of ln) { if (cnt > shown) break; c.fillStyle = wd.hl ? '#a3271a' : '#2b2014'; c.fillText(wd.w, xx, yy); xx += wd.width + size * .28; cnt += wd.w.length + 1; } yy += size * 1.35; }
    c.restore();
  },
  icon(c, L, X) {
    const [x, y] = pos(L, X), s = (L.size || 160) * X.U, col = L.color || X.theme.accent; c.save(); c.globalAlpha *= X.k * X.ko; c.translate(x, y); const sc = E.outBack(X.k); c.scale(sc, sc); c.strokeStyle = c.fillStyle = col; c.lineWidth = s * .1; c.lineCap = c.lineJoin = 'round';
    const n = L.name; c.font = `900 ${s * .8}px ${X.F.head}`; c.textAlign = 'center'; c.textBaseline = 'middle';
    if (n === 'question') { c.beginPath(); c.arc(0, 0, s * .5, 0, 7); c.stroke(); c.fillText('?', 0, s * .04); }
    else if (n === 'warning') { c.beginPath(); c.moveTo(0, -s * .5); c.lineTo(s * .55, s * .42); c.lineTo(-s * .55, s * .42); c.closePath(); c.stroke(); c.font = `900 ${s * .55}px ${X.F.head}`; c.fillText('!', 0, s * .1); }
    else if (n === 'check') { c.beginPath(); c.moveTo(-s * .4, 0); c.lineTo(-s * .1, s * .3); c.lineTo(s * .45, -s * .35); c.stroke(); }
    else if (n === 'cross') { c.beginPath(); c.moveTo(-s * .35, -s * .35); c.lineTo(s * .35, s * .35); c.moveTo(s * .35, -s * .35); c.lineTo(-s * .35, s * .35); c.stroke(); }
    else if (n === 'clock') { c.beginPath(); c.arc(0, 0, s * .5, 0, 7); c.stroke(); const a = X.lt * 2; c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.sin(a) * s * .35, -Math.cos(a) * s * .35); c.moveTo(0, 0); c.lineTo(Math.sin(a / 12) * s * .22, -Math.cos(a / 12) * s * .22); c.stroke(); }
    else if (n === 'eye') { c.beginPath(); c.moveTo(-s * .55, 0); c.quadraticCurveTo(0, -s * .55, s * .55, 0); c.quadraticCurveTo(0, s * .55, -s * .55, 0); c.stroke(); c.beginPath(); c.arc(0, 0, s * .16, 0, 7); c.fill(); }
    else if (n === 'search') { c.beginPath(); c.arc(-s * .1, -s * .1, s * .3, 0, 7); c.stroke(); c.beginPath(); c.moveTo(s * .12, s * .12); c.lineTo(s * .45, s * .45); c.stroke(); }
    else if (n === 'up' || n === 'down') { const d = n === 'up' ? -1 : 1; c.beginPath(); c.moveTo(0, s * .45 * -d); c.lineTo(0, s * .45 * d); c.moveTo(-s * .3, s * .15 * d); c.lineTo(0, s * .45 * d); c.lineTo(s * .3, s * .15 * d); c.stroke(); }
    else if (n === 'coin') { c.beginPath(); c.arc(0, 0, s * .5, 0, 7); c.fill(); c.fillStyle = '#0b1020'; c.fillText('$', 0, s * .04); }
    else if (n === 'globe') { c.beginPath(); c.arc(0, 0, s * .5, 0, 7); c.stroke(); c.beginPath(); c.ellipse(0, 0, s * .22, s * .5, 0, 0, 7); c.moveTo(-s * .5, 0); c.lineTo(s * .5, 0); c.stroke(); }
    else X.warn(`icon: unknown "${n}"`);
    c.restore();
  },
  image(c, L, X) {
    const img = X.images[L.src]; if (!img) { X.warn(`image: not loaded "${L.src}"`); return; }
    const [x, y] = pos(L, X), w = (L.w ?? 1) * X.W, h = w * img.height / img.width, z = 1 + (L.kenburns ?? .08) * (X.lt / X.sdur); c.save(); c.globalAlpha *= X.k * X.ko; c.translate(x, y); c.scale(z, z); c.drawImage(img, -w / 2, -h / 2, w, h); c.restore();
  },
  firework(c, L, X) { // batch 4: repeating colour bursts (rise trail, radial sparks with gravity and fade). colors cycle per burst.
    const cols = L.colors || [L.color || '#ff3b30'], every = L.every ?? 1.7, life = L.life ?? 1.5, n = L.sparks ?? 64, R = (L.r ?? 260) * X.U, rise = L.rise ?? .35;
    const [bx, by] = pos(L, X), r0 = rng(X.seed + 77);
    for (let b = 0; b < (L.bursts ?? 99); b++) {
      const t0 = (L.delay ?? 0) + b * every, a = X.lt - t0; if (a < -rise) break; if (a > life) continue;
      const jx = (r0() - .5) * (L.spread ?? .18) * X.W, jy = (r0() - .5) * (L.spread ?? .18) * .5 * X.H, x0 = bx + jx, y0 = by + jy, col = cols[b % cols.length];
      if (a < 0) { const k = 1 + a / rise; c.strokeStyle = css('#fff3c4', .8); c.lineWidth = 4 * X.U; c.beginPath(); c.moveTo(x0, X.H * 1.02 - (X.H * 1.02 - y0) * Math.max(0, k - .15)); c.lineTo(x0, X.H * 1.02 - (X.H * 1.02 - y0) * k); c.stroke(); continue; }
      const fade = Math.pow(1 - a / life, 1.4), g = 220 * X.U;
      const fl = c.createRadialGradient(x0, y0, 0, x0, y0, R * 1.3); fl.addColorStop(0, css(col, .35 * Math.max(0, 1 - a / .35))); fl.addColorStop(1, css(col, 0)); c.fillStyle = fl; c.beginPath(); c.arc(x0, y0, R * 1.3, 0, 7); c.fill();
      for (let i = 0; i < n; i++) {
        const ang = i / n * Math.PI * 2 + r0() * .08, v = R * (.75 + .5 * ((i * 7919) % 13) / 13) * (1 - Math.exp(-a * 3.2)) / (1 - Math.exp(-life * 3.2));
        const x = x0 + Math.cos(ang) * v, y = y0 + Math.sin(ang) * v + .5 * g * a * a, tr = .12;
        const v2 = v * Math.max(0, 1 - tr / Math.max(a, .01)), x2 = x0 + Math.cos(ang) * v2, y2 = y0 + Math.sin(ang) * v2 + .5 * g * Math.max(0, a - tr) ** 2;
        c.strokeStyle = css(col, fade); c.lineWidth = (L.size ?? 5) * X.U; c.lineCap = 'round'; c.beginPath(); c.moveTo(x2, y2); c.lineTo(x, y); c.stroke();
        if (L.twinkle !== false && (i + Math.floor(a * 20)) % 5 === 0) { c.fillStyle = css('#ffffff', fade); c.beginPath(); c.arc(x, y, 3 * X.U, 0, 7); c.fill(); }
      }
    }
  },
  shade(c, L, X) { c.fillStyle = css(L.color || '#000', (L.alpha ?? .4) * X.k); c.fillRect(-X.W, -X.H, X.W * 3, X.H * 3); },
};
function sourceLine(c, L, X, x, y, w) {
  const s = [L.source && `Source: ${L.source}`, L.asOf && `as of ${L.asOf}`, L.unit && `Unit: ${L.unit}`].filter(Boolean).join(' · '); if (!s) return;
  c.font = `800 ${26 * X.U}px ${X.F.body}`; c.fillStyle = css(X.theme.ink, .65); c.textAlign = 'left'; c.textBaseline = 'top'; c.fillText(s, x, y, w);
}
export const LAYER_NAMES = Object.keys(LAYERS);
