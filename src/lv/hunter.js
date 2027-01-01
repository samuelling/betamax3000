// Whoever shot something big with a rocket can take it back: what he hit gets up again with the fire going into it, and what he fired comes home down its own smoke, into the tube on his shoulder.
import { S } from '../state.js'; import * as AU from '../audio.js'; import * as FX from '../fx.js';
/** i: who on the tape, t: when he fired, at: what he hit, far: how near to it the other end of the shot has to be, tell: what he is told thirteen seconds before */
export function hunter(t, rw, { i, t: T, at, far = 34, tell }) {
  if (rw.me?.i !== i || rw.st !== 'run' || t > T + 20 || t < T - 6) return; const p = S.player, h = (rw.hnt ||= {})[i] ||= { st: 0 }, busy = rw.live.some(l => l.alive && l.los);
  if (h.st === 0 && t < T + 13.5 && (!busy || t < T + 7)) { h.st = 1; rw.osd.teach(tell, 7, true) }
  if (h.st === 1 && t < T + 3.9 && p.nt < 0 && !p.mnt && p.alive) { h.st = 2; h.i = (rw.mine || []).filter(k => Math.abs(rw.sh.t[k] - T) < 1.1 && Math.hypot(rw.sh.bx[k] - at[0], rw.sh.bz[k] - at[2]) < far).sort((a, b) => Math.abs(rw.sh.t[a] - T) - Math.abs(rw.sh.t[b] - T))[0]; p.give('at4', 1, 0); p.w[2].ammo = 0 }
  if (h.st === 2 && t < T - .2) { const k = rw.bursts.findIndex(u => u.of.has(h.i)), r = k >= 0 ? rw.res.get(rw.me.i * 1e4 + k) : null; h.st = 3; h.t = S.clock; if (r?.c) { rw.slow = 1; p.w[2].ammo = 1; rw.osd.pop('UN-SHOT', true, true); AU.play('tube_up', -2, .8); AU.play('reward', -8, .9); FX.trauma.v = Math.max(FX.trauma.v, .5) } }
  if (h.st === 3 && S.clock - h.t > 1.5) { h.st = 4; p.swap(0) }
}
