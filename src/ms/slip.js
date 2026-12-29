// He went down, or somebody saw him. Nobody does a whole part of the night again because of one bad second: where he has been lately is written down all the time, and the tape slips back to the last of those
// places where he was all right and where nobody can get at him now. There he gets up. Whom he has shot stays shot, what he has done stays done, and those of his own who fell in the meantime are on their
// feet again. Should it happen again right away, it goes back a little further. (The marks of a mission, live.js, are for whatever cannot be undone like that, and for another day: bookmark.js)
import * as T from 'three'; import { S } from '../state.js'; import * as M from '../men.js'; import * as FR from '../frags.js'; import * as SHT from '../shots.js'; import * as RU from '../ruin.js'; import * as PR from '../prone.js'; import { ray } from '../world.js'; import { R, clamp } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a1 = V(), a2 = V(), a3 = V(), LONG = 45;
/** how hard they hit once he has gone down again and again in the same place */ const MILD = [1, 1, .82, .66, .52], BASE = [.6, 1, 1.45]; /** and before that. ms.mild: where it should be less, because the hands have something else to do */ export const base = ms => BASE[S.set.diff ?? 1] * (ms.mild ?? 1);
/** how close somebody is to finding him, where that matters */
export const wary = sn => sn ? Math.max(0, ...sn.l.map(w => w.sus), ...sn.z.map(z => z.sus)) : 0;
/** one more place, if it is any good: firm ground that will still be there, and nobody about to see him */
export function trail(ms, dt) {
  if (ms.falls && ms.real - ms.fellT > 30) { ms.falls = 0; ms.b.diff = base(ms) } if ((ms.tc_ = (ms.tc_ || 0) - dt) > 0) return; ms.tc_ = .3; const p = S.player, l = ms.trace, z = l[l.length - 1];
  if (!p.alive || !p.gnd || p.clb || p.vlt || p.mnt || ms.cine || ms.over || p.hp < 30 || !ms.firm(p.pos) || ms.wary() > .2) return; if (z && z.st === ms.st && ms.real - z.t < 2.5 && z.p.distanceTo(p.pos) < .8) return;
  l.push({ p: p.pos.clone(), yaw: p.yaw, low: p.prone || p.lie ? 2 : p.crouch ? 1 : 0, t: ms.real, ru: RU.D.t, st: ms.st }); if (l.length > 170) l.shift();
}
/** which of them. Not the place where it has just happened; not one that somebody can see, if there is another; and otherwise the nearest */
export function refuge(ms) {
  const p = S.player, l = ms.trace, L = ms.mem, now = ms.real, sn = ms.unseen ? ms.sn : null, foes = sn ? sn.l.map(w => w.m).filter(m => m.alive) : M.teams[1 - p.team].filter(m => m.alive && m.b.clip !== 'lie'), /* (as far back as there is anything written down) */ min = Math.min(1.6 + Math.min(3, ms.falls) * (ms.steps?.() ?? 8), l.length ? now - l[0].t - .01 : 0); let best = null, v = 1e9;
  for (let i = l.length - 1; i >= 0; i--) {
    const q = l[i], age = now - q.t; if (age < min) continue; if (age > LONG && best || age * .1 > v) break; let j = L.length - 1; while (j > 0 && L[j].t > q.t) j--; const e = L[j]; if (!e || ms.fit && !ms.fit(q, e)) continue; const was = new Map(e.m.map(o => [o[0], o])); let see = 0, near = 0; a1.set(q.p.x, q.p.y + (q.low > 1 ? .5 : q.low ? 1.05 : 1.35), q.p.z);
    for (const m of foes) { const o = was.get(m), x = o ? o[1] : m.pos.x, y = o ? o[2] : m.pos.y, z = o ? o[3] : m.pos.z, d = Math.hypot(x - q.p.x, y - q.p.y, z - q.p.z); if (d < 9) near++; if (d > 80 || see > 3) continue; a2.set(x, y + 1.6, z); a3.copy(a1).sub(a2); const f = a3.length(); if (f > .5 && !ray(a2, a3.divideScalar(f), f - .45)) see++ }
    /* who only stepped into a hole gets up beside it, whoever can see him there */ const h = ms.steps?.() < 8 ? .12 : 1, c = age * .1 + see * 1.3 * h + near * 2.6 * h + (q.p.distanceTo(p.pos) < 3 ? 1.6 * h : 0); if (c < v) { v = c; best = { ...q, j } }
  } /* hardly on his feet, and down again: where he got up */ if (!best && ms.slipOld && L.length && !(ms.fit && ms.few)) best = { ...ms.slipOld, j: 0, t: L[0].t, ru: Math.min(RU.D.t, ms.slipOld.ru) }; return best;
}
/** the tape is about to run back that far: those of his own who fell since then get up while it does */
export function rise(ms, q) { const t = S.player.team, e = ms.mem[q.j]; for (const o of e?.m || []) { const m = o[0]; if (!m.alive && m.team === t && M.undie(m)) { m.pos.set(o[1], o[2], o[3]); m.yaw = m.b.yaw = o[4] } } }
/** and there he is */
export function slide(ms) {
  const q = ms.slipTo, p = S.player, b = ms.b, c = p.cur, n = p.nades, am = p.w.map(w => [w.ammo, w.res]), dt = ms.real - q.t; ms.slipTo = null; FR.reset(); SHT.clear(); p.rockets.splice(0).forEach(r => S.scene.remove(r.o)); p.fly.length = b.shots.length = 0; RU.mend(q.ru); RU.D.t = Math.max(RU.D.t, q.ru + .01);
  p.wear({ pos: q.p, yaw: q.yaw, name: p.name, team: p.team }); p.w.forEach((w, i) => { [w.ammo, w.res] = am[i] || [w.ammo, w.res] }); { const w = p.w[c]; if (w && !w.once && w.own !== false) { w.ammo = Math.max(w.ammo, Math.ceil(w.mag * .6)); w.res = Math.max(w.res, w.mag * 2) } } p.nades = ms.sn ? n : Math.max(1, n); p.cur = p.nx = c; p.view.show(p.w[c].id); p.view.hide(false); p.sw = .37; p.crouch = q.low > 0; if (q.low > 1) { p.prone = true; p.prK = 1; p.eh = PR.EYEP } p.inv = S.clock + 2.6;
  /* they have lost him for a moment */ for (const m of M.list) if (m.team !== p.team && !m.rd) { m.tgt = null; m.los = false; m.seen = m.burst = 0; m.tBurst = S.clock + R.r(1.6, 2.8); if (m.rpg) m.rpg = Math.max(m.rpg, S.clock + R.r(4, 8)) } for (const k of ms.marks) if (!k.calm) { k.t = 0; k.up = 0 } ms.sn?.settle?.();
  Object.assign(ms, { sus: 0, seenT: -9, ns: b.stats.shots, cine: null, fellT: ms.real }); b.diff = base(ms) * MILD[clamp(ms.falls, 0, 4)]; /* what is written down is as old as it was then */ ms.trace = ms.trace.filter(z => z.t <= q.t + .01); for (const z of ms.trace) z.t += dt; ms.mem.length = Math.min(ms.mem.length, q.j + 1); for (const e of ms.mem) e.t += dt; ms.slipOld = { p: q.p.clone(), yaw: q.yaw, low: q.low, ru: q.ru, st: ms.st }; S.hud.fresh(); ms.slid?.(q);
  if (!S.set.slipped) { S.set.slipped = 1; S.save?.(); setTimeout(() => { if (S.ms !== ms || S.hud.tipT > S.clock) return; document.querySelector('#tip').innerHTML = ms.sn ? 'The tape slipped back a few seconds. <em>He has not seen you yet.</em>' : 'The tape slipped back a few seconds. <em>Whoever you shot stays down.</em>'; S.hud.tipT = S.clock + 5 }, 900) }
}
