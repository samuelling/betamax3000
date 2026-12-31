// The head and shoulders of whoever stands in the hatch, for everybody who sees the tank from outside.
import * as T from 'three'; import * as C from '../crowd.js'; import * as M from '../men.js'; const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export class Crew {
  constructor(t, o = {}) { this.t = t; const b = this.b = new C.Body(t.side); Object.assign(b, { nogun: true, pack: false, nvg: false, scale: 1, ride: true, live: true, hd: o.hd ?? 0 }); b.reach = [1, -1].map(m => ({ p: V(), k: 1, left: m > 0, pose: 'grip' })); b.play('stand', 0); this.on = false; this.dn = 0 }
  show(on) { if (on === this.on) return; this.on = on; const L = M.H.crew ||= []; if (on) L.push(this.b); else { const i = L.indexOf(this.b); if (i >= 0) L.splice(i, 1) } }
  /** down: how far he has ducked into it, 0..1 */
  tick(dt, yaw, down = 0) { if (!this.on) return; const b = this.b, t = this.t, { bar: BAR, hatch: HATCH, eye } = t.D, m = t.rig.tu.matrixWorld; b.pos.set(HATCH[0], eye[1] - 1.62 - .75 * down, HATCH[2] - .10).applyMatrix4(m); b.yaw = yaw ?? t.yaw + t.ty; b.lean = 0; for (const [i, s] of [1, -1].entries()) { const r = b.reach[i]; r.p.set(BAR[0] - s * .175, BAR[1] + .02, BAR[2] + .05).applyMatrix4(m); r.k = down > .3 ? 0 : 1 } b.step(dt) }
  gone() { this.show(false); this.b.release() }
}
