// What stands about to be driven, where nobody is at war: who gets in, who gets out, and how all of it goes back again when the tape does.
import * as T from 'three'; import { S } from '../state.js'; import { inp } from '../input.js'; import * as IN from '../input.js'; import { floorAt, pushOut, ceilAt } from '../world.js'; import * as AU from '../audio.js'; import { Tank, tick as shellsOn, clear } from './tank.js'; import { Seat } from './seat.js'; import { Grip } from './grip.js'; import * as CR from './crush.js'; import { D } from '../ruin.js'; import { clamp } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export class Garage {
  constructor(ms) { this.ms = ms; this.l = []; this.seat = null; this.taught = 0 }
  tank(x, z, yaw, o) { const t = new Tank(S.scene, x, z, yaw, o); t.grip = new Grip(t); void t.grip.h; /* (made now, so that the chip knows them before he looks at them) */ this.l.push(t); return t }
  get in() { return !!this.seat }
  /** what E would do here */
  offer(p) { if (this.seat) return null; let b = null, m = 2.3; for (const t of this.l) { if (!t.alive || Math.abs(p.pos.y - t.y) > 2.6) continue; const d = t.gap(p.pos); if (d < m) { m = d; b = t } } return b ? [b.name_ || 'Get in the tank', () => this.enter(b)] : null }
  enter(t) { const p = S.player; p.vel.set(0, 0, 0); p.crouch = false; t.name_ ||= null; this.seat = new Seat(t); this.ms.cine = dt => this.ride(dt); this.t0 = S.clock; IN.clear(); if (this.taught < 2) { this.taught++; this.ms.told_ && delete this.ms.told_.tank; this.ms.tell('tank', this.seat.teach(), 12) } }
  ride(dt) { const s = this.seat; if (!s) return; if (inp.hit('use') && S.clock - this.t0 > .9) { if (Math.abs(s.t.v) < 1.2) { this.out(); return } s.o.drive = () => ({ gas: 0, turn: 0, stop: true }); this.stopping = true } if (this.stopping && Math.abs(s.t.v) < .4) { this.stopping = false; this.out(); return } s.tick(dt); S.player.rock(dt); S.hud.prompt(s.hint()) }
  /** out over the side: wherever there is room to stand */
  out() {
    const s = this.seat, t = s.t, p = S.player; let q = null; for (const [x, z] of [[-2.7, .3], [2.7, .3], [-2.7, 2.6], [2.7, 2.6], [-2.7, -2.4], [2.7, -2.4], [0, 4.9], [0, -4.9]]) { const a = t.out(x, 0, z, V()), y = floorAt(a.x, a.z, t.y + .8); if (Math.abs(y - t.y) > 1.7) continue; const b = V(a.x, y, a.z); pushOut(b, .36, 1.7); if (Math.hypot(b.x - a.x, b.z - a.z) > .35 || ceilAt(b.x, b.z, y) < y + 1.8) continue; q = b; break } if (!q) q = t.out(-2.7, 0, .3, V());
    s.leave(); this.seat = null; this.ms.cine = null; p.pos.copy(q); p.vel.set(0, 0, 0); p.gnd = true; p.yaw = s.ya; p.pitch = clamp(s.pi, -.6, .4); p.eh = 1.66; p.lag = p.lagV = 0; p.view.hide(false); p.view.show(p.w[p.cur].id); p.sw = .37; IN.clear()
  }
  // ---------------------------------------------------------------- each frame
  tick(dt) { shellsOn(dt); for (const t of this.l) if (t !== this.seat?.t) t.tick(dt, null); this.seat || 0 }
  /** the tape runs back: every one of them goes home the way it came */
  back(dt) { clear(); CR.back(); for (const t of this.l) { t.back(); t.show(dt); t.prints.back(); t.load = 0 } const s = this.seat; if (s) { s.en.tick(dt); s.see(dt) } }
  whole() { clear(); CR.whole(); for (const t of this.l) { t.whole(); t.show(1); t.prints.n = 0; t.prints.up() } if (this.seat) this.seat.see(.016) }
  get moved() { return this.l.some(t => t.moved) } /** did anything of it move in the second before t? */ busy(t) { return this.l.some(q => q.reel?.busy(t - .9, t)) || CR.busy(t - .5, t) }
  /** how long ago the last thing happened that can be taken back */ get since() { let m = -1; for (const t of this.l) { const r = t.reel; if (r && r.t.length > 1) m = Math.max(m, r.t[r.t.length - 1]) } return m < 0 ? 1e9 : D.t - m }
  face(x, W_, H, k) { if (this.seat && !(this.ms.r_ > 0)) this.seat.face(x, W_, H, k) }
}
void AU;
