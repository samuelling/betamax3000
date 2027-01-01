// The head and shoulders of whoever stands in the hatch, for everybody who sees the tank from outside.
import * as T from 'three'; import * as C from '../crowd.js'; import * as M from '../men.js'; const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export class Crew {
  constructor(t, o = {}) { this.t = t; const b = this.b = new C.Body(t.side); Object.assign(b, { nogun: true, pack: false, nvg: false, scale: 1, ride: true, live: true, hd: o.hd ?? 0 }); b.reach = [1, -1].map(m => ({ p: V(), k: 1, left: m > 0, pose: 'grip' })); b.play('stand', 0); this.on = false; this.dn = 0 }
  show(on) { if (on === this.on) return; this.on = on; const L = M.H.crew ||= []; if (on) L.push(this.b); else { const i = L.indexOf(this.b); if (i >= 0) L.splice(i, 1) } }
  /** down: how far he has ducked into it, 0..1 */
  tick(dt, yaw, down = 0) { if (!this.on) return; const b = this.b, t = this.t, { bar: BAR, hatch: HATCH, eye } = t.D, m = t.rig.tu.matrixWorld; b.pos.set(HATCH[0], eye[1] - 1.62 - .75 * down, HATCH[2] - .10).applyMatrix4(m); b.yaw = yaw ?? t.yaw + t.ty; b.lean = 0; for (const [i, s] of [1, -1].entries()) { const r = b.reach[i]; r.p.set(BAR[0] - s * .175, BAR[1] + .02, BAR[2] + .05).applyMatrix4(m); r.k = down > .3 ? 0 : 1 } b.step(dt) }
  gone() { this.show(false); this.b.release() }
}
/** And whoever sits at the wheel of a car, for everybody who looks in through the glass: both hands on it, and his eyes on the road */
export class Driver {
  constructor(t, team = 0) { this.t = t; const b = this.b = new C.Body(team); Object.assign(b, { nogun: true, pack: false, nvg: false, scale: .97, ride: true, live: true, hd: 0 }); b.reach = [1, -1].map(m => ({ p: V(), k: 1, left: m > 0, pose: 'grip' })); b.play('drive', 0); this.on = false; this.a = 0 }
  show(on) { if (on === this.on) return; this.on = on; const L = M.H.crew ||= []; if (on) L.push(this.b); else { const i = L.indexOf(this.b); if (i >= 0) L.splice(i, 1) } }
  tick(dt) { if (!this.on) return; const b = this.b, t = this.t, e = t.k.eye, w = t.k.sw; b.pos.set(e.x, e.y - 1.17, e.z - .06).applyMatrix4(t.g.matrixWorld); b.yaw = t.yaw; b.lean = 0; /* the hands go along with the wheel as far as arms do, and no further */ this.a += (Math.max(-1.05, Math.min(1.05, t.steer)) - this.a) * (1 - Math.exp(-dt * 14)); const m = t.sw.parent.matrixWorld; for (const [i, s] of [1, -1].entries()) { const a = this.a + (s > 0 ? Math.PI - .16 : .16); b.reach[i].p.set(Math.cos(a) * .183, .012, -Math.sin(a) * .183).applyMatrix4(m) } void w; b.step(dt) }
  gone() { this.show(false); this.b.release() }
}
