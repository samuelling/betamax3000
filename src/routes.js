// Ways up: ladders, downpipes and planks for each level, and what waits at the top of them. Where a wall or a gutter really is, they find out for themselves; when the building goes, they go too.
import * as T from 'three'; import { S } from './state.js'; import { topAt, floorAt, addBox } from './world.js'; import { height } from './terrain.js'; import * as RG from './rungs.js'; import { Kit } from './lv/portkit.js'; import { pbr } from './assets.js'; import * as RK from './racks.js'; import * as FX from './fx.js'; import { ways } from './climb.js'; import { play3 } from './audio.js'; import { rad, clamp } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), up = []; export const D = { up, get ways() { return ways } };
/** by level: up: [what, x, z, which way it faces in degrees (0: +z, 90: +x), o]: from there straight at the wall. top: [weapon, x, z, heading, how high to look for the floor from] */
const SET = {
  beach: { up: [['lean', -15.3, 91, 0], ['lean', 3.2, 162, 0], ['lean', 86.6, 161, 0]], top: [['m107', -22, 83.4, 180]] },
  sandwich: { up: [['lean', 44, -31, 180], ['ladder', -51.5, -34.9, -90], ['lean', -78, 36, 0]], top: [['m32', 44, -14.4, 90]] },
  bomb: { up: [['ladder', -34.2, 26, 0], ['pipe', 28.4, 19, 90], ['ladder', -19, -72.6, -90]], top: [['m107', -30.5, 13.4, 180], ['at4', 12, 21.6, 30]] },
  port: {
    up: [['pipe', -69, -29, 90]], top: [['m107', -25.3, -24.1, 90], ['m32', 6.6, 2.2, 90], ['mk22', -34.4, -19.4, 90]],
    /** the crane that stays up: a ladder on its leg, the beams between the legs, and the walk along the boom */
    more() { const X = -28, y = 3.2, C = S.lv.ex?.crA, B = (x, h, z, a, b, c) => { const q = addBox(x, y + h, z, a, b, c, 0, 'hard'); if (C?.site) { C.site.o.boxes.push(q); q.site = C.site } }; for (const z of [-38, -55]) B(X, 26.25, z, 8.5, .75, .5); for (const e of [-1, 1]) { B(X + e * 8.5, 26.2, -46.5, .5, .8, 9); B(X + e * 2.7, 27.95, -60, .45, .95, 37); B(X + e * 3.55, 28.87, -60, .4, .03, 37); for (const [a, b] of e > 0 ? [[-97, -39.2], [-36.8, -23]] : [[-97, -23]]) B(X + e * 3.93, 29.5, (a + b) / 2, .03, .6, (b - a) / 2) } B(X, 31.05, -30, 3.1, 2.15, 5); B(X, 33.3, -30, 3.5, .13, 5.2); stand(C?.lad || RG.ladder(S.scene, X + 8.5, -37.22, y + .05, y + 27, 0, { stay: true })) }
  },
  ash: { up: [], top: [], /** a watch-tower of logs at the edge of the first camp, looking down the path to the lake */ more() { const w = watch(-21.5, -9.5, .5, 5.6); this.top = [['m107', w.x, w.z, 25, w.y + 1.5]] } },
  /** the outside of the island: a ladder up its forward end to the roof of the bridge */
  ship: { up: [], top: [['m107', 12.4, -20.1, 90, 27]], more() { stand(RG.ladder(S.scene, 12.4, -22.1, 14, 25.6, Math.PI, { stay: true })) } }
};
/** four posts, a floor, a rail and a roof of boards, wherever near there the ground is clear and level */
function watch(X, Z, yaw, H) {
  let b = null; for (let i = 0; i < 400; i++) { const a = i * 2.4, d = Math.sqrt(i) * .55, x = X + Math.cos(a) * d, z = Z + Math.sin(a) * d, y = height(x, z); let m = 0; for (let u = -2.4; u <= 2.4; u += .6) for (let v = -2.4; v <= 4.4; v += .6) { const p = x + u, q = z + v, h = height(p, q); m = Math.max(m, Math.abs(h - y)); if (topAt(p, q, h + .12, h + 9) !== null) m = 9 } if (!b || m < b.m) b = { x, z, y, m }; if (m < .22) break }
  const { x, z } = b, y = b.y, k = new Kit(), log = pbr({ mic: 'wood', c: [.125, .080, .043], r: .95, surf: 's.alb*=.55+.8*fb3(vec3(vO.x*7.,vO.y*1.3,vO.z*7.));' }), bd = pbr({ mic: 'wood', c: [.185, .125, .070], r: .92, surf: 's.alb*=.6+.7*fb3(vec3(vO.x*2.,vO.y*9.,vO.z*13.));' }), W = 1.35, t = y + H; for (const a of [-1, 1]) for (const c of [-1, 1]) { k.beam(log, [x + a * (W + .28), y - .3, z + c * (W + .28)], [x + a * W, t + 2.35, z + c * W], .17); addBox(x + a * (W + .14), y + H / 2, z + c * (W + .14), .12, H / 2, .12, 0, 'wood') }
  for (const c of [-1, 1]) { k.beam(log, [x - W - .1, t - .16, z + c * W], [x + W + .1, t - .16, z + c * W], .15); k.beam(log, [x - W * 1.14, y + .6, z + c * W * 1.14], [x + W, t - .5, z + c * W], .09); k.beam(log, [x + c * W * 1.14, y + .6, z + W * 1.14], [x + c * W, t - .5, z - W], .09) } for (let i = 0; i < 12; i++) k.box(bd, x - W - .06 + i * .257, t - .03, z, .118, .03, W + .22, { yaw: (i % 3 - 1) * .012 });
  const rail = (x0, z0, x1, z1) => { for (const h of [.42, .98]) k.beam(log, [x0, t + h, z0], [x1, t + h, z1], .075); addBox((x0 + x1) / 2, t + .5, (z0 + z1) / 2, Math.abs(x1 - x0) / 2 + .04, .5, Math.abs(z1 - z0) / 2 + .04, 0, 'wood') }; rail(x - W, z - W, x + W, z - W); rail(x - W, z - W, x - W, z + W); rail(x + W, z - W, x + W, z + W); rail(x - W, z + W, x - .55, z + W); rail(x + .55, z + W, x + W, z + W); for (let i = 0; i < 9; i++) k.box(bd, x, t + 2.46 + i * .036, z - W - .35 + i * .385, W + .45, .014, .20, { rx: -.09 });
  k.put(S.scene, 2); addBox(x, t - .08, z, W + .12, .08, W + .16, 0, 'wood'); addBox(x, t + 2.6, z, W + .45, .06, W + .5, 0, 'wood'); const z1 = z + W + .22, L = RG.leaning(S.scene, x, z1, height(x, z1 + H * .27), t, 0, { stay: true, wood: true }); stand(L); return { x, y: t, z };
}
/** the wall in front of (x, z): how far off its edge is, how high, and the ground under it */
S.tops = tops;
function snap(x, z, yaw, y) { const dx = -Math.sin(yaw), dz = -Math.cos(yaw), g = y ?? floorAt(x, z, height(x, z) + 2.2); for (let s = 0; s < 5; s += .04) { const t = topAt(x + dx * s, z + dz * s, g + 1.9, g + 26); if (t === null) continue; if (t === -1) return null; const t2 = topAt(x + dx * (s + .10), z + dz * (s + .10), g + 1.9, g + 26) ?? t, X = x + dx * s, Z = z + dz * s; return { x: X, z: Z, y1: Math.max(t, t2), g } } return null }
function stand(w, hx, hz) { up.push({ w, k: 0, v: 0, on: true, t: 0, ax: V(w.nz, 0, -w.nx), q0: w.mesh.quaternion.clone(), hx, hz }); w.dead = () => w.gone; return w }
export function build(id) {
  const sc = S.scene, E = SET[id]; up.length = 0; if (!E) return;
  for (const [k, x, z, deg, o = {}] of E.up) { const yaw = rad(deg), base = o.y !== undefined ? height(x, z) + o.y : undefined, q = snap(x, z, yaw, base); if (!q) { if (__DEV__) console.warn('no wall for the ladder at', id, x, z); continue } const y0 = k === 'pipe' && o.y !== undefined ? q.g : Math.min(q.g, floorAt(q.x + Math.sin(yaw) * .5, q.z + Math.cos(yaw) * .5, q.g + .8)); let w; if (k === 'lean') { const H = q.y1 - y0, e = .27, fx = q.x + Math.sin(yaw) * H * e, fz = q.z + Math.cos(yaw) * H * e, f = floorAt(fx, fz, q.g + 1); w = RG.leaning(sc, q.x, q.z, f, q.y1, yaw, o) } else w = RG[k](sc, q.x, q.z, y0, q.y1, yaw, o); stand(w, q.x - Math.sin(yaw) * .45, q.z - Math.cos(yaw) * .45) } E.more?.()
}
/** the weapons up there. They are there as long as there is something under them */
const guns = [];
function tops(id) {
  guns.length = 0; for (const [w, x, z, deg, top] of SET[id === 'forward' ? 'beach' : id]?.top || []) { const y = floorAt(x, z, top ?? 90, 1), n = floorAt.tilt; guns.push(RK.place(w, x, z, { y, yaw: n ? Math.atan2(n[0], n[2]) * 180 / Math.PI : deg, tilt: n ? Math.acos(clamp(n[1], -1, 1)) : 0, box: true })) }
}
/** A ladder stands as long as what it leans on does. Then it goes over backwards, and on a tape that runs backwards it gets up again */
export function tick(dt) {
  for (const e of guns) if ((e.ft = (e.ft || 0) - dt) <= 0) { e.ft = .25; e.off = floorAt(e.p.x, e.p.z, e.p.y + .3, .3) < e.p.y - .4; if (e.g) e.g.visible = !e.off }
  for (const u of up) { const w = u.w; if (w.stay) { /* (this one is a part of what it leans on) */ if (w.top && (u.t -= dt) <= 0) { u.t = .25; w.gone = floorAt(w.top[0], w.top[1], w.y1 + .7, .8) < w.y1 - .9 } continue } if ((u.t -= dt) <= 0) { u.t = .25; u.on = floorAt(u.hx, u.hz, w.y1 + .7, .8) > w.y1 - .9; w.gone = !u.on } if (u.on && u.k === 0) continue; if (!u.on && u.k >= 1) continue; if (!u.on) { u.v += dt * (1.1 + 5.5 * Math.sin(u.k * Math.PI / 2)); u.k += u.v * dt; if (u.k >= 1) { u.k = 1; if (u.v > .8) { play3('step_metal', w.mesh.position, 4, .55, 120, 16); FX.puff('puff', w.mesh.position.x + w.nx * 2, w.y0 + .3, w.mesh.position.z + w.nz * 2, { life: 1.4, size: [.5, 2.4], col: [.5, .46, .4], alpha: .3, vel: [0, .5, 0], drag: 2, wind: .5, rot: 1, f0: 8 }) } u.v = 0 } } else { u.v = 0; u.k = Math.max(0, u.k - dt * 1.3) } const e = u.k, a = e * (Math.PI / 2 - .02); w.mesh.quaternion.setFromAxisAngle(u.ax, a).multiply(u.q0); w.mesh.updateMatrixWorld(true) }
}
