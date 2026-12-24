// Plastic explosive. You throw a brick and it stays where it lands: on a wall, a car, the ground. They all go together when you press the key, and a house with four of them in the right places is not a house any more.
import * as T from 'three'; import { S } from './state.js'; import { cast, uncast } from './gl.js'; import { pbr } from './assets.js'; import { boxGeo, W, ray, hit, floorAt } from './world.js'; import * as FX from './fx.js'; import * as M from './men.js'; import { play3, playD } from './audio.js'; import { mine } from './score.js'; import { R, clamp } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), q0 = new T.Quaternion(), q1 = new T.Quaternion(), a = V(); export const list = [], FULL = 6, INFO = { name: 'C4', mag: 6, res: 0 }; let geo = null, mat = null;
const bx = (x, y, z, a_, b, c, u = 1, r = 0) => ({ m: new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromAxisAngle(V(0, 1, 0), r), V(1, 1, 1)), s: [a_, b, c], uv: u });
/** one brick, its back on the xz plane: olive wrapper, black tape, a small receiver with a light on it. sh: how far a shadow is worth casting */
export function brick(sh = 0) {
  if (!geo) { geo = [boxGeo([bx(0, .017, 0, .084, .017, .030)]), boxGeo([bx(-.038, .0172, 0, .011, .0180, .0308), bx(.046, .0172, 0, .010, .0180, .0308), bx(.004, .041, 0, .028, .0075, .019), bx(.030, .060, -.012, .0014, .024, .0014), bx(-.030, .040, .004, .010, .004, .008)]), boxGeo([bx(.012, .0495, .006, .0042, .0018, .0042)]), boxGeo([bx(-.012, .0346, .0302, .024, .0002, .0006, 1), bx(-.012, .0346, 0, .021, .0004, .012, 1)])]; mat = [pbr({ c: [.215, .225, .125], r: .62, spec: .5 }), pbr({ c: [.020, .020, .022], r: .42, spec: .6 }), pbr({ c: [.2, .01, .01], r: .4, e: [9, .35, .18] }), pbr({ c: [.62, .60, .50], r: .8 })] }
  const g = new T.Group(); geo.forEach((k, i) => { const m = new T.Mesh(k, mat[i]); if (sh && i < 2) cast(m, sh); g.add(m); if (i === 2) g.userData.led = m }); return g;
}
/** p: where it leaves the hand, q: how it lies, v: how fast */
export function toss(p, q, v) { const o = brick(1); o.position.copy(p); if (q) o.quaternion.copy(q); S.scene.add(o); const c = { o, p: o.position, v, w: V(R.r(-9, 9), R.r(-4, 4), R.r(-9, 9)), stuck: false, t: 0, n: V(0, 1, 0), on: null, r: V() }; list.push(c); return c }
function gone(c) { S.scene.remove(c.o); c.o.traverse(o => { if (o.isMesh) uncast(o) }); const i = list.indexOf(c); if (i >= 0) list.splice(i, 1) }
export const clear = () => { for (const c of list.slice()) gone(c); going.length = 0 };
/** it takes hold: flat against what it met */
function stick(c, p, n, ref) { c.stuck = true; c.n.copy(n); c.p.copy(p).addScaledVector(n, .002); q0.setFromUnitVectors(UP, n); c.o.quaternion.copy(q0).multiply(q1.setFromAxisAngle(UP, R.r(-.5, .5) + (Math.abs(n.y) < .5 ? 0 : S.player.yaw))); c.on = ref?.pos && ref.yaw !== undefined && ref.alive ? ref : null; if (c.on) { const y = c.on.yaw; a.copy(c.p).sub(c.on.pos); c.r.set(a.x * Math.cos(y) - a.z * Math.sin(y), a.y, a.x * Math.sin(y) + a.z * Math.cos(y)); c.y0 = y; c.q0 = c.o.quaternion.clone() } play3('slap', p, 0, R.r(.9, 1.05), 60, 6); play3('arm_click', p, -4, 1.3, 40, 5, .12) }
export function tick(dt) {
  for (let i = list.length - 1; i >= 0; i--) {
    const c = list[i]; c.t += dt; c.o.userData.led.visible = !c.stuck || (S.clock + c.t0 || 0) % .9 < .12 || Math.sin(S.clock * 7 + i) > .8;
    if (!c.stuck) { const h = Math.min(dt, .033), l = c.v.length() * h; a.copy(c.v).normalize(); if (l > 1e-5 && ray(c.p, a, l + .03)) { const n = hit.n.clone(), ref = hit.ref, p = hit.p.clone(); stick(c, p, n, ref); continue } c.p.addScaledVector(c.v, h); c.v.y -= 9.8 * h; c.o.rotateX(c.w.x * h); c.o.rotateZ(c.w.z * h); if (c.p.y < -30) { gone(c); continue } const f = floorAt(c.p.x, c.p.z, c.p.y); if (c.p.y < f) stick(c, a.set(c.p.x, f, c.p.z).clone(), UP, null); continue }
    if (c.on) { if (!c.on.alive) { c.on = null } else { const y = c.on.yaw, s = Math.sin(y), k = Math.cos(y); c.p.set(c.on.pos.x + c.r.x * k + c.r.z * s, c.on.pos.y + c.r.y, c.on.pos.z - c.r.x * s + c.r.z * k); c.o.quaternion.copy(q0.setFromAxisAngle(UP, y - c.y0)).multiply(c.q0) } continue }
    // the wall it was on is gone: it falls with the rest
    if ((c.ck = (c.ck ?? R()) - dt) < 0) { c.ck = .35; a.copy(c.p).addScaledVector(c.n, .12); if (!ray(a, q3.copy(c.n).negate(), .34)) { c.stuck = false; c.v.set(0, 0, 0) } }
  }
  for (let i = going.length - 1; i >= 0; i--) if ((going[i][0] -= dt) <= 0) { const [, p, n, on] = going[i]; going.splice(i, 1); burst(p, n, on) }
}
const q3 = V(), going = [];
/** all of them, in the order they were put there, one just after the other */
export function blow() { if (!list.length) return 0; const l = list.slice(); l.forEach((c, i) => { going.push([i * .075, c.p.clone(), c.n.clone(), c.on]); gone(c) }); return l.length }
function burst(p, n, on) {
  const by = mine('c4'), q = p.clone().addScaledVector(n, .25), air = Math.abs(n.y) < .6 || p.y > floorAt(p.x, p.z, 1e3) + .6; FX.explosion(q, 1.5, { w: 1.45, by, nodig: air }); playD('explosion_big', q, 8, R.r(.9, 1.04), 1700, 90); FX.trauma.v = Math.min(1, FX.trauma.v + clamp(1 - q.distanceTo(S.cam.position) / 60, 0, .6)); for (const v of W.dyn.slice()) if (v.alive && v.pos.distanceTo(q) < 6) v.damage(v === on ? 420 : 190, q, by); M.blast(q, 7.4, 230, by); W.jolt?.(q, 6, 260, by);
}
/** a crate of them, half unpacked */
export function crate() { const g = new T.Group(), wood = pbr({ c: [.105, .108, .060], r: .8 }), h = .085, w = .19, l = .31, t = .009, m = new T.Mesh(boxGeo([bx(0, t, 0, l, t, w), bx(0, h, w - t, l, h, t), bx(0, h, -w + t, l, h, t), bx(l - t, h, 0, t, h, w), bx(-l + t, h, 0, t, h, w), ...[-.24, .24].flatMap(x => [bx(x, h, w + .005, .018, h, .005), bx(x, h, -w - .005, .018, h, .005)]), ...[-1, 1].map(e => bx(e * (l + .012), h * 1.35, 0, .012, .010, .075))]), wood); g.add(m); cast(m, 1); const fill = new T.Mesh(boxGeo([bx(0, .098, 0, l - .02, .008, w - .02)]), mats_()); g.add(fill); for (let i = 0; i < 11; i++) { const b = brick(0), u = i < 9 ? i : i - 5; b.position.set(-.195 + (u % 3) * .19 + R.r(-.005, .005), .107 + (i > 8 ? .036 : 0), -.108 + (u / 3 | 0) * .105 + R.r(-.006, .006)); b.rotation.y = R.r(-.06, .06) + (i > 8 ? .3 : 0); b.userData.led.visible = false; g.add(b) } return g }
const mats_ = () => pbr({ c: [.36, .30, .20], r: 1 });
