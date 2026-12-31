// A tank that stands somewhere: its pieces hung in one another, its wheels on their arms, eighty links a side.
import * as T from 'three'; import { S } from '../state.js'; import { cast, uncast } from '../gl.js'; import { A, prims } from '../assets.js'; import { parts, marks, inks, RING, TRUN, HATCH, TRK, LOOP, PITCH } from './armour.js'; import { clamp } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), m1 = new T.Matrix4(), PI = Math.PI, FAR = 34;
export class Rig {
  /** side: 0 the North, 1 the South. n: which number it has */
  constructor(scene, side = 0, n = 0) {
    const P = this.p = parts(), M = P.mat[side], g = this.g = new T.Group(); this.scene = scene; this.side = side; g.userData.keep = 1; this.lod = 0; this.lods = []; const mesh = (n, to, far = 2) => { const m = new T.Mesh(P.geo[n][0], M[n]); to.add(m); cast(m, far); this.lods.push([m, P.geo[n]]); return m };
    this.hull = mesh('hull', g, 3); this.tu = new T.Group(); this.tu.position.set(...RING); g.add(this.tu); mesh('turret', this.tu, 3); this.gu = new T.Group(); this.gu.position.set(...TRUN); this.tu.add(this.gu); this.tube = mesh('gun', this.gu, 3); if (A.models.fifty) { /* the loader has one of his own, on the ring of his hatch */ const q = this.fifty = new T.Group(); q.position.set(-.58, 1.13, .02); q.rotation.x = .03; for (const p of prims('fifty', 1)) { if (!/^(main|can|yoke)$/.test(p.part)) continue; const m = new T.Mesh(p.geo, p.mat); q.add(m); cast(m, 1) } this.tu.add(q) } this.mk = new T.Mesh(marks(n), inks()[side]); g.add(this.mk);
    const inst = (n, c, far) => { const l = [0, 1].map(k => { const m = new T.InstancedMesh(P.geo[n][k].clone(), M[n], c); m.frustumCulled = false; m.geometry.boundingSphere = new T.Sphere(V(), 1e9); g.add(m); cast(m, far); m.visible = !k; return m }); return l };
    this.wh = inst('wheel', 16, 2); this.sp = inst('spro', 2, 1); this.li = inst('link', TRK.n * 2, 2); this.up = [new Float32Array(7), new Float32Array(7)]; this.arm = [new Float32Array(7), new Float32Array(7)]; scene.add(g); this.run(0, 0, 0)
  }
  /** a, b: how far each track has run (metres, left and right). dt: how fast the wheels may follow the ground (up: where each of them would like to be) */
  run(a, b, dt = 1) {
    const { S: L, N, len } = LOOP, k = this.lod, W = this.wh[k], K = this.li[k], X = this.sp[k], A = [a, b]; let w = 0, l = 0; for (let s = 0; s < 2; s++) {
      const d = this.arm[s], u = this.up[s], sg = s ? 1 : -1, q = Math.min(1, dt * 22); for (let i = 0; i < 7; i++) d[i] += (clamp(u[i], -.13, .15) - d[i]) * q; const put = (I, n, y, z, r, x) => { const c = Math.cos(r), e = Math.sin(r), m = m1.elements; /* the left ones look the other way */ m[0] = sg; m[1] = 0; m[2] = 0; m[4] = 0; m[5] = c; m[6] = e; m[8] = 0; m[9] = -e * sg; m[10] = c * sg; m[12] = x; m[13] = y; m[14] = z; m[3] = m[7] = m[11] = 0; m[15] = 1; I.setMatrixAt(n, m1) };
      for (let i = 0; i < 7; i++) put(W, w++, TRK.y + d[i], TRK.wheel[i], -A[s] / TRK.r, sg * TRK.x); put(W, w++, TRK.idler[1], TRK.idler[0], -A[s] / TRK.idler[2], sg * TRK.x); put(X, s, TRK.spro[1], TRK.spro[0], -A[s] / (TRK.spro[2] + .036), sg * TRK.x);
      /* the links: over the front and down, along the ground to the back, and home. When it drives forward the lower run stands still on the ground, which is to say it goes back under the hull */ const at = (t, o) => { const f = ((t / len) % 1 + 1) % 1 * N, i = Math.floor(f), j = (i + 1) % N, e = f - i, p = i * 6, r = j * 6; let y = L[p + 1] + (L[r + 1] - L[p + 1]) * e; const k0 = L[p + 2]; if (k0 >= 0) y += (d[k0] * (1 - L[p + 3]) + d[k0 + 1] * L[p + 3]) * L[p + 4]; o[0] = L[p] + (L[r] - L[p]) * e; o[1] = y }, p0 = [0, 0], p1 = [0, 0]; for (let i = 0; i < TRK.n; i++) { const t = i * PITCH.v + A[s]; at(t - .085, p0); at(t + .085, p1); const dz = p1[0] - p0[0], dy = p1[1] - p0[1], n = Math.hypot(dz, dy) || 1, c = dz / n, e = dy / n, m = m1.elements; /* z along it, y towards the wheels: inside the loop */ m[0] = 1; m[1] = m[2] = m[3] = 0; m[4] = 0; m[5] = c; m[6] = -e; m[7] = 0; m[8] = 0; m[9] = e; m[10] = c; m[11] = 0; m[12] = sg * TRK.x; m[13] = (p0[1] + p1[1]) / 2; m[14] = (p0[0] + p1[0]) / 2; m[15] = 1; K.setMatrixAt(l++, m1) }
    } for (const m of [W, X, K]) m.instanceMatrix.needsUpdate = true
  }
  /** near or far */
  near(d) { const k = d > (this.lod ? FAR - 3 : FAR + 3) || S.light ? 1 : 0; if (k === this.lod) return; this.lod = k; for (const [m, g] of this.lods) m.geometry = g[k]; for (const l of [this.wh, this.sp, this.li]) l.forEach((m, i) => { m.visible = i === k }); this.mk.visible = d < 90 }
  set shown(on) { this.g.visible = on }
  gone() { this.scene.remove(this.g); this.g.traverse(o => { if (o.isMesh) uncast(o) }) }
}
void HATCH; void PI;
