// What stands about to be driven, where nobody is at war: who gets in, who gets out, and how all of it goes back again when the tape does.
import * as T from 'three'; import { S } from '../state.js'; import { inp } from '../input.js'; import * as IN from '../input.js'; import { floorAt, pushOut, ceilAt } from '../world.js'; import * as AU from '../audio.js'; import { Tank, tick as shellsOn, clear } from './tank.js'; import { Seat } from './seat.js'; import { Grip } from './grip.js'; import { Carrier, can } from './carrier.js'; import { Cab } from './cab.js'; import { Car, ready, nameOf, kindOf, KIND } from './car.js'; import * as CARS from '../cars.js'; import { A } from '../assets.js'; import * as CR from './crush.js'; import { D } from '../ruin.js'; import { clamp } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export class Garage {
  constructor(ms) { this.ms = ms; this.l = []; this.seat = null; this.taught = null }
  tank(x, z, yaw, o) { const t = new Tank(S.scene, x, z, yaw, o); t.grip = new Grip(t); void t.grip.h; /* (made now, so that the chip knows them before he looks at them) */ this.l.push(t); return t }
  /** every kind of car that stands here is taken apart while its numbers are still there: no waiting when he opens the door */ lot() { for (const id of new Set(CARS.hulls.filter(h => h.car).map(h => h.car.id))) if (KIND[kindOf(id)]) try { ready(id) } catch (e) { console.warn('cannot be driven', id, e) } this.cars = true }
  /** the parked car he stands beside, if anybody could still drive it */
  car(p) { if (!this.cars) return null; let b = null, m = 1.15; for (const h of CARS.hulls) { const c = h.car; if (!c || h.dead || c.off || c.a[1] || h.wreck || h.fuse >= 0 || !KIND[kindOf(c.id)] || c.veil?.() || CR.flat(h)?.k > .15) continue; const x = p.pos.x - c.p.x, z = p.pos.z - c.p.z; if (x * x + z * z > 25 || Math.abs(p.pos.y - c.p.y) > 1.2) continue; const bb = A.models[c.id].bb, n = Math.sin(c.yaw), e = Math.cos(c.yaw), d = Math.hypot(Math.max(0, Math.abs(x * e - z * n) - (bb[3] - bb[0]) / 2), Math.max(0, Math.abs(x * n + z * e) - (bb[5] - bb[2]) / 2)); if (d < m) { m = d; b = h } } return b }
  /** the gun carrier: only where there is one to be had */ carrier(x, z, yaw, o) { if (!can()) return null; const t = new Carrier(S.scene, x, z, yaw, o); t.grip = new Grip(t); void t.grip.h; this.l.push(t); return t }
  get in() { return !!this.seat }
  /** what E would do here */
  offer(p) { if (this.seat) return null; let b = null, m = 2.3; for (const t of this.l) { if (!t.alive || Math.abs(p.pos.y - t.y) > 2.6) continue; const d = t.gap(p.pos); if (d < m) { m = d; b = t } } if (b) return [b.name_ || 'Get in the tank', () => this.enter(b)]; const h = this.car(p); return h ? [`Drive ${nameOf(h.car.id)}`, () => this.enter(new Car(S.scene, h))] : null }
  enter(t) { const p = S.player; p.vel.set(0, 0, 0); p.crouch = false; this.seat = t.kind === 'car' ? new Cab(t) : new Seat(t); this.ms.cine = dt => this.ride(dt); this.t0 = S.clock; IN.clear(); const T_ = this.taught ||= {}; if ((T_[t.kind] || 0) < 2) { T_[t.kind] = (T_[t.kind] || 0) + 1; this.ms.told_ && delete this.ms.told_.tank; this.ms.tell('tank', this.seat.teach(), 12) } }
  ride(dt) { const s = this.seat; if (!s) return; if (inp.hit('use') && S.clock - this.t0 > .9) { if (Math.abs(s.t.v) < 1.2) { this.out(); return } s.o.drive = () => ({ gas: 0, turn: 0, stop: true }); this.stopping = true } if (this.stopping && Math.abs(s.t.v) < .4) { this.stopping = false; this.out(); return } s.tick(dt); S.player.rock(dt); S.hud.prompt(s.hint()) }
  /** out over the side: wherever there is room to stand */
  out() {
    const s = this.seat, t = s.t, p = S.player; const w = t.s.hw + .85, l = t.s.hl + 1; let q = null; for (const [x, z] of [[-w, .15 * l], [w, .15 * l], [-w, .55 * l], [w, .55 * l], [-w, -.5 * l], [w, -.5 * l], [0, l], [0, -l]]) { const a = t.out(x, 0, z, V()), y = floorAt(a.x, a.z, t.y + .8); if (Math.abs(y - t.y) > 1.7) continue; const b = V(a.x, y, a.z); pushOut(b, .36, 1.7); if (Math.hypot(b.x - a.x, b.z - a.z) > .35 || ceilAt(b.x, b.z, y) < y + 1.8) continue; q = b; break } if (!q) q = t.out(-w, 0, .3, V());
    s.leave(); this.seat = null; this.ms.cine = null; p.pos.copy(q); p.vel.set(0, 0, 0); p.gnd = true; p.yaw = s.ya; p.pitch = clamp(s.pi, -.6, .4); p.eh = 1.66; p.lag = p.lagV = 0; p.view.hide(false); p.view.show(p.w[p.cur].id); p.sw = .37; IN.clear()
  }
  // ---------------------------------------------------------------- each frame
  tick(dt) { shellsOn(dt); CR.tick(dt); for (const t of this.l) if (t !== this.seat?.t) t.tick(dt, null); this.seat || 0 }
  /** the tape runs back: every one of them goes home the way it came */
  back(dt) { clear(); CR.back(); for (const t of this.l) { t.back(); t.show(dt); t.prints?.back(); t.load = 0 } const s = this.seat; if (s) { if (s.t.kind === 'car') s.t.back(); s.en.tick(dt, s.t); s.see(dt) } }
  whole() { clear(); CR.whole(); for (const t of this.l) { t.whole(); t.show(1); if (t.prints) { t.prints.n = 0; t.prints.up() } } if (this.seat) { if (this.seat.t.kind === 'car') this.seat.t.whole(); this.seat.see(.016) } }
  get moved() { return this.l.some(t => t.moved) || CR.moved() } /** did anything of it move in the second before t? */ busy(t) { return this.l.some(q => q.reel?.busy(t - .9, t)) || CR.busy(t - .5, t) }
  /** how long ago the last thing happened that can be taken back */ get since() { let m = -1; for (const t of this.l) { const r = t.reel; if (r && r.t.length > 1) m = Math.max(m, r.t[r.t.length - 1]) } m = Math.max(m, CR.last()); return m < 0 ? 1e9 : D.t - m }
  face(x, W_, H, k) { if (this.seat && !(this.ms.r_ > 0)) this.seat.face(x, W_, H, k) }
}
void AU;
