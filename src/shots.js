// Rounds that take their time: they leave at nine hundred metres a second, slow down, and fall. What they meet, they meet when they get there.
import * as T from 'three'; import { S } from './state.js'; import * as FX from './fx.js'; import * as M from './men.js'; import { W, ray, hit, inBox } from './world.js'; import { meet, dent } from './ruin.js'; import { play3, playD } from './audio.js'; import { R, TAU, clamp } from './util.js'; import { mine } from './score.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), G_ = 9.81, a = V(), b = V(), d = V(), SOFT = /wood|plaster|cloth|glass/;
export const live = []; export const H = { hit: null, done: null, fired: null };         // for a mission: who was hit, where a round ended, that one has left
/** how far below the line of sight a round is after s metres, and when it gets there: zeroed at z metres */
export function fall(w, s, z = 100) { const f = x => { let v = w.v, t = 0, q = 0, y = 0, vy = 0; const h = 2; while (q < x) { const l = Math.min(h, x - q), k = l / v; vy += G_ * k; y += vy * k; t += k; q += l; v -= w.drag * v * l } return [y, t] }, a0 = f(z)[0] / z, r = f(s); return { drop: r[0] - a0 * s, t: r[1], up: a0 } }
const ups = {}; /** the angle a sight is set up by, so that at a hundred metres it is true */ export const zero = w => ups[w.id] ||= fall(w, 100).up;
/** let one go. o: from the eye. m: the muzzle. d_: where it points */
export function shoot(w, o, m, d_, who, how) {
  const up = zero(w), r = { w, p: o.clone(), v: d_.clone().multiplyScalar(w.v), t: 0, who, by: mine(how), how, dm: w.dmg, pen: w.pen, m: m.clone(), o: o.clone(), d0: d_.clone(), far: 0, seen: new Set(), men: 0, tr: 0 }; r.v.y += up * w.v; r.mk = m.clone().sub(o); live.push(r); H.fired?.(r); go(r, .0045); return r
}
/** where a round leaving now would end if nobody moved: { m: whom it meets, hs, t: after how long, p } or null when it meets a wall first. men: who is to be considered */
export function foresee(w, o, d_, who, men) {
  const p = o.clone(), v = d_.clone().multiplyScalar(w.v), u = V(), c = V(), h = .0045, big = w.metal > 20; let pen = w.pen; v.y += zero(w) * w.v; for (let t = 0; t < 2.6; t += h) {
    const s = v.length(); v.y -= G_ * h; v.multiplyScalar(1 - clamp(w.drag * s * h, 0, .2)); u.copy(v).normalize(); let l = v.length() * h, n = 0;
    while (l > 1e-3 && n++ < 6) { const wall = ray(p, u, l) ? hit.t : -1, ws = hit.surf, ref = hit.ref; let b = wall < 0 ? l : wall, m = null, hs = false; for (const q of men) { const x = q.alive && who.test(p, u, q, b); if (x) { b = x[0]; m = q; hs = x[1] } } if (m) return { m, hs, t: t + b / v.length(), p: p.addScaledVector(u, b), L: p.distanceTo(o) }; if (wall < 0) { p.addScaledVector(u, l); break } const soft = SOFT.test(ws), thick = soft ? .55 : ws === 'hard' ? (big ? (ref ? 2.4 : .5) : .12) : big ? .42 : 0; let q = null; if (pen-- > 0 && thick && !(ref && !big)) for (let e = b + .05; e < b + thick; e += .05) { c.copy(p).addScaledVector(u, e); if (!inBox(c)) { q = e; break } } if (q === null) return { m: null, ref, t: t + b / v.length(), p: p.addScaledVector(u, b), L: p.distanceTo(o) }; p.addScaledVector(u, q + .02); l -= q; v.multiplyScalar(soft ? .96 : .74) }
  } return null
}
/** one stretch of its way */
function go(r, dt) {
  const v = r.v.length(); r.v.y -= G_ * dt; r.v.multiplyScalar(1 - clamp(r.w.drag * v * v * dt / v, 0, .2)); a.copy(r.p); let l = v * dt; d.copy(r.v).normalize(); r.t += dt; let guard = 0, o = a.clone();
  while (l > 1e-3 && guard++ < 8) {
    let wall = ray(o, d, l); const si = wall && hit.site; if (si && !si.r && meet(si)) wall = ray(o, d, l); const wt = wall ? hit.t : l, wn = hit.n.clone(), ws = hit.surf, wr = hit.ref, ru = hit.ruin; let best = wt, man = null, hs = false;
    for (const s of S.rw ? M.list : M.teams[1 - r.who.team]) { if (r.seen.has(s)) continue; const q = r.who.test(o, d, s, best); if (q) { best = q[0]; man = s; hs = q[1] } } const dr = S.battle.drones?.test(o, d, best); if (dr) { best = dr.t; man = null } const e = o.clone().addScaledVector(d, best), st = S.battle.stats; r.far += best;
    if (dr) { dr.o.damage(r.dm, r.who, r.how); st.hits++; return end(r, e) }
    if (man) { r.seen.add(man); r.men++; const dm = r.dm * (hs ? r.w.hs : 1); if (dm >= man.hp) man.shove = r.w.metal > 20 ? 6.5 : 3.4; man.damage(dm, r.o, r.by, hs); st.hits++; FX.impact(e, d.clone().negate(), 'flesh'); H.hit?.(man, r, hs, e); if (man.alive) { man.shove = 0; S.hud.marker(false, hs) } r.dm *= .72; l -= best + .3; r.far += .3; o = e.addScaledVector(d, .3); if (r.men > (r.w.metal > 20 ? 5 : 2)) return end(r, e); continue }
    if (!wall) { r.p.copy(e); return true }
    if (wr?.damage) { wr.damage(r.w.metal, r.o, r.by); S.hud.marker(false) } if (ru) ru.shot(e, r.w.wall); else if (si && !si.r) dent(si, e, r.w.wall); FX.impact(e, wn, ws); if (r.w.metal > 20 && !ru) burst(e, wn, ws); play3(ws === 'hard' ? 'impact_metal' : 'impact_rock', e, -4, R.r(.7, .9), 260, 14);
    const soft = SOFT.test(ws), thick = soft ? .55 : ws === 'hard' ? (r.w.metal > 20 ? (wr ? 2.4 : .5) : .12) : r.w.metal > 20 ? .42 : 0; if (r.pen-- <= 0 || !thick || (wr && r.w.metal < 20)) return end(r, e); let q = null; for (let t = best + .05; t < best + thick; t += .05) { const c = o.clone().addScaledVector(d, t); if (!inBox(c)) { q = c; l -= t; r.far += t - best; break } } if (!q) return end(r, e);
    FX.impact(q, d, ws); r.dm *= soft ? .86 : .62; r.v.multiplyScalar(soft ? .96 : .74); o = q.addScaledVector(d, .02)
  }
  r.p.copy(o); return true
}
function burst(p, n, s) { for (let i = 0; i < 5; i++) FX.puff('puff', p.x, p.y, p.z, { life: R.r(.5, 1.2), size: [.10, R.r(.7, 1.5)], col: /sand|dirt/.test(s) ? [.62, .55, .43] : [.55, .53, .50], alpha: .45, vel: [n.x * R.r(1, 5) + R.r(-1.4, 1.4), n.y * R.r(1, 5) + R.r(.3, 2.2), n.z * R.r(1, 5) + R.r(-1.4, 1.4)], drag: 4, rot: R() * TAU, f0: 6, f1: 50 }) }
function end(r, e) { r.p.copy(e); r.over = true; H.done?.(r, e); near(r); return false }
/** those it went past know it */
function near(r) { const u = r.p.clone().sub(r.o), L = u.length(); if (L < 1) return; u.divideScalar(L); for (const s of S.rw ? M.list : M.teams[1 - r.who.team]) { if (!s.alive || r.seen.has(s)) continue; const c = s.chest(V()).sub(r.o), t = c.dot(u); if (t > 0 && t < L + 3 && c.addScaledVector(u, -t).length() < 2.6) s.nearMiss() } }
export function tick(dt) {
  for (let i = live.length - 1; i >= 0; i--) { const r = live[i]; b.copy(r.p); if (!r.over) { let k = dt; while (k > 1e-5 && !r.over) { const h = Math.min(k, .008); go(r, h); k -= h } if (r.t > 3.2 || r.p.y < -40) { r.over = true; near(r) } } trace(r, b); if (r.over) live.splice(i, 1) }
}
/** the wake a big round leaves in the air: you see it from behind the rifle, and it shows you where you went wrong */
function trace(r, from) { const L = from.distanceTo(r.p), n = Math.min(40, Math.ceil(L / 3.2)); for (let i = 0; i < n; i++) { const u = (i + R()) / n, k = Math.min(1, (r.far - L * (1 - u)) / 26), x = from.x + (r.p.x - from.x) * u + r.mk.x * (1 - k), y = from.y + (r.p.y - from.y) * u + r.mk.y * (1 - k), z = from.z + (r.p.z - from.z) * u + r.mk.z * (1 - k); if (r.far - L * (1 - u) < 3) continue; FX.puff('puff', x, y, z, { life: R.r(.28, .5), size: [.03, r.w.metal > 20 ? .30 : .20], col: [.86, .88, .90], alpha: .10, vel: [R.r(-.2, .2), R.r(-.1, .3), R.r(-.2, .2)], drag: 1, wind: .4, rot: R() * TAU, f0: 10, f1: 40 }) } }
export const clear = () => { live.length = 0 };
