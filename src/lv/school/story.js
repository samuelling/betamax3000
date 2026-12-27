// What happens when in Watertown High, in seconds of the tape, and who sleeps where. The building (live.js) and the men (tapes/school.js) both go by this.
import * as T from 'three'; import * as P from './plan.js'; import { rng, clamp, lerp } from '../../util.js';
export const TT = P.TT, { GY, F1, F2, BF, TR, CF } = P;
/** every cot: up is when its man gets up (0: he is on watch and it is empty; 999: he never does) */
export const BEDS = (() => { const r = rng(2610), l = P.cots().map(([x, z, yaw], i) => ({ i, x, z, yaw, up: 999, v: i % 3 })); const watch = [4, 9, 16, 24, 31, 38, 45, 50], late = new Set([1, 2, 6, 11, 13, 18, 21, 25, 27, 30, 33, 35, 40, 42, 43, 47, 49, 52]); for (const b of l) { if (watch.includes(b.i)) b.up = 0; else if (!late.has(b.i)) b.up = TT.open - 1.6 + 1.0 * r() + 5.2 * Math.pow(r(), 1.4) + (b.z < 0 ? .4 : 0) } l[14].up = TT.open - 2.6; l[37].up = TT.open - 1.9; return l })();
/** where a man lies on his cot, and which way his head points */
export const lying = b => ({ x: b.x, z: b.z, y: GY + .47, yaw: b.yaw });
/** the captain's son, and an empty one near the door that is the captain's own */
export const SON = 23, OWN = 9;
/** the three trucks that come for Texas over the grass: when they turn in at the gate, when and where they stop, when they leave */
export const TRUCKS = [{ t0: 226, t1: 237, at: [8, 82], go: 316 }, { t0: 229, t1: 241, at: [21, 90], go: 319.5 }, { t0: 233, t1: 246, at: [-7, 93], go: 323 }]; const cv = {}, A3 = new T.Vector3(), B3 = new T.Vector3(), line = l => { const c = new T.CatmullRomCurve3(l.map(p => new T.Vector3(p[0], 0, p[1])), false, 'centripetal'); c.arcLengthDivisions = 260; return c };
/** where truck i is at t: pos, yaw, whether one can get on, how fast it goes (0 or 1), whether it is there at all */
export function truck(i, t, o = {}) {
  const q = TRUCKS[i], [x, z] = q.at, c = cv[i] ||= [line([[150, 98], [96, 97.6], [66, 97.4], [46, 96.5], [x + 14, z + 3.2], [x, z]]), line([[x, z], [x - 11, z - 1.6], [x - 17, z + 4], [x - 11, z + 11 - i], [x + 6, 103 - i * .6], [44, 99.8], [66, 97.6], [96, 97.4], [170, 97]])], out = t >= q.go, k = out ? clamp((t - q.go) / 15, 0, 1) : clamp((t - q.t0) / (q.t1 - q.t0), 0, 1), u = out ? .11 * k + .89 * k * k : 1 - (1 - k) * (1 - k * .82), p = c[+out].getPointAt(clamp(u, 0, 1), A3), n = c[+out].getTangentAt(clamp(u, .0005, .9995), B3);
  o.pos ||= new T.Vector3(); o.pos.set(p.x, GY + .05, p.z); o.yaw = Math.atan2(-n.x, -n.z); o.open = t > q.t1 + .3 && t < q.go - 1.5; o.out = false; o.v = out ? 1 : k > 0 && k < 1 ? 1 : 0; o.on = t > q.t0 - .5; o.gone = t >= q.go - .2; return o
}
export { P }; void F1; void F2; void BF; void TR; void CF; void lerp;
