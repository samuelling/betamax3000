// Nobody falls to his death in a chapter. A few steps above the ground the picture stops, and he goes back up the way he came down, at three times the speed, until he stands again where he stood. It is the one thing only this tape can do with somebody who has stepped off a roof.
import { S } from './state.js'; import { W, floorAt } from './world.js'; import * as AU from './audio.js'; import * as IN from './input.js'; import { clamp, lerp, angd } from './util.js';
/** how deep it has to be: less than that, and he lands on his feet and it hurts */ const DEEP = 11, HOLD = .42;
export class FallUp {
  constructor() { this.l = []; this.g = []; this.on = null; this.n = 0 }
  /** before the player's own step. True while he is on his way back up: then nothing else happens to him */
  tick(rw, dt) {
    const p = S.player, q = p.pos, c = this.on;
    if (c) {
      c.t += dt; p.inv = S.clock + .8; p.vel.set(0, 0, 0); p.spd = 0; IN.drop(['fire', 'nade', 'melee', 'use', 'jump', 'crouch', 'prone', 'charge']); const fx = S.pipe.fx;
      if (c.t < HOLD) { q.set(...c.l[c.l.length - 1]); fx.tear = Math.max(fx.tear || 0, .5 - c.t); return true }
      if (!c.go) { c.go = true; AU.play('tape_go', -3, 1.25); c.w = AU.loop2?.('wind_loop', -60, true); rw.osd.pop(rw.L.fallen || 'NOBODY FALLS TODAY', true, true) }
      const u = clamp((c.t - HOLD) / c.T, 0, 1), k = (1 - u * u * (3 - 2 * u)) * (c.l.length - 1), i = Math.floor(k), f = k - i, a = c.l[i], b = c.l[Math.min(i + 1, c.l.length - 1)], v = Math.sin(Math.PI * u); q.set(lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f)); p.yaw += angd(p.yaw, c.yaw) * clamp(dt * 2, 0, 1); fx.tear = Math.max(fx.tear || 0, .10 + .22 * v * Math.abs(Math.sin(S.clock * 31))); c.w?.vol?.(lerp(-26, 3, v));
      if (u >= 1) { c.w?.vol?.(-60); c.w?.stop?.(); AU.play('tape_stop', -6, 1.15); q.set(...c.at); p.gnd = true; this.on = null; this.l.length = 0; rw.osd.state('◀◀ REW') } else p.gnd = true; return true
    }
    if (p.gnd || p.clb || p.mnt || p.vlt || rw.imm) { this.l.length = 0; if (p.gnd && !p.mnt && !rw.imm && S.clock - (this.gT || 0) > .14) { this.gT = S.clock; this.g.push([q.x, q.y, q.z]); if (this.g.length > 9) this.g.shift() } return false }
    this.l.push([q.x, q.y, q.z]); const g = this.g[this.g.length - 1]; if (!g || g[1] - q.y < DEEP - 3 || p.vel.y > -10) return false; const y = Math.max(floorAt(q.x, q.z, q.y + .3), W.sea ? W.sea(q.x, q.z) : -1e9); if (g[1] - y < DEEP || q.y - y > 1.6 - p.vel.y * Math.max(dt, 1 / 60) * 2) return false;
    /* not to the very edge he went over, but a step before it */ const l = this.l.slice(), at = this.g[Math.max(0, this.g.length - 5)], far = Math.hypot(at[0] - g[0], at[2] - g[2]) > 3 ? g : at, m = 9; for (let i = 0; i < m; i++) l.unshift([lerp(g[0], far[0], (i + 1) / m), lerp(g[1], far[1], (i + 1) / m), lerp(g[2], far[2], (i + 1) / m)]); this.n++; this.on = { t: 0, l, at: far, yaw: p.yaw, T: clamp(l.length / 60 / 2.6, .9, 2) }; AU.play('tape_stop', -1); AU.play('static', -12, .9); rw.osd.state('❚❚'); rw.calm?.(); return true
  }
}
