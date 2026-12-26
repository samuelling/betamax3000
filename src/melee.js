// Close in. A blow is a wind-up, a strike and a follow-through, with the whole man behind it: he takes the last steps himself, the gun stops dead for an instant on what it hits, and whoever it was leaves his feet.
import * as T from 'three'; import { S } from './state.js'; import * as M from './men.js'; import * as FX from './fx.js'; import { ray, hit } from './world.js'; import { mine } from './score.js'; import { play } from './audio.js'; import { clamp, lerp, angd, R } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), REACH = 2.35, LUNGE = 3.7;
/** gun: [when, right, up, back | muzzle up, muzzle left, top left], eyes: [when, forward, up | up, left, tilt]. at: when it lands, T: when it is over */
const MOVE = {
  // the butt comes round from the right, across the jaw
  smash: { at: .175, T: .72, gun: [[0, 0, 0, 0, 0, 0, 0], [.105, .070, .030, .080, -.04, -.58, -.30], [.175, -.335, .015, -.110, -.42, 2.36, -.05], [.265, -.455, -.070, -.050, -.22, 2.95, .34], [.420, -.200, -.230, .010, -.52, 1.05, .20], [.72, 0, 0, 0, 0, 0, 0]], eye: [[0, 0, 0, 0, 0, 0], [.105, -.055, .004, .016, -.065, -.055], [.175, .165, -.018, -.045, .100, .100], [.27, .100, -.022, -.034, .125, .080], [.66, 0, 0, 0, 0, 0]] },
  // straight in with the muzzle, both arms locked behind it
  jab: { at: .135, T: .56, gun: [[0, 0, 0, 0, 0, 0, 0], [.078, .042, -.030, .150, -.10, -.16, -.16], [.135, -.062, .046, -.455, .07, .10, .16], [.205, -.066, .060, -.420, .15, .15, .22], [.340, .010, -.050, -.040, -.12, -.03, -.03], [.56, 0, 0, 0, 0, 0, 0]], eye: [[0, 0, 0, 0, 0, 0], [.078, -.060, -.008, .026, .022, .030], [.135, .185, -.010, -.052, -.028, -.052], [.22, .120, -.014, -.040, -.022, -.036], [.52, 0, 0, 0, 0, 0]] },
  // the pistol, from over the shoulder, down across the face
  whip: { at: .158, T: .60, gun: [[0, 0, 0, 0, 0, 0, 0], [.096, .090, .135, .105, .74, -.30, -.52], [.158, -.135, -.005, -.290, -.22, .66, .66], [.245, -.255, -.140, -.215, -.52, .92, .98], [.380, -.110, -.150, -.020, -.42, .36, .30], [.60, 0, 0, 0, 0, 0, 0]], eye: [[0, 0, 0, 0, 0, 0], [.096, -.050, .016, .042, -.045, -.062], [.158, .140, -.022, -.075, .070, .100], [.25, .085, -.030, -.062, .085, .080], [.56, 0, 0, 0, 0, 0]] }
};
/** between two keys: drawn back easily, thrown hard so that it is fastest where it lands, and let run out */
const at = (K, t, th, o) => { let i = 1; while (i < K.length - 1 && t > K[i][0]) i++; const a = K[i - 1], b = K[i], u = clamp((t - a[0]) / (b[0] - a[0]), 0, 1), e = i === 1 ? 1 - (1 - u) ** 2 : b[0] <= th + 1e-6 ? u ** 1.9 : i === K.length - 1 ? u * u * (3 - 2 * u) : 1 - (1 - u) ** 2.2; for (let k = 1; k < a.length; k++) o[k - 1] = lerp(a[k], b[k], e); return o }, G6 = [0, 0, 0, 0, 0, 0], E5 = [0, 0, 0, 0, 0];
/** who is in front of you, near enough to be hit or to be got at */
function mark(p, far) {
  const c = S.cam.position, e = S.cam.matrixWorld.elements, f = V(-e[8], -e[9], -e[10]); let b = null, m = 1e9; for (const s of S.rw ? M.list : M.teams[1 - p.team]) { if (s.alive === false || s.held || s.hp <= 0 || S.rw && s.team === p.team) continue; const d = s.chest(V()).sub(c), l = d.length(); if (l > far) continue; const k = d.dot(f) / l; if (k < (l < 1.5 ? .30 : l < REACH ? .56 : .84)) continue; const w = l * (1.6 - k); if (w >= m) continue; if (l > 1.1 && ray(c, d.divideScalar(l), l - .45) && !hit.ref?.isMan) continue; m = w; b = s } return b
}
/** on a phone there is no key for it: when somebody is that near, the button under your thumb says so */ export function near(p) { const t = S.clock; if (t - (p.mnT ?? -9) > .12) { p.mnT = t; p.mnB = !p.mnt && !p.clb && p.alive ? mark(p, 2.7) : null } return !!p.mnB && p.mnB.alive !== false }
export function start(p) {
  if (p.mel > 0 || p.mnt || p.clb || p.rol) return; const w = p.w[p.cur], now = S.clock, again = now - (p.mlT ?? -9) < 1.5, id = p.cur === 1 ? 'whip' : again && p.mlK === 'smash' ? 'jab' : 'smash', K = MOVE[id]; const b = mark(p, p.prone ? REACH : LUNGE + (p.spr > .5 ? .7 : 0)); p.ml = { id, K, t: 0, b, hot: 0, done: false, run: p.spr > .5 }; p.mel = K.T; p.mlK = id; p.mlT = now + K.T; void w;
  // he goes after whoever it is: the last steps, in the time the blow takes
  const e = S.cam.matrixWorld.elements, f = [-e[8], -e[10]], n = Math.hypot(...f) || 1; let dx = f[0] / n, dz = f[1] / n, d = p.gnd && !p.prone ? .34 : 0; if (b) { const x = b.pos.x - p.pos.x, z = b.pos.z - p.pos.z, l = Math.hypot(x, z) || 1; dx = x / l; dz = z / l; d = p.prone ? 0 : Math.max(.12, l - 1.02) } p.ml.go = { x: dx, z: dz, v: Math.min(17, d / K.at), t: K.at };
  play('melee', 0, R.r(.80, .90)); play('gear', -3, R.r(.9, 1.05)); if (p.ml.run || b) play('breath_out', -9, R.r(1.25, 1.4))
}
/** while he is going in, nothing else moves him */
export function go(p, dt) { const m = p.ml; if (!m?.go || m.go.t <= 0) return; const g = m.go; g.t -= dt; if (m.b) { const x = m.b.pos.x - p.pos.x, z = m.b.pos.z - p.pos.z, l = Math.hypot(x, z) || 1; if (l < 1.0) { g.v = Math.min(g.v, .4) } else { g.x = x / l; g.z = z / l; g.v = Math.min(17, (l - .98) / Math.max(.03, g.t + dt)) } const Y = Math.atan2(-g.x, -g.z), k = clamp(dt * 17, 0, 1), q = m.b.chest(V()).sub(S.cam.position); p.yaw += angd(p.yaw, Y) * k; p.pitch += (clamp(Math.atan2(q.y + .22, Math.hypot(q.x, q.z)), -1.1, .9) - p.pitch) * k * .7 } if (p.gnd) { p.vel.x = g.x * g.v; p.vel.z = g.z * g.v } if (g.t <= 0) { p.vel.x *= .25; p.vel.z *= .25 } }
export function tick(p, dt) {
  const m = p.ml; if (!m) return; if (m.hot > 0) { /* it has hit something: for the blink of an eye it does not go on */ m.hot -= dt; p.mel = Math.max(.001, p.mel); return } m.t += dt * (m.back ? 1.25 : 1); p.mel = Math.max(0, m.K.T - m.t); if (!m.done && m.t >= m.K.at) { m.done = true; m.t = m.K.at; land(p, m) } if (p.mel <= 0) p.ml = null
}
function land(p, m) {
  const c = S.cam.position, e = S.cam.matrixWorld.elements, f = V(-e[8], -e[9], -e[10]); let b = m.b; if (b && (b.alive === false || b.held || b.chest(V()).distanceTo(c) > REACH + .35)) b = null; b ||= mark(p, REACH);
  if (b) {
    const q = b.eye ? b.eye(V()) : b.chest(V()), a = b.chest(V()).lerp(q, .72), n = c.clone().sub(a).normalize(); m.hot = .062; play('melee_hit', 5, R.r(.76, .84)); play('impact_flesh', 2, R.r(.74, .84)); play('door_kick', -7, R.r(1.35, 1.5)); if (R() < .6) play('helmet', -7, R.r(.9, 1.1)); FX.trauma.v = Math.min(1, FX.trauma.v + .58); p.dip.v -= 1.5; p.kz.v += .9; p.kr.v += .8;
    for (let i = 0; i < 2; i++) FX.puff('spark', a.x + n.x * .05, a.y, a.z + n.z * .05, { life: R.r(.18, .30), size: [.07, R.r(.24, .38)], col: [.075, .006, .005], alpha: .85, vel: [e[0] * R.r(-2.6, -.6) + f.x, R.r(.6, 1.8), e[2] * R.r(-2.6, -.6) + f.z], grav: 6, f0: R.i(24, 31), f1: null, rot: R() * 6.28 }); for (let i = 0; i < 5; i++) FX.puff('puff', a.x + R.r(-.08, .08), a.y + R.r(-.06, .1), a.z + R.r(-.08, .08), { life: R.r(.35, .7), size: [.10, R.r(.4, .75)], col: [.42, .37, .31], alpha: .30, vel: [f.x * R.r(1, 3) - e[0] * R.r(-.5, 2.4), R.r(.2, 1.4), f.z * R.r(1, 3) - e[2] * R.r(-.5, 2.4)], drag: 5, wind: .5, rot: R() * 6.28, f0: 10, f1: 54 });
    b.shove = m.run ? 7.6 : 6.0; b.high = true; b.damage(200, p.pos, mine('melee')); return
  }
  if (!ray(c, f, 1.75)) return; const q = c.clone().addScaledVector(f, hit.t), n = hit.n.clone(), w = hit.surf, r = hit.ref, u = hit.ruin; m.hot = .045; m.back = true; play('melee_hit', -1, R.r(.80, .90)); FX.trauma.v = Math.min(1, FX.trauma.v + .34); p.kz.v += 2.2; p.kr.v += 1.3; r?.damage?.(18, c, mine('melee')); u?.shot(q, .85); FX.impact(q, n, w); if (/wood|metal/.test(w || '')) play('door_kick', -8, R.r(1.2, 1.4))
}
/** where that puts the gun, and the eyes */
export function gun(p, o, r) { const m = p.ml; if (!m) return; at(m.K.gun, m.t, m.K.at, G6); if (m.back) { const k = clamp((m.t - m.K.at) / .16, 0, 1); for (let i = 0; i < 6; i++) G6[i] *= 1 - .5 * k } o.x += G6[0]; o.y += G6[1]; o.z += G6[2]; r.x += G6[3]; r.y += G6[4]; r.z += G6[5] }
export function eyes(p) { const m = p.ml; if (!m) return null; return at(m.K.eye, m.t, m.K.at, E5) }
