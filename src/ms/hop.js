// From one tape onto the next. In Explore every place outdoors stands in the same real country (far/), and several of them on the same map: Mayflower Beach, East Sandwich and the Sagamore Bridge; the
// Common and the school in Watertown; the camp by the lake and the town of Ashland. So one can go from one to the other, in the air or on the road. Each of them is there only on its own tape, and every tape was
// made on another day, at another hour: half-way there is a second of noise, the page of the other place comes up, and he goes on from the same spot, in the same kind of machine, as fast as he was.
import * as CO from '../far/index.js'; import { LOTS } from '../drive/lots.js';
const KEY = 'hop', KEEP = 10 * 60e3, FAR = 28000;
/** what the label of that tape says */
export const DAY = { beach: 'OCT 31 2026  AM 6:38', sandwich: 'OCT 30 2026  PM 4:41', bridge: 'OCT 31 2026  AM 5:51', boston: 'OCT 27 2026  AM 9:41', school: 'OCT 27 2026  AM 2:10', ash: 'OCT 26 2026  AM 7:04', bomb: 'OCT 28 2026  PM 4:19' };
/** is there one of those on the other side? A car there is everywhere, and a pair of feet as well */
export const may = (id, kind) => !!DAY[id] && (!kind || kind === 'car' || (LOTS[id] || []).some(l => l[0] === kind));
/** the others that are near enough to be worth a sign */
export const signs = (p, kind) => CO.free() ? CO.others(p.x, p.z).filter(o => o.d < FAR && may(o.id, kind)) : [];
/** the one that is nearer by now than the place he comes from */
export const due = (p, kind) => { if (!CO.free()) return null; const o = CO.others(p.x, p.z).find(q => may(q.id, kind)); return o && o.d < Math.hypot(p.x, p.z) - 250 ? o : null };
/** t: what he sits in, or nothing. Everything in the numbers of that place */
export function go(id, p, t, more) {
  const at = t ? t.p : p.pos, [x, z] = CO.into(id, at.x, at.z), yw = t ? t.yaw : p.yaw, [fx, fz] = CO.into(id, -Math.sin(yw), -Math.cos(yw), true), [vx, vz] = CO.into(id, t?.vx || 0, t?.vz || 0, true), kind = t?.kind || '';
  const o = { id, kind, car: kind === 'car' ? t.id : '', x, z, y: (t ? t.y : at.y) + CO.rise(id), yaw: Math.atan2(-fx, -fz), vx, vz, v: t?.v || 0, say: kind === 'bird' ? 'fly on' : kind ? 'drive on' : 'walk on', ...more, t: Date.now() };
  try { sessionStorage.setItem(KEY, JSON.stringify(o)); sessionStorage.setItem('thru', 'hop') } catch (e) { return false } const u = new URLSearchParams(location.search); u.set('tape', id); u.delete('as'); location.search = u.toString(); return true
}
/** on the other side: once */
export const read = id => { try { const o = JSON.parse(sessionStorage.getItem(KEY)); sessionStorage.removeItem(KEY); return o && o.id === id && Date.now() - o.t < KEEP && isFinite(o.x + o.y + o.z + o.yaw) ? o : null } catch (e) { return null } };
