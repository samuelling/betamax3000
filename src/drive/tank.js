// Sixty tons with somebody in it, or nobody. What the tracks do to it, how the turret comes round, what happens when the gun goes, and where the shell ends.
import * as T from 'three'; import { S } from '../state.js'; import * as WD from '../world.js'; import { W, ray, hit } from '../world.js'; import * as TR from '../terrain.js'; import * as FX from '../fx.js'; import * as AU from '../audio.js'; import * as M from '../men.js'; import { D, touch } from '../ruin.js'; import { mine } from '../score.js'; import { buzz } from '../pad.js'; import { Mover } from './mover.js'; import { Rig } from './rig.js'; import { Prints } from './prints.js'; import { Crew } from './crew.js'; import { HALF, TRK, MUZ, COAX, HATCH, TOP, RING, EYE, SIGHT, BAR } from './armour.js'; import { R, clamp, lerp, move, angd, TAU } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), a3 = V(), q1 = new T.Quaternion(), UP = V(0, 1, 0), PI = Math.PI;
export const SPEC = { hw: HALF[0], hl: HALF[1], top: 2.2, t: 62, tx: TRK.x, climb: .95, ford: 1.25, dive: .0105, sway: .006, slip: 9, rough: 1, sus: [46, 4.6],
  feet: [[-3.72, .62], [-3.0, .34], [-2.42, 0], [-1.28, 0], [0, 0], [1.05, 0], [2.14, 0], [2.9, .34], [3.4, .60]],
  rings: [[-.98, -2.98, .86], [.98, -2.98, .86], [0, -3.0, .84], [-.98, -1.5, .86], [.98, -1.5, .86], [-.98, 0, .86], [.98, 0, .86], [-.98, 1.5, .86], [.98, 1.5, .86], [-.98, 2.95, .86], [.98, 2.95, .86], [0, 2.95, .84]],
  boxes: [[0, 1.05, 0, 1.80, .62, 3.80], [0, 2.05, .35, 1.50, .38, 1.75]] };
