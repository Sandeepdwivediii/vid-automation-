// Minimal TopoJSON decoder + Web-Mercator projection + map layer.
// Data: Natural Earth 1:110m via world-atlas@2.0.2 (ISC; Natural Earth is public domain).
import { clamp, lerp, E, css, shade, mix } from './util.js';

let WORLD = null; // [{name, rings:[[ [lon,lat],... ]]}]
export async function loadWorld(url = '/engines/motion/data/countries-110m.json') {
  if (WORLD) return WORLD;
  const topo = await (await fetch(url)).json();
  const { scale: [sx, sy], translate: [tx, ty] } = topo.transform;
  const arcs = topo.arcs.map(a => { let x = 0, y = 0; return a.map(([dx, dy]) => { x += dx; y += dy; return [x * sx + tx, y * sy + ty]; }); });
  const arc = i => i >= 0 ? arcs[i] : arcs[~i].slice().reverse();
  const ring = ids => { const pts = []; ids.forEach((id, k) => { const a = arc(id); pts.push(...(k ? a.slice(1) : a)); }); return pts; };
  WORLD = topo.objects.countries.geometries.map(g => {
    const polys = g.type === 'Polygon' ? [g.arcs] : g.type === 'MultiPolygon' ? g.arcs : [];
    return { name: g.properties?.name || '', rings: polys.flatMap(p => p.map(ring)) };
  });
  return WORLD;
}
export const countryNames = () => (WORLD || []).map(c => c.name);

const R = Math.PI / 180;
const merc = (lon, lat) => [lon / 360 + .5, .5 - Math.log(Math.tan(Math.PI / 4 + clamp(lat, -84, 84) * R / 2)) / (2 * Math.PI)];

// view: {center:[lon,lat], zoom}. zoom 1 => full world width spans frame width.
export function projector(view, W, H) {
  const [cx, cy] = merc(view.center[0], view.center[1]); const k = W * view.zoom;
  return (lon, lat) => { const [x, y] = merc(lon, lat); return [(x - cx) * k + W / 2, (y - cy) * k + H / 2]; };
}
function lerpView(a, b, t) {
  // interpolate zoom geometrically for a natural fly-in
  return { center: [lerp(a.center[0], b.center[0], t), lerp(a.center[1], b.center[1], t)], zoom: Math.exp(lerp(Math.log(a.zoom), Math.log(b.zoom), t)) };
}

const STYLES = {
  parchment: { ocean: '#d9c9a3', land: '#efe3c6', border: '#8c7550', hl: '#b3412f', ink: '#3a2a18', grat: 'rgba(90,70,40,.18)' },
  dark: { ocean: '#0b1424', land: '#1d2a40', border: '#40567a', hl: '#ffb400', ink: '#f1ede4', grat: 'rgba(120,150,200,.12)' },
  clean: { ocean: '#cfe3f2', land: '#f7f7f2', border: '#9aa9b8', hl: '#e4572e', ink: '#1d2533', grat: 'rgba(40,80,120,.10)' },
};

