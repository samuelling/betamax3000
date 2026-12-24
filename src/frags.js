// Hand grenades, theirs and yours. They bounce and roll, your picture shows where one has come to rest, and there is usually time to send it back.
import * as T from 'three'; import { S, CAPE, TEXAS } from './state.js'; import { prims } from './assets.js'; import * as FX from './fx.js'; import * as M from './men.js'; import { height } from './terrain.js'; import { W, floorAt, pushOut, ray, hit } from './world.js'; import { OPEN, FL } from './inside.js'; import { play3, playD } from './audio.js'; import { shout } from './talk.js'; import { R, clamp } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z); export const list = []; let wait = 16, tries = 0; const FRG = { how: 'frag' };
/** p, q: as it leaves the hand. v: how fast. t: what is left of the fuse. by: whose, when it is yours */
export function add(p, q, v, t, by = null) { const m = new T.Group(); for (const k of prims('frag', 1)) if (k.part === 'main') m.add(new T.Mesh(k.geo, k.mat)); m.position.copy(p); if (q) m.quaternion.copy(q); S.scene.add(m); const g = { m, p: m.position, v, t, by, w: V(R.r(8, 13), R.r(-3, 3), R.r(-3, 3)), n: 0 }; list.push(g); return g }
export function take(g) { S.scene.remove(g.m); const i = list.indexOf(g); if (i >= 0) list.splice(i, 1) }
/** the one at your feet, if it is theirs and has stopped flying */
export function near(p) { let b = null, m = 2.3; for (const g of list) { if (g.by || !g.n) continue; const d = g.p.distanceTo(p); if (d < m) { m = d; b = g } } return b }
export function tick(dt) {
  for (let i = list.length - 1; i >= 0; i--) {
    const g = list[i], p = g.p; g.t -= dt; const st = Math.max(1, Math.ceil(dt / .006)), h = dt / st; for (let k = 0; k < st; k++) {
      g.v.y -= 9.8 * h; p.addScaledVector(g.v, h); const f = floorAt(p.x, p.z, p.y - .28) + .04; if (p.y < f) { p.y = f; if (g.v.y < -1.2) { const sf = floorAt.surf === 'sand'; play3(sf ? 'step_sand' : 'bounce', p, sf ? -3 : -1, sf ? 1.3 : R.r(.92, 1.1), 45, 4); if (!g.n) land(g) } g.n++; g.v.y *= -.3; g.v.x *= .72; g.v.z *= .72 }
      const b = V(p.x, p.y - .44, p.z), x0 = b.x, z0 = b.z; pushOut(b, .05, .50); if (b.x !== x0 || b.z !== z0) { p.x = b.x; p.z = b.z; const nx = b.x - x0, nz = b.z - z0, l = Math.hypot(nx, nz) || 1, vn = (g.v.x * nx + g.v.z * nz) / l; if (vn < 0) { if (vn < -2) play3('impact_wood', p, -10, 1.4, 40, 4); g.v.x -= 1.4 * vn * nx / l; g.v.z -= 1.4 * vn * nz / l } } }
    const l = Math.min(1, g.v.length() / 9); g.m.rotateX(g.w.x * l * dt); g.m.rotateZ(g.w.z * l * dt); if (g.t <= 0) { const q = p.clone(); take(g); burst(q, g.by) } }
  theirs(dt)
}
export function burst(q, by) { FX.explosion(q, .85, { k: .66, by }); playD('explosion_small', q, 6, R.r(.95, 1.1), 700, 40); M.blast(q, by ? 7.5 : 6.4, by ? 150 : 105, by || FRG); for (const v of W.dyn.slice()) if (v.alive && v.pos.distanceTo(q) < 5) v.damage(40, q, by, 'frag'); W.jolt?.(q, 5, by ? 98 : 60, by) }
/** it lands among ours: somebody sees it, and they get small */
function land(g) { if (g.by) return; let n = null, m = 14; for (const s of M.teams[CAPE]) { const d = s.pos.distanceTo(g.p); if (d < 5) { s.crouch = true; s.duck = S.clock + 2.4 } if (d < m) { m = d; n = s } } const pd = S.player.pos.distanceTo(g.p); if (n && pd < 16) shout(CAPE, 'grenade_get_down', n.pos, 1, 40, true) }
/** a throw from a to b that clears what stands between, or null */
const e = V(), d = V(); export function arc(a, b) { for (const k of [.95, 1.2, 1.5, 1.85]) { const l = Math.hypot(b.x - a.x, b.z - a.z), T1 = Math.max(.6, l / 15) * k, v = V((b.x - a.x) / T1, (b.y - a.y) / T1 + 4.9 * T1, (b.z - a.z) / T1); if (v.length() > 21) continue; let ok = true; const o = a.clone(), n = 12; for (let i = 1; i <= n && ok; i++) { const t = T1 * i / n; e.set(a.x + v.x * t, a.y + v.y * t - 4.9 * t * t, a.z + v.z * t); d.copy(e).sub(o); const s = d.length(); if (ray(o, d.divideScalar(s), s, false) && (i < n || o.addScaledVector(d, hit.t).distanceTo(b) > .7)) ok = false; o.copy(e) } if (ok) return v } return null }
/** the ground-floor windows of the house, as holes to throw through */
const wins = H => H.wins ||= [...OPEN.front.map(q => [q, 0, -1]), ...OPEN.back.map(q => [q, 0, 1]), ...OPEN.east.map(q => [q, 1, 0]), ...OPEN.west.map(q => [q, -1, 0])].filter(([q]) => !q[4]).map(([q, nx, nz]) => ({ nx, nz, p: V(H.o.x + (nx ? nx * 5.72 : q[0]), H.o.y + FL + q[1] + q[3] * .56, H.o.z + (nz ? nz * 4.22 : q[0])) }));
/** every so often one of them who is close enough, and has a clear lob, sends one to wherever you have settled */
let was = V(), still = 0; function theirs(dt) {
  const b = S.battle, p = S.player; if (!b?.on || !p.alive || b.phase < 1 || b.phase > 6) return; if (was.distanceTo(p.pos) > 5) { was.copy(p.pos); still = 0 } still += dt; wait -= dt * (still > 7 ? 1.7 : 1); if (wait > 0) return; const s = M.teams[TEXAS].length ? R.pick(M.teams[TEXAS]) : null; if (++tries > 260) { tries = 0; wait = 4; return } if (!s || s.thr >= 0 || s.nl > S.clock || s.hop || s.mnt || (s.moving && s.mode === 2)) return; const H = W.house; let to; if (H?.inside(p.pos) && p.pos.y - H.o.y < 2.2) { const w = R.pick(wins(H)), dx = s.pos.x - w.p.x, dz = s.pos.z - w.p.z, l = Math.hypot(dx, dz); if (l < 6 || l > 27 || dx * w.nx + dz * w.nz < l * .55 || w.p.distanceTo(p.pos) > 6.5) return; to = V(w.p.x - w.nx * .3, w.p.y, w.p.z - w.nz * .3) } else { const l = s.pos.distanceTo(p.pos); if (l < 9 || l > 33) return; to = V(p.pos.x + R.r(-1.9, 1.9), p.pos.y + .05, p.pos.z + R.r(-1.9, 1.9)) }
  const a = s.eye(V()); a.y += .35; const v = arc(a, to); if (!v) return; s.lob(v); s.nl = S.clock + 30; tries = 0; wait = R.r(13, 23) / b.diff; shout(TEXAS, 'frag_out', s.pos, .8, 50);
}
export function reset() { for (const g of list.slice()) take(g); wait = 16 }
