// Explore, aboard the ship. Nothing here has to stay as it is either: the helicopters and the carriers burn, the rails go over the side, and the island, with its bridge, its mast and its funnels, takes two charges at its foot. Then it leans out
// over the edge of the deck, slowly, and goes into the sea. What is part of it is not known while the ship is being built, so it is cut out of the finished steel by where it stands.
import * as T from 'three'; import { S } from '../state.js'; import { D } from '../ruin.js'; import * as FR from '../frail.js'; import * as FX from '../fx.js'; import * as LP from '../lamps.js'; import * as CARS from '../cars.js'; import { play3, playD } from '../audio.js'; import { Shatter } from '../shatter.js'; import { Spray } from './spray.js'; import { cast, uncast } from '../gl.js'; import { R } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), HOLD = 2.6, GREY = [.20, .21, .21], MT = new T.Matrix4(), M2 = new T.Matrix4();
/** the triangles of these meshes whose middle key(x, y, z) has a name for, as shapes of their own: name -> [{ geo, mat }]. The rest stays where it is */
export function takeOut(list, key) {
  const out = new Map(), a = V(), b = V(), c = V(); for (const m of list) {
    const g = m.geometry, P = g.attributes.position; if (!P?.array || Array.isArray(m.material)) continue; m.updateMatrixWorld(true); const W = m.matrixWorld, ix = g.index, n = ix ? ix.count : P.count, rest = [], by = new Map();
    for (let i = 0; i < n; i += 3) { const I = [0, 1, 2].map(k => ix ? ix.getX(i + k) : i + k); a.fromBufferAttribute(P, I[0]); b.fromBufferAttribute(P, I[1]); c.fromBufferAttribute(P, I[2]); a.add(b).add(c).divideScalar(3).applyMatrix4(W); const k = key(a.x, a.y, a.z); if (k === null) { rest.push(...I); continue } let l = by.get(k); if (!l) by.set(k, l = []); l.push(...I) }
    if (!by.size) continue; for (const [k, I] of by) { const at = new Map(), src = [], J = new Uint32Array(I.length); I.forEach((v, j) => { let q = at.get(v); if (q === undefined) { q = src.length; at.set(v, q); src.push(v) } J[j] = q }); const e = new T.BufferGeometry(); for (const [nm, t] of Object.entries(g.attributes)) { const s = t.itemSize, A = new t.array.constructor(src.length * s); src.forEach((v, j) => { for (let q = 0; q < s; q++) A[j * s + q] = t.array[v * s + q] }); e.setAttribute(nm, new T.BufferAttribute(A, s, t.normalized)) } e.setIndex(new T.BufferAttribute(J, 1)); e.applyMatrix4(W); let l = out.get(k); if (!l) out.set(k, l = []); l.push({ geo: e, mat: m.material }) }
    if (rest.length) g.setIndex(new T.BufferAttribute(new Uint32Array(rest), 1)); else { uncast(m); m.removeFromParent() }
  } return out;
}
export class Deck {
  /** list: every mesh of the ship, boxes: what is solid on her, FD: the flight deck, rails: [[x0, z0, x1, z1]…] along its edges, isl: [x0, x1, z0, z1] where the island stands, with: what goes when it goes, lamps: the lights on it */
  constructor(scene, { list, boxes, FD, rails, isl, with: more, lamps }) {
    this.FD = FD; const at = (q, x, z) => { const dx = q[2] - q[0], dz = q[3] - q[1], L = dx * dx + dz * dz, u = Math.max(0, Math.min(1, ((x - q[0]) * dx + (z - q[1]) * dz) / L)); return Math.hypot(x - q[0] - dx * u, z - q[1] - dz * u) }, on = (x, z) => x > isl[0] && x < isl[1] && z > isl[2] && z < isl[3];
    const cut = takeOut(list, (x, y, z) => { if (y < FD + .045) return null; if (on(x, z)) return 'isl'; if (y < FD + 1.25) for (let i = 0; i < rails.length; i++) if (at(rails[i], x, z) < .22) return i; return null });
    // ---- the rails
    rails.forEach((q, i) => { const l = cut.get(i); if (!l) return; const m = l.map(({ geo, mat }) => { const e = new T.Mesh(geo, mat); e.userData.keep = 1; scene.add(e); cast(e, 2); return e }), x = (q[0] + q[2]) / 2, z = (q[1] + q[3]) / 2, b = boxes.filter(b => b.y > FD && b.y < FD + 1.3 && Math.abs(b.x - x) < .35 && Math.abs(b.z - z) < .35); FR.add({ p: [x, FD, z], h: 1.1, r: .3, w: [Math.max(0, Math.abs(q[2] - q[0]) / 2 - .3), Math.max(0, Math.abs(q[3] - q[1]) / 2 - .3)], need: .55, m, b, snd: 'impact_metal', bits: [['stick', GREY, 9, [1.3, .5, 1.2]], ['metal', GREY, 4, [.3, 1, .2]]] }) });
    // ---- the island
    const sh = this.sh = new Shatter(scene, cut.get('isl') || [], { t: 100, th: 0, size: 3.1, tall: 1.1, dur: 11, seed: 77, hinge: { p: [15.7, FD, -3], ax: [.02, 0, -1], k: .86, a0: .035, max: 1.62 }, jit: .7, spin: 4, bounce: .12, heap: 2.2, bulk: .25, dust: 0, surf: 'hard', rubble: false, sea: 0, deep: 3.4, floor: (x, z) => Math.abs(x) < 16 && z < 74 && z > -60 ? FD : 0, solid: boxes.filter(b => b.y - b.hy > FD - .3 && on(b.x, b.z)) });
    for (const m of more) sh.whole.add(m); this.lamps = lamps.map((l, i) => ({ l, p: V(...l.at), off: 2.4 + (i * 7 % 5) * .42, i: -1 })); this.wet = new Spray(); this.mk = -1; const wound = p => this.wound(p);
    const f = this.f = FR.tough({ p: [(isl[0] + isl[1]) / 2 + .1, FD, (isl[2] + isl[3]) / 2], h: 17, r: .5, w: [2.9, 18.6], need: 1.25, hold: HOLD, wound, run: 11, bits: [['metal', GREY, 14, [1.2, 1, .8]], ['glass', [.7, .7, .7], 12, 1]], snd: 'impact_metal', set() { } }); sh.clock = () => f.t0 === undefined ? 99 : 100 + D.t - f.t0 - .4;
  }
  wound(p) { for (let i = 0; i < 6; i++) FX.impact(V(p.x + R.r(-1.4, 1.4), p.y + R.r(-.2, 1.6), p.z + R.r(-1.4, 1.4)), V(-1, .6, 0).normalize(), 'metal'); const q = V(12, this.FD + 8, p.z); play3('impact_metal', q, 6, .45, 400, 30); S.ms?.groan?.(q, 7, R.r(.8, 1)); S.ms?.tell('held', 'The island is holding. Hit it again', 3.6) }
  tick() {
    const f = this.f, u = f.t0 === undefined ? -1 : D.t - f.t0 - .4, up = u <= 0; if (up !== this.up) { this.up = up; if (!up) { if (this.job !== this.sh.last) { this.job = this.sh.last; this.wet.of(this.sh, () => 0, x => x > 16.2); for (const q of this.lamps) q.i = this.sh.nearest(q.p) } } }
    /* the lights on it go along for a while, and then one after the other goes out */ if (!up || this.lit) { for (const q of this.lamps) { const out = !up && u > q.off || !up && u > q.off - .5 && Math.sin(u * 61 + q.off) > .2; LP.out(q.l, out); if (!up && !out) { this.sh.carry(q.i, MT.makeTranslation(q.p.x, q.p.y, q.p.z), M2); const e = M2.elements; LP.move(q.l, e[12], e[13], e[14]) } else if (up) LP.move(q.l, q.p.x, q.p.y, q.p.z) } this.lit = !up } this.wet.hear(u, D.back);
    if (u > 0 && !D.back) { const c = [0, 1.1, 2.2, 3.1, 3.9, 4.6]; for (let i = 0; i < c.length; i++) if (c[i] > this.mk && c[i] <= u) { const q = V(13 + i, this.FD + 9 - i, R.r(-14, 9)); if (i < 4) S.ms?.groan?.(q, 7 + i * .5, R.r(.55, .8)); else playD('collapse', q, 7, R.r(.7, .9), 1300, 100); play3('impact_metal', q, 5, R.r(.32, .5), 600, 50); FX.shake(q, .22 + i * .07, 70) } } this.mk = u
  }
  puffs(o, cp, fw) { this.wet.puffs(o, cp, fw, this.f.t0 === undefined ? -1 : D.t - this.f.t0 - .4) }
}
/** a hull made of a model that stands there already, with the boxes that are there already */
export function alive(g, id, kind, boxes, hp = 420) {
  const p = g.position, v = { pos: p, g, tk: kind, own: boxes }, yaw = g.rotation.y, H = new CARS.Hull({ p: p.clone().add(V(0, 1, 0)), at0: { id, p, yaw }, hp, big: 2, nx: 0, nz: 0, boom() { CARS.cook(p); FX.fire(V(p.x, p.y + 2.4, p.z), 1.6, { life: R.r(40, 70), flame: 1 }); v.at_ = this.at_; CARS.hulk(v) }, back() { g.visible = true } }); H.boxes = boxes; for (const b of boxes) b.ref = H; return H
}
