// Climbing. Jump at anything whose edge is within reach, higher up if you run at it: hands on the edge, a pull, and you are up there with the speed you came with. Stop pushing forward and you
// hang: left and right along the edge, forward or jump up, crouch lets go, and on the sights you look over it with the pistol in the one hand that is free. Ladders and pipes. And the ground
// when it comes up fast: crouch just before it, and you roll.
import * as T from 'three'; import { S } from './state.js'; import { W, topAt, floorAt, ceilAt, inBox } from './world.js'; import * as FX from './fx.js'; import * as SL from './slide.js'; import { play, loop2 } from './audio.js'; import { PAD, cap, buzz } from './pad.js'; import { HELD } from './assets.js'; import { Hold, facing, mirror, grip } from './hands.js'; import { clamp, lerp, move, sstep, angd, rad, R } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), EYE = 1.66;
/** all from the feet, in metres. HANG: how far below the edge they hang; OUT: how far in front of it the body does. LOW: below this it is a vault. RUN: with a step or two up the wall, AIR: hands stretched, in the air. NEAR: how far off the wall may be when you jump at it without a run */
const HANG = 1.76, OUT = .42, LOW = 1.42, RUN = 3.62, AIR = 2.34, NEAR = 1.5;
/** ladders and pipes: { x, z, y0, y1, nx, nz (which way it faces), k: 'ladder' | 'pipe', w: half as wide as it is, n: how many rungs, lean: how much further in for every metre up, lo: up to where it is the lower half of an extension ladder } x, z are where it is at the top */
const inn = (w, y) => w.lean ? (w.y1 - y) * w.lean : 0;
/** the same for a rung or a side, where a hand is: the two halves of an extension ladder lie one before the other, and the upper one is narrower */
const held = (w, y) => inn(w, y) - (w.lo && y < w.lo + .02 ? .05 : 0), wide = (w, y) => (w.w || .235) - (w.lo && y > w.lo ? .032 : 0);
export const ways = []; export const way = o => { ways.push(o); return o };
export const init = p => { Object.assign(p, { clb: null, stow: 0, clP: 0, clR: 0, clT: -9, clN: 0, tkY: 0, offT: -9, hopT: -9, rol: null, clH: { l: new Hold(), r: new Hold(), kl: 0, kr: 0, sl: V(.19, -.22, 0), sr: V(.19, -.22, 0) } }) };

// ------------------------------------------------------------------ finding an edge
const seen = (p, fx, fz, d, s, lo, hi) => topAt(p.x + fx * d - fz * s, p.z + fz * d + fx * s, lo, hi);
/** straight ahead, s to the right: how far off the first thing is whose top lies between lo and hi, and how high it is there. null: nothing, or a wall that goes on up */
function edge(p, fx, fz, s, lo, hi, from, to) {
  let d = from, t = null; for (; d <= to; d += .07) { t = seen(p, fx, fz, d, s, lo, hi); if (t !== null) break } if (t === null || t === -1) return null; if (d === from) return from < 0 ? null : [d, t];
  let a = d - .07, b = d; for (let i = 0; i < 4; i++) { const m = (a + b) / 2, u = seen(p, fx, fz, m, s, lo, hi); if (u !== null && u !== -1) { b = m; t = u } else a = m } return [b, t];
}
/** Something to hold on to in front of p, looking along (fx, fz), and where one would stand on top of it. o: lo, hi: how high; to: how far off */
export function ledge(p, fx, fz, o = {}) {
  const lo = p.y + (o.lo ?? LOW), hi = p.y + (o.hi ?? RUN), under = ceilAt(p.x, p.z, p.y) < hi + .5, e = edge(p, fx, fz, 0, lo, hi, under ? -.95 : .12, o.to ?? .95); if (!e) return null; let [d, t] = e;
  const l = edge(p, fx, fz, -.2, t - .5, t + .5, d - .4, d + .4), r = edge(p, fx, fz, .2, t - .5, t + .5, d - .4, d + .4), rx = -fz, rz = fx; let s = 0, k = 0; if (l && r) { k = (r[0] - l[0]) / .4; if (Math.abs(k) > 1.1) k = 0 } else if (l) s = -.10; else if (r) s = .10;
  const ux = rx + fx * k, uz = rz + fz * k, ul = Math.hypot(ux, uz), wx = uz / ul, wz = -ux / ul, x = p.x + fx * d + rx * s, z = p.z + fz * d + rz * s;
  // a building that has been hit is known in half-metre cells: feel for the real edge
  { const f = floorAt(x + wx * .06, z + wz * .06, t + .06, .1); if (f > t - .5 && f < t + .12) t = f; else if (f < t - .5) { const g = floorAt(x + wx * .16, z + wz * .16, t + .1, .12); if (g > t - .5) t = g } }
  let qx = x + wx * .36, qz = z + wz * .36, y = floorAt(qx, qz, t + .42, .5), over = 0; if (y < t - .5) { let w = .08; for (; w < .7; w += .08) if (topAt(x + wx * w, z + wz * w, t - .35, t + .3) === null) break; over = w; if (w >= .7) return null; qx = x + wx * (w + .40); qz = z + wz * (w + .40); y = t }
  const head = ceilAt(qx, qz, y) - y, nook = head < 1.2 || !!S.ms?.nook && inBox(V(qx, y + .7, qz)); if (nook && !(S.ms?.nook && !o.up)) return null; const ox = x - wx * OUT, oz = z - wz * OUT; if (ceilAt(ox, oz, Math.min(p.y, t - 1.2)) < t + .45 || inBox(V(ox + wx * .12, t - .45, oz + wz * .12))) return null;
  const n = floorAt.tilt, sl = over ? 0 : clamp(Math.atan2(y - t, .36), 0, 1.1), mov = W.mov.find(b => !b.dead && Math.abs(b.y + b.hy - t) < .03 && Math.hypot(b.x - x, b.z - z) < Math.hypot(b.hx, b.hz) + .1) || null;
  return { x, y: t, z, wx, wz, q: V(qx, y, qz), low: head < 1.78, over, sl, mov, n, ok: !nook };
}
const look = p => [-Math.sin(p.yaw), -Math.cos(p.yaw)], free = p => p.alive && !p.mnt && p.nt < 0 && p.ck < 0 && !S.ms?.penned && !p.rol;

