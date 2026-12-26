// What you have in your hand while you walk about: the cup. It swings a little, it cools, and it is good.
import * as T from 'three'; import { S } from '../state.js'; import * as AU from '../audio.js'; import { hold, ease } from './hands.js'; import { V, Steam } from './kit.js'; import { lerp, sstep, clamp } from '../util.js';
const Q = (x, y, z) => new T.Quaternion().setFromEuler(new T.Euler(x, y, z, 'YXZ')), REST = V(.185, -.215, -.385), SIP = V(.026, -.100, -.150);
export class Carry {
  constructor(home, hands) { Object.assign(this, { home, hands, m: null, t: 0, u: 0, s: -1, sw: V(), n: 0 }); this.g = new T.Group(); this.g.userData.moves = 1; home.scene.add(this.g); this.steam = new Steam(home.scene, 6) }
  /** level: how full, from the bench; grip(m): the hold on it */
  have(m, from) { this.from = from; this.m = m; this.settle(S.cam, 0); this.g.updateMatrixWorld(true); this.g.attach(m); this.p0 = m.position.clone(); this.q0 = m.quaternion.clone(); this.u = 0; this.s = -1; const h = this.hands; for (const a of [h.L, h.R]) for (const q of a.meshes) this.g.add(q); h.g = this.g; h.floor = undefined; for (const a of [h.L, h.R]) a.sh.set(-a.m * .19, -.25, .08); h.R.to(() => this.hold(), .01, 0); h.L.goal = null; h.L.hid = true }
  hold() { const m = this.m, q = m.quaternion; return hold.grip(-1, V(.0665, .050, 0).applyQuaternion(q).add(m.position), V(0, 1, 0).applyQuaternion(q), V(-.42, -.04, -.90).applyQuaternion(this.yw || Q(0, 0, 0)), .026) }
  settle(c, dt) { const e = new T.Euler().setFromQuaternion(c.quaternion, 'YXZ'); this.g.position.copy(c.position); this.g.quaternion.copy(Q(e.x * .72, e.y, 0)); this.pt = e.x }
  /** put down, somewhere: a group and a place in it */
  down(g, p, yaw = -.55) { const m = this.m; if (!m) return; g.add(m); m.position.copy(p); m.quaternion.copy(Q(0, yaw, 0)); this.m = null; this.steam.set(p, 0); const h = this.hands; h.R.goal = null; h.L.goal = null; h.tick(0) }
  tick(dt, speed, sip) {
    const m = this.m; if (!m) return; const b = this.from; this.t += dt; this.u = Math.min(1, this.u + dt / .6); this.settle(S.cam, dt); if (sip && this.s < 0 && b.level > .004) { this.s = 0; this.n++ } let k = 0, tl = 0; if (this.s >= 0) { const s0 = this.s; this.s += dt; k = sstep(0, .55, this.s) * (1 - sstep(1.95, 2.6, this.s)); tl = sstep(.45, .85, this.s) * (1 - sstep(1.65, 2.0, this.s)); if (s0 < .75 && this.s >= .75) AU.play('sip', -7); if (this.s > .8 && this.s < 1.6) b.level = Math.max(0, b.level - dt * .017); if (this.s > 2.7) { this.s = -1; this.home.sipped?.(this.n, b.level) } }
    const w = this.t * 7.2, a = Math.min(1, speed / 2) * (1 - k), p = REST.clone().lerp(SIP, k).add(V(Math.sin(w / 2) * .006 * a, Math.abs(Math.sin(w / 2)) * .008 * a + Math.sin(this.t * 1.3) * .0016, 0)), full = b.level / .086, q = Q(.02 * a * Math.sin(w), lerp(-.62, -.42, k), 0); q.premultiply(Q(tl * (.62 + .75 * (1 - full)) - (this.pt || 0) * .72 * (1 - tl), 0, 0)); const e = ease(this.u); m.position.lerpVectors(this.p0, p, e); m.quaternion.slerpQuaternions(this.q0, q, e); this.yw = Q(0, k * .25, 0);
    this.g.updateMatrixWorld(true); this.hands.tick(dt); this.steam.sz.value.set(.026, .13, .28); this.steam.set(V(0, .088, 0).applyMatrix4(m.matrixWorld), clamp(b.level * 9, 0, .7) * (1 - k * .5) * Math.exp(-this.t / 400)); b.show(dt);
  }
}
