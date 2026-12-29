// What else the camcorder can take back (film.js), besides the things a mission puts in front of it: men on their feet, men who have fallen, and grenades. Each gets a clock and a memory of its own
// the moment it turns up, so whatever you point the thing at really does run backwards.
import * as T from 'three'; import { S, CAPE, TEXAS } from './state.js'; import * as M from './men.js'; import * as C from './crowd.js'; import * as FR from './frags.js'; import * as FX from './fx.js'; import * as AU from './audio.js'; import { Reel } from './film.js'; import { ray } from './world.js'; import { clamp, lerp, angd, R } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), a3 = V(), HZ = 15, face = (a, b) => Math.atan2(a.x - b.x, a.z - b.z), man = (b, p, h) => { b[0].set(p.x - .42, p.y, p.z - .42); b[1].set(p.x + .42, p.y + h, p.z + .42) };
/** the last of a list that is not later than u, and everything after it is forgotten */
const back = (l, u) => { while (l.length > 1 && l[l.length - 1].u > u) l.pop(); return l[l.length - 1] };

/** A man on his feet. His clock starts when he notices you. Filmed, he goes back the way he came and his rounds fly home into his rifle; a little further, and he has not seen you yet. Let go, and it
 *  takes him as long to see you as you gave him */
export class Upright {
  constructor(ms, s, nap) {
    Object.assign(this, { ms, s, nap, P: [], Q: [], f0: s.fired || 0, y0: s.yaw, q: 0, nt: 0 }); s.tp = this;
    this.r = ms.film.add(new Reel('Southerner', { T: 3.4, lo: -5, k: 2.5, u: 0, reach: 58, cone: 4, pri: -3.5, shy: true, up: 2.15, box: b => man(b, s.pos, s.crouch ? 1.35 : 1.85), when: () => s.alive && !s.mnt && !s.hop, at: (u, v, dt) => this.at(u, dt), home: () => { s.tgt = null; s.los = false; s.seen = 0; s.sup = 0; s.crouch = false; s.spd = 0; ms.did('unseen') }, go: () => this.sees() }))
  }
  sees() { const s = this.s; if (s.rd === this || s.rd === this.nap) { s.rd = null; s.retT = 0; s.lastT = S.clock; s.tBurst = S.clock + R.r(.5, 1.2); s.moving = false; s.path = null } }
  at(u, dt) {
    const s = this.s; if (!s.alive) { this.ms.film.drop(this.r); s.tp = null; return } if (!dt) return; if (this.r.film) { if (s.rd !== this) { s.rd = this; s.burst = 0; s.thr = s.b.thr = -1; s.b.twist = 0; s.b.pitch = 0 } return }
    if (u < 0) { if (s.rd !== this.nap) { s.rd = this.nap; s.yaw = this.y0 } return } if (s.rd === this) this.sees(); if (s.rd) return; if ((this.q -= dt) <= 0) { this.q = 1 / HZ; const l = this.P; if (u >= this.r.T) for (const e of l) e.u -= 1 / HZ; l.push({ u, x: s.pos.x, y: s.pos.y, z: s.pos.z, w: s.yaw, c: s.b.clip, k: s.crouch }); if (l.length > 60) l.shift() } if (s.fired !== this.f0) { this.f0 = s.fired; this.Q.push(S.clock); if (this.Q.length > 40) this.Q.shift() }
  }
  /** in the man's place while he is being filmed (men.js) */
  tick(s, dt) {
    const u = this.r.u, e = u > 0 && this.P.length ? back(this.P, u) : null; s.spd = 0; if (!e) { s.crouch = false; s.play(s.idle, .3, -1); s.yaw += angd(s.yaw, this.y0) * clamp(dt * 3, 0, 1); return } a1.set(e.x, e.y, e.z); const d = a1.distanceTo(s.pos), k = clamp(dt * 12, 0, 1); s.pos.lerp(a1, k); s.yaw += angd(s.yaw, e.w) * k; s.crouch = e.k; s.play(e.c, .12, d > .02 ? -1.6 : -1);
    if (this.Q.length && (this.nt -= dt) <= 0) { this.nt = R.r(.09, .15); this.Q.pop(); const p = S.player, x = -Math.sin(s.yaw), z = -Math.cos(s.yaw), m = V(s.pos.x + x * .75, s.pos.y + (s.crouch ? .95 : 1.42), s.pos.z + z * .75), l = p.pos.distanceTo(s.pos), o = V(m.x + x * l + R.r(-1.4, 1.4), p.pos.y + R.r(.2, 2), m.z + z * l + R.r(-1.4, 1.4)); FX.tracer(o, m, TEXAS, 300, 1.4); s.b.kick = 1; AU.playR(l < 26 ? 'shot_nearx' : 'shot_midx', m, 0, R.r(.95, 1.05), 260, 26, 0) }
  }
}

