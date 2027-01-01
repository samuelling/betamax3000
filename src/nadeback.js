// A grenade that has gone off comes back out of its own blast. For a moment it lies there whole, then it rolls, lifts off and flies home into the hand that threw it. In that moment it is anybody's: whoever gets there first puts it in his pocket.
// So a blast that is coming back is not only something to keep away from. You wait for the flash, run in, and take it.
import * as T from 'three'; import { S } from './state.js'; import { uncast } from './gl.js'; import * as AU from './audio.js'; import * as FX from './fx.js'; import { clamp, lerp, sstep, R } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), NEAR = 2.15, MOST = 4, AMB = '#ffcf5e';
export class Back {
  constructor(rw) {
    this.rw = rw; this.tk = new Map(); this.fly = []; this.c = -1; this.k = 1; this.sp = {}; this.of = new Map(); const D = rw.D, b = rw.bl, O = rw.M.obj || [], q = j => D['obj.' + j];
    this.l = O.map(([k, t0, at, n], i) => {
      if (k === 'drone') return null; const e = at + n - 1, tb = t0 + (n - 1) / 15, X = q(0)[e], Y = q(1)[e], Z = q(2)[e]; let r = e; while (r > at && Math.hypot(q(0)[r - 1] - X, q(2)[r - 1] - Z) < .45) r--;
      if (b.t) for (let j = 0; j < b.t.length; j++) if (Math.abs(b.t[j] - tb) < .3 && Math.hypot(b.x[j] - X, b.z[j] - Z) < 2.6) this.of.set(j, i);
      return { i, t0, tb, tr: t0 + (r - at) / 15, x: X, y: Y, z: Z, sx: q(0)[at], sy: q(1)[at], sz: q(2)[at], own: -1 };
    });
  }
  /** is it gone from the tape? */ has(i) { return this.tk.has(i) }
  /** whoever goes back to before he took it finds it there again */ undo(t) { for (const [i, u] of this.tk) if (u < t + .05) this.tk.delete(i) }
  /** whose hand it flies home to: yours, if it was you who threw it */
  mine(o) { const r = this.rw, m = r.me; if (!m) return false; if (o.own !== m.i) { o.own = m.i; const t = o.t0 + .05; o.me = false; if (t > m.s0 && t < m.s0 + m.n / 10) { const D = r.D, k = m.o + clamp(Math.round((t - m.s0) * 10), 0, m.n - 1); o.me = Math.hypot(D['m.x'][k] / 100 - o.sx, D['m.z'][k] / 100 - o.sz) < 1.1 } } return o.me }
  tick(dt) {
    const r = this.rw, p = S.player, t = r.tau, c = S.cam; this.c = -1; this.see = null; this.k = 1;
    for (let i = this.fly.length - 1; i >= 0; i--) { const f = this.fly[i]; f.t += dt / .2; c.getWorldDirection(a1); a2.set(a1.z, 0, -a1.x).normalize(); const k = sstep(0, 1, f.t); f.g.position.set(lerp(f.a.x, c.position.x + a1.x * .42 + a2.x * .24, k), lerp(f.a.y, c.position.y + a1.y * .42 - .30, k) + Math.sin(k * Math.PI) * .10, lerp(f.a.z, c.position.z + a1.z * .42 + a2.z * .24, k)); f.g.rotation.x += dt * 9; if (f.t >= 1) { S.scene.remove(f.g); f.g.traverse(o => { if (o.isMesh) uncast(o) }); this.fly.splice(i, 1) } }
    if (r.st !== 'run' || !p.alive || p.clb) return; c.getWorldDirection(a1); const h = Math.hypot(a1.x, a1.z) || 1; let best = NEAR;
    for (const o of this.l) {
      if (!o || t <= o.t0 || t >= o.tb || this.tk.has(o.i)) continue; const g = r.things[o.i]; if (!g) continue; const G = g.position, dx = G.x - p.pos.x, dz = G.z - p.pos.z, d = Math.hypot(dx, dz), dy = G.y - p.pos.y;
      /* your own comes back to your own hand */ if (t < o.t0 + .30 && d < 2.6 && Math.abs(dy - 1.3) < 1.3 && this.mine(o)) { this.take(o.i, true); continue }
      if (d < 15 && Math.abs(dy) < 3 && (!this.see || d < this.see.d)) this.see = { o, d, g, rest: t > o.tr - .05 }; if (d > best || dy > 1.9 || dy < -1.6 || t < o.t0 + .22) continue; if (d > 1.15 && (dx * a1.x + dz * a1.z) / (d * h) < .30) continue; best = d; this.c = o.i;
    }
    /* it is only there for a breath, so the tape holds its own: as long as it lies still, and he is near enough to get to it */ { const s = this.see, o = s?.o, on = !!s && s.rest && s.d < 7.5 && p.nades < MOST && !p.mnt && (this.sp[o.i] || 0) < 3.2 && !(r.goal.hold && r.live.some(l => l.alive && l.los)); if (on) this.sp[o.i] = (this.sp[o.i] || 0) + dt; this.k = on ? .28 : s && s.d < 3 && p.nades < MOST && t > o.t0 + .5 ? .5 : 1 }
    if (this.see && this.see.rest && this.see.d < 9 && !p.mnt) r.tell('nback', 'A grenade, out of its own blast again. <em>Take it</em> before it flies home.', 4.5);
    /* on a phone one has no finger free for it: walking over it is enough */ if (this.c >= 0 && S.touch && best < 1.5 && p.nades < MOST && !p.mnt) this.take(this.c);
  }
  offer() { return this.c >= 0 && S.player.nades < MOST && !S.player.mnt ? ['Take the grenade back', () => this.take(this.c)] : null }
  take(i, own) {
    const r = this.rw, p = S.player, g = r.things[i]; if (!g || this.tk.has(i)) return; this.tk.set(i, r.tau); r.things[i] = null; this.c = -1; this.fly.push({ g, a: g.position.clone(), t: 0 }); p.nades = Math.min(MOST, p.nades + 1); r.stats.nades = (r.stats.nades || 0) + 1; r.slow = Math.min(1, r.slow + .16); r.bump(4);
    AU.play('catch', -4, .74); AU.play('pickup', -7, R.r(1.05, 1.15)); r.osd.pop(own ? 'YOUR OWN GRENADE, HOME AGAIN' : 'GRENADE TAKEN BACK', true); p.kz.v -= .8; p.kr.v += .5; FX.trauma.v = Math.max(FX.trauma.v, .10);
  }
  /** a small grenade: in the middle of the ring as long as it is still a blast, and over the thing itself once it lies there */
  icon(x, a, b, s, col, al) { x.save(); x.translate(a, b); x.scale(s, s); x.globalAlpha = al; x.lineJoin = x.lineCap = 'round'; const body = () => { x.beginPath(); x.ellipse(0, 2.6, 5.6, 6.6, 0, 0, Math.PI * 2); x.moveTo(-2.4, -4.2); x.lineTo(-2.4, -6.8); x.lineTo(2.6, -6.8); x.lineTo(2.6, -4.2); x.moveTo(2.4, -7.4); x.quadraticCurveTo(7.2, -7.0, 7.4, -.6) }; x.strokeStyle = 'rgba(0,0,0,.5)'; x.lineWidth = 4.6; body(); x.stroke(); x.strokeStyle = col; x.lineWidth = 1.9; body(); x.stroke(); x.restore() }
  draw(x, W, H, k, proj) {
    const r = this.rw, p = S.player; for (const b of r.warn) if (b.nade) { a2.set(b.x, b.y + .35, b.z); const q = proj(a2, W, H); if (!q.back) this.icon(x, q.x, q.y, 1.25 * k, 'rgba(255,214,190,1)', .25 + .5 * clamp(b.k, 0, 1)) }
    const s = this.see; if (s && p.nades < MOST) { a2.copy(s.g.position); a2.y += .42; const q = proj(a2, W, H); if (!q.back && !q.out) { const z = (1.25 + .12 * Math.sin(S.clock * 9)) * k; this.icon(x, q.x, q.y, z, AMB, sstep(15, 10, s.d)) } }
  }
}
