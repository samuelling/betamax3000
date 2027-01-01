// Armour plate: solids with flat sides whose edges are rounded in the light and remember that they are edges, so that the paint can wear off along them.
// Every corner carries two numbers of its own (uv): how near it is to an edge (1 on it, 0 inside), and what it is made of.
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), PI = Math.PI, I4 = new T.Matrix4(), a1 = V(), a2 = V(), a3 = V();
export class Forge {
  constructor() { this.P = []; this.N = []; this.U = []; this.I = []; this.M = null; this.flip = false; this.soft = .012 }
  /** everything f makes stands at m (which may be a mirror) */
  at(m, f) { const M = this.M, w = this.flip; this.M = M ? M.clone().multiply(m) : m; this.flip = this.M.determinant() < 0; f(this); this.M = M; this.flip = w; return this }
  put(x, y, z, r, f) { return this.at(new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(r?.[0] || 0, r?.[1] || 0, r?.[2] || 0, 'YXZ')), V(1, 1, 1)), f) }
  /** the same on the right and, in a mirror, on the left */
  both(f) { f(this, 1); this.at(new T.Matrix4().makeScale(-1, 1, 1), g => f(g, -1)); return this }
  v(p, n, e, k) { a1.copy(p); a2.copy(n); if (this.M) { a1.applyMatrix4(this.M); a2.transformDirection(this.M) } this.P.push(a1.x, a1.y, a1.z); this.N.push(a2.x, a2.y, a2.z); this.U.push(e, k); return this.P.length / 3 - 1 }
  t(a, b, c) { this.flip ? this.I.push(a, c, b) : this.I.push(a, b, c) }
  /** a flat side: P its corners in order as seen from outside, n its normal, vn: the normals at its corners */
  side(P, n, vn, k, e = this.soft) {
    const m = P.length, q = []; let s = 1e9; for (let i = 0; i < m; i++) s = Math.min(s, P[i].distanceTo(P[(i + 1) % m])); e = Math.min(e, s * .34);
    for (let i = 0; i < m; i++) { const p = P[i], u = a1.copy(P[(i + m - 1) % m]).sub(p).normalize().clone(), w = a2.copy(P[(i + 1) % m]).sub(p).normalize().clone(), d = u.dot(w), l = e / Math.max(.25, Math.sqrt(Math.max(1e-6, 1 - d * d))); q.push(p.clone().addScaledVector(u, l).addScaledVector(w, l)) }
    const o = P.map((p, i) => this.v(p, a3.copy(vn[i]).add(n).normalize(), 1, k)), o2 = q.map(p => this.v(p, n, 0, k)); for (let i = 0; i < m; i++) { const j = (i + 1) % m; this.t(o[i], o[j], o2[j]); this.t(o[i], o2[j], o2[i]) } for (let i = 2; i < m; i++) this.t(o2[0], o2[i - 1], o2[i])
  }
  /** any solid without hollows. C: its corners, F: its sides, as lists of corners in either order; skip: sides nobody sees */
  solid(C, F, k = 0, e) {
    const c = V(); for (const p of C) c.add(p); c.multiplyScalar(1 / C.length); const S = F.map(f => { let l = f.map(i => C[i]), n = V(); for (let i = 0; i < l.length; i++) { const p = l[i], q = l[(i + 1) % l.length]; n.x += (p.y - q.y) * (p.z + q.z); n.y += (p.z - q.z) * (p.x + q.x); n.z += (p.x - q.x) * (p.y + q.y) } n.normalize(); let ix = f; if (n.dot(a1.copy(l[0]).sub(c)) < 0) { n.negate(); ix = f.slice().reverse() } return { ix, n } }), vn = C.map(() => V()); for (const s of S) for (const i of s.ix) vn[i].add(s.n); for (const n of vn) n.normalize();
    for (const s of S) this.side(s.ix.map(i => C[i]), s.n, s.ix.map(i => vn[i]), k, e); return this
  }
  box(x0, x1, y0, y1, z0, z1, k = 0, e) { const C = []; for (let i = 0; i < 8; i++) C.push(V(i & 1 ? x1 : x0, i & 2 ? y1 : y0, i & 4 ? z1 : z0)); return this.solid(C, [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]], k, e) }
  /** a box about its middle, turned */ b(x, y, z, a, b, c, k = 0, r = null, e) { return this.put(x, y, z, r, () => this.box(-a / 2, a / 2, -b / 2, b / 2, -c / 2, c / 2, k, e)) }
  /** a profile [[z, y], …] pushed out sideways from x0 to x1 */
  slab(L, x0, x1, k = 0, e) { const n = L.length, C = [...L.map(([z, y]) => V(x0, y, z)), ...L.map(([z, y]) => V(x1, y, z))], F = [L.map((_, i) => i), L.map((_, i) => i + n)]; for (let i = 0; i < n; i++) { const j = (i + 1) % n; F.push([i, j, j + n, i + n]) } return this.solid(C, F, k, e) }
  /** between two outlines with the same number of corners, [[x, z], …] seen from above; y may be a number or one for each corner */
  tub(A, ya, B, yb, k = 0, e) { const n = A.length, y = (q, i) => Array.isArray(q) ? q[i] : q, C = [...A.map(([x, z], i) => V(x, y(ya, i), z)), ...B.map(([x, z], i) => V(x, y(yb, i), z))], F = [A.map((_, i) => i), B.map((_, i) => i + n)]; for (let i = 0; i < n; i++) { const j = (i + 1) % n; F.push([i, j, j + n, i + n]) } return this.solid(C, F, k, e) }
  /** turned on a lathe, from a to b: L is [[how far along in metres, radius], …]. Where the line bends hard there is an edge */
  turn(a, b, L, k = 0, n = 20, from = 0, to = 2 * PI) {
    const A = V(...a), d = V(...b).sub(A).normalize(), x = Math.abs(d.y) > .9 ? V(1, 0, 0) : V(0, 1, 0), u = V().crossVectors(d, x).normalize(), w = V().crossVectors(d, u), m = L.length, G = []; for (let i = 1; i < m; i++) { const ds = L[i][0] - L[i - 1][0], dr = L[i][1] - L[i - 1][1], l = Math.hypot(ds, dr) || 1; G.push([-dr / l, ds / l]) }
    for (let i = 0; i < m - 1; i++) { const g = G[i], p = G[i - 1], q = G[i + 1], sm = h => h && h[0] * g[0] + h[1] * g[1] > .80, n0 = sm(p) ? [g[0] + p[0], g[1] + p[1]] : g, n1 = sm(q) ? [g[0] + q[0], g[1] + q[1]] : g, e0 = sm(p) || !p ? 0 : 1, e1 = sm(q) || !q ? 0 : 1, row = (s, r, h, e) => { const o = []; for (let j = 0; j <= n; j++) { const t = from + (to - from) * j / n, c = Math.cos(t), z = Math.sin(t); o.push(this.v(a3.copy(A).addScaledVector(d, s).addScaledVector(u, c * r).addScaledVector(w, z * r).clone(), V().addScaledVector(d, h[0]).addScaledVector(u, c * h[1]).addScaledVector(w, z * h[1]).normalize(), e, k)) } return o };
      const len = Math.hypot(L[i + 1][0] - L[i][0], L[i + 1][1] - L[i][1]); /* a worn rim is narrow, however long the tube */ const S = [[L[i], n0, e0]]; if (len > .05 && (e0 || e1)) { const f = .012 / len, at = t => [L[i][0] + (L[i + 1][0] - L[i][0]) * t, L[i][1] + (L[i + 1][1] - L[i][1]) * t]; if (e0) S.push([at(f), n0, 0]); if (e1) S.push([at(1 - f), n1, 0]) } S.push([L[i + 1], n1, e1]); let o = row(S[0][0][0], S[0][0][1], S[0][1], S[0][2]); for (let q_ = 1; q_ < S.length; q_++) { const w_ = row(S[q_][0][0], S[q_][0][1], S[q_][1], S[q_][2]); /* (the outside out, or one looks through every wheel and tube from behind) */ for (let j = 0; j < n; j++) { this.t(o[j], w_[j + 1], w_[j]); this.t(o[j], o[j + 1], w_[j + 1]) } o = w_ } } return this
  }
  /** a round bar with flat ends */ rod(a, b, r, k = 0, n = 12, r1 = r) { const l = V(...a).distanceTo(V(...b)); return this.turn(a, b, [[0, 0], [0, r], [l, r1], [l, 0]], k, n) }
  /** something bent: a cable, a rail */
  bend(P, r, k = 0, n = 7, seg = 0) { const c = new T.CatmullRomCurve3(P.map(p => V(...p)), false, 'centripetal'), m = seg || Math.max(6, Math.round(c.getLength() / .06)), g = new T.TubeGeometry(c, m, r, n), p = g.attributes.position, q = g.attributes.normal, o = this.P.length / 3; for (let i = 0; i < p.count; i++) this.v(V().fromBufferAttribute(p, i), V().fromBufferAttribute(q, i), 0, k); const I = g.index; for (let i = 0; i < I.count; i += 3) this.t(o + I.getX(i), o + I.getX(i + 1), o + I.getX(i + 2)); return this }
  /** bolts: hexagons on something flat. p: where, n: which way they look */
  bolt(p, n, r = .016, h = .012, k = 0) { const a = V(...p), b = a.clone().addScaledVector(V(...n), h); return this.turn(a.toArray(), b.toArray(), [[0, r], [h, r * .9], [h, 0]], k, 6) }
  /** something stuffed and tied: a bag, a roll of canvas. */
  sack(x, y, z, a, b, c, k, r = null, seed = 1) { const g = new T.SphereGeometry(1, 22, 14), p = g.attributes.position; for (let i = 0; i < p.count; i++) { let X = p.getX(i), Y = p.getY(i), Z = p.getZ(i); const f = q => Math.sign(q) * Math.pow(Math.abs(q), .52), w = 1 + .05 * Math.sin(X * 9 + seed * 3 + Y * 5) + .04 * Math.sin(Z * 13 + seed) + .03 * Math.sin(Y * 17 + X * 11); p.setXYZ(i, f(X) * a / 2 * w, f(Y) * b / 2 * w * (1 - .10 * Math.cos(X * 14 + seed)), f(Z) * c / 2 * w) } g.computeVertexNormals(); return this.put(x, y, z, r, () => this.geo(g, k)) }
  geo(g, k = 0) { const p = g.attributes.position, n = g.attributes.normal, o = this.P.length / 3, I = g.index; for (let i = 0; i < p.count; i++) this.v(V().fromBufferAttribute(p, i), V().fromBufferAttribute(n, i), 0, k); const m = I ? I.count : p.count, x = i => o + (I ? I.getX(i) : i); for (let i = 0; i < m; i += 3) this.t(x(i), x(i + 1), x(i + 2)); return this }
  get tris() { return this.I.length / 3 }
  /** dx, dy, dz: what is to be the middle of it */
  done(dx = 0, dy = 0, dz = 0) { const g = new T.BufferGeometry(), P = new Float32Array(this.P); if (dx || dy || dz) for (let i = 0; i < P.length; i += 3) { P[i] -= dx; P[i + 1] -= dy; P[i + 2] -= dz } g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(this.N), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(this.U), 2)); g.setIndex(P.length / 3 > 65535 ? new T.Uint32BufferAttribute(this.I, 1) : new T.Uint16BufferAttribute(this.I, 1)); g.computeBoundingBox(); g.computeBoundingSphere(); return g }
}
void I4;
