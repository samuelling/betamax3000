// Side B. Every tape has another side: one place, one rifle, one job, played live and forwards while the tape's own battle goes on around you.
// The director of the tape (tapes/stage.js) runs the men, as he did the day it was filmed. This file puts you there, keeps the job in view, and when it goes wrong it winds the tape back.
import * as T from 'three'; import { S, CAPE, TEXAS } from '../state.js'; import { hush } from '../battle.js'; import * as M from '../men.js'; import * as C from '../crowd.js'; import * as FX from '../fx.js'; import * as MT from '../mount.js'; import * as FR from '../frags.js'; import * as TK from '../talk.js'; import * as SH from '../shatter.js'; import * as RU from '../ruin.js'; import * as SHT from '../shots.js'; import * as C4 from '../c4.js'; import * as SCO from '../score.js'; import * as AU from '../audio.js'; import { W } from '../world.js'; import * as SLP from './slip.js'; import * as RW from './rew.js'; import * as BM from '../bookmark.js'; import * as TR from '../terrain.js'; import { arm } from '../arms.js'; import { R, clamp, lerp, move, TAU } from '../util.js';
export const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), $ = q => document.querySelector(q), esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const NOBODY = { men: [], start() { }, stop() { }, frame() { }, shot() { }, mark() { } }, HZ = 15, KEEP = 16, a1 = V(), BC = '"Barlow Condensed",sans-serif';
const due = (l, t) => { for (let i = 0; i < l.length;) { if (t >= l[i][0]) { const f = l[i][1]; l.splice(i, 1); f() } else i++ } };
/** the last page. o: where, title, line, grade, rows. tries: how often it had to be wound back */
export function card(o, tries, done) {
  if (S.sub) { S.sub.over(o, tries); return } /* in the middle of a chapter this is not a last page (turn.js) */
  const row = (a, c) => `<dt>${esc(a)}</dt><dd>${esc(c)}</dd>`, st = S.battle.stats, L = o.long ?? (SCO.SC.long | 0); $('#endcard').innerHTML = `<p>${esc(o.where)}</p><h2>${esc(o.title)}</h2>${o.line ? `<p>${esc(o.line)}</p>` : ''}<div class="big">${esc(o.grade)}</div><dl>${(o.rows || []).map(r => row(...r)).join('')}${st.shots ? row('Rounds', `${st.hits} of ${st.shots} on target`) : ''}${st.hs ? row('Headshots', st.hs) : ''}${L > 20 ? row('Longest shot', L + ' m') : ''}${tries ? row(o.back || 'Tape wound back', tries + (tries > 1 ? ' times' : ' time')) : ''}</dl>`; done?.(o); S.hud.onEnd?.()
}
export const live = Base => class extends Base {
  constructor(def) { super(NOBODY); S.ms = this; Object.assign(this, { def, sq: [], marks: [], mem: [], mt_: 0, rate: 1, real: 0, back: 0, over: false, cine: null, cp: 0, tries: 0, crew: [], sus: 0, seenT: -9, ns: 0, ease: [1.5, 1.12, .86][S.set.diff ?? 1], h0: 0, trace: [], falls: 0, fellT: -99, slipTo: null, backT: 2.3 }); this.fires = FX.keep(); this.ru0 = RU.D.t; TR.keep(); S.ts = 1; SHT.H.fired = r => this.fired?.(r); document.getElementById('ui').classList.add('ms'); document.getElementById('ui').classList.toggle('rg', RW.has(this)); if (RW.has(this)) { const e = document.querySelector('.tb.rwf'); if (e) e.textContent = 'REW' } }
  /** the story runs on a clock of its own, so that it can wait for you; everything else (after) goes by the wall */
  at(t, f) { this.sq.push([t, f]) }
  // ---------------------------------------------------------------- setting out, and setting out again
  open(t0) { this.slipOld = null;
    const b = this.b, p = S.player; S.ts = 1; M.H.steer = null; M.H.truce = false; b.on = true; b.phase = 1; b.harass = b.over = false; b.goal(''); b.q.length = b.shots.length = 0; for (const v of b.v.slice()) v.gone(); b.v.length = 0; b.drones.clear?.(); for (const s of M.list.slice()) { s.mnt?.free(); M.remove(s) } for (const c of M.corpses) { c.b.doll = null; c.b.release(); c.gone = true } M.corpses.length = 0;
    FR.reset(); SHT.clear(); C4.clear(); p.rockets.splice(0).forEach(r => S.scene.remove(r.o)); p.fly.length = 0; FX.douse(this.fires); RU.mend(this.ru0); RU.D.t = Math.max(RU.D.t, this.ru0 + .01); TR.mend(); this.sq.length = this.jobs.length = this.marks.length = this.mem.length = this.trace.length = 0; Object.assign(this, { t: t0, cp: t0, nt: 14, rate: 1, cine: null, sus: 0, seenT: -9, ns: b.stats.shots, crew: [] }); for (const k of ['v1', 'v2', 'post', 'hu', 'mt', 'lg']) delete this[k]; this.broke(t0); S.lv?.at?.(t0, 0, null); M.H.steer = this.balance?.(); this.script(t0);
  }
  /** what breaks at its own moment of the tape */ broke(t) { SH.at(t) }
  /** put him on his feet somewhere, with what he came with. arms: ids for the third place on his back */
  stand(x, y, z, yaw, o = {}) { const p = S.player; p.wear({ pos: V(x, y, z), yaw, pitch: o.pitch || 0, name: o.name || p.name, team: o.team ?? CAPE, crouch: false }); p.crouch = !!o.crouch; p.nades = 3; if (o.arm) { const w = p.w[2] = arm(o.arm); if (o.res) w.res = o.res; p.cur = p.nx = 2; p.zi = o.zi ?? 1; p.view.show(w.id); p.view.hide(false); p.sw = .37 } p.view.hide(false) }
  /** the air of the place. v: how loud, in decibels; null and it dies away */
  air(n, v) { const A_ = this.aa ||= {}, q = A_[n]; if (v === null) { if (!q) return; q.vol(-60); delete A_[n]; setTimeout(() => q.stop(), 2500) } else if (q) q.vol(v); else { const l = AU.loop2(n, v); if (l) A_[n] = l } }
  // ---------------------------------------------------------------- each frame
  tick(dt) {
    const b = this.b, p = S.player; if (RW.tick(this, dt)) { this.show_?.(dt); return } this.real += dt; if (this.back > 0) { this.wind(dt); return } b.t += dt; b.pt += dt; this.t += dt * (this.over ? 0 : this.rate); this.broke(this.t); S.lv?.at?.(this.t, dt, null); due(this.sq, this.t); due(b.q, b.t);
    for (let i = b.v.length - 1; i >= 0; i--) { const v = b.v[i]; v.tick(dt); if (v.dead) b.v.splice(i, 1) } b.rockets(dt); b.drones.tick(dt); MT.tick(dt); FR.tick(dt); SCO.tick(dt); TK.tick(dt, M.teams); this.nades(dt); W.tick?.(this.r_ ? 0 : dt); W.nav?.work(); b.rooms(dt); for (let i = this.jobs.length - 1; i >= 0; i--) if (this.jobs[i]?.(dt)) this.jobs.splice(i, 1);
    M.tick(dt); this.think?.(dt); this.watch(dt); this.play?.(dt); if (this.back > 0) return; if (this.cine) this.cine(dt); else p.tick(dt); this.note(dt); SLP.trail(this, dt); if (!p.alive && p.dead > 1.05 && !this.over) this.fail('You went down')
  }
  /** what the last few seconds looked like, so that they can be run back */
  note(dt) { if ((this.mt_ -= dt) > 0) return; this.mt_ = 1 / HZ; const c = S.cam; this.mem.push({ t: this.real, p: c.position.clone(), q: c.quaternion.clone(), f: c.fov, m: M.list.map(s => [s, s.pos.x, s.pos.y, s.pos.z, s.yaw, s.b.clip, s.b.t]) }); if (RW.has(this)) RW.note(this, this.mem[this.mem.length - 1]); if (this.mem.length > HZ * (this.tapeLong ?? KEEP)) this.mem.shift() }
  /** may the tape just slip back a few seconds for that (slip.js), or does it have to go to a mark? */ slips(why) { return true }
  /** is this ground that will still be there then? */ firm(q) { return true }
  /** is it about not being seen? */ get unseen() { return !!this.sn } wary() { return this.unseen ? SLP.wary(this.sn) : 0 }
  /** it went wrong: the tape stops, says why, and winds back: a few seconds, or to where this part began (hard: somebody has asked for that) */
  fail(why) {
    if (this.back > 0 || this.over) return; hush(); this.tries++; this.why = why; this.falls = this.real - this.fellT < 14 && this.fellP?.distanceTo(S.player.pos) < 30 ? this.falls + 1 : 0; (this.fellP ||= V()).copy(S.player.pos); const q = this.slipTo = !this.hard && this.slips(why) ? SLP.refuge(this) : null; this.hard = false; if (q) SLP.rise(this, q); this.backT = this.back = q ? 1.8 : 2.3; S.player.view.hide(true); S.scope = null; S.pipe.fx.scope = null; S.hud.prompt(''); S.hud.tipT = Math.min(S.hud.tipT || 0, S.clock); RU.mend(q ? q.ru : this.ru0, this.backT - .2); AU.play('tape_stop', -3); this.lp = AU.loop2('rush_loop', -9); this.big(why, this.backT - .2, '◀◀ REW')
  }
  wind(dt) {
    const L = this.mem, n = L.length, k0 = this.backT, i0 = this.slipTo?.j || 0; if (!this.slipTo) TR.mend(clamp(dt / Math.max(dt, this.back), 0, 1)); this.back -= dt; const u = clamp((k0 - this.back - .35) / (k0 - .5), 0, 1), e = L[Math.max(0, Math.round(i0 + (n - 1 - i0) * (1 - u * u * (3 - 2 * u))))]; if (e) { const c = S.cam; c.position.copy(e.p); c.quaternion.copy(e.q); c.fov = e.f; c.updateProjectionMatrix(); c.updateMatrixWorld(); for (const [s, x, y, z, yaw, clip, t] of e.m) { if (!s.alive) continue; s.pos.set(x, y, z); s.yaw = s.b.yaw = yaw; if (s.b.clip !== clip) s.b.play(clip, 0); s.b.t = t } }
    if (this.back <= 0) { this.back = 0; this.lp?.stop(); this.lp = null; AU.play('tape_go', -6); if (this.slipTo) SLP.slide(this); else this.again(); this.note(1) }
  }
  again() { this.falls = 0; this.open(this.cp) }
  /** what has to be written down to go on from the last mark on another day (bookmark.js), and how it is taken up again, before start() */ memo() { return this.k ? { k: this.k } : null } recall(o) { Object.assign(this, o); this.tried = true } noted() { BM.note(this, this.memo()) }
  // ---------------------------------------------------------------- people who have to be stopped
  /** m will do harm unless he is stopped. kind: what to call him, T: how long it takes him, f: what then. o.ready(): not before this; o.gone(): he has been stopped */
  /** the ones who are yours to stop take no orders from the director */
  men(t) { return super.men(t).filter(s => !s.brave) }
  /** can this one of them not see you? */ cloak() { return false }
  /** what a hand can do here, once */ tell(k, t, d = 7) { const q = this.told_ ||= {}; if (q[k]) return; q[k] = 1; $('#tip').innerHTML = t; S.hud.tipT = S.clock + d }
  /** nobody else is going to do it for you */
  yours(m, hp = 60) { m.hp = hp; m.brave = true; const f = m.damage; m.damage = (a, from, by, hs) => { if (by?.mine) f.call(m, a, from, by, hs) } }
  mark(m, kind, T, f, o = {}) { const q = { m, kind, T: T * this.ease, t: 0, f, n: 0, on: false, up: 0, ...o }; this.marks.push(q); return q }
  watch(dt) {
    for (let i = this.marks.length - 1; i >= 0; i--) { const q = this.marks[i]; q.up += dt; if (!q.m.alive) { this.marks.splice(i, 1); const by = q.m.by?.mine; if (by) SCO.bonus(100, q.kind); q.gone?.(by); continue } if (!q.on) { if (q.ready && !q.ready(q)) continue; q.on = true; q.up = 0; AU.play('notice', -9) } q.t += dt; if (q.t >= q.T) { q.t = 0; q.n++; q.f(q) } }
    const n = this.b.stats.shots - this.ns; if (n > 0) { this.ns += n; this.loud?.(n) }
  }
  // ---------------------------------------------------------------- on the picture
  big(t, d, small = '') { this.bg = { t, small, d, a: 0 } }
  proj(p, W_, H) { a1.copy(p).applyMatrix4(S.cam.matrixWorldInverse); const back = a1.z > 0; a1.applyMatrix4(S.cam.projectionMatrix); const x = (a1.x * .5 + .5) * W_, y = (.5 - a1.y * .5) * H; return { x, y, back, out: back || x < 40 || x > W_ - 40 || y < 50 || y > H - 60 } }
  edge(q, W_, H, m = 70) { let dx = q.x - W_ / 2, dy = q.y - H / 2; if (q.back) { dx = -dx; dy = Math.abs(dy) } const s = Math.min((W_ / 2 - m) / Math.max(1e-3, Math.abs(dx)), (H / 2 - m * 1.25) / Math.max(1e-3, Math.abs(dy))); return { x: W_ / 2 + dx * s, y: H / 2 + dy * s, a: Math.atan2(dy, dx) } }
  draw(x, W_, H, dt) {
    const k = clamp(H / 900, .62, 1.4), p = S.player; x.save(); x.textAlign = 'center'; x.shadowColor = 'rgba(0,0,0,.85)'; x.shadowBlur = 4; x.lineCap = 'round';
    if (this.bg) { const g = this.bg; g.a += dt; const a = clamp(g.a / .18, 0, 1) * clamp((g.d - g.a) / .35, 0, 1); if (g.a >= g.d) this.bg = null; x.globalAlpha = a; if (g.small) { x.font = `${Math.round(40 * k)}px VT323,monospace`; x.fillStyle = '#fff'; x.fillText(g.small, W_ / 2, H * .40) } x.font = `600 ${Math.round(34 * k)}px ${BC}`; x.fillStyle = '#ffcf5e'; x.fillText(g.t, W_ / 2, H * .40 + 40 * k); x.globalAlpha = 1 } RW.draw(this, x, W_, H, k); x.textAlign = 'center'; if (this.rwd?.on) { x.restore(); return } if (this.back > 0 || !p.alive) { x.restore(); return }
    if (!this.cine) for (const q of this.marks) { if (!q.on) continue; const m = q.m; a1.set(m.pos.x, m.pos.y + (m.crouch ? 1.45 : 2.05), m.pos.z); const s = this.proj(a1.clone(), W_, H), u = clamp(q.t / q.T, 0, 1), hot = u > .6, c = hot ? '#ff5336' : '#ffb03a', gl = !!S.scope, r = (gl ? 15 : 10) * k; let X = s.x, Y = s.y - (gl ? 30 : 16) * k; if (s.out) { const e = this.edge(s, W_, H); X = e.x; Y = e.y; x.save(); x.translate(X, Y); x.rotate(e.a); x.fillStyle = c; x.beginPath(); x.moveTo(r + 13 * k, 0); x.lineTo(r + 3 * k, -7 * k); x.lineTo(r + 3 * k, 7 * k); x.fill(); x.restore() } const z = 1 + .4 * clamp(1 - q.up * 3, 0, 1) + (hot ? .08 * Math.sin(S.clock * 18) : 0); x.lineWidth = 4 * k; x.strokeStyle = 'rgba(0,0,0,.45)'; x.beginPath(); x.arc(X, Y, r * z, 0, TAU); x.stroke(); x.lineWidth = 3 * k; x.strokeStyle = c; x.beginPath(); x.arc(X, Y, r * z, -Math.PI / 2, -Math.PI / 2 + TAU * (1 - u)); x.stroke(); x.fillStyle = c; x.beginPath(); x.moveTo(X, Y - 5 * k); x.lineTo(X + 4 * k, Y); x.lineTo(X, Y + 5 * k); x.lineTo(X - 4 * k, Y); x.fill(); if (!s.out || q.up < 3) { x.font = `600 ${Math.round(15 * k)}px ${BC}`; x.fillText(q.kind.toUpperCase(), clamp(X, 60 * k, W_ - 60 * k), Y - r - 8 * k) } }
    this.face?.(x, W_, H, k, dt); x.restore();
  }
  // ---------------------------------------------------------------- how it ended
  /** gone from the place, as if nobody had ever been here: the chapter it belongs to goes on (turn.js). tidy(): what the mission itself has put up */
  quit() {
    const b = this.b, p = S.player, u = document.getElementById('ui'); S.ts = 1; M.H.steer = null; M.H.truce = false; b.on = b.harass = b.over = false; b.goal(''); b.q.length = b.shots.length = 0; for (const v of b.v.slice()) v.gone(); b.v.length = 0; b.drones.clear?.(); for (const s of M.list.slice()) { s.mnt?.free(); M.remove(s) } for (const c of M.corpses) { c.b.doll = null; c.b.release(); c.gone = true } M.corpses.length = 0; C.looseGuns.length = C.dollsNow.length = 0; FR.reset(); SHT.clear(); C4.clear(); p.rockets.splice(0).forEach(r => S.scene.remove(r.o)); p.fly.length = 0; FX.douse(this.fires); RU.mend(this.ru0); TR.mend(); TR.forget(); for (const n in this.aa || {}) this.air(n, null); AU.music(null, 0, 1); AU.muffle(20000); this.lp?.stop(); this.lp = null; SHT.H.fired = null; S.scope = null; S.pipe.fx.scope = null; S.expo = undefined; S.hud.prompt(''); S.hud.last.cine = false; u.classList.remove('rg', 'ms', 'cine', this.def?.ui || 'ms'); S.ms = null; this.tidy?.()
  }
  end(o) {
    if (this.over) return; this.over = true; for (const n in this.aa || {}) this.air(n, null); AU.music(null, 0, 4); card(o, this.tries, this.done)
  }
};
