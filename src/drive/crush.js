// What is in the way of sixty tons. A car goes flat under them, a fence and a hedge go down, a wall is broken through; and where a place ends, the wire holds.
import * as T from 'three'; import { S } from '../state.js'; import * as WD from '../world.js'; import { W } from '../world.js'; import * as FR from '../frail.js'; import * as RB from '../rubble.js'; import * as FX from '../fx.js'; import * as CARS from '../cars.js'; import { D } from '../ruin.js'; import { play3, playD } from '../audio.js'; import { Reel } from './reel.js'; import { R, clamp } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), m1 = new T.Matrix4(), m2 = new T.Matrix4(), q1 = new T.Quaternion(), UP = V(0, 1, 0), s1 = V();
/** every solid box a circle of radius r at (x, z) touches, between y0 and y1 */
export function boxesIn(x, z, r, y0, y1, out = []) { const seen = b => { if (b.dead || b.ghost || b.y + b.hy < y0 || b.y - b.hy > y1 || out.includes(b)) return; const px = x - b.x, pz = z - b.z, lx = px * b.c - pz * b.s, lz = px * b.s + pz * b.c, dx = Math.max(0, Math.abs(lx) - b.hx), dz = Math.max(0, Math.abs(lz) - b.hz); if (dx * dx + dz * dz < r * r) out.push(b) }; const k = new Set(); for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) { const l = WD.boxesAt(x + i * Math.min(r, 7.9), z + j * Math.min(r, 7.9)); if (l && !k.has(l)) { k.add(l); for (const b of l) seen(b) } } return out }

