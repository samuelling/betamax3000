// A place where you work with your hands: you step up to it, look down at what you are doing, and what moved your head now moves your hand. Click does the obvious thing with whatever is
// under it, or whatever is in it. Walk backwards and you are on your feet again. Everything here is in the bench's own frame: x to the right, y up from the top of it, z toward you.
import * as T from 'three'; import { inp } from '../input.js'; import { S } from '../state.js'; import * as AU from '../audio.js'; import { clamp, lerp } from '../util.js'; import { hold, ease } from './hands.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), $ = q => document.querySelector(q), _q = new T.Quaternion(), _e = new T.Euler(), _r = V(), _o = V(), ex = k => 1 - Math.exp(-k);
export class Bench {
  /** o: at (world), yaw (0 faces -Z), eye, look, fov, area [x0, x1, z0, z1], y (how high the free hand floats), plane (how high the pointer moves; with `rel` it pushes instead of pointing), lamp { at, to, cos, far, col } */
  constructor(home, hands, o) { Object.assign(this, { home, hands, o, items: [], cur: V(0, 0, .10), vis: V(0, 0, .10), sp: V(), on: false, u: 0, co: null, bg: [], label: '', back: 0, t: 0 }); this.g = new T.Group(); this.g.position.copy(o.at); this.g.rotation.y = o.yaw; this.g.userData.moves = 1; home.scene.add(this.g); this.g.updateMatrixWorld(true) }
  world(p, out = V()) { return out.copy(p).applyMatrix4(this.g.matrixWorld) } sound(n, p, v = 0, rate = 1) { AU.play3(n, p ? this.world(p) : this.g.position, v, rate, 40, 1.6) }
  enter() {
    const c = S.cam; this.on = true; this.want = false; this.u = 0; this.back = 0; this.t = 0; this.c0 = { p: c.position.clone(), q: c.quaternion.clone(), f: c.fov }; const h = this.hands; if (h.g !== this.g) { for (const a of [h.L, h.R]) for (const m of a.meshes) this.g.add(m); h.g = this.g } h.off = false; h.floor = this.o.floor ?? .035; h.eye = V(...this.o.eye); h.lean?.set(0, 0, 0); for (const a of [h.L, h.R]) { a.sh.set(-a.m * .19, this.o.eye[1] - .24, this.o.eye[2] + .06); a.S.length = 25; a.w.set(-a.m * .30, this.o.eye[1] - .62, this.o.eye[2] + .16); a.b = 1 }
    this.cur.set(.05, 0, .12); this.vis.copy(this.cur); h.R.to(() => this.free(), .5, 0); h.L.to(() => this.idle(), .6, 0); const l = this.o.lamp; if (l) S.hud.pipe.desk(this.g, this.world(V(...l.at)), this.world(V(...l.to)), l.cos, l.far, l.col); inp.desk = true; $('#ui').classList.add('wk'); $('#ui').classList.toggle('au', !!this.auto); this.started?.();
  }
  /** the picture is yours again in a moment; true when you are on your feet */
  leave() { this.on = false; inp.desk = false; $('#ui').classList.remove('wk'); this.hands.L.away(.3); this.hands.R.away(.3); this.co = null; this.ended?.() }
  /** the right hand with nothing to do goes where you point */
  free() { const c = this.vis, y = (this.o.y ?? .075) + (this.near ? -.012 : 0); return hold.flat(-1, V(c.x + .012, y, c.z + .012), V(.16 - c.x * .55, 0, -1), 'open', .34) }
  idle() { return hold.flat(1, V(-.36, .016, .235), V(.42, 0, -1), 'flat', .02) }
  // ---- things that take a while: a routine is a generator; what it yields is handed the time that has passed
  *step(d, f, e = true) { let t = 0; while (t < d) { t += yield; const u = Math.min(1, t / d); f?.(e ? ease(u) : u, t) } } *wait(d) { yield* this.step(d) }
  go(g) { this.co = g; this.co.next() } also(g) { g.next(); this.bg.push(g) }
  /** both hands to where they belong */
  *reach(l, r, d = .3) { if (l) this.hands.L.to(l, d); if (r) this.hands.R.to(r, d); yield* this.wait(d + .02) }
  /** where on the bench a spot of the picture is (x, y from -1 to 1) */
  under(x, y, h = .02) { const c = S.cam; _r.set(x, -y, .5).unproject(c).sub(c.position).normalize(); const m = this.g.matrixWorld.clone().invert(), o = _o.copy(c.position).applyMatrix4(m), d = _r.transformDirection(m); const t = (h - o.y) / (d.y || -1e-6); return t > 0 ? V(o.x + d.x * t, h, o.z + d.z * t) : null }
  tick(dt) {
    if (!this.on) { this.bg = this.bg.filter(g => !g.next(dt).done); this.show?.(dt); return }
    const c = S.cam, o = this.o, a = o.area; this.t += dt; this.u = Math.min(1, this.u + dt / .85); let act = false, press = false;
    if (this.on) {
      const P = inp.pt, k = .00118 * S.set.sens; act = inp.hit('fire') || inp.hit('jump') || this.home.tp; press = inp.fire || inp.hop || !!this.home.hold_;
      if (P?.down || P?.up) { const w = this.under(P.x, P.y, o.plane); if (w) { if (this.rel) { if (P.hit) act = true; else this.cur.add(w).sub(this.lw); this.lw = w.clone() } else if (P.hit) { this.cur.copy(w); this.vis.copy(w); act = true } else this.cur.copy(w) } press = P.down; P.hit = false; P.up = false } else if (!inp.touch) { if (inp.nolock && !inp.locked && !inp.pad) { const w = this.under(inp.px, inp.py, o.plane); if (w && this.rel) { if (this.lm) this.cur.add(w).sub(this.lm); this.lm = w.clone() } else if (w) this.cur.copy(w) } else { this.cur.x += inp.dx * k; this.cur.z += inp.dy * k * 1.15 } if (inp.pad) { this.cur.x += (inp.lx + inp.mx) * dt * .62; this.cur.z += (inp.ly - inp.mz) * dt * .55 } }
      this.cur.x = clamp(this.cur.x, a[0], a[1]); this.cur.z = clamp(this.cur.z, a[2], a[3]); this.sp.copy(this.vis); this.vis.lerp(this.cur, ex(dt * 26)); this.sp.sub(this.vis).multiplyScalar(-1 / Math.max(dt, .001));
      const leave = inp.hit('use') || inp.hit('crouch') || this.home.away; this.home.away = false; this.back = !inp.pad && inp.mz < -.5 ? this.back + dt : 0; if (this.t > .5 && (leave || this.back > .22)) this.want = !this.auto; if (this.want && !this.co) { this.leave(); return }
    }
    // what is under the hand
    let best = null, bd = 1e9; if (this.on && !this.co) for (const i of this.items) { const w = i.say(); if (!w) continue; const p = i.p(), d = Math.hypot(p.x - this.vis.x, p.z - this.vis.z) - (i.r ?? .05); if (d < .035 && d < bd) { bd = d; best = i; best.w = w } } this.near = best; const L = this.co ? '' : best ? best.w : this.hint?.() || ''; if (L !== this.label) { this.label = L; const e = $('#hm-p'); if (L) e.innerHTML = `${best ? `<b>${inp.touch ? 'TAP' : inp.pad ? 'A' : 'CLICK'}</b> ` : ''}${L}`; e.classList.toggle('on', !!L) }
    if (this.co) { if (this.co.next(dt).done) this.co = null } else if (act && best) best.act(); else if (act) this.click?.(); this.press = press; this.work?.(dt, press); this.bg = this.bg.filter(g => !g.next(dt).done);
    this.hands.tick(dt); this.show?.(dt);
    const e = ease(this.u), v = this.vis, ey = V(...o.eye), lk = V(...o.look); ey.x += v.x * .10; lk.x += v.x * .24; lk.z += (v.z - .05) * .12; if (this.lean) { ey.add(this.lean.e); lk.add(this.lean.l) } const bl = this.hands.lean; if (bl) { ey.addScaledVector(bl, .85); lk.addScaledVector(bl, .30) } const w = clamp(1.5 / c.aspect, 1, 1.5), P = this.world(ey), M = new T.Matrix4().lookAt(P, this.world(lk), T.Object3D.DEFAULT_UP); _q.setFromRotationMatrix(M); if (this.on) { c.position.lerpVectors(this.c0.p, P, e); c.quaternion.copy(this.c0.q).slerp(_q, e); c.fov = lerp(this.c0.f, Math.min(80, o.fov * w), e); c.updateProjectionMatrix(); c.updateMatrixWorld() }
  }
}
