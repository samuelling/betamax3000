// Watertown High, the night before Boston. Sixty men from the Cape asleep on cots in a gymnasium, eleven from Texas in the coal cellar, and one generator between them and the dark.
// Backwards the last of them come in from the football field through a hole in the cafeteria that closes behind them; the sprinklers drink up the corridor; the lights come back on. And then it gets quiet, and stays quiet.
import * as T from 'three'; import { G, cast, mk } from '../gl.js'; import { A, pbr } from '../assets.js'; import { height } from '../terrain.js'; import { W, addBox, bake, boxes } from '../world.js'; import { V, Works, firstIn } from './kit.js'; import { rng, clamp, lerp, sstep, TAU, rad } from '../util.js'; import { S } from '../state.js'; import * as LP from '../lamps.js'; import * as WX from '../weather.js'; import { Nav } from '../nav.js'; import { Shell } from '../shell.js'; import * as P from './school/plan.js'; import { skins } from './school/skin.js'; import { fitout, lit } from './school/fit.js'; import { rooms } from './school/rooms.js';
const PI = Math.PI, { GY, F1, F2, RF, BF, TR, CF, TT, MOON } = P; let ex = {};
/** what each kind of light looks like: tubes, work lamps, the moon (worked out from the sky), the batteries, the signs, gas, bedding, headlamps */
const TINT = [[.98, 1.0, .80], [1.12, .78, .40], [1, 1, 1], [1.05, .98, .82], [.42, .020, .012], [1.15, .50, .13], [1.2, .47, .12], [.95, 1.0, 1.08]].map(c => c.map(v => v * 1.5));
/** how bright each kind is at a moment of the tape */
export function power(t, o = []) { const d = t - TT.dark, on = d < 0 ? 1 : d < .55 ? (Math.sin(t * 71) * Math.sin(t * 37) > -.1 ? .75 - d : .12) : 0, sp = d < .9 ? 0 : d < 1.6 ? (Math.sin(t * 53) > 0 ? .8 : .1) : 1 - .25 * sstep(60, 200, d), f = .80 + .12 * Math.sin(t * 11.3) * Math.sin(t * 6.1) + .08 * Math.sin(t * 23.7), g = t - TT.gas, b = t - TT.board - 9; o[0] = on; o[1] = on; o[2] = 1; o[3] = sp; o[4] = 1; o[5] = g < 0 ? 0 : (g < 1.2 ? 1 + 5 * Math.exp(-g * 5) : 1) * f * lerp(1, .55, sstep(20, 90, g)); o[6] = b < 0 ? 0 : sstep(0, 5, b) * (.80 + .14 * Math.sin(t * 9.1) * Math.sin(t * 5.3) + .06 * Math.sin(t * 19)) * lerp(1, .5, sstep(60, 150, b)); o[7] = t > TT.out - 22 ? sstep(TT.out - 22, TT.out - 20, t) : 0; return o }
export default {
  id: 'school', no: '7', title: 'Watertown High', where: 'Columbia Street, ten past two in the morning', tape: 'a/school.tape', clock: 2 * 3600 + 10 * 60, date: 'OCT 27 2026', build1: 'unlocking the gym', next: { 0: 'ash', 1: 'ash' },
  blurb: 'Sixty of them asleep in a gymnasium, eleven of them coming up out of the coal cellar, and one generator between the two. Backwards the lights come back on, and then it gets quiet.',
  stack: 'g2', sky: 'moon', skyAz: MOON.az, sun: { el: MOON.el, az: MOON.az, col: [.56, .68, .98] }, skyK: 1.0, lamps: true, torch: true, split: 4.21, expo: 2.3, haze: { p: [.0011, .02, .0006, 200], v: [.0016, .03, .9, .0030], c: [.030, .034, .046, .72] }, wind: [.35, .2],
  bounds: [-58, 62, -44, 112], area: [-64, 68, -50, 118], amb: [['wind_loop', -26]], calm: 13, last: 20, late: 60, gap: 40, ride: 25, look: [0, 1], kin: m => m.rode && m.th < 30,
  land: { flat: true, dry: true, h(x, z) { return inside(x, z) ? -6.4 : GY }, veg(x, z) { return inside(x, z) ? 0 : z < -30 ? .5 : 0 }, craters: () => [], woods: 0, edge: 1 },
  async build(scene, q) {
    ex = this.ex = {}; W.floors = true; W.dustC = [.30, .30, .30]; const sh = ex.sh = await Shell.fetch('school', TINT), plan = P.shell(), M = ex.M = skins(); ex.shell = sh.raise(scene, M, 2);
    for (const b of plan.box) { if (b.s === 0) continue; const e = addBox((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2, (b.z0 + b.z1) / 2, (b.x1 - b.x0) / 2, (b.y1 - b.y0) / 2, (b.z1 - b.z0) / 2, 0, /maple|oak|wood|bench|track|plank/.test(b.m.py || b.m.a) ? 'wood' : /steel|chute/.test(b.m.a) ? 'hard' : 'rock'); if (b.st) e.stair = true }
    // the lamps themselves: only their glint is worked out while you play
    ex.lamps = P.lamps().filter(l => l.e > 0).map(l => { const r = P.ROOMS.find(([, a, b, c, d, e, f]) => l.at[0] > a - .3 && l.at[0] < b + .3 && l.at[2] > c - .3 && l.at[2] < d + .3 && l.at[1] > e && l.at[1] < f), c = TINT[l.g].map(v => v * l.e); return { g: l.g, l: LP.lamp(l.at, l.r, c, { dir: l.dir || undefined, cos: l.dir ? l.cos : -2, y0: r ? r[5] : -9, y1: r ? r[6] : 20, box: r ? [r[1] - .2, r[2] + .2, r[3] - .2, r[4] + .2] : null, glow: l.k === 'eye' ? .05 : l.k === 'none' ? .03 : .10 }) } });
    ex.fit = fitout(scene, plan, ex, M); rooms(ex.fit, ex, M); for (const q of ex.fit.dyn.shelves) scene.add(q.h); ex.fit.fin();
    bake(scene); W.nav = new Nav({ x0: -46, x1: 50, z0: -34, z1: 60, c: .62, r: .30 }); return { far: [] };
  },
  at(t, dt = 0, rw = null) {
    if (!ex.sh) return; ex.t = t; const k = power(t, ex.k ||= []); if (!ex.open) { ex.open = ex.sh.open(-44, 11.5, 17.5) || .5; G.uSkO.value = ex.open; const i = up(); ex.sh.tint[2] = i.map(v => v / ex.open / ex.sh.range[2]) } ex.sh.light(k); for (const l of ex.lamps) LP.dim(l.l, k[l.g]); { const g = ex.fit.glow; for (const n of ['tube', 'globe', 'warm', 'work']) lit(g[n], .015 + k[0]); lit(g.spare, k[3]) } void dt; void rw;
  },
  zone(x, y, z) { for (const [n, a, b, c, d, e, f] of P.ROOMS) if (x > a && x < b && z > c && z < d && y > e - .4 && y < f) return n; return z > 60 ? 'THE FOOTBALL FIELD' : z > 14 ? 'THE BACK LOT' : z < -29 ? 'COLUMBIA STREET' : 'THE SCHOOL GROUNDS' },
  menu(t, cam) { this.at(60 + t % 40, 0, null); cam.position.set(-38.5, 3.7, 12.6); cam.lookAt(-16, .4, -4); cam.fov = 62 }, tick() { }
};
/** where the building stands, a hand's breadth inside its outer walls */
export const inside = (x, z) => x > -41 && x < 41 && z > -25 && z < 11 && !(x > -10.2 && x < 12.2 && z > -7.2) || x > -11 && x < 11 && z > -28 && z < -20 || x > -41 && x < -12 && z > -9 && z < 13.9 || x > 40 && x < 45.4 && z > -22 && z < -20.6;
/** what an open sky does to something that faces it */
function up() { const H = G.uSH.value, f = k => Math.max(0, H.map(v => v[k]).reduce((a, h, i) => a + h * [.886227, 1.023328, 0, 0, 0, 0, -.247708, 0, -.429043][i], 0)); return ['x', 'y', 'z'].map(f) }
void T; void cast; void mk; void A; void pbr; void height; void V; void Works; void firstIn; void rng; void clamp; void TAU; void rad; void S; void WX; void boxes; void PI; void F1; void F2; void RF; void BF; void TR; void CF;