// ------------------------------------------------------------------ getting on
/** the jump button, on the ground, when there was nothing low enough to vault */
export function jump(p, I) { if (!free(p) || p.slide || I.mz < -.2) return false; const run = p.spd > 4.4 && I.mz > .3, L = ledge(p.pos, ...look(p), { hi: RUN, to: run ? 1.35 + p.spd * .14 : NEAR }); if (!L) return false; start(p, L, run); return true }
/** in the air: held out hands find the edge by themselves if you hold jump, press it again, or fall towards it */
export function air(p, I) { if (!free(p) || S.clock < p.clT || I.mz < -.2) return false; if (!(I.hop || I.hit('jump') || (p.vel.y < -1.4 && I.mz > .3))) return false; const up = p.spd > 4.4 && p.vel.y > -3 ? p.tkY + RUN - p.pos.y : 0, L = ledge(p.pos, ...look(p), { lo: .92, hi: Math.max(AIR, up), to: .72 + clamp(p.spd * .03, 0, .25) }); if (!L || p.vel.y < -15) return false; const w = L.y - p.pos.y > AIR; start(p, L, w, !w); return true }
function start(p, L, run, air) {
  const y1 = L.y - HANG, a = p.pos, rise = Math.max(0, y1 - a.y), far = Math.hypot(L.x - L.wx * OUT - a.x, L.z - L.wz * OUT - a.z), c = p.clb = { k: 'up', L, a: a.clone(), t: 0, run: p.spd > 4.4 || p.spr > .5, wall: !air && rise > .95, was: undefined, pk: 0, s: 0, hx: [-.23, .23], hm: null, st: 0, air };
  c.TA = rise > .05 || far > .34 ? clamp(Math.max(.10 + rise * (run ? .20 : .22), far * (run ? .16 : .19)), .11, .52) : 0; if (air) { c.TA = clamp(Math.hypot(rise, far) / 6.5, .07, .26); c.wt = clamp((p.spd - 2) * .018 + -p.vel.y * .012, .02, .16); c.hy = Math.max(0, a.y - .10 + Math.min(0, p.vel.y) * .025 - y1) } c.v = p.vel.clone(); c.got = !c.TA; quit(p); if (c.got) grab(p, .6); else if (!air) { play(p.foot(), -4, .95); play('gear', -6, R.r(.95, 1.1)) } p.clN++; S.set.climbed = (S.set.climbed || 0) + 1;
}
/** both hands are needed: whatever they were doing is over */
function quit(p) { p.rk = null; p.rel = 0; p.cy = -1; p.slide && SL.stop(p, true); p.lie = p.flat = p.crouch = false; p.gnd = false; p.aim = false; p.vlt = null; p.hot = 0 }
function grab(p, k) { p.clb.got = true; play('slap', lerp(-9, -3, k), R.r(.72, .82)); play(p.foot(), lerp(-14, -8, k), .8); play('gear', lerp(-10, -5, k), R.r(.9, 1.05)); buzz('catch', .4 + .4 * k); p.dip.v -= 1.1 * k; p.kr.v += .8 * k }
/** over and done with, one way or another */
export function drop(p) { const c = p.clb; if (!c) return; p.clb = null; c.scr?.stop?.(); if (c.was !== undefined && p.alive) { p.cur = p.nx = c.was; p.view.show(p.w[p.cur].id); p.sw = .3 } p.clE = S.clock }
export function reset(p) { drop(p); p.rol = null; p.stow = p.clP = p.clR = 0; p.clH.kl = p.clH.kr = 0 }
function let_go(p, vx, vy, vz) { drop(p); p.vel.set(vx, vy, vz); p.gnd = false; p.clT = S.clock + .38 }

