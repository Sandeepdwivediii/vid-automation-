// Life layer: reusable systems that make every blocky shot feel directed and alive without per-script work.
//   • organic idle (breathing, weight shift, glances) and talk gestures
//   • attention: bystanders look at whoever matters right now (speaker > event subject > camera subject)
//   • reactions: small flinch when something big happens near you (impacts, pops, stamps, slams)
//   • atmosphere: light motes / fireflies / interior dust, birds in the sky, drifting clouds, swaying trees
//   • director: default camera moves and angles vary from shot to shot (explicit story values always win)
// All deterministic in t (no Math.random), cheap enough to run per frame.
import * as THREE from 'three';
import { clamp, lerp, inv, E, V, rng, noise1 } from './util.js';

// ---------------------------------------------------------------- poses
export function idleLife(t, ph) {
  const br = Math.sin(t * 1.9 + ph);                              // breathing ~ 18/min
  const shift = noise1(t * .23 + ph * 3, ph);                     // slow weight shift
  const look = noise1(t * .37 + ph * 5, ph + 2);                  // wandering gaze
  const glance = Math.pow(Math.max(0, Math.sin(t * .29 + ph * 7)), 18); // rare deliberate glance
  return { up: [.018 * br + .01, .05 * shift, .025 * shift], hipDY: .012 * br, neck: [.04 * noise1(t * .31 + ph, 7) - .02 * br, .16 * look + .35 * glance * Math.sign(Math.sin(ph * 11)), .03 * shift],
           aL: [.04 * noise1(t * .5 + ph, 3), 0, .08 + .025 * br - .02 * shift], aR: [.04 * noise1(t * .5 + ph, 4), 0, -.08 - .025 * br - .02 * shift] };
}
export function talkGesture(t, ph) {
  const a = noise1(t * 1.6 + ph, 11), b = noise1(t * 1.3 + ph * 2, 13), beat = Math.pow(Math.abs(Math.sin(t * 3.1 + ph)), 6);
  return { aL: [-.45 - .35 * Math.max(0, a) - .25 * beat, -.25 * b, .25 + .1 * b], aR: [-.5 - .35 * Math.max(0, -a) - .2 * beat, .25 * b, -.25 - .1 * a],
           up: [.03 * beat, .06 * a, 0], neck: [-.05 * beat, .08 * b, .04 * a] };
}
export function flinch(lt, s = 1) {      // 0..0.5 s
  const k = Math.sin(clamp(lt / .5) * Math.PI) * s;
  return { up: [-.14 * k, 0, 0], neck: [-.12 * k, 0, 0], aL: [-.5 * k, 0, .35 * k], aR: [-.5 * k, 0, -.35 * k], hipDY: .08 * k };
}

// ---------------------------------------------------------------- attention + reactions
const wrap = d => ((d + 540) % 360) - 180;
export function yawTo(from, to) { return Math.atan2(to.x - from.x, to.z - from.z) * 180 / Math.PI; }

