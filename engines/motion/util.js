// Shared deterministic helpers for the motion engine (no Math.random anywhere).
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const inv = (a, b, x) => clamp((x - a) / (b - a || 1e-9));
export const E = {
  lin: t => t,
  inQ: t => t * t,
  outQ: t => 1 - (1 - t) * (1 - t),
  ioQ: t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2,
  outC: t => 1 - Math.pow(1 - t, 3),
  ioC: t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
  outBack: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
  outElastic: t => t === 0 || t === 1 ? t : Math.pow(2, -10 * t) * Math.sin((t * 10 - .75) * (2 * Math.PI) / 3) + 1,
};
export function hashStr(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
export function rng(seed) { let a = (typeof seed === 'string' ? hashStr(seed) : seed >>> 0) || 1; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// 1-D value noise, smooth, deterministic
export function noise1(x, seed = 0) {
  const h = n => { let v = Math.sin(n * 127.1 + seed * 311.7) * 43758.5453; return v - Math.floor(v); };
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u);
}
export function fbm(x, seed = 0, oct = 4) { let s = 0, a = .5, f = 1, n = 0; for (let o = 0; o < oct; o++) { s += a * noise1(x * f, seed + o * 17); n += a; a *= .5; f *= 2.03; } return s / n; }
// colour helpers
export function rgb(c) {
  if (Array.isArray(c)) return c;
  c = String(c || '#000').trim();
  if (c[0] === '#') { let h = c.slice(1); if (h.length === 3) h = h.split('').map(x => x + x).join(''); const n = parseInt(h.slice(0, 6), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
  const m = c.match(/\d+(\.\d+)?/g); return m ? m.slice(0, 3).map(Number) : [0, 0, 0];
}
export const css = (c, a = 1) => { const [r, g, b] = rgb(c); return `rgba(${r | 0},${g | 0},${b | 0},${a})`; };
export const mix = (c1, c2, t) => { const a = rgb(c1), b = rgb(c2); return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)]; };
export const shade = (c, f) => f >= 0 ? mix(c, '#ffffff', f) : mix(c, '#000000', -f);
// *highlight* markup -> [{w, hl}]
export function parseMarkup(text) {
  // punctuation directly after a closing '*' (e.g. "*fumes*?") is glued to the previous word, not spaced
  const out = []; let hl = false, glue = false;
  for (const tok of String(text).split(/(\*)/)) {
    if (tok === '*') { hl = !hl; continue; }
    tok.split(/(\s+)/).forEach((p, i) => { if (!p) return; if (/^\s+$/.test(p)) { glue = false; return; } if (glue && i === 0 && out.length) out[out.length - 1].w += p; else out.push({ w: p, hl }); glue = true; });
  }
  return out;
}
export const plain = t => String(t || '').replace(/\*/g, '');
