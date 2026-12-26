// Your own two hands, with nothing to shoot in them. Each goes from hold to hold: a hold is a shape, a way it is turned and where the wrist is, worked out afresh every frame from the
// thing that is held, so a hand never slides on what it carries. Everything is in the frame of whatever `g` hangs in: x to your right, y up, z toward you.
import * as T from 'three'; import { ArmRig, shapeOf, landmarksOf } from './rig.js'; import { ARM, MATS, bones } from './stuff.js'; import { cast } from '../gl.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), UP = V(0, 1, 0), PAD = .0065, _m = new T.Matrix4(), _m2 = new T.Matrix4(), _a = V(), _b = V(), _g = V(), _s = V(), own = Array.from({ length: 21 }, () => V()); export const ease = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u) };
/** how far a shape has to go toward another for the tips of thumb and finger f to stand w apart */
const table = (a, b, tip) => { const L = []; for (let i = 0; i <= 24; i++) { const l = landmarksOf(shapeOf(a, b, i / 24)); L.push(l[4].distanceTo(l[tip])) } return w => { let i = 0; while (i < 23 && L[i + 1] < w) i++; return Math.min(1, Math.max(0, (i + (w - L[i]) / (L[i + 1] - L[i] || 1)) / 24)) } }; const pinchFor = table('pinch', 'open', 8), spanFor = table('pinch', 'span', 12);
/** the line from finger to thumb goes into g, and the hand reaches into a (at right angles); at: where they meet */
function align(m, S, tip, g, a, at) { const L = landmarksOf(S, own, m), l = V().copy(L[4]).add(L[tip]).multiplyScalar(.5); _g.copy(L[4]).sub(L[tip]).normalize(); _s.copy(l).addScaledVector(_g, -l.dot(_g)).normalize(); _m.makeBasis(_g, _s, _b.crossVectors(_g, _s)); _m2.makeBasis(g, a, _b.crossVectors(g, a)); const q = Q().setFromRotationMatrix(_m2.multiply(_m.transpose())); return { S, q, w: l.applyQuaternion(q).negate().add(at) } }
/** palm down from above, fingers toward f; at: between thumb and middle finger */
function above(m, S, f, at, dip = 0) { const L = landmarksOf(S, own, m), l = V().copy(L[4]).add(L[12]).multiplyScalar(.5); _a.copy(f).setY(0).normalize(); const y = _a.clone(), z = UP.clone(); if (dip) { const x = V().crossVectors(y, z); y.applyAxisAngle(x, -dip); z.applyAxisAngle(x, -dip) } _m2.makeBasis(_b.crossVectors(y, z), y, z); const q = Q().setFromRotationMatrix(_m2); return { S, q, w: l.applyQuaternion(q).negate().add(at) } }
/** a frame with the thumb side up along n and the fingers going away along a */
function side(m, S, n, a, local, at) { const y = V().copy(a).addScaledVector(n, -a.dot(n)).normalize(), x = V().copy(n).multiplyScalar(m); _m2.makeBasis(x, y, V().crossVectors(x, y)); const q = Q().setFromRotationMatrix(_m2), l = V(...local); l.x *= m; return { S, q, w: l.applyQuaternion(q).negate().add(at) } }
export const hold = {
  /** something flat, by the edge that is nearest you. p: its middle, n: its upper side, e: which edge */
  edge: (m, p, n, e, r, thick) => align(m, shapeOf('pinch', 'open', pinchFor(thick + 2 * PAD)), 8, n.clone(), e.clone().addScaledVector(n, -e.dot(n)).normalize().negate(), V().copy(p).addScaledVector(e, r - .016)),
  /** a lid, a knob: from above, thumb and fingers round the rim */
  lid: (m, p, r, yaw = 0, f = V(0, 0, -1)) => above(m, shapeOf('pinch', 'span', spanFor(2 * r + 2 * PAD)), f.clone().applyAxisAngle(UP, yaw), p),
  /** a jar, from its own side */
  jar: (m, p, R, h, n = UP, f = V(m * .12, 0, -1)) => side(m, shapeOf('wrap'), n, f, [0, .070, -(.019 + R)], V().copy(p).addScaledVector(n, h * .52)),
  /** a handle that stands up beside a thing: a cup, a kettle with its handle at the back. p: the middle of it, n: along it, f: where the fingers go */
  grip: (m, p, n = UP, f = V(0, 0, -1), k = .030) => side(m, shapeOf('handle'), n, f, [0, .080, -k], p),
  /** a handle that lies: over a kettle, a can, a bucket. u: along it, toward the thumb */
  bail: (m, p, u, f = V(0, -.55, -.84)) => { const x = V().copy(u).multiplyScalar(m), y = V().copy(f).addScaledVector(x, -f.dot(x)).normalize(); _m2.makeBasis(x, y, V().crossVectors(x, y)); const q = Q().setFromRotationMatrix(_m2); return { S: shapeOf('handle'), q, w: V(0, .080, -.030).applyQuaternion(q).negate().add(p) } },
  /** a knife, a spoon, a pencil: between thumb and forefinger, the hand behind it. u: toward its far end */
  bar: (m, p, u, thick = .016, n = UP, lean = .72) => { const g = V().crossVectors(u, n).normalize().multiplyScalar(-m), a = V().copy(u).multiplyScalar(lean).addScaledVector(V().crossVectors(g, u).normalize(), 0); const d = V().crossVectors(u, g).normalize(); if (d.dot(n) > 0) d.negate(); a.addScaledVector(d, Math.sqrt(1 - lean * lean)).normalize(); return align(m, shapeOf('pinch', 'open', pinchFor(thick + 2 * PAD)), 8, g, a, p) },
  /** a knob on something that stands in front of you: thumb and finger across it, turned by roll */
  knob: (m, p, r, roll = 0) => align(m, shapeOf('pinch', 'open', pinchFor(2 * r + 2 * PAD)), 8, V(Math.sin(roll + .35), Math.cos(roll + .35), 0), V(0, 0, -1), p),
  /** under something heavy, palm up. p: where it rests on the hand */
  under: (m, p, f = V(-m * .5, .1, -.85)) => { const y = f.clone().normalize(), z = V(0, -1, 0); z.addScaledVector(y, -z.dot(y)).normalize(); _m2.makeBasis(V().crossVectors(y, z), y, z); const q = Q().setFromRotationMatrix(_m2); return { S: shapeOf('stone'), q, w: V(0, .085, -.022).applyQuaternion(q).negate().add(p) } },
  /** laid flat on something, or just hovering there */
  flat: (m, p, f = V(-m * .18, 0, -1), S = 'flat', dip = .10) => { const y = f.clone().setY(0).normalize(), z = UP.clone(), x = V().crossVectors(y, z); y.applyAxisAngle(x, -dip); z.applyAxisAngle(x, -dip); _m2.makeBasis(x, y, z); const q = Q().setFromRotationMatrix(_m2); return { S: shapeOf(S), q, w: V(0, .085, -.012).applyQuaternion(q).negate().add(p) } }
};
class Arm {
  constructor(o, sd, J) {
    this.o = o; this.m = sd === 'R' ? -1 : 1; this.rig = new ArmRig(sd, J); this.L = Array.from({ length: 21 }, () => V()); this.S = shapeOf('open'); this.q = Q(); this.w = V(this.m * -.3, -.4, .5); this.f = { S: shapeOf('open'), q: Q(), w: V() }; this.b = 1; this.d = .3; this.goal = null; this.sh = V(-this.m * .19, .44, .54); this.lift = 0; this.hid = true;
    this.meshes = ['skin', 'sleeve'].map(k => { const mat = o.mat[sd][k], m = new T.Mesh(this.geo(k), mat); mat.uniforms.uB.value = this.rig.bones.now; m.frustumCulled = false; m.visible = false; cast(m, 0); o.g.add(m); return m });
  }
  geo(k) { const g = ARM[k]; if (this.m > 0) return g; const f = g.R; if (f) return f; const n = new T.BufferGeometry(), P = g.attributes.position.array.slice(), N = g.attributes.normal.array.slice(), I = g.index.array.slice(); for (let i = 0; i < P.length; i += 3) { P[i] = -P[i]; N[i] = -N[i] } for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 1]; I[i + 1] = t } n.setAttribute('position', new T.BufferAttribute(P, 3)); n.setAttribute('normal', new T.BufferAttribute(N, 3)); for (const a of ['uv', 'aJ', 'aW']) n.setAttribute(a, g.attributes[a]); n.setIndex(new T.BufferAttribute(I, 1)); return g.R = n }
  /** toward this hold (a function that says how it is right now), there in d seconds */
  to(fn, d = .26, lift = .03) { for (let i = 0; i < 25; i++) this.f.S[i] = this.S[i]; this.f.q.copy(this.q); this.f.w.copy(this.w); this.goal = fn; this.b = 0; this.d = Math.max(.01, d); this.lift = lift; this.hid = false; return this }
  /** out of the picture */
  away(d = .34) { return this.to(() => ({ S: shapeOf('open'), q: this.home ||= hold.flat(this.m, V()).q.clone(), w: V(-this.m * .34, -.10, .62) }), d, 0).then = true, this }
  get there() { return this.b >= 1 }
  tick(dt) {
    if (!this.goal) { for (const m of this.meshes) m.visible = false; return } this.b = Math.min(1, this.b + dt / this.d); const g = this.goal(dt), e = ease(this.b), f = this.f; if (e >= 1) { for (let i = 0; i < 25; i++) this.S[i] = g.S[i]; this.q.copy(g.q); this.w.copy(g.w) } else { for (let i = 0; i < 25; i++) this.S[i] = f.S[i] + (g.S[i] - f.S[i]) * e; if (f.q.dot(g.q) < 0) this.q.set(-g.q.x, -g.q.y, -g.q.z, -g.q.w); else this.q.copy(g.q); this.q.slerpQuaternions(f.q, this.q.clone(), e); this.w.lerpVectors(f.w, g.w, e); this.w.y += Math.sin(e * Math.PI) * this.lift }
    landmarksOf(this.S, this.L, this.m); for (const p of this.L) p.applyQuaternion(this.q).add(this.w); this.rig.floor = this.o.floor; this.rig.pose(this.L, this.sh, 0); for (const m of this.meshes) m.visible = !this.o.off;
  }
}
/** both of them, hanging in `g`. tone: 1 .. 5 */
export class Hands {
  constructor(g) { this.g = g; this.off = false; const J = bones(); this.mat = { L: { skin: MATS.skin(), sleeve: MATS.sleeve() }, R: { skin: MATS.skin(), sleeve: MATS.sleeve() } }; this.L = new Arm(this, 'L', J); this.R = new Arm(this, 'R', J) }
  tick(dt) { this.L.tick(dt); this.R.tick(dt) }
}
