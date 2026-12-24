// What is round you, felt out one ray at a time: how far the walls are, what they are made of, whether there is a roof. It decides how your own shots come back to you.
import { Vector3 } from 'three'; import { S } from './state.js'; import { ray, hit } from './world.js'; import { clamp, lerp } from './util.js';
const N = 8, D = new Float32Array(N + 1).fill(400), K = new Float32Array(N + 1); let k = 0, first = true, o = null, d = null;
/** roof: 0 under the sky, 1 indoors. big: a hall and not a room. steel: how much of what is round you is metal. town: how much of the sky line is walls. walls: the nearest few, [distance, compass angle, how well it throws sound back] */
export const SP = { roof: 0, big: 0, steel: 0, town: 0, walls: [], up: 99 };
const HARD = { metal: 1, rock: .95, plaster: .9, wood: .72, glass: .85, sand: .16, grass: .1, water: .3, cloth: .1, flesh: 0 };
export function feel(dt) {
  o ??= new Vector3(); d ??= new Vector3(); const c = S.cam, n = first ? N + 1 : 1; for (let j = 0; j < n; j++) { const a = k / N * Math.PI * 2; o.copy(c.position); if (k === N) d.set(.05, 1, .03).normalize(); else d.set(Math.sin(a), .06, Math.cos(a)).normalize(); const on = ray(o, d, k === N ? 30 : 60, false); D[k] = on ? Math.max(.4, hit.t) : k === N ? 99 : 200; K[k] = on ? (HARD[hit.surf] ?? .7) * (k < N && Math.abs(hit.n.y) > .7 ? .3 : 1) : 0; if (on && hit.surf === 'metal') K[k] += 1; k = (k + 1) % (N + 1) } first = false;
  let shut = 0, sum = 0, near = 0, met = 0, w = 0; for (let i = 0; i < N; i++) { const h = K[i] > 1 ? K[i] - 1 : K[i]; if (D[i] < 24 && h > .3) { shut++; sum += D[i]; w++; if (K[i] > 1) met++ } if (D[i] > 3 && D[i] < 58 && h > .5) near++ }
  const e = 1 - Math.exp(-dt * 7), mean = w ? sum / w : 60, up = D[N], lid = up < 16 ? 1 : 0; SP.up = up; SP.roof = lerp(SP.roof, lid * clamp((shut - 3) / 3, 0, 1), e); SP.big = lerp(SP.big, clamp((mean + up * .8 - 9) / 8, 0, 1), e); SP.steel = lerp(SP.steel, clamp((w ? met / w : 0) * 1.3 + (K[N] > 1 ? .3 : 0), 0, 1), e); SP.town = lerp(SP.town, clamp((near - 1) / 4, 0, 1), e);
  if (k === 0) { const l = []; for (let i = 0; i < N; i++) { const h = K[i] > 1 ? 1 : K[i]; if (D[i] > 3.4 && D[i] < 56 && h > .3) l.push([D[i], i / N * Math.PI * 2, h]) } l.sort((a, b) => a[0] / a[2] - b[0] / b[2]); SP.walls = []; for (const q of l) if (SP.walls.length < 3 && !SP.walls.some(p => Math.abs(p[0] - q[0]) < 1.2)) SP.walls.push(q) }
}
/** after a jump to somewhere else everything has to be felt again */ export const forget = () => { first = true; k = 0 };