// ------------------------------------------------------------------ each frame, while you are at it
export function tick(p, dt, I) {
  const c = p.clb; c.t += dt; p.spd = 0; p.spr = move(p.spr, 0, dt * 6); p.gnd = false; p.air = 0; if (c.k === 'way') { onWay(p, c, dt, I); return } const L = c.L; if (L.mov) { ride(p, c, L); if (p.clb !== c) return /* it has gone from under his hands */ } if (c.k === 'hang') { hang(p, c, dt, I); return }
  const hx = L.x - L.wx * OUT, hz = L.z - L.wz * OUT, hy = L.y - HANG + (c.hy || 0);
  if (c.t < c.TA) { const k = c.t / c.TA, e = c.air ? k * (2 - k) : 1 - (1 - k) ** 2.1; p.pos.set(lerp(c.a.x, hx, e), lerp(c.a.y, Math.max(hy, c.air ? hy : c.a.y), e), lerp(c.a.z, hz, e)); p.clP = lerp(p.clP, .05, dt * 8); if (c.wall && c.st < 2 && k > .12 + c.st * .40) { c.st++; play(p.foot(), -3, R.r(.9, 1.05)); play('gear', -7); p.dip.v -= 1.2; p.clR = (c.st % 2 ? 1 : -1) * .035; buzz('land', .35); FX.puff('puff', L.x - L.wx * .06, p.pos.y + .3, L.z - L.wz * .06, { life: .8, size: [.1, .7], col: [.6, .57, .5], alpha: .18, vel: [-L.wx, .2, -L.wz], drag: 3, wind: .4, rot: R() * 6, f0: 8 }) } if (c.t + dt >= c.TA && !c.got) grab(p, clamp(.45 + (c.air ? -c.v.y * .06 : .2), .3, 1)); return }
  if (c.wt > 0) { c.wt -= dt; p.pos.set(hx, hy - Math.sin(Math.min(1, c.wt / .1) * Math.PI) * .05, hz); p.clP = lerp(p.clP, .10, clamp(dt * 16, 0, 1)); return } if (!c.b) { const go = (I.mz > .3 || I.hop) && !I.aim && !(I.mz < -.2) && L.ok !== false; if (!go) { c.k = 'hang'; c.t = 0; c.s = 0; c.o = V(L.x, L.y, L.z); c.dy = c.hy || 0; p.pos.set(hx, hy, hz); return } pull(p, c) }
  const b = c.b; b.t += dt / b.T; const k = Math.min(1, b.t), q = L.q, ey = sstep(0, .90, k), ex = L.over ? sstep(.30, .95, k) : sstep(.36, 1, k), top = L.over ? Math.max(q.y, L.y + .02) : q.y; p.pos.set(lerp(b.a.x, q.x, ex), lerp(b.a.y, top, ey) + (L.over ? .10 * Math.sin(Math.PI * k) : 0), lerp(b.a.z, q.z, ex));
  /* he looks where his hands are pushing, as long as they push: the higher it is, the further down */ p.clP = lerp(p.clP, -(L.over ? .36 : .72) * clamp((q.y - b.a.y) / 1.5, .30, 1) * sstep(.02, .36, k) * (1 - sstep(.56, .92, k)), clamp(dt * 16, 0, 1)); p.clR = lerp(p.clR, b.r * .055 * Math.sin(Math.PI * k), clamp(dt * 12, 0, 1)); if (k > .58 && !b.step) { b.step = true; play(p.foot(), -5, .92); p.dip.v -= .8 } if (I.hit('crouch')) b.sl = true;
  if (k >= 1) { const run = c.run && I.mz > .3 && !L.low, u = L.over ? 3.6 : run ? 5.8 : I.mz > .3 ? 3.4 : .8; drop(p); p.vel.set(L.wx * u, L.over ? -.4 : 0, L.wz * u); p.gnd = !L.over; if (L.low) p.crouch = true; p.dip.v -= 1.2; p.ranT = run ? S.clock : p.ranT; play(p.foot(), -3, .9); play('landing', -12, R.r(.95, 1.1)); if (b.sl && run) SL.slip(p, 7.2) }
}
/** from hanging, or from as high as you already are, up onto it */
function pull(p, c) { const L = c.L, h = L.q.y - p.pos.y; c.k = 'up'; c.b = { a: p.pos.clone(), t: 0, T: clamp(.24 + h * .21, .30, .66) * (c.run ? .86 : 1), r: R() < .5 ? -1 : 1 }; c.t = Math.max(c.t, c.TA); play('vault', -3, R.r(.92, 1.04)); play('gear', -4, R.r(.85, 1)); buzz('vault', 1) }
/** what you hold on to is moving: go with it */
function ride(p, c, L) { const b = L.mov, m = c.m ||= { x: b.x, y: b.y, z: b.z }; if (b.dead) { let_go(p, 0, 0, 0); return } const dx = b.x - m.x, dy = b.y - m.y, dz = b.z - m.z; if (!dx && !dy && !dz) return; m.x = b.x; m.y = b.y; m.z = b.z; for (const v of [p.pos, L.q, c.a, c.o, c.b?.a, L]) if (v) { v.x += dx; v.y += dy; v.z += dz } }

