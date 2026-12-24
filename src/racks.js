// Weapons that lie about, waiting for somebody: in an open case when they were put there, on the ground when they were dropped.
import * as T from 'three'; import { S } from './state.js'; import { A, prims, pbr } from './assets.js'; import { cast, uncast } from './gl.js'; import { height } from './terrain.js'; import { floorAt, W } from './world.js'; import { play } from './audio.js'; import { ARMS } from './arms.js'; import { clamp, R, TAU } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), list = []; let M = null; export const D = { list };
const PLACE = {                                                          // by level and, on the beach, by which way time runs: [what, x, z, heading, how high to look for the floor from]
  forward: [['mk22', 7.6, 33.6, 74], ['mk22', 2.6, 152.9, 0, 7.5]],
  beach: [['mk22', 10.4, 131.8, 200], ['mk22', 2.6, 152.9, 0, 7.5], ['mk22', 7.6, 33.6, 74]], sandwich: [['mk22', 4.4, -106.2, 200]], ship: [['mk22', 6.6, -65.6, 10, 16]], bomb: [['mk22', 15.2, -114.2, 160]], port: [['mk22', -44.6, -41.2, 120]], ash: [['mk22', 33.9, 19.6, -148]]
};
function mats() { return M ||= { shell: pbr({ c: [.10, .105, .075], r: .62, spec: .5 }), foam: pbr({ c: [.018, .018, .019], r: .96, spec: .15 }), metal: pbr({ c: [.36, .35, .32], r: .42, m: .7 }) } }
/** one box after another into a single mesh */
function boxes(l) { const P = [], N = [], U = [], I = []; for (const [x, y, z, a, b, c, rx = 0, py = 0, pz = 0] of l) { const g = new T.BoxGeometry(a, b, c); g.translate(x, y, z); if (rx) { g.translate(0, -py, -pz); g.rotateX(rx); g.translate(0, py, pz) } const o = P.length / 3; P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); U.push(...g.attributes.uv.array); for (const i of g.index.array) I.push(i + o) } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I); return g }
/** the case: long along x, its lid thrown back */
function chest(L) {
  const m = mats(), w = .46, h = .10, t = .018, a = 1.92, lid = [], g = new T.Group(), add = (geo, mat) => { const q = new T.Mesh(geo, mat); cast(q, 1); g.add(q) }; const l = L / 2, rib = []; for (let i = -3; i <= 3; i++) rib.push([i * L / 7.6, h / 2, w / 2 + .004, .05, h * .92, .012]);
  add(boxes([[0, t / 2, 0, L, t, w], [0, h / 2, w / 2 - t / 2, L, h, t], [0, h / 2, -w / 2 + t / 2, L, h, t], [l - t / 2, h / 2, 0, t, h, w], [-l + t / 2, h / 2, 0, t, h, w], ...rib, ...[[0, h + t / 2, 0, L, t, w], [0, h + .03, w / 2 - t / 2, L, .06, t], [0, h + .03, -w / 2 + t / 2, L, .06, t], [l - t / 2, h + .03, 0, t, .06, w], [-l + t / 2, h + .03, 0, t, .06, w]].map(b => [b[0], b[1] === h + t / 2 ? h + .06 : b[1], b[2], b[3], b[4], b[5], -a, h, -w / 2])]), m.shell);
  add(boxes([[0, .040, 0, L - .05, .046, w - .05], [0, h + .034, 0, L - .05, .034, w - .05, -a, h, -w / 2]]), m.foam); add(boxes([-.36, 0, .36].flatMap(x => [[x * L, h * .8, w / 2 + .012, .05, .05, .014], [x * L, h, -w / 2 - .006, .07, .022, .022]])), m.metal); return g;
}
/** put one down. o: { y, yaw (degrees), box, ammo, res } */
export function place(id, x, z, o = {}) { const y = o.y ?? (W.floors ? floorAt(x, z, o.top ?? 1e3) : height(x, z)), e = { id, p: V(x, y, z), yaw: (o.yaw || 0) * Math.PI / 180, box: !!o.box, ammo: o.ammo ?? ARMS[id].mag, res: o.res ?? ARMS[id].res, g: null, keep: !!o.keep, tilt: o.tilt || 0 }; list.push(e); show(e); return e }
function show(e) {
  if (e.g || !A.models[e.id]) return; const b = A.models[e.id].bb, g = e.g = new T.Group(), gun = e.gun = new T.Group(), mz = (b[2] + b[5]) / 2, my = (b[1] + b[4]) / 2; for (const p of prims(e.id, 1)) { const m = new T.Mesh(p.geo, p.mat); m.position.set(0, -my, -mz); gun.add(m); cast(m, 1) }
  gun.rotation.set(0, -Math.PI / 2, Math.PI / 2, 'YXZ'); if (e.box) { g.add(chest(b[5] - b[2] + .14)); gun.position.set(0, .086, .01) } else gun.position.set(0, Math.max(b[3], -b[0]) * .55, 0); g.add(gun); g.position.copy(e.p); g.rotation.set(e.tilt, e.yaw, 0, 'YXZ'); S.scene.add(g);
}
/** the models have arrived */ export const ready = () => { for (const e of list) show(e) };
function gone(e) { e.g?.traverse(o => { if (o.isMesh) uncast(o) }); if (e.g) S.scene.remove(e.g); list.splice(list.indexOf(e), 1) }
/** somebody let go of his */
export function drop(w, p, yaw) { const a = R() * TAU; place(w.id, p.x + Math.cos(a) * .5, p.z + Math.sin(a) * .5, { y: floorAt(p.x, p.z, p.y + .3), yaw: yaw * 180 / Math.PI + R.r(-60, 60), ammo: w.ammo, res: w.res }) }
/** within reach: [words, what taking it does] */
export function near(p, who) { let b = null, m = 2.1; for (const e of list) { if (!e.g || e.empty) continue; const d = e.p.distanceTo(p); if (d < m) { m = d; b = e } } if (!b) return null; const w = who.w[2], same = w.own && w.id === b.id; if (same && w.res >= ARMS[b.id].res && w.ammo >= w.mag) return null; return [same ? 'Take the rounds' : `Take the ${ARMS[b.id].name.split('  ')[0]}`, () => { play('pickup', -4); if (same) { const n = Math.min(b.ammo + b.res, ARMS[b.id].res - w.res); w.res += n } else who.give(b.id, b.ammo, b.res); if (b.box) { b.gun.visible = false; for (const o of b.gun.children) uncast(o); b.empty = true } else gone(b) }] }
/** what there is on this level */
export function stock(id) { for (const e of list.slice()) gone(e); for (const [w, x, z, yaw, top] of PLACE[id] || []) place(w, x, z, { yaw, box: true, ...(top ? { y: floorAt(x, z, top) } : {}) }) }
/** a small mark over each, once you are near enough to care */
export function marks(x, W_, H, cam, p) {
  if (S.scope) return; for (const e of list) { if (!e.g || e.empty) continue; const d = e.p.distanceTo(cam.position); if (d > 34 || d < 1.6) continue; const v = V(e.p.x, e.p.y + .55, e.p.z), z = v.clone().applyMatrix4(cam.matrixWorldInverse).z; if (z > 0) continue; v.project(cam); const X = (v.x + 1) / 2 * W_, Y = (1 - v.y) / 2 * H; if (p.ads > .5 && Math.hypot(X - W_ / 2, Y - H / 2) < 90) continue; x.save(); x.globalAlpha = clamp((34 - d) / 8, 0, 1) * .92; x.textAlign = 'center'; x.shadowColor = 'rgba(0,0,0,.85)'; x.shadowBlur = 4; x.strokeStyle = x.fillStyle = '#ffcf5e'; x.lineWidth = 1.8; x.beginPath(); x.moveTo(X - 13, Y); x.lineTo(X + 13, Y); x.moveTo(X - 13, Y); x.lineTo(X - 13, Y + 4); x.lineTo(X - 7, Y + 1); x.moveTo(X - 3, Y - 4); x.lineTo(X + 5, Y - 4); x.stroke(); x.font = '600 14px "Barlow Condensed",sans-serif'; x.fillText(ARMS[e.id].name.split('  ')[0], X, Y - 11); x.restore() }
}
