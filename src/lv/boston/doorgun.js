// Back across the Common behind the door gun. Whoever climbs into that helicopter on the roof of One Beacon does not sit there and look out: the place by the open door has a fifty on a post, half a minute over the burying
// ground, the steeple and Tremont Street, and everybody down there shoots at it. The inside is the one the other helicopter has (ride.js); what the tape shows of this one from outside is put away for as long as somebody is in it.
import * as T from 'three'; import { S } from '../../state.js'; import { uncast } from '../../gl.js'; import { A } from '../../assets.js'; import { cabin, inDoor } from '../../ride.js'; import { Mount } from '../../mount.js'; import * as M from '../../men.js'; import * as FX from '../../fx.js'; import * as AU from '../../audio.js'; import { R } from '../../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V();
export class DoorGun {
  constructor() { this.inv = new T.Matrix4(); this.on = false; this.cab = this.mt = this.v = null; this.fl = 1.2 }
  /** built and warmed up while the film runs, or while he waits on the roof */
  prep() { return this.pp ||= (async () => { if (!A.models.fifty || !A.models.uh60) return; const c = cabin(); c.visible = false; c.position.y = -90; S.scene.add(c); if (S.warm) await S.pipe.prewarm(S.cam, S.vmc, () => { }, 2); this.cab = c })().catch(e => { console.warn('no door gun', e) }) }
  /** he is in: v is the helicopter of the tape */
  take(rw, v, p) {
    if (!this.cab || this.on || !v) return false; this.on = true; this.v = v; this.rw = rw; rw.extras.push(this.ex = { tick: () => this.on && this.alone(rw, p) }); this.hid = v.g.children.filter(o => o !== v.d && o.visible); for (const o of this.hid) o.visible = false; this.cab.visible = true; const m = this.mt = new Mount(S.scene, 0, 0, 0, 0, { fixed: true, nofoot: true, lim: 70, up: 10, dn: 56, how: 'door', vdmg: 26 }); this.place(); m.pitch = -.16; p.unman(true); p.man(m); p.flr = 30; this.fl = 1.5; S.hud.pipe.fx.tear = .7; return true
  }
  place() { const v = this.v, c = this.cab; for (const o of this.hid) if (o.visible) o.visible = false; c.position.copy(v.pos); c.rotation.set(v.pt || 0, v.yaw, v.rl || 0, 'YXZ'); c.updateMatrixWorld(); inDoor(c, this.mt, v) }
  /** the others who sit in it would sit in front of the gun: they are behind him now. (After everybody has been put where the tape has him: rewind.js, crowd) */
  alone(rw, p) { this.inv.copy(this.cab.matrixWorld).invert(); for (const m of rw.men) { if (!m.b || m.b.hide || m.team !== p.team || m.pos.distanceToSquared(this.v.pos) > 36) continue; a1.copy(m.pos).setY(m.pos.y + .9).applyMatrix4(this.inv); if (Math.abs(a1.x) < 2.1 && a1.z > -5 && a1.z < 1.8 && a1.y > .2 && a1.y < 3.4) m.b.hide = true } }
  /** in every picture, as long as it flies. up: whether it is in the air */
  tick(rw, p, dt, up) {
    this.place(); FX.trauma.v = Math.max(FX.trauma.v, up ? .08 : .04); if (!up || !p.alive || (this.fl -= dt) > 0) return; this.fl = R.r(.05, .17); const C = M.teams[1 - p.team]; if (!C.length) return; let s = null; for (let i = 0; i < 4 && !s; i++) { const q = R.pick(C), d = q.pos.distanceTo(p.pos); if (d > 24 && d < 230 && q.alive !== false) s = q } if (!s) return; const d = s.pos.distanceTo(p.pos), o = this.v.pos;
    /* what comes up at him: most of it past the door, some of it into the floor */ a1.copy(s.pos); a1.y += 1.45; a2.set(o.x + R.r(-5, 5), o.y + 1.5 + R.r(-4, 4), o.z + R.r(-5, 5)); const k = a2.clone().sub(a1).normalize(); FX.tracer(a1.clone(), a2.clone().addScaledVector(k, 60), 1 - p.team, 480); if (R() < .34) AU.play3(d < 90 ? 'shot_midx' : 'shot_farx', a1.clone(), -2, R.r(.93, 1.07), 480, 40); if (R() < .06) { AU.play('impact_metal', -4, R.r(.8, 1.2)); FX.trauma.v = Math.min(1, FX.trauma.v + .20); if (R() < .4 && !(S.clock < p.inv)) p.damage(R.r(3, 6), a1.clone(), { how: 'rifle', team: 1 - p.team, name: s.name }) }
  }
  leave(p) { if (!this.on) return; this.on = false; if (p.mnt === this.mt) p.unman(true); p.flr = undefined; this.mt.remove(); this.mt = null; for (const o of this.hid) o.visible = true; { const X = this.rw.extras, i = X.indexOf(this.ex); if (i >= 0) X.splice(i, 1) } this.hid = null; this.v = null; this.cab.visible = false; this.cab.position.y = -90 }
  gone() { if (this.cab) { S.scene.remove(this.cab); this.cab.traverse(o => { if (o.isMesh) uncast(o) }) } }
}
