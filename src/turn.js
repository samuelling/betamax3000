// Where a chapter turns. The tape stops, because what happened there happened to somebody else. Nell finds the place on her footage, you leave your own body standing and go into theirs, their hour
// is played on the same ground, live (ms/), and then the tape goes on from the moment it stopped, with you behind your own eyes again. rewind.js puts the tape away and gets it out again.
import * as T from 'three'; import { S, CAPE } from './state.js'; import * as M from './men.js'; import * as C from './crowd.js'; import * as AU from './audio.js'; import * as SCO from './score.js'; import * as FX from './fx.js'; import { inp } from './input.js'; import { cap } from './pad.js'; import { SIDES } from './ms/index.js'; import { STORY, TURNS, NELL } from './story.js'; import { finder, monitor, trail } from './finder.js'; import * as HO from './hole.js'; import { Nell } from './nell.js'; import { hush } from './battle.js'; import { height } from './terrain.js'; import { clamp, lerp, move, sstep, angd } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), $ = q => document.querySelector(q), esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), smooth = k => k * k * (3 - 2 * k), a1 = V(), a2 = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), m4 = new T.Matrix4(), UP = V(0, 1, 0), eu = new T.Euler(0, 0, 0, 'YXZ');
const lookQ = (a, b, o = new T.Quaternion()) => { m4.lookAt(a, b, UP); return o.setFromRotationMatrix(m4) }, key = t => 'vo_' + t.toLowerCase().split(' ').map(w => w.replace(/[^a-z]/g, '')).filter(Boolean).slice(0, 3).join('_');
/** how long it takes her to say it */
export const long = t => AU.dur(key(t)) || .9 + t.length * .058;
/** Her voice: a few lines, each when the one before is over */
class Teller {
  constructor() { this.l = []; this.t = 0; this.at = 0; this.end = -9 }
  say(l) { this.l = (l || []).slice(); if (this.l.length) this.at = Math.max(this.t, this.end) + this.l[0][0] }
  /** after whatever she is still saying */ add(l) { if (this.busy && this.l.length) this.l.push(...(l || [])); else this.say(l) }
  hush() { this.l.length = 0 }
  tick(dt) { this.t += dt; if (!this.l.length || this.t < this.at) return; const [, t, w] = this.l.shift(), d = long(t); S.battle.say(w || NELL, t, d + .7); this.end = this.t + d; if (this.l.length) this.at = this.end + this.l[0][0] }
  /** how long she still needs for what she has to say */ get left() { return Math.max(0, this.end - this.t) + this.l.reduce((a, [g, t]) => a + g + long(t), 0) }
  /** is she speaking, or about to? */ get busy() { return this.l.length > 0 || this.t < this.end + .2 }
}
export const TELL = new Teller();
/** the lines of a chapter at one of its places. How it opens can depend on the tape you come from, and how it ends on whose side you are going home with */
export const line = (id, k) => { const l = STORY[id]?.[k]; return !l || Array.isArray(l) ? l : l[k === 'open' ? S.from : S.rw?.me?.team] || l.any };
/** how long the picture has to stand still for what she says over it */
/** what the recordings of those lines are called */
export const voiced = (id, k) => { const l = STORY[id]?.[k]; return (!l ? [] : Array.isArray(l) ? l : Object.values(l).flat()).filter(q => Array.isArray(q)).map(q => key(q[1])) };
export const pause = l => (l || []).reduce((a, [g, t]) => a + g + long(t), 0);
export const turns = rw => (TURNS[rw.L.id] || []).filter(q => !q.wip).map(q => new Turn(rw, q));
/** the missions that are played inside a chapter: what has to be built for them has to be there from the beginning */
/** does the chapter begin with somebody else */ export const cold = id => (TURNS[id] || []).some(q => q.cold);
export const sides = id => (TURNS[id] || []).filter(q => !q.hole && !q.wip).map(q => SIDES[q.key]);
/** how high somebody's eyes are, by how he stands or lies */
const EYES = { kneel_aim: 1.06, lie: .22 };