/** hanging by the hands */
function hang(p, c, dt, I) {
  const L = c.L, rx = -L.wz, rz = L.wx, f = look(p), away = f[0] * L.wx + f[1] * L.wz; c.pk = move(c.pk, I.aim ? 1 : 0, dt * 4.6); const e = sstep(0, 1, c.pk);
  // along the edge, as long as it goes on
  if (Math.abs(I.mx) > .3 && !I.aim) { const d = Math.sign(I.mx) * dt * 1.15, s = c.s + d, x = c.o.x + rx * (s + Math.sign(I.mx) * .26), z = c.o.z + rz * (s + Math.sign(I.mx) * .26), g = edge(V(x - L.wx * .5, 0, z - L.wz * .5), L.wx, L.wz, 0, L.y - .3, L.y + .3, .05, .95), y = g && Math.abs(g[1] - L.y) < .25; if (y) { c.s = s; L.x = c.o.x + rx * s; L.z = c.o.z + rz * s; const n = ledge(V(L.x - L.wx * .5, L.y - 1.9, L.z - L.wz * .5), L.wx, L.wz, { lo: 1.5, hi: 2.3, to: .9 }); if (n) { L.y = lerp(L.y, n.y, .2); L.q.copy(n.q); L.low = n.low; L.over = n.over; L.sl = n.sl; L.ok = n.ok } else L.ok = false } }
  c.sw = (c.sw || 0) + dt; p.pos.set(L.x - L.wx * (OUT - .04 * e), L.y - HANG + .33 * e + (c.dy *= Math.exp(-dt * 7)) + Math.sin(c.sw * 1.9) * .006, L.z - L.wz * (OUT - .04 * e)); p.clR = lerp(p.clR, Math.sin(c.sw * 1.3) * .006 - I.mx * .02, clamp(dt * 6, 0, 1)); p.clP = lerp(p.clP, 0, clamp(dt * 6, 0, 1));
  // one hand is enough to hold on: the other has the pistol
  if ((I.aim || I.fire) && c.was === undefined && p.w[1].own) { c.was = p.cur; p.cur = p.nx = 1; p.view.show(p.w[1].id); p.sw = .30; play('switch', -6) } if (c.was !== undefined) { c.idle = I.aim || I.fire || p.rk ? 0 : (c.idle || 0) + dt; if (c.idle > 2.2) { p.cur = p.nx = c.was; p.view.show(p.w[p.cur].id); c.was = undefined } }
  if ((c.chk = (c.chk || 0) - dt) <= 0 && !L.mov) { c.chk = .12; const t = topAt(L.x + L.wx * .1, L.z + L.wz * .1, L.y - .6, L.y + .6); if (t === null) { let_go(p, 0, 0, 0); return } }
  if (I.hit('crouch') || (I.mz < -.5 && (c.dn = (c.dn || 0) + dt) > .16)) { let_go(p, -L.wx * .7, -.4, -L.wz * .7); play('gear', -8); return } if (I.mz > -.5) c.dn = 0;
  const fwd = I.mz > .4; if (!fwd) c.off = true; if (I.hit('jump') && away < -.15) { let_go(p, f[0] * 5.4, 5.0, f[1] * 5.4); play('vault', -5, 1.1); play(p.foot(), -4); return } if ((I.hit('jump') || (fwd && (c.off || c.t > .5))) && !I.aim) { if (L.ok === false) { const n = ledge(p.pos, L.wx, L.wz, { lo: 1.4, hi: 2.2, to: .9, up: true }); if (!n) return; c.L = n; n.mov = L.mov } if (c.was !== undefined) { p.cur = p.nx = c.was; p.view.show(p.w[p.cur].id); c.was = undefined } c.pk = 0; pull(p, c) }
}

