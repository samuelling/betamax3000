// The Hour Before, the last minute. The first mine of the war has gone off under a boy from the beach office, and she is lying two metres from there. Nobody needs to be quiet any more. Behind her a
// camp wakes up, in front of her sixty metres of path go down to the lake, with her own lights to the left and right of it; and the boats that she is running to are only just coming in.
import * as T from 'three'; import { S, TEXAS } from '../state.js'; import * as M from '../men.js'; import * as FX from '../fx.js'; import * as AU from '../audio.js'; import { inp } from '../input.js'; import { TT, MINES, CANOE, canoe, shoreAt } from '../lv/ash.js'; import { height } from '../terrain.js'; import { floorAt } from '../world.js'; import { cap } from '../pad.js'; import { V, $ } from './live.js'; import { clamp, lerp, sstep, angd, R } from '../util.js';
const PI = Math.PI, smooth = k => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k) }, yawTo = (x, z, u, v) => Math.atan2(x - u, z - v), e1 = new T.Euler(0, 0, 0, 'YXZ'), q1 = new T.Quaternion(), a1 = V(), a2 = V(), WK = 'Sgt. Weeks';
/** where the path meets the water; the first metres of the way there; where she lies if the tape begins again here */
export const BOATS = [16, shoreAt(16) - 1.2], WAY = [-9, 3], DOWN = [-17.2, -4.6];
/** where those come from who have seen her, how well they shoot, and how close they come */
const FROM = [[-33.5, -17.5, .80, 9], [-37, -11.5, .60, 12], [-30.5, -24, .60, 14]], SIDE = [[37, 29, .55, 12], [41, 36.5, .55, 15]], LONE = 16;
export class Boats {
  constructor(ms) { this.ms = ms; this.ch = []; this.on = false }
  // ---------------------------------------------------------------- up again
  /** c: the camera, lying on its back. She turns over, comes up on one knee, and stands facing the lake */
  up() {
    const ms = this.ms, c = S.cam, p = S.player, A = c.position.clone(), Q = c.quaternion.clone(), f0 = c.fov, y = floorAt(A.x, A.z, A.y + .6), yaw = yawTo(A.x, A.z, ...WAY); let t = 0, said = 0; AU.muffle(1500); AU.play('breath_in', -8, .9);
    const K = [[0, .24, null, 0, 0], [.75, .62, yaw - .9, -.62, .30], [1.45, 1.02, yaw - .25, -.30, .10], [2.2, 1.62, yaw, -.02, 0]];
    ms.cine = dt => {
      const t0 = t; t += dt; const at = v => t0 < v && t >= v; let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], u = smooth((t - a[0]) / (b[0] - a[0])), qa = i ? new T.Quaternion().setFromEuler(e1.set(a[3], a[2], a[4])) : Q, qb = q1.setFromEuler(e1.set(b[3], b[2], b[4])); c.position.set(A.x + Math.sin(t * 5) * .02 * (1 - u), y + lerp(a[1], b[1], u), A.z); c.quaternion.copy(qa).slerp(qb, u); c.fov = lerp(f0, 74, smooth(t / 2.2)); c.updateProjectionMatrix(); c.updateMatrixWorld();
      if (at(.10)) AU.play('gear', -5, .85); if (at(.9)) AU.play('step_grass', -4, .8); if (at(1.6)) AU.play('gear', -8, 1.1); if (t > .35 && !said) { said = 1; ms.say('w7', WK, 'Run, Ruthie! Down to the boats!', 3) }
      if (t >= 2.25) { p.pos.set(A.x, y, A.z); p.vel.set(0, 0, 0); p.yaw = yaw; p.pitch = -.02; p.crouch = p.prone = false; p.prK = 0; p.eh = 1.62; ms.cine = null; ms.go('run') }
    };
  }
  /** the tape was wound back to where she got up: everybody else is where they were then */
  back() {
    const ms = this.ms, L = MINES[0]; for (let i = ms.sq.length - 1; i >= 0; i--) if (ms.sq[i][0] < TT.alarm - .1) ms.sq.splice(i, 1); ms.jump(TT.alarm - .04); ms.scouts.forEach((s, i) => { if (!s.alive) return; s.rd = null; s.moving = false; s.path = null; s.sling = s.b.nogun = s.b.hide = false; const x = i ? L[0] + 3 + (i % 4) * 1.9 : L[0] + 1.15, z = i ? L[1] + 3 + Math.floor(i / 4) * 2.2 + (i % 4) * .9 : L[1] + .55; s.pos.set(x, height(x, z), z); s.order = 'hold'; s.home.copy(s.pos); s.crouch = true; s.led = true }); ms.him = ms.scouts[0]; ms.ex.night = .2;
  }
  // ---------------------------------------------------------------- and away
  run(again) {
    const ms = this.ms, p = S.player; ms.keys = 'boats'; this.on = true; this.t = 0; this.st = 0; this.trap = 0; this.cut = 0; this.tr = []; for (const c of this.ch) if (c.m.alive) M.remove(c.m); this.ch = []; ms.ex.mine[0].m.visible = false; if (again) { this.back(); ms.fade_ = .7; ms.after(.5, () => ms.b.say(WK, 'Run, Ruthie! Down to the boats!', 3)) } p.inv = S.clock + 2.2; p.hp = 100; ms.gog.flip(false, true); p.crouch = false; p.view.hide(false); ms.probe.drop(); S.film = null; ms.lost = true; AU.muffle(4200); ms.after(2.5, () => AU.muffle(20000));
    ms.aim('Down to the boats', BOATS, 2.2); ms.after(again ? .6 : 1.0, () => { this.ch = FROM.map((q, i) => this.man(i, ...q)); if (this.ch[0]) ms.talk('Kessler', 'There goes one! On the path!', this.ch[0].m.pos, 6, 70) });
    ms.after(2.2, () => ms.tell('run', S.touch ? 'Run. <em>And keep clear of your own lights.</em>' : `<kbd>${inp.pad ? cap('L3') : 'Shift'}</kbd>Run. <em>And keep clear of your own lights.</em>`, 6));
  }
  /** three men with torches who have seen somebody get up, right behind her, and two more who were down by the water and come up at her from the side. They run, and shoot from the hip, and run */
  tick(dt) {
    const ms = this.ms, p = S.player, q = p.pos; this.t += dt; if (ms.fade_ > 0) { ms.fade_ = Math.max(0, ms.fade_ - dt); S.pipe.fx.fade = ms.fade_ / .7 } if (this.st) return; const l = this.tr, z0 = l[l.length - 1]; if (!z0 || Math.hypot(z0[0] - q.x, z0[1] - q.z) > .8) l.push([q.x, q.z]); if (this.t > 2.4 && this.t < 9 && !this.cut && q.x > -8) { this.cut = 1; SIDE.forEach((q, i) => this.ch.push(this.man(3 + i, ...q))) }
    const e = S.cam.matrixWorld.elements; for (const c of this.ch) {
      const m = c.m; if (!m.alive) continue; m.tgt = p; m.retT = S.clock + 9; const d = m.pos.distanceTo(q); if (c.go) { /* he has taken the short way */ const [x, z] = c.go, k = Math.hypot(m.pos.x - x, m.pos.z - z); if (k < 1.2) { c.go = null; this.blow(m, x, z); continue } if (!m.moving) m.go(x, z, 2); continue }
      /* she is faster than they are, and they must not be left behind: where she does not look, they come on */ if (c.i < 3 && d > c.d + 15 && ((m.pos.x - q.x) * -e[8] + (m.pos.z - q.z) * -e[10]) < 0) { let w = 0, i = l.length - 1; while (i > 0 && w < c.d + 8) { w += Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]); i-- } if (w > c.d + 5) { const a = l[i], b = l[i + 1], h = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, s = [-1.4, 1.6, .2][c.i]; m.pos.set(a[0] - (b[1] - a[1]) / h * s, 0, a[1] + (b[0] - a[0]) / h * s); m.pos.y = height(m.pos.x, m.pos.z); m.moving = false; c.t = 0 } }
      if ((c.t -= dt) > 0) continue; c.w = !c.w && m.los; const k = clamp((d - c.d * .6) / d, 0, 1), x = lerp(m.pos.x, q.x, k) + R.r(-1.2, 1.2), z = lerp(m.pos.z, q.z, k) + R.r(-1.2, 1.2); m.order = 'hold'; m.crouch = false; m.home.set(x, 0, z); if (d > c.d) m.go(x, z, c.w ? 1 : 2); else { m.moving = false; m.path = null; m.home.copy(m.pos) } c.t = c.w ? R.r(1.0, 1.6) : R.r(.5, .9);
    }
    // one of her lights lies beside the path, and nobody but her can see it
    const L = MINES[LONE], far = Math.hypot(q.x - L[0], q.z - L[1]); if (!this.trap && q.z > 23 && far > 10) { this.trap = 1; const c = this.ch.filter(c => c.m.alive).sort((a, b) => (a.i > 2) - (b.i > 2) || Math.hypot(a.m.pos.x - L[0], a.m.pos.z - L[1]) - Math.hypot(b.m.pos.x - L[0], b.m.pos.z - L[1]))[0]; if (c) { c.go = L; const m = c.m, k = Math.hypot(m.pos.x - L[0], m.pos.z - L[1]); if (k > 13) { const a = Math.atan2(m.pos.x - L[0], m.pos.z - L[1]); m.pos.set(L[0] + Math.sin(a) * 13, 0, L[1] + Math.cos(a) * 13); m.pos.y = height(m.pos.x, m.pos.z) } m.moving = false; m.go(L[0], L[1], 2) } }
    if (Math.hypot(q.x - BOATS[0], q.z - BOATS[1]) < 3.4 || q.z > shoreAt(q.x) - 1.4 && q.x > -4 && q.x < 60) this.shore();
  }
  blow(m, x, z) { const ms = this.ms, y = height(x, z); m.shove = 7; ms.mined?.add(LONE); ms.mk.delete(LONE); ms.ex.mine[LONE].m.visible = false; ms.boom(x, y + .1, z, 1.05, 96); if (m.alive) m.damage(999, V(x, y, z), null) }
  /** one of them. Nobody but her can do him any harm: he would only be shot by a boy behind a tree whom she has never met */
  man(i, x, z, skill, d) { const ms = this.ms, q = S.player.pos, m = ms.put(TEXAS, x, z, height(x, z), yawTo(x, z, q.x, q.z)); m.nick = 'Kessler'; Object.assign(m, { brave: true, skill, knows: 0 }); const hurt = m.damage; m.damage = (a, from, by, hs) => { if (by?.isPlayer || by === S.player || a > 900) hurt.call(m, a, from, by, hs); else m.sup = Math.min(1, m.sup + .1) }; return { m, d, i, t: i * .2, w: 0 } }
  /** whoever carries a light there */ get torches() { return this.ch.filter(c => c.m.alive).map(c => [c.m.pos, c.m.yaw, c.m.yaw, -.10]) }
  // ---------------------------------------------------------------- the lake
  /** up to her knees in it. They come out of the mist, twelve men in three canoes, going where she has just come from */
  shore() {
    if (this.st) return; this.st = 1; const ms = this.ms, c = S.cam, p = S.player, P0 = c.position.clone(), Q0 = c.quaternion.clone(), f0 = c.fov, x = clamp(p.pos.x, 4, 40) + 1.4, z = shoreAt(x) + 2.4, W = V(x, 1.18, z); let t = 0; ms.b.goal(''); ms.b.obj = null; $('#tip').innerHTML = ''; p.inv = 1e9; p.view.hide(true); if (ms.t < 77.5) ms.jump(77.5); for (const k of this.ch) { k.m.tgt = null; k.go = null; if (k.m.alive) k.m.holdAt(clamp(k.m.pos.x, 2, 40), Math.min(k.m.pos.z, z - 24)) }
    const fl = MINES[21], see = V(), back = V(MINES[21][0] - 2, 6.5, MINES[21][1]); let bang = 0;
    ms.cine = dt => {
      const t0 = t; t += dt; const at = v => t0 < v && t >= v, u = smooth(t / 1.7), n = CANOE.map((_, i) => canoe(i, ms.t, {})).filter(o => o.on && o.v > 0)[0] || canoe(0, ms.t, {}); see.lerp(a1.set(lerp(n.pos.x, x + 9, .25), 1.1, n.pos.z), t < .1 ? 1 : 1 - Math.exp(-dt * 3)); const bob = Math.abs(Math.sin(t * 6.4)) * .05 * (1 - u) + Math.sin(t * 2.1) * .012; c.position.lerpVectors(P0, W, u); c.position.y += bob;
      q1.setFromRotationMatrix(new T.Matrix4().lookAt(c.position, see, V(0, 1, 0))); const w = smooth((t - 5.4) / 1.2); if (w > 0) { const yw = yawTo(c.position.x, c.position.z, see.x, see.z), yb = yawTo(c.position.x, c.position.z, back.x, back.z); q1.setFromEuler(e1.set(lerp(Math.atan2(see.y - c.position.y, Math.hypot(see.x - c.position.x, see.z - c.position.z)), .09, w), yw + angd(yw, yb) * w, .06 * Math.sin(w * PI))) } c.quaternion.copy(Q0).slerp(q1, smooth(t / 1.25)); c.fov = lerp(f0, 56, smooth(t / 2.5)) - 8 * w; c.updateProjectionMatrix(); c.updateMatrixWorld();
      for (const k of [.35, .85, 1.4]) if (at(k)) { AU.play('step_water', 0, R.r(.85, 1.05)); FX.water(c.position.x, c.position.z, .8, 0) } if (at(2.0)) AU.play('breath_in', -9, .85); if (at(2.6) || at(4.1)) AU.play3('step_water', a2.copy(n.pos), 4, .7, 80, 14);
      if (t > 6.7 && !bang) { bang = 1; const y = height(fl[0], fl[1]); ms.mk.delete(21); ms.mined?.add(21); ms.ex.mine[21].m.visible = false; ms.boom(fl[0], y + .1, fl[1], 1.2, 0) } S.pipe.fx.fade = sstep(8.0, 9.5, t); if (t > 9.6) { ms.cine = () => { }; this.on = false; ms.finish() }
    };
  }
}
