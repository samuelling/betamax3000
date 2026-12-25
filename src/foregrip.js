// The launcher's front grip, for the left hand: a clamp plate, a post that leans a little forward, ribs, a flared foot.
// Weapon space: metres, muzzle -Z, up +Y. tools/forge/dump.mjs reads the same shape for the grip solver.
import * as T from 'three';
const LG = { x: -.0038, top: .0122, z: -.196, len: .095, lean: 11 };          // where it hangs, how long, how far its foot leans to the front (degrees)
export { LG as FG };
/** the rifle's: longer than a hand is wide, so that it shows below the fist, and slim enough for the fingertips to come all the way round */
export const RG = { x: -.0038, top: .0132, z: -.236, len: .112, lean: 10, rx: .0146, rf: .0166, rb: .0162 };
/** n rings up the post, N corners round it */
export function foregrip(n = 64, N = 40, FG = LG) {
  const { rx: X = .0118, rf: F = .0150, rb: B = .0152 } = FG, P = [], I = [], sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x) }, k = FG.lean * Math.PI / 180, dn = [0, -Math.cos(k), -Math.sin(k)], fw = [0, Math.sin(k), -Math.cos(k)];
  /** stack rings (each a function of the angle, giving x and forward offset) into a closed skin */
  const skin = rings => { const o = P.length / 3; for (const [c, r] of rings) for (let j = 0; j < N; j++) { const [x, f] = r(j / N * 2 * Math.PI); P.push(c[0] + x, c[1] + fw[1] * f, c[2] + fw[2] * f) } const m = rings.length; for (let i = 0; i < m - 1; i++) for (let j = 0; j < N; j++) { const a = o + i * N + j, b = o + i * N + (j + 1) % N, c = a + N, d = b + N; I.push(a, c, b, b, c, d) } for (const [i, s] of [[0, 1], [m - 1, 0]]) { const q = P.length / 3, c = rings[i][0]; P.push(...c); for (let j = 0; j < N; j++) { const a = o + i * N + j, b = o + i * N + (j + 1) % N; s ? I.push(q, a, b) : I.push(q, b, a) } } };
  const sq = (t, e) => Math.sign(t) * Math.abs(t) ** e, oval = (rx, rf, rb, e = .72) => a => [rx * sq(Math.cos(a), e), (Math.sin(a) > 0 ? rf : rb) * sq(Math.sin(a), e)];
  // the post
  const L = FG.len - .0065, R = [], y0 = FG.top - .0060; for (let i = 0; i <= n; i++) {
    const s = i / n, l = s * L, neck = 1 - sm(0, .13, s), foot = sm(.86, .97, s), sw = Math.sin(Math.PI * sm(.1, .9, s)), end = s > .965 ? Math.sqrt(Math.max(.05, 1 - ((s - .965) / .036) ** 2)) : 1, rib = s > .17 && s < .84 ? .00042 * (Math.cos(l * 2 * Math.PI / .0048) > -.25 ? 1 : -1) * sm(.17, .19, s) * (1 - sm(.82, .84, s)) : 0, seam = Math.abs(s - .885) < .009 ? -.0007 : 0;
    R.push([[FG.x + dn[0] * l, y0 + dn[1] * l, FG.z + dn[2] * l], oval((X + .0010 * sw + .0012 * foot + .0006 * neck + rib + seam) * end, (F + .0010 * sw + .0030 * foot + .0075 * neck + rib + seam) * end, (B + .0014 * sw + .0022 * foot + .0075 * neck + rib + seam) * end)]) }
  skin(R);
  // the plate that clamps it to the rail
  const pl = [[0, .90], [.0008, 1], [.0052, 1], [.0060, .93]].map(([d, s]) => [[FG.x, FG.top - d, FG.z + .001], a => [.0118 * s * sq(Math.cos(a), .30), .0310 * s * sq(Math.sin(a), .30)]]), keep = fw.slice(); fw[1] = 0; fw[2] = -1; skin(pl);
  // two screws in the plate's ends
  if (n > 40) for (const z of [-.0245, .0245]) skin([[0, .0034], [.0008, .0034], [.0011, .0030], [.0011, .0016], [.0004, .0015]].map(([d, r]) => [[FG.x, FG.top - .0060 - d, FG.z + .001 + z], a => [r * Math.cos(a), r * Math.sin(a)]])); fw[1] = keep[1]; fw[2] = keep[2];
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(P.length / 3 * 2), 2)); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
