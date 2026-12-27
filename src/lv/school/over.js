// The way over the outside of it: rainwater pipes, the stone ledge under the library windows, the pediment above the front door. And seven lamps that hang on the generator one by one, so that
// each of them can be put out by itself (ms/lights.js), and all of them at once.
import * as T from 'three'; import { addBox, W } from '../../world.js'; import { way } from '../../climb.js'; import * as LP from '../../lamps.js'; import { pbr, A } from '../../assets.js'; import { Kit } from '../portkit.js'; import { cast } from '../../gl.js'; import { GY, RF } from './plan.js';
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
/** where one can climb: x, z of the pipe, from where to where, which way it stands off the wall, and how high the wall round the roof is that one has to get over at the top */
export const PIPES = {
  east: { x: 42.20, z: -24.4, y0: GY, y1: 9.65, nx: 1, nz: 0, par: .85 }, bayE: { x: 12.44, z: -27.7, y0: 4.30, y1: 10.15, nx: 1, nz: 0, par: 1.35 }, bayW: { x: -12.44, z: -27.7, y0: 4.30, y1: 10.15, nx: -1, nz: 0, par: 1.35 },
  gym: { x: -10.86, z: -3.98, y0: GY, y1: 10.90, nx: 1, nz: 0, par: .90 }, caf: { x: 12.86, z: -3.0, y0: GY, y1: 5.22, nx: -1, nz: 0, par: .62 }, dock: { x: 36.2, z: 12.14, y0: 0, y1: 5.22, nx: 0, nz: 1, par: .62 }
};
/** the ledge: how high, how far out from the wall, how far it goes either way before the doorway interrupts it */
export const LEDGE = { y: 4.30, z0: -29.46, z1: -28.98, x: 12.95, in: 5.35 };
/** how high the stone over the front door is at x */
export const pedi = x => 5.78 - .2019 * Math.min(5.42, Math.abs(x));
/** the lamps. at: where the bulb is; n: out of the wall, toward whoever unscrews it; from: where he stands; k: what it hangs on; r, c: how far and how bright; dir, cos: which way its shade sends the light; box: whose air it lights;
 *  out: nobody has seen it burn on the tape */
export const BULBS = [
  { id: 'chute', at: [42.46, .93, -23.42], n: [1, 0], from: [43.05, GY, -23.42], k: 'wall', r: 10, c: [15, 10.4, 5.6], dir: [.30, -.95, .10], cos: -.1, box: [41.9, 58, -40, -10], out: true },
  { id: 'roof', at: [20.7, RF + 1.86, -14.9], n: [0, -1], from: [20.7, RF, -15.55], k: 'pole', r: 11, c: [13, 9.2, 5.0], dir: [0, -1, 0], cos: -.2, box: [-42, 42, -29.4, -8], y0: RF - .3 },
  { id: 'front', at: [1.10, 7.42, -29.36], n: [0, -1], from: [1.10, 5.56, -29.40], k: 'wall', r: 17, c: [24, 17.5, 10], dir: [0, -.80, -.60], cos: .05, box: [-40, 40, -52, -28.9] },
  { id: 'gym', at: [-10.90, 11.16, 1.35], n: [-1, 0], from: [-11.78, 10.0, 1.35], k: 'clamp', r: 17, c: [22, 15.5, 8.4], dir: [.42, -.90, 0], cos: .1, box: [-11.1, 13.1, -8.1, 15.2] },
  { id: 'yard', at: [-10.62, GY + 2.06, 6.62], n: [1, 0], from: [-10.0, GY, 6.62], k: 'wall', r: 9, c: [12, 8.3, 4.4], dir: [.30, -.95, 0], cos: -.1, box: [-11.1, 13.1, -8.1, 15.2] },
  { id: 'step', at: [12.60, 2.02, 3.86], n: [-1, 0], from: [12.05, 0, 3.72], k: 'wall', r: 9, c: [12, 8.3, 4.4], dir: [-.30, -.95, 0], cos: -.1, box: [-11.1, 13.1, -8.1, 15.2] },
  { id: 'flood', glow: .035, at: [9.62, GY + 1.62, -4.92], n: [0, 1], from: [11.0, GY, -5.3], k: 'flood', r: 22, c: [92, 84, 68], dir: [-.34, -.20, .90], cos: .42, box: [-11.1, 13.1, -8.1, 15.2] }
];
/** the cable of the floodlight, and where it is plugged in */
export const PLUG = [11.62, GY + .10, -6.05];
let G_ = null; const shapes = () => G_ ||= (() => { const b = new T.LatheGeometry([[-.066, 0], [-.064, .012], [-.054, .025], [-.036, .033], [-.014, .031], [.006, .021], [.018, .0145], [.024, .0135]].map(([y, r]) => new T.Vector2(Math.max(r, 1e-4), y)), 20), s = new T.CylinderGeometry(.0136, .0126, .026, 14); s.translate(0, .036, 0); return { b, s } })();
/** a bulb by itself: glass and thread. The glass is as bright as the lamp is */
export function bulb(on = true) { const g = new T.Group(), q = shapes(), m = pbr({ c: [.80, .76, .66], r: .18, spec: .7, still: 1, e: on ? [26, 17, 8.5] : [0, 0, 0] }); m.userData.nocast = true; const a = new T.Mesh(q.b, m), b = new T.Mesh(q.s, bulb.th ||= pbr({ c: [.52, .44, .26], r: .34, m: .9, still: 1 })); g.add(a, b); g.glass = m; return g }

