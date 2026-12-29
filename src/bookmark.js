// Where somebody stopped. The last mark of a chapter, or of a mission, is written down on this device, so that whoever closes the page, or has it closed for him (phones do that), goes on from there. (Which place that was is read by open.js, before anything else.)
import { S } from './state.js'; import { looking } from './keep.js';
/* (a page that only tries this out has a page of its own to write on) */ export const KEY = /[?&](peek|dev)\b/.test(location.search) ? 'betamax-mark-try' : 'betamax-mark-1'; const KEEP = 30 * 864e5, MANY = 6;
const all = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {} } catch (e) { return {} } }, put = a => { try { localStorage.setItem(KEY, JSON.stringify(a)); return true } catch (e) { return false } };
/** k: the chapter, or side: and the mission. What was written down there, unless that is a month ago */
export const read = k => { const o = all()[k]; return o && Date.now() - o.t < KEEP ? o : null };
/** f: gives what there is to write down. (Only the last few places are kept; if there is no room, only this one) */
export const write = (k, f) => { if (looking()) return; try { const a = all(); a[k] = { ...f(), t: Date.now() }; for (const q of Object.keys(a).sort((p, q) => a[q].t - a[p].t).slice(MANY)) delete a[q]; put(a) || put({ [k]: a[k] }) } catch (e) { console.warn(e) } };
export const drop = k => { const a = all(); if (!(k in a)) return; delete a[k]; put(a) };
/** that chapter comes next: whoever opens the page without saying which one he wants gets it (open.js) */
export const next = k => { if (looking()) return; const a = all(); a[k] = { ...(a[k] || { next: 1 }), t: Date.now() }; put(a) };
/** the mission he was in when he left chapter k, if that has a page of its own (hole.js) and nothing was written down in the chapter after it: its key */
export const within = k => { const a = all(), q = Object.entries(a).find(([, o]) => o.hole?.lv === k && Date.now() - o.t < KEEP); return q && q[1].t > (a[k]?.t || 0) ? q[0].slice(5) : null };
/** a mission has reached one of its marks. By itself, or in the middle of a chapter, which then is written down along with it */
export const note = (ms, m) => { if (!m || looking()) return; const q = S.sub; if (q) { if (q.rw?.pk) write(q.rw.L.id, () => ({ ...q.rw.pk, ms: { key: q.key, m } })) } else if (ms.def?.key) write('side:' + ms.def.key, () => ({ m, lv: ms.def.lv, ...(S.hole && { hole: S.hole }) })) /* (a mission in the middle of a chapter, on a page of its own: hole.js) */ };