// Beats: moments that grab attention, with a source actor or position. Built once per shot.
export function shotBeats(sh, T) {
  const out = [];
  for (const [name, A] of Object.entries(sh.actors)) {
    for (const v of A.vis) if (v.pop) out.push({ t: v.t, who: name, s: .8 });
    for (const g of A.grows) out.push({ t: g.t0, who: name, s: .7 });
    for (const a of A.acts) if (['slam', 'jump', 'fall', 'faint', 'spin', 'panic', 'scared', 'cheer'].includes(a.n)) out.push({ t: a.t0, who: name, s: a.n === 'cheer' ? .3 : .8 });
  }
  for (const f of sh.fx) {
    if ((f.shake != null && (f.shake === true || f.shake >= .08)) || f.stamp != null) out.push({ t: f._t, who: f.on || null, s: 1 });
    if (f.say != null && f.on) out.push({ t: f._t, who: f.on, s: 0, talk: f.dur ?? 1.4 });
  }
  if (sh.cam.crash) out.push({ t: T(sh.cam.crash.at, sh) + (sh.cam.crash.dur ?? .36), who: null, s: .6 });
  return out.sort((a, b) => a.t - b.t);
}
// who should everyone look at, at time t?  (talker > recent event subject > camera subject)
export function focusAt(sh, t) {
  for (const [name, A] of Object.entries(sh.actors)) if (A.acts.some(a => (a.n === 'talk' || a.p?.talkFocus) && t >= a.t0 && t <= a.t0 + a.dur)) return name;
  for (const b of sh.beats) if (b.who && b.talk && t >= b.t && t <= b.t + b.talk) return b.who;
  let best = null; for (const b of sh.beats) if (b.who && t >= b.t && t <= b.t + 1.4) best = b.who;
  if (best) return best;
  const on = sh.cam.on; if (typeof on === 'string' && sh.actors[on]) return on;
  if (Array.isArray(on) && typeof on[0] === 'string' && sh.actors[on[0]]) return on[0];
  return null;
}
// smoothed neck yaw (radians) for actor A toward the focus; null when there is nothing to look at
export function gazeYaw(A, name, sh, t, posOf, myYaw) {
  let acc = 0, n = 0;
  for (const dt of [0, .08, .16, .26, .38]) {                       // trailing average = natural head turn lag
    const f = focusAt(sh, t - dt); if (!f || f === name || !sh.actors[f]) continue;
    const me = posOf(A), them = posOf(sh.actors[f]); if (me.distanceTo(them) < .3) continue;
    acc += clamp(wrap(yawTo(me, them) - (myYaw ?? A.yaw)), -70, 70); n++;
  }
  return n ? (acc / n) * Math.PI / 180 * .85 : null;
}
export function reactionAt(A, name, sh, t, posOf) {
  for (const b of sh.beats) {
    if (!b.s || b.who === name || t < b.t || t > b.t + .5) continue;
    const src = b.who && sh.actors[b.who] ? posOf(sh.actors[b.who]) : null;
    const d = src ? posOf(A).distanceTo(src) : 3; if (d > 9) continue;
    return flinch(t - b.t, b.s * clamp(1.2 - d / 9));
  }
  return null;
}

// ---------------------------------------------------------------- director: default camera variety
const MOVES_SOLO = ['push', 'orbit-right', 'push', 'crane-up', 'orbit-left', 'push', 'pull'];
const MOVES_GROUP = ['push', 'crane-up', 'push', 'pull', 'push', 'crane-down'];
export function direct(SHOTS) {
  SHOTS.forEach((sh, i) => {
    const c = sh.cam; if (c.raw) return;
    const on = c.on ?? Object.keys(sh.actors)[0]; const names = (Array.isArray(on) && typeof on[0] === 'string' ? on : [on]).filter(n => sh.actors[n]);
    const solo = names.length === 1, facing = solo && Math.abs(((sh.actors[names[0]].yaw + 540) % 360) - 180) < 40;
    if (c.move == null && !c.whip && !c.crash) {
      const list = solo && facing ? MOVES_SOLO : MOVES_GROUP;
      c.move = i === SHOTS.length - 1 ? 'pull' : i === 0 ? 'push' : list[(i * 3 + (sh.lines_?.length || 0)) % list.length];
      if (i === 0) { c.amount = c.amount ?? .34; c.ease = c.ease ?? 'out'; }   // hook: a quicker, bigger push in the first seconds
      if (c.move.startsWith('orbit')) c.amount = c.amount ?? .2; if (c.move.startsWith('crane')) c.amount = c.amount ?? .22; if (c.move === 'pull') c.amount = c.amount ?? .18;
      c._auto = true;
    }
    if (c.side == null && c.from == null) c.side = solo && facing ? (i % 2 ? -12 : 12) : (i % 2 ? -6 : 6);   // alternate sides cut to cut; gentler when people face each other
  });
}
// subtle organic drift for every non-handheld shot (no frame is ever perfectly static)
export function breathe(F, t, seed = 0) {
  const a = F.S * .006; F.pos.x += noise1(t * .45, seed + 1) * a; F.pos.y += noise1(t * .38, seed + 2) * a * .6; F.look.x += noise1(t * .3, seed + 3) * a * .3;
}

