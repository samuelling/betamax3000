// Up behind somebody who has not heard you: an arm round his neck, a hand against the back of his head, and for a second and a half there is nothing he can do about it. Then he is heavy, and you let him down.
// Where nobody is to be killed he sleeps it off. (alarm.js finds him there later, if he is left where they walk)
import * as T from 'three'; import { S } from '../state.js'; import * as AU from '../audio.js'; import * as FX from '../fx.js'; import * as C from '../crowd.js'; import { Reach, hold } from './reach.js'; import { clamp, lerp, angd, R } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), yawTo = (x, z, u, v) => Math.atan2(x - u, z - v);
/** how long he is held */ const T_ = 1.55, EYE = [.17, .27, .50];
export class Take {
  /** o: words (what the key does), done(w) */
  constructor(ms, sn, o = {}) { Object.assign(this, { ms, sn, words: 'Take him from behind', on: false }, o); sn.tk = this }
  /** is there one of them he could get hold of just now? */
  who(p) {
    if (this.on || !p.alive || !p.gnd || p.clb || this.ms.cine) return null; let b = null, m = 9; for (const w of this.sn.l) { const s = w.m; if (!s.alive || !w.on || w.st === 'chase' || w.st === 'seen' || w.up === false) continue; const dx = p.pos.x - s.pos.x, dz = p.pos.z - s.pos.z, d = Math.hypot(dx, dz); /* whoever lies flat while they look for him may let one of them come close, and is up behind him the moment he looks the other way */ const low = this.low_(p, w); if (d >= m || d >= (low ? 2.0 : 1.62) || Math.abs(p.pos.y - s.pos.y) > .7) continue; /* he must not be looking this way, and you have to be looking at him */ if (Math.abs(angd(s.yaw + (low ? w.turn || 0 : 0), Math.atan2(-dx, -dz))) < (low ? .95 : 1.5) || Math.abs(angd(p.yaw, yawTo(p.pos.x, p.pos.z, s.pos.x, s.pos.z))) > (low ? 1.5 : 1.0)) continue; m = d; b = w } return b
  }
  low_(p, w) { return !!p.prone && w.st === 'hunt' }
  offer(p) { const w = this.who(p); return w ? [this.low_(p, w) ? 'Up, and take him' : this.words, () => this.go(w), true] : null }
  go(w) {
    S.hud.prompt('');
    const ms = this.ms, m = w.m, p = S.player, r = this.r ||= new Reach(), yaw = m.yaw, k = m.b.scale || 1, at = V(m.pos.x, m.pos.y + 1.47 * k, m.pos.z), P = m.pos.clone(), sn = Math.sin(yaw), cs = Math.cos(yaw); this.on = true; w.took = true; w.on = false; w.mad = false; w.sus = 0; w.loose?.(); m.only = m.blind = false; m.moving = false; m.path = null; m.crouch = false; this.y = 0; this.sh = 0;
    m.rd = { tick: (s, dt) => { s.spd = 0; s.moving = false; this.sh = lerp(this.sh, 1, clamp(dt * 6, 0, 1)); const j = .012 * this.sh; s.pos.set(P.x + sn * .05 * this.sh + R.r(-j, j), P.y, P.z + cs * .05 * this.sh + R.r(-j, j)); s.yaw = s.b.yaw = yaw + Math.sin(S.clock * 19) * .05 * this.sh; s.b.twist = 0; s.b.reach = null; s.sling = s.b.nogun = true; s.play('held', .12) } };
    r.go({ at, yaw, from: [at.x + sn * .50, p.pos.y, at.z + cs * .50], eye: EYE, look: [-.03, .05, -.30], fov: 66, T: .17, reach: .30 }, q => this.grip(q, m), () => { this.on = false; ms.cine = null; ms.thru = false; m.rd = null; this.done?.(w) }); ms.thru = true; ms.cine = dt => r.tick(dt)
  }
  /** everything in the frame of his neck: x to the right, y up, z toward you */
  *grip(r, m) {
    /* his head is where his bones have it, and both hands go with it */ const h = r.h, j = V(), hd = V(0, .15, 0), w = V(), where = () => { C.head(m.b, w); r.g.worldToLocal(w); hd.lerp(w, .6) }, R_ = () => hold.palm(-1, V(hd.x - .080, hd.y - .165, hd.z + .005).add(j), V(-.96, .06, -.26), V(-.12, .10, .98)), L_ = () => hold.palm(1, V(hd.x - .050, hd.y + .030, hd.z + .140).add(j), V(-.16, .16, .97), V(.42, .90, -.12)); h?.R.to(R_, .15, .05); h?.L.to(L_, .20, .05); AU.play('whoosh', -18, 1.25); AU.play('breath_in', -15, .9); const p = S.player; let a = 0, b = 0;
    yield* r.step(T_, (u, t) => { where(); const s = t > .14 ? Math.exp(-(t - .14) * .9) : 0; j.set(.006 * Math.sin(t * 31) * s, .008 * Math.sin(t * 23 + 1) * s - .05 * clamp((t - .95) / .6, 0, 1), .006 * Math.sin(t * 27 + 2) * s); r.eye.set(EYE[0] + .008 * Math.sin(t * 21) * s, EYE[1] - .05 * clamp((t - .9) / .65, 0, 1) + .006 * Math.sin(t * 17) * s, EYE[2]); r.look.y = .05 - .08 * clamp((t - .8) / .7, 0, 1); r.body(); if (t > .13 && !a) { a = 1; AU.play('slap', -15, .7); AU.play('gear', -6, .85); AU.play3('hurt', m.pos, -17, .8, 14, 2); FX.trauma.v = Math.max(FX.trauma.v, .22) } if (t > .8 && !b) { b = 1; AU.play('gear', -11, .72) } }, false);
    /* and he goes down on the spot, without a word */ AU.play('breath_out', -13, .85); m.rd = null; m.hush = true; m.hp = 1; m.shove = 0; m.damage(999, V(p.pos.x, p.pos.y + 1, p.pos.z), this.kill ? { mine: true, how: 'take', team: p.team } : null); if (!this.kill) m.slept = true; h?.R.away(.26); h?.L.away(.26); yield* r.step(.34, u => { r.eye.y = EYE[1] - .05 - .03 * u; r.look.y = -.03 - .34 * u; r.body() })
  }
  cut() { this.on = false; this.ms.thru = false; this.r?.cut() } off() { this.cut(); this.r?.off() }
}
