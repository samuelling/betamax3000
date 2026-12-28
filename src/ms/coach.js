// Eleven metres and nine tons of school bus. How it goes round a corner, what it does to a mailbox, where the hands are on the wheel, and how somebody gets on, finds a place and holds on to it. The story is in ms/bus.js.
import * as T from 'three'; import { S } from '../state.js'; import * as AU from '../audio.js'; import * as FX from '../fx.js'; import { PAD } from '../pad.js'; import { inp } from '../input.js'; import { Hands, hold } from '../home/hands.js'; import { MATS } from '../home/stuff.js'; import { uncast } from '../gl.js'; import { floorAt, pushOut } from '../world.js'; import { WH, EYE, LEV, FL, FA, RA, HL, ROW } from '../lv/schoolbus.js'; import { Way } from '../way.js'; import { R, clamp, lerp, move, sstep, angd, TAU } from '../util.js'; export { Way };
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), PI = Math.PI, a1 = V(), a2 = V(), a3 = V(), WB = RA - FA, smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u) };
/** where along it one touches: circles, this far back from the middle, this wide */
const BODY = [[-4.35, 1.20], [-2.6, 1.24], [-.6, 1.24], [1.5, 1.24], [3.4, 1.24], [4.25, 1.22]], WP = [[-1.03, FA], [1.03, FA], [-1.02, RA], [1.02, RA]];
export class Coach {
  constructor(bus) { this.b = bus; this.p = V(); this.yaw = 0; this.reset(0, 0, 0) }
  /** somewhere, standing still. x, z: the middle of it */
  reset(x, z, yaw) { Object.assign(this, { yaw, v: 0, st: 0, ax: 0, az: 0, pt: 0, rl: 0, vp: 0, vr: 0, vy: 0, dist: 0, rpm: 650, load: 0, jolt: 0, shut: true, stuck: 0, hitT: 0, gear: 1, br: 0, gas: 0, way: null, assist: .55, grass: 0 }); this.p.set(x, 0, z); this.y = this.ground_(true); this.put(0) }
  get fwd() { return a1.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)) }
  /** the four wheels: how high the middle of it is, and how it leans */
  ground_(now) { const c = Math.cos(this.yaw), s = Math.sin(this.yaw), h = this.h_ ||= [0, 0, 0, 0], y0 = now ? 60 : this.y; WP.forEach(([x, z], i) => { h[i] = floorAt(this.p.x + x * c + z * s, this.p.z - x * s + z * c, now ? 60 : h[i] + .42) }); const f = (h[0] + h[1]) / 2, r = (h[2] + h[3]) / 2; this.gp = Math.atan2(f - r, WB); this.gr = Math.atan2((h[1] + h[3]) / 2 - (h[0] + h[2]) / 2, 2.06); void y0; return lerp(f, r, -FA / WB) }
  /** o: gas and brake 0 to 1, turn -1 to 1 (to the right), free: nobody helps with the road */
  tick(dt, o) {
    const n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; for (let i = 0; i < n; i++) this.step(h, o); const b = this.b, on = this.v; b.v = on; b.rpm = this.rpm; b.roll = (b.roll || 0) + on * dt / .5; b.steer = -this.st * 5.0; b.front = this.st; this.put(dt)
  }
  step(dt, o) {
    const v0 = this.v, sp = Math.abs(v0); this.gas = move(this.gas, o.gas, dt * 5); this.br = move(this.br, o.brake, dt * 7); const soft = this.grass = move(this.grass, this.off ? 1 : 0, dt * 3), top = lerp(o.top || 19.5, 9.5, soft);
    // the engine is slow to begin with and has nothing left at the end; what goes backwards goes at a walk
    let a = 0; if (o.back) { a = v0 > .2 ? -5.4 : v0 > -3.2 ? -1.9 * o.brake : 0 } else { a = this.gas * 3.0 * Math.pow(Math.max(0, 1 - Math.max(0, v0) / top), .62) * (v0 < -.1 ? 2 : 1) - this.br * (sp > .05 ? 5.6 * Math.sign(v0) : 0) } a -= Math.sign(v0) * (.16 + .010 * sp + soft * 1.3) * (sp > .03 ? 1 : 0); a -= 9.8 * Math.sin(this.gp) * .55 * (sp > .3 || this.gas > .1 ? 1 : 0); this.v += a * dt; if (this.br > .02 && !o.back && Math.sign(this.v) !== Math.sign(v0) && sp < .4 || !o.gas && !o.back && Math.abs(this.v) < .05) this.v = 0; if (o.hold) this.v = move(this.v, 0, dt * 9);
    // how far the front wheels go over: all the way at a walk, and at speed no further than nine tons will stand
    const lim = Math.min(.80, Math.atan(WB * (4.7 - soft * 1.6) / (this.v * this.v + .5))); let want = clamp(o.turn, -1, 1) * lim; if (this.way && this.v > .5) { const q = this.w_ = this.way.near(this.p.x + this.fwd.x * 1.5, this.p.z + this.fwd.z * 1.5), e = angd(this.yaw, q.yaw), w = this.assist * (1 - sstep(2.6, 5.5, Math.abs(q.off))) * (1 - sstep(.45, .9, Math.abs(e))); /* the road helps a little: its own bend, and a hand on your elbow */ if (w > 0) { const A = this.way.at(q.s + 2 + this.v * .32, this.wa ||= {}); want += w * (Math.atan(WB * A.k) + (this.pull || 0) * (-e * .9 - clamp(q.off, -2, 2) * .055)) } } want = clamp(want, -lim, lim); this.st = move(this.st, want, dt * lerp(1.05, .50, sstep(4, 15, sp)) * (Math.abs(want) < Math.abs(this.st) ? 1.7 : 1));
    // it turns about its back axle
    const s0 = Math.sin(this.yaw), c0 = Math.cos(this.yaw); let rx = this.p.x + RA * s0, rz = this.p.z + RA * c0; const w = -this.v * Math.tan(this.st) / WB; this.yaw += w * dt; const s = Math.sin(this.yaw), c = Math.cos(this.yaw); rx -= s * this.v * dt; rz -= c * this.v * dt; this.p.x = rx - RA * s; this.p.z = rz - RA * c; this.dist += Math.abs(this.v) * dt;
    this.bump(dt); /* how hard it brakes, and how hard one is pushed to the right */ this.az += ((v0 - this.v) / dt - this.az) * Math.min(1, dt * 9); this.ax += (this.v * w - this.ax) * Math.min(1, dt * 7);
    // how it sits on its springs: down at the nose when it stops, out over the outside wheels in a bend
    const y = this.ground_(), k = 78, d = 6.6; this.vy += ((y - this.y) * 150 - this.vy * 15) * dt; this.y += this.vy * dt; if (this.y < y - .10) { this.y = y - .10; this.vy = Math.max(0, this.vy) } const tp = this.gp - clamp(this.az, -7, 7) * .0070, tr = this.gr - clamp(this.ax, -6, 6) * .0125; this.vp += ((tp - this.pt) * k - this.vp * d) * dt; this.vr += ((tr - this.rl) * k * .8 - this.vr * d * .8) * dt; const ru = sp * (.10 + soft * .5); this.vp += (R() - .5) * ru * .024 * Math.sqrt(dt * 60); this.vr += (R() - .5) * ru * .030 * Math.sqrt(dt * 60); this.pt += this.vp * dt; this.rl += this.vr * dt;
    // it has four gears, and one hears every one of them
    const G = [0, 5.2, 9.6, 14.6, 30], q = Math.abs(this.v); while (this.gear < 4 && q > G[this.gear] * .97) this.gear++; while (this.gear > 1 && q < G[this.gear - 1] * .72) this.gear--; const lo = G[this.gear - 1] * .72, r = clamp((q - lo) / (G[this.gear] - lo), 0, 1), idle = 640, rpm = q < .4 ? idle + this.gas * 900 * (o.hold ? 1 : .5) : lerp(1050, 2350, r) * (.78 + .22 * this.gas); this.rpm += (rpm - this.rpm) * Math.min(1, dt * 5.5); this.load += (this.gas * (q < 18.5 ? 1 : .6) - this.load) * Math.min(1, dt * 6)
  }
  /** what it runs into: it is pushed out again, turned by it, and slower for it */
  bump(dt) {
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), y = this.y; let best = 0, bx = 0, bz = 0, br = 0; for (const [z, r] of BODY) { a2.set(this.p.x + z * s, y, this.p.z + z * c); const x0 = a2.x, z0 = a2.z; pushOut(a2, r, 2.6, false, .50); const dx = a2.x - x0, dz = a2.z - z0, d = Math.hypot(dx, dz); if (d > best) { best = d; bx = dx; bz = dz; br = z } } this.hitT = Math.max(0, this.hitT - dt); if (best < 1e-4) return; const L = br - RA, ox = L * s, oz = L * c, l2 = L * L + 3, th = clamp((oz * bx - ox * bz) / l2, -.05, .05); this.yaw += th; const rx = oz * th, rz = -ox * th; this.p.x += bx - rx * .9; this.p.z += bz - rz * .9; const nx = bx / best, nz = bz / best, vn = (-s * nx - c * nz) * this.v; if (vn < 0) { const k = -vn / (Math.abs(this.v) + 1e-6), hard = -vn; this.v -= Math.sign(this.v) * Math.min(Math.abs(this.v), hard * k * 1.12); if (hard > 1.2 && this.hitT <= 0) { this.hitT = .5; this.onhit?.(hard, V(this.p.x + br * s - nx * 1.2, y + 1.1, this.p.z + br * c - nz * 1.2), nx * c - nz * s) } }
  }
  put() { this.p.y = this.y; this.b.place(this.p, this.yaw, this.pt, this.rl); this.b.g.updateMatrixWorld(true) }
  /** a shove from outside: how it rolls and pitches from it */ shove(roll, pitch = 0, up = 0) { this.vr += roll; this.vp += pitch; this.vy += up }
}
/** What your thumbs, your fingers or your feet say to it. Forward is the gas, back is the brake, and once it stands, back is back */
export function pedals(o, c) {
  const pad = PAD.on, tr = pad ? PAD.r2 : 0, br = pad ? PAD.l2 : 0, fw = S.touch ? clamp(inp.mz * 1.35, -1, 1) : pad ? 0 : inp.mz; o.gas = Math.max(tr > .06 ? tr : 0, fw > .15 ? fw : 0); o.brake = Math.max(br > .06 ? br : 0, fw < -.15 ? -fw : 0); const x = inp.mx; o.turn = pad || S.touch ? Math.sign(x) * Math.pow(Math.abs(x), 1.35) * (S.touch ? 1.1 : 1) : (o.kx = move(o.kx || 0, x, (inp.dtt || .016) * (x === 0 || x * (o.kx || 0) < 0 ? 5.5 : 2.6))); if (o.brake > .1 && c.v < .12 && (o.wt = (o.wt || 0) + (inp.dtt || .016)) > .35) o.back = true; else if (o.brake < .1) { o.back = false; o.wt = 0 } return o
}

