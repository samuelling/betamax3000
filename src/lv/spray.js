// What something large that has come apart (shatter.js) does to the water it falls into: a column for each of the bigger pieces, and the sound of it. All of it is worked out from how long ago the piece went in, so it goes back down as well.
import * as T from 'three'; import { S } from '../state.js'; import * as FX from '../fx.js'; import { play3 } from '../audio.js'; import { R, clamp } from '../util.js';
const HZ = 30, a1 = new T.Vector3();
export class Spray {
  constructor() { this.l = []; this.tl = -1; this.ts = 0 }
  /** sh: what falls; wait(piece): how much later than the rest it lets go; wet(x, z): is there water? */
  of(sh, wait, wet, y = .4) {
    const { n, ch, F, Tk } = sh, l = []; for (const q of ch) for (let f = 1; f < F; f++) { const e = (f * n + q.i) * 7; if (q.c.y + Tk[e + 1] > y) continue; const x = q.c.x + Tk[e], z = q.c.z + Tk[e + 2]; if (wet(x, z)) l.push({ t: f / HZ + wait(q), x, z, A: q.A }); break }
    l.sort((a, b) => b.A - a.A); this.l = l.slice(0, S.light ? 14 : 34).sort((a, b) => a.t - b.t).map(q => ({ ...q, sz: clamp(Math.sqrt(q.A) * .11, .5, 1.5), p: null })); this.tl = -1; return this
  }
  /** u: seconds since it began, -1: it stands. back: the clock runs backwards */
  hear(u, back) { if (u > 0 && !back) for (const q of this.l) if (q.t > this.tl && q.t <= u && S.clock - this.ts > .10) { this.ts = S.clock; play3('splash_big', a1.set(q.x, 0, q.z).clone(), 5, R.r(.62, .85), 700, 60) } this.tl = u }
  puffs(o, cp, fw, u) {
    if (u < 0) return; for (const q of this.l) { const a = u - q.t; if (a < 0 || a > 3.4) continue; q.p ||= [0, .9, 1.7].map((_, i) => { const c = FX.capture('puff', ['splash', q.x + (i ? (i - 1.5) * 6 * q.sz : 0), 0, q.z + (i ? (i & 1 ? 3 : -3) * q.sz : 0), { life: 2.3 + i * .3, size: [9 * q.sz * (1 - i * .18), 12 * q.sz * (1 - i * .16)], col: [.40, .43, .45], alpha: .9, anchor: 0 }], 7 + i, 0).p[0]; c.b = i * .10; return c }); for (const p of q.p) { const t = a - p.b; if (t < 0 || t >= p.life) continue; p.t = t; p.d = (p.x - cp.x) * fw.x + (p.y - cp.y) * fw.y + (p.z - cp.z) * fw.z; if (p.d > -p.s1) o.push(p) } }
  }
}
