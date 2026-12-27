// a rough but honest stroke to try it on. x right, y up, the rower looks along -z. k: 0 the catch .. 1 the finish .. 2 the catch again
import { add, unit } from './arm.mjs';
const ease = x => x * x * (3 - 2 * x), cl = x => Math.min(1, Math.max(0, x)), mix = (a, b, t) => a + (b - a) * t, D = Math.PI / 180;
export function body(k) {                     // legs, then back, then arms; and the other way round on the way forward
  const f = k <= 1 ? k : 2 - k, legs = ease(cl(k <= 1 ? f / .72 : f / .62)), back = ease(cl(k <= 1 ? (f - .30) / .60 : (f - .35) / .45)), seat = mix(0, .50, legs), lean = mix(-28, 24, back) * D;
  const hip = [0, .30, seat], T = .50, sh = s => [s * .19, hip[1] + T * Math.cos(lean), hip[2] + T * Math.sin(lean)], neck = add(hip, [0, Math.cos(lean) * .62, Math.sin(lean) * .62]);
  return { hip, lean, L: sh(-1), R: sh(1), mouth: add(neck, [0, .06, -.09]), chest: add(hip, [0, Math.cos(lean) * .30, Math.sin(lean) * .30]) };
}
const arms = k => k <= 1 ? ease(cl((k - .55) / .45)) : 1 - ease(cl((k - 1) / .28));
/** the erg: one bar, both hands on top of it */
export function erg(k, side) { const b = body(k), a = arms(k), s = side === 'L' ? -1 : 1, z = mix(Math.min(b.L[2] - .57, 9), b.chest[2] - .17, a), y = mix(.47, .46, a); const bend = 10 * D; return { b, p: [s * .20, y, z + .035 * a], d: unit([-s * Math.cos(bend), 0, -Math.sin(bend) * .0 + Math.sin(bend) * -1]) } }
/** two oars: the lock stands .80 out, .88 of the oar is on this side of it. The oar goes from -58 to 40 degrees, and lies flat (90) on the way back */
export function scull(k, side) {
  const f = k <= 1 ? k : 2 - k, b = body(k), s = side === 'L' ? -1 : 1, g = mix(-58, 40, k <= 1 ? Math.min(1, f * .55 + .45 * ease(f)) : ease(f)) * D, y = k <= 1 ? .47 : .47 - .06 * Math.sin(Math.PI * (k - 1)) + (side === 'L' ? .03 : -.02) * Math.sin(Math.PI * cl(f)), lock = [s * .80, .47, -.09], i = .83;
  const p = [lock[0] - s * Math.cos(g) * i, y, lock[2] + Math.sin(g) * i], feather = k <= 1 ? 0 : 90 * (ease(cl((k - 1) / .12)) - ease(cl((k - 1.72) / .2))); return { b, p, d: unit([-s * Math.cos(g), (y - .47) / i, Math.sin(g)]), feather, g: g / D };
}
/** one oar for two hands, on the rower's right: the outside hand (left) on the very end, the inside hand .30 further out. The shoulders turn after the handle */
export function sweep(k, side) {
  const f = k <= 1 ? k : 2 - k, b = body(k), g = mix(-54, 33, k <= 1 ? Math.min(1, f * .55 + .45 * ease(f)) : ease(f)) * D, y = k <= 1 ? .47 : .47 - .06 * Math.sin(Math.PI * (k - 1)), lock = [.84, .47, -.12], i = side === 'L' ? 1.08 : .78, w = -g * .45, C = Math.cos(w), S = Math.sin(w);
  for (const q of ['L', 'R']) { const x = b[q][0], z = b[q][2]; b[q] = [x * C, b[q][1], z - x * S] }
  const p = [lock[0] - Math.cos(g) * i, y, lock[2] + Math.sin(g) * i], n = unit([-Math.cos(g), (y - .47) / i, Math.sin(g)]), feather = k <= 1 ? 0 : 90 * (ease(cl((k - 1) / .12)) - ease(cl((k - 1.72) / .2))); return { b, p, d: side === 'L' ? n.map(x => -x) : n, feather, g: g / D };
}
