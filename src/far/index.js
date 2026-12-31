// The world beyond the set. main.js asks for it (plan) before anything is compiled, has its files fetched while the menu is up (open), and lets it run (tick). Nobody notices it until he gets past the edge of the place.
import * as T from 'three'; import { S } from '../state.js'; import { G } from '../gl.js'; import { D } from '../ruin.js'; import * as MP from './map.js'; import * as RD from './roads.js'; import * as HO from './homes.js'; import * as WO from './woods.js'; import { lay, lift } from '../world.js'; import * as AU from '../audio.js'; import { clamp, lerp, sstep, move } from '../util.js';
const F = MP.F; export const plan = (id, phone) => MP.plan(id, phone), on = () => F.on, outside = (x, z) => F.on && MP.outside(x, z), left = MP.left;
let todo = [], air0 = null, air = 0, sT = 0; const solid = new Map();
/** fetches everything that is not a square, then lets the ground go on. o.air: how thick the haze is up there and out there (0: as the place has it) */
export async function open(pipe) {
  if (!F.p || F.scene) return; F.scene = new T.Group(); F.scene.matrixAutoUpdate = false; pipe.scene.add(F.scene); F.come = t => { RD.come(t); todo.push(HO.come(t)) }; F.gone = t => { RD.gone(t); HO.gone(t) }; try { await MP.open(pipe.r); RD.open(pipe.r); RD.links(F.p.links, MP.toQ); HO.warm(); await WO.open() } catch (e) { console.warn('the country stays away', e); F.p = null; return } MP.show(true); S.pen_ = [-F.p.end - 40, F.p.end + 40, -F.p.end - 40, F.p.end + 40]; F.v0 = G.uFogP.value.clone(); F.t0 = performance.now()
}
/** whatever stands round him out there is solid: walls, and trunks when he is on foot */
function walls(p, r, feet) {
  const seen = new Set(); if (MP.outside(p.x, p.z) || MP.outside(p.x + r, p.z) || MP.outside(p.x - r, p.z) || MP.outside(p.x, p.z + r) || MP.outside(p.x, p.z - r)) {
    HO.around(p.x, p.z, r, (c, i, x, y, z, yaw, w, l, E, R) => { const k = c.a.id * 4096 + i; seen.add(k); if (solid.has(k)) return; const L = [lay(x, y + (E - 1) / 2, z, w, (E + 1) / 2, l, yaw, 'wood')]; if (R > .4) L.push(lay(x, y + E + R * .3, z, w * .58, R * .3, l, yaw, 'wood')); solid.set(k, L) });
    if (feet) WO.around(p.x, p.z, 26, (x, y, z, t, i) => { const k = -1 - i; seen.add(k); if (!solid.has(k)) solid.set(k, [lay(x, y + 2.4, z, t, 2.5, t, 0, 'wood')]) }) }
  for (const [k, L] of solid) if (!seen.has(k)) { for (const b of L) lift(b); solid.delete(k) }
}
/** once a frame, after the camera is where it will be */
export function tick(cam, dt) {
  if (!F.ready) return; const c = cam.position, [e, s] = MP.toQ(c.x, c.z); MP.tick(c.x, c.z, dt); if (todo.length) { const t = performance.now(); while (todo.length && performance.now() - t < 2.5) if (todo[0].next().done) todo.shift() } RD.tick(e, s); HO.tick(cam); WO.tick(e, s);
  const p = S.player?.pos; if (p && (sT -= dt) < 0) { sT = .2; walls(p, S.aboard ? 60 : 40, !S.aboard) }
  /* the haze lies on the ground: whoever is above it sees further, and it is thinner out of the smoke */ const f = F.v0, up = sstep(6, 55, c.y - Math.max(0, S.aboard?.t?.gy ?? 0)), o = MP.outside(c.x, c.z) ? 1 : 0; air = move(air, Math.max(up, o * .45), dt * .55); const v = G.uFogP.value; if (f) { v.x = lerp(f.x, Math.min(f.x, .00012), air); v.z = lerp(f.z, Math.min(f.z, .00006), air); v.y = lerp(f.y, .006, air) }
}
/** may he set down here? The reason why not, or nothing */
export function ground(x, z) { if (!outside(x, z)) return ''; if (MP.pond(x, z) > -2) return 'water'; if (MP.woods(x, z) > .34) return 'trees'; return '' }
void AU; void clamp; void air0; void D;
