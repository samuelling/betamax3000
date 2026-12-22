// What the men on both sides shout: a couple of voices each, only what is near enough to hear, never on top of one another.
import { S, CAPE, TEXAS } from './state.js'; import { play3, has, dur } from './audio.js'; import { R } from './util.js';
const next = {}; let quiet = 0, idle = 6;
/** k: a line of that side. p: where he stands. Returns true if he got it out */
export function shout(team, k, p, chance = 1, max = 70, over = false) { const n = `sh_${team ? 't' : 'c'}_${k}`, now = S.clock; if ((now < quiet && !over) || now < (next[n] || 0) || !has(n) || R() > chance || S.cam.position.distanceTo(p) > max) return false; next[n] = now + R.r(15, 26); quiet = now + dur(n) + R.r(1.4, 3.6); play3(n, p, 1.5, R.r(.93, 1.06), max * 1.3, 10); return true }
/** talk that belongs to no one event: whoever is busiest near you says what fits where the battle is */
export function tick(dt, teams) {
  if ((idle -= dt) > 0) return; idle = R.r(2.5, 6.5); const b = S.battle, p = b.phase, c = S.cam.position, near = t => { const l = teams[t].filter(s => s.pos.distanceTo(c) < (t ? 55 : 34)); return l.length ? R.pick(l) : null }, m = near(CAPE), e = near(TEXAS); if (p > 6 || p < 1) return;
  if (e && R() < .5) { shout(TEXAS, R.pick(p === 6 ? ['clear_that_room', 'blow_that_door', 'theyre_in_the', 'go_on_get'] : p < 4 ? ['push_that_dune', 'move_up_move', 'cover_me_im', 'go_on_get'] : ['move_up_move', 'cover_me_im', 'go_on_get']), e.pos); return }
  if (m && m.tgt && m.los) { const d = m.pos.distanceTo(m.tgt.pos); shout(CAPE, d < 45 ? R.pick(['theyre_moving_up', 'keep_firing']) : R.pick(['contact_front', 'keep_firing', 'watch_the_left', ...(p < 4 ? ['get_off_my'] : [])]), m.pos) }
}
