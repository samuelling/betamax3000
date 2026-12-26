// Not being noticed. Whoever has the watch walks his beat with a torch; he sees what his light falls on and hears what you do, and what he cannot place he goes and looks at. Whoever is asleep
// turns over first, and then he is not asleep. For places where the first shot would be one too many.
import * as T from 'three'; import { S } from '../state.js'; import * as AU from '../audio.js'; import { W, ray, spots } from '../world.js'; import { clamp, lerp, move, sstep, angd, R, TAU } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), a3 = V(), key = t => 'vo_' + t.toLowerCase().split(' ').map(w => w.replace(/[^a-z]/g, '')).filter(Boolean).slice(0, 3).join('_');
/** what there is to crouch down in, by cells of four metres: [x, z, how far it reaches, how much of you is still to be seen] */
let bush = null; const thick = () => { if (bush) return bush; bush = new Map(); for (const [id, r, k] of [['fern', .85, .52], ['bay_0', 1.1, .34], ['bay_1', 1.1, .34], ['plum_0', 1.1, .34], ['plum_1', 1.1, .34], ['cedar_0', 1.25, .30], ['cedar_1', 1.25, .30], ['cedar_2', 1.25, .30]]) for (const [x, , z] of spots(id)) { const q = (x >> 2) + ',' + (z >> 2); bush.has(q) ? bush.get(q).push([x, z, r, k]) : bush.set(q, [[x, z, r, k]]) } return bush };
export const cover = (x, z) => { const b = thick(), i = x >> 2, j = z >> 2; let k = 1; for (let a = -1; a < 2; a++) for (let c = -1; c < 2; c++) for (const q of b.get((i + a) + ',' + (j + c)) || []) if (Math.hypot(q[0] - x, q[1] - z) < q[2]) k = Math.min(k, q[3]); return k };
/** what a guard says to himself */
const HUH = ['What was that?', 'Who is there?', 'Somebody out there?'], NO = ['Just a deer.', 'Nothing. It is always nothing.', 'I hate these woods.'];

