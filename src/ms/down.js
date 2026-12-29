// The Steeple, on the ground. Two minutes after it came down the line has gone back over her, and she is on the wrong side of it, with a pistol. Three men have found the rope and are looking for
// whoever it belonged to. At the far end of the burying ground somebody's radio still works, and it keeps calling her by name. Everybody can hear that. Whenever it calls, one of them goes and looks.
// The man who is calling sits in the shed behind the wall, ten metres from there. She does not know that. Neither does she know who else is in it (grass.js).
import * as T from 'three'; import { S, CAPE, TEXAS } from '../state.js'; import * as M from '../men.js'; import * as C from '../crowd.js'; import * as FX from '../fx.js'; import * as AU from '../audio.js'; import * as PR from '../prone.js'; import * as SCO from '../score.js'; import { inp } from '../input.js'; import { cast, uncast } from '../gl.js'; import { pbr } from '../assets.js'; import { height, vegAt } from '../terrain.js'; import { floorAt } from '../world.js'; import { Sneak } from '../dark/sneak.js'; import { Reach, fetched, wear, hold } from '../dark/reach.js'; import { lamp } from '../dark/goggles.js'; import { Voice, Led, table } from './grass.js'; import { handset, manpack, Cord, MOUTH, PLUG } from '../lv/fieldset.js'; import { HX, HZ, Z, WIN } from '../lv/hearse.js'; import { V, $ } from './live.js'; import { cap } from '../pad.js'; import { R, clamp, lerp, move, sstep, angd, TAU } from '../util.js';
const PI = Math.PI, RY = 'Cpl. Ryder', CH = 'Constance Hoxie', key = t => 'vo_' + t.toLowerCase().split(' ').map(w => w.replace(/[^a-z]/g, '')).filter(Boolean).slice(0, 3).join('_'), long = t => AU.dur(key(t)) || .9 + t.length * .058, smooth = k => k * k * (3 - 2 * k), a1 = V(), a2 = V(), q1 = new T.Quaternion(), UP = V(0, 1, 0), yawTo = (x, z, u, v) => Math.atan2(x - u, z - v);
/** where she has crawled to; the gap in the churchyard wall; where the radio is; and the hour */
export const HOUR = 204, START = [-33.0, -48.6, 1.74], GAP = [-34, -53], SET = [-54.6, -77.4];
/** what comes out of it, for as long as he has any hope */
const CALLS = ['Come in, Steeple. This is Ryder.', "I can't see the bell anymore. Where are you?", "Steeple, if you can't talk, key the mike twice.", 'Come on, Steeple. Say something.', 'Anybody with eyes on the church. Anybody.'], LAST = ['Steeple. Ryder. One last time.', 'Please.'];
/** the three of them: where they come from, and the round each of them makes. [x, z, how long, which way he looks] */
const THREE = [
  { from: [-50.6, -38.4], v: 0, beat: [[-34.2, -55.2, .8], [-31.6, -60.6, 3.2, .9], [-39.6, -67.4, 3.0, 1.2], [-34.4, -74.8, 3.4, 1.6], [-28.2, -66.6, 2.6, 2.4]] },
  { from: [-51.6, -37.2], v: 1, beat: [[-45, -57.2, 1.0], [-45.2, -63.6, 3.0, .7], [-52.6, -67.2, 3.6, -.4], [-50.4, -74.2, 3.0, 1.0], [-43.2, -71.2, 2.4, -1.2]] },
  { from: [-52.8, -38.8], v: 2, beat: [[-60.2, -60.2, 1.4, -1.2], [-59.4, -68.4, 2.6, -1.0], [-49.2, -78.6, 3.2, -.6], [-44.6, -82.6, 2.6, 0], [-39.6, -78.6, 3.0, .6]] }];
/** what they say to each other under the rope, and what they make of the radio */
const TALK = [[0, 'Look at that rope. Somebody got out of there.', .7], [1, 'Nobody gets out of that.', .5], [0, 'Somebody did. Spread out.', .3]], HEARD = [['You hear that?', 'That is only a radio. One of theirs.'], ['You hear that?', 'Who is Steeple?'], ['You hear that?', 'Let him talk. Nobody is going to answer him.']], WHO = ['Sergeant', 'Rifleman', 'Rifleman'];
/** how she holds the handset: where its middle is, how it is turned, and where her fingers go round it */
const POSE = { p: [.150, .905, .385], e: [.34, -.50, -.34], f: [-.55, .20, -.95], k: .0215 };

