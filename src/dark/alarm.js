// Somebody has made him out, and that is not the end of it. Whoever it was shouts, and those who hear him come. From then on it is about getting out of sight: they know where he was last, not where he is.
// When nobody has seen him for a while they go and look, each of them in a place or two, and then they go back to what they were doing and watch a little better. Whoever finds one of their own on the ground
// starts looking as well. (sneak.js: how they notice anything. take.js: coming up behind one of them)
// Where people shoot (shoot: true) the men fight for themselves (men.js) as long as it lasts. Where nobody does they run after her, and it is over when one of them has got hold of her.
import * as T from 'three'; import { S } from '../state.js'; import * as AU from '../audio.js'; import * as FX from '../fx.js'; import { W, ray } from '../world.js'; import { clamp, lerp, move, angd, R } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), BC = '"Barlow Condensed",sans-serif';
export class Alarm {
  /** o: shoot, call (how far a shout carries), lose (seconds out of sight until they have lost him), hunt (how long they look), near (an arm's length), far (from how far away somebody on the ground is found), clear_ (how much of him they have to see not to lose him); and what to say: shout(w, again), onlost(w), oncalm(w), onclear(), onfind(w, b), ondown(w, quiet), grab(w) */
  constructor(ms, sn, o = {}) { Object.assign(this, { ms, sn, st: 'quiet', t: 0, un: 0, last: V(), bodies: [], n: 0, call: 34, lose: 6, hunt: 13, near: 1.15, far: 14, clear_: .03, shoot: false, fd: 0 }, o); sn.al = this }
  get on() { return this.st !== 'quiet' }
  /** as if nothing had been: after the tape has slipped back, or when a part begins again */ reset(all) { this.st = 'quiet'; this.t = this.un = 0; if (all) this.bodies.length = 0; for (const w of this.sn.l) this.rest(w) }
  rest(w) { if (w.mad) { w.mad = false; w.m.only = w.m.blind = false; w.back?.() } }
  // ---------------------------------------------------------------- how it begins
  /** he has been made out, by w */
  seen(w) {
    const p = S.player; this.last.copy(p.pos); this.un = 0; if (this.st === 'fight') { this.after_(w); return } const again = this.st === 'hunt'; this.st = 'fight'; this.t = 0; this.n++; AU.play('notice', -3, .8); FX.trauma.v = Math.max(FX.trauma.v, .28); this.after_(w); this.shout?.(w, again);
    for (const o of this.sn.l) { if (o === w || !o.m.alive || !o.on || o.mad) continue; const d = o.m.pos.distanceTo(w.m.pos); if (d > this.call) continue; this.ms.after(R.r(.5, 1.5) + d * .012, () => { if (this.st !== 'fight' || !o.m.alive || o.mad || this.ms.back > 0) return; if (this.shoot || Math.abs(o.m.pos.y - p.pos.y) < 3.4) this.after_(o); else { o.sus = Math.max(o.sus, .6); o.pt.copy(this.last); if (o.st === 'beat') o.go('huh') } }) }
  }
  after_(w) { if (w.mad && w.st === 'chase') return; w.rise?.(); w.mad = true; w.sus = 1; w.st = 'chase'; w.t = 0; w.rt = R.r(.45, .75); w.gt = 0; w.pts = null; w.wk = 0; const m = w.m; m.moving = false; m.path = null; m.crouch = false; if (this.shoot) this.arm(w) }
  /** his own man again, with a rifle and somebody to use it on */
  arm(w) { const m = w.m; w.loose?.(); m.rd = null; m.only = true; m.blind = false; m.brave = true; m.sling = m.b.nogun = false; m.order = 'hold'; m.home.copy(m.pos); m.b.twist = 0; m.tgt = S.player; m.seen = 0; m.burst = 0; m.tBurst = S.clock + R.r(.55, 1.2); m.retT = 0 }
  // ---------------------------------------------------------------- each frame
  tick(dt) {
    const l = this.sn.l, p = S.player; this.t += dt; for (let i = l.length - 1; i >= 0; i--) { const w = l[i]; if (!w.m.alive) { l.splice(i, 1); this.fell(w) } } this.finds(dt); if (this.st === 'quiet') return; const mad = l.filter(w => w.mad);
    if (!mad.length) { this.st = 'quiet'; this.onclear?.(); return }
    if (this.st === 'fight') {
      let s = false; for (const w of mad) if (w.see > this.clear_ || w.hu > 1.9) s = true; if (s && p.alive) { this.un = 0; this.last.copy(p.pos) } else this.un += dt; if (this.shoot) this.press(mad, dt);
      if (this.un > this.lose) { this.st = 'hunt'; this.t = 0; for (const w of mad) this.search(w); this.onlost?.(mad[0]) }
    } else if (this.t > this.hunt) { this.st = 'quiet'; this.t = 0; for (const w of mad) { this.rest(w); w.sus = .10; w.sharp = Math.min(1.5, (w.sharp ?? 1) * 1.12); w.i = Math.max(0, (w.i || 0) - 1); w.go('beat') } this.oncalm?.(mad[0]) }
  }
  /** he goes and looks where he was last, and then in a place or two nearby */
  search(w) { const L = this.last, l = [], k = w.l ? 5 : 2.5; for (let i = 0; i < 3; i++) { const a = R() * 6.28, r = i ? R.r(k, k + 5) : .4, x = L.x + Math.sin(a) * r, z = L.z + Math.cos(a) * r, q = W.nav && !w.l ? W.nav.spot(x, z, this.sn.tall ? w.m.pos.y : undefined, 2, R) : { x, z }; if (q) l.push([q.x, q.z]) } const m = w.m; w.rise?.(); w.mad = true; m.only = m.blind = false; w.back?.(); w.st = 'hunt'; w.t = 0; w.pts = l; w.pi = 0; w.wk = 0; w.w = 0; w.sus = .55 }
  /** what somebody does who has seen him, or is looking for him. It takes the place of his round */
  drive(w, dt) {
    const m = w.m, p = S.player, sn = this.sn, L = this.last; w.t += dt; w.hu = Math.max(0, w.hu - dt); if ((w.ck -= dt) <= 0) { w.ck = .08 + R() * .04; w.see = w.eyes(p) * 1.5 }
    if (w.st === 'chase') {
      w.sus = 1; if (this.shoot) return; const dx = L.x - m.pos.x, dz = L.z - m.pos.z, d = Math.hypot(dx, dz), up = p.pos.y - m.pos.y, a = Math.atan2(-dx, -dz); if ((w.rt -= dt) <= 0) { w.rt = .30; if (d > .8 && Math.abs(up) < 3.4) w.run(L.x, L.z, 2); else if (d < .8) { m.moving = false; m.path = null } } if (!m.moving) m.yaw += angd(m.yaw, a) * clamp(dt * 8, 0, 1);
      w.turn = lerp(w.turn, clamp(angd(m.yaw, a), -1.3, 1.3), 1 - Math.exp(-dt * 9)); w.dip = lerp(w.dip, clamp(Math.atan2(up - .4, Math.max(.6, Math.hypot(p.pos.x - m.pos.x, p.pos.z - m.pos.z))), -.6, 1.1), 1 - Math.exp(-dt * 7)); const D = Math.hypot(p.pos.x - m.pos.x, p.pos.z - m.pos.z); w.gt = D < this.near && Math.abs(up) < 1.3 && p.alive && !this.ms.cine ? (w.gt || 0) + dt : Math.max(0, (w.gt || 0) - dt * 2); if (w.gt > .15) this.grab?.(w); return
    }
    const see = sn.gr > 0 ? 0 : Math.max(0, w.see - this.clear_ * .5) * sn.k * sn.mercy; w.sus = clamp(w.sus + (see > 0 ? see * dt : -.02 * dt), .36, 1); if (see > .1) this.last.copy(p.pos); if (w.sus >= 1) { this.seen(w); return }
    const q = w.pts?.[w.pi]; if (!w.wk) { if (q) w.run(q[0], q[1], w.pi ? 0 : 1); w.wk = 1; w.w = 0 } else if (w.there) { w.w += dt; w.turn = lerp(w.turn, Math.sin(w.w * 1.9) * 1.15, 1 - Math.exp(-dt * 5)); w.dip = lerp(w.dip, -.22, 1 - Math.exp(-dt * 4)); if (w.w > 2.1 && q) { w.pi++; w.wk = 0 } } else { w.turn = lerp(w.turn, Math.sin(w.t * 1.3) * .5, 1 - Math.exp(-dt * 4)); w.dip = lerp(w.dip, -.14, 1 - Math.exp(-dt * 4)) } w.look?.(w.turn)
  }
  /** those who shoot: whoever does not see him closes in on where he was, and some of them fire into it */
  press(mad, dt) { const p = S.player, L = this.last; for (const w of mad) { const m = w.m; if (m.rd) continue; m.blind = !(w.see > this.clear_ * .9); if ((w.rt -= dt) > 0) continue; w.rt = R.r(1.2, 2.3); if (!m.blind || !p.alive) continue; if (this.un > .6 && R() < .6) this.spray(m); const q = Math.atan2(m.pos.x - L.x, m.pos.z - L.z) + R.r(-.7, .7), r = lerp(17, 10, clamp(this.un / this.lose, 0, 1)); /* from his own side of it, and not all the way in: nobody runs blind into somebody with a rifle */ if (m.pos.distanceTo(L) > r + 2) m.holdAt(L.x + Math.sin(q) * r, L.z + Math.cos(q) * r, undefined, this.un < 2 ? 1 : 0) } }
  spray(m) { const n = R.i(2, 4); for (let i = 0; i < n; i++) this.ms.after(.05 + i * .11, () => { if (!m.alive || this.ms.back > 0 || this.st !== 'fight') return; const o = m.eye(V()), d = V(this.last.x + R.r(-1.6, 1.6), this.last.y + .25, this.last.z + R.r(-1.6, 1.6)).sub(o), l = d.length(); d.divideScalar(l); m.yaw = Math.atan2(-d.x, -d.z); m.b.kick = 1; o.addScaledVector(d, .8); FX.muzzle(o, d, false); FX.tracer(o, o.clone().addScaledVector(d, l), m.team, 460); AU.play3('shot_near', o, 0, R.r(.95, 1.05), 300, 24); FX.impact(o.clone().addScaledVector(d, l - .8), V(0, 1, 0), 'dirt') }) }
  // ---------------------------------------------------------------- those on the ground
  /** one of them has gone down. Whoever sees a man fall says so */
  fell(w) {
    const m = w.m, quiet = !!w.took, b = { p: m.pos.clone(), r: w.l ? Math.min(this.far, 11) : this.far, n: 0, by: null }; this.bodies.push(b); this.ondown?.(w, this.st === 'quiet'); if (quiet) return;
    for (const o of this.sn.l) { if (!o.on || o.mad || !o.m.alive) continue; const dx = m.pos.x - o.m.pos.x, dz = m.pos.z - o.m.pos.z, d = Math.hypot(dx, dz); if (d > 30) continue; const an = Math.abs(angd(o.yaw, Math.atan2(-dx, -dz))); if (an > (d < 4 ? 2.2 : 1.05)) { /* he has heard something go down */ if (d < 7) o.hear(m.pos, 9, 1); continue } a1.set(o.m.pos.x, o.m.pos.y + 1.6, o.m.pos.z); a2.set(m.pos.x, m.pos.y + 1.1, m.pos.z).sub(a1); const l = a2.length(); if (ray(a1, a2.divideScalar(l), l - .4)) continue; o.sus = Math.max(o.sus, .55); this.ms.after(R.r(.75, 1.15), () => { if (!o.m.alive || b.by || this.ms.back > 0) return; this.find(o, b) }); break }
  }
  finds(dt) {
    if ((this.fd -= dt) > 0 || this.st === 'fight' || this.sn.gr > 0) return; this.fd = .2; for (const b of this.bodies) { if (b.by) continue; for (const w of this.sn.l) { if (!w.on || w.mad || !w.m.alive) continue; const m = w.m, dx = b.p.x - m.pos.x, dz = b.p.z - m.pos.z, d = Math.hypot(dx, dz); if (d > b.r || Math.abs(b.p.y - m.pos.y) > 2.4 || Math.abs(angd(w.yaw, Math.atan2(-dx, -dz))) > 1.1 && d > 2) continue; a1.set(m.pos.x, m.pos.y + 1.6, m.pos.z); a2.set(b.p.x, b.p.y + .25, b.p.z).sub(a1); const l = a2.length(); if (ray(a1, a2.divideScalar(l), l - .5)) continue; b.n += .2 * (w.torch || d < 5 ? 1 : .5); if (b.n > .55) { this.find(w, b); return } } }
  }
  find(w, b) { b.by = w; this.last.copy(b.p); this.n++; this.st = 'hunt'; this.t = 0; AU.play('notice', -4, .85); this.search(w); for (const o of this.sn.l) if (o !== w && o.on && o.m.alive && !o.mad && o.m.pos.distanceTo(w.m.pos) < this.call && Math.abs(o.m.pos.y - b.p.y) < 3.4) this.ms.after(R.r(.6, 1.6), () => { if (this.st === 'hunt' && o.m.alive && !o.mad && !(this.ms.back > 0)) this.search(o) }); this.onfind?.(w, b) }
  /** something was heard over there by people who cannot see who it was: one or two of them come and look */
  rouse(p, n = 2) { if (this.st === 'fight') return 0; const l = this.sn.l.filter(w => w.on && !w.mad && w.m.alive && Math.abs(w.m.pos.y - p.y) < 3.4 && w.m.pos.distanceTo(p) < this.call * 1.4).sort((a, b) => a.m.pos.distanceTo(p) - b.m.pos.distanceTo(p)).slice(0, n); if (!l.length) return 0; this.last.copy(p); this.st = 'hunt'; this.t = 0; for (const w of l) this.search(w); return l.length }
  // ---------------------------------------------------------------- on the picture
  /** how long it is until they have lost him, or have had enough of looking */
  draw(x, W_, H, k) {
    if (!this.on) return; const f = this.st === 'fight', hid = f && this.un > .2, u = f ? clamp(1 - this.un / this.lose, 0, 1) : clamp(1 - this.t / this.hunt, 0, 1), X = W_ / 2, Y = H - 64 * k, w = 170 * k, c = f ? hid ? '#ffcf5e' : '#ff5336' : '#ffffff', t = f ? hid ? 'Out of sight' : 'They see you' : 'They are looking for you'; x.save(); x.textAlign = 'center'; x.globalAlpha = f && !hid ? .8 + .2 * Math.sin(S.clock * 14) : .95; x.font = `600 ${Math.round(25 * k)}px ${BC}`; x.shadowColor = 'rgba(0,0,0,.9)'; x.shadowBlur = 5; x.fillStyle = c; x.fillText(t, X, Y - 7 * k); x.fillStyle = 'rgba(0,0,0,.42)'; x.fillRect(X - w / 2 - 1, Y - 1, w + 2, 6 * k + 2); x.fillStyle = c; x.fillRect(X - w / 2 * u, Y, w * u, 6 * k); x.restore()
  }
}
void move;