// ------------------------------------------------------------------ cars
/** every car that has been driven over: how flat it is, and where it has been shoved to */
const FLAT = new Map();
class Flat {
  constructor(h) { this.h = h; const c = h.car; this.x = this.x0 = c.p.x; this.z = this.z0 = c.p.z; this.yaw = this.yaw0 = c.yaw; this.k = 0; this.M0 = c.M.clone(); this.a0 = c.a.slice(); this.B = h.boxes.map(b => ({ b, x: b.x, y: b.y, z: b.z, hy: b.hy, c: b.c, s: b.s, dead: !!b.dead, lo: b.y - b.hy - c.p.y, hi: b.y + b.hy - c.p.y })); this.r = new Reel(4, [3]); this.r.push(D.t - 1e-3, [this.k, this.x, this.z, this.yaw]); this.tm = 0 }
  /** as it is now */
  show() {
    const c = this.h.car, k = this.k, dy = this.yaw - this.yaw0; if (k > .02 || dy || this.x !== this.x0 || this.z !== this.z0) { /* flat, a little wider and longer (one that is in pieces already is drawn by somebody else, and only moves) */ m1.compose(s1.set(this.x, c.p.y, this.z), q1.setFromAxisAngle(UP, dy), a1.set(1, 1, 1)); c.M.copy(m1).multiply(m2.makeTranslation(-this.x0, -c.p.y, -this.z0)).multiply(this.M0); if (!this.h.wreck) c.M.multiply(m2.makeScale(1 + .13 * k, 1 - .64 * k, 1 + .05 * k)); c.a[2] = 1; if (k > .25) c.a[3] = Math.min(1, this.a0[3] + .3) } else { c.M.copy(this.M0); c.a.splice(0, 4, ...this.a0) }
    c.dirty = true; const s = Math.sin(dy), e = Math.cos(dy); this.B.forEach((q, i) => { const dx = q.x - this.x0, dz = q.z - this.z0, b = q.b; b.x = this.x + dx * e + dz * s; b.z = this.z - dx * s + dz * e; b.c = q.c * e - q.s * s; b.s = q.s * e + q.c * s; const f = 1 - .60 * k, lo = q.lo * f, hi = q.hi * f; b.y = c.p.y + (lo + hi) / 2; b.hy = Math.max(.02, (hi - lo) / 2); b.dead = q.dead || i === 1 && k > .55 })
  }
  note() { if (D.t - this.tm > .03 || D.t < this.tm) { this.tm = D.t; this.r.push(D.t, [this.k, this.x, this.z, this.yaw]) } }
  back() { const o = this.o ||= [0, 0, 0, 0]; if (D.t <= this.r.t[0]) { [this.k, this.x, this.z, this.yaw] = this.r.r[0]; this.show(); FLAT.delete(this.h); return } this.r.at(D.t, o, true); [this.k, this.x, this.z, this.yaw] = o; this.tm = 0; this.show() }
}
/** some of it comes off */
function shed(h, x, z, n, v) { const y = h.car.p.y + .6, c = h.wreck?.scrap?.() || [.10, .10, .105]; for (let i = 0; i < n; i++) RB.one(i % 3 ? 'metal' : 'glass', V(x + R.r(-.9, .9), y + R.r(-.2, .5), z + R.r(-.9, .9)), a1.set(R.r(-1, 1), R.r(.3, 1.1), R.r(-1, 1)).clone(), R.r(2, 4) + v * .5, i % 3 ? c.map(q => q * R.r(.6, 1.6)) : [.55, .62, .60], i % 3 ? [R.r(.15, .5), 1, R.r(.1, .35)] : R.r(.5, 1.1)) }
/** the point (x, z) of something that weighs t tons and moves with (vx, vz) is on, or in, this car. on: it stands on it */
export function press(h, x, z, vx, vz, on, dt, t = 60) {
  if (!h.car) return false; let f = FLAT.get(h); if (!f) { f = new Flat(h); FLAT.set(h, f); if (h.hp > 40) h.hp = 40 } const v = Math.hypot(vx, vz), heavy = t > 20;
  if (!f.hurt) { f.hurt = 1; play3('glass', h.p, 3, R.r(.85, 1.1), 90, 9); playD('tank_crush', h.p, 5, R.r(.9, 1.1), 240, 14); shed(h, x, z, heavy ? 12 : 5, v); if (R() < .35) h.alarm = Math.max(h.alarm, R.r(4, 8)); if (h.wreck) h.wreck.hitBy(V(x, h.car.p.y + .6, z), .7) }
  if (on && heavy) { const k = Math.min(1, f.k + dt * (2.2 + v * .5)); if (f.k < .5 && k >= .5) { playD('tank_crush', h.p, 7, R.r(.72, .85), 260, 16); shed(h, x, z, 14, v); FX.dust(h.p.x, h.p.y + .2, h.p.z, 2.2, .3, [0, .6, 0]); if (h.wreck) { h.wreck.hitBy(V(x, h.car.p.y + .5, z), 1); h.low(true) } } f.k = k } else { /* shoved: along with whatever pushes it, and round its own middle */ const p = heavy ? .55 : .85, dx = vx * dt * p, dz = vz * dt * p; f.x += dx; f.z += dz; f.yaw += clamp(((z - f.z) * vx - (x - f.x) * vz) * dt * .10, -.05, .05); if (v > .5 && R() < dt * 9) play3('impact_metal', h.p, -4, R.r(.5, .7), 90, 9) }
  f.note(); f.show(); return true
}
/** the clock runs back: they fill out again */
export function back() { for (const f of [...FLAT.values()]) f.back() } export const whole = () => { for (const f of [...FLAT.values()]) { [f.k, f.x, f.z, f.yaw] = f.r.r[0]; f.show() } FLAT.clear() }; export const flat = h => FLAT.get(h); export const busy = (a, b) => { for (const f of FLAT.values()) if (f.r.busy(a, b)) return true; return false };

// ------------------------------------------------------------------ everything else
/** something small gives way to a push at p. s: how hard */
export const brush = (p, s) => { FR.blast(p, s); RB.blow(p, s * .5) };
/** a wall. k: how hard it is rammed. What stands behind it comes after it by itself (ruin.js) */
export function ram(p, k, dir) {
  W.blast?.(p, k, { w: .92, ram: true, nodig: true }); FX.debris(p, 1.4); for (let i = 0; i < 5; i++) FX.puff('puff', p.x + R.r(-1.4, 1.4), p.y + R.r(-1, .8), p.z + R.r(-1.4, 1.4), { life: R.r(1.6, 3.2), size: [1.2, R.r(3.5, 5.5)], col: [.60, .57, .52], alpha: .42, vel: [dir.x * R.r(0, 3) + R.r(-1, 1), R.r(.2, 1.6), dir.z * R.r(0, 3) + R.r(-1, 1)], drag: 2.2, wind: .4, rot: R() * 6.28 }); playD('impact_rock', p, 6, R.r(.45, .6), 260, 20); playD('debris', p, 4, R.r(.7, .85), 260, 20)
}
export const CARD = CARS; void S;
