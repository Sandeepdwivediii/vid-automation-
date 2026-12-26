// Category looks: a distinctive, recognisable visual identity per channel, applied at engine level.
// Each look = colour grade (blend-mode fills), grain/vignette defaults, an atmosphere layer drawn with depth
// parallax, and a default camera repertoire + micro-motion. Story values (theme / scene.camera) always win.
import { clamp, lerp, E, rng, noise1, css } from './util.js';

export const LOOKS = {
  mystery: {
    desat: .24, lift: .12, tint: ['#1f3a4a', .2, 'soft-light'], grain: .08, vignette: .58,
    atmo: ['fog', 'motes'], cams: ['creep', 'pan-l', 'creep', 'pan-r', 'pull'], shake: .55,
  },
  engineering: {
    tint: ['#0d3b66', .12, 'soft-light'], grain: .025, vignette: .32,
    atmo: ['grid', 'specks'], cams: ['push', 'pan-r', 'push', 'pan-l', 'rise'], shake: .12,
  },
  short_history: {
    desat: .1, tint: ['#b5763a', .16, 'soft-light'], grain: .07, vignette: .46,
    atmo: ['rays', 'dust'], cams: ['push', 'pan-l', 'pull', 'pan-r', 'push'], shake: .3,
  },
  long_history: {
    desat: .1, tint: ['#a8743f', .14, 'soft-light'], grain: .055, vignette: .42,
    atmo: ['rays', 'dust'], cams: ['pan-l', 'push', 'pan-r', 'pull', 'drift'], shake: .2,
  },
  horror_story: {       // fiction horror: cold, crushed, unstable light; slow stalking camera
    desat: .35, lift: .2, tint: ['#0b1626', .26, 'soft-light'], grain: .1, vignette: .7,
    atmo: ['fog', 'motes', 'flicker'], cams: ['creep', 'creep', 'pan-l', 'pull', 'creep'], shake: .7,
  },
  what_if: {
    tint: ['#5b3fa0', .14, 'soft-light'], grain: .04, vignette: .4,
    atmo: ['bokeh', 'specks'], cams: ['push', 'drift', 'pull', 'pan-r', 'push'], shake: .25,
  },
};

// default camera when a scene has none: zoom [a,b], pan [[x,y],[x,y]] in design px
export function defaultCam(look, i, dur) {
  if (i === 0) return { zoom: [1.16, 1.04], pan: [[0, -14], [0, 0]], ease: 'outC' };   // hook: fast settle-in during the first seconds
  const kind = (LOOKS[look]?.cams || ['push'])[i % (LOOKS[look]?.cams || ['push']).length]; const p = clamp(dur * 7, 18, 46);
  switch (kind) {
    case 'creep': return { zoom: [1.02, 1.1], pan: [[0, 0], [0, -p * .3]], ease: 'linear' };
    case 'pan-l': return { zoom: [1.07, 1.09], pan: [[p, 0], [-p, 0]] };
    case 'pan-r': return { zoom: [1.07, 1.09], pan: [[-p, 0], [p, 0]] };
    case 'pull': return { zoom: [1.1, 1.02], pan: [[0, -p * .2], [0, 0]] };
    case 'rise': return { zoom: [1.05, 1.08], pan: [[0, p * .6], [0, -p * .4]] };
    case 'drift': return { zoom: [1.04, 1.08], pan: [[-p * .6, p * .3], [p * .6, -p * .3]] };
    default: return { zoom: [1, 1.08], pan: [[0, 0], [0, 0]] };
  }
}
// organic micro-motion (design px), never perfectly static
export const micro = (look, t, seed) => { const a = (LOOKS[look]?.shake ?? .2) * 6; return [noise1(t * .5, seed) * a, noise1(t * .43, seed + 9) * a * .7]; };