// ------------------------------------------------------------------ ladders and pipes
const RUNG = .30, HAND = .34;
/** walking into one, or jumping at it, is enough */
export function mount(p, I) {
  if (!ways.length || !free(p) || S.clock < p.clT || I.mz < .3 || p.aim || p.slide || p.lie) return false; const f = look(p), q = p.pos;
  for (const w of ways) { if (w.dead?.()) continue; const dx = q.x - w.x, dz = q.z - w.z, n = dx * w.nx + dz * w.nz - inn(w, q.y + 1.1), s = Math.abs(dx * w.nz - dz * w.nx); if (n < -.1 || n > (p.gnd ? .72 : 1) || s > (w.w || .2) + .22 || q.y > w.y1 - 1 || q.y < w.y0 - 1.1 || f[0] * w.nx + f[1] * w.nz > -.55) continue; quit(p); p.clb = { k: 'way', w, t: 0, a: q.clone(), y: Math.max(q.y, w.y0 - .05), was: undefined, hy: [0, 0], hf: [0, 0], ht: [1, 1], pk: 0, run: p.spd > 4.4 }; play('slap', -8, .9); play(w.k === 'pipe' ? 'gear' : 'step_metal', -8); S.set.climbed = (S.set.climbed || 0) + 1; return true } return false;
}
/** down over the edge onto the top of one */
export function down(p) { const q = p.pos, w = ways.find(w => !w.dead?.() && Math.abs(q.y - w.y1 + (w.par || 0)) < .5 && Math.hypot(q.x - w.x, q.z - w.z) < 1.25 + (w.par ? .35 : 0)); return w && free(p) ? () => { quit(p); p.clb = { k: 'way', w, t: 0, a: q.clone(), y: w.y1 - 1.55, was: undefined, hy: [0, 0], hf: [0, 0], ht: [1, 1], pk: 0, dn: true }; p.yaw = Math.atan2(w.nx, w.nz); play('gear', -4) } : null }
function onWay(p, c, dt, I) {
  const w = c.w, off = (w.k === 'pipe' ? .36 : .44) + inn(w, c.y + 1.3), x = w.x + w.nx * off, z = w.z + w.nz * off, f = look(p), away = f[0] * w.nx + f[1] * w.nz, st = I.aim || I.fire && c.was !== undefined; c.pk = move(c.pk, st ? 1 : 0, dt * 5);
  let v = st ? 0 : I.mz * (w.k === 'pipe' ? 2.2 : I.run ? 3.9 : 2.9); if (Math.abs(I.mz) < .25) v = 0; if (c.dn) v = 0; if (c.sl) { v = -7.4; if (I.mz > .3) c.sl = false } if (I.hit('crouch') && !c.sl) { if (w.k === 'ladder') { c.sl = true; c.scr = loop2('scrape_hard', -10); c.scr?.rate?.(1.3) } else { let_go(p, w.nx, 0, w.nz); return } } if (!c.sl && c.scr) { c.scr.stop(); c.scr = null }
  c.v = lerp(c.v || 0, v, clamp(dt * 13, 0, 1)); c.y += c.v * dt; const k = Math.min(1, c.t / (c.dn ? w.par ? .85 : .42 : .16)), e = k * k * (3 - 2 * k), up = c.dn && w.par ? Math.sin(Math.PI * Math.min(1, k * 1.25)) * (w.par + 1.0) * (k < .8 ? 1 : 0) : 0; if (c.dn && k >= 1) c.dn = false; const low = floorAt(x, z, c.y + .3, .5); if (c.y <= low + .01 && c.v <= 0 && c.t > .2) { const s = c.sl; drop(p); p.pos.set(x, low, z); /* it ended on a ledge: whoever still holds the stick back does not walk off it */ if (w.par && low > floorAt(x + w.nx * 1.4, z + w.nz * 1.4, low, .3) + 1.2) p.heel = true; p.gnd = true; p.vel.set(0, 0, 0); p.clT = S.clock + .35; play(p.foot(), s ? -1 : -5, .9); if (s) { play('landing', -4); p.dip.v -= 2 } return }
  p.pos.set(lerp(c.a.x, x, e), lerp(c.a.y, c.y, e) + up, lerp(c.a.z, z, e)); p.clR = lerp(p.clR, Math.sin(c.y / RUNG * Math.PI) * .012, clamp(dt * 10, 0, 1)); p.clP = lerp(p.clP, 0, clamp(dt * 8, 0, 1));
  // hand over hand: each lets go once the body has left it behind
  const G = w.k === 'pipe' ? HAND : RUNG, at = (c.y + EYE + (w.k === 'pipe' ? .10 : .06) - w.y0) / G, N = w.n ?? Math.floor((w.y1 - w.y0 - .2) / G); for (const i of [0, 1]) { const n = Math.min(2 * Math.round((at - i) / 2) + i, N - (N - i & 1)); if (c.t < .02) { c.hy[i] = c.hf[i] = n; c.ht[i] = 1 } else if (c.ht[i] >= 1 && Math.abs(n - c.hy[i]) > 1.2) { c.hf[i] = c.hy[i]; c.hy[i] = n; c.ht[i] = 0; if (!c.sl) { play(w.k === 'pipe' ? 'gear' : 'step_metal', w.k === 'pipe' ? -11 : -10, R.r(.95, 1.25)); buzz('switch', 1) } } c.ht[i] = Math.min(1, c.ht[i] + dt * (c.sl ? 30 : 7.5)) }
  if ((I.aim || I.fire) && c.was === undefined && p.w[1].own) { c.was = p.cur; p.cur = p.nx = 1; p.view.show(p.w[1].id); p.sw = .30; play('switch', -6) } if (c.was !== undefined && !st && !p.rk && (c.idle = (c.idle || 0) + dt) > .5) { p.cur = p.nx = c.was; p.view.show(p.w[p.cur].id); c.was = undefined; c.idle = 0 } else if (st) c.idle = 0;
  if (I.hit('jump')) { const o = away > .1; let_go(p, o ? f[0] * 5.2 : w.nx * 3.2, o ? 4.7 : 2.6, o ? f[1] * 5.2 : w.nz * 3.2); play('vault', -5, 1.1); return }
  if (c.y > w.y1 - 1.2 && c.v > 0 && !w.end) { const L = ledge(V(w.x + w.nx * .44, w.y1 - 1.75, w.z + w.nz * .44), -w.nx, -w.nz, { lo: 1.45, hi: 2.1, to: 1.2 }) || { x: w.x, y: w.y1, z: w.z, wx: -w.nx, wz: -w.nz, q: V(w.x - w.nx * .5, w.y1, w.z - w.nz * .5), low: false, over: 0, sl: 0, mov: null }; if (c.was !== undefined) { p.cur = p.nx = c.was; p.view.show(p.w[p.cur].id) } p.clb = { k: 'up', L, a: p.pos.clone(), t: 0, dy: 0, TA: 0, run: c.run && I.run, was: undefined, pk: 0, s: 0, hx: [-.23, .23], st: 0, v: V(), got: true }; pull(p, p.clb) }
}

