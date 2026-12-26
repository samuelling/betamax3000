// The tower as a list of what it is made of: every panel of its skin, every slab, every wall of its core. The same list feeds the picture (tower.js) and the simulation of its fall (tools/fall.mjs), so number 1,204 is the same piece of concrete in both.
import { TW } from './map.js';
/** in its own frame: x along its long side, z out towards Beacon Street, y up from the pavement */
export const BAY = TW.bay, HX = TW.nx * BAY / 2, HZ = TW.nz * BAY / 2, N = TW.n, FH = TW.fh, TOP = N * FH;
/** the floor one can walk on, and the core in the middle of it */ export const F0 = N - 1, CX = 2 * BAY, CZ = BAY;
/** pieces per floor of the slab, along and across */ export const SX = 5, SZ = 7, TX = 2 * HX / SX, TZ = 2 * HZ / SZ;
export const KIND = { skin: 0, slab: 1, core: 2, roof: 3, lobby: 4 };
/** where a piece of the skin stands: side 0 south, 1 east, 2 north, 3 west; i: which bay, from the left as one looks at it */
export function skin(s, i) { const long = s % 2 === 0, n = long ? TW.nx : TW.nz, w = (i + .5 - n / 2) * BAY; return s === 0 ? [w, HZ, 0] : s === 1 ? [HX, -w, Math.PI / 2] : s === 2 ? [-w, -HZ, Math.PI] : [-HX, w, -Math.PI / 2] }
let P = null; export function pieces() {
  if (P) return P; P = []; const add = (k, f, x, y, z, hx, hy, hz, yaw = 0, o = {}) => { P.push({ i: P.length, k, f, x, y, z, hx, hy, hz, yaw, ...o }); return P.length - 1 };
  for (let s = 0; s < 4; s++) for (let i = 0; i < (s % 2 ? TW.nz : TW.nx); i++) { const [x, z, yaw] = skin(s, i), nx = Math.sin(yaw), nz = Math.cos(yaw), T = .28; add(KIND.lobby, 0, x - nx * T, FH, z - nz * T, BAY / 2, FH, T, yaw, { s, b: i }); for (let f = 2; f < N; f++) add(KIND.skin, f, x - nx * T, f * FH + FH / 2, z - nz * T, BAY / 2, FH / 2, T, yaw, { s, b: i }); add(KIND.skin, N, x - nx * T, TOP + .72, z - nz * T, BAY / 2, .72, T, yaw, { s, b: i }) }
  for (let f = 1; f <= N; f++) { if (f === 1) continue; for (let j = 0; j < SZ; j++) for (let i = 0; i < SX; i++) add(KIND.slab, f, -HX + (i + .5) * TX, f * FH - .19, -HZ + (j + .5) * TZ, TX / 2, .19, TZ / 2, 0, { u: i, v: j }) }
  for (let f = 0; f < N; f += 2) { const y = f * FH + FH, h = FH; for (const e of [-1, 1]) { for (const q of [-1, 1]) add(KIND.core, f, q * CX / 2, y, e * CZ, CX / 2, h, .2); add(KIND.core, f, e * CX, y, 0, .2, h, CZ) } }
  // on the roof: the room for the lifts and the fans, three chillers, the mast
  add(KIND.roof, N, -5, TOP + 3, -8.5, 13, 3, 7); add(KIND.roof, N, 17, TOP + 1.6, -11, 4, 1.6, 3); add(KIND.roof, N, 26, TOP + 1.6, -11, 3.4, 1.6, 3); add(KIND.roof, N, -25, TOP + 1.3, -12, 3.6, 1.3, 2.6); add(KIND.roof, N, -14, TOP + 6 + 5.5, -8.5, .3, 5.5, .3); return P;
}
/** which piece of the slab of floor f lies under (x, z) */ let S0 = null; export function under(f, x, z) { if (!S0) { S0 = {}; for (const p of pieces()) if (p.k === KIND.slab) S0[p.f * 100 + p.v * 10 + p.u] = p.i } const i = Math.max(0, Math.min(SX - 1, Math.floor((x + HX) / TX))), j = Math.max(0, Math.min(SZ - 1, Math.floor((z + HZ) / TZ))); return S0[f * 100 + j * 10 + i] }
/** when it falls: T0 the second its back breaks, and how long until the last of it lies still */ /** and before that what the guns do to the floors in the middle: when, which side, which bay, which floor */ export const FALL = { t0: 245, dur: 21, hz: 8, hits: [[172, 0, 3, 11], [181, 3, 2, 12], [190.5, 0, 6, 13], [198, 0, 2, 10], [207, 3, 4, 11], [214.5, 0, 5, 11], [222, 0, 8, 12], [229, 1, 1, 12], [234, 0, 4, 13], [238.5, 3, 1, 10]] };
