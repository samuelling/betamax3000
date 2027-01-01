// The slide. At a run, crouch once: down on one hip, sights up and firing the whole way if you like. Twice quickly: all the way down on your back, further and lower.
// Momentum against the ground: downhill it carries on, uphill it dies. Jump or crouch gets you up again with the speed you have left; keep running and you come out of it running.
import { S } from './state.js'; import { W, floorAt } from './world.js'; import * as FX from './fx.js'; import { play, loop2 } from './audio.js'; import { PAD, cap } from './pad.js'; import { clamp, lerp, move, angd, R, sstep, TAU } from './util.js'; import { height } from './terrain.js';
const TWICE = .30, RAN = .38, MU = { step_sand: 6.1, step_hard: 5.2, step_wood: 4.5, step_water: 13 };
export const init = p => { Object.assign(p, { slide: 0, slT: -9, slE: -9, slS: 0, slD: 0, slW: -9, slK: 0, flat: false, lie: false, lieT: 0, lieK: 0, ranT: -9, slN: 0 }) };
export function reset(p) { hush(p); p.slide = 0; p.flat = p.lie = false; p.slK = p.lieK = 0; p.slW = p.ranT = -9 }
const soft = p => p.stepS(), hush = p => { if (p.scr) { const l = p.scr; p.scr = null; l.vol(-60); setTimeout(() => l.stop(), 700) } };
/** the crouch button */
export function duck(p) {
  const t = S.clock; if (p.slide) { if (!p.flat && t - p.slT < TWICE) back(p); else stop(p, true); return } if (p.lie) { rise(p); return }
  if (t - p.ranT < RAN && p.spd > 4.2) { if (p.gnd) slip(p); else p.slW = t; return } p.crouch = !p.crouch;
}
/** down onto one hip, with a push; v: at least this fast. Sliding again at once gives less of a push */
export function slip(p, v = 0) {
  const h = Math.hypot(p.vel.x, p.vel.z), t = S.clock, rest = clamp((t - p.slE) / 1.1, 0, 1); if (h < 1) return; p.slide = 1e-3; p.slT = t; p.flat = p.lie = false; p.slS = clamp(Math.max(v, h * lerp(1.02, 1.24, rest)), 5.5, 9.2); p.slD = Math.atan2(-p.vel.x, -p.vel.z); p.crouch = true; p.dip.v -= 1.2; p.kr.v += .8; p.slW = -9; p.slN++; S.set.slid = (S.set.slid || 0) + 1;
  const s = soft(p); play('slide_in', -4, R.r(.95, 1.06)); play(p.foot(), -5, .85); play('gear', -4); hush(p); p.scr = loop2(s === 'step_sand' ? 'scrape_sand' : 'scrape_hard', -5); p.scrS = s; burst(p, 1);
}
/** the second tap: flat on your back, feet first */
function back(p) { p.flat = true; p.slS = Math.min(10, p.slS + 1.2); p.dip.v -= 1.3; p.kr.v += 1; play('slide_in', -4, R.r(.80, .86)); burst(p, 1.3) }
/** up: you leave it on purpose, and keep what speed there is */
export function stop(p, up) { hush(p); p.slide = 0; p.slE = S.clock; if (p.flat && !up) { p.lie = true; p.lieT = 0 } else p.crouch = !up; p.flat = false; if (up) p.ranT = S.clock - .1 }
export function rise(p) { p.lie = false; p.crouch = false; p.dip.v += .8; play('slide_up', -9, R.r(.95, 1.05)) }
/** on your back: you stay there while you aim or shoot; walking off gets you up */
export function lying(p, go, dt) { p.lieT = go && !p.aim && !p.trg ? p.lieT + dt : 0; if (p.lieT > .13) rise(p) }
/** one step of the slide: the speed you have, against the ground and the slope */
export function go(p, dt, I, wade) {
  const a = p.slD, fx = -Math.sin(a), fz = -Math.cos(a), q = p.pos; p.slide += dt; if (p.gnd) {
    const s = soft(p), g = clamp(floorAt(q.x + fx * .7, q.z + fz * .7, q.y + .45) - floorAt(q.x - fx * .3, q.z - fz * .3, q.y + .45), -.8, .5), mu = wade > .05 ? MU.step_water : MU[s] || 5.5; p.slS = Math.min(p.slS - (mu * (p.flat ? .72 : 1) + 8.6 * g) * dt, 11.5);
    const d = angd(a, p.yaw); if (Math.abs(d) < 1.2) p.slD += clamp(d, -.6, .6) * dt * 1.3; p.slD -= I.mx * dt * .85; if (s !== p.scrS && p.scr) { hush(p); p.scr = loop2(s === 'step_sand' ? 'scrape_sand' : 'scrape_hard', -12); p.scrS = s } p.scr?.vol(-3 - 20 * (1 - clamp(p.slS / 8, 0, 1))); p.scr?.rate(.72 + .05 * p.slS); spray(p, dt, wade)
  } else p.scr?.vol(-50); return [fx * p.slS, fz * p.slS]
}
/** after the step: did something stop it, is it over, and a slide asked for in the air begins on landing */
export function after(p, real, was, I) {
  if (p.slide) { if (p.gnd && real < p.slS * .5) p.slS = Math.min(p.slS, real); if (p.slS < 2.3 || p.slide > 3.4) stop(p, !p.flat && I.run && I.mz > .3 && !p.aim && !I.fire) }
  else if (!was && p.gnd && S.clock - p.slW < .7 && p.spd > 3.6) slip(p, 7)
}
/** what to say about it, and when: once you have run a bit and never slid, and once more about the second tap */
export function lesson(p, dt) {
  if (S.set.slid >= 9 || p.tch > 1 || S.ms?.nook) return; if (p.spr > .9) p.ranS = (p.ranS || 0) + dt; const key = S.touch && !PAD.on ? 'the crouch button' : cap('C'), aim = PAD.on ? `Hold ${cap('Right mouse')}` : S.touch ? 'Tap sights' : PAD.tp ? 'Press F' : 'Hold the right mouse button', say = t => S.rw ? S.rw.osd.teach(t, 7) : S.hud.feed(t.replace(/<[^>]+>/g, ''));
  if (!p.tch && !S.set.slid && p.ranS > 3.5 && !S.ms?.only && !S.film && !(S.rw && (!S.rw.osd.free || S.rw.real < 90 || S.rw.lives.length < 2))) { p.tch = 1; say(`Running? Press ${key} to <em>slide</em>. ${aim} and your sights stay up the whole way.`) }
  else if (!S.film && S.set.slid >= 2 && p.tch !== 2 && p.slN && !p.slide && S.clock - p.slE > 1.5 && !(S.rw && S.rw.osd.tcT)) { p.tch = 2; if (S.set.slid < 9) say(`Press ${key} twice quickly to slide <em>on your back</em>: lower, and further.`) }
}
/** how much of each, eased; returns how hard the ground is shaking you */
export function ease(p, dt) { p.slK = move(p.slK, p.slide ? 1 : 0, dt * (p.slide ? 7 : 4.2)); p.lieK = move(p.lieK, p.flat || p.lie ? 1 : 0, dt * (p.flat || p.lie ? 5 : 3)); return p.slide && p.gnd ? clamp(p.slS / 9, 0, 1) : 0 }
/** the gun: from the hip it leans in toward you, on the sights it stays where it belongs; the ground comes up through both arms */
export function gun(p, o, r, e, low, tube, rub) {
  const h = (1 - e) * (1 - low), k = sstep(0, 1, p.slK) * h * (1 - p.lieK * .6), hot = S.clock < p.hot ? .5 : 1, l = sstep(0, 1, p.lieK) * h, t = S.clock, f = rub * lerp(1, .30, e); if (!tube) { o.x -= .034 * k * hot; o.y += .012 * k; o.z += .022 * k; r.z += .30 * k * hot; r.x += .035 * k; r.y -= .05 * k * hot; o.y += .016 * l; r.x += .05 * l } else { o.y += .02 * k; r.z += .10 * k }
  o.x += Math.sin(t * 41) * .0012 * f; o.y += Math.sin(t * 53 + 1) * .0015 * f; r.x += Math.sin(t * 47 + 2) * .0032 * f; r.z += Math.sin(t * 36) * .004 * f;
}
// ---------------------------------------------------------------- what flies up
const lead = (p, d, s = 0) => { const a = p.slD, fx = -Math.sin(a), fz = -Math.cos(a); return [p.pos.x + fx * d - fz * s, p.pos.z + fz * d + fx * s, fx, fz] };
function burst(p, k) { const n = 7 * k | 0; for (let i = 0; i < n; i++) one(p, 1.15) }
/** from the boots: a sheet of sand thrown forward and out to both sides, and the haze it leaves hanging behind */
function one(p, k) {
  const sd = R() < .5 ? -1 : 1, w = p.flat ? .34 : .20, [x, z, fx, fz] = lead(p, (p.flat ? 1.45 : 1.15) + R.r(-.25, .30), sd * w * R.r(.85, 1.9)), y = floorAt(x, z, p.pos.y + .5), v = p.slS, s = soft(p), rx = -fz, rz = fx;
  if (s === 'step_sand') { const wet = height(x, z) < .9 && !W.floors, c = S.lv?.dirt || (wet ? [.30, .25, .19] : [.52, .43, .31]), o = sd * R.r(.6, 2.2), u = v * R.r(.55, .95);
    FX.puff('dirt', x, y - .04, z, { life: R.r(.28, .46), size: [R.r(.26, .46) * k, R.r(.46, .80) * k], col: c, alpha: .9, anchor: 0, f0: 9, f1: 56, vel: [fx * u + rx * o, R.r(.1, .5), fz * u + rz * o], drag: 2.2 }); if (R() < .55) FX.puff('puff', x, y + .10, z, { life: R.r(.7, 1.6), size: [.26, R.r(1, 1.7) * k], col: c, alpha: .26, vel: [fx * v * .45 + rx * o * .5, R.r(.3, 1), fz * v * .45 + rz * o * .5], drag: 2.4, wind: .8, rot: R() * TAU, f0: 8, f1: 58, fin: .08 }) }
  else FX.puff('puff', x, y + .06, z, { life: R.r(.5, 1.1), size: [.16, .85 * k], col: s === 'step_wood' ? [.40, .36, .31] : [.44, .43, .41], alpha: .15, vel: [fx * v * .4 + rx * sd * .6, R.r(.2, .5), fz * v * .4 + rz * sd * .6], drag: 2.6, wind: .6, rot: R() * TAU, f0: 8, f1: 58, fin: .1 });
}
function spray(p, dt, wade) { p.slP = (p.slP || 0) + dt * 4.6 * p.slS; while (p.slP > 1) { p.slP -= 1; if (wade > .05) { const [x, z] = lead(p, R.r(.8, 1.6), R.r(-.4, .4)); FX.water(x, z, R.r(.6, 1), W.sea ? W.sea(x, z) : 0) } else one(p, clamp(p.slS / 7, .45, 1.1)) } }