/** A man who has fallen. His fall is taken down while it happens; filmed, he gets up out of it, and stands there until it happens to him again */
export class Fallen {
  constructor(ms, s) {
    const b = s.b; Object.assign(this, { ms, s, b, F: [], rec: true, p: s.pos.clone(), y: s.yaw, c: b.clip, sp: b.speed || 1, last: null, sn: 0, ft: 0 }); s.fn = this; const g = C.looseGuns[C.looseGuns.length - 1]; this.g = !b.gun && g && g.t < .1 && g.p.distanceTo(s.pos) < 2.4 ? g : null; this.G = [];
    this.r = ms.film.add(new Reel('Fallen Southerner', { T: 3.2, lo: -4.5, k: 2.1, u: 0, reach: 34, cone: 4.5, pri: -6, shy: true, up: 2.15, box: o => { if (this.st === 'up' || this.st === 'mid') man(o, this.p, 1.85); else { const q = b.pos; o[0].set(q.x - .55, Math.min(q.y - .25, this.p.y), q.z - .55); o[1].set(q.x + .55, q.y + .55, q.z + .55) } }, mark: o => o.copy(this.p), when: () => !this.rec && !s.gone && b.row >= 0, at: (u, v, dt) => this.at(u, v, dt), home: () => ms.did('risen'), go: () => this.falls() }))
  }
  at(u, v, dt) {
    const b = this.b; if (this.s.gone || b.row < 0) { this.ms.film.drop(this.r); return }
    if (this.rec) { if (!dt) return; const D = b.doll, q = b.lie; if (D?.bs[0].v || q) { this.t1 ??= u; const B = (D || q).bs, Q = new Float32Array(44); B.forEach((k, j) => { Q[j * 4] = k.q.x; Q[j * 4 + 1] = k.q.y; Q[j * 4 + 2] = k.q.z; Q[j * 4 + 3] = k.q.w }); this.F.push({ u, p: B[0].p.clone(), Q }); this.loc = (D || q).loc } if (this.g) this.G.push({ u, p: this.g.p.clone(), q: this.g.q.clone() }); if (q && this.F.length || u >= this.r.T) { this.rec = false; if (this.F.length < 4 || D && !D.low && u >= this.r.T) { this.ms.film.drop(this.r); return } this.r.T = this.r.u = this.last = u } return }
    if (u === this.last) return; this.last = u; if (!this.held) { this.held = true; const i = C.dollsNow.indexOf(b); if (i >= 0) C.dollsNow.splice(i, 1); b.lie = null } const t1 = this.t1;
    if (u > t1) { const F = this.F, n = F.length; let i = clamp(this.i ?? n - 2, 0, n - 2); while (i > 0 && F[i].u > u) i--; while (i < n - 2 && F[i + 1].u < u) i++; this.i = i; const A = F[i], B = F[i + 1], k = clamp((u - A.u) / Math.max(1e-4, B.u - A.u), 0, 1), q = this.q ||= new Float32Array(44); for (let j = 0; j < 44; j += 4) { const s = A.Q[j] * B.Q[j] + A.Q[j + 1] * B.Q[j + 1] + A.Q[j + 2] * B.Q[j + 2] + A.Q[j + 3] * B.Q[j + 3] < 0 ? -1 : 1; for (let e = 0; e < 4; e++) q[j + e] = lerp(A.Q[j + e], B.Q[j + e] * s, k) } a1.lerpVectors(A.p, B.p, k); b.live = false; C.puppet(b, a1.x, a1.y, a1.z, q, this.loc); this.st = 'down' }
    else if (u > 0) { if (this.st !== 'mid') { this.st = 'mid'; b.doll = null; b.live = true; b.pos.copy(this.p); b.yaw = this.y; b.play(this.c, 0, this.sp) } b.t = Math.max(0, u * this.sp); b.step(0) }
    else {
      const s = this.s, p = S.player; if (this.st !== 'up') { this.st = 'up'; b.doll = null; b.live = true; b.pos.copy(this.p); b.play('aim', .18); this.sn = S.battle.stats.shots } b.speed = v < 0 ? -1 : 1; b.yaw += angd(b.yaw, face(this.p, p.pos)) * clamp(dt * 5, 0, 1); b.step(dt);
      // while it lasts he does what he was doing before, and so can you
      if (S.battle.stats.shots !== this.sn) { this.sn = S.battle.stats.shots; if (this.hit()) { this.r.u = .001; this.falls(); return } } if (v > 0 && p.alive && u > -4.2 && (this.ft -= dt) <= 0) { this.ft = R.r(.12, .17) * (R.r(0, 1) < .3 ? 6 : 1); const m = V(this.p.x - Math.sin(b.yaw) * .75, this.p.y + 1.42, this.p.z - Math.cos(b.yaw) * .75), c = p.chest(V()), on = R.r(0, 1) < .16; c.x += R.r(-1, 1) * (on ? .1 : 1.1); c.y += R.r(-.6, 1) * (on ? .1 : 1); c.z += R.r(-1, 1) * (on ? .1 : 1.1); FX.tracer(m, c, TEXAS, 460); FX.muzzle(m, a2.copy(c).sub(m).normalize(), false); b.kick = 1; AU.play3('shot_near', m, 0, R.r(.95, 1.05), 300, 22); if (on && !ray(m, a2, m.distanceTo(c) - .5)) p.damage(8, m, s) }
    }
    const g = this.g; if (g) { const L = C.looseGuns, i = L.indexOf(g); if (u <= .02) { if (i >= 0) L.splice(i, 1); b.gun = true } else { if (i < 0) L.push(g); b.gun = false; const G = this.G; let k = 0; while (k < G.length - 1 && G[k + 1].u < u) k++; const e = G[k]; if (e) { g.p.copy(e.p); g.q.copy(e.q); g.v.set(0, 0, 0); g.w.set(0, 0, 0); g.done = false; g.t = 0; g.m.compose(g.p, g.q, a3.set(1, 1, 1)) } } } else b.gun = u <= .02
  }
  /** has the shot you have just fired gone through him? */
  hit() { const c = S.cam, e = c.matrixWorld.elements, d = a1.set(-e[8], -e[9], -e[10]).normalize(), l = Math.hypot(this.p.x - c.position.x, this.p.z - c.position.z), h = Math.hypot(d.x, d.z) || 1, x = c.position.x + d.x / h * l - this.p.x, z = c.position.z + d.z / h * l - this.p.z, y = c.position.y + d.y / h * l - this.p.y; return Math.hypot(x, z) < .34 && y > 0 && y < 1.9 && !ray(c.position, d, l - .5) }
  falls() { const p = V(this.p.x, this.p.y + 1.35, this.p.z), q = S.player.pos; FX.impact(p, a1.set(q.x - p.x, 0, q.z - p.z).normalize(), 'flesh'); AU.play3('impact_flesh', p, 0, 1, 60, 8); AU.play3('death', p, -4, R.r(.9, 1.1), 120, 10); this.ms.did('refallen') }
}

