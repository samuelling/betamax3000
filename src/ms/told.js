// For missions in which people talk. Who says what, one after another; who can be heard only when you stand near him; what you are asked to do and where; and one stage after the other: go('hall') runs
// e_hall() once and s_hall(dt) from then on.
import * as T from 'three'; import { S } from '../state.js'; import * as AU from '../audio.js'; import * as M from '../men.js'; import * as IN from '../input.js'; import { inp } from '../input.js'; import { cap } from '../pad.js'; import { V, $ } from './live.js'; import { Reach } from '../dark/reach.js'; import { angd, clamp } from '../util.js';
export const key = t => 'vo_' + t.toLowerCase().split(' ').map(w => w.replace(/[^a-z]/g, '')).filter(Boolean).slice(0, 3).join('_');
/** how long it takes to say it */ export const long = t => AU.dur(key(t)) || .9 + t.length * .058;
/** which way it is from x, z to u, v */ export const yawTo = (x, z, u, v) => Math.atan2(x - u, z - v);
export const told = B => class extends B {
  /** once, before anything else */ tell_() { Object.assign(this, { st: '', bt: 0, said_: {}, r: new Reach(), who_: new Map() }) }
  go(st) { this.st = st; this.bt = 0; this['e_' + st]?.() }
  /** what there is to do, and where. r: how near that is */ aim(t, p, r = 1.2) { this.b.goal(t); this.b.obj = p ? { pos: p.isVector3 ? p : V(...p), r } : null }
  /** a hint, once */ tip(k, t, d = 7) { if (this.said_['t_' + k]) return false; this.said_['t_' + k] = 1; $('#tip').innerHTML = t; S.hud.tipT = S.clock + d; return true }
  keep(t) { $('#tip').innerHTML = t; S.hud.tipT = S.clock + .25 }
  get kE() { return inp.pad ? cap('□') === '□' ? '□' : 'X' : 'E' } get kF() { return inp.pad ? cap('R1') === 'R1' ? 'R2' : 'RT' : 'Mouse' } get kA() { return inp.pad ? cap('R1') === 'R1' ? 'L2' : 'LT' : 'Right mouse' }
  /** somebody in the room. Where he stands is where it comes from; without a place it is in your own head, or your own voice */
  voice(w, t) { const m = this.who_.get(w), d = long(t); if (m) { const p = m.pos, h = m.h ?? 1.45; this.vh_ = AU.play3(key(t), V(p.x, p.y + h, p.z), m.v ?? 5, 1, 34, 4.5); m.talk?.(d) } else this.vh_ = AU.play(key(t), this.own_ ?? 1); S.hud.radio(w, t, d + .7, true); return d }
  /** a few of them, one after another: [who, what, how long nobody says anything after it, what happens as it begins]. Gives back how long all of it takes. then(): when it is over */
  talk(k, l, t = 0, then) { if (k && this.said_[k]) return 0; if (k) this.said_[k] = 1; const n = this.tries, Q = this.b.q, it = this.it_ = (this.it_ || []).filter(q => Q.includes(q)), at = (d, f) => { this.after(d, f); it.push(Q[Q.length - 1]) }; for (const [w, s, g = .45, f] of l) { at(t, () => { if (n !== this.tries || this.back > 0 || this.over) return; f?.(); if (s) this.voice(w, s) }); t += (s ? long(s) : 0) + g } at(t, () => { if (then && n === this.tries && !this.over) then() }); this.busy = this.real + t; return t }
  /** whoever has heard enough of it: straight on to the next thing somebody says */
  skip() { const b = this.b, l = (this.it_ || []).filter(q => b.q.includes(q)), d = Math.min(...l.map(q => q[0])) - b.t; if (!l.length || !(d > .12)) return false; for (const q of l) q[0] -= d; this.busy -= d; AU.cut(this.vh_); this.vh_ = null; return true }
  /** in the middle of a scene: E goes on. Says so once */ onward() { if (!this.talking) return; if (inp.hit('use') || inp.hit('jump')) this.skip(); if (!S.touch && !this.said_.t_on && this.real > (this.on_ ||= this.real + 2.5)) this.tip('on', `<kbd>${this.kE}</kbd>Next line`, 4) }
  /** is anybody still in the middle of it? */ get talking() { return this.real < (this.busy || 0) }
  /** your hands are at something small (dark/reach.js) */
  doing(o, run, done) { S.hud.prompt(''); this.r.go(o, run, () => { this.cine = null; done?.() }); this.cine = dt => this.r.tick(dt) }
  /** near enough to a place, and turned to it */ by(x, z, r = 1.3, y) { const p = S.player, q = p.pos, d = Math.hypot(q.x - x, q.z - z); return d < r && (y === undefined || Math.abs(q.y - y) < 1) && (d < .55 || Math.abs(angd(p.yaw, yawTo(q.x, q.z, x, z))) < 1.25) }
  /** somebody turns to you while you talk to him, and back again. m: a man; far: how near you have to be */
  heed(m, dt, far = 3.4, home) { const p = S.player.pos, d = Math.hypot(m.pos.x - p.x, m.pos.z - p.z), on = d < far && Math.abs(m.pos.y - p.y) < 1.4, a = on ? clamp(angd(m.yaw, yawTo(m.pos.x, m.pos.z, p.x, p.z)), -1.15, 1.15) : 0; m.b.twist += (a - (m.b.twist || 0)) * (1 - Math.exp(-dt * 3.2)); void home }
  untell() { this.r.off(); IN.release(); $('#tip').innerHTML = '' }
};
void T; void M;
