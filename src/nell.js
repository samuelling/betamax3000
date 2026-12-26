// Nell Sylvia on the dune, with the camcorder at her eye, from the moment she has got over her bridge (turn.js): from then on somebody is there who films all of this. And Ray, if he got over it with her, holding her coat.
import * as T from 'three'; import { S, CAPE } from './state.js'; import * as C from './crowd.js'; import { cast, uncast } from './gl.js'; import { pbr } from './assets.js'; import { height } from './terrain.js'; import { clamp, angd, lerpA, rng } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), q1 = new T.Quaternion(), UP = V(0, 1, 0);
/** her raincoat over somebody's forearm: a sheet, folded over a bar, with the creases it has always had */
function coat() {
  const W = .33, n = 30, m = 60, P = [], N = [], U = [], I = [], r = rng(12), fold = Array.from({ length: 5 }, () => [r.r(9, 26), r.r(0, 6), r.r(.4, 1)]); const at = (u, v) => { const s = (v - .46) * 1.24, a = Math.PI * .5 * clamp(s / .10, -1, 1), h = Math.max(0, Math.abs(s) - .10), y = .062 * Math.cos(a) - h, z = (.062 + h * .05) * Math.sin(a), k = clamp(h / .4, 0, 1), w = fold.reduce((e, [f, p, g]) => e + Math.sin(u * f + p + s * 1.3) * g, 0) * .0135 * (.10 + k); return V((u - .5) * W * (1 + .16 * k) + w * .7, y, z + w * Math.sign(s || 1)) };
  for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const u = i / n, v = j / m, p = at(u, v), a = at(u + .004, v).sub(p), b = at(u, v + .004).sub(p), k = b.cross(a).normalize(); P.push(p.x, p.y, p.z); N.push(k.x, k.y, k.z); U.push(u, v) } for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; I.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2) } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I);
  const o = new T.Mesh(g, pbr({ c: [.80, .43, .022], r: .36, spec: .8, side: T.DoubleSide, surf: 's.alb*=.80+.34*fb3(vO*9.); s.rough=clamp(s.rough+.16*fb3(vO*31.),.2,1.);' })); o.frustumCulled = false; return o;
}
export class Nell {
  /** at: [x, z, which way she films]; till: when she has stopped (somebody told her to get down from there) */
  constructor(rw, [x, z, yaw], till, ray) {
    Object.assign(this, { rw, yaw, till, x, z, l: [], y: 0, said: false }); const man = (dx, dz, w, pose, s, sh) => { const b = new C.Body(CAPE), X = x + dx, Z = z + dz; Object.assign(b, { pack: false, nvg: false, nogun: true, gun: false, scale: s, shade: sh }); b.pos = V(X, height(X, Z) - .02, Z); b.yaw = b.y0 = w; b.live = true; b.play(pose, 0); b.step(.1); this.l.push(b); return b }; this.her = man(0, 0, yaw, 'film', .95, .86); const c = Math.cos(yaw), s = Math.sin(yaw); if (ray) this.ray = man(.98 * c + .42 * s, -.98 * s + .42 * c, yaw + .38, 'coat', 1.02, 1.04); this.g = new T.Group(); this.g.visible = false; S.scene.add(this.g); if (ray) { this.coat = coat(); this.g.add(this.coat); cast(this.coat, 1) }
    this.ready = import('./camcorder.js').then(({ Camcorder }) => { const o = this.cam = new T.Group(), k = new Camcorder(); k.body.position.set(0, 0, 0); k.body.removeFromParent(); o.add(k.body); o.scale.setScalar(1.12); this.g.add(o); o.traverse(m => { if (m.isMesh) { m.frustumCulled = true; cast(m, 0) } }) }).catch(() => { })
  }
  /** her eyes */ eye(o = V()) { return C.head(this.her, o) }
  /** K: whoever is drawn, but takes no part in it */
  tick(dt, K) {
    const on = this.rw.tau <= this.till + .3, p = S.player, h = this.her; this.g.visible = on; if (!on) return; const t = S.clock; for (const b of this.l) { b.step(dt); K.push({ b }) } h.yaw = h.y0 + Math.sin(t * .31) * .22 + Math.sin(t * .13 + 1) * .16;
    // he looks round when somebody comes up
    const d = p.alive ? Math.hypot(p.pos.x - h.pos.x, p.pos.z - h.pos.z) : 99; if (this.ray) { const r = this.ray, w = d < 7 ? Math.atan2(r.pos.x - p.pos.x, r.pos.z - p.pos.z) : r.y0; r.yaw = lerpA(r.yaw, r.y0 + clamp(angd(r.y0, w), -1.5, 1.5), 1 - Math.exp(-dt * 3)) } if (d < 3.2 && !this.said && this.rw.st === 'run' && !(S.clock < S.hud.radioT)) { this.said = true; S.battle.say('Nell', 'I film everything.', 2.2) }
    if (this.cam) { C.joint(h, 'head', a1); q1.setFromAxisAngle(UP, h.yaw); this.cam.position.set(.030, -.020, -.250).applyQuaternion(q1).add(a1); this.cam.quaternion.copy(q1).multiply(new T.Quaternion().setFromAxisAngle(V(1, 0, 0), -.05)) } if (this.coat) { const r = this.ray; C.joint(r, 'faL', a1); C.joint(r, 'hdL', a2); this.coat.position.lerpVectors(a1, a2, .56); this.coat.position.y -= .012; this.coat.rotation.set(0, Math.atan2(-(a2.z - a1.z), a2.x - a1.x), 0) }
  }
  gone() { for (const b of this.l) b.release(); this.l.length = 0; S.scene.remove(this.g); this.g.traverse(m => { if (m.isMesh) uncast(m) }) }
}
