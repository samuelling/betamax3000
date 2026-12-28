// An arm the way people have one: a ball at the shoulder, a hinge at the elbow, a forearm in which one bone rolls round the other, and a wrist that bends two ways and not very far.
// You say where a hand is and how it is turned; this says where the elbow goes, how much of the turn the forearm takes and how much the wrist, and when no arm could do it, what the hand has to do instead.
// The numbers are measured on people: elbow 0 to 146 degrees, palm down 80, palm up 87 (Zwerus 2019); wrist 74 forward, 66 back, 22 toward the thumb, 38 toward the little finger, and further along the
// slanting line on which you throw a dart than across it (Crisco 2011). A fist that means it sits 35 back and 7 toward the little finger (O'Driscoll 1992). And the elbow hangs in the plane in which it
// would only have to fold to bring the hand to the mouth (Kim and Rosen 2012), which is where nobody notices it.
import * as T from 'three'; import { clamp } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), DG = 180 / Math.PI, PI = Math.PI, wrap = a => a - 2 * PI * Math.round(a / (2 * PI));
export const RANGE = { ext: 66, flex: 74, rad: 22, uln: 38, pro: 80, sup: 87, fold: 146 };
/** how much of what a wrist can do this is: 1 is as far as it goes. e: back of the hand toward you, r: toward the thumb (degrees) */
export const strain = (e, r) => { const u = e / (e > 0 ? RANGE.ext : RANGE.flex), v = r / (r > 0 ? RANGE.rad : RANGE.uln); return Math.sqrt(Math.max(0, u * u + v * v - .7 * u * v)) };
const pen = x => x > 0 ? x * x : 0, _q = new T.Quaternion(), _m = new T.Matrix4(), _a = V(), _b = V(), _c = V(), DOWN = V(0, -1, 0);
export class Limb {
  /** m: 1 the left arm, -1 the right one. U, L: upper arm and forearm, joint to joint */
  constructor(m, U = .300, L = .262) { Object.assign(this, { m, U, L, S: V(), E: V(), W: V(), n: V(), u: V(), v: V(), C: V(), e: V(), d: V(), a: V(), f: V(), g: V(), rad: 0, phi: 0, del: 0, on: false, ext: 0, dev: 0, pro: 0, st: 0, q: new T.Quaternion(), w: V() }) }
  /** the circle the elbow can be on. S0: the shoulder, which comes along when something is out of reach (you lean); o.head: your face */
  ring(S0, W, o) {
    const { U, L, S, n, u, v, C } = this; this.W.copy(W); S.copy(S0); n.subVectors(W, S); let D = n.length() || 1e-4; n.divideScalar(D); const far = (U + L) * .988, near = Math.sqrt(U * U + L * L - 2 * U * L * Math.cos((180 - RANGE.fold) / DG)); /* nobody works with his arms straight: past four fifths of your reach you begin to lean, and beyond all of it you lean as far as it takes */ const ease_ = (U + L) * (o.near ?? .82), lean = D > ease_ ? Math.min((D - ease_) * .75, .34) : 0; if (lean) { S.addScaledVector(n, lean); D -= lean } if (D > far) { S.addScaledVector(n, D - far); D = far } else if (D < near) { S.addScaledVector(n, D - near); D = near }
    const c = clamp((U * U + D * D - L * L) / (2 * U * D), -1, 1); this.rad = U * Math.sqrt(1 - c * c); C.copy(S).addScaledVector(n, U * c); u.subVectors(W, o.head || _a.copy(S0).setX(S0.x * .2).setY(S0.y + .14)); u.addScaledVector(n, -u.dot(n)); if (u.lengthSq() < 4e-4) { u.copy(DOWN).addScaledVector(n, -n.y * -1); if (u.lengthSq() < .02) u.set(-this.m, 0, .3).addScaledVector(n, -u.dot(n)) } u.normalize(); v.crossVectors(n, u).multiplyScalar(this.m); this.S0 = S0; this.eye = o.eye || null
  }
  /** what it would be like with the elbow phi round from where it likes to be; r, y, b: thumb side, fingers and back of the hand. The rest is left in this.* */
  at(phi, r, y, b, o) {
    const { L, C, E, W, S, e, d, f, m, u, v } = this, c = Math.cos(phi), s = Math.sin(phi), R = this.rad; const ex = c * u.x + s * v.x, ey = c * u.y + s * v.y, ez = c * u.z + s * v.z; E.x = C.x + R * ex; E.y = C.y + R * ey; E.z = C.z + R * ez; let dx = (W.x - E.x) / L, dy = (W.y - E.y) / L, dz = (W.z - E.z) / L; const k = ex * dx + ey * dy + ez * dz; let fx = k * dx - ex, fy = k * dy - ey, fz = k * dz - ez; const fl = 1 / (Math.hypot(fx, fy, fz) || 1); fx *= fl; fy *= fl; fz *= fl;
    // the wrist: the shortest way from where the forearm points to where the hand does
    const cs = clamp(y.x * dx + y.y * dy + y.z * dz, -1, 1), dr = r.x * dx + r.y * dy + r.z * dz, db = b.x * dx + b.y * dy + b.z * dz, sn = Math.hypot(dr, db), th = Math.atan2(sn, cs) * DG, dev = sn > 1e-6 ? -dr / sn * th : 0, ext = sn > 1e-6 ? -db / sn * th : 0;
    // the forearm: how far the thumb side has rolled round it from thumb-up. Turn the hand straight first
    const h = 1 / (1 + cs || 1e-6), rx = r.x - (y.x + dx) * dr * h, ry = r.y - (y.y + dy) * dr * h, rz = r.z - (y.z + dz) * dr * h, mx = m * (dy * fz - dz * fy), my = m * (dz * fx - dx * fz), mz = m * (dx * fy - dy * fx), pro = Math.atan2(rx * mx + ry * my + rz * mz, rx * fx + ry * fy + rz * fz) * DG;
    this.ext = ext; this.dev = dev; this.pro = pro; const st = this.st = strain(ext, dev); let a = ext - (o.ext ?? 12), g = dev + 5; a /= a > 0 ? 54 : 62; g /= g > 0 ? 17 : 30; let q = .9 * (a * a + g * g - .7 * a * g) + 45 * pen(st - .86) + .5 * ((pro - 15) / 72) ** 2 + 45 * pen((pro - 70) / 30) + 45 * pen((-76 - pro) / 30) + .30 * (phi * DG / 45) ** 2;
    if (E.y > S.y - .02 && W.y < S.y) q += 3 * ((E.y - S.y + .02) / .1) ** 2; if (o.floor !== undefined) q += 60 * pen((o.floor + .05 - E.y) / .1); const lat = -(E.x - this.S0.x) * m * (o.fz ?? 1), fw = this.S0.z - E.z; if (lat < -.06 && fw < .16) q += 6 * pen((-.06 - lat) / .1) * (1 - Math.max(0, fw) / .16); /* hanging on something above you: the elbows go out */ if (o.out) q += o.out * pen((.10 - lat) / .1);
    // nobody holds his own elbow in front of his eyes
    if (this.eye) { const p = this.eye, gx = W.x - p.x, gy = W.y - p.y, gz = W.z - p.z, gl = gx * gx + gy * gy + gz * gz; for (const j of [1, .55]) { const px = S.x + (E.x - S.x) * j - p.x, py = S.y + (E.y - S.y) * j - p.y, pz = S.z + (E.z - S.z) * j - p.z, t = clamp((px * gx + py * gy + pz * gz) / gl, 0, .9), w = Math.hypot(px - gx * t, py - gy * t, pz - gz * t); q += 7 * pen((.21 - w) / .1) } }
    e.set(ex, ey, ez); d.set(dx, dy, dz); f.set(fx, fy, fz); return q;
  }
  /** the best place for the elbow with the hand like this -> what it costs. near: stay close to this one */
  pick(q, o, near = null) {
    const r = _a.set(this.m, 0, 0).applyQuaternion(q), y = _b.set(0, 1, 0).applyQuaternion(q), b = _c.set(0, 0, 1).applyQuaternion(q); let bp = 0, bc = 1e9; const t = (p, j = 0) => { const c = this.at(p, r, y, b, o) + (near === null ? 0 : .5 * wrap(p - near) ** 2) + j; if (c < bc) { bc = c; bp = p } }; for (let i = -9; i <= 9; i++) t(i * .28); let s = .14; for (let k = 0; k < 4; k++) { const p = bp; t(p - s); t(p + s); s *= .5 } this.best = bp; return bc;
  }
  /** A hold can often be had from more than one side: round the thing (g.ax through g.at, from g.lo to g.hi degrees) and in more than one way (g.vary). Which one suits this arm? -> [round, way, cost] */
  choose(g, S0, o) {
    let b = [0, g.way ?? 0, 1e9]; const q = _q2, w = _w2; for (const y of g.vary ? g.ways : [g.way ?? 0]) { const h = g.vary ? g.vary(y) : g, lo = g.ax ? g.lo / DG : 0, hi = g.ax ? g.hi / DG : 0, N = g.ax ? 1 + 2 * Math.ceil((g.hi - g.lo) / 28) : 1; for (let i = 0; i < N; i++) { const a = N > 1 ? lo + (hi - lo) * i / (N - 1) : 0; turned(h, a, q, w); this.ring(S0, w, o); const c = this.pick(q, o) + (g.k ?? .25) * (a * DG / 50) ** 2 + (g.vary ? .12 * Math.abs(g.ways.indexOf(y) - g.ways.indexOf(g.way ?? g.ways[0])) : 0); if (c < b[2]) b = [a, y, c] } } return b;
  }
  /** One moment of it. q, w: the hand and its wrist, wanted; at: what it has hold of (that stays put if the hand has to give). -> this.q, this.w are how it can be; this.E, this.S the elbow and the shoulder */
  solve(q, w, S0, at, dt, o = {}) {
    this.q.copy(q); this.w.copy(w); this.ring(S0, w, o); const near = this.on ? this.phi : null; this.pick(q, o, near); const go = this.on ? 1 - Math.exp(-dt * 13) : 1; this.phi = this.on ? this.phi + wrap(this.best - this.phi) * go : this.best; this.on = true;
    for (let i = 0; i < 9; i++) {
      const r = _a.set(this.m, 0, 0).applyQuaternion(this.q), y = _b.set(0, 1, 0).applyQuaternion(this.q), b = _c.set(0, 0, 1).applyQuaternion(this.q); this.at(this.phi, r, y, b, o); const p = clamp(this.pro, -RANGE.sup, RANGE.pro), s = this.st > .97 ? .96 / this.st : 1; if (s === 1 && Math.abs(p - this.pro) < 1 || i === 8) break;
      // no arm does that: as far as it goes, and the hand turns about what it holds
      const { d, f, m } = this, c = Math.cos(p / DG), n = Math.sin(p / DG), x = _a.copy(f).multiplyScalar(c).addScaledVector(_c.crossVectors(d, f), n * m).normalize(), z = _c.crossVectors(x, d).multiplyScalar(m), e = this.ext * s / DG, v = this.dev * s / DG, th = Math.hypot(e, v); _m.makeBasis(_b.copy(x).multiplyScalar(m), d, z); _q.setFromRotationMatrix(_m); if (th > 1e-5) { const t = _b.copy(z).multiplyScalar(e / th).addScaledVector(x, v / th), ax = t.cross(d).negate().normalize(); _q.premultiply(_q3.setFromAxisAngle(ax, th)) }
      const l = _b.copy(at || w).sub(this.w).applyQuaternion(_q3.copy(this.q).invert()); this.q.copy(_q); this.w.copy(at || w).sub(l.applyQuaternion(_q)); this.ring(S0, this.w, o);
    }
    this.a.subVectors(this.E, this.S).normalize(); this.g.copy(this.e).multiplyScalar(-1).addScaledVector(this.a, this.e.dot(this.a)).normalize(); return this;
  }
}
const _q2 = new T.Quaternion(), _q3 = new T.Quaternion(), _w2 = V();
/** a hold, a radians round the thing it holds */
export function turned(g, a, q, w) { if (!a || !g.ax) { q.copy(g.q); w.copy(g.w); return } _q3.setFromAxisAngle(g.ax, a); w.copy(g.w).sub(g.at).applyQuaternion(_q3).add(g.at); q.multiplyQuaternions(_q3, g.q) }
/** the frame of a bone that points along y with the side it folds toward along x: what a mesh is bound to, and where the bone is now */
export const plane = (y, f, out = new T.Quaternion()) => out.setFromRotationMatrix(_m.makeBasis(f, y, _c.crossVectors(f, y)));
/** the same for an arm that lies somewhere: S, E, W -> { d, f } of the forearm and { a, g } of the upper arm, and which way the elbow sticks out */
export function lies(S, E, W) { const n = V().subVectors(W, S).normalize(), e = V().subVectors(E, S); e.addScaledVector(n, -e.dot(n)).normalize(); const a = V().subVectors(E, S).normalize(), d = V().subVectors(W, E).normalize(), f = e.clone().negate().addScaledVector(d, e.dot(d)).normalize(), g = e.clone().negate().addScaledVector(a, e.dot(a)).normalize(); return { e, a, d, f, g } }
