// Explore. The war is off: nobody is here, nobody is coming, and nothing can happen to you. Everything there is to shoot with is on your back, all of it breaks, and for as long as you hold one key the tape
// runs back and it is whole again. What you break runs on the clock of ruin.js (D.t). Smoke, dirt, fire and noise are written down while they happen (fxtape.js plays them), so that they can go home as well.
import * as T from 'three'; import { S, CAPE } from '../state.js'; import * as FX from '../fx.js'; import * as RU from '../ruin.js'; import * as LO from '../loose.js'; import * as FR from '../frail.js'; import * as TR from '../terrain.js'; import * as CARS from '../cars.js'; import * as SHT from '../shots.js'; import * as C4 from '../c4.js'; import * as SH from '../shatter.js'; import * as AU from '../audio.js'; import * as CI from '../callins.js'; import * as IN from '../input.js'; import { SC } from '../score.js'; import { Stage } from '../tapes/stage.js'; import { live, V } from './live.js'; import { Timeline, encodeFX, decodeFX } from '../fxtape.js'; import { W, floorAt } from '../world.js'; import { height, crestZ } from '../terrain.js'; import { A } from '../assets.js'; import { cap } from '../pad.js'; import { clamp, lerp, sstep } from '../util.js'; import { Garage } from '../drive/garage.js'; import { stock, sides, NOTE } from '../drive/lots.js'; import * as CO from '../far/index.js'; import { prepare } from '../drive/grip.js'; import * as HP from './hop.js';
const inp = IN.inp, D = RU.D, BC = '"Barlow Condensed",sans-serif';
/** where one sets out: at: x, z, which way one looks (and how high, if it is a floor); t: between which two seconds of the tape the place goes to and fro, all of them before anything has happened to it */
export const FROM = {
  beach: { at: () => [24, crestZ(24) + 5, .30], t: [0, 0] }, sandwich: { at: () => [34, 9, 1.18], t: [0, 5] }, ship: { at: () => [-6, 47, -.36, 40], t: [3, 16] }, port: { at: () => [-22, 43, -.86], t: [24, 38] }, bomb: { at: () => [-38, -4.4, -Math.PI / 2], t: [0, 8] }, boston: { at: () => [-25.6, 124, -.44], t: [0, 0] }, school: { at: () => [-38.5, 12.6, -.95, 5], t: [60, 100] }, ash: { at: () => [28.5, -7, -1.9], t: [188, 212] }, bridge: { at: () => [-168, 3, -1.37, 60], t: [0, 0] }
};
/** where there is water under one, and no way up out of it: standing above the first height one is on it, below the second one is in it; and where nothing can be taken away under one's feet */
const WET = { bridge: [34, 7, q => q.y < 42.4 && Math.abs(q.x) > 96 && (q.x > -130 || q.x < -152)], ship: [.9, -.4, q => q.y > 13.8 && Math.abs(q.x) < 8] };
/** what the third place on your back can be, one after the other */
const HEAVY = ['mk22', 'm107', 'm32', 'at4'], FILM = 14000;
/** he stands somewhere else from one moment to the next */ const p_ = (x, y, z, yaw) => { const p = S.player; p.pos.set(x, y, z); p.vel.set(0, 0, 0); p.yaw = yaw; p.pitch = 0; p.gnd = true };
export default class Stroll extends live(Stage) {
  /** the gloves of whoever climbs into something */ static prep() { return Promise.all(sides(S.lv.id).map(prepare)) }
  constructor(def) {
    super(def); Object.assign(this, { walk: true, free: true, rate: 0, from: FROM[S.lv.id] || FROM.sandwich, log: [], booms: [], r_: 0, held: 0, rr: 1, act: -99, gun: 0, zn: '', zt: 0, zs: -9, seen: 0, undone: 0, bk: 0, ck: 0 }); document.getElementById('ui').classList.add('rg', 'wk'); { const e = document.querySelector('.tb.rwf'); if (e) e.textContent = 'REW' }
    // the film in the camera: nothing on it yet
    this.TL = new Timeline({ D: { 'shots.0': new Float32Array(0) }, fx: {}, names: [] }); this.TL.more = []; FX.setTape(this.TL); FX.H.also = (n, a) => this.note_(n, a); AU.H.also = (...a) => { if (!FX.H.in && !this.r_ && a[1]) this.put_({ t: D.t, s: [a[0], a[1].x, a[1].y, a[1].z, a[2] ?? 0, a[3] ?? 1, a[4] ?? 400, a[5] ?? 12, /^shot/.test(a[0]) ? 1 : 0] }) };
    { const f = W.blast; W.blast = (p, k, o) => { f(p, k, o); if (!o?.ram) this.bang(p, k, o) } } D.hold = false; this.gar = new Garage(this); /* where one could walk is found out once now; what falls over it later is looked at bit by bit (tick) */ if (W.nav) { W.nav.comps(); W.nav.lazy = true }
  }
  put_(e) { if (this.log.length >= FILM) { let n = 0; this.log = this.log.filter(q => q.n === 'explosion' || ++n > FILM / 5) } this.log.push(e) }
  /** something is being shown. Fires are ours: they burn on the tape, so they can be lit backwards */
  note_(n, a) {
    if (this.r_) return false; if (n === 'fire') { const [q, s = 1, o = {}] = a; if (o.far) return false; this.TL.burn(D.t, D.t + Math.min(o.life ?? 1e9, 9999), V(q.x ?? q[0], q.y ?? q[1], q.z ?? q[2]), s, o.flame ?? 1, false, !!o.ns); this.TL.em[this.TL.em.length - 1].sp = 1; return true }
    if (n === 'collapse' || n === 'shell') return false; const e = encodeFX(n, a); if (e) this.put_({ t: D.t, n, a: e }); return false
  }
  // ---------------------------------------------------------------- setting out
  start() { FR.wide(true); this.lo = LO.adopt(); this.lr = LO.rest_(); stock(this.gar, S.lv.id); this.gar.lot(); for (const [n, v] of S.lv.amb || []) if (n !== 'battle_loop') this.air(n, v + 3); if (!(S.lv.amb || []).some(([n, v]) => n !== 'battle_loop' && v > -21)) this.air('wind_loop', -17); this.open(this.from.t[0]) }
  balance() { return null } want() { return [0, 0] } think() { }
  script() {
    const [x, z, yaw, top] = this.from.at(), y = top ? floorAt(x, z, top) : W.floors ? floorAt(x, z, height(x, z) + 1.5) : height(x, z), p = S.player; this.stand(x, y, z, yaw, { name: S.set.me?.first ? `${S.set.me.first} ${S.set.me.last || ''}`.trim() : 'You', team: S.as ?? S.set.me?.team ?? CAPE }); p.w[2] = { ...p.w[2], own: false }; p.trade(HEAVY[0]); p.cur = p.nx = 0; p.sw = 0; p.view.show(p.w[0].id); p.kit = 'c4'; p.c4 = C4.FULL; this.home = [x, y, z, yaw];
    const h = S.hop; S.hop = null; if (h) this.arrive(h); this.at(-1, () => S.hud.title(String(S.lv.title).toUpperCase(), h ? HP.DAY[S.lv.id] : NOTE[S.lv.id] || 'Nobody is here but you')); if (!this.told) { this.told = 1; this.b.after(6.8, () => this.hint()) }
  }
  hint() { if (this.gar.seat) { this.b.after(6, () => this.hint()); return } const k = (c, t) => `<kbd>${c}</kbd>${t}`; if (S.touch) this.tell('w', 'Tap the rounds you have left for the next weapon', 7); else this.tell('w', [k('3', 'Next big gun'), k('G', 'Charge'), k('X', 'Set them off'), k('4', 'Mortars'), k('5', 'Drone')].join(' &nbsp; '), 11) }
  offer(p) { return this.gar.offer(p) }
  // ---------------------------------------------------------------- what is on his back
  heavy(d) { const p = S.player, w = p.w[2]; if (p.cur !== 2 && p.nx !== 2 && w.own) { p.swap(2); return } this.gun = (this.gun + d + HEAVY.length) % HEAVY.length; p.trade(HEAVY[this.gun]) }
  wheel(d) { const p = S.player, i = p.sw > 0 ? p.nx : p.cur, n = 2 + HEAVY.length, at = i < 2 ? i : 2 + this.gun, to = (at + d + n) % n; if (to < 2) { p.swap(to); return } this.gun = to - 2; p.trade(HEAVY[this.gun]) }
  arms(dt) {
    const p = S.player; if (!S.scope && !CI.fpv && !CI.mark && !p.mnt) { if (inp.hit('w3')) this.heavy(1); else if (inp.hit('wn') || inp.hit('wd')) this.wheel(1); else if (inp.hit('wu')) this.wheel(-1); IN.drop(['w3', 'wn', 'wd', 'wu']) }
    for (const w of p.w) if (w.res < w.mag * 3 && !w.once) w.res = w.mag * 3; p.nades = 3; if (p.c4 < C4.FULL && !C4.list.length && p.nt < 0) p.c4 = C4.FULL; /* the tube is thrown away, and there is another one */ if (HEAVY[this.gun] === 'at4' && !p.w[2].own && !p.toss && p.sw <= 0 && p.cur === 0) p.trade('at4');
    SC.stock.mortar = SC.stock.drone = 1; SC.stock.gunship = A.models.uh60 ? 1 : 0; CI.tick(dt); p.hp = 100; p.inv = S.clock + 9
  }
  // ---------------------------------------------------------------- what he does to the place
  bang(p, s) { this.act = S.clock; this.booms.push({ t: D.t, p: p.clone(), s, m: false }); if (this.booms.length > 400) this.booms.shift() }
  /** steel that gives */ groan(p, v = 6, k = 1) { AU.playD('groan', p, v, k, 1300, 90) }
  /** the big things come down in their own time, which starts when somebody brings them down */
  broke(t) { SH.at(t) }
  get broken() { return this.booms.length > 0 || this.gar.moved || RU.awake.some(u => u.log.length) || CARS.hulls.some(h => h.t0 > this.ru0 || !h.dead && h.hp < h.hp0) }
  // ---------------------------------------------------------------- and all of it back again
  roll() {
    this.r_ = 1; this.held = 0; this.rr = .5; const p = S.player; p.trg = false; CI.cancel(); for (const h of CARS.hulls) if (!h.dead && h.fuse >= 0) h.whole(); CARS.later.length = 0; SHT.clear(); p.fly.length = 0; p.rockets.splice(0).forEach(r => S.scene.remove(r.o)); FX.douse(FX.keep()); this.TL.more = this.log.map(e => e.s ? e : { t: e.t, n: e.n, a: decodeFX(e.n, e.a), id: 7 }); this.TL.ch.clear(); this.TL.jump(); AU.play('tape_stop', -7); this.lp2 = AU.loop2('rush_loop', -13); S.slow?.(0); S.pipe.fx.tear = Math.max(S.pipe.fx.tear || 0, .30)
  }
  /** the key is up: whatever is still in the air falls once more */
  halt() { this.r_ = 0; D.back = 0; this.lp2?.stop(); this.lp2 = null; AU.play('tape_go', -7); const k = e => e.t <= D.t; this.log = this.log.filter(k); this.booms = this.booms.filter(k); this.TL.more = this.TL.more.filter(k); this.TL.em = this.TL.em.filter(e => e.t0 <= D.t); this.TL.ch.clear(); this.undone++ }
  /** backwards: slowly at first, faster the longer he holds it; over the parts in which nothing happened it skips */
  run(dt) {
    this.held += dt; const t = D.t, near = this.booms.filter(b => b.t <= t && b.t > t - 1.1).length, busy = near || RU.awake.some(u => u.mv.length || u.blk?.length) || this.gar.busy(t) || this.booms.some(b => t > b.t && t < b.t + 4.6) || FR.going() || S.lv.parts?.X?.live; let r = lerp(1.0, 3.4, sstep(.8, 5, this.held)); if (near) r = Math.min(r, 1.7); if (this.ro) { /* wound back in one go */ r = near ? Math.max(7, this.ro.r * .3) : Math.max(1.2, Math.min(this.ro.r, (t - this.ro.to) * 2.2 + 2)); this.rr = Math.max(this.rr, r * .5) } else if (!busy) { r = 30; S.pipe.fx.tear = Math.max(S.pipe.fx.tear || 0, .16) } this.rr = lerp(this.rr, r, 1 - Math.exp(-dt * (r > this.rr ? 5 : 16)));
    const left = t - this.ru0; let R_ = this.rr; this.gar.back(dt); if (left <= dt * R_ + .02) { this.whole(); return } /* never past an explosion in one step */ const nx = this.booms.reduce((m, b) => b.t < t && b.t > m ? b.t : m, -1); if (R_ > 4 && nx > 0 && t - dt * R_ < nx + 4.6 && t > nx + 4.6) R_ = Math.max(.5, (t - nx - 4.6) / dt + .5); D.back = R_; this.TL.at(t, clamp(R_, .1, 3.9), dt);
    for (const b of this.booms) { if (b.m || t > b.t + .75) continue; const u = t - b.t; TR.heal(b.p.x, b.p.z, 4.4 * b.s + 1.5, u <= .05 ? 1 : clamp(dt * R_ / u, 0, 1)); if (u <= .05) b.m = true }
  }
  /** nothing left to undo */
  whole() { this.gar.whole(); RU.mend(this.ru0); D.t = this.ru0 + .01; D.back = 0; TR.mend(); for (const h of CARS.hulls) h.whole(); this.log.length = this.booms.length = 0; this.TL.more = []; this.TL.em = this.TL.em.filter(e => e.t0 < this.ru0); this.TL.ch.clear(); this.r_ = 0; this.stuck = true; this.lp2?.stop(); this.lp2 = null; AU.play('tape_go', -7); this.undone++; C4.clear() }
  // ---------------------------------------------------------------- each frame
  play(dt) {
    if (this.ro && this.ranOut(dt)) { const fx = S.pipe.fx; if (this.r_ && fx.tear > 0) fx.tear = Math.max(0, fx.tear - dt * 1.2); return } const p = S.player, [a, b] = this.from.t; this.ck += dt; this.t = b > a ? a + (b - a) * (.5 - .5 * Math.cos(this.ck / (b - a) * 2)) : a; const key = inp.down('fast'); if (!key) this.stuck = false; const want = key && !this.stuck && this.broken && D.t > this.ru0 + .05; if (want && !this.r_) this.roll(); else if (!want && this.r_) this.halt(); if (this.r_) { inp.fire = false; IN.drop(['fire', 'nade', 'charge', 'c_mortar', 'c_drone', 'c_gunship']); this.run(dt) } else { this.TL.at(D.t, -1, dt); this.gar.tick(dt) } if (this.gar.in) { p.hp = 100; p.inv = S.clock + 9 } else this.arms(dt); { const fx = S.pipe.fx; if (fx.tear > 0) fx.tear = Math.max(0, fx.tear - dt * 1.7) } if (p.trg || SHT.live.length || p.fly.length || p.rockets.length) this.act = S.clock; this.edge(p, dt); this.place(p, dt); if (WET[S.lv.id]) this.deck(p, ...WET[S.lv.id])
  }
  /** through a hole in the bridge and into the canal, or over the side of the ship: there is no way up from there, so the tape takes him back to where he stood. up: on her, or on it; down: in the water; firm(p): what he stands on cannot go */
  deck(p, up, down, firm) {
    if (p.gnd && p.pos.y > up) { if (firm(p.pos)) this.dk1 = p.pos.clone(); if (S.clock - (this.dk?.t ?? -9) > .6) { this.dk0 = this.dk; this.dk = { t: S.clock, p: p.pos.clone(), yaw: p.yaw } } return } const q = this.dk0 || this.dk; if (p.pos.y > down || !q) return;
    /* (if that has gone as well, to where he last stood on something that cannot) */ const to = floorAt(q.p.x, q.p.z, q.p.y + .3) > q.p.y - .6 ? q.p : this.dk1 || V(...this.home); p.pos.copy(to); p.vel.set(0, 0, 0); p.yaw = to === q.p ? q.yaw : /* and there is something to see */ (to.x > 0 ? 1 : -1) * Math.PI / 2; p.pitch = 0; p.gnd = true; if (p.slide || p.lie || p.prone) p.crouch = false; S.pipe.fx.tear = 1; AU.play('tape_stop', -6); AU.play('tape_go', -7)
  }
  /** where he is, for whoever wants to know */
  place(p, dt) { if ((this.zt -= dt) > 0) return; this.zt = .3; const z = CO.outside(p.pos.x, p.pos.z) ? CO.name(p.pos.x, p.pos.z) : S.lv.zone?.(p.pos.x, p.pos.y, p.pos.z) || ''; if (z !== this.zq) { this.zq = z; this.zc = 0; return } if (++this.zc === 2 && z && z !== this.zn) { this.zn = z; this.zs = S.clock } }
  /** the end of the tape: nobody filmed any further than this */
  edge(p, dt) { if (CO.on()) { this.land_(p, dt); this.cross(dt); if (p.pos.y < -60 || !(p.pos.y === p.pos.y)) { const [X, Y, Z, yaw] = this.home; this.stand(X, Y, Z, yaw, { name: p.name, team: p.team }) } return } const [x0, x1, z0, z1] = this.from.in || [-292, 292, -400, 176], x = clamp(p.pos.x, x0, x1), z = clamp(p.pos.z, z0, z1), d = Math.min(p.pos.x - x0, x1 - p.pos.x, p.pos.z - z0, z1 - p.pos.z); p.pos.x = x; p.pos.z = z; const k = 1 - sstep(0, 16, d); if (k > 0) { S.pipe.fx.tear = Math.max(S.pipe.fx.tear || 0, k * .42); this.far_ = Math.min(1, (this.far_ || 0) + dt * 2) } else this.far_ = Math.max(0, (this.far_ || 0) - dt * 2); if (p.pos.y < -30 || !(p.pos.y === p.pos.y)) { const [X, Y, Z, yaw] = this.home; this.stand(X, Y, Z, yaw, { name: p.name, team: p.team }) } }
  // ---------------------------------------------------------------- the country round about (far/index.js)
  /** a line for a few seconds: why something cannot be done here */ sorry(t, d = 3.2) { this.so_ = { t, c: S.clock, d } }
  /** Past the edge of the place there is the real country, and the tape goes on for eight miles. Then it runs out: a tear, a clunk, and it winds itself back to where he left */
  land_(p, dt) {
    const out = CO.outside(p.pos.x, p.pos.z), l = CO.left(p.pos.x, p.pos.z), fx = S.pipe.fx; if (this.r_) return; if (!out) { this.tIn = D.t; this.pIn = [p.pos.x, p.pos.y, p.pos.z, p.yaw] } if (l < 700) fx.tear = Math.max(fx.tear || 0, (1 - l / 700) * .34 * (.6 + .4 * Math.sin(S.clock * 7.3) * Math.sin(S.clock * 3.1)));
    if (l < 0 && !this.ro) { this.ro = { t: performance.now(), k: 0 }; AU.play('tape_stop', -2); fx.tear = 1; S.ts = .03; this.gar.seat?.lp?.vol?.(-60) }
  }
  /** from the tape of another place, in the middle of the country between them */
  arrive(h) { const p = S.player; if (!h.kind || !this.gar.bring(h)) p_(h.x, Math.max(TR.height(h.x, h.z), h.kind ? -1e9 : h.y - 3), h.z, h.yaw); this.tIn = D.t; this.pIn = [h.x, TR.height(h.x, h.z), h.z, h.yaw]; this.hi_ = 1; this.th_ = h.th; this.sT = S.clock + 5; AU.play('tape_go', -5) }
  /** half-way to the next place its own tape begins */
  cross(dt) {
    const fx = S.pipe.fx, s = this.gar.seat, c = this.hp_; if (this.hi_ > 0) { fx.tear = Math.max(fx.tear || 0, this.hi_); this.hi_ -= dt * .55 } if (!c) { if (this.r_ || this.ro || (this.hT = (this.hT || 0) - dt) > 0) return; this.hT = .5; const o = HP.due(S.player.pos, s?.t.kind || ''); if (o) { this.hp_ = { o, t: performance.now() }; AU.play('tape_stop', -3) } else if (!this.th_ && s?.t.kind === 'bird' && s.t.y > s.t.gy + 34 && HP.signs(S.player.pos, 'bird').length) { this.th_ = 1; this.sorry('The white signs are other places. Fly to one, and half-way you are on its tape', 9) } return }
    const u = (performance.now() - c.t) / 1000; fx.tear = Math.max(fx.tear || 0, .30 + .70 * clamp(u / 1.3, 0, 1)); if (u > 1.5) fx.fade = clamp((u - 1.5) / .5, 0, 1); if (u > 2.1 && !c.on) { c.on = true; if (!HP.go(c.o.id, S.player, s?.t || null, { th: this.th_ || 0 })) this.hp_ = null }
  }
  /** and while it does that; true: nothing else happens */
  ranOut(dt) {
    const o = this.ro, fx = S.pipe.fx, u = (performance.now() - o.t) / 1000; if (!o.k) { fx.tear = Math.max(fx.tear || 0, .55 + .45 * Math.abs(Math.sin(u * 19))); inp.fire = false; IN.drop(['use', 'fire', 'nade', 'charge', 'melee']); if (u < 1.5) return true; S.ts = 1; o.k = 1; o.to = Math.max(this.ru0 + .02, (this.tIn ?? D.t) - 1.2);
      if (!this.gar.seat || D.t - o.to < .5) { /* on foot: there is nothing that could be wound back but him */ const [x, y, z, yaw] = this.pIn || this.home; p_(x, y, z, yaw); fx.tear = 1; AU.play('tape_go', -5); this.ro = null; S.ts = undefined; return false } this.roll(); o.r = Math.max(6, (D.t - o.to) / 4.2) }
    if (D.t > o.to && this.r_) { this.run(dt); fx.tear = Math.max(fx.tear || 0, .26) } if (!(D.t > o.to) || !this.r_) { if (this.r_) this.halt(); this.ro = null; S.ts = undefined; this.b0h = S.clock; return false } return true
  }
  /** nobody goes down here */
  fail() { const [x, y, z, yaw] = this.home; this.stand(x, y, z, yaw, { name: S.player.name, team: S.player.team }); S.pipe.fx.fade = 1 }
  // ---------------------------------------------------------------- on the picture
  face(x, W_, H, k) {
    x.shadowBlur = 5; this.gar.face(x, W_, H, k); if (this.r_ > 0) { x.textAlign = 'left'; x.font = `${Math.round(40 * k)}px VT323,monospace`; x.fillStyle = '#fff'; const X = S.touch ? 84 : 40 * k; x.fillText('◀◀ REW', X, 76 * k); const s = Math.max(0, D.t - this.ru0), q = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`; x.font = `${Math.round(27 * k)}px VT323,monospace`; x.fillStyle = 'rgba(255,255,255,.8)'; x.fillText(q, X, 104 * k); return }
    if (CO.on()) this.land(x, W_, H, k); const f = S.clock - this.zs, u = clamp(f / .35, 0, 1) * clamp((3.4 - f) / .8, 0, 1); x.textAlign = 'center'; if (this.far_ > 0) { x.globalAlpha = this.far_; x.font = `${Math.round(30 * k)}px VT323,monospace`; x.fillStyle = '#fff'; x.fillText('Nobody filmed any further than this', W_ / 2, H * .30); x.globalAlpha = 1 } else if (u > 0 && S.clock - this.b0_ > 5.2) { x.globalAlpha = u; x.font = `600 ${Math.round(27 * k)}px ${BC}`; x.fillStyle = '#fff'; x.fillText(this.zn, W_ / 2, H * .20); x.globalAlpha = 1 }
    // the one key one has to know about, until he has used it twice
    if (this.undone < 2 && !S.touch && this.broken && !(this.gar.in && !this.booms.length) && S.clock - this.act > 1.3) { const a = clamp((S.clock - this.act - 1.3) / .5, 0, 1), y = H - 70 * k, c = cap('T'); x.globalAlpha = a * .95; x.font = `600 ${Math.round(25 * k)}px ${BC}`; x.fillStyle = '#ffcf5e'; const t = `Hold ${c}`, v = ' and it all goes back together', w1 = x.measureText(t).width; x.font = `500 ${Math.round(25 * k)}px ${BC}`; const w2 = x.measureText(v).width; x.textAlign = 'left'; x.fillStyle = '#fff'; x.fillText(v, W_ / 2 - (w1 + w2) / 2 + w1, y); x.font = `600 ${Math.round(25 * k)}px ${BC}`; x.fillStyle = '#ffcf5e'; x.fillText(t, W_ / 2 - (w1 + w2) / 2, y); x.globalAlpha = 1 }
  }
  /** where the place is from out there, and what is left of the tape */
  land(x, W_, H, k) {
    const p = S.player.pos, vt = s => { x.font = `${Math.round(s * k)}px VT323,monospace` }; x.textAlign = 'center'; if (this.ro && !this.ro.k) { x.fillStyle = '#fff'; vt(64); x.fillText('END OF TAPE', W_ / 2, H * .46); vt(30); x.fillStyle = 'rgba(255,255,255,.8)'; x.fillText('Nobody filmed any further than this', W_ / 2, H * .46 + 40 * k); return }
    if (this.so_) { const u = S.clock - this.so_.c, a = clamp(u / .15, 0, 1) * clamp((this.so_.d - u) / .5, 0, 1); if (a > 0) { x.globalAlpha = a; x.font = `600 ${Math.round(25 * k)}px ${BC}`; x.fillStyle = '#ffcf5e'; x.fillText(this.so_.t, W_ / 2, H * .72); x.globalAlpha = 1 } else if (u > this.so_.d + 1) this.so_ = null }
    if (this.hp_) { x.fillStyle = '#fff'; vt(30); x.fillText('NEXT TAPE', W_ / 2, H * .40); vt(58); x.fillText(this.hp_.o.name.toUpperCase(), W_ / 2, H * .40 + 54 * k); vt(30); x.fillStyle = 'rgba(255,255,255,.8)'; x.fillText(HP.DAY[this.hp_.o.id], W_ / 2, H * .40 + 92 * k); return }
    /* where the other places are, for whoever is out there or high enough to see that far */ const t_ = this.gar.seat?.t; if (S.clock < (this.sT || 0)) return; /* (white on a white haze: it needs its shadow) */ const sh = [x.shadowColor, x.shadowBlur]; if (CO.outside(p.x, p.z) || t_?.kind === 'bird' && t_.y > t_.gy + 24) for (const o of HP.signs(p, t_?.kind || '')) { const q = this.proj(V(o.x, p.y + (o.d > 900 ? 0 : 30), o.z), W_, H); if (q.out) continue; const y = q.y - 20 * k; x.globalAlpha = .92; x.shadowColor = 'rgba(0,0,0,.95)'; x.shadowBlur = 9 * k; x.fillStyle = '#fff'; x.beginPath(); x.moveTo(q.x, y + 15 * k); x.lineTo(q.x - 6 * k, y + 5 * k); x.lineTo(q.x + 6 * k, y + 5 * k); x.fill(); x.font = `600 ${Math.round(18 * k)}px ${BC}`; x.fillText(o.name, q.x, y - 17 * k); x.font = `500 ${Math.round(16 * k)}px ${BC}`; x.fillStyle = 'rgba(255,255,255,.75)'; x.fillText(`${(o.d / 1609.34).toFixed(1)} mi`, q.x, y); x.globalAlpha = 1; x.shadowColor = sh[0]; x.shadowBlur = sh[1] }
    if (!CO.outside(p.x, p.z)) return; const l = CO.left(p.x, p.z), sp = Math.max(8, this.gar.seat?.t.v || 4); if (l < 1500) { const s = Math.max(0, Math.ceil(l / sp)), q = `TAPE LEFT  ${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; if (l > 500 || S.clock % .8 < .55) { vt(34); x.fillStyle = l > 500 ? '#fff' : '#ff8a6a'; x.fillText(q, W_ / 2, 84 * k) } }
    const [d, X, Z] = CO.back(p.x, p.z); if (d < 260) return; const a = clamp((d - 260) / 200, 0, 1) * .92, v = V(X, TR.height(X, Z) + 16, Z); let q = this.proj(v, W_, H), y = q.y - 20 * k, xx = q.x; if (q.out) { const e = this.edge_(q, W_, H, 84 * k); xx = e.x; y = e.y; /* not over the keys, and not over how fast he is */ if (this.gar.seat && !S.touch) { if (xx < 250 * k) y = Math.min(y, H - 222 * k); else if (xx > W_ - 190 * k) y = Math.min(y, H - 140 * k) } x.save(); x.globalAlpha = a; x.translate(xx, y - 24 * k); x.rotate(e.a); x.fillStyle = '#ffcf5e'; x.beginPath(); x.moveTo(13 * k, 0); x.lineTo(-7 * k, -8 * k); x.lineTo(-7 * k, 8 * k); x.fill(); x.restore() } else { x.globalAlpha = a; x.fillStyle = '#ffcf5e'; x.beginPath(); x.moveTo(xx, y + 16 * k); x.lineTo(xx - 7 * k, y + 5 * k); x.lineTo(xx + 7 * k, y + 5 * k); x.fill() }
    x.globalAlpha = a; x.fillStyle = '#fff'; x.font = `600 ${Math.round(20 * k)}px ${BC}`; const m = d / 1609.34; x.fillText(CO.called(), xx, y - 2 * k + (q.out ? 8 * k : -18 * k)); x.font = `500 ${Math.round(18 * k)}px ${BC}`; x.fillStyle = 'rgba(255,255,255,.8)'; x.fillText(m < .19 ? `${Math.round(d * 3.281 / 50) * 50} ft` : `${m.toFixed(1)} mi`, xx, y + (q.out ? 28 * k : 1 * k)); x.globalAlpha = 1
  }
  edge_(q, W_, H, m) { return super.edge(q, W_, H, m) }
  get b0_() { return this.t0_ ??= S.clock }
  tidy() { FR.wide(false); this.gar.seat?.leave(); FX.H.also = AU.H.also = null; FX.setTape(null) }
}
void T;
