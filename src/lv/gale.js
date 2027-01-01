// The wind comes home. When it went out it came from the east, went through the town in three seconds and took everything that was not brick; wound back it is there again all at once and carries all of it back to where it stood.
// Whoever has a wall between himself and it hears it pass. Whoever stands in the open goes with it. She says so at the beginning: you are going to meet that wind on its way home.
import * as T from 'three'; import { S } from '../state.js'; import { W, ray, hit, floorAt, pushOut } from '../world.js'; import { height } from '../terrain.js'; import * as FX from '../fx.js'; import * as AU from '../audio.js'; import * as RB from '../rubble.js'; import { buzz } from '../pad.js'; import { R, clamp, TAU } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), WEST = V(-1, 0, 0), SOFT = /glass|leaf|sand|dirt|water|cloth/;
/** how far it is to the wall that is between him and it (or nothing): it has to reach from his knees to his head */
function lee(x, y, z, far = 7) { let m = 1e9; for (const h of [.5, 1.35]) { a1.set(x, y + h, z); if (!ray(a1, WEST, far) || SOFT.test(hit.surf) || hit.ref?.car) return 0; m = Math.min(m, hit.t) } return m }
export class Gale {
  constructor() { this.fl = this.fd = this.sk = 0; this.was = undefined; this.spot = null }
  /** the nearest place with a wall before it, and a way there */
  find(p) {
    const L = []; for (let r = 2; r < 54 && L.length < 14; r += 2.6) for (let i = 0, n = Math.round(6 + r * .5); i < n; i++) { const a = (i + (r % 1)) / n * TAU, x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r, y = height(x, z); if (Math.abs(floorAt(x, z, y + 1.2, .5) - y) > .6) continue; const d = lee(x, y, z, 3.4); if (!d || d < .6) continue; a1.set(x, y, z); pushOut(a1, .5, 1.8); if (Math.hypot(a1.x - x, a1.z - z) > .02) continue; L.push([r, V(x, y, z)]) }
    for (const e of L) { if (!W.nav) break; const l = W.nav.path(p, e[1]); if (!l?.length) { e[0] = 1e9; continue } let k = 0, q = p; for (const w of l) { k += Math.hypot(w.x - q.x, w.z - q.z); q = w } e[0] = Math.hypot(q.x - e[1].x, q.z - e[1].z) > 2 ? 1e9 : k } L.sort((a, b) => a[0] - b[0]); return L[0]?.[0] < 1e8 ? L[0][1] : null
  }
  /** t: the tape. at: when it is at x */
  tick(t, rw, at) {
    const p = S.player, fx = S.pipe?.fx, d = Math.min(.1, rw?.dtr || 0); if (this.fd > 0 && this.fl <= 0) { this.fd = Math.max(0, this.fd - d * 1.1); if (fx) fx.fade = Math.max(fx.fade * (this.fd > 0 ? 1 : 0), this.fd) } if (rw?.st !== 'run' || !p?.alive || !rw.me) { this.spot = null; this.was = undefined; this.fl = 0; return } if (this.fl > 0) { this.fly(d, rw); return }
    const left = t - at(p.pos.x); if (left > 17 || left < -2 || /* his way out is before it: he will not be there any more */ left > 0 && rw.me.th > t - left + .2) { this.spot = null; this.was = left; this.calm = false; if (left > 17) this.snd = false; return } const safe = lee(p.pos.x, p.pos.y, p.pos.z) > 0;
    if (left > 0) {
      if (!safe && (!this.spot || (this.sk -= d) < 0)) { this.sk = 2.2; const q = this.find(p.pos); if (q && (!this.spot || q.distanceTo(p.pos) < this.spot.distanceTo(p.pos) - 7)) this.spot = q } /* whoever was after you has seen it too, and runs for a wall of his own */ if (left < 5 && !this.calm) { this.calm = true; rw.calm() }
      if (safe || this.spot) rw.board = { must: true, say: safe ? 'STAY BEHIND' : 'GET BEHIND', name: safe ? 'THIS WALL' : 'BRICK', near: safe, how: '', it: 'THE WIND IS BACK IN', left, p: safe ? p.pos.clone() : this.spot }; if (left < 3.55 && !this.snd) { this.snd = true; AU.play('gale', safe ? -3 : 2) } FX.trauma.v = Math.max(FX.trauma.v, .34 * clamp(1 - left / 3, 0, 1)); this.stream(d, left, p, safe)
    } else this.stream(d, left, p, safe);
    if (this.was > 0 && left <= 0) this.hit(rw, p, safe); this.was = left
  }
  /** what it carries: past the wall, left and right of him, out of the west */
  stream(d, left, p, safe) {
    const k = clamp(1 - Math.abs(left - .1) / 1.5, 0, 1); if (k <= 0) return; this.n = (this.n || 0) + d * 70 * k; while (this.n > 1) { this.n--; const z = p.pos.z + (safe ? (R() < .5 ? -1 : 1) * R.r(2.6, 12) : R.r(-9, 9)), y = p.pos.y + R.r(.2, 5), x = p.pos.x - R.r(4, 16), c = R.r(.5, 1); FX.puff('puff', x, y, z, { life: R.r(.5, 1.1), size: [1.2, R.r(3, 6)], col: [.40 * c, .33 * c, .26 * c], alpha: .30, fin: .05, vel: [R.r(26, 44), R.r(-1, 2), R.r(-2, 2)], drag: .5, wind: 0, rot: R() * TAU }); if (R() < .35) RB.one(R() < .6 ? 'stick' : 'sheet', V(x, y, z), V(1, R.r(-.05, .2), R.r(-.12, .12)), R.r(22, 36), [.34 * c, .26 * c, .18 * c], [R.r(.5, 1.2), .6, R.r(.3, 1.2)], .3) }
  }
  hit(rw, p, safe) {
    if (safe) { FX.trauma.v = Math.max(FX.trauma.v, .8); buzz('blast', .7); AU.play('groan', -6, .8); rw.osd.pop('IT HAS GONE PAST', true, true); rw.slow = Math.min(1, rw.slow + .25); return }
    FX.trauma.v = 1; buzz('blast', 1); AU.play('tank_thud', 3, .8); this.fl = 1.35; this.z_ = R.r(-2, 2); this.to = (this.spot || p.pos).clone(); p.unman?.(true); p.hp = Math.max(14, p.hp - 55); S.hud?.dirs?.push([V(p.pos.x - 6, p.pos.y + 1, p.pos.z), 1.6]); p.vel.set(9, 5.2, this.z_); p.gnd = false
  }
  /** off his feet, and away to the east with everything else; and where he comes to there is a wall */
  fly(d, rw) {
    const p = S.player, fx = S.pipe?.fx; this.fl -= d; p.vel.x = 13; p.vel.z = this.z_; if (this.fl > .7) p.vel.y = Math.max(p.vel.y, 1.2); p.gnd = false; FX.trauma.v = Math.max(FX.trauma.v, .7); this.stream(d, .1, p, false); this.fd = clamp(1 - (this.fl - .1) / .45, 0, 1); if (fx) fx.fade = Math.max(fx.fade, this.fd); if (this.fl > 0) return;
    this.fd = 1; p.pos.copy(this.to); p.pos.y = floorAt(p.pos.x, p.pos.z, p.pos.y + .6, .5); p.vel.set(0, 0, 0); p.gnd = true; p.crouch = true; p.yaw = Math.PI / 2; p.inv = S.clock + 2.5; this.was = -3; AU.play('hurt_0', -2); rw.osd.teach('It takes whoever stands in the open. <em>Brick holds it.</em>', 5)
  }
}