// ---------------------------------------------------------------- at the wheel
const NW = V(0, Math.cos(WH.tilt), Math.sin(WH.tilt)), UW = V(0, Math.sin(WH.tilt), -Math.cos(WH.tilt)), rim = (f, up = 0, o = V()) => o.copy(WH.c).addScaledVector(a3.set(1, 0, 0), Math.cos(f) * WH.r).addScaledVector(UW, Math.sin(f) * WH.r).addScaledVector(NW, up);
/** a hand on the rim at the angle f (0 on the right, a quarter up at the top), so far off it */
const grasp = (m, f, up) => { const t = V(-Math.sin(f), 0, 0).addScaledVector(UW, Math.cos(f)).multiplyScalar(m > 0 ? -1 : 1), p = rim(f, up); return hold.grip(m, p, t, V(m * (.30 + .15 * Math.sin(f)), -.10, -.95), .0275) };
export class Driver {
  constructor(bus) { this.b = bus; this.f = [PI - .10, .10]; this.go = [0, 0]; this.to = [0, 0]; this.last = 0; this.busy = null; this.t = 0; this.horn = 0; this.eye = EYE.clone(); this.lean = V(); this.on = false }
  get h() { if (!this.h_ && MATS.skin) { const h = this.h_ = new Hands(this.b.g); h.floor = -9; h.reach = .16; h.eye = EYE.clone(); for (const a of [h.L, h.R]) a.sh.set(EYE.x - a.m * .20, EYE.y - .245, EYE.z + .06) } return this.h_ }
  /** both hands on it */
  take(d = .3) { const h = this.h; this.on = true; if (!h) return; h.off = false; h.L.to(() => grasp(1, this.f[0], this.lift(0)), d, .02); h.R.to(() => grasp(-1, this.f[1], this.lift(1)), d, .02); this.busy = null }
  lift(i) { return this.go[i] > 0 ? .040 * Math.sin(this.go[i] * PI) + .0 : 0 }
  leave() { const h = this.h_; this.on = false; if (h) { h.L.away(.3); h.R.away(.3) } }
  /** the wheel goes round under him, a hand goes with it as far as an arm will, lets go, and takes hold again further back. One at a time */
  tick(dt) {
    const w = this.b.steer, d = w - this.last; this.last = w; const R_ = [[PI - .95, PI + .42], [-.42, .95]]; for (let i = 0; i < 2; i++) { if (this.go[i] > 0) { this.go[i] += dt / .24; const u = smooth(Math.min(1, this.go[i])); this.f[i] = lerp(this.from[i], this.to[i], u); if (this.go[i] >= 1) this.go[i] = 0; continue } this.f[i] += d; const [lo, hi] = R_[i]; if ((this.f[i] < lo || this.f[i] > hi) && !(this.go[1 - i] > 0)) { (this.from ||= [0, 0])[i] = this.f[i]; this.to[i] = this.f[i] < lo ? hi - .30 : lo + .30; this.go[i] = 1e-3 } else this.f[i] = clamp(this.f[i], lo - .25, hi + .25) } if (Math.abs(d) < dt * .02 && !this.go[0] && !this.go[1]) { /* and when nothing goes on he finds his way back to where they rest */ this.f[0] = move(this.f[0], PI - .10, dt * .12); this.f[1] = move(this.f[1], .10, dt * .12) }
    if (this.busy && this.busy.next(dt).done) this.busy = null; const h = this.h_; if (h) h.tick(Math.max(dt, 1e-4))
  }
  /** he looks to the side: that shoulder goes back with him, and does not stand in front of what he wants to see */ glance(yaw, dt) { const h = this.h_; if (!h) return; for (const a of [h.L, h.R]) { const k = sstep(.40, 1.15, yaw * a.m); a.bk = (a.bk || 0) + (k - (a.bk || 0)) * (1 - Math.exp(-dt * 7)); a.sh.set(EYE.x - a.m * (.20 + .02 * a.bk), EYE.y - .245 - .15 * a.bk, EYE.z + .06 + .20 * a.bk) } }
  /** something with the right hand; the left one stays where it is */ do(f) { this.busy = f; f.next() }
  /** the lever: out to it, over with it, and back to the wheel. k: open (1) or shut (0) */
  *door(k, done) {
    const h = this.h, b = this.b, L = () => { const r = b.lev.rotation.y, c = Math.cos(r), s = Math.sin(r), x = -.445, z = .214; return { p: V(LEV.x + x * c + z * s, LEV.y + .022, LEV.z - x * s + z * c), u: V(-.90 * c + .43 * s, 0, .90 * s + .43 * c) } }; const Q = () => { const l = L(); return hold.bail(-1, l.p, l.u, V(.25, -.50, -.80)) }; h?.R.to(Q, .24, .02); let t = 0; while (t < .22) t += yield; AU.play('bus_lever', -3, k ? 1 : .93); const k0 = b.k.door; t = 0; while (t < .42) { t += yield; b.k.door = lerp(k0, k, smooth(t / .42)) } b.k.door = k; done?.(); t = 0; while (t < .08) t += yield; h?.R.to(() => grasp(-1, this.f[1], this.lift(1)), .28, .02); t = 0; while (t < .28) t += yield
  }
  /** the flat of the hand on the middle of the wheel */
  *honk() { const h = this.h; h?.R.to(() => hold.palm(-1, V().copy(WH.c).addScaledVector(NW, .012).add(V(.02, 0, 0)), NW, V(-.35, .55, -.75)), .10, .03); let t = 0; while (t < .09 || this.horn > 0) t += yield; h?.R.to(() => grasp(-1, this.f[1], this.lift(1)), .22, .02); t = 0; while (t < .2) t += yield }
  /** where his hands are, for the mirror and for his shadow: in the world */
  hands(o) { this.b.out(rim(this.f[0], .02, o[0].p)); this.b.out(rim(this.f[1], .02, o[1].p)); return o }
  cut() { this.busy = null; this.go = [0, 0]; this.f = [PI - .10, .10]; const h = this.h_; if (h) { h.off = true; for (const a of [h.L, h.R]) { a.goal = null; for (const m of a.meshes) m.visible = false } } this.on = false }
  off() { this.cut(); const h = this.h_; if (h) for (const a of [h.L, h.R]) for (const m of a.meshes) { this.b.g.remove(m); uncast(m) } }
}

