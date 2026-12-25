// Barrels. The red ones are full of fuel: a bullet makes a hole that spits burning fuel, and after a few more, or a few seconds, the whole barrel goes up and takes
// what stands next to it along. The blue ones are full of water: they spout from every hole until they are empty.
import * as T from 'three'; import { S } from './state.js'; import { A } from './assets.js'; import * as WD from './world.js'; import { W, hit } from './world.js'; import { crater } from './terrain.js'; import * as FX from './fx.js'; import * as RB from './rubble.js'; import { play3, playD, loop3 } from './audio.js'; import { Hull, wire } from './cars.js'; import { D } from './ruin.js'; import { R, TAU, clamp } from './util.js'; import * as M from './men.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), NIL = V(1e-4, 1e-4, 1e-4), RED = 'Barrel_01', BLUE = 'barrel_03', PAINT = [.42, .028, .020], STEEL = [.10, .16, .24];
export const drums = [];
export class Drum extends Hull {
  /** id, where it stands; own: a model of its own, if it is not one of the many drawn together */
  constructor(id, M, own) {
    const e = M.elements, x = e[12], y = e[13], z = e[14], sc = Math.hypot(e[0], e[1], e[2]), bb = A.models[id].bb, h = bb[4] * sc, r = bb[3] * sc, b = (own ? [] : WD.boxesAt(x, z) || []).find(q => !q.ref && Math.hypot(q.x - x, q.z - z) < .3 && Math.abs(q.y - y - h / 2) < .6) || WD.addBox(x, y + h / 2, z, r * .94, h / 2, r * .94, 0, 'hard'), M0 = M.clone(); let on = true;
    super({ p: V(x, y + h * .45, z), bx: () => b, quick: true, big: 1.2, hp: id === RED ? 7 : 12, tank: own || { get visible() { return on }, set visible(v) { if (v === on) return; on = v; if (v) M.copy(M0); else M.scale(NIL); WD.touch(id) } } });
    Object.assign(this, { red: id === RED, x, y, z, r, h, holes: [], run: 0 }); b.ref = this; drums.push(this)
  }
  /** a round takes 2 (a sniper's 5, the big fifty 38); any explosion close enough to feel is the end of it, a moment later, so that a row of them goes off like a string of firecrackers */
  damage(n, from, by) { if (this.dead) return; if (n < 24) { super.damage(n, from, by); return } if (by?.mine) this.by = by; this.hp = 0; const f = R.r(.10, .38); this.fuse = this.fuse < 0 ? f : Math.min(this.fuse, f) }
  /** a round went in: out it comes, sideways, burning */
  hit() {
    const p = hit.p, k = this.holes; if (hit.ref !== this || this.hp <= 0 || k.length > 5 || k.some(o => o.at.distanceToSquared(p) < 1e-6)) return; const n = V(p.x - this.x, 0, p.z - this.z); if (n.lengthSq() < 1e-6) n.set(1, 0, 0); n.normalize();
    k.push({ at: p.clone(), p: V(this.x + n.x * this.r, clamp(p.y, this.y + .06, this.y + this.h - .04), this.z + n.z * this.r), n, t0: D.t, k: 0 }); if (!this.red) return;
    this.fuse = this.fuse < 0 ? R.r(3.4, 5) : Math.max(.3, this.fuse - 1.3); M.scare(this.p, 7.8, this.fuse, [['get_away_from', 'fuel_its_going'], ['get_away_from', 'its_gonna_blow']]);
    if (k.length === 1) FX.fire(V(this.x + n.x * 1.05, this.y + .06, this.z + n.z * 1.05), .20, { life: 7, flame: 1, ns: 1 })
  }
  live(dt) {
    const k = this.holes; if (!k.length) { this.quiet(); return } const d = S.cam.position.distanceTo(this.p), full = 1 - clamp(this.run / (this.red ? 60 : 11), 0, 1); this.run += dt * k.length; (this.snd ||= loop3('hiss', this.red ? -7 : -13, 5, 70)).at(this.p); if (this.red && this.fuse >= 0 && this.fuse < .85 && !this.sang) { this.sang = true; play3('whine', this.p, 0, 1.5, 90, 8) } if (d > 140) return;
    for (const o of k) {
      if ((o.k -= dt) > 0) continue; o.k = this.red ? .05 : .035; const { p, n } = o, v = this.red ? R.r(3, 4.6) : 1 + 2.4 * full;
      if (this.red) { FX.puff('flame', p.x + n.x * .10, p.y, p.z + n.z * .10, { life: R.r(.30, .55), size: [.10, R.r(.5, .85)], col: [.05, .045, .04], heat: 1.05, vel: [n.x * v, R.r(.1, .9), n.z * v], drag: 1.6, rot: R() * TAU, f0: R.i(0, 12), f1: R.i(44, 60), alpha: .9 }); for (let i = 0; i < 2; i++) FX.beam(0, 0, 0, 0, 0, 0, .012, [9, 3.4, .9], 1, R.r(.25, .6), { sk: 1, x: p.x, y: p.y, z: p.z, vx: n.x * v * 1.2 + R.r(-.5, .5), vy: R.r(-.2, 1.2), vz: n.z * v * 1.2 + R.r(-.5, .5) }); if (d < 50 && o === k[0]) FX.light(p.x + n.x * .5, p.y + .1, p.z + n.z * .5, [1, .5, .18], R.r(7, 13), 8, .1) }
      else if (full > .02) { for (let i = 0; i < 3; i++) FX.beam(0, 0, 0, 0, 0, 0, .007, [.55, .66, .72], .8, R.r(.25, .5), { sk: 1, x: p.x, y: p.y, z: p.z, vx: n.x * v + R.r(-.12, .12), vy: R.r(-.1, .3), vz: n.z * v + R.r(-.12, .12) }); if (R() < .3) FX.puff('puff', p.x + n.x * v * .3, this.y + .06, p.z + n.z * v * .3, { life: .5, size: [.10, .5], col: [.78, .82, .85], alpha: .28, vel: [n.x, .4, n.z], drag: 2, rot: R() * TAU, f0: 8 }) } else this.quiet()
    }
  }
  quiet() { this.snd?.stop(); this.snd = null }
  go() { if (this.red) { super.go(); return } this.dead = true; this.t0 = D.t; FX.water(this.x, this.z, 1.5, this.y); FX.water(this.x + .3, this.z - .2, 1.1, this.y); playD('splash_big', this.p, 0, 1.3, 160, 14); play3('impact_metal', this.p, 4, .55, 160, 14); this.boom() }
  /** what is left of it: the shell, thrown up and turning over, and the lid in pieces */
  boom() {
    this.tank.visible = false; this.bx().dead = true; this.quiet(); const c = V(this.x, this.y + this.h * .7, this.z), a = R() * TAU, col = this.red ? [.05, .038, .032] : STEEL;
    RB.one('drum', c, V(Math.cos(a) * .35, 1, Math.sin(a) * .35), this.red ? R.r(9, 13) : R.r(3, 4.5), col, 1, 1); for (let i = 0; i < (this.red ? 6 : 3); i++) RB.one('metal', c, V(R.r(-1, 1), R.r(0, 1), R.r(-1, 1)), this.red ? 9 : 4, this.red && i % 2 ? col : this.red ? PAINT : STEEL, [R.r(.3, .7), 1, R.r(.25, .5)], .6);
    if (this.red) { FX.fire(V(this.x, this.y + .1, this.z), .42, { life: R.r(9, 15), flame: 1 }); if (!W.hard && !W.floors) crater(this.x, this.z, 1.7, .001, .9) }
  }
  back() { this.tank.visible = true; this.bx().dead = false; this.empty() }
  empty() { this.holes.length = 0; this.run = 0; this.sang = false; this.quiet() }
  whole() { super.whole(); if (!this.dead) this.empty() }
  /** the clock runs back: holes close again */
  undo() { const k = this.holes; if (!k.length || this.dead) return; for (let i = k.length - 1; i >= 0; i--) if (k[i].t0 > D.t) k.splice(i, 1); if (!k.length) { this.hp = this.hp0; this.fuse = -1; this.by = null; this.empty() } }
}
/** every barrel that stands upright in this place */
export function adopt() { if (S.lv?.peace) return; let n = 0; for (const id of [RED, BLUE]) for (const M of WD.inst.get(id) || []) { const e = M.elements; if (e[5] / Math.hypot(e[4], e[5], e[6]) > .85 && Math.hypot(e[0], e[1], e[2]) > .3) { new Drum(id, M); n++ } } if (n) wire(); return n }