/** somebody awake. o: beat [[x, z, how long he stays there, which way he looks]], torch, far (how far away he can hear at all) */
export class Watch {
  constructor(sn, m, o = {}) { Object.assign(this, { sn, m, beat: [], i: 0, torch: true, st: 'beat', sus: 0, t: 0, w: R.r(.4, 1.6), sw: R() * 9, turn: 0, dip: -.12, see: 0, ck: R() * .1, pt: V(), on: true, hu: 0, deaf: 0 }, o); m.brave = true; m.order = 'hold'; m.crouch = false; m.idle = 'idle2'; m.watch = this; this.home = [m.pos.x, m.pos.z] }
  /** which way his eyes and his light go */ get yaw() { return this.m.yaw + this.turn }
  to(x, z, mode = 0) { const m = this.m; m.go(x, z, mode) }
  /** how fast he would make you out from where he is, per second */
  eyes(p) {
    const m = this.m, q = p.pos, ex = m.pos.x, ey = m.pos.y + 1.62, ez = m.pos.z, dx = q.x - ex, dz = q.z - ez, d = Math.hypot(dx, dz, q.y - m.pos.y); if (d > 34 || !p.alive) return 0; const an = Math.abs(angd(this.yaw, Math.atan2(-dx, -dz))); if (an > 1.25) return d < 1.35 ? .9 : 0;
    const beam = this.torch ? sstep(.34, .15, an) * clamp(1.05 - d / 25, 0, 1) : 0; let fire = 0; for (const [x, z, r] of this.sn.fires) fire = Math.max(fire, clamp(1 - Math.hypot(q.x - x, q.z - z) / r, 0, 1)); const lit = this.sn.dim + beam * 1.05 + Math.pow(fire, 1.4) * .5 * (this.dazzled ? .25 : 1), post = p.prone ? .15 : p.lie ? .20 : p.crouch || p.eh < 1.25 ? .46 : 1, side = an < .6 ? 1 : lerp(1, .30, (an - .6) / .65), v = lit * post * (1 + .45 * clamp(p.spd / 3.5, 0, 1.5)) * (post < 1 ? this.sn.hid : 1) * side * (d < 3 ? 2.1 : 1) * clamp(1.25 - d / 32, .15, 1.1); if (v < .012) return 0;
    let n = 0; a1.set(ex, ey, ez); for (const h of [p.eh - .04, p.eh * .55]) { a2.set(q.x, q.y + h, q.z).sub(a1); const l = a2.length(); if (!ray(a1, a2.divideScalar(l), l - .25)) n++ } return n ? v * 2.1 * (n > 1 ? 1 : .55) : 0
  }
  hear(p, r, k = 1) { const d = Math.hypot(this.m.pos.x - p.x, this.m.pos.z - p.z); if (d > r || this.deaf > 0 || this.sn.gr > 0 || this.st === 'seen') return; const u = 1 - d / r; this.sus = Math.min(d < 1.6 ? 1 : .95, this.sus + (.07 + .34 * u) * k); this.pt.copy(p); this.hu = 2.2; if (this.st === 'beat' && this.sus > .34) this.go('huh') }
  /** a stone: he does not know that it was you */
  lure(p, r) { const d = Math.hypot(this.m.pos.x - p.x, this.m.pos.z - p.z); if (d > r || this.st === 'seen' || this.deaf > 0) return false; this.sus = Math.max(this.sus * .6, .40); this.pt.copy(p); this.lured = true; this.go('huh'); return true }
  go(st) { this.st = st; this.t = 0; const m = this.m; if (st === 'huh') { m.moving = false; m.path = null; this.said = false; this.sn.stir(this) } else if (st === 'look') { const a = Math.atan2(m.pos.x - this.pt.x, m.pos.z - this.pt.z), p = W.nav ? W.nav.spot(this.pt.x + Math.sin(a) * 1.7, this.pt.z + Math.cos(a) * 1.7, undefined, 2, R) : this.pt; this.to(p.x, p.z, 0); this.arr = false } else if (st === 'beat') { this.lured = false; this.w = .4 } else if (st === 'seen') { m.moving = false; m.path = null } }
  say(l, vol = 2) { const t = typeof l === 'string' ? l : l[(this.sn.li = (this.sn.li || 0) + 1) % l.length]; this.sn.say(this.m, t, vol) }
  tick(dt) {
    const m = this.m, p = S.player, now = S.clock; if (!m.alive) return; this.t += dt; this.deaf = Math.max(0, this.deaf - dt); this.hu = Math.max(0, this.hu - dt); if ((this.ck -= dt) <= 0) { this.ck = .09 + R() * .04; this.see = this.eyes(p) } const up = this.sn.gr > 0 ? 0 : this.see * this.sn.k * this.sn.mercy * (this.st === 'huh' && this.t < 1.6 ? .55 : 1); if (up > 0) { this.sus = Math.min(1, this.sus + up * dt); if (up > .12) this.pt.copy(p.pos) } else this.sus = Math.max(this.st === 'look' ? .22 : 0, this.sus - dt * (this.st === 'beat' ? .15 : .055));
    if (this.sus >= 1 && this.st !== 'seen') { this.go('seen'); this.sn.found(this); return } let wt = 0, wd = -.12; const face = (x, z, k = 5) => { const a = angd(m.yaw, Math.atan2(m.pos.x - x, m.pos.z - z)); if (!m.moving) m.yaw += a * clamp(dt * k, 0, 1); return a };
    if (this.st === 'beat') {
      if (!m.moving) { if ((this.w -= dt) <= 0) { const b = this.beat[this.i++ % this.beat.length]; if (b) { this.at = b; this.to(b[0], b[1], 0); this.w = b[2] ?? R.r(1.2, 3) } else this.w = 1 } else { this.sw += dt; if (this.at?.[3] !== undefined && this.t > .3) { m.yaw += angd(m.yaw, this.at[3]) * clamp(dt * 2.4, 0, 1) } wt = Math.sin(this.sw * .9) * .62 } } else { this.sw += dt; wt = Math.sin(this.sw * .75) * .26 } if (this.sus > .34 && this.see > .02) { this.lured = false; this.go('huh') }
    } else if (this.st === 'huh') { const a = face(this.pt.x, this.pt.z, 6); if (this.t > .45 && !this.said) { this.said = true; this.say(HUH) } wt = Math.abs(a) < .5 ? a * .8 : 0; if (this.t > (this.lured ? 1.5 : 2.3)) { if (this.lured || this.sus > .42 || this.hu > 0) this.go('look'); else { this.go('beat') } } }
    else if (this.st === 'look') { const d = Math.hypot(m.pos.x - this.pt.x, m.pos.z - this.pt.z); if (!m.moving && !this.arr || this.t > 11 && !this.arr) { this.arr = true; m.moving = false; this.t2 = 0 } if (this.arr) { this.t2 += dt; if (this.t2 < 1) face(this.pt.x, this.pt.z, 4); wt = Math.sin(this.t2 * 1.5) * 1.05; wd = -.20; if (this.t2 > 4.3) { this.say(NO); this.sus = Math.min(this.sus, .12); this.i = Math.max(0, this.i - 1); this.go('beat') } } else { wt = clamp(angd(m.yaw, Math.atan2(m.pos.x - this.pt.x, m.pos.z - this.pt.z)), -.7, .7); wd = -clamp(Math.atan2(1.0, Math.max(1, d)), .06, .35) } }
    else { face(p.pos.x, p.pos.z, 9); wt = 0; wd = 0 } this.turn = lerp(this.turn, wt, 1 - Math.exp(-dt * 4)); this.dip = lerp(this.dip, wd, 1 - Math.exp(-dt * 4)); void now
  }
}
/** somebody asleep */
class Sleeper {
  constructor(sn, m, k = 1) { this.sn = sn; this.m = m; this.k = k; this.sus = 0; this.zt = R.r(0, 4); this.turned = 0 }
  hear(p, r, k = 1) { const d = Math.hypot(this.m.pos.x - p.x, this.m.pos.z - p.z), q = r * .62; if (d > q || !this.m.rd) return; this.sus += (.05 + .30 * (1 - d / q)) * k * this.k; if (this.sus > .52 && !this.turned) { this.turned = 1; this.sn.turnover(this) } if (this.sus >= 1) { this.sus = 1; this.sn.woke(this) } }
  tick(dt) { if (!this.m.rd) return; if (this.awake) { /* somebody by a fire: he sees no further than it shines */ const p = S.player, d = Math.hypot(this.m.pos.x - p.pos.x, this.m.pos.z - p.pos.z); if (d < 8 && p.alive) { this.sus += dt * (p.lie ? .10 : p.crouch ? .22 : .8) * (1 - d / 8) * this.sn.k; if (this.sus > .52 && !this.turned) { this.turned = 1; this.sn.turnover(this) } if (this.sus >= 1) { this.sus = 1; this.sn.woke(this); return } } } this.sus = Math.max(0, this.sus - dt * .05); if (this.sus < .15) this.turned = 0; const c = S.cam.position, d = this.m.pos.distanceTo(c); if ((this.zt -= dt) <= 0) { this.zt = R.r(3.1, 3.7); if (d < 11 && !this.awake) AU.play3('snore', this.m.pos, -9, (this.pi ||= R.r(.86, 1.14)), 13, 1.8) } }
}
/** ms: the mission. o: fires [[x, z, how far they light]], k (how sharp their eyes are), dim (how much there is to see by without any lamp), found(w), woke(z), stir(w), talk */
export class Sneak {
  constructor(ms, o = {}) { Object.assign(this, { ms, l: [], z: [], fires: [], dim: .040, k: [.58, .86, 1.2][S.set.diff ?? 1], hid: 1, sa: 0, ht: 0, tw: 0, over: false, /* less than 1 for whoever has been found here before */ mercy: 1, snap: spots('dry_branches_medium_01'), light: 0 }, o); this.over = false }
  clear() { this.l.length = this.z.length = 0; this.over = false; this.light = 0; /* a moment to look round before anybody can see you */ this.gr = 3.2 }
  watch(m, o) { const w = new Watch(this, m, o); this.l.push(w); return w }
  sleeper(m, k) { const z = new Sleeper(this, m, k); this.z.push(z); return z }
  drop(w) { const i = this.l.indexOf(w); if (i >= 0) this.l.splice(i, 1) }
  cov(x, z) { return cover(x, z) }
  /** something can be heard, as far away as r */
  noise(p, r, k = 1) { if (this.over) return; for (const w of this.l) w.hear(p, r, k); for (const z of this.z) z.hear(p, r, k) }
  lure(p, r = 17) { let n = 0; for (const w of this.l.slice().sort((a, b) => a.m.pos.distanceTo(p) - b.m.pos.distanceTo(p))) if (n < 1 && w.lure(p, r)) n++; for (const z of this.z) z.hear(p, 7, .7); return n }
  found(w) { if (this.over) return; this.over = true; this.onfound?.(w) } woke(z) { if (this.over) return; this.over = true; this.onwoke?.(z) } stir(w) { AU.play('notice', -10, .92); this.onstir?.(w) } turnover(z) { this.onturn?.(z) }
  say(m, t, vol) { this.talk ? this.talk(m, t, vol) : AU.play3(key(t), m.pos, vol, 1, 45, 5) }
  tick(dt) {
    const p = S.player, q = p.pos; this.gr -= dt; if ((this.ht -= dt) <= 0) { this.ht = .15; this.hid = cover(q.x, q.z) }
    if (p.alive && !this.over) {
      const low = p.crouch || p.lie, run = p.spr > .4; if (p.stepA < this.sa - .3 && p.gnd) this.noise(q, p.lie || p.prone ? .8 : p.crouch ? 2.7 : run ? 19 : 8.5, run ? .55 : low ? .30 : .42); this.sa = p.stepA; if (!this.gd && p.gnd && this.vy < -3.4) this.noise(q, 10, .8); this.gd = p.gnd; this.vy = p.vel.y;
      if (p.gnd && p.spd > .8 && !p.lie && (this.tw -= dt) <= 0) for (const [x, y, z] of this.snap) if (Math.abs(x - q.x) < .62 && Math.abs(z - q.z) < .62 && Math.abs(y - q.y) < .6) { this.tw = 1.1; AU.play3('twig', a3.set(x, y, z), 2, R.r(.92, 1.08), 40, 4); this.noise(a3, low ? 8 : 13, .9); this.ontwig?.(); break }
    }
    for (const w of this.l) if (w.on) w.tick(dt); for (const z of this.z) z.tick(dt); this.eye_ = lerp(this.eye_ ?? .3, this.shown(p), 1 - Math.exp(-dt * 7));
    // how much light is shining in your face
    let g = 0; const c = S.cam.position, e = S.cam.matrixWorld.elements; for (const w of this.l) { if (!w.torch || !w.m.alive) continue; const m = w.m, y = w.yaw, X = c.x - m.pos.x, Y = c.y - m.pos.y - 1.22, Z = c.z - m.pos.z, d = Math.hypot(X, Y, Z); if (d > 42 || d < .3) continue; const al = (-Math.sin(y) * Math.cos(w.dip) * X + Math.sin(w.dip) * Y - Math.cos(y) * Math.cos(w.dip) * Z) / d, me = (e[8] * X + e[9] * Y + e[10] * Z) / d; if (al < .90 || me < .25) continue; const k = sstep(.90, .985, al) * sstep(.25, .75, me) * clamp(1.15 - d / 42, 0, 1); if (k < .05) continue; a1.copy(c); a2.set(-X, -Y, -Z).divideScalar(d); if (!ray(a1, a2, d - .5)) g = Math.max(g, k) } this.light = lerp(this.light, g, 1 - Math.exp(-dt * 14));
  }
  /** how much of you there is to be seen from where nobody in particular stands: the light that falls on you, how you hold yourself, and what you are crouching in. 0 to 1 */
  shown(p) {
    let fire = 0, beam = 0; const q = p.pos; for (const [x, z, r] of this.fires) fire = Math.max(fire, clamp(1 - Math.hypot(q.x - x, q.z - z) / r, 0, 1)); for (const w of this.l) { if (!w.torch || !w.m.alive) continue; const m = w.m, dx = q.x - m.pos.x, dz = q.z - m.pos.z, d = Math.hypot(dx, dz); if (d > 26) continue; const b = sstep(.34, .15, Math.abs(angd(w.yaw, Math.atan2(-dx, -dz)))) * clamp(1.05 - d / 25, 0, 1); if (b <= beam) continue; a1.set(m.pos.x, m.pos.y + 1.4, m.pos.z); a2.set(q.x, q.y + p.eh * .8, q.z).sub(a1); const l = a2.length(); if (!ray(a1, a2.divideScalar(l), l - .25)) beam = b }
    const post = p.prone ? .15 : p.lie ? .20 : p.crouch || p.eh < 1.25 ? .46 : 1; return clamp(Math.pow((.10 + beam * 1.05 + Math.pow(fire, 1.4) * .5) * post * (post < 1 ? this.hid : 1) * (1 + .3 * clamp(p.spd / 3.5, 0, 1.5)), .62), 0, 1)
  }
  /** what hangs round the middle of the picture: a short bow for each of them who has begun to wonder, towards where he is, longer and redder the surer he gets */
  draw(x, W_, H, k) {
    { /* an eye at the foot of the picture: wide open, and they can see all of you; nearly shut, and you are a bush */
      const e = this.eye_ ?? .3, X = W_ / 2, Y = H - 30 * k, w = 17 * k, h = w * lerp(.05, .74, e), hot = e > .62; x.globalAlpha = .9; x.lineJoin = 'round'; for (const [lw, c] of [[4.6, 'rgba(0,0,0,.45)'], [2, hot ? '#ffb03a' : '#ffffff']]) { x.lineWidth = lw * k; x.strokeStyle = c; x.beginPath(); x.moveTo(X - w, Y); x.quadraticCurveTo(X, Y - h * 1.7, X + w, Y); x.quadraticCurveTo(X, Y + h * 1.7, X - w, Y); x.stroke() } x.save(); x.beginPath(); x.moveTo(X - w, Y); x.quadraticCurveTo(X, Y - h * 1.7, X + w, Y); x.quadraticCurveTo(X, Y + h * 1.7, X - w, Y); x.clip(); x.fillStyle = hot ? '#ffb03a' : '#ffffff'; x.beginPath(); x.arc(X, Y, 5.6 * k, 0, 7); x.fill(); x.restore(); x.globalAlpha = 1 }
    const p = S.player, X = W_ / 2, Y = H / 2, R0 = Math.min(W_, H) * .235; x.lineCap = 'round'; for (const w of [...this.l, ...this.z]) { const u = w.sus; w.sh = move(w.sh || 0, u > .05 || w.st && w.st !== 'beat' ? 1 : 0, .06); if (w.sh <= 0) continue; const a = Math.atan2(w.m.pos.x - p.pos.x, -(w.m.pos.z - p.pos.z)) + p.yaw - Math.PI / 2, hot = u > .72, c = w.lured ? '#9fd8ff' : u < .34 ? '#ffffff' : hot ? '#ff5336' : '#ffb03a', s = .10 + .27 * u, r = R0 * (hot ? 1 + .012 * Math.sin(S.clock * 26) : 1); x.globalAlpha = w.sh * (.35 + .6 * Math.min(1, u * 1.8)); x.lineWidth = 9 * k; x.strokeStyle = 'rgba(0,0,0,.35)'; x.beginPath(); x.arc(X, Y, r, a - .37, a + .37); x.stroke(); x.lineWidth = 2 * k; x.strokeStyle = 'rgba(255,255,255,.30)'; x.beginPath(); x.arc(X, Y, r, a - .37, a + .37); x.stroke(); x.lineWidth = 5 * k; x.strokeStyle = c; x.beginPath(); x.arc(X, Y, r, a - s, a + s); x.stroke() } x.globalAlpha = 1
  }
}
void TAU;