/** A grenade on its way, or at your feet. Its clock starts in the hand that threw it, and that is where it goes back to */
export class Thrown {
  constructor(ms, g) { Object.assign(this, { ms, g, P: [], T0: g.t }); g.tp = this; let o = null, m = 3.2; for (const s of M.list) { const d = s.pos.distanceTo(g.p) - 1.2; if (d < m && s.alive) { m = d; o = s } } this.o = o; this.r = ms.film.add(new Reel(g.by ? 'Your grenade' : 'Grenade', { T: 1e3, lo: 0, k: 1.8, u: .001, reach: 44, cone: 9, pri: 17, up: .5, box: b => { b[0].copy(g.p).addScalar(-.22); b[1].copy(g.p).addScalar(.22) }, when: () => !g.gone, at: (u, v, dt) => this.at(u, dt) })); if (!g.by) ms.did('thrown', g) }
  at(u, dt) {
    const g = this.g; if (!FR.list.includes(g)) { this.ms.film.drop(this.r); return } if (!dt) return; g.held = this.r.film; if (!g.held) { back(this.P, u); this.P.push({ u, p: g.p.clone(), v: g.v.clone(), q: g.m.quaternion.clone(), n: g.n }); return }
    const e = back(this.P, u); if (e) { g.p.copy(e.p); g.v.copy(e.v); g.m.quaternion.copy(e.q); g.n = e.n } g.t = this.T0 - u; if (u > .03) return; this.ms.film.drop(this.r); FR.take(g); if (g.by) { S.player.nades = Math.min(9, S.player.nades + 1); AU.play('pin', -4, .9); return } const p = this.o?.alive ? this.o.eye(V()) : g.p.clone(); FR.burst(p, { mine: true, how: 'back', team: CAPE }); this.ms.did('rocket')
  }
}
/** everybody and everything that has turned up since the last time somebody looked. nap: what a man does who has not noticed anything */
export function gather(ms, nap) {
  for (const s of M.teams[TEXAS]) if (!s.tp && s.alive && !s.rd) new Upright(ms, s, nap); for (const s of M.corpses) if (s.team === TEXAS && s.dollIn !== undefined && !s.fn && !s.gone) new Fallen(ms, s); for (const g of FR.list) if (!g.tp) new Thrown(ms, g)
}
