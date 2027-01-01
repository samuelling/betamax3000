// Points, chains of kills, and what they earn you. Everything that can kill for you reports here once, from the man who fell.
import { S } from './state.js'; import { play } from './audio.js'; import { clamp, R } from './util.js'; import * as KP from './keep.js';
const KEY = 'betamax-best-1', NAME = { fifty: 'Fifty', charge: 'Beach charge', nade: 'Grenade', back: 'Return to sender', melee: 'Rifle butt', take: 'From behind', rocket: 'AT4', mortar: 'Mortars', drone: 'Drone', gunship: 'Gunship', door: 'Door gun', barrel: 'Fuel drum', car: 'Car fire', forty: '40 mm', c4: 'C4', reel: 'Blew up again', fifty2: 'Through and through', tank: 'Tank gun', coax: 'Machine gun', ram: 'Run over', gun: 'Howitzer', bird: 'Helicopter' }, PTS = { fifty: 60, charge: 100, nade: 120, back: 250, melee: 200, take: 200, rocket: 120, mortar: 50, drone: 120, gunship: 40, door: 50, barrel: 150, car: 150, forty: 90, c4: 130, reel: 200, tank: 90, coax: 50, ram: 150, gun: 120, bird: 70 };
export const EARN = [['mortar', 7, 'Mortars'], ['drone', 15, 'Attack drone'], ['gunship', 27, 'Gunship']], CAP = 2;
export const SC = { pts: 0, chain: 0, best: 0, t: 0, run: 0, stock: { mortar: 0, drone: 0, gunship: 0 }, pops: [], burst: 0, bt: 0, long: 0, chainBest: 0, by: {} };
export const mult = () => Math.min(5, 1 + (SC.chain / 4 | 0));
export function load() { try { SC.best = +localStorage.getItem(KEY) || 0 } catch (e) { } return SC.best } export function store() { const n = SC.pts > SC.best; if (n) { SC.best = SC.pts; KP.put(KEY, SC.pts); } return n }
export function add(pts, label, big) { const p = Math.round(pts * mult()); SC.pts += p; SC.pops.unshift({ p, label, t: 0, big }); if (SC.pops.length > 6) SC.pops.pop(); return p }
/** for getting through a part of the battle: no multiplier */
export function bonus(p, label) { SC.pts += p; SC.pops.unshift({ p, label, t: -.05, big: true }); if (SC.pops.length > 6) SC.pops.pop() }
/** you went down: the run of kills ends there */
export const drop = () => { SC.chain = 0; SC.t = 0 };
/** one enemy down by your hand. how: which hand */
export function kill(man, how, hs, dist) {
  const st = S.battle.stats, own = PTS[how] === undefined, call = how === 'mortar' || how === 'gunship' || how === 'drone'; st.kills++; if (hs) st.hs++; SC.by[how] = (SC.by[how] || 0) + 1; SC.chain++; SC.t = 5; SC.chainBest = Math.max(SC.chainBest, SC.chain); SC.burst++; SC.bt = .9; let p = own ? 100 : PTS[how], l = own ? '' : how === 'melee' && S.player.arm?.how === 'pistol' ? 'Pistol butt' : NAME[how]; if (hs) { p += 50; l = 'Head' } if (dist > 110 && own) { p += 50; l = l ? l + ', long shot' : 'Long shot'; l += ` ${dist | 0} m` } if (dist > SC.long && own) SC.long = dist; add(p, l, hs || dist > 110);
  if (hs) play('helmet', -5, R.r(.95, 1.08)); S.hud.marker(true, hs); earn(call ? .2 : 1);
}
export function earn(n) { if (S.ms) return; const a = SC.run; SC.run += n; for (const [k, at, name] of EARN) if (a < at && SC.run >= at) { if (SC.stock[k] < CAP) { SC.stock[k]++; S.hud.award(k, name) } } const top = EARN[EARN.length - 1][1]; if (SC.run >= top) SC.run -= top }
/** how far to the next call-in, 0..1, and which it is */
export function next() { let p = 0; for (const [k, at, n] of EARN) { if (SC.run < at) return [k, (SC.run - p) / (at - p), n]; p = at } return ['mortar', 0, ''] }
let cheer = 0; export function tick(dt) {
  if (SC.t > 0 && (SC.t -= dt) <= 0) SC.chain = 0; if (SC.bt > 0 && (SC.bt -= dt) <= 0) { const n = SC.burst; SC.burst = 0; if (n > 1) { const m = ['', '', 'Double', 'Triple', 'Four at once', 'Five at once'][n] || n + ' at once'; add(50 * (n - 1), m, true); if (n >= 4) { S.slow?.(.55); if (S.battle.t > cheer && S.clock > S.hud.radioT) { cheer = S.battle.t + 45; S.battle.after(.7, () => S.battle.say('Cpl. Doane', "Ha! That's how you do it!", 2.5)) } } } } for (const p of SC.pops) p.t += dt; while (SC.pops.length && SC.pops[SC.pops.length - 1].t > 2.2) SC.pops.pop();
}
export function rank() { const a = [[0, 'Beachcomber'], [5000, 'Lifeguard'], [12000, 'Harbormaster'], [22000, 'Minuteman'], [35000, 'Old Ironsides'], [52000, 'Betamax']]; let r = a[0][1]; for (const [n, t] of a) if (SC.pts >= n) r = t; return r }
export const mine = how => ({ mine: true, how, team: 0 });
