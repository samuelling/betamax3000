// The Battle of Boston. The Common, Tremont Street, the State House, Park Street Church: all of it stands where it stands (© OpenStreetMap contributors), and above it a tower of thirty-four floors that both sides want.
// It came down at half past nine with both of them inside. Backwards it stands up again, and picks you up on the way.
import * as T from 'three'; import { G, cast, mk } from '../gl.js'; import { A, pbr } from '../assets.js'; import { height, solid } from '../terrain.js'; import { W, addBox, bake, grass } from '../world.js'; import { V } from './kit.js'; import { rng, clamp, lerp, sstep, TAU, rad } from '../util.js'; import { S } from '../state.js';
import * as MAP from './boston/map.js'; import * as GR from './boston/ground.js'; import * as CT from './boston/city.js'; import { FALL } from './boston/plan.js'; import * as LM from './boston/landmarks.js'; import * as ST from './boston/street.js'; import * as TWR from './boston/tower.js'; import * as SKY from './boston/skyline.js'; import * as DR from './boston/dress.js'; import { Heap } from './boston/heap.js'; import * as IMP from '../impostor.js'; import { plants } from '../plants.js';
const PI = Math.PI; let ex_ = {};
export default {
  id: 'boston', no: '6', title: 'The Battle of Boston', where: 'Tremont Street, the day before', tape: 'a/boston.tape', clock: 9 * 3600 + 41 * 60, date: 'OCT 27 2026', build1: 'laying out Tremont Street', next: { 0: 'ash', 1: 'ash' }, blurb: '',
  stack: 'g2', plan: 'boston', beyond: 'boston_far', fall: 'boston.fall', gi: 'boston', sky: 'boston', sun: { el: 27, az: 131, col: [11.5, 9.6, 7.2] }, skyK: .80, wet: .40, tex: ['rock_boulder_dry', 'concrete_wall_008'], maples: true, turf: { tint: [.86, .98, .80], leaves: [[.46, .10, .035], [.52, .27, .05], [.42, .17, .05], [.26, .13, .055], [.55, .36, .08]] }, expo: 1, haze: { p: [.00016, .012, .00024, 420], v: [.0012, .035, .9, .0008], h: 1 }, wind: [.5, .35], leaves: { k: .55, c: [[.46, .10, .02], [.55, .26, .03], [.56, .42, .06]], sp: .55, size: .042 },
  bounds: [-152, 142, -168, 152], area: [-160, 160, -176, 160], amb: [['battle_loop', -20], ['wind_loop', -24]], calm: 13, last: 3, late: 200,
  land: {
    h: GR.H, veg(x, z) { return GR.green(x, z) > .3 && GR.path(x, z) < 0 ? .8 : 0 },
    pat(x, z, o) { const g = clamp(GR.green(x, z) / .5 + .5, 0, 1), p = clamp(GR.path(x, z) / .5 + .5, 0, 1); o[0] = Math.max(1 - g, g * p); o[1] = 0; o[2] = g * (1 - p) * .35; o[3] = g * (1 - p) },
    craters: () => [], woods: 0, edge: 1, tint: [[.62, .58, .50], [.72, .70, .68], [.62, .80, .42], [.8, .8, .78], [1, 1, 1], [1, 1, 1], [.86, .86, .88]]
  },
  zone(x, y, z) { return y > 60 ? 'ONE BEACON STREET' : 'TREMONT STREET' },
  async build(scene, q) {
    const r = rng(1773); plants(q.samples); IMP.build(S.pipe.r, ['maple_0', 'maple_1', 'maple_2'], A.small, q.samples); GR.raise(solid); GR.pave(scene); const Q = new CT.Sheet(), F = new CT.Sheet(); const ex = this.ex = ex_ = {};
    const built = []; for (const b of MAP.HOUSES) { const y = Math.max(...b.p.map(([x, z]) => GR.H(x, z))) + .16, lo = y - Math.min(...b.p.map(([x, z]) => GR.H(x, z))) + 1; built.push({ b, info: CT.raise(Q, b, y, r, { lo }) }) }
    ex.sh = LM.statehouse(scene); LM.church(scene); LM.stpauls(scene); LM.station(scene); LM.granary(scene); LM.fountain(scene, MAP.FOUNT); LM.shaw(scene, ...MAP.SHAW, 2.75 + PI / 2 * 0 + .2); LM.fence(scene, [[[-94, -36], [-9, 73]], [[-107, -26], [-133, -15], [-195, 6], [-240, 24]]], [[-52, 18, 4], [-24, 54, 3]]);
    for (const [p, k, c, h] of MAP.BIG) CT.raise(Q, { p, k, c, h, g: '-' }, Math.max(...p.map(([x, z]) => GR.H(x, z))) + .1, r, { lo: 6, war: .15 });
    ex.tower = await TWR.tower(scene, r); ex.heap = new Heap(scene, ex.tower, r); this.fog0 = [G.uFogP.value.clone(), G.uFogC.value.clone(), G.uVolP.value.clone()]; ex.city = Q.mesh(scene, 3); const near = ([x, z, , , , h]) => h < 95 && Math.hypot(x, z + 20) < 430; for (const f of MAP.FAR) { if (!near(f)) continue; const [x, z, w, d, a, h] = f, k = h > 45 ? r.pick(['o', 't', 'l', 'c']) : r.pick(['b', 'b', 'l', 't', 'w']), c = { o: [.42, .38, .33], t: [.52, .49, .43], c: [.42, .28, .21], l: [.54, .50, .43], b: [.28, .125, .085], w: [.55, .53, .48] }[k], q = rad(a), C = Math.cos(q), N = Math.sin(q), p = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) => [x + u * w / 2 * C - v * d / 2 * N, z + u * w / 2 * N + v * d / 2 * C]); CT.raise(F, { p, k, c, h, g: '-' }, Math.max(...p.map(q => SKY.land(...q))) + .1, r, { lo: 6, war: .15, solid: false }) } SKY.skyline(scene, r, MAP.FAR, near); SKY.beyond(scene, r); ex.far = F.mesh(scene, -1); ex.far.frustumCulled = false;
    ST.trees(r); ST.furniture(r); ST.paint(scene); ST.shops(scene, built);
    { const y = LM.SH.yaw, c = Math.cos(y), n = Math.sin(y), f = (u, h, o) => V(LM.SH.x + u * c + o * n, LM.SH.y + h, LM.SH.z - u * n + o * c); f.yaw = y; DR.front(f) } const dr = DR.dress(scene, r); ex.guns = dr.guns; grass(scene, q);
    bake(scene); return { far: [], smokes: dr.smokes, wrecks: dr.wrecks }
  },
  puffs(o, cp, fw, wd) { ex_.heap?.puffs(o, cp, fw, wd) },
  at(t) {
    const w = ex_.tower, h = ex_.heap; if (!w) return; w.fall.at(t); w.bones.visible = t > w.fall.first - .5; h.at(t); const dn = t > FALL.t0 + .6; if (dn !== ex_.dn) { ex_.dn = dn; for (const b of w.boxes) b.dead = dn }
    { const k = h.haze(t, S.cam.position), [p, c, v] = this.fog0; G.uFogP.value.set(lerp(p.x, .036, k), lerp(p.y, .002, Math.min(1, k * 3)), p.z, p.w); G.uFogC.value.set(.40, .365, .31, Math.min(1, k * 1.6) * .92); G.uVolP.value.copy(v).multiplyScalar(1 - k * .8); ex_.haze = k }
  },
  menu(t, cam) { cam.position.set(-20, height(-20, 92) + 1.7, 92); cam.lookAt(60, 20, -20); cam.fov = 60 }, tick() { }
};
void T; void G; void cast; void mk; void A; void pbr; void W; void addBox; void V; void lerp; void sstep; void TAU; void S; void PI;