// ------------------------------------------------------------------ and down again
/** the ground, at v metres a second. Under five metres nothing happens; from there on it hurts, and a roll takes most of that away */
export function land(p, v, I) {
  if (v < 7.6) return; const t = S.clock, ask = t - p.slW < .8 || t - p.offT < .45, roll = ask && !S.ms?.penned; let h = v < 12.3 ? 0 : (v - 12.3) * 9.5; if (roll) h *= .3; const w = W.sea ? W.sea(p.pos.x, p.pos.z) - p.pos.y : 0; if (w > .5) h *= clamp(1.4 - w, 0, .6);
  if (roll) { const m = Math.hypot(p.vel.x, p.vel.z), f = look(p); p.rol = { t: 0, x: m > 1 ? p.vel.x / m : f[0], z: m > 1 ? p.vel.z / m : f[1], v: clamp(Math.max(m, 4.8), 4.8, 7.4) }; p.slW = p.offT = -9; p.crouch = false; play('slide_in', -3, R.r(1.1, 1.2)); play('gear', -1, .9); play('landing', -3, .9); buzz('land', .8) } else { p.dip.v -= clamp((v - 7) * .5, 0, 3); p.vel.x *= .35; p.vel.z *= .35; FX.trauma.v = Math.min(.6, FX.trauma.v + clamp((v - 8) * .05, 0, .4)); if (v > 10) play('breath_out', -8, .8) }
  if (h > 2) p.damage(h, p.pos, 'fall');
}
/** over one shoulder and up again: the head goes under, the feet come round, and most of the speed is still there */
export function rolling(p, dt, I) { const r = p.rol; r.t += dt / .60; const k = Math.min(1, r.t), v = r.v * lerp(1, .78, k); p.vel.x = r.x * v; p.vel.z = r.z * v; p.clP = -1.05 * Math.sin(Math.PI * Math.pow(k, .82)); p.clR = .38 * Math.sin(Math.PI * k); p.rolH = Math.sin(Math.PI * Math.pow(k, .85)); if (k > .62 && !r.up) { r.up = true; play(p.foot(), -4); play('gear', -6) } if (k >= 1) { p.rol = null; p.rolH = 0; p.ranT = S.clock; if (!p.gnd) return } }

