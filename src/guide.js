// Nell at your ear. She has seen these tapes a hundred times, and there is nobody else to say where to go. Once, on the beach, where everybody begins, she says all of it, as it happens and never two things
// at a time: the circle, whom to shoot and whom to leave, what it is to be hit, and to be somebody else. After that it is a word now and then: a place is won, you are on the other side, you have lost the way.
import { S } from './state.js'; import { TELL } from './turn.js'; import { GUIDE } from './story.js'; import { cap } from './pad.js'; import { inp } from './input.js'; import { play, also } from './audio.js'; import { angd } from './util.js';
const W = GUIDE.walk, B = GUIDE.say, kb = t => `<kbd>${t}</kbd>`;
export class Guide {
  constructor(rw) { Object.assign(this, { rw, first: !S.set.led, q: [], did: {}, bag: {}, when: {}, t: 0, end: -9, still: 0, off: 0, np: 0, nh: 0, dn: 0 }) }
  get speaking() { return TELL.busy || this.q.length > 0 }
  get talks() { return S.set.nell !== false && !S.set.restless && !S.ms }
  /** all of it: on the beach, until he has once been through it */ get green() { return this.talks && S.lv.id === 'beach' && this.first }
  /** nobody comes loose of his own accord before the one from whom he learns what that is */ get mute() { return this.green && !this.did.duel && (this.rw.lsN || 0) < 3 && this.t < 100 }
  /** and until he has held his first place as somebody else only those come who come for it */ get calm() { return this.green && this.t < 170 && !(this.did.moved && this.did.clear) }
  /** somebody sets out after him already, while he runs to the second one */ get fetch() { return this.mute && this.np >= 1 } /** he knows how to run: now somebody may shoot at him */ get duel() { const G = this.rw.goal, g = G.cur; return G.hold && !!g?.les && this.rw.real - g.S0 > .3 || this.t > 70 } /** and until that has happened the tape does not leave the place behind */ get wait() { return this.mute && !!this.rw.goal.cur?.les }
  /** the first times there are not so many of them */ many(n, g) { return this.green ? Math.min(n, this.mute ? 1 : this.nh < 3 ? 2 : 3) : n }
  /** the next thing she has to say. ok: whether it still makes sense when it is her turn; by: how long that can wait; then: what happens when she says it */
  add(t, o = {}) { this.q.push({ t, gap: .3, by: 7, at: this.t, ...o }); return true }
  /** a word: not twice the same, and not so often */
  word(k, gap = 14, o = {}) { if (!this.talks || this.t < (this.when[k] ?? -99) + gap) return false; const l = B[k]; let b = this.bag[k]; if (!b?.length) b = this.bag[k] = l.map((_, i) => i).sort(() => Math.random() - .5); this.when[k] = this.t; return this.add(l[b.pop()], { by: 2.5, ...o }) }
  once(k) { if (this.did[k]) return false; return this.did[k] = true }
  // ------------------------------------------------------------------ what has just happened
  on(e, a, b) {
    if (!this.talks) return false; const r = this.rw, G = r.goal, o = r.osd, g = this.green;
    switch (e) {
      case 'begin': if (!g) return false; this.t = 0; this.add(W.see, { gap: .5, by: 20, then: () => { G.fly = 1; G.ping = 1; play('ui_tick', -4, 1.35); o.teach(S.touch ? '<em>Left thumb</em> runs, <em>right thumb</em> looks' : inp.pad ? '<em>Left stick</em> runs, <em>right stick</em> looks' : `${kb('W')}${kb('A')}${kb('S')}${kb('D')}run &nbsp; ${kb('Shift')}faster`, 6, true) } }); return true;
      case 'pass': this.np++; if (!g || r.les) return true; if (this.np === 1) { this.q.length = 0; this.add(W.first, { gap: .05 }) } else if (this.np === 2 && !this.did.duel) this.add(W.leave, { gap: .1, by: 3 }); else if (this.did.rule && this.did.held && this.once('going')) { this.add(W.going, { by: 3 }); this.add('Take it back. All the way, to before anybody picked up a phone.', { gap: 1.2, by: 9 }) } return true;
      case 'duel': if (g && this.once('duel')) { this.q.length = 0; const p = S.player, q = b.pos; this.add(Math.abs(angd(p.yaw, Math.atan2(p.pos.x - q.x, p.pos.z - q.z))) < 1.1 ? W.duel : W.back, { gap: 0, by: 4 }) } return true;
      case 'hit': if (g) { this.q.length = 0; this.add(W.hit, { gap: 0, by: 4 }); return true } return false;
      case 'low': return r.les ? false : this.word('low', 25, { gap: 0 });
      case 'moved': { this.once('moved'); this.q.length = 0; const t = a.team; if (g && this.once('new')) { this.add(W.new, { gap: .1 }); if (b) { this.add(t ? W.texas : W.cape, { gap: .1, then: () => { G.fly = 1; G.ping = 1 } }); this.add(W.wrist, { gap: 2.4, by: 14 }) } return true } return this.word(b ? t ? 'texas' : 'cape' : 'same', b ? 4 : 30, { gap: .2, by: 4 }) }
      case 'part': if (a.exit) { if (g && this.once('exit')) { this.q.length = 0; this.add(W.exit, { gap: .2, by: 8, then: () => { if (this.did.moved) this.first = false } }); return true } return this.word('exit', 30) } return false;
      case 'hold': this.nh++; if (g && this.once('held')) { this.q.length = 0; this.add(W.hold, { gap: 0, by: 4 }) } else if (this.nh % 2 || a.waves?.length > 1) this.word('hold', 16, { gap: 0 }); return true;
      case 'clear': if (g && a.sum && this.once('clear')) { this.add(W.clear, { gap: .1, by: 4 }); if (this.did.moved) { S.set.led = 1; S.save?.() } } else if (a.sum) this.word('clear', 10, { gap: .1 }); return true;
      case 'fell': if (g && this.once('fell')) this.add(W.fell, { gap: .4 }); else this.word('fell', 20, { gap: .4 }); return true;
      case 'ask': return this.word('ask', 1e9, { gap: .2 });
      /* what she says in place of a line of writing, the first time */ case 'line': case 'rub': case 'blast': case 'catch': if (!g) return false; if (r.les || TELL.busy || this.q.length || !this.did.moved) return 'later'; this.add(W[e], { gap: 0, by: 2 }); return true;
    } return false
  }
  /** the whole of it in one line, and what the three look like */
  rule() { this.add(W.rule, { gap: 0, by: 9, then: () => this.rw.osd.teach('<span class="lg"><i></i>Run through</span><span class="lg b"><i></i>Stay and fight</span><span class="lg g"><i></i>The way out</span>', 7.5, true) }) }
  tick(dt) {
    const r = this.rw, G = r.goal, p = S.player; if (this.talks && !this.got) { this.got = true; also('vo_guide') } if (r.st !== 'run' || !this.talks) { if (r.st !== 'run') this.still = this.off = 0; return } this.t += dt; const c = G.cur, quiet = !this.q.length && !TELL.busy && !r.les && !(r.gasp > 0);
    /* standing about, with nobody to fight and somewhere to go */ this.still = p.spd < .7 && !G.hold && !G.stop && !p.mnt && G.dist > 6 && !r.live.length && quiet && !G.ask ? this.still + dt : Math.min(0, this.still + dt * .2); if (this.still > (this.green ? 4.5 : 9)) { this.still = -20; if (this.green && this.once('idle')) this.add(W.idle, { gap: 0 }); else this.word('idle', 30) }
    /* off the way, and further off all the time */ this.off = G.stray > 24 && !G.stop && !G.onalt && quiet ? this.off + dt : 0; if (this.off > 1.6) { this.off = -8; if (this.green && this.once('far')) this.add(W.far, { gap: 0 }); else this.word('far', 22) }
    /* the three circles, on the way to the first big one */ if (this.green && this.did.moved && !this.did.rule && quiet && !G.hold && !G.stop && c.stand && G.dist < 75) { this.once('rule'); this.rule() } /* he is nearly in the first one */ if (this.green && c.les && !this.did.held && !TELL.busy && G.dist < 17) { this.once('held'); this.q.length = 0; this.add(W.hold, { gap: 0, by: 4 }) }
    const n = this.q[0]; if (!n || TELL.busy) return; if (this.t - n.at > n.by || n.ok && !n.ok()) { this.q.shift(); return } n.w = (n.w ?? n.gap) - dt; if (n.w > 0) return; this.q.shift(); for (const o of this.q) o.at = this.t; TELL.say([[0, n.t]]); n.then?.()
  }
}
