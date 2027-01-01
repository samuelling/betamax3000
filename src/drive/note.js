// The note of an engine: three recordings of real ones, each turning at its own speed, and a throttle. Pulling, one hears all of it; with the foot off, only what comes through the pipe.
import * as AU from '../audio.js'; import { clamp, lerp, sstep } from '../util.js';
const db = x => x <= .001 ? -60 : 20 * Math.log10(x);
/** l: [loop, at how many revolutions a minute it was taken], from: idling, to: as fast as it goes (tools/motors.py) */
const KIND = { car: { l: [['car_idle', 840], ['car_run', 1800], ['car_high', 4500]], from: 860, to: 5300, start: 'car_start' }, big: { l: [['big_idle', 825], ['big_run', 1440], ['big_high', 3360]], from: 760, to: 4100, start: 'big_start' } };
export class Note {
  /** kind: 'car' four or six cylinders, 'big' eight. tone: how fast it turns against a middling one */
  constructor(kind, tone = 1) { this.k = KIND[kind]; this.tone = clamp(1 + (tone - 1) * .45, .85, 1.12); this.l = null }
  start(vol = -5) { AU.play(this.k.start, vol, this.tone); this.l = this.k.l.map(([n]) => AU.loop2(n, -60)) }
  /** w: 0 idling … 1 flat out. load: how far the pedal is down. k: how loud in all. inside: there is a bulkhead and a carpet between you and it */
  at(w, load, k = 1, inside = false) {
    const { l, from, to } = this.k; if (!this.l) return; const r = (from + (to - from) * clamp(w, 0, 1.05)) * this.tone, loud = k * lerp(.42, .80, sstep(.02, .25, w)) * lerp(.52, 1, load), cut = (inside ? lerp(420, 1500, load) : lerp(900, 8500, load * load)) * (.7 + .8 * w) + (w < .06 ? 1600 : 0);
    for (let i = 0; i < 3; i++) { const q = this.l[i], m = l[i][1], lo = i ? l[i - 1][1] : 0, hi = i < 2 ? l[i + 1][1] : 1e9, a = i ? sstep(.34, .72, Math.log(r / lo) / Math.log(m / lo)) : 1, b = i < 2 ? 1 - sstep(.34, .72, Math.log(Math.max(r, m) / m) / Math.log(hi / m)) : 1; q?.vol(db(loud * Math.sqrt(a * b)), .07); q?.rate(clamp(r / m, .5, 2.2), .06); q?.hz(cut) }
  }
  stop() { const l = this.l; this.l = null; for (const q of l || []) { q?.vol(-60, .25); setTimeout(() => q?.stop(), 1200) } }
}