// ------------------------------------------------------------------ what your hands do
/** for the right hand, on an edge: x to the right along it, y up, z towards you, from the point of the edge the hand is at */
const H = (f, b, p, th, fg) => { const h = new Hold(); h.q.copy(facing(f, b)); h.p.set(...p); th.forEach((v, i) => { h.a[i] = v }); fg.forEach((v, i) => { h.a[5 + i] = v }); return h };
const HOOK = H([-.06, 1, -.12], [0, .12, 1], [.004, -.121, .037], [18, -8, 4, 16, 14], [4, 58, 36, 12, 1, 60, 36, 12, -1, 60, 36, 12, -4, 58, 36, 12]), FLAT = H([-.42, -.02, -1], [.03, 1, .06], [.03, .044, .030], [-6, -6, -4, 8, 8], [5, 4, 9, 6, 1, 3, 8, 6, -2, 3, 8, 6, -6, 5, 9, 6]);
const ARM = .66, _P = V(), _Q = new T.Quaternion(), _M = new T.Matrix4(), _x = V(), _y = V(), _z = V(), ci = new T.Quaternion(), mp = V(), mq = new T.Quaternion(), tH = new Hold();
/** a hand on its way to the next hold lets go: k 0 closed, 1 open. Round an upright it lies aslant with the thumb up, as on a rope (c_pole); over a rung the knuckles are on top (c_rung). Both were solved in tools/forge/hold.py */
const open = (o, k) => { if (k <= 0) return; const a = o.a; a[0] += 12 * k; a[3] *= 1 - .6 * k; a[4] *= 1 - .6 * k; for (let f = 0; f < 4; f++) { a[6 + f * 4] *= 1 - .50 * k; a[7 + f * 4] *= 1 - .58 * k; a[8 + f * 4] *= 1 - .58 * k } };
/** a hold g at the world point P (its axes in Q) as the arm's own space has it: hands and world are seen through different lenses */
export function place(p, s, g, P, Q, o) { const cam = S.cam; ci.copy(cam.quaternion).invert(); const k = Math.tan(rad(cam.fov) / 2) / Math.tan(rad(p.vfov) / 2); _P.copy(P).sub(cam.position).applyQuaternion(ci); _P.x /= k; _P.y /= k; _Q.copy(ci).multiply(Q); if (s < 0) { mirror(_P, _Q, mp, mq) } else { mp.copy(_P); mq.copy(_Q) } o.p.copy(g.p).applyQuaternion(mq).add(mp); { const h = p.clH, b = s < 0 ? h.sl : h.sr, l = o.p.distanceTo(b); if (l > ARM) o.p.sub(b).multiplyScalar(ARM / l).add(b) } o.q.copy(mq).multiply(g.q); o.a.set(g.a) }
/** where the shoulders are while the head looks about: they stay square to the wall */
function shoulders(p, wx, wz, h) { const cam = S.cam, rx = -wz, rz = wx; for (const s of [-1, 1]) { _P.set(rx * s * .19 - wx * .02, -.23, rz * s * .19 - wz * .02).applyQuaternion(ci); _P.x *= s; (s < 0 ? h.sl : h.sr).copy(_P) } }
const mix = (a, b, k, o) => { o.p.lerpVectors(a.p, b.p, k); o.q.slerpQuaternions(a.q, b.q, k); for (let i = 0; i < 21; i++) o.a[i] = lerp(a.a[i], b.a[i], k) }, G0 = new Hold(), P0 = V(), Q0 = new T.Quaternion();
const frame = (wx, wz, tilt, o) => { _x.set(-wz, 0, wx); _z.set(-wx, 0, -wz); _y.set(0, 1, 0); if (tilt) { const c = Math.cos(tilt), s = Math.sin(tilt); _y.set(-wx * s, c, -wz * s); _z.set(-wx * c, -s, -wz * c) } return o.setFromRotationMatrix(_M.makeBasis(_x, _y, _z)) };
/** what hand i is round, at height y, for the shader that hides the fingers behind it (assets.js) */
function round(p, w, i, a, y) {
  const cam = S.cam, q = HELD[i].value, l = w.lean || 0, n = 1 / Math.hypot(l, 1); q[0].set(w.x + w.nx * a - cam.position.x, y - cam.position.y, w.z + w.nz * a - cam.position.z, Math.tan(rad(cam.fov) / 2) / Math.tan(rad(p.vfov) / 2)); q[1].set(-w.nx * l * n, n, -w.nz * l * n, w.k === 'pipe' ? 0 : 1); q[2].set(_x.x, 0, _x.z, w.k === 'pipe' ? w.r || .029 : wide(w, y)); q[3].set((w.y0 - y) / n, RUNG / n, l ? .0155 : .0145, l ? .014 : .007);
}
/** once the camera stands where it will: where both hands go this frame. The gun is out of sight as long as it is not in one of them */
export function hands(p, dt) {
  const h = p.clH, c = p.clb; let kl = 0, kr = 0, fast = 9; HELD[0].value[0].w = HELD[1].value[0].w = 0; ci.copy(S.cam.quaternion).invert(); const arms = c && c.was === undefined; const ez = !c && !p.rol && !!S.ms?.ease_; /* and with the last of it the rifle is there again */ const up_ = arms && c.b?.t > .60; p.stow = move(p.stow, c ? (arms && !up_ ? 1 : 0) : p.rol ? .8 : ez ? 1 : 0, dt / (up_ ? .26 : c ? .12 : ez ? .7 : .24)); if (!c) { h.kl = move(h.kl, 0, dt * 6.5); h.kr = move(h.kr, 0, dt * 6.5); return h.kl > 0 || h.kr > 0 ? h : null }
  if (c.k === 'way') {
    const w = c.w, pole = w.k === 'pipe', G = pole ? HAND : RUNG; shoulders(p, -w.nx, -w.nz, h); frame(-w.nx, -w.nz, 0, Q0); const rail = c.slK = pole ? 0 : move(c.slK || 0, c.sl ? 1 : 0, dt * 8); // sliding down, the hands go round the sides
    for (const s of [-1, 1]) {
      const i = s < 0 ? 0 : 1, e = c.ht[i], u = sstep(.04, .90, e), op = c.sl ? 0 : Math.sin(Math.PI * Math.min(1, e * 1.15)), H = s < 0 ? h.l : h.r, y = w.y0 + lerp(c.hf[i], c.hy[i], u) * G;
      // round a pole the open hand runs up along it; from rung to rung it comes off towards you and down on the next one from above
      const Y = c.sl ? p.pos.y + EYE + .05 - i * .08 : pole ? y : y + op * .035, a = held(w, Y), l = a + (pole ? 0 : Math.sin(Math.PI * u) * .06), sd = pole ? s * op * .026 : s * lerp(.125, wide(w, Y), rail); P0.set(w.x + w.nx * l + _x.x * sd, Y, w.z + w.nz * l + _x.z * sd); place(p, s, grip(pole || rail === 1 ? 'c_pole' : 'c_rung'), P0, Q0, H);
      if (rail > 0 && rail < 1) { place(p, s, grip('c_pole'), P0, Q0, tH); mix(H, tH, rail, H) } open(H, Math.max(op, Math.sin(Math.PI * rail) * .8)); if ((i ? h.kr : h.kl) > .6 && (!i || c.was === undefined)) round(p, w, i, a, Y)
    }
    kl = 1; kr = c.was === undefined ? 1 : 0;
  }
  else {
    const L = c.L, b = c.b, k = b ? Math.min(1, b.t) : 0, m = b ? sstep(.16, .46, k) : 0, rx = -L.wz, rz = L.wx, reach = c.TA && c.t < c.TA ? c.t / c.TA : 1; shoulders(p, L.wx, L.wz, h);
    // along the edge one hand follows the other
    if (c.k === 'hang') for (const i of c.s > (c.hx[0] + c.hx[1]) / 2 ? [1, 0] : [0, 1]) { const to = c.s + (i ? .23 : -.23), M = c.hm; if (M && M.i === i) { M.t = Math.min(1, M.t + dt * 7); c.hx[i] = lerp(M.a, M.b, M.t * M.t * (3 - 2 * M.t)); if (M.t >= 1) c.hm = null } else if (!M && Math.abs(to - c.hx[i]) > .17) { c.hm = { i, t: 0, a: c.hx[i], b: to + Math.sign(to - c.hx[i]) * .10 }; play('gear', -14, R.r(1, 1.2)); play('slap', -18, .9) } }
    for (const s of [-1, 1]) { const i = s < 0 ? 0 : 1, u = c.k === 'hang' ? c.hx[i] - c.s : s * lerp(.23, .20, m), up = c.hm?.i === i ? Math.sin(Math.PI * c.hm.t) * .05 : 0, sl = L.sl; mix(HOOK, FLAT, m, G0); if (sl && m < 1) { const q = (1 - m) * sl * 57.3; for (let f = 0; f < 4; f++) { G0.a[6 + f * 4] -= q * .62; G0.a[7 + f * 4] -= q * .38 } } frame(L.wx, L.wz, sl * m, Q0); P0.set(L.x + rx * u + L.wx * .01 * m, L.y + up, L.z + rz * u + L.wz * .01 * m); place(p, s, G0, P0, Q0, s < 0 ? h.l : h.r) }
    const on = b ? 1 - sstep(.66, .86, k) : sstep(0, c.wall ? .42 : .8, reach); kl = on; kr = c.was === undefined ? on : 0; fast = b && k > .6 ? 7 : 16;
  }
  h.kl = move(h.kl, kl, dt * fast); h.kr = move(h.kr, kr, dt * fast); return h;
}
/** the gun, down and out of the way */
export function gun(p, o, r) { const s = sstep(0, 1, p.stow); if (!s) return; o.y -= .52 * s; o.x += .10 * s; o.z += .10 * s; r.x -= .75 * s; r.z -= .55 * s; r.y += .25 * s }

