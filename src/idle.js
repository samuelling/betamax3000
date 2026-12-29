// Work that can wait: a few thousandths of a second of it at a time while the menu is up, the rest before anybody plays, and at once for whoever cannot wait.
const jobs = []; let end = Infinity;
/** asked by the work itself every so often: has it had its turn? Then it yields */
export const late = () => performance.now() > end;
const over = j => { j.over = true; const i = jobs.indexOf(j); if (i >= 0) jobs.splice(i, 1) };
/** g: a generator that yields when it is late. -> now(): all that is left of it, this instant */
export function later(g) { const j = { over: false, step() { if (g.next().done) over(j) }, now() { if (j.over) return; const e = end; end = Infinity; while (!j.over) j.step(); end = e }, /** a little of it, before its turn */ some(ms) { const e = end; end = performance.now() + ms; while (!j.over && !late()) j.step(); end = e; return j.over } }; jobs.push(j); return j }
/** go on with it for so many thousandths of a second. -> how many jobs are left */
export function work(ms) { if (!jobs.length) return 0; end = performance.now() + ms; while (jobs.length && !late()) jobs[0].step(); end = Infinity; return jobs.length }
