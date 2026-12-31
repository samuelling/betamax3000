// A tank with somebody else in it, who has seen you: it comes ashore in a hovercraft, looks for a place with a view of you, stops, aims and fires.
import * as T from 'three'; import { S, TEXAS } from '../state.js'; import * as M from '../men.js'; import * as VH from '../vehicles.js'; import * as WK from './wreck.js'; import * as SCO from '../score.js'; import { Tank, DO } from './tank.js'; import { ray, hit } from '../world.js'; import { height } from '../terrain.js'; import { loop3 } from '../audio.js'; import { R, clamp, lerp, angd } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), a3 = V();
/** the head of whoever sits in it. o.want(t): where it would like to be next, o.box: how far it may go, o.at(): what it is after ({ p, v }) */
export class Driver {
  constructor(t, o) { Object.assign(this, { t, o, wp: null, wt: 0, seen: 0, n: 0, er: V(), out: { gas: 0, turn: 0 }, held: 0, hit: 0 }) }
  tick(dt) {
    const t = this.t, o = this.o, q = this.out, g = o.at(); if (!t.alive) return; if ((this.wt -= dt) < 0 || !this.wp) { this.wp = o.want(t); this.wt = R.r(7, 13); this.held = 0 } const dx = this.wp.x - t.p.x, dz = this.wp.z - t.p.z, L = Math.hypot(dx, dz), a = angd(t.yaw, Math.atan2(-dx, -dz)), back = Math.abs(a) > 2.2 && L < 26, b = back ? angd(t.yaw, Math.atan2(dx, dz)) : a; /* it stops to shoot */ const aim = this.seen > .4 && t.load < 1.3 && !!g; q.stop = L < 4 || aim && L < 60; if (q.stop) { q.gas = 0; q.turn = 0 } else { q.turn = -clamp(b * 1.7, -1, 1); q.gas = (back ? -1 : 1) * clamp(1.25 - Math.abs(b) * 1.1, .12, 1) * (L < 14 ? .5 : 1) }
    /* stuck behind something: somewhere else, then */ if (!q.stop && Math.abs(t.v) < .3) { if ((this.held += dt) > 2.6) { this.held = 0; this.wt = 0; this.wp = null } } else this.held = 0;
    if (g) { const { p, d } = t.bore(), D_ = p.distanceTo(g.p); a1.copy(g.p); if (g.v) a1.addScaledVector(g.v, D_ / DO.shell); const vis = this.vis(p, g); this.seen = vis ? this.seen + dt : Math.max(0, this.seen - dt * .7); /* the first shot is a guess, and each after it a better one */ a2.copy(a1).add(this.er); a2.y += D_ * D_ * 5 / (2 * DO.shell ** 2); q.at = this.at_ = (this.at_ || V()).copy(a2); if (vis && this.seen > 1.6 && t.ready && t.off < .012 && Math.abs(t.v) < 1.6) { t.fire({ team: t.team, how: 'tank' }, { load: o.load || R.r(6, 8), dmg: o.dmg ?? 300 }); this.n++; this.err(D_) } void d } else q.at = null; t.tick(dt, q); this.o.after?.(dt)
  }
  err(L = 100) { const k = (this.o.miss ?? 1) * Math.max(.35, 2.1 - this.n * .55) * L * .021; this.er.set(R.r(-1, 1) * k, R.r(-.3, .6) * k * .5, R.r(-1, 1) * k) }
  vis(p, g) { if (S.clock < (this.vT || 0)) return this.v_; this.vT = S.clock + .2; a3.copy(g.p).sub(p); const L = a3.length(), B = this.t.boxes; if (L > (this.o.far || 320)) return this.v_ = false; this.t.boxes = []; const r = ray(p, a3.divideScalar(L), L); this.t.boxes = B; return this.v_ = !r || L - hit.t < 4.5 }
}
export class Foe {
  constructor(war, x) {
    this.w = war; const b = war.b, z0 = -420, land = [x, -138 + R.r(-6, 6)], c = this.c = new VH.Lcac(x + R.r(-60, 60), V(land[0], 0, land[1]), [], z0); c.stay = 11; b.v.push(c); const t = this.t = new Tank(S.scene, c.pos.x, z0, c.yaw, { side: TEXAS, n: 5, hp: 760 }); t.on = true; this.st = 'sea'; this.u = 0; this.loop = loop3('tank_run', 4, 34, 800); t.destroy = (from, by) => { WK.kill(t, from, by); this.loop?.stop(); if (by?.mine) { SCO.add(800, 'Tank destroyed', true); SCO.earn(4) } this.w.ft = Math.max(this.w.ft, R.r(40, 70)) };
    this.d = new Driver(t, { miss: [1.5, 1, .7][S.set.diff ?? 1], at: () => { const s = war.gar.seat?.t, p = S.player; if (!p.alive) return null; return s ? { p: V(s.p.x, s.y + 1.5, s.p.z), v: V(s.fx * s.v, 0, s.fz * s.v) } : { p: V(p.pos.x, p.pos.y + .6, p.pos.z), v: null } }, want: t => { const p = S.player.pos; for (let i = 0; i < 8; i++) { const x = clamp(p.x + R.r(-75, 75), -170, 160), z = clamp(Math.min(t.p.z + R.r(4, 40), p.z - R.r(70, 130)), -120, -8); if (height(x, z) > -.5 && Math.abs(height(x, z) - height(x + 3, z + 3)) < 1.6) return V(x, 0, z) } return V(t.p.x, 0, clamp(t.p.z + 12, -120, -8)) } })
  }
  tick(dt) {
    const t = this.t, c = this.c; if (!t.alive) { t.tick(dt, null); return } const f = a1.set(-Math.sin(c.yaw), 0, -Math.cos(c.yaw)); if (this.st !== 'off') this.at = c.pos.clone(); this.loop?.at(t.p, .8 + Math.abs(t.v) / 14, dt);
    if (this.st === 'sea' || this.st === 'off') {
      if (!c.alive) { t.p.set(c.pos.x, 0, c.pos.z); t.hp = 0; t.destroy(c.pos.clone(), S.player.alive ? { mine: false } : null); return } if (this.st === 'sea' && c.st === 'down' && c.t > 1.7) this.st = 'off'; if (this.st === 'off') this.u += dt * (this.u < 4 ? 2.6 : 4.4); const u = this.u, A = this.at, x = A.x + f.x * (u - 1), z = A.z + f.z * (u - 1), g = height(x, z), dk = c.pos.y + 1.95, r = clamp((u - 11) / 9, 0, 1), y = u < 11 ? dk : lerp(dk, g, r); t.p.x = x; t.p.z = z; t.y = Math.max(y, g); t.yaw = c.yaw; t.v = this.st === 'off' ? 3 : 0; t.P = u > 9.5 && u < 21 ? -.17 * Math.sin(clamp((u - 9.5) / 11.5, 0, 1) * Math.PI) : 0; t.Q = 0; t.tl += dt * t.v; t.tr += dt * t.v; t.place(); t.show(dt); if (u > 27) { this.st = 'go'; this.d.err(150) } return
    } this.d.tick(dt)
  }
}
void M;