// atmosphere, drawn after a scene's layers (so it travels with transitions); par = camera offset for parallax
export function atmosphere(c, look, X) {
  const L = LOOKS[look]; if (!L) return;
  for (const kind of L.atmo) ATMO[kind]?.(c, X);
}
const ATMO = {
  fog(c, X) {          // low drifting fog banks (pre-rendered soft blob, stamped)
    const r = rng(X.seed + 501), B = blob('#becdc8');
    for (let i = 0; i < 7; i++) {
      const s = (420 + r() * 380) * X.U, y = X.H * (.55 + r() * .45), x = ((r() * X.W + X.t * (10 + r() * 14) * X.U + X.par[0] * .4) % (X.W + 2 * s)) - s;
      c.globalAlpha = .09 + .04 * Math.sin(X.t * .4 + i); c.drawImage(B, x - s, y - s, 2 * s, 2 * s);
    }
    c.globalAlpha = 1;
  },
  flicker(c, X) {       // rare, seeded dips of the whole frame (a failing bulb); deterministic per seed + time
    const k = Math.floor(X.t * 12), r = rng(X.seed * 7919 + 909 + k * 2654435761)(); if (r > .015) return;   // ~1 dip every 5-6 s
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = .28 + r * 8; c.fillStyle = '#000'; c.fillRect(0, 0, c.canvas.width, c.canvas.height); c.restore();
  },
  motes(c, X) { dots(c, X, 40, '#cfe3ff', .25, 2.2, .35); },
  dust(c, X) { dots(c, X, 55, '#ffe2b0', .3, 2.4, .25); },
  specks(c, X) { dots(c, X, 45, '#8fd8ff', .35, 1.8, .5); },
  rays(c, X) {          // soft god rays from the upper corner, slowly breathing (only under a lit sky)
    if (['night', 'space', 'deep', 'storm', 'ink', 'studio', 'blueprint', 'fog'].includes(X.sky)) return;
    c.save(); c.globalCompositeOperation = 'screen'; const ox = X.W * .82 + X.par[0] * .2, oy = -X.H * .05;
    for (let i = 0; i < 5; i++) {
      const a = 1.95 + i * .13 + .03 * Math.sin(X.t * .25 + i), len = X.H * 1.3, w = (.035 + .02 * Math.sin(X.t * .3 + i * 2)), al = .05 + .025 * Math.sin(X.t * .5 + i * 1.7);
      c.beginPath(); c.moveTo(ox, oy); c.lineTo(ox + Math.cos(a - w) * len, oy + Math.sin(a - w) * len); c.lineTo(ox + Math.cos(a + w) * len, oy + Math.sin(a + w) * len); c.closePath();
      const g = c.createLinearGradient(ox, oy, ox + Math.cos(a) * len, oy + Math.sin(a) * len); g.addColorStop(0, `rgba(255,226,170,${al})`); g.addColorStop(1, 'rgba(255,226,170,0)'); c.fillStyle = g; c.fill();
    }
    c.restore();
  },
  grid(c, X) {          // faint engineering grid drifting with parallax, fading toward the edges
    c.save(); const step = 90 * X.U, ox = ((X.par[0] * .3 + X.t * 6 * X.U) % step), oy = ((X.par[1] * .3) % step);
    c.strokeStyle = 'rgba(120,200,255,.05)'; c.lineWidth = 1.2 * X.U; c.beginPath();
    for (let x = -step + ox; x < X.W + step; x += step) { c.moveTo(x, 0); c.lineTo(x, X.H); }
    for (let y = -step + oy; y < X.H + step; y += step) { c.moveTo(0, y); c.lineTo(X.W, y); }
    c.stroke();
    const sweep = ((X.t * .12) % 1.4) - .2; const g = c.createLinearGradient(0, X.H * (sweep - .08), 0, X.H * (sweep + .08));
    g.addColorStop(0, 'rgba(120,200,255,0)'); g.addColorStop(.5, 'rgba(120,200,255,.045)'); g.addColorStop(1, 'rgba(120,200,255,0)'); c.fillStyle = g; c.fillRect(0, 0, X.W, X.H);
    c.restore();
  },
  bokeh(c, X) {         // large soft orbs drifting slowly (curiosity / dreamlike)
    const r = rng(X.seed + 777); c.save(); c.globalCompositeOperation = 'screen';
    for (let i = 0; i < 9; i++) {
      const s = (60 + r() * 120) * X.U, x = (r() * X.W + Math.sin(X.t * .12 + i) * 80 * X.U + X.par[0] * (.2 + r() * .5)), y = (r() * X.H + Math.cos(X.t * .1 + i) * 60 * X.U);
      c.globalAlpha = .1; c.drawImage(blob(['#b48cff', '#7fc8ff', '#ffd27a'][i % 3]), x - s, y - s, 2 * s, 2 * s);
    }
    c.restore();
  },
};
const BLOBS = {};
function blob(col) {   // 256 px soft radial blob, cached per colour
  if (BLOBS[col]) return BLOBS[col];
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d'); const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, css(col, 1)); gr.addColorStop(.7, css(col, .45)); gr.addColorStop(1, css(col, 0)); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); return (BLOBS[col] = cv);
}
function dots(c, X, n, col, alpha, size, speed) {
  const r = rng(X.seed + 313);
  for (let i = 0; i < n; i++) {
    const d = .3 + r() * .9, x0 = r() * X.W, y0 = r() * X.H, s = size * X.U * (.6 + r() * 1.4) * d;
    const x = ((x0 + X.t * 9 * speed * X.U * d + X.par[0] * d + noise1(X.t * .3 + i, 4) * 30 * X.U) % X.W + X.W) % X.W;
    const y = ((y0 - X.t * 6 * speed * X.U * d + X.par[1] * d + noise1(X.t * .25 + i, 6) * 30 * X.U) % X.H + X.H) % X.H;
    const a = alpha * (.4 + .6 * Math.max(0, noise1(X.t * .6 + i * 1.3, 2))); c.fillStyle = css(col, a); c.beginPath(); c.arc(x, y, s, 0, 7); c.fill();
  }
}
// grade the composited frame in place with cheap blend-mode fills (no full-frame canvas filter, about 2x faster)
//   desat: gray fill in 'saturation' mode · lift: gentle multiply (lower, moodier exposure) · tint: colour wash
export function grade(ctx, look, W, H) {
  const L = LOOKS[look]; if (!L) return;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (L.desat) { ctx.globalCompositeOperation = 'saturation'; ctx.globalAlpha = L.desat; ctx.fillStyle = '#808080'; ctx.fillRect(0, 0, W, H); }
  if (L.tint) { ctx.globalCompositeOperation = L.tint[2]; ctx.globalAlpha = L.tint[1]; ctx.fillStyle = L.tint[0]; ctx.fillRect(0, 0, W, H); }
  if (L.lift) { ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = L.lift; ctx.fillStyle = '#e8e4dc'; ctx.fillRect(0, 0, W, H); }
  ctx.restore();
}
