// Flat on the ground. Hold the crouch button and you go all the way down; out of a run you throw yourself (Z), or a slide you hold on to ends on your belly. Then you go on your elbows with the
// rifle in front of you, one arm after the other. Nothing is steadier to shoot from, there is less of you to hit, and you fit under things. Up again: crouch, or jump to get right to your feet.
import { S } from './state.js'; import { W, floorAt, roomAt } from './world.js'; import { height, vegAt } from './terrain.js'; import * as FX from './fx.js'; import * as SL from './slide.js'; import { play } from './audio.js'; import { PAD, cap, buzz } from './pad.js'; import { G } from './gl.js'; import { clamp, lerp, move, sstep, R, TAU } from './util.js';
/** eyes above the ground; how long the button is held; metres a second on the elbows, and in a hurry; how low a gap may be with your face turned sideways in the dirt */
export const EYEP = .315, HOLD = .26, CRAWL = 1.15, QUICK = 1.95, TALL = .255;
export const init = p => { Object.assign(p, { prone: false, prK: 0, prH: 0, prU: false, prW: false, prPh: 0, prA: 0, prL: 0, prT: -9, prN: 0, prC: 9, prV: 0, prVt: 0, dive: false, skid: 0, skD: 0 }) };
export function reset(p) { p.prone = p.dive = p.prU = p.prW = false; p.prK = p.prA = p.prH = p.skid = p.prL = p.prV = 0; p.prC = 9 }
const wet = p => (W.sea ? W.sea(p.pos.x, p.pos.z) : -9) - p.pos.y, can = p => p.gnd && !p.mnt && !p.clb && !p.vlt && !p.rol && !S.ms?.penned && !S.ms?.upright && wet(p) < .30;
/** the crouch button. A tap does what it always did. -> true: that press has been dealt with here */
export function button(p, I, dt) {
  const on = I.down('crouch'), hit = I.hit('crouch'); let mine = false; if (p.prone && !p.crouch) { p.prone = p.dive = false }
  if (hit) { p.prH = 0; p.prU = p.prW = false; if (p.prone) { rise(p, false); p.prU = mine = true } else if (p.crouch && !p.slide && !p.lie && can(p)) { /* up, or all the way down? That is decided when you let go */ p.prW = mine = true } }
  if (on && !p.prU) { p.prH += dt; if (p.prH > HOLD && (can(p) || p.slide && p.gnd)) { p.prU = true; p.prW = false; down(p) } } else if (!on) p.prH = 0; if (p.prW && !on) { p.prW = false; p.crouch = false }
  if (I.hit('prone')) { if (p.prone) rise(p, false); else if (p.gnd && (p.spr > .45 || p.slide) && p.spd > 4.4 && can(p)) dive(p); else if (can(p)) down(p) } return mine;
}
/** down onto the elbows. A slide goes on for a bit on your front */
export function down(p) {
  const v = p.slide ? p.slS : 0; if (p.slide) { SL.stop(p, false); p.lie = p.flat = false } if (v > 2) { p.skid = v * .8; p.skD = p.slD } p.lie = false; p.prone = p.crouch = true; p.prT = S.clock; p.prPh = 0; p.dip.v -= 1.5; p.kr.v += .5; p.prN++; S.set.prn = (S.set.prn || 0) + 1; play('prone_dn', -5, R.r(.95, 1.05)); play('gear', -9, R.r(.85, .95)); buzz('land', .22);
}
/** head first out of a run */
export function dive(p) {
  if (p.slide) SL.stop(p, true); const h = Math.hypot(p.vel.x, p.vel.z) || 1, v = clamp(h + .9, 6, 8.2); p.vel.x *= v / h; p.vel.z *= v / h; p.vel.y = 2.75; p.gnd = false; p.edT = -9; p.dive = p.prone = p.crouch = true; p.lie = false; p.skid = 0; p.prT = S.clock; p.prN++; S.set.prn = (S.set.prn || 0) + 1; p.kr.v += 1.1; p.kz.v -= .5; play('slide_up', -4, .86); play('gear', -3, .9);
}
/** back up, as far as there is room */
export function rise(p, stand) {
  const h = roomAt(p.pos.x, p.pos.z, p.pos.y, .24, .04) - p.pos.y; if (h < 1.24) { if (S.clock > (p.prNo || 0)) { p.prNo = S.clock + 1.2; S.hud.feed('No room to get up') } return false } p.prone = p.dive = false; p.crouch = !stand || h < 1.8; p.skid = 0; p.dip.v += .7; play('slide_up', -8, stand ? 1.04 : .94); play('gear', -13); return true;
}
/** how fast, this moment: a pull, and a pull. m: how far the stick is over */
export function pace(p, I, m, dt) {
  const go = m > .15 && S.clock - p.prT > .34 && !p.dive, tight = p.prC < .5, quick = I.run && I.mz > .3 && !p.aim && !I.fire && p.rel <= 0 && !tight, v = quick ? QUICK : tight ? .72 : CRAWL, was = Math.floor(p.prPh / Math.PI); p.prQ = go && quick; if (go) p.prPh += dt * v * 3.05 * (p.aim ? .6 : 1) * (.55 + .45 * Math.min(1, m)); if (go && Math.floor(p.prPh / Math.PI) !== was) drag(p, quick);
  return go ? v * (.42 + .92 * Math.abs(Math.sin(p.prPh))) * (I.fire && !p.aim ? .3 : 1) : 0;
}
/** one pull: cloth and buckles over whatever is there */
function drag(p, q) { const s = p.foot(); play('crawl', q ? -7 : -13, R.r(.92, 1.08) * (q ? 1.08 : 1)); if (R() < (q ? .8 : .35)) play('cloth', q ? -9 : -14, R.r(.8, 1)); if (/sand|gravel/.test(s) && R() < .7) { const e = floorAt(p.pos.x, p.pos.z, p.pos.y + .4), sd = Math.sin(p.prPh + .1) > 0 ? 1 : -1, c = Math.cos(p.yaw), n = Math.sin(p.yaw); FX.puff('puff', p.pos.x + c * .3 * sd - n * .5, e + .05, p.pos.z - n * .3 * sd - c * .5, { life: R.r(.5, .9), size: [.12, .55], col: S.lv?.dirt || [.50, .42, .31], alpha: .14, vel: [c * sd * .3, .2, -n * sd * .3], drag: 2.4, wind: .5, rot: R() * TAU, f0: 8, f1: 58, fin: .1 }) } p.dip.v -= .10; buzz('step', q ? .5 : .25); S.ms?.crawled?.(p, q) }
/** in the air, or sliding on your chest: where that takes you. null: you go where you want */
export function go(p, dt) {
  if (p.dive) { if (p.gnd && S.clock - p.prT > .08) { p.dive = false; p.skid = Math.hypot(p.vel.x, p.vel.z) * .72; p.skD = Math.atan2(-p.vel.x, -p.vel.z); p.dip.v -= 2.6; p.kr.v += 1.6; FX.trauma.v = Math.min(1, FX.trauma.v + .22); play('prone_dn', 1, .84); play(p.foot(), -2, .8); buzz('land', .7); for (let i = 0; i < 9; i++) { const a = R() * TAU; FX.puff('puff', p.pos.x + Math.sin(a) * .5, p.pos.y + .08, p.pos.z + Math.cos(a) * .5, { life: R.r(.6, 1.3), size: [.2, R.r(.9, 1.5)], col: S.lv?.dirt || [.46, .42, .35], alpha: .16, vel: [Math.sin(a) * 1.4, R.r(.2, .6), Math.cos(a) * 1.4], drag: 2.6, wind: .7, rot: R() * TAU, f0: 8, f1: 58, fin: .1 }) } } else return [p.vel.x, p.vel.z] }
  if (p.skid > 0) { p.skid -= dt * 9.5; if (p.skid <= .4) { p.skid = 0; return null } return [-Math.sin(p.skD) * p.skid, -Math.cos(p.skD) * p.skid] } return null;
}
/** does long grass close over you here? */
const deep = (x, z, y) => { if (W.floors || Math.abs(height(x, z) - y) > .25) return 0; let v = 0; for (const [a, b] of [[0, 0], [.9, 0], [-.9, 0], [0, .9], [0, -.9]]) v += vegAt(x + a, z + b) * .2; return v };
/** Down in the long grass nobody makes you out from further away than this. Then you shoot, and they all do */
export const seenFrom = p => !p.prone || p.prV < .36 ? 1e9 : S.clock < p.hot + 1.2 ? 130 : p.spd > .9 ? 21 : 10;
/** what the muzzle does to the ground, this low over it */
export function fired(p, m, d, w) { const x = m.x + d.x * .5, z = m.z + d.z * .5, y = floorAt(x, z, m.y, .1); if (m.y - y > .6 || p.surf === 'wood' && R() < .5) return; const k = w.long || w.v ? 1.7 : 1; for (let i = 0; i < 2 * k; i++) { const a = R.r(-1.2, 1.2), v = R.r(1.2, 3.2) * k, c = Math.cos(a), s = Math.sin(a); FX.puff('puff', x, y + .05, z, { life: R.r(.5, 1.2), size: [.16, R.r(.7, 1.3) * k], col: S.lv?.dirt || [.46, .41, .33], alpha: .16, vel: [(d.x * c - d.z * s) * v, R.r(.2, .7), (d.z * c + d.x * s) * v], drag: 2.8, wind: .8, rot: R() * TAU, f0: 8, f1: 58, fin: .08 }) } }
/** each frame, before the picture: how far down you are, how hard you are working, and what grass has to give way */
export function ease(p, dt) {
  const on = p.prone, mv = on && p.gnd && !p.dive && p.spd > .12 && !(p.skid > 0) ? 1 : 0; p.prK = move(p.prK, on ? 1 : 0, dt * (on ? p.dive ? 6 : 3.6 : 3.4)); p.prA = lerp(p.prA, mv, 1 - Math.exp(-dt * (mv ? 7 : 5))); let l = 0, c = 9; if (on && p.gnd) { const x = p.pos.x, z = p.pos.z, sn = Math.sin(p.yaw), cs = Math.cos(p.yaw); for (const d of [.35, .7]) l = Math.max(l, floorAt(x - sn * d, z - cs * d, p.pos.y + .1, .3) - p.pos.y - (d > .5 ? .10 : 0)); for (const d of [0, .22, .5]) c = Math.min(c, roomAt(x - sn * d, z - cs * d, p.pos.y, .24, .10) - p.pos.y) } p.prC = c; p.prL = lerp(p.prL, clamp(l, 0, .32), 1 - Math.exp(-dt * 6));
  if (on && (p.prVt -= dt) <= 0) { p.prVt = .2; p.prV = deep(p.pos.x, p.pos.z, p.pos.y) } else if (!on) p.prV = 0; const u = G.uLie.value, k = p.alive ? sstep(0, 1, p.prK) : 0; u.set(-Math.sin(p.yaw), -Math.cos(p.yaw), k, p.ads);
}
/** where the eyes are to be: over what lies in front of your chin, under what hangs over your head */ export const eye = p => Math.max(.13, Math.min(EYEP + p.prL * .9, p.prC - .115));
/** what crawling does to your head: [sideways, up, roll] */
export function head(p, e) { const a = p.prA * (1 - e * .72) * (p.prQ ? 1.35 : 1), s = Math.sin(p.prPh), c = Math.abs(Math.cos(p.prPh)), t = S.clock; return [s * .034 * a, (c - .55) * .030 * a + Math.sin(t * 1.15) * .0016 * p.prK, s * .030 * a + (p.dive ? .05 : 0)] }
/** the gun: across your forearms while you go, one elbow after the other; still on both elbows when you stop */
export function gun(p, o, r, e, low, tube) {
  const k = sstep(0, 1, p.prK) * (1 - low), h = (1 - e) * k, a = sstep(.05, .9, p.prA) * h * (p.rk || p.nt >= 0 || p.ck >= 0 ? 0 : 1), s = Math.sin(p.prPh), c = Math.cos(p.prPh), g = tube ? .35 : 1; if (k <= 0) return; o.y += .022 * h; r.x += .015 * h;
  o.x += (-.050 + .042 * s) * a * g; o.y += (-.034 + .030 * Math.abs(c)) * a; o.z += (.030 - .060 * Math.abs(s)) * a; r.y += (.62 + .15 * s) * a * g; r.z += (.46 + .13 * c) * a * g; r.x += (-.13 + .05 * Math.abs(s)) * a; if (p.dive) { o.z -= .05 * h; o.y += .03 * h; r.x += .10 * h }
  o.x += .008 * s * e * p.prA * k; o.y -= .006 * Math.abs(c) * e * p.prA * k;
}
/** said once, when you have crouched a few times and never gone further */
export function lesson(p, dt) {
  if (!S.rw || S.ms || !S.rw.osd.free) return; if (p.prone && p.prV > .36 && !S.set.prg && S.clock - p.prT > 1.2) { S.set.prg = 1; S.rw.osd.teach('In <em>long grass</em> nobody makes you out from further off than a few steps, as long as you lie down. Until you shoot.', 7); return } if (S.set.prn || p.prSd || S.rw.real < 40) return; if (p.crouch && !p.slide && p.spd < 1) p.prQt = (p.prQt || 0) + dt; if ((p.prQt || 0) < 4) return; p.prSd = 1; S.rw.osd.teach(`Hold ${S.touch && !PAD.on ? 'the crouch button' : cap('C')} and you <em>lie down</em>. There is nothing steadier to shoot from, and you fit under things.`, 7);
}
