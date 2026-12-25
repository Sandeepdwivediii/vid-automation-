// Procedural vector silhouettes (local unit space: baseline y=0, height ~1, centred on x=0)
// and animated diagram parts. All motion is a pure function of time t.
import { clamp, lerp, E, css, shade, rng } from './util.js';

const poly = (c, pts) => { c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fill(); };
const rect = (c, x, y, w, h) => c.fillRect(x, y, w, h);

export const SIL = {
  ship(c, t, o) { // three-masted sailing ship
    poly(c, [[-.62, -.16], [.62, -.16], [.5, 0], [-.48, 0]]); rect(c, -.6, -.2, 1.2, .05);
    for (const [x, h] of [[-.32, .78], [.02, .95], [.36, .7]]) { rect(c, x - .012, -h, .024, h - .16); for (let k = 0; k < 3; k++) { const y0 = -h + .06 + k * h * .26, w = .2 - k * .02 + .06 * k; const bill = .03 * Math.sin(t * 1.3 + x * 5 + k); c.beginPath(); c.moveTo(x - w, y0); c.quadraticCurveTo(x + bill, y0 + h * .12, x + w, y0); c.lineTo(x + w * .9, y0 + h * .2); c.quadraticCurveTo(x + bill, y0 + h * .27, x - w * .9, y0 + h * .2); c.closePath(); c.fill(); } }
    poly(c, [[.62, -.2], [.86, -.36], [.62, -.17]]);
  },
  steamship(c, t) { poly(c, [[-.7, -.2], [.7, -.2], [.58, 0], [-.6, 0]]); rect(c, -.4, -.36, .8, .16); rect(c, -.25, -.48, .5, .12); for (const x of [-.12, .14]) rect(c, x - .05, -.78, .1, .32); },
  castle(c) { rect(c, -.6, -.5, 1.2, .5); for (const x of [-.62, .42]) { rect(c, x, -.85, .2, .85); for (let k = 0; k < 3; k++) rect(c, x + k * .075, -.92, .05, .07); } rect(c, -.18, -.75, .36, .25); for (let k = 0; k < 8; k++) rect(c, -.6 + k * .155, -.57, .08, .07); c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.arc(0, -.12, .12, Math.PI, 0); c.lineTo(.12, 0); c.lineTo(-.12, 0); c.fill(); c.globalCompositeOperation = 'source-over'; },
  pyramid(c) { poly(c, [[-.9, 0], [0, -.8], [.9, 0]]); },
  lighthouse(c, t, o) { poly(c, [[-.12, 0], [-.07, -.75], [.07, -.75], [.12, 0]]); rect(c, -.1, -.86, .2, .11); poly(c, [[-.11, -.86], [0, -.98], [.11, -.86]]);
    if (o.beam !== false) { const a = t * 1.2; c.save(); c.globalAlpha = .18 + .1 * Math.cos(a); c.fillStyle = o.beamColor || '#fff6c8'; c.beginPath(); c.moveTo(0, -.8); const s = Math.cos(a) * 2.2; c.lineTo(s, -.95); c.lineTo(s, -.65); c.closePath(); c.fill(); c.restore(); } },
  tower(c) { poly(c, [[-.25, 0], [-.18, -.9], [.18, -.9], [.25, 0]]); poly(c, [[-.22, -.9], [0, -1.1], [.22, -.9]]); },
  person(c, t, o) { const sw = Math.sin(t * (o.walk ? 7 : 0)) * .08; c.beginPath(); c.arc(0, -.9, .1, 0, 7); c.fill(); poly(c, [[-.14, -.78], [.14, -.78], [.11, -.38], [-.11, -.38]]); poly(c, [[-.1, -.4], [-.02, -.4], [-.05 + sw, 0], [-.13 + sw, 0]]); poly(c, [[.02, -.4], [.1, -.4], [.13 - sw, 0], [.05 - sw, 0]]); },
  crowd(c, t, o) { const r = rng(o.seed || 7); const n = o.count || 9; for (let i = 0; i < n; i++) { const x = (i / (n - 1) - .5) * 1.8, s = .7 + r() * .35; c.save(); c.translate(x, 0); c.scale(s, s * (1 + .03 * Math.sin(t * 3 + i))); SIL.person(c, t, {}); c.restore(); } },
  tree(c) { rect(c, -.04, -.3, .08, .3); poly(c, [[-.3, -.25], [0, -.75], [.3, -.25]]); poly(c, [[-.24, -.5], [0, -1], [.24, -.5]]); },
  house(c) { rect(c, -.4, -.45, .8, .45); poly(c, [[-.5, -.43], [0, -.8], [.5, -.43]]); },
  factory(c, t) { rect(c, -.7, -.35, 1.4, .35); for (let k = 0; k < 4; k++) poly(c, [[-.7 + k * .35, -.35], [-.7 + k * .35, -.55], [-.35 + k * .35, -.35]]); for (const x of [.3, .5]) rect(c, x, -.95, .1, .6);
    c.save(); for (let k = 0; k < 6; k++) { const ph = (t * .4 + k / 6) % 1; c.globalAlpha = .35 * (1 - ph); c.beginPath(); c.arc(.35 + ph * .4, -1 - ph * .6, .06 + ph * .18, 0, 7); c.fill(); } c.restore(); },
  plane(c) { c.beginPath(); c.ellipse(0, -.1, .7, .07, 0, 0, 7); c.fill(); poly(c, [[-.05, -.12], [.18, -.12], [-.25, .25], [-.38, .25]]); poly(c, [[-.05, -.08], [.18, -.08], [-.25, -.45], [-.38, -.45]]); poly(c, [[-.6, -.12], [-.5, -.12], [-.72, -.35], [-.78, -.35]]); },
  rocket(c, t) { c.beginPath(); c.moveTo(0, -1); c.quadraticCurveTo(.16, -.7, .14, -.25); c.lineTo(-.14, -.25); c.quadraticCurveTo(-.16, -.7, 0, -1); c.fill(); poly(c, [[-.14, -.4], [-.3, -.15], [-.14, -.25]]); poly(c, [[.14, -.4], [.3, -.15], [.14, -.25]]);
    c.save(); c.fillStyle = '#ffb347'; const f = .18 + .05 * Math.sin(t * 40); poly(c, [[-.09, -.25], [0, -.25 + f + .1], [.09, -.25]]); c.restore(); },
  temple(c) { rect(c, -.7, -.08, 1.4, .08); rect(c, -.62, -.14, 1.24, .06); for (let k = 0; k < 6; k++) rect(c, -.55 + k * .21, -.66, .09, .52); rect(c, -.66, -.74, 1.32, .08); poly(c, [[-.7, -.74], [0, -.98], [.7, -.74]]); },
  iceberg(c) { poly(c, [[-.6, 0], [-.4, -.35], [-.15, -.5], [0, -.9], [.2, -.55], [.45, -.42], [.65, 0]]); },
  island(c) { c.beginPath(); c.ellipse(0, 0, .8, .12, 0, Math.PI, 0); c.fill(); rect(c, .1, -.55, .035, .5); for (let k = 0; k < 5; k++) { c.save(); c.translate(.12, -.55); c.rotate(-1.2 + k * .6); c.beginPath(); c.ellipse(.15, 0, .17, .035, 0, 0, 7); c.fill(); c.restore(); } },
  volcano(c, t) { poly(c, [[-.9, 0], [-.15, -.7], [.15, -.7], [.9, 0]]); c.save(); for (let k = 0; k < 7; k++) { const ph = (t * .3 + k / 7) % 1; c.globalAlpha = .4 * (1 - ph); c.beginPath(); c.arc(Math.sin(k * 3) * .1 + ph * .2, -.75 - ph * .8, .07 + ph * .25, 0, 7); c.fill(); } c.restore(); },
  submarine(c) { c.beginPath(); c.ellipse(0, -.15, .7, .14, 0, 0, 7); c.fill(); rect(c, -.12, -.42, .24, .2); rect(c, .02, -.58, .03, .18); },
  city(c, t, o) { const r = rng(o.seed || 3); let x = -1; while (x < 1) { const w = .08 + r() * .14, h = .25 + r() * .7; rect(c, x, -h, w, h); x += w + .01; } },
  column(c) { rect(c, -.12, -.9, .24, .9); rect(c, -.17, -.96, .34, .07); rect(c, -.17, -.06, .34, .06); },
};
export const SIL_NAMES = Object.keys(SIL);

