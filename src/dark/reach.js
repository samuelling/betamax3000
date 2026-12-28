// Something small that you do with your own hands in the middle of a mission: a bulb, a plug, a valve, a light against a pane. Your eyes go to it, your hands follow, and when it is done you stand
// where you stood. What happens is a routine (a generator); what it yields is handed the time that has passed. Everything is in the frame of the thing: x to your right, y up, z toward you.
import * as T from 'three'; import { S } from '../state.js'; import { inp } from '../input.js'; import * as IN from '../input.js'; import { stuff, tint, MATS, SKIN } from '../home/stuff.js'; import { pbr, cloth } from '../assets.js'; import { Hands, hold, ease } from '../home/hands.js'; import { uncast } from '../gl.js'; import { clamp, lerp, angd } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), _q = new T.Quaternion(), _m = new T.Matrix4(), UP = V(0, 1, 0), XX = V(1, 0, 0), _h = new T.Quaternion(), _u = V(), e1 = new T.Euler(0, 0, 0, 'YXZ');
export { hold, ease };
const KIT = {}, kit = (t, s) => t + '_' + s; /** the skin and the sleeves, before anybody needs them. side: whose uniform it is */
export const fetched = (tone, side = 1, gloved = false) => stuff(tone, true).then(() => tint(tone, gloved)).then(skin => { const c = cloth(side); KIT[kit(tone, side)] ||= { skin, sleeve: () => pbr({ n: MATS.t.linen_n, uvs: 1, r: 1, still: 1, side: T.DoubleSide, ...SKIN, fpars: c.fpars, surf: c.surf, u: { uB: { value: null }, ...c.u } }) }; if (!MATS.worn) wear(tone, side) });
/** and from now on these are the arms you have: two missions of one chapter are two people */
export const wear = (tone, side = 1) => { const k = KIT[kit(tone, side)]; if (k) { MATS.worn = kit(tone, side); MATS.skin = k.skin; MATS.sleeve = k.sleeve } else fetched(tone, side).then(() => wear(tone, side)).catch(() => { }) };
export class Reach {
  constructor() { this.g = new T.Group(); this.g.userData.moves = 1; S.scene.add(this.g); this.on = false; this.lean = V(); this.k = 0; this.free = this.hx = this.hy = this.hw = 0 }
  /** your head is your own, up to free degrees each way. When you leave it alone it goes back to what your hands are at. busy: at once */
  head(dt, busy) { const F = this.free / 57.3, s = .0021 * (S.set.sens || 1), i = S.set.invert ? -1 : 1, x = inp.dx * s + (inp.lx || 0) * dt * 1.9, y = (inp.dy * s + (inp.ly || 0) * dt * 1.4) * i; this.hw = Math.abs(x) + Math.abs(y) > 1e-4 ? .9 : Math.max(0, this.hw - dt); this.hx = clamp(this.hx - x, -F, F); this.hy = clamp(this.hy - y, -F * .55, F * .55); const e = Math.exp(-dt * (busy ? 4 : this.hw > 0 ? 0 : 1.3)); this.hx *= e; this.hy *= e; if (this.hx || this.hy) { _q.premultiply(_h.setFromAxisAngle(UP, this.hx)); _q.multiply(_h.setFromAxisAngle(XX, this.hy)) } }
  /** hands only exist once they have been fetched; without them it all still happens */
  get h() { return this.h_ ||= MATS.skin ? new Hands(this.g) : null }
  world(p, o = V()) { return o.copy(p).applyMatrix4(this.g.matrixWorld) }
  /** his eyes have moved (r.eye), and his shoulders with them */ body() { const h = this.h_, e = this.eye; if (h) { for (const a of [h.L, h.R]) a.sh.set(e.x - a.m * .19, e.y - .24, e.z + .06); h.eye.copy(e) } }
  /** o: at (world), yaw (which way you face), eye, look, fov, from (where your feet are: x, y, z), T (how long it takes to get there), low (do you crouch); run(r): the routine */
  go(o, run, done) {
    const c = S.cam, p = S.player; this.o = o; this.on = true; this.t = 0; this.k = 0; this.out = false; this.free = o.free || 0; this.hx = this.hy = this.hw = 0; this.busy = false; this.done = done; this.g.position.copy(o.at); this.g.rotation.y = o.yaw; this.g.updateMatrixWorld(true); this.c0 = { p: c.position.clone(), q: c.quaternion.clone(), f: c.fov }; this.p0 = p.pos.clone(); this.p1 = V(...o.from); this.y0 = p.yaw; this.x0 = p.pitch; p.vel.set(0, 0, 0); p.spd = 0; p.crouch = !!o.low; this.lean.set(0, 0, 0); this.eye = V(...o.eye); this.look = V(...o.look); this.fov = o.fov || 62;
    const h = this.h; if (h) { h.off = false; h.floor = o.floor ?? -9; h.eye = V(...o.eye); h.lean?.set(0, 0, 0); h.reach = o.reach ?? .22; for (const a of [h.L, h.R]) { a.sh.set(o.eye[0] - a.m * .19, o.eye[1] - .24, o.eye[2] + .06); a.w.set(o.eye[0] - a.m * .30, o.eye[1] - .66, o.eye[2] + .10); a.b = 1; a.goal = null; a.hid = true } } p.view.hide(true); this.co = run(this); this.co.next()
  }
  *step(d, f, e = true) { let t = 0; while (t < d) { t += yield; const u = Math.min(1, t / d); f?.(e ? ease(u) : u, t) } } *wait(d) { yield* this.step(d) }
  /** enough of it: let go, and back */ stop() { this.out = true }
  tick(dt) {
    const c = S.cam, p = S.player, o = this.o, h = this.h_; IN.keep(['pause', 'fire', 'use', 'jump', 'crouch']); this.t += dt; const T_ = o.T || .42; if (this.co && this.co.next(dt).done || this.out && this.co) { this.co = null; h?.L.goal && h.L.away(.28); h?.R.goal && h.R.away(.28) } this.k = clamp(this.k + (this.co ? dt / T_ : -dt / .40), 0, 1);
    const e = ease(this.k); p.pos.lerpVectors(this.p0, this.p1, this.co ? e : 1); p.spd = 0; if (this.co) p.yaw = this.y0 + angd(this.y0, o.yaw) * e; p.eh = lerp(p.eh, o.low ? 1.08 : 1.66, 1 - Math.exp(-dt * 9)); h?.tick(dt); const ey = this.eye.clone(), lk = this.look.clone(); if (h?.lean) { ey.addScaledVector(h.lean, .7); lk.addScaledVector(h.lean, .25) } this.g.updateMatrixWorld(true); const E = this.world(ey), L = this.world(lk); _q.setFromRotationMatrix(_m.lookAt(E, L, /* aboard a ship that is going down, up is somewhere else */ S.tilt ? _u.copy(UP).applyQuaternion(S.tilt) : UP)); if (this.free) this.head(dt, this.busy);
    if (this.co || this.k > 0) { const B = this.co ? this.c0 : this.b0 ||= (() => { const f = V().subVectors(L, E).normalize(); /* and you look where you looked before */ p.yaw = this.y0; p.pitch = clamp(this.x0, -.6, .6); void f; return { p: V(this.p1.x, this.p1.y + (o.low ? 1.08 : 1.66), this.p1.z), q: new T.Quaternion().setFromEuler(e1.set(p.pitch, p.yaw, 0)), f: this.c0.f } })(); const w = clamp(1.5 / c.aspect, 1, 1.5); c.position.lerpVectors(B.p, E, e); c.quaternion.copy(B.q).slerp(_q, e); c.fov = lerp(B.f, Math.min(84, this.fov * w), e); c.updateProjectionMatrix(); c.updateMatrixWorld() }
    if (!this.co && this.k <= 0) { this.on = false; this.b0 = null; if (h) h.off = true; h?.tick(0); p.view.hide(false); p.vel.set(0, 0, 0); const f = this.done; this.done = null; f?.() }
  }
  /** never mind (the tape goes back) */ cut() { this.on = false; this.co = null; this.b0 = null; this.k = 0; if (this.h_) { this.h_.off = true; for (const a of [this.h_.L, this.h_.R]) { a.goal = null; for (const m of a.meshes) m.visible = false } } }
  off() { this.cut(); S.scene.remove(this.g); this.g.traverse(m => { if (m.isMesh) uncast(m) }) }
}
void inp;
