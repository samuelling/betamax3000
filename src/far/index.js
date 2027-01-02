// The world beyond the set. main.js asks for it (plan) before anything is compiled, has its files fetched while the menu is up (open), and lets it run (tick). Nobody notices it until he gets past the edge of the place.
import * as T from 'three'; import { S } from '../state.js'; import { G } from '../gl.js'; import { D } from '../ruin.js'; import * as MP from './map.js'; import * as RD from './roads.js'; import * as HO from './homes.js'; import * as WO from './woods.js'; import * as VE from './verge.js'; import * as LA from './lamps.js'; import * as DE from './decks.js'; import { lay, lift } from '../world.js'; import { height } from '../terrain.js'; import * as AU from '../audio.js'; import { clamp, lerp, sstep, move } from '../util.js';
const F = MP.F; export { MP as map, RD as roads, HO as homes, WO as trees, LA as lamps, DE as decks }; export const plan = (id, phone) => MP.plan(id, phone), on = () => F.on, outside = (x, z) => F.on && MP.outside(x, z), left = MP.left;
let todo = [], air0 = null, air = 0, sT = 0, eye_ = 1; const solid = new Map();
/** fetches everything that is not a square, then lets the ground go on. o.air: how thick the haze is up there and out there (0: as the place has it) */
export async function open(pipe) {
  if (!F.p || F.scene) return; F.scene = new T.Group(); F.scene.matrixAutoUpdate = false; pipe.scene.add(F.scene); F.come = t => { RD.come(t); todo.push(HO.come(t), DE.come(t)); if (F.p.lamps) todo.push(LA.come(t)) }; F.gone = t => { RD.gone(t); HO.gone(t); DE.gone(t); LA.gone(t) }; if (F.p.lamps) { const [a, b, c] = F.p.lamps.l; LA.level.value.set(a, b, c, 1); HO.lit.value = c } else HO.lit.value = F.p.lit ?? 1; try { await MP.open(pipe.r); RD.open(pipe.r); RD.links(F.p.links, MP.toQ); HO.warm(); DE.warm(); DE.landmarks(); VE.open(); await WO.open(); HO.towers().catch(() => { }) } catch (e) { console.warn('the country stays away', e); F.p = null; return } MP.show(true); { const q = F.p.end * 1.3; S.pen_ = [-q, q, -q, q] } F.v0 = G.uFogP.value.clone(); F.t0 = performance.now()
}
/** whatever stands round him out there is solid: walls, and trunks when he is on foot */
function walls(p, r, feet) {
  const seen = new Set(); if (MP.bare(p.x, p.z) || MP.bare(p.x + r, p.z) || MP.bare(p.x - r, p.z) || MP.bare(p.x, p.z + r) || MP.bare(p.x, p.z - r)) {
    HO.around(p.x, p.z, r, (c, i, x, y, z, yaw, w, l, E, R) => { const k = c.a.id * 4096 + i; seen.add(k); if (solid.has(k)) return; const L = [lay(x, y + (E - 1) / 2, z, w, (E + 1) / 2, l, yaw, 'wood')]; if (R > .4) L.push(lay(x, y + E + R * .3, z, w * .58, R * .3, l, yaw, 'wood')); solid.set(k, L) });
    DE.around(p.x, p.z, Math.min(r, 34), (k, x, y, z, w, h, l, yaw, s) => { const q = 'b' + k; seen.add(q); if (!solid.has(q)) solid.set(q, [lay(x, y, z, w, h, l, yaw, s)]) });
    if (feet) WO.around(p.x, p.z, 26, (x, y, z, t, i) => { const k = -1 - i; seen.add(k); if (!solid.has(k)) solid.set(k, [lay(x, y + 2.4, z, t, 2.5, t, 0, 'wood')]) }) }
  for (const [k, L] of solid) if (!seen.has(k)) { for (const b of L) lift(b); solid.delete(k) }
}
/** once a frame, after the camera is where it will be */
export function tick(cam, dt) {
  if (!F.ready) return; { /* what is a kilometre away can only be told apart from what is behind it when the eye does not look at the end of its nose as well */ const a = S.aboard, n = a ? a.view === 'out' && !(a.bl > 0) ? .45 : .12 : .1; if (cam.near !== n || cam.far !== 30000) { cam.near = n; cam.far = 30000; cam.updateProjectionMatrix() } } const c = cam.position, [e, s] = MP.toQ(c.x, c.z); MP.tick(c.x, c.z, dt); if (todo.length) { const t = performance.now(); while (todo.length && performance.now() - t < 2.5) if (todo[0].next().done) todo.shift() } RD.tick(e, s); HO.tick(cam); DE.tick(cam); if (F.p.lamps) LA.tick(cam); WO.tick(e, s, c.y - height(c.x, c.z) < 170); VE.tick(cam);
  const p = S.player?.pos; if (p && (sT -= dt) < 0) { sT = .2; walls(p, S.aboard ? 60 : 40, S.aboard?.t?.kind !== 'bird') }
  /* the haze lies on the ground: whoever is above it sees further, and it is thinner out of the smoke */ const f = F.v0, up = sstep(6, 55, c.y - Math.max(0, S.aboard?.t?.gy ?? 0)), o = MP.outside(c.x, c.z) ? 1 : 0; air = move(air, Math.max(up, o * .45), dt * .55); const v = G.uFogP.value; if (f) { v.x = lerp(f.x, Math.min(f.x, .00019), air); v.z = lerp(f.z, Math.min(f.z, .00010), air); v.y = lerp(f.y, .006, air) } if (F.p.eye) eye_ = move(eye_, 1 + F.p.eye * sstep(30, 150, c.y - Math.max(height(c.x, c.z), F.p.sea || 0)) * (.35 + .65 * o), dt * .3)
}
/** high over a dark country, away from the lamps of the place itself, the eye gets used to the night (place: eye). How many times brighter everything is then */
export const eye = () => F.on ? eye_ : 1;
/** may he set down here? The reason why not, or nothing */
export function ground(x, z) { if (!F.on) return ''; if (outside(x, z) && DE.over(x, z) > height(x, z)) return ''; /* (a bridge is as good a place as any) */ if (height(x, z) < MP.level(x, z) - (F.p.tide ? .3 : .95)) return 'water'; if (!outside(x, z)) return ''; if (MP.pond(x, z) > -2) return 'water'; if (MP.woods(x, z) > .34) return 'trees'; return '' }
/** how high the tree tops are here (far below everything where there are none): what flies goes over them */
export function canopy(x, z) { if (!outside(x, z)) return -1e9; let k = 0, h = 0; for (const [a, b] of [[0, 0], [9, 0], [-9, 0], [0, 9], [0, -9]]) { k += MP.woods(x + a, z + b) / 5; h = Math.max(h, MP.tall(x + a, z + b)) } return k > .26 ? height(x, z) + h * .80 * sstep(.26, .5, k) : -1e9 }
/** how many of his own kind of metres it is to the place, and where it lies */ export const back = (x, z) => { const b = F.p.box, X = clamp(x, b[0] + 60, b[1] - 60), Z = clamp(z, Math.min(b[2] + 300, (b[2] + b[3]) / 2), b[3] - 40); return [Math.hypot(X - x, Z - z), X, Z] };
/** how far the top of a pond is over its bottom */ export const pool = (x, z) => F.on && outside(x, z) ? MP.deep(x, z) : 0;
export const name = (x, z) => F.on ? outside(x, z) ? MP.name(x, z) : '' : '', called = () => F.p?.name || '';
void AU; void air0; void D;
