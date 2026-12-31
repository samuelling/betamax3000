// What it sounds like: fifteen hundred horsepower idling and at work, links over the sprocket, the motor that turns the turret.
import * as AU from '../audio.js'; import { S } from '../state.js'; import { clamp, lerp, sstep } from '../util.js';
const db = x => x <= .001 ? -60 : 20 * Math.log10(x);
export class Engine {
  /** own: you sit in it. Otherwise it is somewhere, and is heard from there */
  constructor(t, own, k = 1) { this.t = t; this.own = own; this.k = k; this.l = null; this.rpm = .3; this.tm = 0; this.q = 0 }
  start() { if (this.l) return; const L = (n, v, u, m) => this.own ? AU.loop2(n, -60) : AU.loop3(n, v, u, m); this.l = { idle: L('tank_idle', 5, 16, 420), run: L('tank_run', 7, 20, 620), trk: L('tank_track', 4, 16, 420), tur: this.own ? AU.loop2('tank_turret', -60) : null } }
  tick(dt, o) {
    const t = this.t, l = this.l; if (!l) return; const v = Math.max(Math.abs(t.v - t.w * 1.5), Math.abs(t.v + t.w * 1.5)), g = Math.max(t.gas, Math.min(1, Math.abs(t.tn || 0)) * .7), want = .26 + g * .34 + clamp(v / 12.5, 0, 1) * .42; this.rpm += (want - this.rpm) * Math.min(1, dt * (want > this.rpm ? 2.4 : 1.5)); this.g = lerp(this.g || 0, g, Math.min(1, dt * 5)); if ((this.tm -= dt) > 0) return; const e = this.tm = .05, r = this.rpm;
    if (this.own) { const k = this.k; l.idle?.vol(db(k * .34 * (1 - sstep(.34, .62, r)))); l.idle?.rate(.86 + r * .6); l.run?.vol(db(k * sstep(.28, .52, r) * (.16 + .30 * this.g))); l.run?.rate(.62 + r * .72); l.trk?.vol(db(k * .30 * sstep(.15, 6, v))); l.trk?.rate(clamp(.45 + v * .085, .45, 1.5)); this.q = lerp(this.q, clamp(Math.abs(t.wt) / .98, 0, 1), .5); l.tur?.vol(db(k * .10 * sstep(.04, .5, this.q))); l.tur?.rate(.7 + this.q * .45) }
    else { const p = t.p; l.idle?.at(p, .86 + r * .6, e); l.run?.at(p, .62 + r * .72, e); l.trk?.at(p, clamp(.45 + v * .085, .3, 1.5), e) } void o; void S
  }
  stop() { const l = this.l; this.l = null; if (!l) return; for (const n in l) { const q = l[n]; if (!q) continue; if (this.own) { q.vol(-60); setTimeout(() => q.stop(), 1600) } else q.stop() } }
}
