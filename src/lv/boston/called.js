// Who gave the guns that address. Half a minute of the same battle, seen from the gold dome of the State House: a man with a good glass, four guns on the Common, and a tower with people of his own in it.
// Nobody plays this (cut.js shows it). It is there to answer one question, and then the street has the word again.
import * as T from 'three'; import { S, CAPE } from '../../state.js'; import * as C from '../../crowd.js'; import * as FX from '../../fx.js'; import * as AU from '../../audio.js'; import { cast, uncast } from '../../gl.js'; import { pbr } from '../../assets.js'; import { palm } from '../../grasp.js'; import { device } from '../../dark/glass.js'; import { BOY, CUPOLA, ZC, pol, sh } from './perch.js'; import { O, CR, cradle } from './story.js'; import { FALL, FH, skin } from './plan.js'; import { guns } from '../../drive/howitzer.js'; import { R, clamp, lerp, sstep } from '../../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), NC = 'Capt. Doane', EL = 'Pvt. Eldredge', MA = 'Maj. Alden', NG = 'The guns', NELL = 'Nell', LY = CUPOLA.y + .035;
/** a place up there: x towards the tower, y from the boards, z towards the Common */ const B = (x, y, z, o) => sh(x, LY + y, ZC + z, o);
/** where the shells go in */ const HIT = FALL.hits.map(([t, s, i, f]) => { const [x, z, y] = skin(s, i); return { t, p: O(x + Math.sin(y) * .8, f * FH + 2, z + Math.cos(y) * .8), n: O(x + Math.sin(y) * 9, f * FH + 2, z + Math.cos(y) * 9) } });
let doc = null, boy = null, box = null, gs = null, ex = null, pp = null; const lens = V(), UP = V(0, 1, 0), d0 = V();
/** the thing he looks through, with the small red eye it gets when he presses the button */ const thing = () => { if (box) return box; box = device(); const m = box.dot = new T.Mesh(new T.CircleGeometry(.0150, 28), pbr({ c: [.42, .020, .014], r: .42, spec: .5, still: 1, e: [0, 0, 0] })); m.position.set(.040, .018, -.0975); m.rotation.y = Math.PI; m.frustumCulled = false; box.add(m); return box };
/** how brightly that burns */ const glow = k => { for (const m of [box.dot, box.btn]) m?.material.uniforms.em.value.set(30 * k, .8 * k, .45 * k) };
/** once, while somebody is still fighting: everything up there and every program it needs */
const prep = () => pp ||= (async () => { S.lv.perch(); const g = new T.Group(); g.visible = false; g.position.y = -90; g.add(thing()); S.scene.add(g); if (S.warm) await S.pipe.prewarm(S.cam, S.vmc, () => { }, 2); S.scene.remove(g); box.removeFromParent() })().catch(e => { console.warn('not prepared', e) });
/** his two hands on it, one on each side, as one holds a pair of big binoculars (palm: where the fingers point and where the palm looks, as he sees it) */ const GRIP = [1, -1].map(m => ({ m, d: V(-.16 * m, .30, -.94).normalize(), n: V(-.96 * m, -.06, .16) }));
function stage(on) {
  S.lv.perch().stage(on); const X = S.rw?.extras; if (!on) { const i = X?.indexOf(ex) ?? -1; if (i >= 0) X.splice(i, 1); ex = null; for (const b of [doc, boy]) b?.release(); if (box) { glow(0); box.removeFromParent(); box.traverse(o => { if (o.isMesh) uncast(o) }) } doc = boy = gs = null; return }
  const wear = { pack: false, nvg: false, open: true, nogun: true, live: true }; doc = new C.Body(CAPE); Object.assign(doc, wear, { hd: 1, pos: B(.77, 0, -.34), yaw: -1.439 }); doc.reach = GRIP.map(q => ({ p: V(), k: 1, left: q.m < 0, pose: 'grip', el: [.50 * q.m, -.84, .10], q: palm(q.d.toArray(), q.n.toArray(), q.m < 0) })); doc.play('film', 0);
  boy = new C.Body(CAPE); Object.assign(boy, wear, { hd: 3, pos: pol(BOY.a, BOY.r, LY), yaw: BOY.yaw }); boy.play('call', 0); for (const b of [doc, boy]) b.step(.1); X?.push(ex = { tick: (dt, K) => { for (const b of [doc, boy]) if (b) K.push({ b }) } }); S.scene.add(thing()); box.traverse(o => { if (o.isMesh) cast(o, 1) }); hold(); gs = (S.rw?.cars?.l || []).filter(g => g.kind === 'gun'); if (!gs.length) gs = guns(); /* the one in the middle of the picture first */ gs = gs.slice().sort((a, b) => Math.hypot(a.p.x + 126, a.p.z - 92) - Math.hypot(b.p.x + 126, b.p.z - 92))
}
/** the glass is where his eyes are, and his hands are where the glass is */ const hold = () => { const s = Math.sin(doc.yaw), c = Math.cos(doc.yaw); box.position.set(doc.pos.x - s * .25, doc.pos.y + 1.675, doc.pos.z - c * .25); box.rotation.set(0, doc.yaw, 0); lens.set(.040, .018, -.10).applyAxisAngle(UP, doc.yaw).add(box.position); for (const [i, q] of GRIP.entries()) doc.reach[i].p.set(.128 * q.m, -.010, .012).addScaledVector(q.d, -.088).addScaledVector(q.n, -.030).applyAxisAngle(UP, doc.yaw).add(box.position) };
const live = (t, dt) => { for (const b of [doc, boy]) b?.step(dt); if (doc) hold(); for (const g of gs || []) g.tick(dt); void t };
/** the light on the tower: thin, red, and one sees it where there is dust in the air */ const light = (p, k = 1) => { const u = d0.copy(p).sub(lens).normalize(); /* a beam is drawn bright at its far end: so the near end of this one has one of its own, the other way round */ FX.beam(lens.x + u.x * 16, lens.y + u.y * 16, lens.z + u.z * 16, lens.x - u.x * .22, lens.y - u.y * .22, lens.z - u.z * .22, .012, [9 * k, .36 * k, .2 * k], .9 * k, .10); FX.beam(lens.x, lens.y, lens.z, p.x, p.y, p.z, .03, [7 * k, .30 * k, .18 * k], .6 * k, .10); FX.light(p.x, p.y, p.z, [1, .10, .05], 26 * k, 14, .06) };
const fire = (i, f) => { const g = gs[i]; if (!g) return; g.kick = 1; g.blow(); AU.shot('tank_shot', .82); AU.play('explosion_big', -6, R.r(.78, .84)); f.shake = 1 };
const boom = (h, f, k = 1) => { FX.explosion(h.p, 2.1, { nodig: true, w: .1 }); const d = h.n.clone().sub(h.p).normalize(); for (let j = 0; j < 9; j++) FX.puff('burst', h.p.x + R.r(-3, 3), h.p.y + R.r(-2, 2), h.p.z + R.r(-3, 3), { life: R.r(3, 6), size: [3, R.r(9, 15)], col: [.36, .33, .29], alpha: .6, vel: [d.x * R.r(2, 12), R.r(-1, 4), d.z * R.r(2, 12)], drag: 1.2, wind: .6, rot: R() * 6, f0: 4, fout: .5 }); AU.play3('explosion_big', h.p, 9 * k, R.r(.74, .84), 1600, 120); f.shake = Math.max(f.shake, .35 * k) };
const TWR = O(0, 62, 0), P = (...v) => v.flatMap(q => typeof q === 'number' ? [q] : [q.x, q.y, q.z]);
/** a place by the cradle: x along it, y from its boards, z away from the wall */ const at_ = (t, x, y, z) => { const c = cradle(t).pos, v = O(CR.x + x, 0, CR.z + z); v.y = c.y + y; return v };
/** a place in front of where a shell comes in: away from the wall, to the side, up */ const by = (h, n, u, y) => { const d = h.n.clone().sub(h.p).setY(0).normalize(); return h.p.clone().addScaledVector(d, n).add(V(-d.z * u, y, d.x * u)) };
const BACK = [B(-1.34, 1.70, .16), B(-1.22, 1.68, .13)];
export default {
  stage, prep, amb: [['battle_loop', -17], ['wind_loop', -20]], back: 1.6, kit: { B, O, CR, cradle, HIT, boom, fire, light, glow, live, at_, by, get doc() { return doc }, get boy() { return boy }, get box() { return box }, get gs() { return gs } },
  shots: [
    // she still asks her question; then the dome, and how far her lens goes in
    { at: 203, T: 6.6, hand: .25, cam: [P(0, V(-78, 19, -6), V(-127, 50, -92), 37), P(.34, V(-78, 19, -6), V(-129, 54, -94), 31), P(.68, V(-78, 19, -6), B(.50, 1.42, -.2), 2.1), P(1, V(-78, 19, -6), B(.56, 1.42, -.2), 1.75)], say: [[2.55, NELL, 'There. Captain Doane. The man with the bus.']], tick: live },
    // over his shoulder: the tower, and what comes from its roof
    { at: 211, T: 4.3, hand: .7, cam: [P(0, BACK[0], V(107, 72, -129), 44), P(1, BACK[1], V(107, 70, -129), 40)], say: [[.15, MA, 'They are calling it down on the Common. I lose a gun every minute.']], tick: live },
    // the guns, and how it looks there
    { at: 216.5, T: 3.1, hand: 1, cam: [P(0, V(-93, 9.1, 128), V(-125, 9.2, 92), 48), P(1, V(-95, 9.0, 126), V(-126, 9.4, 92), 46)], say: [[.1, MA, 'How many of ours are up there?'], [2.05, NC, 'Thirteen.']], tick(t, dt, f) { live(t, dt); if (!f.m1 && t > .5) { f.m1 = 1; const p = V(-113.6, 7.3, 117); FX.explosion(p, 1.5, {}); AU.play3('explosion_big', p, 7, 1, 900, 60); f.shake = 1 } } },
    // the light goes on
    { at: 224, T: 2.9, hand: .5, cam: [P(0, B(2.02, 1.60, .66), B(.98, 1.57, -.32), 33), P(1, B(1.94, 1.60, .58), B(.98, 1.58, -.32), 29)], say: [[.1, NG, 'Show me.']], tick(t, dt, f) { live(t, dt); if (t > 1.0) { const k = Math.min(1, (t - 1) * 5); glow(k); light(HIT[1].p, k); FX.light(lens.x + .12, lens.y, lens.z, [1, .12, .06], 1.1, 1.6, .05); if (!f.m2) { f.m2 = 1; AU.play('ui_tick', -4, .7) } } } },
    // all four of them
    { at: 229, T: 3.3, hand: .9, cam: [P(0, V(-137, 8.3, 95), V(-121, 12.2, 88), 53), P(1, V(-136.5, 8.35, 94.6), V(-121, 12.8, 88), 49)], say: [[2.35, EL, 'There are six more on the cradle. They are still going up.']], tick(t, dt, f) { live(t, dt); [.35, .95, 1.5, 2.1].forEach((a, i) => { if (t > a && !f['g' + i]) { f['g' + i] = 1; fire(i, f) } }) } },
    // the last ones are still going up in the cradle
    { at: 250.4, T: 2.5, hand: .5, cam: t => { const a = at_(250.4 + t, -9, -2.2 + t * .2, 7.2), b = at_(250.4 + t, .4, 1.1, 0); return [a.x, a.y, a.z, b.x, b.y, b.z, 42] }, tick: live },
    // when it hits
    { at: 252.9, T: 2.9, hand: .8, cam: [P(0, by(HIT[3], 24, 9, -5), by(HIT[3], 0, 0, 5), 58), P(1, by(HIT[3], 25, 9, -5.4), by(HIT[3], 0, 0, 9), 62)], tick(t, dt, f) { live(t, dt); light(HIT[3].p, .8); if (!f.h1 && t > .35) { f.h1 = 1; boom(HIT[3], f, 1.6); f.shake = 1 } } },
    // and then it goes
    { at: 299.4, T: 6.0, hand: .6, cam: [P(0, BACK[0], V(107, 66, -129), 48), P(1, B(-1.42, 1.72, .18), V(107, 54, -129), 54)], tick(t, dt, f) { live(t, dt); if (!f.c1 && t > .5) { f.c1 = 1; AU.play3('collapse', TWR, 8, .62, 2400, 190); AU.play3('groan', TWR, 8, .7, 2000, 160) } f.shake = Math.max(f.shake, .12 * sstep(.6, 2.5, t)) } },
    // she stops it there
    { T: 2.9, v: 0, st: '❚❚ PAUSE', hand: 0, cam: [P(0, B(-1.42, 1.72, .18), V(107, 54, -129), 54)], on() { AU.play('tape_stop', -3); AU.tapeHush(.2) }, say: [[.45, NELL, 'He put the light on it himself.']] }
  ]
};
void clamp; void lerp;
