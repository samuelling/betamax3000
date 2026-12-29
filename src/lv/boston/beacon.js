// Explore: One Beacon Street, thirty-six floors, on demand. On the tape it takes ten shells in a minute and its back breaks at FALL.t0. Here nobody shoots at it: three charges at its foot, and then what the shells did happens within two
// seconds, one floor after the other, as if somebody had wired it, and down it comes. All of it (the pieces, the windows, the cloud, the hill it leaves) was a function of the time already; it only gets a clock of its own.
import * as T from 'three'; import { S } from '../../state.js'; import { floorAt } from '../../world.js'; import { D } from '../../ruin.js'; import * as FR from '../../frail.js'; import * as FX from '../../fx.js'; import { play3, playD } from '../../audio.js'; import { TW } from './map.js'; import * as PL from './plan.js'; import { out, inn } from './tower.js'; import { R, TAU } from '../../util.js';
const { FALL, HX, HZ, FH, TOP } = PL, T0 = FALL.t0, LEAD = 2.3, STEP = .19, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
/** what the shells broke, moved up to just before the end. Before anything asks when that was */
export function hurry(fall) { const H = FALL.hits; for (let i = 0; i < fall.n; i++) { const t = fall.t[i]; if (!fall.m[i] || t >= T0 - 1) continue; let k = 0; while (k < H.length - 1 && H[k + 1][0] <= t + .02) k++; const to = T0 - LEAD + k * STEP + Math.max(0, t - H[k][0]); fall.t[i] = to; if (fall.gone[i] < 1e8) fall.gone[i] += to - t } fall.first = T0 - LEAD - .05 }
/** what one hears of it, in seconds from the moment its back breaks: at first steel, then floor upon floor, faster and faster, and the ground */
const LOUD = (() => { const l = []; for (let u = -.4; u < 2.2; u += .55) l.push([u, 'groan', 9, .55, .8]); for (let u = .8, k = 0; u < 13.5; u += .62 - Math.min(.34, u * .04), k++) l.push([u, k % 3 ? 'collapse' : 'debris', 9, .34, .62]); for (const u of [5.4, 6.1, 7.0, 8.2]) l.push([u, 'explosion_big', 6, .34, .42]); return l.sort((a, b) => a[0] - b[0]) })();
/** the same for the tape, where it has a time of its own and is heard both ways round (fxtape.js): forwards in the wide shot the chapter opens with, backwards while the slab one stands on goes up. Fewer of them, because backwards all of it is over in five seconds */
export const noises = () => LOUD.filter((q, i) => i % 5 !== 2 && i % 5 !== 4).map(([u, n, v, a, b], i) => { const h = k => (i * 7919 + k * 104729) % 997 / 997; return { t: T0 + u, s: [n, TW.x + (h(1) - .5) * 40, TW.y + Math.max(6, TOP * (1 - Math.max(0, u) / 9) ** 1.4 * .8), TW.z + (h(2) - .5) * 28, v - 5, a + (b - a) * h(3), 2600, 190, 0] } });
export class Beacon {
  constructor() {
    const c = Math.abs(Math.cos(TW.yaw)), n = Math.abs(Math.sin(TW.yaw)); this.k = 0; this.u = -9;
    this.f = FR.tough({ p: [TW.x, TW.y - 2, TW.z], h: 60, r: .6, w: [HX * c + HZ * n - 1.5, HX * n + HZ * c - 1.5], need: 1.2, hold: 3.9, run: 27, snd: 'impact_rock', bits: [['lump', [.40, .39, .37], 16, [.6, .4, .5]], ['glass', [.6, .7, .7], 20, 1]], set() { }, wound: p => this.wound(p) });
    this.hits = FALL.hits.map(([, s, i, f]) => { const [sx, sz, sy] = PL.skin(s, i), nx = Math.sin(sy), nz = Math.cos(sy); return { p: out(sx + nx * .8, f * FH + 2, sz + nz * .8), nx, nz } })
  }
  wound(p) { const n = this.f.hits.length; play3('impact_rock', p, 8, .42, 700, 50); playD('groan', V(TW.x, TW.y + 24, TW.z), 8, R.r(.6, .75), 1400, 110); FX.shake(p, .3, 60); S.ms?.tell('beacon' + n, n > 1 ? 'Something gave, high up. One more' : 'Thirty-six floors. It takes more than that', 4) }
  /** which second of the tape it is over there. t: which one it is everywhere else */
  time(t) { return this.f.t0 === undefined ? t : T0 - LEAD - .3 + D.t - this.f.t0 }
  /** he comes near it, and hears what it takes. And whoever stands in the middle of the rubble while it goes back up is not walled in: it sets him down in front of the nearest side */
  near(u) {
    const p = S.player; if (!p?.pos || this.said && !D.back) return; const q = inn(p.pos.x, p.pos.y, p.pos.z, this.q ||= V()), a = Math.abs(q.x) - HX, b = Math.abs(q.z) - HZ; if (q.y > 30) return;
    if (!D.back) { if (Math.max(a, b) < 24 && this.f.t0 === undefined) { this.said = 1; S.ms?.tell('tower', 'One Beacon Street. Three charges at its foot, and all thirty-six floors come down', 7) } return }
    if (!(this.u >= .6 && u < .6) || a > .6 || b > .6) return; if (a > b) q.x = Math.sign(q.x || 1) * (HX + 2.4); else q.z = Math.sign(q.z || 1) * (HZ + 2.4); const o = out(q.x, 0, q.z); p.pos.set(o.x, floorAt(o.x, o.z, TW.y + 6, .4), o.z); p.vel.set(0, 0, 0); p.gnd = true; S.pipe.fx.tear = 1
  }
  tick() {
    const f = this.f; this.near(f.t0 === undefined ? -9 : D.t - f.t0 - LEAD - .3); if (f.t0 === undefined || D.back) { this.u = f.t0 === undefined ? -9 : D.t - f.t0 - LEAD - .3; return } const u = D.t - f.t0 - LEAD - .3, was = this.u; this.u = u;
    this.hits.forEach(({ p, nx, nz }, k) => { const at = -LEAD + k * STEP; if (was >= at || u < at) return; FX.explosion(p, 2.1, { nodig: true, w: .1 }); for (let j = 0; j < 9; j++) FX.puff('burst', p.x + R.r(-3, 3), p.y + R.r(-2, 2), p.z + R.r(-3, 3), { life: R.r(3, 6), size: [3, R.r(9, 15)], col: [.36, .33, .29], alpha: .6, vel: [nx * R.r(2, 12), R.r(-1, 4), nz * R.r(2, 12)], drag: 1.1, wind: .8, rot: R() * TAU }) });
    for (const [at, n, v, a, b] of LOUD) { if (was >= at || u < at) continue; const q = V(TW.x + R.r(-20, 20), TW.y + Math.max(6, TOP * (1 - Math.max(0, at) / 9) ** 1.4 * .8), TW.z + R.r(-14, 14)); playD(n, q, v, R.r(a, b), 2600, 190); if (at > .5) FX.shake(q, .30, 260) }
  }
}