// ---------------------------------------------------------------- atmosphere
export function makeAtmosphere(scene, SCALE) {
  const N = 360, r = rng(4242), base = new Float32Array(N * 3), pos = new Float32Array(N * 3), ph = new Float32Array(N);
  for (let i = 0; i < N; i++) { base[i * 3] = (r() - .5) * 2; base[i * 3 + 1] = r(); base[i * 3 + 2] = (r() - .5) * 2; ph[i] = r() * 100; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.4, 'rgba(255,255,255,.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); return t; })();
  const mat = new THREE.PointsMaterial({ size: .09, map: dot, transparent: true, depthWrite: false, opacity: .5, color: '#fff2c8', sizeAttenuation: true, blending: THREE.AdditiveBlending, fog: false });
  const motes = new THREE.Points(geo, mat); motes.frustumCulled = false; motes.renderOrder = 5; scene.add(motes);
  // birds: simple flapping V shapes far away
  const birds = new THREE.Group(); scene.add(birds); const bm = new THREE.MeshBasicMaterial({ color: '#1d2333', fog: false, side: THREE.DoubleSide });
  for (let i = 0; i < 5; i++) { const b = new THREE.Group(); for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(1.6, .25), bm); w.position.x = s * .8; const p = new THREE.Group(); p.add(w); p.userData.s = s; b.add(p); } b.userData.ph = r() * 50; b.userData.h = 26 + r() * 14; b.userData.z = -70 - r() * 50; b.userData.sp = 5 + r() * 3; birds.add(b); }
  return {
    update(t, { set, mood, look, S }) {
      const outdoor = !set.interior && !set.noSky;
      // motes: a box around what the camera looks at; scale with shot size
      const R = clamp(S * .75, 3, 16), Hh = clamp(S * .9, 3, 14);
      const kind = mood === 'night' ? (outdoor ? 'firefly' : 'dust') : 'mote';
      mat.color.set(kind === 'firefly' ? '#d8ff7a' : mood === 'sunset' ? '#ffc890' : '#fff4d6');
      mat.size = (kind === 'firefly' ? .16 : .07) * clamp(S / 8, .6, 2.2);
      mat.opacity = kind === 'firefly' ? .9 : set.interior ? .28 : mood === 'sunset' ? .38 : .22;
      const count = kind === 'firefly' ? 70 : set.interior ? 110 : 120;
      for (let i = 0; i < N; i++) {
        const k = i * 3;
        if (i >= count) { pos[k + 1] = -999; continue; }
        const p = ph[i], sp = kind === 'firefly' ? .5 : .12;
        pos[k] = look.x + base[k] * R + noise1(t * sp + p, 1) * 1.2;
        pos[k + 1] = Math.max(.2, look.y - Hh * .3 + base[k + 1] * Hh + noise1(t * sp * .8 + p, 2) * .8 + (kind === 'mote' ? ((t * .05 + p) % 1) * .4 : 0));
        pos[k + 2] = look.z + base[k + 2] * R + noise1(t * sp * .9 + p, 3) * 1.2;
      }
      geo.attributes.position.needsUpdate = true; motes.visible = true;
      // birds only outdoors in daylight / sunset
      birds.visible = outdoor && mood !== 'night';
      if (birds.visible) birds.children.forEach((b, i) => {
        const u = b.userData, x = ((t * u.sp + u.ph * 7) % 160) - 80;
        b.position.set(look.x + x, u.h + Math.sin(t * .7 + u.ph) * 1.5, look.z + u.z); b.rotation.y = Math.PI / 2;
        const flap = Math.sin(t * 9 + u.ph) * .6; b.children.forEach(p => p.rotation.x = p.userData.s * flap);
      });
    },
  };
}
export function sway(groups, t) {
  for (const g of groups) { if (!g.parent?.visible) continue; const p = g.userData.swayPh ?? (g.userData.swayPh = (g.position.x * 1.7 + g.position.z * 2.3) % 6.28); g.rotation.z = .018 * Math.sin(t * 1.1 + p) + .008 * Math.sin(t * 2.7 + p * 2); g.rotation.x = .012 * Math.sin(t * .9 + p * 1.3); }
}