// ------------------------------------------------------------------ saying so
/** something in front of you that you could climb: for the small arrows over the crosshair */
export function hint(p, dt) { if ((p.hiT = (p.hiT || 0) - dt) > 0) return p.hi; p.hiT = .14; const c = p.clb; return p.hi = !c && p.alive && p.gnd && !p.aim && p.ads < .1 && free(p) ? (ledge(p.pos, ...look(p), { hi: RUN, to: NEAR }) ? 1 : 0) : c?.k === 'hang' ? 2 : 0 }
export function lesson(p) {
  if (p.mnt || !p.alive || (S.set.climbed || 0) > 5 || p.clS > 1) return; const say = t => S.rw ? S.rw.osd.teach(t, 7) : S.hud.feed(t.replace(/<[^>]+>/g, '')), j = S.touch && !PAD.on ? 'the jump button' : cap('Space'), busy = S.rw && !S.ms && (!S.rw.osd.free || S.rw.real < 90 || S.rw.lives.length < 2) || S.rw && S.rw.osd.tcT; if (busy) return;
  if (!p.clS && p.hi === 1 && !S.ms?.only && (p.hiN = (p.hiN || 0) + 1) > 40) { p.clS = 1; say(`Two arrows over the crosshair: press ${j} and you <em>climb</em> it. Hold it in the air and your hands find the edge.`) } else if (p.clS === 1 && p.clb?.k === 'hang') { p.clS = 2; say(`Hanging on: ${PAD.on ? 'the stick' : S.touch ? 'the left thumb' : cap('A') + ' ' + cap('D')} along the edge, forward to pull up. <em>Aim</em> to look over it and shoot.`) }
}