// ---------------------------------------------------------------- whoever comes along
/** the way in: from the road up two steps to the aisle, in the bus's own metres */ const IN = [[1.95, 0, -3.0], [1.12, .35, -3.0], [.66, .66, -2.98], [.06, FL, -2.92], [.02, FL, -2.30]];
/** the seats, from the back to the front: two on a bench, the window first */ export const SEATS = []; for (let i = 7; i >= 0; i--) for (const x of [-.90, .90, -.50, .50]) SEATS.push([x, ROW(i) + .01]);
const CLIP = ['bench', 'lean', 'bench', 'doze', 'bench', 'lean', 'bench', 'bench'];
export class Rider {
  /** m: the man; bus; at: where he waits on the road */
  constructor(m, bus, o = {}) { Object.assign(this, { m, b: bus, st: 'wait', lp: V(), ly: 0, i: 0, v: o.v || 2.3, clip: o.clip, look: null, seat: null, t: R() * 5, wait: 0, o, k: 0 }); m.rd = this; m.order = 'hold'; const b = m.b; b.nogun = m.sling = true; b.pack = b.nvg = false; if (o.bare !== false) b.bare = true; if (o.hd !== undefined) b.hd = o.hd }
  get in() { return /^(in|sit|stand|up)$/.test(this.st) } get sat() { return this.st === 'sit' || this.st === 'stand' } get inn() { return this.st === 'sit' || this.st === 'in' }
  /** straight onto his seat, as if he had always been there */ sit(q) { this.seat = q; this.st = 'sit'; this.lp.set(q[0], FL, q[1]); this.ly = 0; this.k = 1; const s = this.m; s.crouch = false; s.play(this.pose, 0); s.b.t = R() * 4; this.place(); return this }
  get pose() { return this.down ? 'brace' : this.clip || CLIP[(this.seat ? SEATS.indexOf(this.seat) : 0) & 7] }
  board(q, d = 0) { this.seat = q; this.st = 'run'; this.wait = d; this.i = 0 }
  /** out again, and then along these points of the world. end: there */ leave(d, P, end) { this.st = 'up'; this.wait = d; this.out = P; this.end = end; this.i = 0; this.m.b.reach = null }
  /** a few steps in the world */
  walk(s, x, z, v, dt, y) { const dx = x - s.pos.x, dz = z - s.pos.z, d = Math.hypot(dx, dz), l = v * dt; if (d > .02) s.yaw += angd(s.yaw, Math.atan2(-dx, -dz)) * clamp(dt * 8, 0, 1); if (d <= l) { s.pos.x = x; s.pos.z = z } else { s.pos.x += dx / d * l; s.pos.z += dz / d * l; s.moving = true; s.mdx = dx / d; s.mdz = dz / d; s.spd = v; const [c, p] = v > 4.2 ? ['sprint', 5.07] : v > 1.9 ? ['run', 2.78] : ['walk', 1.58]; s.play(c, .2, v / p) } s.pos.y = lerp(s.pos.y, y ?? floorAt(s.pos.x, s.pos.z, s.pos.y + .5), clamp(dt * 12, 0, 1)); return d <= l }
  tick(s, dt) {
    this.t += dt; s.spd = 0; s.moving = false; s.sling = s.b.nogun = true; const b = this.b; s.b.ride = this.in; if (this.look !== null) s.b.eyes = this.look === 'you' ? S.cam.position : this.look; else if (this.st !== 'wait') s.b.eyes = null; if (this.wait > 0 && this.st !== 'wait' && this.st !== 'sit') { this.wait -= dt; return }
    if (this.lead) { this.lead(s, dt); return } if (this.st === 'under') return; if (this.st === 'post') { const p = S.player.pos; s.play('stand', .3); s.b.eyes = S.cam.position; s.yaw += angd(s.yaw, Math.atan2(s.pos.x - p.x, s.pos.z - p.z)) * clamp(dt * 4, 0, 1); return }
    if (this.st === 'wait' || this.st === 'busy') { this.idle?.(s, dt); return }
    if (this.st === 'run') { /* to the door, and not through each other */ const l = this.line || 0, e = b.out(a1.set(IN[0][0] + (l & 1) * .22, 0, IN[0][2] + l * .66)), g = this.road?.(s, e, l) || e; /* a long way back he keeps to the road, and does not cut the corner over somebody's wall */ if (this.walk(s, g.x, g.z, this.v, dt) && g === e) { if (l === 0 && (!this.free || this.free())) { this.st = 'in'; this.i = 1; this.lp.copy(b.g.worldToLocal(a2.copy(s.pos))); this.lp.y = 0; this.ly = angd(b.g.rotation.y, s.yaw) } else { s.play('stand', .3); s.yaw += angd(s.yaw, b.g.rotation.y + (l ? 0 : Math.PI / 2)) * clamp(dt * 6, 0, 1) } } return }
    if (this.st === 'in' && this.pause === this.i) { /* on the top step, with a hand on the rail, and something to ask */ s.play('stand', .3); this.ly += angd(this.ly, Math.atan2(this.lp.x - EYE.x, this.lp.z - EYE.z)) * clamp(dt * 6, 0, 1); return }
    if (this.st === 'in') { const P = this.i < IN.length ? IN[this.i] : this.i === IN.length ? [0, FL, this.seat[1] - .02] : [this.seat[0], FL, this.seat[1]], dx = P[0] - this.lp.x, dz = P[2] - this.lp.z, d = Math.hypot(dx, dz), v = this.i < 3 ? 1.35 : 1.9, l = v * dt, side = this.i > IN.length; if (!side) this.ly += angd(this.ly, Math.atan2(-dx, -dz)) * clamp(dt * 9, 0, 1); else this.ly += angd(this.ly, 0) * clamp(dt * 7, 0, 1); if (d <= l + .02) { this.lp.set(P[0], P[1], P[2]); if (this.i < 3) AU.play3('step_metal', b.out(a1.copy(this.lp)), -9, R.r(.8, 1), 20, 3); this.i++; if (this.i > IN.length + 1) { this.st = 'sit'; this.ly = 0; this.k = 0; s.play(this.pose, .45); this.ended?.(this) } } else { this.lp.x += dx / d * l; this.lp.z += dz / d * l; this.lp.y += (P[1] - this.lp.y) * clamp(l / Math.max(d, .05) * 1.7, 0, 1); s.spd = v; s.play(side ? 'stand' : 'walk', side ? .3 : .2, v / 1.45) } return }
    if (this.st === 'sit') { this.k = Math.min(1, this.k + dt * 2); s.play(this.pose, this.down ? .22 : .5); return }
    if (this.st === 'stand') { s.play(this.clip || 'stand', .3); return }
    if (this.st === 'up') { /* back along the aisle and down the steps */ const L = [[0, FL, this.lp.z], ...IN.slice().reverse()], P = L[Math.min(this.i, L.length - 1)], dx = P[0] - this.lp.x, dz = P[2] - this.lp.z, d = Math.hypot(dx, dz), v = this.i === 0 ? 1.2 : 1.55, l = v * dt; this.ly += angd(this.ly, this.i === 0 ? 0 : Math.atan2(-dx, -dz)) * clamp(dt * 8, 0, 1); if (d <= l + .02) { this.lp.set(P[0], P[1], P[2]); if (this.i > 3) AU.play3('step_metal', b.out(a1.copy(this.lp)), -9, R.r(.8, 1), 20, 3); if (this.i === 3 || this.i === 2) this.passed?.(this); this.i++; if (this.i >= L.length) { this.st = 'gone'; this.seat = null; s.b.ride = false; b.out(s.pos.copy(this.lp)); s.yaw = b.g.rotation.y + this.ly; this.j = 0 } } else { this.lp.x += dx / d * l; this.lp.z += dz / d * l; this.lp.y += (P[1] - this.lp.y) * clamp(l / Math.max(d, .05) * 1.7, 0, 1); s.spd = v; s.play('walk', .25, v / 1.45) } return }
    if (this.st === 'gone') { const n = this.out?.[this.j]; if (!n) { const f = this.end; this.end = null; s.play('stand', .3); f?.(s, this); return } if (this.walk(s, n[0], n[1], n[2] || 1.9, dt)) this.j++ }
  }
  /** after the bus has moved, so has he */ place() { if (!this.sat && this.st !== 'in' && !(this.st === 'up')) return; const s = this.m, b = this.b; b.out(s.pos.copy(this.lp)); s.yaw = s.b.yaw = b.g.rotation.y + this.ly; s.b.pos = s.pos; s.home.copy(s.pos) }
}
// ---------------------------------------------------------------- what it sounds like
export class Motor {
  constructor() { this.l = {}; this.on = false }
  start() { if (this.on) return; this.on = true; const L = AU.loop2; this.l = { idle: L('bus_idle', -60), run: L('bus_run', -60), roll: L('bus_roll', -60), rat: L('bus_rattle', -60) } }
  tick(dt, c, k = 1) { const l = this.l; if (!this.on) return; const r = c.rpm / 1000, q = Math.abs(c.v), db = x => x <= .001 ? -60 : 20 * Math.log10(x); if ((this.t = (this.t || 0) - dt) > 0) return; this.t = .05; l.idle?.vol(db(k * .30 * (1 - sstep(700, 1250, c.rpm)))); l.idle?.rate(c.rpm / 650); l.run?.vol(db(k * (.10 + .24 * c.load) * sstep(700, 1200, c.rpm))); l.run?.rate(r / 1.5); l.roll?.vol(db(.17 * sstep(1, 17, q) * (1 + c.grass))); l.roll?.rate(.75 + q * .022); l.rat?.vol(db(.12 * sstep(2, 15, q) * (1 + c.grass * 1.5))); l.rat?.rate(.9 + q * .012) }
  stop() { for (const n in this.l) { const q = this.l[n]; q?.vol(-60); setTimeout(() => q?.stop(), 900) } this.l = {}; this.on = false }
}
void FX; void HL; void TAU;
