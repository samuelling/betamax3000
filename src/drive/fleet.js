// Whatever stands parked in the middle of a battle that runs backwards: he opens the door and drives off in it. From then on the tape has to do without that car. It keeps most of what is fired at him away from him, and pays for it;
// whoever stands in front of it is run over; and when it burns he had better get out, which he can do at any speed. It goes on rolling then, and whatever is in its way finds out what is in the tank.
import * as T from 'three'; import { S } from '../state.js'; import { inp } from '../input.js'; import * as IN from '../input.js'; import * as M from '../men.js'; import * as FX from '../fx.js'; import * as FR from '../frail.js'; import * as AU from '../audio.js'; import * as CARS from '../cars.js'; import * as CR from './crush.js'; import { Garage } from './garage.js'; import { LEFT } from './lots.js'; import { guns } from './howitzer.js'; import * as WK from './wreck.js'; import { Car, near, prime, nameOf, kindOf, KIND } from './car.js'; import { warm } from './dash.js'; import { ALL, warmed } from './prints.js'; import { W, ray, hit } from '../world.js'; import { mine } from '../score.js'; import { clear, shells } from './tank.js'; import { buzz, cap } from '../pad.js'; import { R, clamp } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), smooth = u => u * u * (3 - 2 * u), OUT = 4 | 16, ROLL = { gas: 0, turn: 0 }, BC = '"Barlow Condensed",sans-serif';
/** how much of a round gets through to him, and how much of it stays in the car; the same for what goes off next to it */ const THRU = .32, STAYS = .40, B_THRU = .5, B_STAYS = .8;
export class Fleet extends Garage {
  constructor(rw) { super({ cine: null, told_: {}, r_: 0, tell: (k, t, d = 8) => rw.osd.teach(t, d) }); this.rw = rw; this.cars = true; this.loose = []; this.nT = 0; this.tk = -99; this.said = {}; warm(S.scene); warmed(S.scene); prime(S.scene); this.stand() }
  /** is there anything here to drive at all? */ static any() { return CARS.hulls.some(h => h.car && KIND[kindOf(h.car.id)]) || !!LEFT[S.lv.id] }
  /** in it, or just climbing out */ get on() { return !!this.ms.cine } get shells() { return shells }
  /** what an army has left standing: the guns it was serving, and a tank with nobody in it */
  stand() {
    for (const g of guns()) this.l.push(g); for (const [k, x, z, yaw, side, n] of LEFT[S.lv.id] || []) { const t = this[k](x, z, yaw, { side, n, hp: 800 }); if (!t) continue; t.struck = (a, from) => this.bounce(t, a, from); t.hurt = (a, from) => { this.hitT = S.clock; if (this.seat?.t !== t) return; FX.trauma.v = Math.min(1, FX.trauma.v + clamp(a / 160, .15, .8)); AU.play('tank_thud', 2, R.r(.85, 1)); if (from) S.hud.dirs.push([from.clone(), 1.5]) }; t.destroy = (from, by) => { const me = this.seat?.t === t; WK.kill(t, from, by); if (me) { const p = S.player; this.drop(); p.inv = 0; p.damage(999, from || t.pos.clone(), null) } } } this.m0 = this.big();
  }
  big() { return this.l.filter(t => t.kind !== 'gun').map(t => ({ t, r: t.row(), hp: t.hp, on: t.alive })) }
  unbig(l) { clear(); for (const e of l || []) { const t = e.t; if (!t.alive && e.on) { t.deadT = 1e18; WK.wake(t) } t.take(e.r); t.hp = e.hp; t.load = 0; t.place(); t.show(1) } for (const t of this.l) if (t.kind === 'gun') t.load = 0 }
  /** one of the missions is played here now, and that has tanks of its own: until it is over these are not there */
  away(on) { for (const t of this.l) { if (t.kind === 'gun') continue; t.g.visible = !on; const i = W.dyn.indexOf(t); if (on && i >= 0) W.dyn.splice(i, 1); else if (!on && i < 0) W.dyn.push(t) } if (on) for (const q of ALL) { q.n = 0; q.up() } }
  /** the first times he comes past one of them it is said that it is his to take */
  say_() {
    const r = this.rw, p = S.player.pos, T_ = S.set.rides ||= {}; if (r.st !== 'run' || this.on || r.guide?.green || !r.osd.free || S.clock - S.player.lastHit < 4 || r.live.some(l => l.alive && l.los)) return; const say = (k, h) => { if ((T_[k] || 0) > 1 || this.said[k]) return false; this.said[k] = 1; T_[k] = (T_[k] || 0) + 1; S.save?.(); r.osd.teach(h, 5.5); return true };
    for (const t of this.l) if (t.alive && !t.mine && Math.abs(t.y - p.y) < 5 && Math.hypot(t.p.x - p.x, t.p.z - p.z) < 23 && say(t.kind, t.kind === 'gun' ? 'These guns still fire. <em>Step behind one of them.</em>' : 'Nobody is in that tank. <em>Climb in from the side.</em>')) return;
    for (const h of CARS.hulls) if (h.car && !h.dead && !h.car.a[1] && KIND[kindOf(h.car.id)] && h.car.p.distanceToSquared(p) < 50 && say('car', 'Any car that still stands can be driven. <em>Go up to its door.</em>')) return
  }
  // ---------------------------------------------------------------- the door
  offer(p) {
    const r = this.rw; if (this.on || r.st !== 'run' || r.les || r.gasp > 0 || r.goal.ask || r.guide?.mute || !p.gnd || p.prone || p.nt >= 0) return null; let b = null, m = 2.3; for (const t of this.l) { if (!t.alive || Math.abs(p.pos.y - t.y) > 2.6) continue; const d = t.gap(p.pos); if (d < m) { m = d; b = t } } if (b) return [b.name_ || 'Get in the tank', () => this.board(b)]; const h = this.car(p); return h ? [`Drive ${nameOf(h.car.id)}`, () => this.take(h)] : null
  }
  board(t, quick) { const p = S.player; /* from now on a tree that is hit by a shell of his comes down */ FR.wide(true); p.trg = false; p.rel = p.ads = p.sw = 0; p.prs = 0; this.enter(t); if (quick) { this.seat.bt = .01; this.seat.first = false } else this.tk = S.clock; this.rt = R.r(5, 9) }
  take(h, quick) { const p = S.player; h.wreck?.sleep(); h.alarm = 0; const t = new Car(S.scene, h); t.struck = (a, from, by) => this.struck(t, a, from, by); p.trg = false; p.rel = p.ads = p.sw = 0; p.prs = 0; this.enter(t); if (quick) { this.seat.bt = .01; this.seat.first = false } this.t0 = quick ? 0 : S.clock; if (!quick) this.tk = S.clock; return t }
  /** in place of his own second */
  ride(dt) {
    const p = S.player, s = this.seat, r = this.rw; if (!s) return; if (!p.alive) { this.drop(); return } const t = s.t, h = t.h; if (!h) { if (r.goal.ask) IN.drop(['use']); super.ride(dt); if (this.seat !== s) return; p.spd = 3; p.heal(dt); if (t.kind !== 'gun') { p.pos.y = t.y + .4; this.mow(t, dt); if (this.seat === s) this.answer(t, dt) } return } if (h.dead) { this.thrown(); return }
    if (inp.hit('use') && !r.goal.ask && S.clock - this.t0 > .5) { IN.drop(['use']); this.bail(); return } s.tick(dt); p.pos.y = t.y; p.eh = 1.3; p.gnd = true; p.spd = Math.max(3, Math.abs(t.v)); p.heal(dt); p.rock(dt); S.hud.prompt(s.hint()); this.mow(t, dt);
  }
  /** out of it, however fast it goes. A standing start is free; a fast one costs skin */
  bail() { const t = this.seat.t, v = Math.abs(t.v), p = S.player, go = v > .6; this.out(go); if (go) this.loose.push(t); if (v > 6) { p.crouch = true; p.eh = 1; FX.trauma.v = Math.min(1, FX.trauma.v + .35); AU.play('landing', 0, .9); const a = Math.min((v - 5) * 1.7, p.hp - 12); if (a > 0) p.damage(a, t.p.clone(), null) } }
  /** the tank went up with him in it */
  thrown() { const t = this.seat.t, p = S.player; this.out(false); a1.copy(p.pos).sub(t.p).setY(0).normalize(); p.vel.set(a1.x * 5, 3.4, a1.z * 5); p.gnd = false; FX.trauma.v = 1; buzz('blast', 1) }
  /** without any ceremony: something else has begun. He stands next to it */
  drop() {
    const s = this.seat, p = S.player; if (s) { const t = s.t, go = !!t.h && Math.abs(t.v) > .6 && !t.h.dead, q = this.beside(t); s.leave(go, true); this.seat = null; this.stopping = false; p.pos.copy(q); p.vel.set(0, 0, 0); p.gnd = true; p.yaw = s.ya; p.pitch = 0; p.eh = 1.66; if (go) this.loose.push(t); p.view.hide(false); p.view.show(p.w[p.cur].id) } this.ms.cine = null
  }
  // ---------------------------------------------------------------- what it is good for
  /** steel: a round leaves a spark and a sound */
  bounce(t, a, from) { if (a < 30) { if (from?.isVector3 && S.clock > (this.pT || 0)) { this.pT = S.clock + .05; const c = a2.copy(t.pos).setY(t.y + 1.3).sub(from), L = c.length(); if (ray(from, c.divideScalar(L), L)) { const p = V().copy(from).addScaledVector(c, hit.t); FX.impact(p, hit.n.clone(), 'hard'); AU.play3('impact_metal', p, 0, R.r(.85, 1.15), 60, 5) } } return 0 } t.hp -= a * .5; t.hurt(a * .5, from); if (t.hp <= 0) { t.alive = false; t.destroy(from, null) } return 0 }
  /** and somebody over there has a tube for it: one of those who see it comes loose of the tape */
  answer(t, dt) {
    const b = S.battle, r = this.rw; if ((this.rt -= dt) > 0) return; const q = M.list.filter(m => { const e = m.tm || m, d = m.pos.distanceTo(t.p); return m.team !== S.player.team && m.alive && d > 24 && d < 150 && !(e.f & 84) }); let k = null; for (let i = 0; i < 6 && q.length && !k; i++) { const m = R.pick(q); if (M.canSee(m, S.player)) k = m } if (!k) { this.rt = 1.2; return } this.rt = R.r(7, 13) / [.75, 1, 1.35][S.set.diff ?? 1]; if (!k.tm) { r.wake(k, true); k = k.live; if (!k) return } k.til = r.real + 9; b.after(.9, () => { if (k.alive && r.st === 'run' && this.seat?.t === t) b.rpg(k, S.player) })
  }
  smoke(t, dt) { const k = t.hp / t.hp0; if (k > .6 || (t.smT = (t.smT || 0) - dt) > 0) return; t.smT = k < .3 ? .09 : .22; const p = t.out(R.r(-.6, .6), 1.7, 2.6, V()); FX.puff('puff', p.x, p.y, p.z, { life: R.r(1.6, 3), size: [.5, 2.8], col: k < .3 ? [.05, .046, .042] : [.30, .29, .28], alpha: k < .3 ? .6 : .34, vel: [0, R.r(1.4, 2.6), 0], drag: .5, wind: .9, rot: R() * 6.28 }) }
  /** -> what is left of it for him */
  struck(t, a, from, by) {
    const h = t.h, c = h.car; if (h.dead) return a; if (a >= 30) { h.damage(a * B_STAYS, from, by?.mine ? by : null); this.burn(h, 1.5); if (t.aP[2] !== c.a[2]) t.pane(); t.kick(R.r(-.3, .3), R.r(-.5, .5), .5); return a * B_THRU }
    if (from?.isVector3 && S.clock > (this.pT || 0)) { this.pT = S.clock + .05; const d = a2.copy(t.p).setY(t.y + R.r(.5, 1.1)).sub(from), L = d.length(); if (ray(from, d.divideScalar(L), L) && hit.ref === t) { const p = V().copy(from).addScaledVector(d, hit.t); FX.impact(p, hit.n.clone(), 'hard'); AU.play3('impact_metal', p, 1, R.r(.85, 1.2), 60, 5) } } h.damage(a * STAYS, from, null); this.burn(h, 2.8); if (t.aP[2] !== c.a[2]) t.pane(); return a * THRU
  }
  /** it has caught fire, and he sits in it: long enough to get out */
  burn(h, s) { if (h.fuse >= 0 && !h.fz) { h.fz = 1; h.fuse = Math.max(h.fuse, s); AU.playD('propane', h.p, -7, 1.35, 160, 12) } else if (h.fuse < 0) h.fz = 0 }
  /** those in front of it. Whoever lives in his time jumps; whoever is only on the tape does not see it coming; and his own people get out of the way, whatever they are */
  mow(t, dt) {
    const v = Math.abs(t.v), r = this.rw; if (v < .5) return; const c = Math.cos(t.yaw), n = Math.sin(t.yaw), dir = -Math.sign(t.v), X = t.s.hw + .24, Z = t.s.hl + .25, team = S.player.team;
    for (const m of M.list.slice()) {
      const q = m.tm || m; if (!m.alive || q.f & OUT) continue; const dx = m.pos.x - t.p.x, dz = m.pos.z - t.p.z; if (dx * dx + dz * dz > 700 || Math.abs(m.pos.y - t.y) > 1.7) continue; const x = dx * c - dz * n, z = dx * n + dz * c, a = z * dir - Z, w = X - Math.abs(x), inn = w > 0 && a < 0 && a > -2 * Z, sd = Math.sign(x) || 1;
      if (m.team === team || inn && v < 1.8) { /* aside, and quickly */ if (w > -.35 && a < v * .85 + .4 && a > -2 * Z) { const k = Math.min(w + .36, dt * (a > 0 ? 5 : 13)) * sd; this.aside(m, c * k, -n * k) } continue }
      if (!inn) { if (m.tm && w > -1.6 && a > 0 && a < v * 1.5) m.scare?.(t.p.clone(), t.s.hl + 3, 1.3, .1); continue }
      m.shove = q.shove = clamp(v * .8, 2.2, 7); q.high = v > 9; FX.impact(m.chest(V()), a1.set(-dx, .4, -dz).normalize().clone(), 'flesh'); AU.play3('drop', m.pos, 4, .8, 60, 8); AU.playD('tank_thud', m.pos, clamp(v * .3 - 3, -4, 3), R.r(1.2, 1.5), 90, 9); buzz('land', clamp(v / 9, .4, 1)); FX.trauma.v = Math.min(1, FX.trauma.v + clamp(v * .03, .08, .35)); t.v *= .93; t.kick((t.v > 0 ? 1 : -1) * .12, R.r(-.08, .08), .15); m.damage(999, t.p.clone().addScaledVector(a1.set(t.fx * Math.sign(t.v), 0, t.fz * Math.sign(t.v)), -1.5), this.by ||= mine('ram')); if (r.st !== 'run') return
    }
  }
  aside(m, x, z) { if (m.tm || !m.off) { m.pos.x += x; m.pos.z += z; return } const k = smooth(clamp(m.offK, 0, 1)); m.off.multiplyScalar(k); m.off.y = 0; m.off.x += x; m.off.z += z; m.offY *= k; m.offK = 1; m.offD = 1.5 }
  // ---------------------------------------------------------------- each frame, whatever goes on
  tick(dt) {
    super.tick(dt); if (S.battle.shots.length) S.battle.rockets(dt); for (const t of this.l) if (t.alive && t.hp < t.hp0) this.smoke(t, dt); for (let i = this.loose.length - 1; i >= 0; i--) { const t = this.loose[i], h = t.h; if (!h.dead) { t.tick(dt, ROLL); this.mow(t, dt); if (Math.abs(t.v) > .15) continue } this.loose.splice(this.loose.indexOf(t), 1); t.leave() }
    /* what he might get to in the next few seconds is taken apart in the meantime */ if ((this.nT -= dt) < 0) { this.nT = .4; this.say_(); const p = S.player.pos; if (this.rw.st === 'run') for (const h of CARS.hulls) if (h.car && !h.dead && h.car.p.distanceToSquared(p) < 1600 && KIND[kindOf(h.car.id)] && !near(h.car.id)) break }
  }
  /** everything where it was parked, as if nobody had been there */
  home() { this.drop(); this.halt(); CR.unpack(); this.unbig(this.m0); this.away(true) } halt() { for (const t of this.loose.splice(0)) t.leave() }
  /** as it is now, for when he has to come back to this moment */
  pack() { const t = this.seat?.t; return { l: CR.pack(), m: this.big(), h: t?.h && !t.h.dead ? t.h : null, t: t && !t.h ? t : null } } unpack(q) { this.drop(); this.halt(); CR.unpack(q?.l); this.unbig(q?.m || this.m0); S.battle.shots.length = 0; const h = q?.h; if (h && !h.dead) { h.fuse = -1; this.take(h, true) } else if (q?.t?.alive) this.board(q.t, true) }
  // ---------------------------------------------------------------- on the picture
  /** all the keys while he finds his way about in it, and then only the one he will want in a hurry */ keys() { const L = super.keys(); return S.clock - this.tk < (this.seat.t.h ? 12 : 22) ? L : L.slice(-1) }
  face(x, W, H, k) {
    super.face(x, W, H, k); const s = this.seat; if (!s || s.t.kind === 'gun') return; const h = s.t.h || s.t, u = clamp(h.hp / h.hp0, 0, 1); x.save(); x.textAlign = 'center'; x.shadowColor = 'rgba(0,0,0,.8)'; x.shadowBlur = 5;
    if (h.fuse >= 0) { const a = .65 + .35 * Math.sin(S.clock * 22); x.fillStyle = `rgba(255,84,54,${a})`; x.font = `700 ${Math.round(46 * k)}px ${BC}`; x.fillText('GET OUT', W / 2, H * .30); x.fillStyle = '#fff'; x.font = `600 ${Math.round(21 * k)}px ${BC}`; x.fillText(S.touch ? 'It is going up' : `${cap('E')}.  It is going up`, W / 2, H * .30 + 28 * k) }
    else if (u < .96) { const L = 150 * k, X = W / 2 - L / 2, Y = H - (S.touch ? 58 : 46) * k; x.fillStyle = 'rgba(255,255,255,.25)'; x.fillRect(X, Y, L, 3 * k); x.fillStyle = u < .56 ? '#ff5a3c' : '#fff'; x.fillRect(X, Y, L * u, 3 * k) } x.restore()
  }
}
