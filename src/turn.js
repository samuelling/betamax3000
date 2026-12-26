// Where a chapter turns. The tape stops, because what happened there happened to somebody else. Nell finds the place on her footage, you leave your own body standing and go into theirs, their hour
// is played on the same ground, live (ms/), and then the tape goes on from the moment it stopped, with you behind your own eyes again. rewind.js puts the tape away and gets it out again.
import * as T from 'three'; import { S, CAPE } from './state.js'; import * as M from './men.js'; import * as C from './crowd.js'; import * as AU from './audio.js'; import * as SCO from './score.js'; import * as FX from './fx.js'; import { inp } from './input.js'; import { cap } from './pad.js'; import { SIDES } from './ms/index.js'; import { STORY, TURNS, NELL } from './story.js'; import { finder } from './finder.js'; import { clamp, lerp, move, sstep, angd } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), $ = q => document.querySelector(q), esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), smooth = k => k * k * (3 - 2 * k), a1 = V(), a2 = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), m4 = new T.Matrix4(), UP = V(0, 1, 0), eu = new T.Euler(0, 0, 0, 'YXZ');
const lookQ = (a, b, o = new T.Quaternion()) => { m4.lookAt(a, b, UP); return o.setFromRotationMatrix(m4) }, key = t => 'vo_' + t.toLowerCase().split(' ').map(w => w.replace(/[^a-z]/g, '')).filter(Boolean).slice(0, 3).join('_');
/** how long it takes her to say it */
export const long = t => AU.dur(key(t)) || .9 + t.length * .058;
/** Her voice: a few lines, each when the one before is over */
class Teller {
  constructor() { this.l = []; this.t = 0; this.at = 0; this.end = -9 }
  say(l) { this.l = (l || []).slice(); if (this.l.length) this.at = Math.max(this.t, this.end) + this.l[0][0] }
  hush() { this.l.length = 0 }
  tick(dt) { this.t += dt; if (!this.l.length || this.t < this.at) return; const [, t, w] = this.l.shift(), d = long(t); S.battle.say(w || NELL, t, d + .7); this.end = this.t + d; if (this.l.length) this.at = this.end + this.l[0][0] }
  /** is she speaking, or about to? */ get busy() { return this.l.length > 0 || this.t < this.end + .2 }
}
export const TELL = new Teller();
/** the lines of a chapter at one of its places. How it opens can depend on the tape you come from, and how it ends on whose side you are going home with */
export const line = (id, k) => { const l = STORY[id]?.[k]; return !l || Array.isArray(l) ? l : l[k === 'open' ? S.from : S.rw?.me?.team] || l.any };
/** how long the picture has to stand still for what she says over it */
export const pause = id => (line(id, 'open') || []).reduce((a, [g, t]) => a + g + long(t), 0);
export const turns = rw => (TURNS[rw.L.id] || []).map(q => new Turn(rw, q));

