// Six satchel charges wired along the beach. You choose when; the marker says how many men are standing on it.
import * as T from 'three'; import { S, TEXAS } from './state.js'; import { cast } from './gl.js'; import { A, pbr } from './assets.js'; import { boxGeo, W } from './world.js'; import { height } from './terrain.js'; import * as FX from './fx.js'; import * as M from './men.js'; import { playD } from './audio.js'; import { mine } from './score.js'; import { R, clamp } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z); export const RAD = 10.5;
export class Charges {
  constructor(scene, wired = true) {
    this.scene = scene; this.list = []; this.t = 0; this.sel = null; const ol = pbr({ c: [.16, .165, .095], r: .8, sandy: .8 }), wd = pbr({ c: [.36, .28, .19], r: .8 }), rd = pbr({ c: [.55, .07, .03], r: .7, side: T.DoubleSide }), bx = (x, y, z, a, b, c, r = 0, t = 0) => ({ m: new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(t, r, 0)), V(1, 1, 1)), s: [a, b, c] });
    const g1 = boxGeo([bx(-.13, .05, 0, .11, .075, .16, .1), bx(.13, .04, .03, .11, .075, .16, -.2), bx(0, .15, .01, .11, .055, .15, .3)]), g2 = boxGeo([bx(.42, .40, .1, .014, .46, .014, .3, .06)]), g3 = boxGeo([bx(.55, .74, .1, .13, .075, .003, .1), bx(0, .155, .01, .114, .058, .02, .3)]);
    for (const [x, z] of !wired ? [] : [[-128, -34], [-60, -40], [-4, -30], [33, -52], [82, -38], [142, -32]]) { const y = height(x, z), o = new T.Group(); o.userData.keep = 1; for (const [g, m] of [[g1, ol], [g2, wd], [g3, rd]]) { const k = new T.Mesh(g, m); o.add(k); cast(k, 1) } o.position.set(x, y, z); o.rotation.y = R() * 6; scene.add(o); this.list.push({ p: V(x, y, z), o, live: true, n: 0 }) }
  }
  left() { return this.list.filter(c => c.live).length }
  tick(dt) { this.t -= dt; if (this.t > 0) return; this.t = .15; for (const c of this.list) { if (!c.live) continue; c.n = 0; for (const s of M.teams[TEXAS]) if (Math.hypot(s.pos.x - c.p.x, s.pos.z - c.p.z) < RAD * .82) c.n++; for (const v of W.dyn) if (v.alive && v.team === TEXAS && Math.hypot(v.pos.x - c.p.x, v.pos.z - c.p.z) < RAD) c.n += 3 } this.pick() }
  /** the one you are looking toward; failing that, whichever has the most men on it */
  pick() { const c = S.cam, e = c.matrixWorld.elements; let b = null, m = -1e9; for (const q of this.list) { if (!q.live) continue; const dx = q.p.x - c.position.x, dz = q.p.z - c.position.z, l = Math.hypot(dx, dz) || 1, f = Math.hypot(e[8], e[10]) || 1, a = (-e[8] * dx - e[10] * dz) / l / f, k = (a > .88 ? a * 8 : a > .5 ? a : -4) + q.n * .55; if (l < 330 && k > m) { m = k; b = q } } return this.sel = m > -2 ? b : null }
  blow(c = this.sel) {
    if (!c?.live) return; c.live = false; c.o.visible = false; this.sel = null; const p = c.p.clone(), by = mine('charge'); FX.explosion(p, 2.05); for (let i = 0; i < 3; i++) { const a = i * 2.1 + R(), q = V(p.x + Math.cos(a) * 5, 0, p.z + Math.sin(a) * 5); q.y = height(q.x, q.z); S.battle.after(.05 + i * .07, () => FX.explosion(q, 1.15)) } playD('explosion_big', p, 10, R.r(.78, .86), 1600, 90); FX.trauma.v = Math.min(1, FX.trauma.v + clamp(1 - p.distanceTo(S.cam.position) / 160, 0, .8)); for (const v of W.dyn.slice()) if (v.alive && Math.hypot(v.pos.x - p.x, v.pos.z - p.z) < RAD + 3) v.damage(v.kind === 'APC' ? 400 : 260, p, by); M.blast(p, RAD * 1.25, 300, by); this.t = 0;
  }
}
