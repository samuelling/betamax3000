// What the building sounds like: a generator in the yard for as long as it runs, water, three fires, a clock, and sixty people asleep.
import * as T from 'three'; import * as AU from '../../audio.js'; import { S } from '../../state.js'; import { TT, BEDS, GY, F2 } from './story.js'; import { clamp, lerp, R } from '../../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(); const HEADS = []; for (let i = 0; i < 9; i++) for (const y of [0, F2]) HEADS.push([-36 + i * 9, y + 1.6, -17]); HEADS.push([9, 1.4, -11.6], [15, 1.4, -11.6], [-8, F2 + 1.4, -24], [0, F2 + 1.4, -24], [8, F2 + 1.4, -24]);
export class Sounds {
  constructor(ex) { this.ex = ex; this.l = {}; this.sn = 1 }
  loop(n, id, vol, unit, max) { return this.l[id] ||= AU.loop3(n, vol, unit, max) }
  tick(t, dt) {
    const c = S.cam?.position, ex = this.ex, k = ex.k; if (!c || !(dt > 0) || dt > .5) return; const inn = c.y < 9 && c.x > -42 && c.x < 42 && c.z > -29 && c.z < 14 && !(c.x > -11 && c.x < 13 && c.z > -8);
    const g = t < TT.dark ? 1 - (ex.fail || 0) : 0; if (g || this.l.gen) this.loop('gen_loop', 'gen', 3, 3.2, 70).at(a.set(5.2, GY + 1, 1.2), g * (inn ? .42 : 1), dt);
    const wet = t > TT.water && t < TT.wet + 4 ? 1 : 0; if (wet || this.l.wet) { let b = HEADS[0], m = 1e9; for (const h of HEADS) { const d = (h[0] - c.x) ** 2 + (h[2] - c.z) ** 2 + ((h[1] - c.y) * 3) ** 2; if (d < m) { m = d; b = h } } this.loop('shower_loop', 'wet', 2, 4, 40).at(a.set(lerp(b[0], c.x, .5), b[1], lerp(b[2], c.z, .5)), wet, dt) }
    if (k) for (const [id, i, x, y, z] of [['lab', 5, 12, 1, -11.5], ['gym', 6, -24.6, GY + .6, 3]]) if (k[i] > 0 || this.l[id]) this.loop('fire_loop', id, 6, 4.5, 50).at(a.set(x, y, z), clamp(k[i], 0, 1.3), dt); if (ex.hot) { const u = t > TT.bus ? 1 : 0; if (u || this.l.bus) this.loop('fire_loop', 'bus', 9, 9, 110).at(a.set(-13.5, GY + 2, 52.6), u, dt) }
    const q = t < TT.dark && !(ex.fail > .5) ? 1 : 0; if (q || this.l.tick) this.loop('clock_loop', 'tick', -9, 1.6, 9).at(a.set(clamp(c.x, -38, 38), c.y > 4 ? F2 + 2.6 : 2.6, -18.9), inn && c.z < -14.5 && c.y > -.5 ? q : 0, dt);
    if (t < TT.open - 3 && !S.walk && (this.sn -= dt) <= 0) { const near = BEDS.filter(b => b.up > 0 && Math.hypot(b.x - c.x, b.z - c.z) < 13); this.sn = near.length ? R.r(.5, 1.7) : 2; if (near.length && c.y < 6) { const b = R.pick(near); AU.play3('snore', a.set(b.x, GY + .6, b.z).clone(), R.r(-13, -4), R.r(.82, 1.14), 16, 2.2) } }
    void V }
  stop() { for (const id in this.l) this.l[id].stop(); this.l = {} }
}