export function drawMap(ctx, L, lt, sdur, W, H, U, warn, fontBody) {
  if (!WORLD) { warn('map data not loaded'); return; }
  const st = { ...(STYLES[L.style] || STYLES.dark), ...(L.colors || {}) };
  const p = L.to ? E.ioC(clamp((lt - (L.moveAt ?? 0)) / (L.moveDur ?? sdur * .8))) : 0;
  const view = L.to ? lerpView({ center: L.center, zoom: L.zoom }, { center: L.to.center || L.center, zoom: L.to.zoom || L.zoom }, p) : { center: L.center || [0, 20], zoom: L.zoom || 1 };
  const P = projector(view, W, H);
  ctx.fillStyle = st.ocean; ctx.fillRect(-W, -H, W * 3, H * 3);
  if (L.graticule !== false) {
    ctx.strokeStyle = st.grat; ctx.lineWidth = 1.2 * U;
    for (let lon = -180; lon <= 180; lon += 15) { ctx.beginPath(); for (let lat = -80; lat <= 80; lat += 5) { const [x, y] = P(lon, lat); lat === -80 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); } ctx.stroke(); }
    for (let lat = -75; lat <= 75; lat += 15) { ctx.beginPath(); const [x0, y0] = P(-180, lat), [x1] = P(180, lat); ctx.moveTo(x0, y0); ctx.lineTo(x1, y0); ctx.stroke(); }
  }
  const hl = new Map((L.highlight || []).map(h => [h.name, h]));
  for (const n of hl.keys()) if (!WORLD.some(c => c.name === n)) warn(`map: unknown country "${n}"`);
  const pathOf = (c) => { ctx.beginPath(); for (const r of c.rings) { let prevX = null; r.forEach(([lon, lat], i) => { const [x, y] = P(lon, lat); if (i === 0 || (prevX !== null && Math.abs(x - prevX) > W * view.zoom * .5)) ctx.moveTo(x, y); else ctx.lineTo(x, y); prevX = x; }); ctx.closePath(); } };
  ctx.lineJoin = 'round';
  for (const c of WORLD) {
    pathOf(c); const h = hl.get(c.name);
    let fill = st.land;
    if (h) { const k = E.outC(clamp((lt - (h.at ?? 0)) / .6)); const pulse = h.pulse ? .12 * Math.sin(lt * 4) : 0; fill = css(mix(st.land, h.color || st.hl, clamp(k * (.85 + pulse)))); }
    ctx.fillStyle = Array.isArray(fill) ? css(fill) : fill; ctx.fill();
    ctx.strokeStyle = st.border; ctx.lineWidth = (h ? 2.2 : 1) * U; ctx.stroke();
  }
  // routes: progressive draw along polyline
  for (const r of L.routes || []) {
    const k = clamp((lt - (r.at ?? 0)) / (r.dur ?? 2)); if (k <= 0) continue;
    const pts = densify(r.path).map(([lo, la]) => P(lo, la)); const n = Math.max(2, Math.floor(pts.length * E.ioQ(k)));
    ctx.save(); ctx.strokeStyle = r.color || st.hl; ctx.lineWidth = (r.width || 6) * U; ctx.lineCap = 'round';
    if (r.dashed) ctx.setLineDash([14 * U, 12 * U]);
    ctx.shadowColor = 'rgba(0,0,0,.35)'; ctx.shadowBlur = 6 * U;
    ctx.beginPath(); pts.slice(0, n).forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke();
    const [hx, hy] = pts[n - 1]; ctx.setLineDash([]); ctx.fillStyle = r.color || st.hl; ctx.beginPath(); ctx.arc(hx, hy, (r.width || 6) * 1.6 * U, 0, 7); ctx.fill(); ctx.restore();
  }
  for (const m of L.markers || []) {
    const k = E.outBack(clamp((lt - (m.at ?? 0)) / .5)); if (k <= 0) continue;
    const [x, y] = P(m.lon, m.lat); const r = (m.size || 14) * U * k;
    ctx.save(); ctx.fillStyle = css(m.color || st.hl, .25); ctx.beginPath(); ctx.arc(x, y, r * (2 + .4 * Math.sin(lt * 5)), 0, 7); ctx.fill();
    ctx.fillStyle = m.color || st.hl; ctx.strokeStyle = '#fff'; ctx.lineWidth = 3 * U; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); ctx.stroke();
    if (m.label) { ctx.globalAlpha = clamp(k); label(ctx, m.label, x, y - r - 18 * U, (m.labelSize || 40) * U, st.ink, st.land, fontBody); }
    ctx.restore();
  }
  for (const l of L.labels || []) {
    const k = clamp((lt - (l.at ?? 0)) / .5); if (k <= 0) continue; const [x, y] = P(l.lon, l.lat);
    ctx.save(); ctx.globalAlpha = k; label(ctx, l.text, x, y, (l.size || 40) * U, st.ink, null, fontBody, l.italic); ctx.restore();
  }
}
function densify(path) { const out = []; for (let i = 0; i < path.length - 1; i++) { const [a, b] = [path[i], path[i + 1]]; const n = 24; for (let k = 0; k < n; k++) out.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)]); } out.push(path[path.length - 1]); return out; }
function label(ctx, text, x, y, size, ink, bg, font, italic) {
  ctx.font = `${italic ? 'italic ' : ''}800 ${size}px ${font}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  if (bg) { const w = ctx.measureText(text).width + size * .8; ctx.fillStyle = css(bg, .92); ctx.beginPath(); ctx.roundRect(x - w / 2, y - size * .7, w, size * 1.4, size * .35); ctx.fill(); }
  else { ctx.lineWidth = size * .18; ctx.strokeStyle = 'rgba(0,0,0,.0)'; }
  ctx.fillStyle = ink; ctx.fillText(text, x, y);
}
