// The tapes, and what each one needs to know: where it was shot, whose body you start in, and which tape comes next for the side you go home with.
import { crestZ, height } from './terrain.js'; import { W } from './world.js'; import { S, CAPE, TEXAS } from './state.js';
import sandwich from './lv/sandwich.js'; import ship from './lv/ship.js'; import bomb from './lv/bomb.js'; import port from './lv/port.js'; import ash from './lv/ash.js'; import home from './lv/home.js'; import bridge from './lv/bridge.js'; import ranch from './lv/ranch.js'; import boston from './lv/boston.js'; import school from './lv/school.js'; import { lively } from './lv/kit.js'; import { June } from './lv/june.js';
const near = (rw, m, r, a, b) => { let n = 0; const B = rw.bl; if (B.t) for (let i = 0; i < B.t.length; i++) if (B.t[i] > m.dead + a && B.t[i] < m.dead + b && B.r[i] > 3 && Math.hypot(B.x[i] - m.end3[0], B.z[i] - m.end3[2]) < r) n++; return n };
/** how much of his next minute and a half has rounds in it, his own or theirs: 0..1 */
export const LEVELS = {
  sandwich, ship, bomb, port, ash, home, ranch, bridge, boston, school,
  beach: {
    id: 'beach', no: '1', title: 'Mayflower Beach', where: 'Dennis, Cape Cod', blurb: 'The battle is over and it is on tape. The tape runs backwards: the fallen get up, the rounds go home, the craters close. You do not. When your body gives out, kill someone and you move into theirs. The way out is the way they came in: Texas by sea, Cape Cod by air.', tape: 'a/beach.tape', clock: 6 * 3600 + 38 * 60, date: 'OCT 31 2026', amb: [['surf_loop', -13], ['battle_loop', -19]], air: { open: .4 }, next: { 0: 'sandwich', 1: 'ship' }, alias: { 'Cpl. Doane': 'Cpl. Hatch' },
    zone(x, y, z) { const c = crestZ(x), H = W.house; if (H && Math.abs(x - H.o.x) < 8 && Math.abs(z - H.o.z) < 7) return 'THE WHITE HOUSE'; if (H && Math.abs(x - H.o.x) < 30 && z > H.o.z - 14) return z > H.o.z ? 'THE BACK YARD' : 'THE FRONT LAWN'; if (z > 121) return 'THE SHORE ROAD'; if (z > c + 22) return 'THE LOT'; if (z > c - 11) return x < -78 ? 'THE WEST CUT' : x > 78 ? 'THE EAST NEST' : 'THE CREST'; if (z > c - 62) return 'THE SAND'; return 'THE FLATS' },
    /** five men off one of the boats were filmed climbing over a wreck that stood where it landed. It has been towed to where nobody walks; they get their feet back on the sand */
    mend(D) { const X = D['m.x'], Y = D['m.y'], Z = D['m.z']; for (let i = 0; i < X.length; i++) { const x = X[i] / 100, z = Z[i] / 100; if ((x + 38) ** 2 + (z + 31) ** 2 > 36) continue; const h = height(x, z) * 100; if (Y[i] > h + 25) Y[i] = h } },
    /** what is about to be whole again, and worth turning round for: the gunship that lies in the surf, and the carrier on the lawn */
    at(t, dt, rw) {
      if (!rw) return; const L = rw.big ||= (rw.M.veh || []).flatMap(([k, team, die, down, t0, at, n]) => { const q = k === 'heli' ? down : k === 'apc' ? die : -1; if (!(q > 0) || !team) return []; const a = at + Math.max(0, Math.min(n - 1, Math.round((q - t0) * 10))), P = j => rw.D['veh.' + j][a]; return [{ x: P(0), y: P(1) + 5, z: P(2), t: q, name: k === 'heli' ? 'THE GUNSHIP COMES BACK UP' : 'THE CARRIER COMES BACK TOGETHER', span: k === 'heli' ? 15 : 10, far: k === 'heli' ? 280 : 110 }] });
      rw.gates = L.filter(g => t > g.t && t < g.t + g.span).map(g => ({ ...g, left: t - g.t }))
    },
    /** whoever goes home from here goes back to the beginning of the tape, and there was something on it already */
    arrive(rw) { if (!(rw.left > 40)) June.make() }, home(rw, dt) { if (rw.june) return rw.june.tick(dt); if (rw.left > 40) return false; if (!June.on?.ready) { if (rw.quick) S.pipe.fx.fade = 1; return !!rw.quick } if (!rw.quick && rw.t < rw.ln - .12) return false; rw.june = June.on; rw.june.begin(rw); return rw.june.tick(dt) }, puffs(o, cp, fw) { S.rw?.june?.puffs(o, cp, fw) },
    more: t => t > 165 ? 'The landing is still to come.' : t > 110 ? 'The gunship is still in the sea.' : 'The first boats are still out there.',
    /** one of the men who fell on the lawn at the very end, out in the open, with something going off beside him */
    first(rw) { let b = null, s = -1; for (const m of rw.men) { if (m.dead < rw.T - 40 || m.dead > rw.T - 5 || !m.doll) continue; const o = m.path(m.dead, m.rec), x = o.x, y = o.y, z = o.z; if (W.house?.near(o, 1.5) || z < 104 || z > 136 || Math.abs(x) > 34) continue; m.end3 = [x, y, z]; const k = 6 + near(rw, m, 24, -1.5, 1.6) * 2 - Math.abs(x) * .05 - (m.doll.t0 - m.dead) * 4 + Math.min(6, (rw.by.get(m.i)?.length || 0) * .12) + Math.min(5, (m.dead - m.t0) / 40) + 18 * lively(rw, m) - Math.max(0, 70 - (m.dead - m.th)) * .15; if (k > s) { s = k; b = m } } return b || rw.men.filter(m => m.dead > 0 && m.doll).sort((a, c) => c.dead - a.dead)[0] }
  }
};
