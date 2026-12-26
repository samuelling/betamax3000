// Your arms. One gloved hand and sleeve per side, bent joint by joint. The holds were solved against the real weapon surfaces
// (tools/forge/hold.py and grip.py); here they are placed on whatever is moving, blended, and given elbows. The left arm is the right one in a mirror.
import * as T from 'three'; import { A, prims, handMat } from './assets.js'; import GRIPS from './grips.json'; import { clamp, lerp } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Qn = () => new T.Quaternion(), N = 19, FA = 1, TW = 2, HD = 3, D = Math.PI / 180, fromR = R => Qn().setFromRotationMatrix(new T.Matrix4().set(...R[0], 0, ...R[1], 0, ...R[2], 0, 0, 0, 0, 1));
let J, PAR, FX, SP, dT, L2, a0, u0, h0, Bf, Bu; const G = {};
const _m = new T.Matrix4(), _z = V(), basis = (x, h, o) => o.setFromRotationMatrix(_m.makeBasis(x, h, _z.crossVectors(x, h)));
export class Hold { constructor() { this.p = V(); this.q = Qn(); this.a = new Float32Array(21) } copy(h) { this.p.copy(h.p); this.q.copy(h.q); this.a.set(h.a); return this } }
export function initHands() {
  web(prims('hands', 0).find(p => p.part === 'glove').geo);
  const r = A.hand.rig, v = o => r.bones.map(b => o[b] ? V(...o[b]) : null); J = v(r.rest); PAR = r.parent; FX = v(r.flex); SP = v(r.spread); dT = J[5].clone().sub(J[4]).normalize(); L2 = J[FA].length(); a0 = J[FA].clone().negate().normalize(); u0 = J[FA].clone().sub(J[0]).normalize(); h0 = V().crossVectors(u0, a0).normalize(); Bf = basis(a0, h0, Qn()).invert(); Bu = basis(u0, h0, Qn()).invert();
  longer(prims('hands', 0).find(p => p.part === 'sleeve').geo);
  for (const [k, g] of Object.entries(GRIPS)) { const h = G[k] = new Hold(); h.p.set(...g.t); h.q.copy(fromR(g.R)); h.a.set(g.q); h.left = g.left }
}
/** The sleeve stopped a hand's breadth past the elbow, which is as much as one sees of a man who aims. Whoever swings his arm across his own eyes shows more of it: here it goes on up to the shoulder. */
function longer(g) {
  if (g.userData.long) return; g.userData.long = 1; const P = g.attributes.position, U = g.attributes.uv, ix = g.index, K = new Map(), id = new Int32Array(P.count), rep = [], s = u0.clone().negate(); for (let i = 0; i < P.count; i++) { const k = `${Math.round(P.getX(i) * 2e4)},${Math.round(P.getY(i) * 2e4)},${Math.round(P.getZ(i) * 2e4)}`; let j = K.get(k); if (j === undefined) { K.set(k, j = rep.length); rep.push(i) } id[i] = j }
  const E_ = new Map(), nx = new Map(); for (let i = 0; i < ix.count; i += 3) for (let e = 0; e < 3; e++) { const a = id[ix.getX(i + e)], b = id[ix.getX(i + (e + 1) % 3)]; if (a !== b) { if (E_.has(b + '_' + a)) E_.delete(b + '_' + a); else E_.set(a + '_' + b, [a, b, ix.getX(i + e)]) } } for (const [a, b, i] of E_.values()) nx.set(a, [b, i]);
  let best = null, bm = -1e9; const seen = new Set(); for (const a0_ of nx.keys()) { if (seen.has(a0_)) continue; const L = []; let a = a0_; while (nx.has(a) && !seen.has(a)) { seen.add(a); L.push([a, nx.get(a)[1]]); a = nx.get(a)[0] } if (L.length < 8 || a !== a0_) continue; let m = 0; for (const [, i] of L) m += (P.getX(i) - J[FA].x) * s.x + (P.getY(i) - J[FA].y) * s.y + (P.getZ(i) - J[FA].z) * s.z; m /= L.length; if (m > bm) { bm = m; best = L } } if (!best || bm < 0) return;
  const n = best.length, c = V(), p = V(), q = V(), at = Object.entries(g.attributes), out = Object.fromEntries(at.map(([k]) => [k, []])), I_ = [...ix.array], n0 = P.count, H = [.012, .035, .070, .115, .165, .215, .265, .32, .38, .43, .44]; for (const [, i] of best) c.add(p.fromBufferAttribute(P, i)); c.divideScalar(n); c.copy(J[FA]).addScaledVector(s, c.clone().sub(J[FA]).dot(s)); let va = 0; { let a = 0, b = 0; for (let i = 0; i < P.count; i++) { const d = p.fromBufferAttribute(P, i).sub(J[FA]).dot(s); if (d > bm - .05 && d < bm) { a += d * U.getY(i); b++; va += U.getY(i) } } va = b ? va / b : 0 } let vb = 0; for (const [, i] of best) vb += U.getY(i) / n; const up = Math.sign(vb - va) || 1;
  // ring by ring: first the shape the end has, then a round arm, a little loose in its cloth
  H.forEach((h, k) => best.forEach(([, i], j) => { p.fromBufferAttribute(P, i).sub(c); const a = p.dot(s); q.copy(p).addScaledVector(s, -a); const l = q.length() || 1, u = (k + 1) / H.length, w = clamp(u * 1.6, 0, 1), rr = (l + ((k === H.length - 1 ? .004 : k === H.length - 2 ? .058 : .066 + .008 * Math.min(1, u * 1.4)) - l) * w) * (1 + .055 * Math.sin(k * 2.3 + j / n * 12.57) * Math.sin(j / n * 6.283 + k)); q.multiplyScalar(rr / l); for (const [key, b] of at) for (let z = 0; z < b.itemSize; z++) out[key].push(key === 'position' ? c.getComponent(z) + q.getComponent(z) + s.getComponent(z) * (a * (1 - w) + h) : key === 'normal' ? q.getComponent(z) / rr : key === 'uv' ? (z ? b.getY(i) + up * h / .488 : b.getX(i)) : key === 'aJ' ? 0 : key === 'aW' ? z ? 0 : 255 : b.normalized ? b.array[b.itemSize * i + z] : b.getComponent(i, z)) }));
  const id_ = (k, j) => k < 0 ? best[j % n][1] : n0 + k * n + j % n; for (let k = -1; k < H.length - 1; k++) for (let j = 0; j < n; j++) { const a = id_(k, j), b = id_(k, j + 1), d = id_(k + 1, j), e = id_(k + 1, j + 1); I_.push(b, a, d, b, d, e) }
  for (const [k, b] of at) { const t = new b.array.constructor(b.array.length + out[k].length); t.set(b.array); t.set(out[k], b.array.length); g.setAttribute(k, new T.BufferAttribute(t, b.itemSize, b.normalized)) } g.setIndex(I_); g.boundingSphere = null;
}
/** The skin between thumb and forefinger changed over from one bone to the other within a few millimetres, and stood up in a spike when the thumb lay forward. Spread the change over the whole web. */
function web(g) {
  const P = g.attributes.position, ja = g.attributes.aJ, wa = g.attributes.aW, ix = g.index, at = new Map(), id = new Int32Array(P.count).fill(-1), r = [], W = [], nb = []; if (g.userData.web) return; g.userData.web = 1;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), d = Math.hypot(x + .049, y + .025, z + .074); if (d > .036) continue; const k = `${Math.round(x * 2e4)},${Math.round(y * 2e4)},${Math.round(z * 2e4)}`; let j = at.get(k); if (j === undefined) { at.set(k, j = r.length); const u = clamp((.036 - d) / .020, 0, 1); r.push(u * u * (3 - 2 * u)); const w = new Float32Array(N); for (let c = 0; c < 4; c++) w[ja.getComponent(i, c)] += wa.getComponent(i, c); W.push(w); nb.push(new Set()) } id[i] = j }
  for (let i = 0; i < ix.count; i += 3) { const t = [id[ix.getX(i)], id[ix.getX(i + 1)], id[ix.getX(i + 2)]]; for (const a of t) for (const b of t) if (a >= 0 && b >= 0 && a !== b) nb[a].add(b) }
  for (let it = 0; it < 60; it++) for (let i = 0; i < W.length; i++) { const n = nb[i].size; if (!n || !r[i]) continue; for (let c = 3; c < N; c++) { let s = 0; for (const b of nb[i]) s += W[b][c]; W[i][c] += (s / n - W[i][c]) * r[i] * .8 } }
  for (let i = 0; i < P.count; i++) { if (id[i] < 0 || !r[id[i]]) continue; const w = W[id[i]], o = [...w.keys()].sort((a, b) => w[b] - w[a]).slice(0, 4), s = o.reduce((a, b) => a + w[b], 0), k = o.map(b => Math.round(w[b] / s * 255)); k[0] += 255 - k[0] - k[1] - k[2] - k[3]; o.forEach((b, c) => { ja.setComponent(i, c, b); wa.array[wa.itemSize * i + c] = k[c] }) } ja.needsUpdate = wa.needsUpdate = true;   // whole 255ths that add up exactly: a weight short of one pulls the skin toward the eye
}
export const grip = k => G[k];
/** Hand pose facing a way: where the fingers point and where the back of the hand looks (in the arm's own mirrored space). */
export const facing = (f, b) => { const z = V(...f).negate().normalize(), y = V(...b); y.addScaledVector(z, -y.dot(z)).normalize(); return Qn().setFromRotationMatrix(new T.Matrix4().makeBasis(V().crossVectors(y, z), y, z)) };
/** mirrored copy of a placement, for the left arm */
export const mirror = (p, q, op, oq) => { op.set(-p.x, p.y, p.z); oq.set(q.x, -q.y, -q.z, q.w) };
const loose = (a, i, k) => i < 5 ? (i === 0 ? a[0] + 10 * k : i > 1 ? a[i] * (1 - .62 * k) : a[i]) : (i - 5) % 4 ? a[i] * (1 - .62 * k) : a[i] * (1 + .3 * k);
const sm = u => u * u * (3 - 2 * u), H0 = new Hold(), H1 = new Hold(), Hp = new Hold(), Hn = new Hold();
/** Fingers let go early in a move and close late, so they never pass through what they are reaching for. */
export function regrip(a, b, u, k, out) { const o = clamp(u / .34, 0, 1), c = clamp((u - .60) / .40, 0, 1), s = sm(o), e = sm(c); for (let i = 0; i < 21; i++) { const m = lerp(loose(a, i, k), loose(b, i, k), sm(u)); out[i] = lerp(lerp(a[i], m, s), b[i], e) } return out }
/** A hand passing through keys {t, s: stop}: place(key, hold) says where each one is right now, so hands stay on moving things. */
export function follow(keys, t, place, out) {
  let i = 0; while (i < keys.length - 2 && t > keys[i + 1].t) i++; const a = keys[i], b = keys[i + 1], h = b.t - a.t, u = clamp((t - a.t) / h, 0, 1); place(a, H0); place(b, H1); const u2 = u * u, u3 = u2 * u, s = sm(u); out.p.copy(H0.p).multiplyScalar(2 * u3 - 3 * u2 + 1).addScaledVector(H1.p, 3 * u2 - 2 * u3);
  if (!a.s && i > 0) { place(keys[i - 1], Hp); out.p.addScaledVector(Hp.p.negate().add(H1.p), (u3 - 2 * u2 + u) * h / (b.t - keys[i - 1].t)) } if (!b.s && i + 2 < keys.length) { place(keys[i + 2], Hn); out.p.addScaledVector(Hn.p.sub(H0.p), (u3 - u2) * h / (keys[i + 2].t - a.t)) }
  out.q.slerpQuaternions(H0.q, H1.q, s); if (a.g === b.g) for (let k = 0; k < 21; k++) out.a[k] = lerp(H0.a[k], H1.a[k], s); else regrip(H0.a, H1.a, u, b.loose ?? 1, out.a); return out;
}
/** Numbers through keys [t, x, y, z, stop]: smooth, never overshooting a turn. */
export function track(k, t, o) {
  let i = 0; while (i < k.length - 2 && t > k[i + 1][0]) i++; const a = k[i], b = k[i + 1], h = b[0] - a[0], u = clamp((t - a[0]) / h, 0, 1), u2 = u * u, u3 = u2 * u, r = [0, 0, 0]; for (let c = 1; c < 4; c++) { const d = b[c] - a[c], p = k[i - 1], n = k[i + 2]; let ma = 0, mb = 0; if (!a[4] && p && (a[c] - p[c]) * d > 0) ma = (b[c] - p[c]) / (b[0] - p[0]); if (!b[4] && n && (n[c] - b[c]) * d > 0) mb = (n[c] - a[c]) / (n[0] - a[0]); r[c - 1] = (2 * u3 - 3 * u2 + 1) * a[c] + (u3 - 2 * u2 + u) * h * ma + (3 * u2 - 2 * u3) * b[c] + (u3 - u2) * h * mb } return o.set(r[0], r[1], r[2]);
}
const qa = Array.from({ length: N }, Qn), ta = Array.from({ length: N }, () => V()), r1 = Qn(), r2 = Qn(), I = Qn(), O = V(), ONE = V(1, 1, 1), Hm = new T.Matrix4(), Lm = new T.Matrix4(), v1 = V(), v2 = V(), a1 = V(), u1 = V(), h1 = V(), E = V(), qF = Qn(), qU = Qn(), qT = Qn();
function bone(i, r) { const p = PAR[i], q = p === HD ? I : qa[p], t = p === HD ? O : ta[p]; qa[i].multiplyQuaternions(q, r); ta[i].copy(J[i]).applyQuaternion(r).negate().add(J[i]).applyQuaternion(q).add(t) }
function fingers(a) {
  bone(4, r1.setFromAxisAngle(SP[4], a[0] * D).multiply(r2.setFromAxisAngle(dT, a[1] * D)).multiply(r2.setFromAxisAngle(FX[4], a[2] * D))); bone(5, r1.setFromAxisAngle(FX[5], a[3] * D)); bone(6, r1.setFromAxisAngle(FX[6], a[4] * D));
  for (let f = 0; f < 4; f++) { const b = 7 + f * 3, k = 5 + f * 4; bone(b, r1.setFromAxisAngle(SP[b], a[k] * D).multiply(r2.setFromAxisAngle(FX[b], a[k + 1] * D))); bone(b + 1, r1.setFromAxisAngle(FX[b + 1], a[k + 2] * D)); bone(b + 2, r1.setFromAxisAngle(FX[b + 2], a[k + 3] * D)) }
}
const WR = [-20 * D, 34 * D, -52 * D, 46 * D], soft = (x, lo, hi) => x > 0 ? hi * Math.tanh(x / hi) : lo * Math.tanh(x / lo);
export class Arm {
  constructor(root, side) {
    this.side = side; this.B = Array.from({ length: N }, () => new T.Matrix4()); this.g = new T.Group(); this.g.scale.x = side; root.add(this.g); this.h = new Hold(); this.elbow = V(.30, -.42, .05); this.sh = V(.20, -.24, .16); this.twist = 0; this.mid = side < 0 ? 1.3 : 0; this.seed = side * 7.3; this.tight = 0;
    for (const p of prims('hands', 0)) { const m = new T.Mesh(p.geo, handMat(p.part, this.B, side < 0 && p.part === 'sleeve', side)); m.frustumCulled = false; this.g.add(m) }
  }
  /** Where the elbow of a real arm hangs, into o: shoulder, wrist and bone lengths fix it but for a swing about the line between them; it hangs down, swung out by sw degrees. A wrist beyond reach takes the shoulder along. */
  hang(o, sh, sw) {
    const U = .31, u = u1.copy(this.h.p).sub(sh), l0 = u.length(), l = clamp(l0, .08, (U + L2) * .985), c = clamp((U * U + l * l - L2 * L2) / (2 * U * l), -1, 1), r = U * Math.sqrt(1 - c * c); u.divideScalar(l0 || 1); this.sh.copy(this.h.p).addScaledVector(u, -l);
    const dn = a1.set(0, -1, 0).addScaledVector(u, u.y).normalize(), ot = h1.set(1, 0, 0).addScaledVector(u, -u.x).addScaledVector(dn, -dn.x).normalize(); return o.copy(this.sh).addScaledVector(u, U * c).addScaledVector(dn, r * Math.cos(sw * D)).addScaledVector(ot, r * Math.sin(sw * D));
  }
  /** Nobody holds a rifle with a bent wrist: the elbow goes to where the forearm runs straight on from the hand, k of the way there (0..1), and the shoulder follows as far as an upper arm reaches. o: the elbow, as it would hang */
  straight(o, k) { const w = this.h.p, n = v1.copy(o).sub(w).normalize(), s = v2.set(0, 0, 1).applyQuaternion(this.h.q), a = n.angleTo(s); if (a < 1e-4) return o; const e = a1.copy(n).multiplyScalar(Math.sin(a * (1 - k))).addScaledVector(s, Math.sin(a * k)).divideScalar(Math.sin(a)); o.copy(w).addScaledVector(e, L2); const u = u1.copy(this.sh).sub(o).normalize(); this.sh.copy(o).addScaledVector(u, .31); return o }
  /** Bend everything to the pose in this.h; t drives the small movements of living fingers. */
  solve(t = 0) {
    const { p, q, a } = this.h, B = this.B, s = this.seed, b = this.w ||= new Float32Array(21); for (let i = 0; i < 21; i++) b[i] = a[i]; for (let f = 0; f < 5; f++) { const k = f ? 1 + f * 4 : 2, n = Math.sin(t * (.71 + f * .13) + s + f * 1.9) * .7 + Math.sin(t * (1.63 + f * .21) + s * 2 + f) * .4; b[k + (f ? 1 : 0)] += n + this.tight; b[k + (f ? 2 : 1)] += n * .8 + this.tight }
    fingers(b); Hm.compose(p, q, ONE); B[HD].copy(Hm); for (let i = 4; i < N; i++) B[i].multiplyMatrices(Hm, Lm.compose(ta[i], qa[i], ONE));
    // forearm: from the wrist toward an elbow that hangs in one place, but only as far as a wrist bends: back, forth, to the little finger, hardly to the thumb
    const e = v2.copy(this.elbow).sub(p).normalize().applyQuaternion(r1.copy(q).invert()), th = Math.acos(clamp(e.z, -1, 1)), l = Math.hypot(e.x, e.y) || 1, sd = soft(th * e.x / l, WR[0], WR[1]), bk = soft(th * e.y / l, WR[2], WR[3]), o = Math.hypot(sd, bk), k = o > 1e-5 ? Math.sin(o) / o : 1; e.set(sd * k, bk * k, Math.cos(o)).applyQuaternion(q); this.bend = o / D; E.copy(p).addScaledVector(e, L2); a1.copy(e).negate(); u1.copy(E).sub(this.sh).normalize(); h1.crossVectors(u1, a1); if (h1.lengthSq() < 1e-4) h1.set(1, 0, 0).addScaledVector(a1, -a1.x); h1.normalize();
    basis(a1, h1, qF).multiply(Bf); basis(u1, h1, qU).multiply(Bu); r1.copy(qF).invert().multiply(q); let w = 2 * Math.atan2(r1.x * a0.x + r1.y * a0.y + r1.z * a0.z, r1.w) - this.mid; while (w > Math.PI) w -= 2 * Math.PI; while (w < -Math.PI) w += 2 * Math.PI; if (Math.abs(w - this.twist) > 4) w += w < this.twist ? 2 * Math.PI : -2 * Math.PI; this.twist = Math.abs(w) > 4 ? 0 : w;
    { const k = .75 * Math.tanh(w / .75), all = this.mid + w - k; qF.multiply(r2.setFromAxisAngle(a0, all)); qU.multiply(r2.setFromAxisAngle(u0, all)); w = k } qT.copy(qF).multiply(r2.setFromAxisAngle(a0, w * .62)); /* cloth turns with the hand: past about 40 degrees the whole sleeve goes round, it never wrings itself thin */ const put = (i, q_, j, at) => B[i].compose(v1.copy(j).applyQuaternion(q_).negate().add(at), q_, ONE); put(0, qU, J[FA], E); put(FA, qF, J[FA], E); v2.copy(J[TW]).sub(J[FA]).applyQuaternion(qF).add(E); put(TW, qT, J[TW], v2);
  }
}