export class Turn {
  constructor(rw, q) { Object.assign(this, q, { rw, sd: SIDES[q.key], st: '', t: 0, w: 0, done: false, due: null }) }
  go(st) { this.st = st; this.t = 0 } get vm() { return S.player.alive && !S.ms?.cine && !(S.ms?.back > 0) }
  /** fetched while the tape is still running, so that nobody has to wait for it */
  load() { return this.ready ||= Promise.all([S.more, this.sd.load(), AU.also('vo_' + this.key)]).then(async ([, m]) => { await m.default.prep?.(this.rw.M); this.M = m.default }).catch(e => { console.warn('the tape runs on', e); this.bad = true }) }
  // ---------------------------------------------------------------- the tape has reached it, and waits
  /** whoever is shooting at him gets a few seconds to finish */
  near(dt) {
    const rw = this.rw, p = S.player, I = inp; if (!this.w) { AU.play('tape_stop', -6); rw.fast = rw.slowOn = false; rw.halt = true; rw.osd.say(null); rw.osd.clear(); if (p.hp > 30 && p.gnd && !p.mnt && !(rw.gasp > 0)) rw.save(); this.load() } this.w += dt; rw.warn.length = 0; if (this.bad) { this.pass(); return }
    const hot = rw.gasp > 0 || !p.gnd || p.mnt || p.clb || p.nt >= 0 || this.w < 6 && (rw.live.some(s => s.alive && s.los) || S.clock - p.lastHit < 1.4); if (this.w < .5 || hot && this.w < 16) return; if (rw.gasp > 0 || !p.alive) return;
    // somebody who has been through it once may let the tape run on
    if (!(S.set.side || {})[this.key]) { this.call(); return } p.inv = S.clock + .5; if (!this.asked) { this.asked = true; for (const q of rw.live.slice()) rw.sleep(q.tm); AU.play('reward', -12, .9); rw.osd.choose(this.choose[0], [['use', 'E', this.choose[1] + '.', 'You have been ' + this.who + ' before.'], ['fast', 'T', 'Let the tape run on.', '']]) } if (I.hit('use')) { rw.osd.choose(null); this.call() } else if (I.hit('fast') || I.hit('c_mortar')) this.pass()
  }
  /** without it */
  pass() { const rw = this.rw; this.done = true; rw.halt = false; rw.osd.choose(null); rw.turn = rw.turns.find(q => !q.done) || null; AU.play('tape_go', -8) }
  call() {
    const rw = this.rw, p = S.player, m = this.me = rw.me; S.sub = this; rw.halt = false; rw.calm(); p.unman(true); for (const q of rw.live.slice()) rw.sleep(q.tm); this.was = { pos: p.pos.clone(), yaw: p.yaw, crouch: p.crouch, name: m.name, team: m.team, hp: p.hp, w: p.w.slice(), am: p.w.map(w => [w.ammo, w.res]), n: p.nades, cur: p.cur }; p.trg = false; S.scope = null; S.pipe.fx.scope = null; S.hud.prompt(''); rw.go('sub'); rw.want = 0; rw.ease = 18; rw.home.length = rw.TL.extra.length = 0; rw.ghostOn = false; rw.osd.state('❚❚ PAUSE'); AU.tapeHush(.25); AU.muffle(1500); TELL.say(this.stop); this.go('stop')
  }
  // ---------------------------------------------------------------- each frame
  step(dt) { if (this.due) { const f = this.due; this.due = null; f.call(this) } const m = S.rw || S.ms; m.tick(dt); if (S.sub !== this) return; if (S.rw !== this.rw) TELL.tick(dt); this.t += dt; this['s_' + this.st]?.(dt) }
  get skip() { return inp.hit('fire') || inp.hit('jump') || inp.hit('use') }
  s_stop() {
    const fx = S.pipe.fx, t = this.t; fx.tear = .5 * Math.exp(-t * 6); if (t < 1.35) return; const p = S.player, rw = this.rw; this.husk(this.me, this.was); p.alive = false; p.view.hide(true); const s = this.shot, y = (x, z, h) => h + (this.base ? 0 : gy(x, z)); this.a = V(s.at[0], y(s.at[0], s.at[2], s.at[1]), s.at[2]); this.b = this.spot(s.to); this.e = this.spot(this.eye); this.f0 = s.fov; this.her = this.figure(); TELL.say(this.cut); AU.play('static', -13); AU.play('tape_go', -9); $('#ui').classList.add('reel'); this.go('film')
  }
  /** a place given from the level's own mark for it (the belfry has a height of its own) */
  spot([x, h, z]) { return V(x, h + (S.lv.loft?.().y ?? 0), z) }
  /** whoever it is, as far as the camera got them: a shape in a window */
  figure() { const b = new C.Body(CAPE); Object.assign(b, { pack: false, nvg: false, scale: .97 }); b.pos = V(this.e.x, this.e.y - (this.pose === 'kneel_aim' ? 1.06 : 1.6), this.e.z); b.yaw = this.eye[3]; b.live = true; b.play(this.pose || 'aim', 0); b.step(.1); this.rw.guest = b; return b }
  /** her footage: she runs it back and forth over the spot, and goes in as far as the lens will go */
  s_film(dt) {
    const t = this.t, c = S.cam, fx = S.pipe.fx, rw = this.rw, k = smooth(clamp((t - .7) / 3.4, 0, 1)), [f0, f1] = this.f0, f = Math.exp(lerp(Math.log(f0), Math.log(f1), k)), sh = f / 40; this.zoom = k; a1.copy(this.b); a1.x += (Math.sin(t * 1.3) * .5 + Math.sin(t * 3.7) * .16) * sh; a1.y += (Math.sin(t * 1.7 + 1) * .42 + Math.sin(t * 4.3) * .13) * sh; a2.copy(this.a); a2.y += Math.sin(t * 1.1) * .01; c.position.copy(a2); lookQ(a2, a1, c.quaternion); c.fov = f; c.updateProjectionMatrix(); c.updateMatrixWorld(); fx.tear = t < .3 ? 1 - t / .3 : .06 * Math.max(0, Math.sin(t * 5.1)) ** 9; fx.fade = 0; AU.muffle(t < .1 ? 1500 : 5200);
    rw.want = t < .9 ? .9 : t < 1.7 ? -1.6 : t < 2.6 ? .8 : t < 3.3 ? -.9 : 0; rw.ease = 9; if (rw.tau > this.tau + 1.4) rw.want = Math.min(rw.want, -1); if (rw.tau < this.tau - .6) rw.want = Math.max(0, rw.want); if (t > 3.6 && !TELL.busy || t > .7 && this.skip || t > 22) { TELL.hush(); $('#ui').classList.remove('reel'); this.go('fly'); this.t0 = rw.tau; this.fv = c.fov; this.c0 = { p: c.position.clone(), q: c.quaternion.clone() }; AU.tapeHush(.1); AU.play('whoosh', -3); AU.play('tape_go', -5, 1.35); rw.osd.state('◀◀ REW') }
  }
  /** in through the glass, across the whole way there, and in behind their eyes, while the tape runs back to where their hour begins */
  s_fly() {
    const D = 1.15, k = clamp(this.t / D, 0, 1), e = Math.pow(k, 2.4), c = S.cam, fx = S.pipe.fx, rw = this.rw, z = this.c0; rw.want = rw.v = 0; rw.tau = lerp(this.t0, Math.max(rw.T0, this.from ?? 0), smooth(k)); c.position.lerpVectors(z.p, this.e, e); if (c.position.distanceTo(this.e) > .6) this.lq = lookQ(c.position, this.e); q2.setFromEuler(eu.set(0, this.eye[3], 0)); c.quaternion.copy(z.q).slerp(this.lq || z.q, sstep(0, .3, k)).slerp(q2, sstep(.86, 1, k)); c.fov = lerp(this.fv, 74, Math.pow(k, 1.6)); c.updateProjectionMatrix(); c.updateMatrixWorld(); fx.tear = .25 + .75 * e; fx.flash = sstep(.80, 1, k) * .85; if (k > .9) this.her.hide = true; if (k >= 1) { this.lq = null; this.go('wait'); this.load() }
  }
  /** snow, until everything is there */
  s_wait(dt) { const fx = S.pipe.fx; fx.tear = 1; fx.flash = move(fx.flash, .30, dt * 2); if (this.bad) { this.at = null; this.due = this.home_; this.go('') } else if (this.M && this.t > .05) this.due = this.enter }
  // ---------------------------------------------------------------- their hour
  enter() {
    const rw = this.rw, st = S.battle.stats, fx = S.pipe.fx; rw.guest = null; this.her.release(); rw.fold(); this.st0 = { ...st }; st.shots = st.hits = st.hs = 0; SCO.SC.long = 0; this.go('play'); $('#ui').classList.add('sub'); const ms = this.ms = new this.M(this.sd); ms.sub = this; ms.done = () => { }; ms.start(); fx.fade = Math.min(fx.fade, .0)
  }
  s_play(dt) { const fx = S.pipe.fx; if (this.t < 1.6) { fx.flash = move(fx.flash, 0, dt * 1.3); fx.tear = move(fx.tear, 0, dt * 2) } }
  /** ms/live.js hands its last page over to this */
  over(o, tries) { this.o = o; this.tries = tries; this.go('res'); const q = S.set.side ||= {}; q[this.key] = Math.max(q[this.key] || 1, o.score || 0); S.save?.(); $('#o-sb').innerHTML = `<b>${esc(o.title)}</b><span>${esc(o.grade)}</span>${o.line ? `<i>${esc(o.line)}</i>` : ''}`; $('#o-sb').classList.add('on'); TELL.say(this.after); AU.play('reward', -11, .85) }
  s_res() { if (this.t > 4.6 && !TELL.busy || this.t > 1.3 && this.skip) { TELL.hush(); this.go('out'); $('#o-sb').classList.remove('on'); AU.play('static', -12); AU.play('tape_stop', -8) } }
  s_out(dt) { const fx = S.pipe.fx, k = clamp(this.t / .42, 0, 1); fx.tear = k; fx.flash = Math.max(fx.flash, .30 * k); if (k >= 1) { this.due = this.home_; this.go('') } }
  /** somebody has had enough of it: the tape runs on without */
  quit() { if (this.st !== 'play') return; this.o = null; this.go('out') }
  // ---------------------------------------------------------------- and back
  home_() {
    const rw = this.rw, c = S.cam, w = this.was; let m = this.me, at = w; if (this.ms) { this.ms.quit(); this.ms = null; Object.assign(S.battle.stats, this.st0); const t = this.to ?? this.tau; rw.unfold(t); if (t < this.tau - 2) { rw.me = null; rw.world(.001); if (t < m.th + 6 || !m.b) m = rw.heir(m) || rw.anyone(m) || m; m.path(t, m.rec); at = { pos: m.rec.clone(), yaw: m.ry, crouch: false, name: m.name, team: m.team } } } else { rw.guest = null; this.her.release(); rw.tau = this.tau; rw.world(.001) }
    $('#ui').classList.remove('sub'); this.me = m; this.into = at; this.husk(m, at); S.player.alive = false; S.player.view.hide(true); this.c0 = { p: this.e.clone(), q: lookQ(this.e, a1.copy(at.pos).setY(at.pos.y + 1.4)) }; c.position.copy(this.c0.p); c.quaternion.copy(this.c0.q); rw.go('sub'); rw.want = rw.v = 0; rw.osd.state('◀◀ REW'); AU.play('whoosh', -5); this.go('back')
  }
  /** a body left standing, or waiting to be stepped into */
  husk(m, at) { const rw = this.rw, o = m.body(); rw.me = null; m.held = m.skipGun = true; m.alive = false; m.pos.copy(at.pos); m.yaw = at.yaw; Object.assign(o, { pos: m.pos, yaw: at.yaw, hide: false, nogun: false, gun: true, fx: 0, doll: null, live: true, p: 0, pitch: 0 }); o.play(at.crouch ? 'kneel_aim' : 'aim', 0); o.step(.01) }
  s_back() {
    const D = 1.05, k = clamp(this.t / D, 0, 1), e = 1 - Math.pow(1 - k, 2.2), c = S.cam, fx = S.pipe.fx, z = this.c0, at = this.into, h = a1.set(at.pos.x, at.pos.y + (at.crouch ? 1.08 : 1.66), at.pos.z); c.position.lerpVectors(z.p, h, e); c.position.y += Math.sin(e * Math.PI) * Math.min(8, z.p.distanceTo(h) * .10); if (c.position.distanceTo(h) > 1.2) this.lq = lookQ(c.position, h); q2.setFromEuler(eu.set(0, at.yaw, 0)); if (S.tilt) q2.premultiply(S.tilt); c.quaternion.copy(z.q).slerp(this.lq || z.q, sstep(0, .25, k)).slerp(q2, sstep(.80, 1, k)); c.fov = lerp(96, S.set.fov * .78, e); c.updateProjectionMatrix(); c.updateMatrixWorld(); fx.tear = .9 * (1 - k); fx.flash = Math.max(.30 * (1 - k * 3), sstep(.84, 1, k) * .6); if (this.me.b) this.me.b.hide = k > .9; if (k >= 1) this.finish()
  }
  finish() {
    const rw = this.rw, p = S.player, m = this.me, w = this.was, at = this.into; this.lq = null; this.done = true; S.sub = null; m.held = m.skipGun = false; m.rest = false; AU.muffle(20000); S.pipe.fx.tear = 0; rw.hold(m, { ...at }); w.w.forEach((q, i) => { p.w[i] = q; q.ammo = w.am[i][0]; q.res = w.am[i][1] }); p.nades = w.n; p.hp = Math.max(w.hp, 70); p.cur = p.nx = w.cur; p.view.show(p.w[p.cur].id); p.crouch = !!at.crouch; p.inv = S.clock + 3; S.hud.fresh(); if (this.o) { rw.brought.push(this.who); if (this.gift) { const [id, a, r, n] = this.gift; p.give(id, a, r); rw.osd.feed(n) } } if (m !== rw.lives[rw.lives.length - 1] && this.to !== undefined) rw.osd.card(rw.lives[rw.lives.length - 1], false); rw.go('run'); rw.gt = 4; rw.want = -1; rw.v = -.2; rw.turn = rw.turns.find(q => !q.done) || null; rw.osd.state('◀◀ REW'); AU.play('tape_go', -6); rw.save(); if (this.o) TELL.say(this.back)
  }
  // ---------------------------------------------------------------- on the picture
  draw(x, W, H, dt) { const k = clamp(H / 900, .62, 1.4), L = S.lv; if (this.st === 'film') finder(x, W, H, k, this.t, { play: Math.abs(this.rw.v) < .15 ? '❚❚' : this.rw.v < 0 ? '◀◀' : '▶', clock: (L.clock || 0) + this.rw.tau, date: L.date, zoom: this.zoom, ...(this.t > 1 ? { hint: S.touch ? 'TAP TO GO IN' : inp.pad ? `${cap('E')} TO GO IN`.toUpperCase() : 'E TO GO IN', hintA: .92 * clamp(this.t - 1, 0, 1) } : {}) }); if (this.st === 'wait' && this.t > .8) { x.save(); x.textAlign = 'center'; x.fillStyle = '#fff'; x.font = `${Math.round(40 * k)}px VT323,monospace`; x.fillText('TRACKING', W / 2, H / 2); x.restore() } }
}
let gy = () => 0; /** how high the ground is, told by whoever knows (terrain.js) */ export const ground = f => { gy = f };
void angd; void M; void FX;