// --------------------------------------------------------------- diagram parts (pixel space, U = unit scale)
function gearPath(c, r, teeth, ph) {
  const ri = r * .8, step = Math.PI * 2 / teeth; c.beginPath();
  for (let i = 0; i < teeth; i++) {
    const a = ph + i * step;
    for (const [ang, R] of [[a, ri], [a + step * .12, r], [a + step * .42, r], [a + step * .54, ri]]) c.lineTo(Math.cos(ang) * R, Math.sin(ang) * R);
  }
  c.closePath();
}
export const PARTS = {
  gear(c, p, t, U) { const r = (p.r || 120) * U, teeth = p.teeth || 12; const ph = (p.phase || 0) + t * (p.speed ?? .25) * Math.PI * 2; c.fillStyle = p.color || '#ffb400'; gearPath(c, r, teeth, ph); c.fill(); c.fillStyle = p.hub || 'rgba(0,0,0,.35)'; c.beginPath(); c.arc(0, 0, r * .28, 0, 7); c.fill(); c.strokeStyle = 'rgba(0,0,0,.25)'; c.lineWidth = 3 * U; c.beginPath(); c.arc(0, 0, r * .6, 0, 7); c.stroke(); },
  box(c, p, t, U, F) { const w = (p.w || 260) * U, h = (p.h || 140) * U; c.fillStyle = p.fill || 'rgba(255,255,255,.08)'; c.strokeStyle = p.color || '#fff'; c.lineWidth = (p.lw || 4) * U; c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, (p.radius ?? 18) * U); c.fill(); c.stroke(); if (p.label) txt(c, p.label, 0, 0, (p.size || 40) * U, p.textColor || p.color || '#fff', F, w * .9); },
  circle(c, p, t, U, F) { const r = (p.r || 80) * U; if (p.fill !== false) { c.fillStyle = p.fill || p.color || '#45b7ff'; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); } if (p.stroke) { c.strokeStyle = p.stroke; c.lineWidth = (p.lw || 4) * U; c.beginPath(); c.arc(0, 0, r, 0, 7); c.stroke(); } if (p.label) txt(c, p.label, 0, 0, (p.size || 36) * U, p.textColor || '#111', F, r * 1.8); },
  wave(c, p, t, U) { const w = (p.w || 600) * U, A = (p.amp || 40) * U, f = p.freq || 3; c.strokeStyle = p.color || '#45b7ff'; c.lineWidth = (p.lw || 6) * U; c.lineCap = 'round'; c.beginPath(); for (let i = 0; i <= 120; i++) { const x = -w / 2 + w * i / 120; const y = Math.sin(i / 120 * f * Math.PI * 2 - t * (p.speed ?? 3)) * A; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); },
  piston(c, p, t, U) { // cylinder + piston + connecting rod + crank wheel
    const w = (p.w || 160) * U, h = (p.h || 320) * U, s = (p.stroke ?? 110) * U; const spd = p.halfTurns ? p.halfTurns * .5 / Math.max(.1, p._sdur || 1) : (p.speed ?? .8); const a = (p.phase ?? 0) + clamp(t, 0, p.halfTurns ? (p._sdur || 1) : 1e9) * spd * Math.PI * 2; const crankR = s / 2, rod = h * .75;
    const cx = 0, cy = h * .55; const px = cx + Math.cos(a) * crankR, py = cy + Math.sin(a) * crankR; const pistonY = py - Math.sqrt(Math.max(0, rod * rod - px * px));
    c.strokeStyle = p.color || '#cfd8e3'; c.lineWidth = 8 * U; c.strokeRect(-w / 2 - 6 * U, -h / 2, w + 12 * U, h * .9);
    if (p.valves) { const [iv, ev] = p.valves; c.fillStyle = '#3ddc84'; c.fillRect(-w * .42, -h / 2 - 34 * U + (iv ? 22 * U : 0), w * .3, 12 * U); c.fillStyle = '#ff7a59'; c.fillRect(w * .12, -h / 2 - 34 * U + (ev ? 22 * U : 0), w * .3, 12 * U); c.fillStyle = '#cfd8e3'; c.fillRect(-w * .3, -h / 2 - 60 * U, w * .06, 30 * U + (iv ? 22 * U : 0)); c.fillRect(w * .24, -h / 2 - 60 * U, w * .06, 30 * U + (ev ? 22 * U : 0)); }
    if (p.spark != null && t >= p.spark && t < p.spark + .35) { c.save(); c.fillStyle = '#fff6a0'; c.shadowColor = '#ffe14d'; c.shadowBlur = 40 * U; c.beginPath(); c.arc(0, -h / 2 + 14 * U, 26 * U, 0, 7); c.fill(); c.restore(); }
    if (p.fuel !== false) { const comp = clamp(1 - (pistonY + h / 2) / (h * .5)); c.fillStyle = css(p.fuelColor || '#ff7a2f', .25 + .5 * (1 - comp) * (Math.sin(a) > .6 ? 1 : .3)); c.fillRect(-w / 2, -h / 2, w, Math.max(0, pistonY - 30 * U + h / 2)); }
    c.fillStyle = p.pistonColor || '#8fa3b8'; c.fillRect(-w / 2, pistonY - 30 * U, w, 60 * U);
    c.strokeStyle = p.rodColor || '#e8edf3'; c.lineWidth = 14 * U; c.lineCap = 'round'; c.beginPath(); c.moveTo(0, pistonY); c.lineTo(px, py); c.stroke();
    c.strokeStyle = p.color || '#cfd8e3'; c.lineWidth = 6 * U; c.beginPath(); c.arc(cx, cy, crankR + 26 * U, 0, 7); c.stroke(); c.fillStyle = '#ffb400'; c.beginPath(); c.arc(px, py, 12 * U, 0, 7); c.fill();
  },
  spring(c, p, t, U) { const L = (p.len || 300) * U * (1 + (p.amp ?? .2) * Math.sin(t * (p.speed ?? 3))), n = p.coils || 10, r = (p.r || 40) * U; c.strokeStyle = p.color || '#cfd8e3'; c.lineWidth = (p.lw || 6) * U; c.beginPath(); for (let i = 0; i <= n * 12; i++) { const y = -L * i / (n * 12); const x = Math.sin(i / 12 * Math.PI * 2) * r; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); },
  bolt(c, p, t, U) { const s = (p.size || 120) * U; c.fillStyle = p.color || '#ffd23f'; c.globalAlpha *= .75 + .25 * Math.sin(t * 25); poly(c, [[.1 * s, -.5 * s], [-.25 * s, .05 * s], [0, .05 * s], [-.1 * s, .5 * s], [.25 * s, -.08 * s], [0, -.08 * s]]); },
  bulb(c, p, t, U) { const s = (p.size || 120) * U; const on = p.on === true || (typeof p.on === 'number' && t >= p.on); if (on) { const g = c.createRadialGradient(0, -s * .15, 0, 0, -s * .15, s * 1.3); g.addColorStop(0, 'rgba(255,230,140,.75)'); g.addColorStop(1, 'rgba(255,230,140,0)'); c.fillStyle = g; c.beginPath(); c.arc(0, -s * .15, s * 1.3, 0, 7); c.fill(); }
    c.fillStyle = on ? '#ffe68a' : 'rgba(230,236,245,.35)'; c.beginPath(); c.arc(0, -s * .2, s * .38, 0, 7); c.fill(); c.fillStyle = '#9aa7b6'; c.fillRect(-s * .17, s * .12, s * .34, s * .22); },
  battery(c, p, t, U, F) { const s = (p.size || 140) * U; c.fillStyle = p.color || '#3ddc84'; c.beginPath(); c.roundRect(-s * .3, -s * .5, s * .6, s, s * .08); c.fill(); c.fillRect(-s * .1, -s * .6, s * .2, s * .1); txt(c, '+', 0, -s * .25, s * .35, '#0b1020', F); txt(c, '–', 0, s * .25, s * .35, '#0b1020', F); },
  magnet(c, p, t, U) { const s = (p.size || 160) * U; c.lineWidth = s * .28; c.lineCap = 'butt'; c.strokeStyle = '#e4572e'; c.beginPath(); c.arc(0, 0, s * .4, Math.PI, Math.PI * 1.5); c.stroke(); c.strokeStyle = '#45b7ff'; c.beginPath(); c.arc(0, 0, s * .4, Math.PI * 1.5, Math.PI * 2); c.stroke(); c.fillStyle = '#e4572e'; c.fillRect(-s * .54, 0, s * .28, s * .3); c.fillStyle = '#45b7ff'; c.fillRect(s * .26, 0, s * .28, s * .3); },
  fan(c, p, t, U) { const r = (p.r || 140) * U, n = p.blades || 3; const a = t * (p.speed ?? 1.5) * Math.PI * 2; c.fillStyle = p.color || '#cfd8e3'; for (let i = 0; i < n; i++) { c.save(); c.rotate(a + i * Math.PI * 2 / n); c.beginPath(); c.ellipse(r * .5, 0, r * .5, r * .14, .25, 0, 7); c.fill(); c.restore(); } c.beginPath(); c.arc(0, 0, r * .14, 0, 7); c.fill(); },
  flame(c, p, t, U) { const s = (p.size || 120) * U; for (let k = 0; k < 3; k++) { const f = 1 - k * .3, fl = .06 * Math.sin(t * 14 + k * 2); c.fillStyle = ['#ff5e1a', '#ffa21a', '#ffe27a'][k]; c.beginPath(); c.moveTo(0, -s * (1 + fl) * f); c.bezierCurveTo(s * .5 * f, -s * .4 * f, s * .35 * f, s * .2 * f, 0, s * .25 * f); c.bezierCurveTo(-s * .35 * f, s * .2 * f, -s * .5 * f, -s * .4 * f, 0, -s * (1 + fl) * f); c.fill(); } },
  drop(c, p, t, U) { const s = (p.size || 80) * U; c.fillStyle = p.color || '#45b7ff'; c.beginPath(); c.moveTo(0, -s); c.bezierCurveTo(s * .6, -s * .2, s * .5, s * .5, 0, s * .5); c.bezierCurveTo(-s * .5, s * .5, -s * .6, -s * .2, 0, -s); c.fill(); },
  planet(c, p, t, U) { const r = (p.r || 120) * U; const g = c.createRadialGradient(-r * .35, -r * .35, r * .1, 0, 0, r); g.addColorStop(0, css(shade(p.color || '#4f8cff', .35))); g.addColorStop(1, css(shade(p.color || '#4f8cff', -.45))); c.fillStyle = g; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); if (p.ring) { c.strokeStyle = css(p.ringColor || '#e7d3a1', .8); c.lineWidth = r * .08; c.beginPath(); c.ellipse(0, 0, r * 1.7, r * .45, -.3, 0, 7); c.stroke(); } },
  orbit(c, p, t, U) { const rx = (p.rx || 300) * U, ry = (p.ry || 110) * U, a = (p.phase || 0) + t * (p.speed ?? .3) * Math.PI * 2; c.strokeStyle = css(p.color || '#ffffff', .3); c.lineWidth = 2.5 * U; c.setLineDash([10 * U, 10 * U]); c.beginPath(); c.ellipse(0, 0, rx, ry, 0, 0, 7); c.stroke(); c.setLineDash([]); c.fillStyle = p.bodyColor || '#ffb400'; c.beginPath(); c.arc(Math.cos(a) * rx, Math.sin(a) * ry, (p.body || 24) * U, 0, 7); c.fill(); },
};
// parts that span two points (drawn in absolute pixel space)
export const SPANS = {
  arrow(c, p, t, U, k, A, B) {
    const [x0, y0] = A, [x1, y1] = B; const kk = p.anim === 'flow' ? 1 : E.ioQ(k); const xe = lerp(x0, x1, kk), ye = lerp(y0, y1, kk);
    c.strokeStyle = c.fillStyle = p.color || '#ffffff'; c.lineWidth = (p.lw || 8) * U; c.lineCap = 'round';
    if (p.anim === 'flow') { c.setLineDash([18 * U, 16 * U]); c.lineDashOffset = -t * 60 * U; }
    c.beginPath(); c.moveTo(x0, y0); c.lineTo(xe, ye); c.stroke(); c.setLineDash([]);
    const a = Math.atan2(y1 - y0, x1 - x0), h = (p.head || 30) * U; c.beginPath(); c.moveTo(xe, ye); c.lineTo(xe - Math.cos(a - .45) * h, ye - Math.sin(a - .45) * h); c.lineTo(xe - Math.cos(a + .45) * h, ye - Math.sin(a + .45) * h); c.closePath(); c.fill();
  },
  label(c, p, t, U, k, A, B, F) { // text at A with leader line to B
    c.globalAlpha *= clamp(k * 1.5); const size = (p.size || 38) * U;
    if (B) { c.strokeStyle = p.color || '#ffffff'; c.lineWidth = 3 * U; c.beginPath(); c.moveTo(A[0], A[1] + size * .7); c.lineTo(lerp(A[0], B[0], E.outC(k)), lerp(A[1] + size * .7, B[1], E.outC(k))); c.stroke(); c.fillStyle = p.color || '#fff'; c.beginPath(); c.arc(B[0], B[1], 7 * U, 0, 7); c.fill(); }
    c.font = `800 ${size}px ${F}`; const w = c.measureText(p.text).width + size; c.fillStyle = p.bg || 'rgba(10,14,24,.82)'; c.beginPath(); c.roundRect(A[0] - w / 2, A[1] - size * .7, w, size * 1.4, size * .3); c.fill();
    c.fillStyle = p.color || '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(p.text, A[0], A[1] + size * .04);
  },
  wire(c, p, t, U, k, A, B, F, pts) {
    c.strokeStyle = p.color || '#cfd8e3'; c.lineWidth = (p.lw || 6) * U; c.lineJoin = 'round'; c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.stroke();
    if (p.flow) { // moving charge dots
      const seg = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); tot += d; }
      const gap = 60 * U, off = (t * (p.speed ?? 120) * U) % gap; c.fillStyle = p.dot || '#ffd23f';
      for (let s = off; s < tot; s += gap) { let acc = 0; for (let i = 0; i < seg.length; i++) { if (s <= acc + seg[i]) { const f = (s - acc) / seg[i]; c.beginPath(); c.arc(lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f), 7 * U, 0, 7); c.fill(); break; } acc += seg[i]; } }
    }
  },
};
export function txt(c, s, x, y, size, color, F, maxW) { c.font = `800 ${size}px ${F}`; c.fillStyle = color; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, x, y, maxW); }
export const PART_NAMES = [...Object.keys(PARTS), ...Object.keys(SPANS)];