export class Turn {
  constructor(rw, q) { Object.assign(this, q, { rw, sd: SIDES[q.key], st: '', t: 0, w: 0, done: false, due: null }) }
  go(st) { this.st = st; this.t = 0 } get vm() { return S.player.alive && !S.ms?.cine && !(S.ms?.back > 0) }
  /** fetched while the tape is still running, so that nobody has to wait for it */
  load() { if (this.hole) return this.ready ||= Promise.resolve(); return this.ready ||= Promise.all([S.more, this.sd.load(), AU.also('vo_' + this.key)]).then(async ([, m]) => { await m.default.prep?.(this.rw.M); this.M = m.default }).catch(e => { console.warn('the tape runs on', e); this.bad = true }) }
  // ---------------------------------------------------------------- the tape has reached it, and waits
  /** whoever is shooting at him gets a few seconds to finish */
  near(dt) {
    const rw = this.rw, p = S.player, I = inp; if (rw.gasp > 0) { /* the tape has stopped, and with it everybody he could go to. So nobody dies here */ rw.calm(); p.hp = Math.max(p.hp, 40); p.inv = S.clock + 2 } if (!this.w) { if (!this.coda) AU.play('tape_stop', -6); rw.fast = rw.slowOn = false; rw.halt = true; rw.osd.say(null); rw.osd.clear(); if (p.hp > 30 && p.gnd && !p.mnt && !(rw.gasp > 0)) rw.save(); this.load() } this.w += dt; rw.warn.length = 0; if (this.bad) { this.pass(); return }
    const hot = rw.gasp > 0 || !p.gnd || p.mnt || p.clb || p.nt >= 0 || this.w < 6 && (rw.live.some(s => s.alive && s.los) || S.clock - p.lastHit < 1.4); if (this.w < .5 || hot && this.w < 16) return; if (rw.gasp > 0 || !p.alive) return;
    /* the page was closed in the middle of it: straight back in (bookmark.js) */ if (rw.kept?.key === this.key) { this.call(); return }
    // somebody who has been through it once may let the tape run on
    if (!(S.set.side || {})[this.key]) { this.call(); return } p.inv = S.clock + .5; if (!this.asked) { this.asked = true; for (const q of rw.live.slice()) rw.sleep(q.tm); AU.play('reward', -12, .9); rw.osd.choose(this.choose[0], [['use', 'E', this.choose[1] + '.', 'You have been ' + this.who + ' before.'], ['fast', 'T', this.coda ? 'Let it be over.' : 'Let the tape run on.', '']]); /* the key that brought him here is not the answer */ I.hit('use'); I.hit('fast'); return } if (I.hit('use')) { rw.osd.choose(null); this.call() } else if (I.hit('fast') || I.hit('c_mortar')) this.pass()
  }
  /** without it */
  pass() { this.clean(); const rw = this.rw; this.done = true; rw.halt = false; rw.osd.choose(null); rw.turn = rw.turns.find(q => !q.done) || null; if (this.coda) rw.goHome(); else AU.play('tape_go', -8) }
  call() {
    if (this.hole) { this.gap(); return } const rw = this.rw, p = S.player, m = this.me = rw.me; S.sub = this; rw.halt = this.asked = false; rw.calm(); p.unman(true); for (const q of rw.live.slice()) rw.sleep(q.tm); this.was = { pos: p.pos.clone(), yaw: p.yaw, crouch: p.crouch, name: m.name, team: m.team, hp: p.hp, w: p.w.slice(), am: p.w.map(w => [w.ammo, w.res]), n: p.nades, cur: p.cur }; p.trg = false; S.scope = null; S.pipe.fx.scope = null; S.hud.prompt(''); rw.go('sub'); rw.want = 0; rw.ease = 18; rw.home.length = rw.TL.extra.length = 0; rw.ghostOn = false; rw.osd.state('❚❚ PAUSE'); AU.tapeHush(.25); AU.muffle(1500); TELL.say(this.stop); this.go('stop')
  }
  // ---------------------------------------------------------------- each frame
  step(dt) { if (this.due) { const f = this.due; this.due = null; f.call(this) } const m = S.rw || S.ms; m.tick(dt); if (S.sub !== this) return; if (S.rw !== this.rw) TELL.tick(dt); this.t += dt; this['s_' + this.st]?.(dt) }
  /** a tap anywhere will do, on glass */ get skips() { return /^(cold|film|res|gap|seen)$/.test(this.st) && !this.asked }
  get skip() { return inp.hit('fire') || inp.hit('jump') || inp.hit('use') }
  s_stop() {
    const fx = S.pipe.fx, t = this.t; fx.tear = .5 * Math.exp(-t * 6); /* he has lain down, and it gets dark */ if (this.coda) { fx.tear = 0; fx.fade = sstep(0, .95, t) } if (t < 1.35 || (this.trail || this.needs) && !this.M && !this.bad && t < 12) return; const p = S.player, rw = this.rw; this.husk(this.me, this.was); p.alive = false; p.view.hide(true); if (this.ft !== undefined) { /* the picture is from another hour, and he is not in it */ this.me.body().hide = true; rw.tau = this.ft; rw.TL.jump(); rw.world(.001) } this.M?.stage?.(true); this.aim(); TELL.say(this.cut); AU.play('static', -13); AU.play('tape_go', -9); $('#ui').classList.add('reel'); fx.fade = 0; this.go('film')
  }
  /** where the footage was taken from, what it looks at, and whoever is in it */
  aim() { const s = this.shot, y = (x, z, h) => h + (this.rel ? height(x, z) : 0); this.b0 = s.wide ? this.spot(s.wide) : null; this.a = V(s.at[0], y(s.at[0], s.at[2], s.at[1]), s.at[2]); this.b = this.spot(s.to); this.e = this.spot(this.eye); this.f0 = s.fov; this.her = this.figure() }
  /** a place given from the level's own mark for it (the belfry has a height of its own) */
  spot([x, h, z]) { return V(x, h + (this.rel ? height(x, z) : S.lv.loft?.().y ?? 0), z) }
  /** whoever it is, as far as the camera got them: a shape in a window */
  figure() { const b = new C.Body(this.team ?? CAPE); Object.assign(b, { pack: false, nvg: !!this.seer, nogun: !!this.bare, scale: .97 }); const w = this.man; b.pos = w ? V(w[0], w[1] + (this.rel ? height(w[0], w[2]) : 0), w[2]) : V(this.e.x, this.e.y - (EYES[this.pose] ?? 1.6), this.e.z); b.yaw = w ? w[3] : this.eye[3]; b.pitch = this.pitch || 0; b.live = true; b.play(this.pose || 'aim', 0); b.step(.1); this.rw.guest = b; this.M?.dress?.(b); return b }
  /** her footage: she runs it back and forth over the spot, and goes in as far as the lens will go */
  frame(c) { if (this.cam) c.quaternion.multiply(q1.setFromAxisAngle(a1.set(1, 0, 0), c.fov * Math.PI / 180 * (S.touch ? .12 : -.09))) }
  in_() { const rw = this.rw, c = S.cam; TELL.hush(); $('#ui').classList.remove('reel'); this.go('fly'); this.t0 = rw.tau; this.fv = c.fov; this.c0 = { p: c.position.clone(), q: c.quaternion.clone() }; AU.tapeHush(.1); AU.play('whoosh', -3); AU.play('tape_go', -5, 1.35); rw.osd.state('◀◀ REW') }
  s_film(dt) { /* a camera on a wall wears no goggles */ if (this.cam && S.pipe.fx.nv) S.pipe.fx.nv.on = 0;
    const t = this.t, c = S.cam, fx = S.pipe.fx, rw = this.rw, k = this.trail ? smooth(clamp((t - 3.5) / 1.9, 0, 1)) : this.cam ? smooth(clamp((t - 1) / 1.5, 0, 1)) : smooth(clamp((t - .7) / 3.4, 0, 1)), [f0, f1] = this.f0, f = Math.exp(lerp(Math.log(f0), Math.log(f1), k)), sh = this.cam ? 0 : f / 40; this.zoom = k; if (this.cam) this.sat = .08; a1.copy(this.b); if (this.b0) a1.lerpVectors(this.b0, this.b, k); if (this.trail) this.clk = this.M?.still?.(this, t, k) || 0; else this.M?.film?.(this, t, k); a1.x += (Math.sin(t * 1.3) * .5 + Math.sin(t * 3.7) * .16) * sh; a1.y += (Math.sin(t * 1.7 + 1) * .42 + Math.sin(t * 4.3) * .13) * sh; a2.copy(this.a); a2.y += Math.sin(t * 1.1) * .01 * Math.sign(sh); c.position.copy(a2); lookQ(a2, a1, c.quaternion); c.fov = f; this.frame(c); c.updateProjectionMatrix(); c.updateMatrixWorld(); fx.tear = t < .3 ? 1 - t / .3 : this.trail ? 0 : .06 * Math.max(0, Math.sin(t * 5.1)) ** 9; fx.fade = this.trail && t - (this.shut ?? -9) < .11 ? 1 : 0; AU.muffle(t < .1 ? 1500 : 5200);
    rw.want = this.trail ? 0 : t < .9 ? .9 : t < 1.7 ? -1.6 : t < 2.6 ? .8 : t < 3.3 ? -.9 : 0; rw.ease = 9; { const at = this.ft ?? this.tau; if (rw.tau > at + 1.4) rw.want = Math.min(rw.want, -1); if (rw.tau < at - .6) rw.want = Math.max(0, rw.want) } if (t > 3.6 && !TELL.busy && t > (this.hold ?? 0) || t > .7 && (this.skip || rw.kept?.key === this.key) || t > 22) this.in_()
  }
  /** in through the glass, across the whole way there, and in behind their eyes, while the tape runs back to where their hour begins */
  s_fly() { if (this.cam && S.pipe.fx.nv) S.pipe.fx.nv.on = 0;
    const D = 1.15, k = clamp(this.t / D, 0, 1), e = Math.pow(k, 2.4), c = S.cam, fx = S.pipe.fx, rw = this.rw, z = this.c0; rw.want = rw.v = 0; rw.tau = lerp(this.t0, Math.max(rw.T0, this.from ?? 0), smooth(k)); c.position.lerpVectors(z.p, this.e, e); if (c.position.distanceTo(this.e) > .6) this.lq = lookQ(c.position, this.e); q2.setFromEuler(eu.set(0, this.eye[3], 0)); c.quaternion.copy(z.q).slerp(this.lq || z.q, sstep(0, .3, k)).slerp(q2, sstep(.86, 1, k)); c.fov = lerp(this.fv, 74, Math.pow(k, 1.6)); c.updateProjectionMatrix(); c.updateMatrixWorld(); fx.tear = .25 + .75 * e; if (this.cam) this.sat = lerp(.08, 1, e); fx.flash = sstep(.80, 1, k) * .85; if (k > .9) this.her.hide = true; if (k >= 1) { this.lq = null; this.go('wait'); this.load() }
  }
  /** snow, until everything is there */
  s_wait(dt) { const fx = S.pipe.fx; fx.tear = 1; fx.flash = move(fx.flash, .30, dt * 2); if (this.bad) { this.at = null; this.due = this.home_; this.go('') } else if (this.M && this.t > .05) this.due = this.enter }
  // ---------------------------------------------------------------- a hole in the tape: it cannot go on before somebody has been somewhere else
  get been() { return !!(S.set.side || {})[this.key] }
  /** whoever has been through it once has her there from the start */
  known() { if (this.hole && this.been) this.there(!!S.set.ray, 202) }
  there(ray, t = this.tau) { const rw = this.rw; if (!rw.extras.length) rw.extras.push(this.nell = new Nell(rw, this.spot0, t, ray)); return this.nell }
  /** seconds before it, the picture knows */
  fray(dt) {
    const rw = this.rw, fx = S.pipe.fx; if (this.float && !this.placed) { /* not at anybody's way out, not in his first half minute, not in a fight */ const [hi, lo] = this.float, m = rw.me, t = rw.tau; if (this.who_ !== m) { this.who_ = m; this.since = rw.real } if (t > hi) return; if (t > lo && (t - m.th < this.lead + 24 || rw.real - this.since < 28 || rw.live.length || rw.gasp > 0 || rw.goal.stop)) return; this.placed = true; this.tau = Math.max(8, t - this.lead) } const u = 1 - clamp((rw.tau - this.tau) / this.lead, 0, 1); if (u <= 0) return; this.fr = true; if (!this.wn) { this.wn = true; TELL.say(this.warn); this.nx = 0 } if ((this.nx -= dt) <= 0) { this.nx = lerp(1.9, .45, u) * (.6 + Math.random() * .8); this.jolt = .35 + .6 * u; AU.play('static', -20 + 9 * u, .9 + Math.random() * .3); rw.osd.state(Math.random() < .5 ? '◀◀ REW' : 'TRACKING') } this.jolt = Math.max(0, (this.jolt || 0) - dt * 2.6); fx.tear = Math.max(this.jolt, u * u * .10)
  }
  clean() { if (!this.fr) return; this.fr = false; S.pipe.fx.tear = 0; this.rw.osd.state('◀◀ REW') }
  /** it breaks. Everything the tape was is written down, and then there is nothing but blue */
  gap() {
    const rw = this.rw, p = S.player; S.sub = this; rw.halt = this.asked = false; rw.calm(); p.unman(true); this.o0 = { key: this.key, ...HO.pack(rw, p, { ...S.battle.stats }) }; for (const q of rw.live.slice()) rw.sleep(q.tm); p.trg = p.alive = false; p.view.hide(true); S.scope = null; S.pipe.fx.scope = null; S.hud.prompt(''); rw.go('sub'); rw.want = 0; rw.ease = 18; rw.home.length = rw.TL.extra.length = 0; rw.ghostOn = false; rw.osd.state('◀◀ REW'); $('#ui').classList.add('reel'); AU.play('tape_stop', -2, .8); AU.play('static', -4); AU.tapeHush(.1); this.p0 = S.cam.position.clone(); this.go('gap')
  }
  s_gap(dt) {
    const t = this.t, fx = S.pipe.fx; if (!this.blue) { fx.tear = clamp(.4 + t, 0, 1); fx.sat = 1; S.cam.position.copy(this.p0).y += Math.sin(t * 47) * .02; S.cam.updateMatrixWorld(); if (t > .95) { this.blue = t; AU.play('tape_stop', -10, .6); for (const l of this.rw.amb || []) l?.stop(); this.rw.amb = null; AU.unscore(.2); AU.muffle(200); TELL.say(this.cut); S.prefetch?.(this.key) } return } fx.tear = 0; if (t > this.blue + 1 && !TELL.busy || t > this.blue + 1.2 && this.skip) { this.go('gone'); if (HO.write(this.o0) && S.elsewhere) S.elsewhere(this.key); else { $('#ui').classList.remove('reel'); this.due = this.stay } }
  }
  /** it cannot be written down (no room, or not allowed): the tape runs on */
  stay() { const o = this.o0, rw = this.rw; S.sub = null; AU.muffle(20000); rw.hold(rw.men[o.me], { pos: V(...o.pos), yaw: o.yaw, name: S.player.name, team: S.player.team }); S.player.view.hide(false); rw.go('run'); rw.want = -1; rw.osd.state('◀◀ REW'); this.pass() }
  /** and back again, with somebody on the dune who was not there before */
  resume(o) {
    const rw = this.rw, p = S.player, c = S.cam, m = rw.men[o.me]; S.sub = this; this.o = o.o || null; if (this.float) { this.placed = true; this.tau = o.tau } this.me = m; Object.assign(S.battle.stats, o.shots); if (this.o) this.there(!!o.o.ray); this.into = { pos: V(...o.pos), yaw: o.yaw, crouch: !!o.crouch, name: m.name, team: m.team }; for (const [i, [id, a, r]] of (o.arms || []).entries()) { if (p.w[i].id !== id) p.give(id, a, r); else { p.w[i].ammo = a; p.w[i].res = r } } this.was = { ...this.into, hp: o.hp, w: p.w.slice(), am: p.w.map(w => [w.ammo, w.res]), n: o.nades, cur: Math.min(o.cur || 0, 2) }; p.alive = false; p.view.hide(true); rw.go('sub'); rw.want = rw.v = 0; this.husk(m, this.into); const e = this.nell ? this.nell.eye(V()) : V(...o.pos).add(V(0, 9, 0)), w = this.spot0[2], f = V(-Math.sin(w), 0, -Math.cos(w)), s = V(Math.cos(w), 0, -Math.sin(w)); this.e = e;
    if (this.nell) { this.a = e.clone().addScaledVector(f, -2.7).addScaledVector(s, -1.75); this.b = e.clone().addScaledVector(f, 1.4).addScaledVector(s, .42); this.a.y = Math.max(e.y + .10, 0 + 1.2); this.b.y -= .16 } else { this.a = e.clone(); this.b = V(...o.pos) } c.position.copy(this.a); lookQ(this.a, this.b, c.quaternion); c.fov = 46; rw.osd.state('▶ PLAY'); S.pipe.fx.fade = 0; AU.play('static', -8); AU.play('tape_go', -6); AU.muffle(20000); $('#ui').classList.add('reel'); if (this.nell) TELL.say([...this.back, ...(o.o.ray ? this.ray : [])]); this.go('seen')
  }
  s_seen() {
    const t = this.t, c = S.cam, fx = S.pipe.fx, k = 1 - Math.exp(-t * .35); fx.tear = Math.max(0, 1 - t * 1.5); a1.lerpVectors(this.a, this.b, .16 * k); c.position.copy(a1); lookQ(a1, this.b, c.quaternion); c.fov = 46; c.updateProjectionMatrix(); c.updateMatrixWorld(); if (this.nell ? t > 2.4 && !TELL.busy || t > 1 && this.skip : t > .7) { TELL.hush(); $('#ui').classList.remove('reel'); this.c0 = { p: c.position.clone(), q: c.quaternion.clone() }; AU.play('whoosh', -5); this.rw.osd.state('◀◀ REW'); this.go('back') }
  }
  // ---------------------------------------------------------------- a chapter that begins with somebody else
  /** before there is anybody of its own on the ground: what a camera up there saw. It runs the way it was filmed, until it happens. run: how long it goes on after that; hit: where it came from */
  first() {
    const rw = this.rw, c = S.cam; { const n = this.on.length; this.on = this.on.filter(q => !rw.told?.includes(q[1])); if (this.on.length < n) this.z0 = 1.1 } S.sub = this; rw.me = this.me = null; rw.go('sub'); rw.v = rw.want = 0; rw.ease = 9; rw.tau = this.tau - pause(this.on) - .35; rw.TL.jump(); rw.world(.001); this.aim(); rw.world(.001); S.player.alive = false; S.player.view.hide(true); rw.osd.clear(); rw.osd.state('▶ PLAY'); AU.H.back = false; rw.amb = (rw.L.amb || []).map(([n, v]) => AU.loop2(n, v, false)); AU.muffle(5200); AU.play('static', -12); AU.play('tape_go', -10); S.pipe.fx.fade = 1; $('#ui').classList.add('reel'); c.position.copy(this.a); lookQ(this.a, this.b, c.quaternion); TELL.say(this.on); this.load(); this.go('cold'); rw.v = rw.want = 1;
    if ((S.set.side || {})[this.key]) { this.asked = true; rw.osd.choose(this.choose[0], [['use', 'E', this.choose[1] + '.', 'You have been ' + this.who + ' before.'], ['fast', 'T', this.choose[2] + '.', '']]) }
  }
  s_cold(dt) {
    const t = this.t, rw = this.rw, c = S.cam, fx = S.pipe.fx, b = this.her, z0 = this.z0 ??= pause(this.on.slice(0, 1)) + .3, k = smooth(clamp((t - z0) / 1.6, 0, 1)), [f0, f1] = this.f0; this.zoom = k; fx.fade = t < .12 ? 1 : 0; this.sat = .08; this.M?.stage?.(true); fx.tear = Math.max(.9 * Math.exp(-t * 6), this.cut_ ? .7 * Math.exp(-(t - this.cut_) * 7) : 0); c.position.copy(this.a); lookQ(this.a, this.b, c.quaternion); c.fov = Math.exp(lerp(Math.log(f0), Math.log(f1), k)); this.frame(c); c.updateProjectionMatrix(); c.updateMatrixWorld();
    if (rw.tau >= this.tau && !this.shot_) { this.shot_ = t; this.struck(b) } if (this.shot_ && !this.rang && t > this.shot_ + this.far / 343) { this.rang = true; AU.play3('shot_far_338', V(...this.hit), 7, 1, 1400, 70) } if (rw.tau >= this.tau + this.run && !this.cut_) { this.cut_ = t; rw.want = rw.v = 0; AU.play('tape_stop', -4); AU.tapeHush(.2); rw.osd.state('❚❚ PAUSE'); TELL.say(this.cut) }
    if (this.asked) { if (inp.hit('use')) this.asked = this.sure = false; else if (inp.hit('fast') || inp.hit('c_mortar')) { rw.osd.choose(null); this.due = this.begin_; this.go(''); return } else { inp.hit('fire'); inp.hit('jump'); return } rw.osd.choose(null); this.in_(); return } if (this.cut_ && t > this.cut_ + .8 && !TELL.busy || t > .7 && this.skip) this.in_()
  }
  /** the round that ends it. She hears nothing: it is faster than that */
  struck(b) { const a = V(...this.hit), c = V(b.pos.x, b.pos.y + .86, b.pos.z), d = c.clone().sub(a), l = this.far = d.length(); d.divideScalar(l); FX.muzzle(a.clone().addScaledVector(d, .9), d, true); FX.light(a.x, a.y, a.z, [1, .7, .4], 90, 26, .10); FX.tracer(a.clone().addScaledVector(d, 2), c, 1, 900, 1.6); AU.play3('impact_flesh', c, 5, .8, 90, 12); b.live = false; b.fx = 0; C.fall(b, V(d.x * 2.4, .3, d.z * 2.4), c, V(), b.pos.y) }
  /** the chapter itself, which has been waiting; and whoever is still on their feet because of it */
  begin_() {
    const rw = this.rw, fx = S.pipe.fx; if (this.ms) { this.ms.quit(); this.ms = null; Object.assign(S.battle.stats, this.st0); rw.unfold(rw.T - 1); const p = S.player; this.arms.forEach(([w, a, r], i) => { p.w[i] = w; w.ammo = a; w.res = r }); p.cur = p.nx = 0 } else { TELL.hush(); rw.guest = null; this.lay(); AU.H.back = true } $('#ui').classList.remove('sub', 'reel'); S.sub = null; this.done = true; fx.flash = fx.tear = 0; AU.tapeHush(.1); if (this.o) { rw.brought.push(this.who); rw.spare(this.o.kept); rw.said = this.back } rw.start()
  }
  // ---------------------------------------------------------------- their hour
  /** the body in the footage */ lay() { const b = this.her; if (!b) return; const i = C.dollsNow.indexOf(b); if (i >= 0) C.dollsNow.splice(i, 1); b.doll = null; b.release(); this.her = null }
  enter() {
    hush(); S.hud.radioT = 0; const rw = this.rw, st = S.battle.stats, fx = S.pipe.fx; rw.guest = null; this.lay(); this.sat = 1; rw.fold(); this.st0 = { ...st }; this.arms = S.player.w.map(w => [w, w.ammo, w.res]); st.shots = st.hits = st.hs = 0; SCO.SC.long = 0; this.go('play'); $('#ui').classList.add('sub'); const ms = this.ms = new this.M(this.sd); ms.sub = this; ms.done = () => { }; if (rw.kept) { if (rw.kept.key === this.key) ms.recall?.(rw.kept.m); rw.kept = null } ms.start(); fx.fade = Math.min(fx.fade, .0)
  }
  s_play(dt) { const fx = S.pipe.fx; if (this.t < 1.6) { fx.flash = move(fx.flash, 0, dt * 1.3); fx.tear = move(fx.tear, 0, dt * 2) } }
  /** ms/live.js hands its last page over to this */
  over(o, tries) { this.o = o; this.tries = tries; this.go('res'); const q = S.set.side ||= {}; q[this.key] = Math.max(q[this.key] || 1, o.score || 0); S.save?.(); $('#o-sb').innerHTML = `<b>${esc(o.title)}</b><span>${esc(o.grade)}</span>${o.line ? `<i>${esc(o.line)}</i>` : ''}`; $('#o-sb').classList.add('on'); TELL.say(o.after || this.after); AU.play('reward', -11, .85) }
  s_res() { if (this.t > 4.6 && !TELL.busy || this.t > 1.3 && this.skip) { TELL.hush(); this.go('out'); $('#o-sb').classList.remove('on'); AU.play('static', -12); AU.play('tape_stop', -8) } }
  s_out(dt) { const fx = S.pipe.fx, k = clamp(this.t / .42, 0, 1); fx.tear = k; fx.flash = Math.max(fx.flash, .30 * k); if (k >= 1) { this.due = this.home_; this.go('') } }
  /** somebody has had enough of it: the tape runs on without */
  quit() { if (this.st !== 'play') return; this.o = null; this.go('out') }
  // ---------------------------------------------------------------- and back
  home_() {
    hush(); S.hud.radioT = 0; if (this.cold) { this.begin_(); return } S.pipe.fx.fade = 0; const rw = this.rw, c = S.cam, w = this.was; let m = this.me, at = w; if (this.ms) { this.ms.quit(); this.ms = null; Object.assign(S.battle.stats, this.st0); const t = this.to ?? this.tau; rw.unfold(t); if (t < this.tau - 2) { rw.me = null; rw.world(.001); if (t < m.th + 6 || !m.b) m = rw.heir(m, q => rw.walk(q) > 30) || rw.heir(m) || rw.anyone(m) || m; m.path(t, m.rec); at = { pos: m.rec.clone(), yaw: m.ry, crouch: false, name: m.name, team: m.team } } } else { rw.guest = null; this.lay(); this.M?.stage?.(false); rw.tau = this.tau; rw.world(.001) }
    $('#ui').classList.remove('sub'); this.me = m; this.into = at; this.husk(m, at); S.player.alive = false; S.player.view.hide(true); this.c0 = { p: this.e.clone(), q: lookQ(this.e, a1.copy(at.pos).setY(at.pos.y + 1.4)) }; c.position.copy(this.c0.p); c.quaternion.copy(this.c0.q); rw.go('sub'); rw.want = rw.v = 0; rw.osd.state('◀◀ REW'); if (this.coda) { c.position.set(at.pos.x, at.pos.y + (at.crouch ? 1.08 : 1.66), at.pos.z); c.quaternion.setFromEuler(eu.set(0, at.yaw, 0)); c.fov = S.set.fov * .78; c.updateProjectionMatrix(); c.updateMatrixWorld(); this.finish(); rw.goHome(); return } AU.play('whoosh', -5); this.go('back')
  }
  /** a body left standing, or waiting to be stepped into */
  husk(m, at) { const rw = this.rw, o = m.body(); rw.me = null; m.held = m.skipGun = true; m.alive = false; m.pos.copy(at.pos); m.yaw = at.yaw; Object.assign(o, { pos: m.pos, yaw: at.yaw, hide: false, nogun: false, gun: true, fx: 0, doll: null, live: true, p: 0, pitch: 0 }); o.play(at.crouch ? 'kneel_aim' : 'aim', 0); o.step(.01) }
  s_back() {
    const D = 1.05, k = clamp(this.t / D, 0, 1), e = 1 - Math.pow(1 - k, 2.2), c = S.cam, fx = S.pipe.fx, z = this.c0, at = this.into, h = a1.set(at.pos.x, at.pos.y + (at.crouch ? 1.08 : 1.66), at.pos.z); c.position.lerpVectors(z.p, h, e); c.position.y += Math.sin(e * Math.PI) * Math.min(8, z.p.distanceTo(h) * .10); if (c.position.distanceTo(h) > 1.2) this.lq = lookQ(c.position, h); q2.setFromEuler(eu.set(0, at.yaw, 0)); if (S.tilt) q2.premultiply(S.tilt); c.quaternion.copy(z.q).slerp(this.lq || z.q, sstep(0, .25, k)).slerp(q2, sstep(.80, 1, k)); c.fov = lerp(96, S.set.fov * .78, e); c.updateProjectionMatrix(); c.updateMatrixWorld(); fx.tear = .9 * (1 - k); fx.flash = Math.max(.30 * (1 - k * 3), sstep(.84, 1, k) * .6); if (this.me.b) this.me.b.hide = k > .9; if (k >= 1) this.finish()
  }
  finish() {
    const rw = this.rw, p = S.player, m = this.me, w = this.was, at = this.into; this.lq = null; this.done = true; S.sub = null; m.held = m.skipGun = false; m.rest = false; AU.muffle(20000); S.pipe.fx.tear = 0; rw.hold(m, { ...at }); w.w.forEach((q, i) => { p.w[i] = q; q.ammo = w.am[i][0]; q.res = w.am[i][1] }); p.nades = w.n; p.hp = Math.max(w.hp, 70); p.cur = p.nx = w.cur; p.view.show(p.w[p.cur].id); p.crouch = !!at.crouch; p.inv = S.clock + 3; S.hud.fresh(); if (this.o) { rw.brought.push(this.who); if (this.gift) { const [id, a, r, n] = this.gift; p.give(id, a, r); rw.osd.feed(n) } } if (m !== rw.lives[rw.lives.length - 1] && this.to !== undefined) { rw.osd.card(rw.lives[rw.lives.length - 1], false); /* and where the minute has gone */ if (this.o && this.to < this.tau - 5) rw.osd.teach(`<em>The tape ran on without you, ${Math.round(this.tau - this.to)} seconds of it.</em> You are somebody else now.`, 9) } rw.go('run'); rw.gt = 4; rw.want = -1; rw.v = -.2; rw.turn = rw.turns.find(q => !q.done) || null; rw.osd.state('◀◀ REW'); AU.play('tape_go', -6); rw.save(); (rw.turn || rw.coda)?.load(); if (this.o && !this.hole && !this.coda) TELL.say(this.back)
  }
  // ---------------------------------------------------------------- on the picture
  /** where on the picture a camera that looks for people has found this one */
  found(W, H) { const b = this.her; if (!b || b.hide) return null; const D = b.doll || b.lie, e = D ? D.bs[0].p : b.pos, c = S.cam; if (D) a1.copy(D.bs[2].p); else C.head(b, a1, q1); const f = H / (2 * Math.tan(c.fov * Math.PI / 360)); a2.set((a1.x + e.x) / 2, (a1.y + e.y) / 2, (a1.z + e.z) / 2); const d = a2.distanceTo(c.position), w = Math.max(.52, Math.hypot(a1.x - e.x, a1.z - e.z) * .5 + .42), h = Math.max(.42, Math.abs(a1.y - e.y) * .5 + .24); a2.project(c); return [(a2.x * .5 + .5) * W, (.5 - a2.y * .5) * H, w * f / d, h * f / d] }
  draw(x, W, H, dt) {
    const k = clamp(H / 900, .62, 1.4), L = S.lv, rw = this.rw, on = this.st === 'cold'; if (on || this.st === 'film') { const o = { play: Math.abs(rw.v) < .15 ? '❚❚' : rw.v < 0 ? '◀◀' : '▶', clock: (L.clock || 0) + rw.tau - (this.ago || 0), date: this.day || L.date, zoom: this.zoom, ...(this.t > 1 && !this.asked ? { hint: S.touch ? 'TAP TO GO IN' : inp.pad ? `${cap('E')} TO GO IN`.toUpperCase() : 'E TO GO IN', hintA: .92 * clamp(this.t - 1, 0, 1) } : {}) }; if (this.trail) trail(x, W, H, k, this.t, { ...o, clock: this.clk || 0, site: this.cam[0], name: this.cam[1], box: this.zoom > .5 ? this.found(W, H) : null, ring: clamp((this.t - 5.0) / .8, 0, 1) }); else if (this.cam) monitor(x, W, H, k, this.t, { ...o, clear: S.touch ? 60 : 0, site: this.cam[0], name: this.cam[1], mag: this.f0[0] / S.cam.fov, box: this.found(W, H), move: on && (!this.shot_ || this.t < this.shot_ + 1.1) }); else finder(x, W, H, k, this.t, o) } if ((this.st === 'gap' && this.blue) || this.st === 'gone') { x.save(); x.fillStyle = '#0a1a9e'; x.fillRect(0, 0, W, H); const m = Math.min(W, H) * .09, f = (s, a, b, z, al = 'left') => { x.font = `${Math.round(z * k)}px VT323,monospace`; x.textAlign = al; x.fillText(s, a, b) }; x.fillStyle = '#eef0ff'; f('▶ PLAY', m, m + 30 * k, 46); f('-:--:--', m, m + 72 * k, 40); if (this.t % 1.1 < .7) f('NO PICTURE', W / 2, H * .5, 58, 'center'); x.globalAlpha = .10; x.fillStyle = '#000'; for (let y = 0; y < H; y += 4) x.fillRect(0, y, W, 1.6); x.restore() } if (this.st === 'wait' && this.t > .8) { x.save(); x.textAlign = 'center'; x.fillStyle = '#fff'; x.font = `${Math.round(40 * k)}px VT323,monospace`; x.fillText('TRACKING', W / 2, H / 2); x.restore() } }
}
void angd; void M; void FX;
