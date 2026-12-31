// His hands on the rim of the hatch. They hold on to the steel, so they go where it goes; when the big gun goes he holds on harder.
import * as T from 'three'; import { S } from '../state.js'; import { MATS } from '../home/stuff.js'; import { fetched, wear } from '../dark/reach.js'; import { Hands, hold } from '../home/hands.js'; import { uncast } from '../gl.js'; import { BAR } from './armour.js'; import { EYE } from './seat.js'; import { sstep } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), ALONG = V(1, 0, 0);
/** the gloves and the sleeves, before anybody needs them */ export const prepare = side => fetched(2, side, true).then(() => wear(2, side)).catch(e => { console.warn('no hands', e) });
export class Grip {
  constructor(t) { this.t = t; this.on = false; this.k = 0; wear(2, t.side) }
  get h() { if (!this.h_ && MATS.skin) { const h = this.h_ = new Hands(this.t.rig.tu); h.floor = -9; h.reach = .10; h.eye = V(...EYE); h.mid = EYE[0]; for (const a of [h.L, h.R]) a.sh.set(EYE[0] - a.m * .20, EYE[1] - .26, EYE[2] + .05); h.off = true } return this.h_ }
  /** m: 1 the left one. Fingers over the rail and round it, from above */
  where(m) { const p = V(BAR[0] - m * .175, BAR[1] + .004, BAR[2] - .028); return hold.bail(m, p, V(m, 0, m * .10).normalize(), V(m * .10, -.42, -.90).normalize()) }
  tick(dt, want) {
    const h = this.h; if (!h) return; if (want !== this.on) { this.on = want; if (want) { h.off = false; h.L.to(() => this.where(1), .5, .05); h.R.to(() => this.where(-1), .5, .05) } else { h.off = true; for (const a of [h.L, h.R]) { a.goal = null; for (const m of a.meshes) m.visible = false } } } if (want) h.tick(Math.max(dt, 1e-4)); void S; void sstep; void ALONG
  }
  /** put away; and gone for good */
  off() { const h = this.h_; if (!h) return; h.off = true; for (const a of [h.L, h.R]) { a.goal = null; for (const m of a.meshes) m.visible = false } this.on = false } gone() { this.off(); const h = this.h_; if (h) for (const a of [h.L, h.R]) for (const m of a.meshes) { this.t.rig.tu.remove(m); uncast(m) } this.h_ = null }
}
