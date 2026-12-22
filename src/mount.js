// The fifty: on its post in the nests, in the upstairs window, in the helicopter's door. Anyone can man it, it stops most things, and it runs hot.
import * as T from 'three'; import { S, TEXAS } from './state.js'; import { cast, uncast } from './gl.js'; import { prims } from './assets.js'; import { W, ray, hit } from './world.js'; import * as FX from './fx.js'; import * as M from './men.js'; import { play, play3, playD } from './audio.js'; import { clamp, lerp, move, R, rad, angd, TAU } from './util.js'; import { mine } from './score.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z); export const mounts = []; export const EYE = { hip: [.212, .98], ads: [.1045, .62] }, POST = 1.17;
const _a = V(), _b = V(), _c = V();
export class Mount {
  /** x, y, z: where its feet stand. yaw: which way it points at rest. lim, up, dn: how far it turns, in degrees */
  constructor(scene, x, y, z, yaw, o = {}) {
    this.scene = scene; this.pivot = V(x, y + POST, z); this.y0 = y; this.fy = y; this.base = yaw; this.yaw = 0; this.pitch = 0; this.lim = rad(o.lim ?? 50); this.up = rad(o.up ?? 13); this.dn = rad(o.dn ?? 22); this.o = o; this.heat = 0; this.lock = 0; this.belt = 0; this.cool = 0; this.man = null; this.who = null; this.roll = 0; this.burst = 0; this.tb = 0; this.smk = 0; this.st = 0;
    this.g = new T.Group(); this.yg = new T.Group(); this.top = new T.Group(); this.g.add(this.yg); this.yg.add(this.top); for (const p of prims('fifty', 1)) { if (p.part === 'rnd' || (p.part === 'foot' && o.nofoot)) continue; const m = new T.Mesh(p.geo, p.mat); (p.part === 'foot' ? this.g : p.part === 'yoke' ? this.yg : this.top).add(m); if (/main|foot|can/.test(p.part)) cast(m, 1) } this.g.position.copy(this.pivot); this.g.rotation.y = yaw; scene.add(this.g); mounts.push(this);
  }
  remove() { this.scene.remove(this.g); this.g.traverse(o => { if (o.isMesh) uncast(o) }); const i = mounts.indexOf(this); if (i >= 0) mounts.splice(i, 1); if (this.man) { this.man.mnt = null; this.man.b.nogun = false; this.man = null } }
  /** direction the barrel points */
  dir(o = V()) { const y = this.base + this.yaw, c = Math.cos(this.pitch); return o.set(-Math.sin(y) * c, Math.sin(this.pitch), -Math.cos(y) * c) }
  /** where the gunner stands */
  stand(o = V(), d = .98) { const y = this.base + this.yaw; return o.set(this.pivot.x + Math.sin(y) * d, this.fy, this.pivot.z + Math.cos(y) * d) }
  assign(man) { this.man = man; man.mnt = this; man.b.nogun = true; man.moving = false; man.crouch = false }
  free() { if (this.man) { const m = this.man; m.mnt = null; m.b.nogun = false; this.man = null; m.home.copy(m.pos) } }
  /** one round. Returns false when there is nothing to fire */
  shot(from, d, by, how, dmg = 200, vdmg = 8) {
    const wall = ray(from, d, 1100), wt = wall ? hit.t : 1100, wn = hit.n.clone(), ws = hit.surf, wr = hit.ref; let best = wt, man = null, hs = false; for (const s of M.teams[TEXAS]) { const r = S.player.test(from, d, s, best, by === S.player ? .17 : .10); if (r) { best = r[0]; man = s; hs = r[1] } } const dr = S.battle.drones?.test(from, d, best), end = from.clone().addScaledVector(d, dr ? dr.t : best);
    if (dr) { dr.o.damage(99, by, how); return end } if (man) { man.shove = 5; man.damage(dmg, from, by === S.player ? mine(how) : by, false); FX.impact(end, d.clone().negate(), 'flesh'); FX.impact(end.clone().addScaledVector(d, .6), V(0, 1, 0), 'sand'); if (by === S.player) { S.battle.stats.hits++; if (man.alive) S.hud.marker(false) } } else if (wall) { if (wr?.damage) { wr.damage(vdmg, from, by === S.player ? mine(how) : by); if (by === S.player) S.hud.marker(false) } FX.impact(end, wn, ws); if (ws === 'sand') FX.puff('dirt', end.x, end.y - .05, end.z, { life: .8, size: [2.0, 2.4], col: [.45, .37, .27], alpha: .9, anchor: 0, f0: 7, f1: 55 }) } return end;
  }
  tick(dt) {
    const t = S.clock; this.heat = Math.max(0, this.heat - dt * (this.lock > 0 ? .30 : this.heat > .5 ? .16 : .22)); if (this.lock > 0) this.lock -= dt; if (this.man) this.gunner(dt, t); this.yg.rotation.y = this.yaw; this.top.rotation.x = this.pitch; this.yg.visible = this.who !== S.player; const near = S.cam.position.distanceToSquared(this.pivot) < 40000; this.g.visible = near || this.who === S.player;
    if (this.heat > .35 && near && (this.smk -= dt) <= 0) { this.smk = .14; const q = this.dir(_a).multiplyScalar(R.r(.4, 1.1)).add(this.pivot); FX.puff('puff', q.x, q.y + .05, q.z, { life: 1.5, size: [.05, .5], col: [.62, .62, .62], alpha: .16 * this.heat, vel: [0, .6, 0], drag: 1, wind: .6, rot: R() * TAU, f0: 10 }) }
  }
  gunner(dt, now) {
    const m = this.man; if (!m.alive) { this.man = null; m.b.nogun = false; this.st = 0; return } this.stand(m.pos); m.yaw = this.base + this.yaw; m.moving = false; m.crouch = false; const g = m.tgt; let wy = 0, wp = 0; if (g && g.alive && m.los) { g.chest(_a); const dx = _a.x - this.pivot.x, dz = _a.z - this.pivot.z; wy = angd(this.base, Math.atan2(-dx, -dz)); wp = Math.atan2(_a.y - this.pivot.y, Math.hypot(dx, dz)) } const ok = Math.abs(wy) < this.lim; wy = clamp(wy, -this.lim, this.lim); wp = clamp(wp, -this.dn, this.up); this.yaw += clamp(wy - this.yaw, -dt * 1.3, dt * 1.3); this.pitch += clamp(wp - this.pitch, -dt, dt);
    if (!g || !m.los || !ok || Math.abs(wy - this.yaw) > .03) { this.burst = 0; return } if (this.burst <= 0) { if (now < this.tb) return; this.burst = R.i(5, 10); this.cool = 0 } this.cool -= dt; if (this.cool > 0) return; this.cool = .11; if (--this.burst <= 0) this.tb = now + R.r(.9, 2.4);
    const d = this.pivot.distanceTo(g.pos), p = clamp(.9 - d / 260, .05, .6) * .11 * (m.mg ? 1 : .9), f = this.dir(_b), mz = _c.copy(this.pivot).addScaledVector(f, 1.2); g.chest(_a); if (R() < p) { g.shove = 4; g.damage(120, mz, m); FX.tracer(mz, _a.clone(), 0, 760, 1.6) } else { const e = V(_a.x + R.r(-1.6, 1.6), _a.y + R.r(-1.2, .6), _a.z + R.r(-1.6, 1.6)), q = e.sub(mz).normalize(); if (ray(mz, q, 600)) { e.copy(mz).addScaledVector(q, hit.t); FX.impact(e, hit.n.clone(), hit.surf); hit.ref?.damage?.(4, mz, m) } else e.copy(mz).addScaledVector(q, 500); FX.tracer(mz, e, 0, 760, 1.6); g.nearMiss?.(mz, e) } FX.muzzle(mz, f, true); playD('shot_50', mz, 1, R.r(.94, 1.04), 1000, 34);
  }
}
/** nearest gun within reach of a man standing at p */
export function nearby(p) { let b = null, m = 1.35; for (const q of mounts) { if (q.o.fixed) continue; const d = Math.hypot(p.x - q.pivot.x, p.z - q.pivot.z); if (Math.abs(p.y - q.fy) > 1.2 || q.who) continue; const e = Math.hypot(p.x - q.stand(_a).x, p.z - _a.z); if (Math.min(d, e) < m) { m = Math.min(d, e); b = q } } return b }
export function tick(dt) { for (const m of mounts) m.tick(dt) }