/** how fast it goes, forwards and back; how fast it turns on the spot; how fast the turret comes round; how long the loader takes; how many rounds a second beside the gun */
export const DO = { top: 12.5, back: 5.6, turn: .78, slew: .98, lift: .55, load: 4.4, rate: 11, up: .36, dn: -.165, shell: 460, muz: MUZ, /** his eyes in the hatch, the gunner's glass, how far it brings things near, the rail his hands are on; from outside: how high up and how far back */ eye: EYE, sight: SIGHT, zoom: [5, 12], bar: BAR, hatch: HATCH, high: 3.1, far: 9.2 };
export const shells = [];
export class Tank extends Mover {
  constructor(scene, x, z, yaw, o = {}) {
    super(SPEC); this.kind = 'Tank'; this.tk = 'tank'; this.side = this.team = o.side ?? 0; this.armour = true; this.hp = this.hp0 = o.hp ?? 1000; this.o = o; this.rig = new Rig(scene, this.side, o.n ?? 0); this.g = this.rig.g; this.prints = new Prints(scene, TRK.x, TRK.w); this.ty = 0; this.ep = 0; this.wt = 0; this.we = 0; this.rec = 0; this.load = 0; this.cool = 0; this.on = false; this.exT = 0; this.shots = 0; this.reset(x, z, yaw, o.y); this.t0 = D.t; W.dyn.push(this)
  }
  get D() { return DO } get wid() { return 'tank' + this.side } joints() { const y = this.ty, r = RING; return { turret: new T.Matrix4().makeTranslation(...r).multiply(new T.Matrix4().makeRotationY(y)).multiply(new T.Matrix4().makeTranslation(-r[0], -r[1], -r[2])) } }
  more() { return [this.ty, this.ep, this.rec] } rest([ty = 0, ep = 0, rec = 0]) { this.ty = ty; this.ep = ep; this.rec = rec; this.wt = this.we = 0 }
  /** Rifles and hand grenades do nothing to it */
  damage(a, from, by, how) { if (!this.alive || this.safe) return; if (a < 30 || how === 'frag' || by?.how === 'frag') { if (by?.mine) S.hud.shrug(); return } this.hp -= a; this.hurt?.(a, from, by); if (this.hp <= 0) { this.alive = false; this.destroy?.(from, by) } }
  // ---------------------------------------------------------------- driving
  /** o: gas -1..1, turn -1..1 (to the right), at: a point to aim at (or nothing: the turret stays as it is) */
  tick(dt, o) {
    if (!this.alive) return; if (o) {
      const n = Math.max(1, Math.ceil(dt / .0085)), h = dt / n, x0 = this.p.x, z0 = this.p.z; for (let i = 0; i < n; i++) { if (!o.rail) this.push(h, o); else { this.v = o.rail.v; this.gas = Math.min(1, Math.abs(o.rail.v) / 6); this.step(h, 0, o.rail.w, 99) } } if (o.rail) this.set_(o.rail); this.meet(dt); if (o.rail) this.set_(o.rail); else { this.wade(x0, z0); this.bound() } this.mow(dt); if (o.at) this.aim(o.at, dt)
    } else if (Math.abs(this.v) + Math.abs(this.w) + Math.abs(this.vp) + Math.abs(this.sp) + Math.abs(this.sh) + Math.abs(this.vr) > .002 || this.lieT-- < 0) { /* it stands, and somebody may take the ground from under it */ this.lieT = 20; const n = Math.max(1, Math.ceil(dt / .0085)); for (let i = 0; i < n; i++) this.push(dt / n, { gas: 0, turn: 0 }) }
    this.rec = this.recT > 0 ? this.recoil(dt) : 0; if (this.load > 0) { this.load -= dt; if (this.load <= 0) { this.load = 0; this.loaded?.() } } if (this.cool > 0) this.cool -= dt; this.place(); this.show(dt); this.trail(dt); this.note()
  }
  /** exactly there, whatever stands in the way (a story that has been written) */ set_(r) { this.p.x = r.x; this.p.z = r.z; this.yaw = r.yaw; this.v = r.v; this.held = 0 }
  push(h, o) {
    const v = this.v, q = Math.abs(v), t = clamp(o.turn || 0, -1, 1), g = clamp(o.gas || 0, -1, 1); this.gas = move(this.gas, Math.abs(g), h * 2.6); this.tn = move(this.tn || 0, t, h * 4.2); const top = (g < 0 ? DO.back : DO.top) * (o.top || 1) * (1 - .30 * Math.abs(this.tn)); let a = 0;
    if (g && (v * g >= -.05)) a = Math.sign(g) * 3.4 * this.gas * Math.pow(Math.max(0, 1 - q / top), .55) - (q > top ? Math.sign(v) * 2.2 : 0); else if (g) a = -Math.sign(v) * 6.4 * this.gas; else a = -Math.sign(v) * Math.min(q / h * .5, 1.5 + q * .16); if (o.stop) a = -Math.sign(v) * Math.min(q / h * .6, 7.5); a += -G_ * Math.sin(this.gp) * (Math.abs(this.gp) > .10 || q > .2 || g ? .62 : 0); if (this.gp * Math.sign(g || v) > .62) a -= Math.sign(g || v) * 5; a -= Math.sign(v) * Math.abs(this.tn) * q * .14;
    this.step(h, a, -this.tn * lerp(DO.turn, .46, Math.min(1, q / DO.top)) * (g < -.1 && q > .4 ? 1 : 1), 2.1 + (t ? 0 : 1.6)); if (!g && !o.turn && Math.abs(this.v) < .04 && Math.abs(this.gp) < .35) this.v = 0
  }
  /** where the turret would have to look, and how far it gets in this time. The gun keeps its place in the world while the hull turns under it */
  aim(p, dt, k = 1) {
    const g = this.rig.gu; a1.copy(p).sub(a2.setFromMatrixPosition(g.matrixWorld)); a1.applyQuaternion(q1.copy(this.g.quaternion).invert()); const y = Math.atan2(-a1.x, -a1.z), e = clamp(Math.atan2(a1.y, Math.hypot(a1.x, a1.z)), this.D.dn, this.D.up), dy = angd(this.ty, y), de = e - this.ep, S1 = this.D.slew * k, S2 = this.D.lift * k; this.wt = move(this.wt, clamp(dy * 9, -S1, S1), dt * (Math.abs(dy) < .06 ? 30 : 3.4)); this.we = move(this.we, clamp(de * 10, -S2, S2), dt * 12); let s = this.wt * dt; if (Math.abs(s) > Math.abs(dy) && s * dy > 0) { s = dy; this.wt = 0 } this.ty = angd(0, this.ty + s); let r = this.we * dt; if (Math.abs(r) > Math.abs(de) && r * de > 0) r = de; this.ep += r; /* over the engine it cannot look down */ const back = Math.max(0, Math.abs(this.ty) - 2.35) / .8; this.ep = Math.max(this.ep, lerp(this.D.dn, .02, Math.min(1, back))); this.off = Math.hypot(dy, de)
  }
  /** where the muzzle is, and which way the shell goes */ bore(o = {}) { const m = this.rig.gu.matrixWorld, e = m.elements; o.p = V(0, 0, this.D.muz).applyMatrix4(m); o.d = V(-e[8], -e[9], -e[10]).normalize(); return o }
  recoil(dt) { const T_ = .95; this.recT = Math.max(0, this.recT - dt); const u = 1 - this.recT / T_; return u < .055 ? u / .055 : Math.pow(1 - (u - .055) / .945, 1.7) }
  show(dt) { const r = this.rig; r.tu.rotation.y = this.ty; r.gu.rotation.x = this.ep; r.tube.position.z = this.rec * .36; this.wheels(); r.run(this.tl, this.tr, dt); const d = S.cam.position.distanceTo(this.p); r.near(d); this.crew?.tick(dt, this.face_) }
  /** somebody stands in the hatch, or nobody. yaw: where he looks */ man(on, yaw) { if (on && !this.crew) this.crew = new Crew(this, { hd: this.o.n }); this.crew?.show(on); this.face_ = yaw }
  /** every wheel stands on its own bit of ground */
  wheels() { const { feet, tx } = SPEC, up = this.rig.up, sl = Math.tan(this.P + this.sp), rl = Math.tan(this.Q + this.sr); for (let k = 0; k < 2; k++) for (let i = 0; i < 7; i++) { const z = TRK.wheel[i], j = i === 0 ? 2 : i === 6 ? 6 : -1; let h; if (j >= 0) h = this.hh[k][j] + feet[j][1]; else { let a = 2; while (feet[a + 1][0] < z) a++; const u = (z - feet[a][0]) / (feet[a + 1][0] - feet[a][0]); h = lerp(this.hh[k][a], this.hh[k][a + 1], u) } up[k][i] = h - (this.y + this.sh - sl * z + rl * (k ? tx : -tx)) } }
  // ---------------------------------------------------------------- what one sees of it from outside
  trail(dt) {
    const q = Math.abs(this.v) + Math.abs(this.w) * 1.2, near = S.cam.position.distanceTo(this.p); this.prints.tick(this, q > .02); if (near > 260) return; if (q > .7 && (this.dustT -= dt) <= 0) { this.dustT = .055; const s = R() < .5 ? -1 : 1, z = (this.v < 0 ? -1 : 1) * R.r(1.8, 3.6), p = this.out(s * R.r(1.2, 1.8), .15, z, a1), hard = W.hard || TR.kind(p.x, p.z) === 1, c = W.dustC || [.52, .45, .35], k = Math.min(1, q / 9); FX.puff('puff', p.x, p.y + .2, p.z, { life: R.r(1.6, 3.4), size: [1.1, R.r(3.6, 6.4)], col: c, alpha: (hard ? .045 : .15) * (.3 + k), vel: [-this.fx * this.v * .15 + R.r(-.8, .8), R.r(.3, 1.3) * (1 + k), -this.fz * this.v * .15 + R.r(-.8, .8)], drag: 1.5, wind: .9, rot: R() * TAU, fin: .22, fout: .6, f0: 5, f1: 50 }); if (!hard && q > 3 && R() < .4) FX.puff('dirt', p.x, p.y - .1, p.z, { life: .7, size: [.5, 1.1], col: c.map(v => v * .6), anchor: 0, alpha: .7, f0: 8, f1: 52 }) }
    if (this.on && (this.exT -= dt) <= 0) { const k = this.gas; this.exT = lerp(.22, .06, k); const p = this.out(R.r(-.7, .7), 1.4, 3.95, a1), b = 1 - k; FX.puff('puff', p.x, p.y, p.z, { life: R.r(.8, 1.7), size: [.35, 1.5 + k], col: [.10 + .16 * b, .10 + .155 * b, .10 + .15 * b], alpha: .07 + .20 * k * k, vel: [-this.fx * R.r(2, 5), R.r(.4, 1.2), -this.fz * R.r(2, 5)], drag: 2, wind: .9, rot: R() * TAU, f0: 6 }) }
  }
  landed(v) { super.landed(v); if (this.p.distanceTo(S.cam.position) < 80) AU.playD('tank_thud', this.p, clamp(v * 1.5, 0, 6), R.r(.9, 1.1), 240, 16); FX.shake(this.p, clamp(v * .08, 0, .5), 40); for (let i = 0; i < 8; i++) { const p = this.out(R.r(-1.8, 1.8), .2, R.r(-3.4, 3.4), a1); FX.dust(p.x, p.y, p.z, 1.8, .3, [R.r(-1.5, 1.5), R.r(.3, 1), R.r(-1.5, 1.5)]) } }
  bang(v, p) { AU.playD('tank_thud', p, clamp(v, 0, 6), R.r(.8, .95), 240, 16); FX.shake(this.p, clamp(v * .06, .05, .5), 40); if (this.mine) buzz('land', clamp(v / 5, .3, 1)) }
  crack(p) { if (this.mine) buzz('mag_in', 1); FX.shake(this.p, .10, 24); AU.play3('impact_wood', p, 1, R.r(.55, .75), 120, 10) } rammed(v) { FX.shake(this.p, .35, 40); if (this.mine) buzz('blast', .8) }
  // ---------------------------------------------------------------- the gun
  get ready() { return this.load <= 0 && this.alive }
  /** by: whose shell it is (mine: the player's) */
  fire(by = null, o = {}) {
    if (!this.ready) return false; const { p, d } = this.bore(), me = this.mine; this.load = o.load ?? DO.load; this.recT = .95; this.shots++; /* the whole of it goes back on its springs, whichever way it was looking */ const c = Math.cos(this.ty), s = -Math.sin(this.ty); this.kick(.62 * c, -.55 * s, .12); this.v -= .42 * c; this.w += .10 * s;
    if (me) { AU.shot('tank_shot', R.r(.97, 1.03)); FX.trauma.v = Math.min(1, FX.trauma.v + .85) } else { AU.playD('tank_shot', p, 13, R.r(.94, 1.04), 1600, 80); FX.shake(p, .8, 60) } this.flash(p, d); shells.push({ p: p.clone(), v: d.clone().multiplyScalar(DO.shell), t: 0, who: this, by: by || { how: 'tank', team: this.team }, o }); return true
  }
  flash(p, d) {
    const near = S.cam.position.distanceTo(p); FX.light(p.x + d.x * 1.5, p.y + d.y * 1.5 + .4, p.z + d.z * 1.5, [1, .62, .30], 900, 52, .16); for (let i = 0; i < 5; i++) FX.puff('spark', p.x + d.x * (i * .9 + .4), p.y + d.y * (i * .9 + .4), p.z + d.z * (i * .9 + .4), { life: R.r(.05, .09), size: [2.6 - i * .22, 4.4 - i * .4], col: [0, 0, 0], heat: 2, f0: R.i(0, 15), f1: null, fout: .7, alpha: 1.2, rot: R() * TAU }); for (let i = 0; i < 3; i++) FX.puff('fireball', p.x + d.x * (1 + i * 1.2), p.y + d.y * (1 + i * 1.2) - .6, p.z + d.z * (1 + i * 1.2), { life: R.r(.28, .42), size: [2.4 - i * .4, 3.4 - i * .5], col: [.10, .085, .07], anchor: .3, heat: 1.35, f0: 3, f1: 40, vel: [d.x * 9, d.y * 9 + .6, d.z * 9], drag: 4 }); if (near > 420) return;
    const sx = -d.z, sz = d.x; for (let i = 0; i < 20; i++) { const a = R.r(-1, 1), v = R.r(5, 26); FX.puff('puff', p.x + d.x * .5, p.y + d.y * .5, p.z + d.z * .5, { life: R.r(1.3, 3.6), size: [.6, R.r(2.6, 5.2)], col: [.56, .54, .51], alpha: .38, vel: [d.x * v + sx * a * 7, d.y * v + R.r(-.4, 1.8), d.z * v + sz * a * 7], drag: 3.6, wind: 1, rot: R() * TAU, f0: 5, fin: .03 }) }
    /* the air it pushes away takes everything loose off the ground, under the muzzle and all round the hull */ const gy = Math.max(WD.floorAt(p.x, p.z, p.y), this.y - 1), c = W.dustC || [.55, .48, .37]; for (let i = 0; i < 30; i++) { const a = i / 30 * TAU + R.r(-.1, .1), v = R.r(6, 15), u = i % 3 === 0; const x = u ? this.p.x + Math.cos(a) * 2.6 : p.x + Math.cos(a) * .8, z = u ? this.p.z + Math.sin(a) * 3.2 : p.z + Math.sin(a) * .8; FX.puff('puff', x, (u ? this.y : gy) + .25, z, { life: R.r(1.2, 3), size: [.9, R.r(3, 5.4)], col: c, alpha: W.hard ? .20 : .40, vel: [Math.cos(a) * v * (u ? .6 : 1), R.r(.2, 1.4), Math.sin(a) * v * (u ? .6 : 1)], drag: 2.8, wind: .9, rot: R() * TAU, fin: .05 }) }
  }
  /** the machine gun beside it. One round */
  rake(by) {
    if (this.cool > 0) return false; this.cool = 1 / DO.rate; const m = this.rig.gu.matrixWorld, e = m.elements, p = V(COAX[0] - .055, COAX[1], COAX[2] - .10).applyMatrix4(m), d = V(-e[8], -e[9], -e[10]); d.x += R.r(-1, 1) * .0035; d.y += R.r(-1, 1) * .0035; d.z += R.r(-1, 1) * .0035; d.normalize(); if (this.mine) AU.shot('tank_mg', R.r(.97, 1.03)); else AU.playD('shot_mg', p, 3, R.r(.94, 1.04), 700, 30); FX.muzzle(p, d, false); this.nth = (this.nth || 0) + 1; const end = strike(p, d, by || { how: 'coax', team: this.team }, this, 46); if (this.nth % 3 === 0) FX.tracer(p, end, this.team, 700, 1.3); return true
  }
  char(on = true) { const m = this.rig.p.mat[this.side]; void m; this.burnt = on }
  gone() { this.crew?.gone(); this.grip?.gone(); this.rig.gone(); this.prints.gone(); const i = W.dyn.indexOf(this); if (i >= 0) W.dyn.splice(i, 1) }
}
const G_ = 9.81;
/** something goes along d from p; whoever sent it does not stand in its own way */
const look = (who, p, d, l) => { const b = who?.boxes; if (b) who.boxes = []; const r = ray(p, d, l); if (b) who.boxes = b; return r };
/** a rifle round, or something not much bigger: men, glass, wood */
export function strike(p, d, by, who, dmg = 46) {
  const wall = look(who, p, d, 900), wt = wall ? hit.t : 900, n = hit.n.clone(), sf = hit.surf, ref = hit.ref, ru = hit.ruin, site = hit.site; let best = wt, man = null, hs = false; for (const s of by.mine ? S.rw ? M.list : M.teams[1 - (S.player.team ?? 0)] : M.teams[1 - (by.team ?? 0)] || []) { const r = S.player.test(p, d, s, best, .10); if (r) { best = r[0]; man = s; hs = r[1] } } const end = p.clone().addScaledVector(d, best);
  if (man) { man.damage(dmg * (hs ? 2 : 1), p, by, hs); FX.impact(end, d.clone().negate(), 'flesh'); if (by.mine && man.alive) S.hud.marker(false, hs) } else if (wall) { if (site && !site.r) touch(end); ref?.damage?.(6, p, by); ru?.shot(end, 1.1); FX.impact(end, n, sf) } return end
}
/** where the big ones end */
export function burst(s, p, d, ref) {
  const by = s.by, me = !!by.mine, q = p.clone().addScaledVector(d, -.25), car = !!ref?.car, k = s.o.k ?? 1; FX.explosion(q, 1.72 * k, { w: 1.5, by, ...(ref ? { fuel: !car, nodig: true } : {}) }); AU.playD('explosion_big', q, 9, R.r(.82, .95), 1600, 70); if (ref?.damage) { ref.damage(ref.tk === 'tank' ? s.o.dmg ?? 380 : ref.tk === 'lcac' ? 480 : 900, q, by); if (me) S.hud.marker(true) } for (const v of W.dyn.slice()) if (v !== ref && v !== s.who && v.alive && v.pos.distanceTo(q) < 5) v.damage(v.tk === 'tank' ? 90 : 400, q, by); M.blast(q, 7.5 * k, 210, by); W.jolt?.(q, 6.5, 320, by);
  /* it goes on through the first wall, and what is left of it goes off in the room behind */ if (!ref) { const p2 = p.clone().addScaledVector(d, 2.3); S.battle.after(.05, () => W.blast?.(p2, 1.35 * k, { w: 1.35, nodig: true, by })) }
}
export function tick(dt) {
  for (let i = shells.length - 1; i >= 0; i--) { const s = shells[i], n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; let done = false; const from = s.p.clone(); for (let k = 0; k < n && !done; k++) { const l = s.v.length() * h; a2.copy(s.v).normalize(); const w = look(s.who, s.p, a2, l), t = w ? hit.t : l, ref = w ? hit.ref : null, site = w && hit.site; let man = null; for (const m of s.by.mine ? S.rw ? M.list : M.list.filter(q => q.team !== S.player.team) : []) if (S.player.test(s.p, a2, m, t, .05)) man = m; s.p.addScaledVector(a2, t); s.v.y -= (s.o.g ?? 5) * h; s.t += h; if (site && !site.r) touch(s.p); if (w || man || s.t > (s.o.life ?? 5)) { done = true; shells.splice(i, 1); if (w || man) (s.o.burst || burst)(s, s.p.clone(), a2.clone(), ref) } }
    const e = s.p; FX.beam(from.x, from.y, from.z, e.x, e.y, e.z, .075, [14, 6.5, 2.2], 1, .05); FX.light(e.x, e.y, e.z, [1, .6, .3], 40, 22, .05); const L = from.distanceTo(e); for (let q = 0; q < L; q += 3.4) { a3.copy(from).lerp(e, q / L); FX.puff('puff', a3.x, a3.y, a3.z, { life: R.r(.5, 1), size: [.12, .8], col: [.7, .69, .67], alpha: .14, drag: 1, wind: .8, rot: R() * TAU, f0: 9, f1: 50 }) } }
}
export const clear = () => { shells.length = 0 };
void PI; void UP; void HATCH; void TOP;