export function over(scene, ex, B, M) {
  const { lime, iron, galv } = M, enamel = pbr({ mic: 'metal', c: [.020, .055, .040], r: .32, spec: .6, still: 1, side: T.DoubleSide, surf: 'if(!gl_FrontFacing){ s.alb=vec3(.62,.60,.54); s.rough=.35; } s.alb*=.72+.45*fb3(vW*9.);' });
  // ------------------------------------------------------------------ pipes
  ex.pipes = {}; for (const [id, p] of Object.entries(PIPES)) {
    ex.pipes[id] = way({ ...p, k: 'pipe', w: .06 }); const { x, z, y0, y1, nx, nz } = p, foot = p === PIPES.bayE || p === PIPES.bayW ? GY : y0; B.tube(galv, [x, foot, z], [x, y1 - .62, z], .055, 10);
    for (let y = foot + 1.1; y < y1 - .8; y += 2.35) { B.tube(galv, [x, y - .05, z], [x, y + .05, z], .070, 10); B.b(iron, x - nx * .07, y + .16, z - nz * .07, nx ? .075 : .10, .018, nz ? .075 : .10, { solid: false }) }
    B.b(galv, x - nx * .01, y1 - .50, z - nz * .01, nx ? .12 : .16, .15, nz ? .12 : .16, { solid: false }); B.b(galv, x - nx * .01, y1 - .33, z - nz * .01, nx ? .145 : .19, .022, nz ? .145 : .19, { solid: false }); B.tube(galv, [x, foot + .02, z], [x + nx * .16, foot + .10, z + nz * .16], .055, 9)
  }
  // ------------------------------------------------------------------ the ledge, on its brackets, and the way over the door
  const L = LEDGE, slab = (x0, x1, z0, z1) => { B.c(lime, x0, x1, L.y - .20, L.y, z0, z1); B.c(lime, x0 + (x0 < -12.8 || x0 > 12.2 ? 0 : 0), x1, L.y - .27, L.y - .20, z0 + .07, z1, { solid: false }) };
  slab(-L.x, -5.0, L.z0, L.z1); slab(5.0, L.x, L.z0, L.z1); slab(12.28, L.x, L.z1, -26.0); slab(-L.x, -12.28, L.z1, -26.0);
  for (const e of [-1, 1]) { for (const x of [5.9, 7.62, 9.34, 11.06, 12.45]) { B.c(lime, e * x - .09, e * x + .09, L.y - .52, L.y - .27, -29.20, -28.98, { solid: false }); B.c(lime, e * x - .09, e * x + .09, L.y - .40, L.y - .27, -29.32, -29.20, { solid: false }) } for (const z of [-28.4, -26.7]) B.c(lime, e * 12.45 - .16, e * 12.45 + .16, L.y - .48, L.y - .27, z - .09, z + .09, { solid: false }) }
  for (const e of [-1, 1]) for (let i = 0; i < 12; i++) { const a = 5.42 * (1 - i / 12), b = 5.42 * (1 - (i + 1) / 12), y = pedi((a + b) / 2); addBox(e * (a + b) / 2, y - .35, -29.30, (a - b) / 2 + .005, .35, .34, 0, 'rock').stair = true }
  // ------------------------------------------------------------------ the lamps
  const K = new Kit(), Z = new T.Vector3(0, 1, 0); ex.bulbs = BULBS.map((q, i) => {
    const [x, y, z] = q.at, [a, b] = q.n, o = { ...q, i, gone: !!q.out, k: -1 }; o.lamp = LP.lamp([x, y - .05, z], q.r, q.c, { dir: q.dir, cos: q.cos, y0: q.y0 ?? -9, y1: 20, box: q.box, glow: q.glow ?? .15, own: 1 });
    if (q.k !== 'flood') { const g = o.g = bulb(); g.position.set(x, y, z); scene.add(g); K.turn(M.dark, [[.026, .021], [.080, .023], [.086, .012]], 14, new T.Matrix4().makeTranslation(x, y, z)); K.turn(enamel, [[.075, .024], [.066, .060], [.030, .135], [.004, .168], [.002, .174]], 26, new T.Matrix4().makeTranslation(x, y + .010, z)) }
    if (q.k === 'wall') { const w = q.id === 'front' ? .36 : .40, X = x - a * w, Q = z - b * w, c = new T.CatmullRomCurve3([V(X, y - .06, Q), V(X + a * w * .35, y + .14, Q + b * w * .35), V(x - a * .06, y + .24, z - b * .06), V(x, y + .19, z), V(x, y + .08, z)]); K.add(iron, new T.TubeGeometry(c, 22, .011, 7)); K.c(iron, X - (a ? .012 : .055), X + (a ? .012 : .055), y - .15, y + .03, Q - (b ? .012 : .055), Q + (b ? .012 : .055)) }
    else if (q.k === 'pole') { K.beam(galv, [x, RF, z + .10], [x, y + .22, z + .10], .034); for (let j = 0; j < 3; j++) { const u = j / 3 * PI * 2 + .3; K.beam(galv, [x, RF + .62, z + .10], [x + Math.cos(u) * .52, RF + .01, z + .10 + Math.sin(u) * .52], .024) } K.add(iron, new T.TubeGeometry(new T.CatmullRomCurve3([V(x, y + .14, z + .10), V(x, y + .22, z + .07), V(x, y + .19, z), V(x, y + .08, z)]), 14, .010, 7)); addBox(x, RF + .9, z + .10, .05, .9, .05, 0, 'hard') }
    else if (q.k === 'clamp') { const X = -11.2; K.c(iron, X - .16, X + .22, 10.90, 10.93, z - .045, z + .045); K.c(iron, X + .195, X + .225, 10.62, 10.93, z - .045, z + .045); K.add(iron, new T.TubeGeometry(new T.CatmullRomCurve3([V(X, 10.92, z), V(X + .02, y + .10, z), V(X + .14, y + .24, z), V(x, y + .19, z), V(x, y + .08, z)]), 22, .011, 7)) }
    else { const dk = M.dark, u = Math.atan2(-q.dir[0], -q.dir[2]), m = new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(-.20, u, 0, 'YXZ')), V(1, 1, 1)); for (let j = 0; j < 3; j++) { const v = j / 3 * PI * 2 + .5; K.beam(M.yel, [x, GY + .74, z], [x + Math.cos(v) * .56, GY + .01, z + Math.sin(v) * .56], .030) } K.beam(M.yel, [x, GY + .60, z], [x, y - .10, z], .036); K.add(M.yel, new T.BoxGeometry(.40, .30, .09).applyMatrix4(new T.Matrix4().makeTranslation(0, 0, .055)).applyMatrix4(m)); K.add(dk, new T.BoxGeometry(.44, .025, .16).applyMatrix4(new T.Matrix4().makeTranslation(0, .165, -.01)).applyMatrix4(m)); o.pane = pbr({ c: [.7, .7, .66], r: .2, spec: .6, still: 1, e: [34, 31, 25] }); o.pane.userData.nocast = true; const p = new T.Mesh(new T.PlaneGeometry(.35, .25).rotateY(PI), o.pane); p.applyMatrix4(new T.Matrix4().makeTranslation(0, 0, .008)); p.applyMatrix4(m); scene.add(p); addBox(x, GY + .8, z, .12, .8, .12, 0, 'hard');
      const [px, py, pz] = PLUG, c = [V(x + .02, y - .16, z + .10), V(x + .30, GY + .5, z + .1), V(x + .55, GY + .03, z - .2), V(x + 1.2, GY + .025, z - .05), V(x + 1.6, GY + .025, z - .7), V(px - .05, py, pz + .22), V(px, py, pz + .05)]; K.add(M.orange, new T.TubeGeometry(new T.CatmullRomCurve3(c), 50, .009, 6)); K.c(M.dark, px - .16, px + .16, GY, GY + .20, pz - .30, pz - .04); K.c(M.yel, px - .12, px + .12, GY + .045, GY + .155, pz - .045, pz - .036); const g = o.g = new T.Group(), h = new Kit(); h.c(M.orange, -.020, .020, -.017, .017, -.03, .045); h.beam(M.orange, [0, 0, .04], [0, -.02, .16], .018); g.add(...h.group(0).children); g.position.set(px, py, pz); scene.add(g); o.p0 = g.position.clone(); K.add(M.orange, new T.TubeGeometry(new T.CatmullRomCurve3([V(px + .1, py, pz - .2), V(px + .35, GY + .03, pz + .3), V(8.9, GY + .03, -2.6), V(7.7, GY + .03, .2), V(6.98, GY + .7, .9)]), 60, .010, 6)) } void Z;
    return o
  }); K.put(scene, 1);
  // ------------------------------------------------------------------ whoever has the watch up there has made himself at home
  { const k = new Kit(), x = 19.5, z = -14.1, y = RF; for (const e of [-1, 1]) { k.beam(galv, [x + e * .24, y, z - .22], [x + e * .24, y + .46, z + .26], .022); k.beam(galv, [x + e * .24, y, z + .24], [x + e * .24, y + .98, z - .34], .022) } k.box(M.cloth, x, y + .45, z, .235, .008, .21); k.box(M.cloth, x, y + .78, z - .26, .235, .17, .008, { rx: -.42 }); k.c(M.wood || iron, x + .46, x + .92, y, y + .30, z - .2, z + .2); k.turn(M.green || iron, [[0, .045], [.24, .045], [.26, .036], [.31, .036], [.315, .0]], 14, new T.Matrix4().makeTranslation(x + .60, y + .30, z - .02)); k.turn(M.red || iron, [[0, .034], [.075, .038], [.072, .034], [.01, .030], [.01, 0]], 14, new T.Matrix4().makeTranslation(x + .78, y + .30, z + .07)); k.put(scene, 1); addBox(x, y + .24, z, .26, .24, .24, 0, 'hard') }
  /** k: how much current there is. t: the time on the tape, or anything */
  ex.bulbsAt = k => { for (const o of ex.bulbs) { const u = o.gone ? 0 : k * (o.dip ?? 1); if (Math.abs(u - o.k) < .004) continue; o.k = u; LP.dim(o.lamp, u); if (o.pane) o.pane.uniforms.em.value.set(34 * u + .01, 31 * u + .01, 25 * u + .01); else o.g.children[0].material.uniforms.em.value.set(26 * u, 17 * u, 8.5 * u); if (!o.pane) o.g.visible = !o.gone || !!o.held } };
}
void cast; void W; void A;