export class Down {
  constructor(ms) { this.ms = ms; this.told_ = {}; this.sn = new Sneak(ms, { dim: .50, min: .02, k: [.44, .74, 1.08][S.set.diff ?? 1], loud: () => .72, hide: p => { const g = clamp((vegAt(p.pos.x, p.pos.z) + vegAt(p.pos.x + .8, p.pos.z) + vegAt(p.pos.x, p.pos.z + .8)) * .42, 0, 1); return p.prone ? lerp(1, .22, g) : lerp(1, .72, g) }, talk: (m, t, v) => this.talk(m, t, v), onfound: w => this.found(w), huh: HEARD.map(h => h[0]), no: ['Nothing. It is always nothing.'] }); this.r = new Reach(); this.ra = new Voice(2.4, 62); this.arms = S.player.w.slice(); this.dead = []; this.tries = 0; this.seen = 0; this.hunt = new Set(); this.build() }
  static prep() { return fetched(1, 0, 'own').catch(() => { }) }
  /** what does not come and go with the men: the set, its handset, the lamp in the shed, and what is left of the rope */
  build() {
    const h = this.H = S.lv.hearse(), G = this.g = new T.Group(); this.set = manpack(); this.hs = handset().clone(); G.add(this.set, this.hs); this.tb = table(h); G.add(this.tb.g); { const x = -48.9, z = -28.2, y = height(x, z), c = new T.CatmullRomCurve3([V(x + .35, y + 6.3, z + .1), V(x + .02, y + 5.7, z), V(x, y + 3.2, z), V(x + .03, y + .9, z), V(x - .2, y + .05, z - .2), V(x - .9, y + .03, z - .5)], false, 'centripetal'), m = new T.Mesh(new T.TubeGeometry(c, 60, .017, 6), pbr({ c: [.50, .43, .30], r: .95, spec: .2 })); G.add(m); cast(m, 0) } S.scene.add(G);
    this.cd = new Cord({ turns: 120, floor: (x, z, y) => floorAt(x, z, y + .8) }); G.add(this.cd.m);
  }
  // ---------------------------------------------------------------- the hour
  script() {
    const ms = this.ms, p = S.player, b = ms.b; ms.rate = 0; M.H.steer = null; M.H.truce = true; ms.penned = false; ms.pen = [-68, -19, -84.6, -36.6]; ms.duck = undefined; ms.lean(0); ms.holes.show(false); ms.rm.visible = false; S.pipe.fx.tear = 0; ms.air('battle_loop', -33); ms.air('wind_loop', -19); Object.assign(this, { t: 0, loud_: false, ci: 0, cq: 11.5, last_: 0, vis: 0, heard: 0, calm: 0, more: 0, near: 0, done: false, hush: false, dl: 0, wk: R.r(0, 3) }); this.sn.clear(); this.sn.gr = 9; this.sn.over = false; this.ra.hush(); this.g.visible = true; this.r.cut(); this.dead.length = 0; this.hunt.clear(); this.him = null; this.laid = false; this.at = null; this.said = 0; this.lit = 1; b.goal('');
    // you
    ms.stand(START[0], height(START[0], START[1]), START[1], START[2], { name: 'Hoxie', crouch: true, pitch: .02 }); p.w = this.arms.map((w, i) => ({ ...w, own: i === 1, ...(i === 1 ? { ammo: w.mag ?? 17, res: 34 } : {}) })); p.cur = p.nx = 1; p.view.show(p.w[1].id); p.sw = .3; p.prone = p.crouch = true; p.prK = 1; p.eh = PR.EYEP; p.nades = 0; S.hud.fresh?.();
    // those who stayed: one of them had the radio
    const lie = (team, x, z, yaw, o = {}) => { const m = ms.man(team, x, z); m.brave = true; m.yaw = m.b.yaw = yaw; Object.assign(m.b, o); m.pos.set(x, floorAt(x, z, 60), z); m.b.solve?.(); m.shove = 1.2; m.damage(999, V(x + Math.sin(yaw) * (o.face ? 2 : -2), m.pos.y + 1, z + Math.cos(yaw) * (o.face ? 2 : -2)), null); this.dead.push(m); return m }; this.op = lie(CAPE, SET[0], SET[1], 2.3, { pack: false, nvg: false, face: 1 }); lie(CAPE, -40.2, -58.6, 2.0); lie(TEXAS, -36.6, -56.4, .2); lie(CAPE, -47.8, -70.4, 1.1); lie(TEXAS, -30.2, -71.8, -.5);
    // and those who came
    this.l = THREE.map((q, i) => { const m = ms.man(TEXAS, ...q.from); ms.yours(m, 58); m.nick = WHO[i]; m.vo = q.v; m.crouch = false; const w = this.sn.watch(m, { torch: false, beat: q.beat, w: 99, far: 34 }); w.on = false; return w }); for (let i = 0; i < 3; i++) { const x = [-60, -28, -8][i], z = [-16, -14, -20][i], m = ms.man(TEXAS, x, z); m.brave = true; m.holdAt(x, z); m.yaw = R.r(0, TAU) }
    let t = 1.0; for (const [i, l, g] of TALK) { ms.b.after(t, () => { if (!this.loud_) this.talk(this.l[i].m, l, 7, 46) }); t += long(l) + g } this.goT = t + .4; b.after(this.goT, () => { for (const w of this.l) { w.on = true; w.w = this.l.indexOf(w) * .8; this.sn.gr = 1.2 } }); S.hud.title('ON THE GROUND', 'Two minutes later. She got as far as the sandbags. So did the other side.');
    b.after(2.2, () => this.tell('low', 'They have found the rope. <em>Stay down and let them pass.</em>', 7));
  }
  tell(k, t, d = 7) { if (this.told_[k]) return; this.told_[k] = 1; $('#tip').innerHTML = t; S.hud.tipT = S.clock + d }
  talk(m, t, v = 3, far = 30) { const d = S.cam.position.distanceTo(m.pos); if (d > far * 1.5) return; AU.play3(key(t), a1.copy(m.pos).setY(m.pos.y + 1.6), v, 1, far * 2, 6); if (d < far) S.hud.radio(m.nick || 'Rifleman', t, Math.max(1.8, long(t) + .6), false, true) }
  // ---------------------------------------------------------------- the radio
  /** how the set lies on him, and the handset beside it */
  lay() {
    const D = this.op.b.doll || this.op.b.lie; if (!D || this.r.on) return; const c = D.bs[1]; a2.set(0, .02, .20).applyQuaternion(c.q); this.set.position.copy(c.p).add(a2); this.set.quaternion.copy(c.q); if (this.laid) return; if (!this.op.b.lie) return; this.laid = true; const x = c.p.x + .52, z = c.p.z + .30, y = floorAt(x, z, c.p.y + 1); this.hs.position.set(x, y + .030, z); this.hs.quaternion.setFromEuler(new T.Euler(PI / 2, 0, .7)); this.at = V(x, y, z); this.wire();
  }
  /** the cord, from the set to the handset */
  wire() { const q = this.hs.quaternion; this.cd.set(this.set.localToWorld(V(...PLUG)), V(0, 1, 0).applyQuaternion(this.set.quaternion), V(...MOUTH).applyQuaternion(q).add(this.hs.position), V(0, -1, 0).applyQuaternion(q), .95) }
  calls(dt) {
    const p = S.player, d = this.at ? p.pos.distanceTo(this.at) : 99; this.ra.tick(!this.done, 1, this.at || a1.set(SET[0], height(...SET) + .2, SET[1])); if (this.done || this.hush || this.t < this.goT) return;
    if ((this.cq -= dt) > 0) return; let t; if (d < 8.5 && this.ci > 1 || this.ci >= CALLS.length) { t = LAST[this.last_++]; if (!t) { this.hush = true; return } this.cq = long(t) + (this.last_ > 1 ? 2.5 : 3.2) } else { t = CALLS[this.ci++]; this.cq = long(t) + R.r(6.2, 8.4) } this.ra.say(t); S.hud.radio(RY, t, long(t) + .8); if (!this.said) { this.said = 1; this.ms.b.after(long(t) + .2, () => this.aim()) } if (this.loud_ || this.last_) return;
    /* one of them goes and has a look: the first three times */ if (this.heard < 3) { const w = this.l.filter(w => w.on && w.m.alive && w.st !== 'seen').sort((a, b) => a.m.pos.distanceTo(this.at || a1) - b.m.pos.distanceTo(this.at || a1))[0]; if (w && w.m.pos.distanceTo(this.at || a1) < 30) { [w.line, w.line2] = HEARD[this.heard++]; w.pt.copy(this.at || a1); w.sus = Math.max(w.sus, .36); w.lured = true; w.go('huh'); this.ms.b.after(2.4, () => this.tell('lure', 'Whenever it calls, <em>one of them goes and looks.</em>', 7)) } }
  }
  aim() { if (this.done || !this.at) return; this.ms.b.goal('Get to that radio', this.at.clone(), 1.3) }
  // ---------------------------------------------------------------- found, and lost again
  found(w) {
    if (this.loud_) return; this.loud_ = true; M.H.truce = false; this.seen++; this.lastSee = S.clock; const t = S.player.crouch ? 'There! Behind the stones!' : 'Over here! She is over here!'; this.talk(w.m, t, 7, 60); AU.play('notice', -3, .7); for (const q of this.l) if (q.m.alive) this.wild(q.m); for (const q of this.l) q.on = false; this.tell('shot', S.touch ? 'You have a pistol. Use the stones.' : 'You have a pistol. <em>Use the stones.</em>', 6);
  }
  wild(m) { const p = S.player.pos; this.hunt.add(m); m.brave = true; m.order = 'assault'; m.assault(p.x + R.r(-3, 3), p.z + R.r(-3, 3)); m.dwell = S.clock + R.r(.2, 1.4) }
  /** whoever is after her (once they are close they stop and stand: they are after her all the same) */ get hot() { return M.teams[TEXAS].filter(m => m.alive && this.hunt.has(m)) }
  /** the tape has slipped back to before anybody saw her (slip.js) */
  slid() { if (this.loud_) { this.loud_ = false; M.H.truce = true; this.hunt.clear(); for (const w of this.l) { w.on = true; const m = w.m; if (!m.alive) continue; m.order = 'hold'; m.crouch = false; m.tgt = null; m.los = false; m.home.copy(m.pos) } } this.sn.settle(); this.sn.gr = 3.5 }
  /** a shot is heard as far as the road */
  loud(n) { if (this.loud_) return; const p = S.player; let c = null, k = 1e9; for (const w of this.l) { if (!w.m.alive || !w.on) continue; const d = w.m.pos.distanceTo(p.pos); if (d < k) { k = d; c = w } } if (c) { c.pt.copy(p.pos); this.sn.over = true; this.found(c) } else if (n && !this.more) this.come() }
  /** two more, round the corner of the church */
  come() { this.more++; const ms = this.ms; ms.b.after(R.r(5, 7), () => { if (ms.back > 0 || this.done) return; this.loud_ = true; M.H.truce = false; this.sn.over = true; this.lastSee = S.clock; for (const [x, z] of [[-51, -39], [-34.6, -40.4]]) { const m = ms.man(TEXAS, x, z); ms.yours(m, 58); m.nick = 'Rifleman'; this.wild(m) } }) }
  fight(dt) {
    const p = S.player, hot = this.hot; if (hot.some(m => m.los && m.tgt === p)) this.lastSee = S.clock; if (!hot.length) { this.loud_ = false; M.H.truce = true; this.sn.over = false; this.calm = S.clock; if (!this.more && this.seen < 3) this.come(); return } if ((this.dl -= dt) <= 0) { this.dl = 2.6; for (const m of hot) if (!m.moving && !m.los && R() < .7) this.wild(m) }
    /* nobody has had her in his sights for a while: they go on looking, one stone after the other */ if (S.clock - this.lastSee > 8) { this.loud_ = false; M.H.truce = true; this.sn.over = false; this.sn.gr = 1.5; this.hunt.clear(); for (const m of hot) { let w = this.l.find(q => q.m === m); if (!w) { w = this.sn.watch(m, { torch: false, beat: THREE[this.l.length % 3].beat, far: 34 }); this.l.push(w) } m.order = 'hold'; m.moving = false; m.path = null; m.tgt = null; m.crouch = false; w.on = true; w.sus = .4; w.pt.copy(p.pos).add(V(R.r(-4, 4), 0, R.r(-4, 4))); w.lured = true; w.line = null; w.go('look') } this.tell('lost', 'They have lost you. <em>Stay low.</em>', 5) }
  }
  // ---------------------------------------------------------------- the handset
  offer(p) { if (this.done || this.r.on || !this.at || Math.hypot(p.pos.x - this.at.x, p.pos.z - this.at.z) > 1.35) return null; if (this.loud_ && this.hot.some(m => m.los)) return null; if (!this.loud_ && this.by()) { this.tell('by', 'He would hear you. <em>Lie still until he has gone, or take him from behind.</em>', 6); return null } return ['Pick up the handset', () => this.call()] }
  /** one of them, close enough to hear a word */ by() { return this.l.find(w => w.on && w.m.alive && Math.hypot(w.m.pos.x - this.at.x, w.m.pos.z - this.at.z) < 7) }
  call() {
    const ms = this.ms, p = S.player; this.done = true; this.sn.over = true; this.ra.hush(); p.inv = 1e9; p.prone = false; ms.b.goal(''); S.hud.prompt(''); $('#tip').innerHTML = ''; for (const m of M.teams[TEXAS]) { m.order = 'hold'; m.tgt = null; m.los = false; if (m.alive) m.holdAt(m.pos.x + R.r(4, 14), -44) } M.H.truce = true;
    /* somebody stands behind the pane over there, and he is not Ryder */ const h = this.H, q = this.him = new Led(ms, TEXAS, h.x + .92, h.z + 1.95, PI, 'idle2'); q.y = q.m.pos.y = h.y - .02; q.m.sling = q.m.b.nogun = true; Object.assign(q.m.b, { pack: false, nvg: false, shade: .30, scale: 1.02 }); this.lit = 1;
    const A = this.at, yaw = 0, g = V(A.x, A.y, A.z); this.r.go({ at: g, yaw, eye: [.02, 1.04, .60], look: [0, .10, -.10], fov: 58, from: [A.x + .02, A.y, A.z + .66], low: true, T: .55 }, r => this.talk_(r), () => { ms.cine = null }); wear(1, 0); ms.cine = d => this.r.tick(d);
  }
  *talk_(r) {
    const o = this.hs, z = this.pz || POSE, P0 = r.g.worldToLocal(o.position.clone()), Q0 = o.quaternion.clone(), P = P0.clone(), Q = Q0.clone(), Q1 = new T.Quaternion().setFromEuler(new T.Euler(...z.e)), P1 = V(...z.p), F = V(...z.f).normalize(), n = V(), set = () => { r.world(P, o.position); o.quaternion.copy(Q); this.wire() }, H = () => hold.grip(-1, P.clone(), n.set(0, 1, 0).applyQuaternion(Q).clone(), F, z.k);
    // it lies there and hisses
    yield* r.wait(.55); r.h?.R.to(H, .46, .05); yield* r.wait(.52); AU.play('gear', -10, 1.35); yield* r.wait(.10); yield* r.step(.95, u => { const e = smooth(u); P.lerpVectors(P0, P1, e); P.y += .06 * Math.sin(u * PI); Q.slerpQuaternions(Q0, Q1, e); set(); r.look.set(lerp(0, .06, e), lerp(.10, .62, e), lerp(-.10, -1.2, e)) }); if (this.pz) while (true) yield* r.wait(1); yield* r.wait(.35); AU.play('knob', -12, 1.5);
    const say = (k, t) => { AU.play(k, 2); S.hud.radio(CH, t, (AU.dur(k) || 2) + 1) }; say('vo_ryder_near', "Ryder. This is Steeple. I'm all right."); const L = r.look.clone(), h = this.H, W = r.g.worldToLocal(V(h.x + (WIN[0] + WIN[1]) / 2, h.y + 1.45, h.z + Z)); yield* r.wait((AU.dur('vo_ryder_near') || 3) * .55);
    // nobody. She looks up. There is a light in the shed behind the wall, and somebody standing in it
    yield* r.step(2.0, u => r.look.lerpVectors(L, W, smooth(u))); yield* r.wait(2.1); say('vo_ryder_ask', 'Ryder?'); yield* r.wait(1.3); const f0 = r.fov, b = this.him, x0 = b.m.pos.x; yield* r.step(2.6, u => { r.fov = lerp(f0, 27, smooth(u)); if (u > .30) { b.face = PI + 1.1 * smooth(clamp((u - .30) / .5, 0, 1)); b.m.pos.x = lerp(x0, x0 + .34, smooth(clamp((u - .45) / .55, 0, 1))) } }); AU.play3('creak', V(h.x, h.y + 1, h.z), 4, .8, 60, 9); yield* r.step(.7, u => { this.lit = 1 - smooth(u) + .25 * Math.sin(u * 40) * (1 - u) }); this.lit = 0;
    // and the hand comes down
    const P2 = P.clone(), Q2 = Q.clone(), P3 = V(.235, .50, .36), Q3 = new T.Quaternion().setFromEuler(new T.Euler(.9, -.5, -.5)); yield* r.wait(.7); yield* r.step(1.5, u => { const e = smooth(u); P.lerpVectors(P2, P3, e); Q.slerpQuaternions(Q2, Q3, e); set() }); yield* r.wait(.5); const fx = S.pipe.fx; yield* r.step(.8, u => { fx.fade = u; fx.tear = .5 * u }); fx.fade = 1; this.ms.finish(); yield* r.wait(9)
  }
  // ---------------------------------------------------------------- each frame
  play(dt) {
    const p = S.player, ms = this.ms, fx = S.pipe.fx; this.t += dt; if (!this.done) fx.fade = 1 - sstep(.5, 2.6, this.t); this.lay(); if (!this.laid) this.set.visible = this.hs.visible = false; else this.set.visible = this.hs.visible = true;
    lamp(this.lp_ ||= {}, this.H.x + 1.36, this.H.y + 1.02, this.H.z + 2.60, [1, .60, .27], 5 * (this.lit ?? 1) * (1 + .05 * Math.sin(S.clock * 11) + .04 * Math.sin(S.clock * 17.3)), 4.6); this.tb.flame(this.lit ?? 1);
    for (const m of M.teams[TEXAS]) if (!m.lit) { m.lit = true; m.b.shade *= 1.25 } this.calls(dt);
    if (this.r.on) { this.sn.gr = 9; return } if (this.loud_) this.fight(dt); else { this.sn.k = [.44, .74, 1.08][S.set.diff ?? 1] * lerp(.30, 1, sstep(20, 40, this.t)); this.sn.tick(dt); this.near_(p) }
    // what is still in the air: dust, with the sun in it
    if ((this.wk -= dt) <= 0) { this.wk = R.r(.5, 1.1); const x = p.pos.x + R.r(-16, 14), z = p.pos.z + R.r(-20, 8); FX.puff('puff', x, height(x, z) + R.r(.4, 1.8), z, { life: R.r(7, 12), size: [R.r(2, 4), R.r(7, 11)], col: [.60, .53, .43], alpha: .085, vel: [R.r(.1, .5), .02, R.r(-.5, -.1)], drag: .1, wind: .6, rot: R() * TAU, fin: .35, fout: .5 }) }
    if (!p.alive || ms.back > 0) this.ra.hush();
  }
  /** close behind one of them who has not turned round */
  near_(p) { if (this.told_.butt) return; for (const w of this.l) { const m = w.m; if (!m.alive || w.sus > .5 || p.prone) continue; const d = m.pos.distanceTo(p.pos); if (d < 3.4 && Math.abs(angd(w.yaw, yawTo(m.pos.x, m.pos.z, p.pos.x, p.pos.z))) > 1.7) { this.tell('butt', S.touch ? 'From behind, <em>with the butt of the pistol</em>: nobody hears it.' : `<kbd>${cap('V')}</kbd>From behind, with the butt of the pistol: <em>nobody hears it.</em>`, 5); return } } }
  face(x, W, H, k) { if (this.r.on || this.done) return; if (!this.loud_) this.sn.draw(x, W, H, k); else { x.textAlign = 'center'; x.globalAlpha = .7 + .3 * Math.sin(S.clock * 12); x.fillStyle = '#ff5336'; x.font = `600 ${Math.round(17 * k)}px "Barlow Condensed",sans-serif`; x.fillText('THEY HAVE SEEN YOU', W / 2, H - 40 * k); x.globalAlpha = 1 } }
  off() { this.ra.off(); this.r.off(); this.him = null; lamp(this.lp_ ||= {}, 0, 0, 0, null, 0); S.scene.remove(this.g); this.g.traverse(m => { if (m.isMesh) uncast(m) }); S.player.w = this.arms; S.pipe.fx.fade = S.pipe.fx.tear = 0; M.H.truce = false; $('#tip').innerHTML = '' }
}
void move; void q1; void UP; void inp; void SCO; void HX; void HZ; void GAP;
