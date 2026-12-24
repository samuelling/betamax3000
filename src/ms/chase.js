// Behind the round. For the shot that matters the picture leaves the rifle with it, goes the whole way, and is there when it arrives.
import * as T from 'three'; import { S } from '../state.js'; import * as FX from '../fx.js'; import * as AU from '../audio.js'; import { pbr } from '../assets.js'; import { ray, hit } from '../world.js'; import { clamp, lerp, move, sstep, R, TAU } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), a = V(), b = V(), c = V(), m4 = new T.Matrix4(), q = new T.Quaternion(); let slug = null;
/** the bullet itself, three times as large as it is, or nobody would see it */
function body() { if (slug) return slug; const P = [[0, -.5], [.36, -.5], [.44, -.44], [.5, -.30], [.5, .02], [.47, .14], [.40, .26], [.29, .37], [.16, .46], [.05, .5], [0, .505]].map(([r, y]) => new T.Vector2(r * .0258, y * .128)), g = new T.LatheGeometry(P, 22); g.rotateX(-Math.PI / 2); const m = new T.Mesh(g, pbr({ c: [.86, .44, .20], r: .24, m: 1, spec: 1, still: 1 })); m.frustumCulled = false; m.visible = false; S.scene.add(m); return slug = m }
export const ready = body;
export class Chase {
  /** ms: the mission. r: the round (shots.js). f: what foresee() said of it. done(hit): afterwards */
  constructor(ms, r, f, done, o = {}) {
    Object.assign(this, { ms, r, f, done, o, t: 0, st: 'fly', roll: 0 }); this.c0 = { p: S.cam.position.clone(), q: S.cam.quaternion.clone(), f: S.cam.fov }; this.T = clamp(f.t * 6, 1.5, 3.1); this.b = body(); this.b.visible = true; this.pos = r.p.clone(); this.d = r.v.clone().normalize(); S.scope = null; S.pipe.fx.scope = null; S.hud.prompt(''); AU.muffle(620); AU.play('whoosh', -3, .55); AU.play('heart', -4); ms.cine = dt => this.tick(dt); S.ts = f.t / this.T * .4;
    // where the picture waits for it: beside whom it is meant for, on the side with room
    const d = f.p.clone().sub(r.o).setY(0).normalize(), s = V(-d.z, 0, d.x); this.side = 1; let best = -1; const g0 = f.m ? f.m.pos.y : f.p.y - 1; for (const k of [1, -1]) for (const [e, g] of [[2.6, 2.6], [1.8, 2.2], [1.2, 1.3]]) { const p = f.p.clone().addScaledVector(d, -e).addScaledVector(s, k * g); p.y = Math.max(p.y + .34, g0 + 1.75); a.copy(p).sub(f.p); const l = a.length(); a.normalize(); const w = ray(b.copy(f.p).addScaledVector(a, .5), a, l) ? hit.t : l; if (w > best + .2) { best = w; this.side = k; this.w = w > l - .1 ? p : f.p.clone().addScaledVector(a, Math.max(.7, w - .25)) } } this.rt = s.multiplyScalar(this.side);
  }
  look(p, at, k = 1) { m4.lookAt(p, at, UP); q.setFromRotationMatrix(m4); S.cam.quaternion.slerp(q, k) }
  tick(dt) {
    S.scope = null; S.pipe.fx.scope = null; const cam = S.cam, r = this.r, f = this.f, real = dt / Math.max(1e-3, S.ts); this.t += real; S.player.rock(dt); if (this.st === 'fly') {
      this.pos.copy(r.p); if (r.v.lengthSq() > 1) this.d.copy(r.v).normalize(); const u = clamp(r.p.distanceTo(r.o) / Math.max(1, f.L), 0, 1), e = sstep(0, .10, u), k = sstep(.84, .97, u), wide = sstep(0, .30, u); S.ts = f.t / this.T * (.34 + 1.05 * Math.sin(Math.PI * Math.min(1, u * 1.02)) ** .8);
      a.copy(this.pos).addScaledVector(this.d, -lerp(.34, 1.05, wide)).addScaledVector(this.rt, lerp(.10, .26, wide)); a.y += lerp(.05, .15, wide); a.lerp(this.w, k); if (u < .06) { cam.position.lerpVectors(this.c0.p, a, sstep(0, .06, u)) } else cam.position.copy(a); b.copy(this.pos).addScaledVector(this.d, lerp(1.2, 5, wide)); b.lerp(f.p, k); cam.quaternion.copy(this.c0.q); this.look(cam.position, b, e); cam.fov = lerp(lerp(this.c0.f, 46, sstep(0, .12, u)), 40, k); this.roll += real * 26; m4.lookAt(this.pos, c.copy(this.pos).add(this.d), UP); this.b.quaternion.setFromRotationMatrix(m4).multiply(q.setFromAxisAngle(c.set(0, 0, 1), this.roll)); this.b.position.copy(this.pos); this.b.visible = u < .985 && !r.over;
      if (R() < real * 60 && u > .03) FX.puff('puff', this.pos.x, this.pos.y, this.pos.z, { life: .16, size: [.012, .10], col: [.9, .92, .95], alpha: .10, drag: 3, rot: R() * TAU, f0: 10, f1: 40 });
      if (r.over || r.men > 0 || this.t > this.T * 1.9 + 1) { this.st = 'hit'; this.t = 0; this.ok = r.men > 0; this.b.visible = false; AU.muffle(20000); this.p1 = cam.position.clone(); this.q1 = cam.quaternion.clone(); S.pipe.fx.tear = Math.max(S.pipe.fx.tear || 0, .12) }
    } else {
      const H = this.o.hold ?? 1.5; S.ts = this.t < .75 ? .16 : lerp(.16, .8, sstep(.75, H, this.t)); S.pipe.fx.tear = move(S.pipe.fx.tear || 0, 0, real * 1.2); a.copy(this.p1).addScaledVector(this.rt, .35 * this.t); cam.position.copy(a); const m = f.m; if (m) { b.copy(m.alive ? m.chest(b) : f.p); cam.quaternion.copy(this.q1); this.look(cam.position, b.lerp(f.p, .5), sstep(0, .9, this.t) * .8) } if (this.t >= H) { this.end(); return }
    } cam.updateProjectionMatrix(); cam.updateMatrixWorld()
  }
  end() { S.ts = 1; this.b.visible = false; S.pipe.fx.tear = 0; this.ms.cine = null; const c = S.cam; c.position.copy(this.c0.p); c.quaternion.copy(this.c0.q); c.fov = this.c0.f; c.updateProjectionMatrix(); c.updateMatrixWorld(); this.done?.(this.ok) }
}
