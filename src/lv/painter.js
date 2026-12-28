// The man on the ladder. Whoever comes past the east end of the town hall after the wave finds his shadow on the bricks, one arm out to a window frame, and nobody who throws it.
// He himself is there only in the last seconds of the tape, before the flash: painting, with his back to it.
import * as T from 'three'; import { S, CAPE } from '../state.js'; import * as C from '../crowd.js'; import * as RG from '../rungs.js'; import { cast } from '../gl.js'; import { pbr } from '../assets.js'; import { height } from '../terrain.js'; import { sstep } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), q1 = new T.Quaternion(), M1 = new T.Matrix4(), M2 = new T.Matrix4(), a1 = V(), a2 = V();
export class Painter {
  /** (x, z): where the ladder touches the wall, which looks east; up: how high that is above the ground; till: when he has gone; blow: when the wave takes the ladder */
  constructor(scene, x, z, up, till, blow) {
    const y = height(x + 1.4, z) - .02; Object.assign(this, { x, y, z, till, blow, st: -1 }); this.w = RG.leaning(scene, x, z, y, y + up, Math.PI / 2, { over: .5, lean: .26, dead: () => true }); const g = this.g = this.w.mesh, e = .26, at = h => (up - h) * e + .03; g.updateMatrix(); this.m = g.matrix.clone(); g.matrixAutoUpdate = false;
    // the pail, on a hook over a rung
    const K = 9, h = K * .30 + 1.02, tin = pbr({ c: [.34, .34, .33], r: .42, spec: .8, surf: 's.alb*=.7+.5*fb3(vO*30.); s.alb=mix(s.alb,vec3(.74,.73,.68),smoothstep(.50,.56,fb3(vO*vec3(26.,5.,26.))));' }), wh = pbr({ c: [.78, .77, .72], r: .30 }), pail = new T.Group(); { const o = new T.Mesh(new T.CylinderGeometry(.090, .078, .19, 24, 1, true), tin), b = new T.Mesh(new T.CircleGeometry(.083, 24), wh), f = new T.Mesh(new T.CircleGeometry(.078, 24), tin), r = new T.Mesh(new T.TorusGeometry(.098, .0022, 6, 20, Math.PI), tin); o.material.side = T.DoubleSide; b.rotation.x = -Math.PI / 2; b.position.y = .055; f.rotation.x = Math.PI / 2; f.position.y = -.095; r.position.y = .092; pail.add(o, b, f, r) } pail.position.set(-.33, h - .22, at(h) + .06); g.add(pail);
    // and his brush
    const b = this.brush = new T.Group(), wood = pbr({ c: [.36, .17, .06], r: .5 }); { const s = new T.Mesh(new T.CylinderGeometry(.008, .011, .16, 10), wood), f = new T.Mesh(new T.BoxGeometry(.062, .035, .018), tin), h2 = new T.Mesh(new T.BoxGeometry(.060, .055, .014), wh); s.position.y = -.02; f.position.y = .075; h2.position.y = .118; b.add(s, f, h2) } b.visible = false; scene.add(b); for (const o of [pail, b]) o.traverse(m => { if (m.isMesh) cast(m, 1) });
    this.feet = V(x + at(K * .30) + .155, y + K * .30 + .015, z); this.at(0);
  }
  /** the ladder at second t: it stands until the wave comes, and lies along the wall afterwards */
  at(t) { const u = t - this.blow, k = u <= 0 ? 0 : Math.min(1, u / 1.05); if (k === this.st) return; this.st = k; const a = 1.545 * k * k * (1.6 - .6 * k); M1.makeRotationFromQuaternion(q1.setFromAxisAngle(a1.set(1, 0, 0), a)).setPosition(this.x + .35 * sstep(.4, 1, k), this.y + .05 * k, this.z); M2.makeTranslation(-this.x, -this.y, -this.z); this.g.matrix.copy(M1).multiply(M2).multiply(this.m); this.g.updateMatrixWorld(true) }
  join(rw) { this.rw = rw; const b = this.b = new C.Body(CAPE); Object.assign(b, { pack: false, nvg: false, nogun: true, gun: false, bare: true, scale: 1, shade: .93 }); b.pos = this.feet.clone(); b.yaw = Math.PI / 2; b.live = true; b.play('paint', 0); b.step(.1); rw.extras.push(this) }
  /** K: whoever is drawn, but takes no part in it */
  tick(dt, K) { const on = this.brush.visible = this.rw.tau < this.till; if (!on) return; const b = this.b; b.step(dt); K.push({ b }); C.joint(b, 'hdR', a1); C.joint(b, 'faR', a2); a2.subVectors(a1, a2).normalize(); this.brush.position.copy(a1).addScaledVector(a2, .10); this.brush.quaternion.setFromUnitVectors(V(0, 1, 0), a2) }
}
