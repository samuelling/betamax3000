// Something heavy on the ground: how it lies on it, how it hangs on its springs, what it does to whatever stands in its way. What pushes it along (tracks, wheels) is said by whoever is made of this.
import * as T from 'three'; import { S } from '../state.js'; import * as WD from '../world.js'; import { W, floorAt, pushOut } from '../world.js'; import * as TR from '../terrain.js'; import * as FX from '../fx.js'; import * as CR from './crush.js'; import { D } from '../ruin.js'; import { play3 } from '../audio.js'; import { Reel } from './reel.js'; import { R, clamp, lerp, move, TAU } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), a3 = V(), e1 = new T.Euler(0, 0, 0, 'YXZ'), NONE = [], G = 9.81;
export class Mover {
  /** s: { hw, hl: half its width and length, top: how high, t: tons, tx: how far out it stands on the ground, feet: [[z, how high that part of it hangs], …] from the front to the back, climb: how high a step it takes, rings: [[x, z, r], …] what it touches with, sus: [how stiff, how damped] } */
  constructor(s) { this.s = s; this.p = V(); this.boxes = []; this.isVehicle = true; this.alive = true; this.mine = false; this.hh = [new Float32Array(s.feet.length), new Float32Array(s.feet.length)]; this.zero() }
  zero() { Object.assign(this, { v: 0, w: 0, u: 0, yaw: 0, y: 0, vy: 0, gp: 0, gr: 0, P: 0, Q: 0, vP: 0, vQ: 0, sp: 0, sr: 0, sh: 0, vp: 0, vr: 0, vh: 0, ax: 0, az: 0, gas: 0, tl: 0, tr: 0, ramT: 0, held: 0, airT: 0, brT: 0, dustT: 0, digT: 0 }) }
  get pos() { return this.p } get fx() { return -Math.sin(this.yaw) } get fz() { return -Math.cos(this.yaw) }
  /** somewhere, standing still */
  reset(x, z, yaw, y = null) { this.zero(); this.p.set(x, 0, z); this.yaw = yaw; this.y = y ?? this.under(x, z, 300); for (let i = 0; i < 40; i++) { this.lie(); this.y = this.gy; this.P = this.gp; this.Q = this.gr } this.place(); this.reel = null; this.home = this.row(); return this }
  under(x, z, y, st = .42) { return floorAt(x, z, y, st) }
  /** a point of its own in the world */ out(x, y, z, o = V()) { return o.set(x, y, z).applyMatrix4(this.g.matrixWorld) }
  /** What it lies on: under each side the line that carries it, front to back, over whatever sticks up highest before and behind its middle. So it bridges a ditch, and tips over a wall when its middle is past it */
  lie() {
    const { feet, tx, climb } = this.s, c = Math.cos(this.yaw), n = Math.sin(this.yaw), st = Math.tan(this.P), rt = Math.tan(this.Q), F = [0, 0], M = [0, 0]; for (let k = 0; k < 2; k++) {
      const x = k ? tx : -tx, H = this.hh[k]; let best = -1e9, m = 0, mid = null; for (let i = 0; i < feet.length; i++) { const z = feet[i][0]; H[i] = this.under(this.p.x + x * c + z * n, this.p.z - x * n + z * c, this.y - st * z + rt * x + .05, climb) - feet[i][1] }
      for (let i = 0; i < feet.length; i++) { const zi = feet[i][0]; if (zi === 0) { mid = H[i]; continue } if (zi > 0) break; for (let j = feet.length - 1; feet[j][0] > 0; j--) { const zj = feet[j][0], q = (H[i] * zj - H[j] * zi) / (zj - zi); if (q > best) { best = q; m = (H[j] - H[i]) / (zj - zi) } } }
      if (mid !== null && mid > best) { /* on its belly, like a seesaw: it stays as it is until one end is heavier */ let lo = -1e9, hi = 1e9; for (let i = 0; i < feet.length; i++) { const z = feet[i][0], q = (H[i] - mid) / (z || 1); if (z > 0) lo = Math.max(lo, q); else if (z < 0) hi = Math.min(hi, q) } if (lo > hi) lo = hi = (lo + hi) / 2; m = clamp(-st, lo, hi); best = mid } F[k] = best; M[k] = m
    } this.gy = (F[0] + F[1]) / 2; this.gp = -Math.atan((M[0] + M[1]) / 2); this.gr = Math.atan2(F[1] - F[0], 2 * tx)
  }
  /** h: seconds. a: how hard it is pushed along, w: how fast it would like to turn (both from whoever drives) */
  step(h, a, w, wk) {
    const s = this.s, v0 = this.v; this.v += a * h; this.w += clamp(w - this.w, -wk * h, wk * h); this.yaw += this.w * h; /* it does not quite go where it looks */ this.u += -this.w * this.v * h; const g = s.slip || 7; this.u -= clamp(this.u, -g * h, g * h) + this.u * Math.min(1, h * 5); const fx = this.fx, fz = this.fz; this.p.x += (fx * this.v - fz * this.u) * h; this.p.z += (fz * this.v + fx * this.u) * h; this.az += ((this.v - v0) / h - this.az) * Math.min(1, h * 10); this.ax += (this.v * this.w - this.ax) * Math.min(1, h * 8);
    this.lie(); /* up as fast as the ground pushes it, down no faster than it falls */ const d = this.gy - this.y; if (d < -.04) { this.vy = Math.max(this.vy - G * h, d / h * .35 - 3); this.airT += h; this.y = Math.max(this.gy, this.y + this.vy * h) } else { if (this.airT > .10 && this.vy < -1) this.landed(-this.vy); this.airT = 0; this.vy = 0; this.y += d * Math.min(1, h * (6 + Math.abs(this.v) * 1.6)) } const kp = 1 - Math.exp(-h * (3.2 + Math.abs(this.v) * .9)); this.P += (this.gp - this.P) * kp; this.Q += (this.gr - this.Q) * kp;
    // and on top of that it rocks on its springs
    const [k, c] = s.sus; this.vp += ((this.az * s.dive - this.sp) * k - this.vp * c) * h; this.sp += this.vp * h; this.vr += ((-this.ax * s.sway - this.sr) * k * .9 - this.vr * c) * h; this.sr += this.vr * h; this.vh += (-this.sh * k * 2.2 - this.vh * c * 1.6) * h; this.sh += this.vh * h; const q = Math.abs(this.v); if (q > .3) { const f = Math.min(1, q / 7) * (s.rough || 1); this.vp += (R() - .5) * f * .30 * Math.sqrt(h * 60) * .06; this.vr += (R() - .5) * f * .34 * Math.sqrt(h * 60) * .06; this.vh += (R() - .5) * f * .20 * Math.sqrt(h * 60) * .10 }
    this.sp = clamp(this.sp, -.13, .13); this.sr = clamp(this.sr, -.10, .10); this.sh = clamp(this.sh, -.14, .12); this.tl += (this.v - this.w * s.tx) * h; this.tr += (this.v + this.w * s.tx) * h
  }
  landed(v) { this.vp -= .10 * v * .4; this.vh -= Math.min(1.6, v * .4); this.thump?.(v) }
  /** a blow from outside: turned up at the nose, over to the right */ kick(pitch, roll, up = 0) { this.vp += pitch; this.vr += roll; this.vh += up }
  // ---------------------------------------------------------------- what is in the way
  /** Whatever breaks, breaks; the rest holds it. Says how hard it was stopped */
  meet(dt) {
    const s = this.s, c = Math.cos(this.yaw), n = Math.sin(this.yaw), heavy = s.t > 20, y = this.y, B = this.boxes; this.boxes = NONE; let best = 0, bx = 0, bz = 0, br = 0, wall = null; this.ramT -= dt; const sp = Math.hypot(this.v, this.w * s.hl * .7), vx = this.fx * this.v, vz = this.fz * this.v; let push = false;
    for (const [x, z, r] of s.rings) {
      const wx = this.p.x + x * c + z * n, wz = this.p.z - x * n + z * c, l = CR.boxesIn(wx, wz, r, y + .30, y + s.top, s.L ||= []); for (const b of l) {
        if (b.wire) { continue } const h = b.ref; if (h?.car) { if (h.dead && h.t0 !== undefined && h.torn) continue; const on = heavy && b.y + b.hy < y + 1.75; const hit = CR.press(h, wx, wz, vx + (z * this.w * c), vz - (z * this.w * n), on, dt, s.t); if (heavy) push = true; else if (hit) { /* and it takes out of him what the other one got */ const e = Math.abs(this.v); if (e > 1 && S.clock - (this.crT ?? -9) > .3) { this.crT = S.clock; this.v *= .42; this.w += R.r(-.4, .4); this.vp += (this.v > 0 ? -1 : 1) * Math.min(.5, e * .04); this.crash = e } push = true } continue } if (h || b.site || b.heap || b.hold) continue; if (sp < .25 && this.gas < .2) continue; if (b.y + b.hy < y + (heavy ? .34 : .5)) continue; if (b.stiff > S.clock) continue;
        /* a post, a table, a wall of field stone, a hedge with something in it */ const q = a3.set(clamp(b.x, wx - r, wx + r), y + Math.min(1, s.top * .5), clamp(b.z, wz - r, wz + r)); q.x -= this.fx * .25 * Math.sign(this.v || 1); q.z -= this.fz * .25 * Math.sign(this.v || 1); CR.brush(q, heavy ? 1.0 : clamp(sp * .12, 0, .8)); if (b.dead) { this.drag(dt, 0); this.v *= heavy ? b.hy > 1.1 ? .89 : .965 : .82; this.vp += (this.v > 0 ? -.05 : .05) * (heavy ? 1 : 2.4); this.crack?.(q) } else b.stiff = S.clock + .5
      } l.length = 0;
      a1.set(wx, y, wz); pushOut(a1, r, s.top, true, s.climb); const dx = a1.x - wx, dz = a1.z - wz, d = Math.hypot(dx, dz); if (d < 1e-3) continue; const lx = dx * c - dz * n, lz = dx * n + dz * c; if (d > best) { best = d; bx = dx; bz = dz; br = z; wall = { x: wx - dx / d * r, z: wz - dz / d * r, nx: dx / d, nz: dz / d, lx, lz } }
    } if (push) this.drag(dt, heavy ? 1.7 : 7); this.boxes = B; this.pushing = push; this.hit_ = best;
    if (best > 0) {
      // sixty tons do not stop for a wall: it is broken through, a piece as wide as the hull, and that takes something out of them
      const nx = bx / best, nz = bz / best, into = -(vx * nx + vz * nz); if (heavy && (into > .6 || this.gas > .35 && this.held > .18) && this.ramT <= 0 && !CR.boxesIn(wall.x, wall.z, .5, y + .3, y + 2.2).some(b => b.wire)) { this.ramT = .13; const k = clamp(.80 + Math.max(0, into) * .075 + this.held * .25, .8, 1.45); for (const e of [-1, 1]) { const px = wall.x + nz * e * 1.0, pz = wall.z - nx * e * 1.0; CR.ram(V(px - nx * .25, y + 1.35, pz - nz * .25), k, a2.set(-nx, 0, -nz)) } this.rammed?.(into, wall); this.v *= .74; this.vp += (this.v > 0 ? -1 : 1) * .12; this.vh += .15; a1.set(this.p.x + br * n, y, this.p.z + br * c); this.boxes = NONE; const q0 = a1.x, q1 = a1.z; pushOut(a1, s.hw * .9, s.top, true, s.climb); this.boxes = B; if (Math.hypot(a1.x - q0, a1.z - q1) < .15) { this.held = 0; return 0 } }
      this.held += dt * (this.gas > .2 ? 1 : 0); const L = br, ox = L * n, oz = L * c, th = clamp((oz * bx - ox * bz) / (L * L + 3), -.04, .04); this.yaw += th; this.p.x += bx - oz * th * .9; this.p.z += bz + ox * th * .9; if (into > 0) { const f = into / (Math.abs(this.v) + 1e-6); this.v -= Math.sign(this.v) * Math.min(Math.abs(this.v), into * f * 1.05); if (into > 1 && !(this.brT > S.clock)) { this.brT = S.clock + .5; this.bang?.(into, V(wall.x, y + 1, wall.z)); this.vp += (this.v > 0 ? -1 : 1) * Math.min(.5, into * .06) } } return into
    } this.held = 0; return 0
  }
  drag(dt, k) { this.v -= Math.sign(this.v) * Math.min(Math.abs(this.v), k * dt) }
  /** grass, hedges, everything that lies about and is not solid: it goes down under the front of it, a little at a time */
  mow(dt) { const q = Math.abs(this.v), s = this.s; this.digT += q * dt; if (this.digT < .55) return; this.digT = 0; const e = this.v > 0 ? -s.hl : s.hl, k = s.t > 20 ? .62 : clamp(q * .05, .2, .5); for (const x of [-s.tx, s.tx]) CR.brush(this.out(x, .35, e, V()), k) }
  /** nobody drives further than the place goes */
  bound() { const b = S.ms?.pen || S.lv?.bounds; if (!b) return; const m = this.s.hw; const x = clamp(this.p.x, b[0] + m, b[1] - m), z = clamp(this.p.z, b[2] + m, b[3] - m); if (x !== this.p.x || z !== this.p.z) { this.p.x = x; this.p.z = z; this.v *= .9 } }
  /** and none of them swims */ wade(x0, z0) { const L = S.lv?.land; if (L?.dry || W.sea || !this.s.ford) return; const wl = L ? L.sea?.[2] ?? 0 : 0, d = (x, z) => wl - TR.height(x, z), e = this.v < 0 ? -1 : 1, X = this.p.x + this.fx * e * this.s.hl * .8, Z = this.p.z + this.fz * e * this.s.hl * .8; if (d(X, Z) > this.s.ford && d(X, Z) > d(x0, z0)) { this.p.x = x0; this.p.z = z0; this.v *= .6 } }
  place() { this.p.y = this.y; const g = this.g; g.position.set(this.p.x, this.y + this.sh, this.p.z); g.quaternion.setFromEuler(e1.set(this.P + this.sp, this.yaw, this.Q + this.sr)); g.updateMatrixWorld(true); this.solid() }
  /** what is solid about it: [x, y, z, hx, hy, hz] in its own frame */
  solid() { const c = Math.cos(this.yaw), n = Math.sin(this.yaw); (this.s.boxes || []).forEach(([x, y, z, hx, hy, hz], i) => { const b = this.boxes[i] ||= { hx, hy, hz, surf: 'metal', ref: this }; b.x = this.p.x + x * c + z * n; b.y = this.y + y; b.z = this.p.z - x * n + z * c; b.c = c; b.s = n }) }
  /** how far a point is from the outside of it */ gap(q) { const c = Math.cos(this.yaw), n = Math.sin(this.yaw), x = q.x - this.p.x, z = q.z - this.p.z; return Math.hypot(Math.max(0, Math.abs(x * c - z * n) - this.s.hw), Math.max(0, Math.abs(x * n + z * c) - this.s.hl)) }
  // ---------------------------------------------------------------- on the tape
  row() { return [this.p.x, this.y, this.p.z, this.yaw, this.P, this.Q, this.sp, this.sr, this.sh, this.tl, this.tr, ...this.more()] } more() { return [] } take(r) { [this.p.x, this.y, this.p.z, this.yaw, this.P, this.Q, this.sp, this.sr, this.sh, this.tl, this.tr] = r; this.v = this.w = this.u = this.vp = this.vr = this.vh = this.vy = this.gas = this.held = 0; this.rest(r.slice ? Array.from(r).slice(11) : []) } rest() { }
  note() { const r = this.row(); this.reel ||= new Reel(r.length, [3, 11]); if (!this.reel.t.length) this.reel.push(Math.min(D.t, this.t0 ?? D.t), this.home); this.reel.push(D.t, r, 2e-4) }
  /** the clock runs back: so does it */
  back() { const q = this.reel; if (!q?.t.length) return; const o = this.o_ ||= []; if (D.t <= q.t[0]) this.take(q.first()); else { q.at(D.t, o, true); this.take(o) } this.place() }
  get moved() { return !!this.reel && this.reel.t.length > 1 }
  whole() { if (this.reel) { this.take(this.home); this.reel = null; this.place() } }
}
void lerp; void move; void TAU; void TR; void FX; void W; void WD; void play3;
