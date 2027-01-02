/* dev page, ?tape=sandwich&side=steeple: straight to the third part. LOW(); then GO(s, keys) steps, SEE() draws, STATE() tells */
window.LOW = async () => { await D.ms('steeple'); await wait(1); const m = window.MS_ = D.S.ms; m.kept = [9, 0]; m.clean = true; m.crew = []; m.sc = []; m.low(); return D.M.list.length };
window.DN = () => D.S.ms.dn;
window.ST = () => { const d = DN(), p = D.S.player; return JSON.stringify({ t: +d.t.toFixed(1), loud: d.loud_, at: d.at?.toArray().map(v => +v.toFixed(1)), hp: Math.round(p.hp), p: p.pos.toArray().map(v => +v.toFixed(1)), men: d.l.map(w => [w.st, +w.sus.toFixed(2), ...w.m.pos.toArray().map(v => +v.toFixed(1)), w.m.alive ? 1 : 0]), ci: d.ci, heard: d.heard, back: D.S.ms.back, tries: D.S.ms.tries, err: ERR.slice(0, 2) }) }; 1

/* inside the chapter: from the tape into the mission. TURNIN(t) puts you into somebody at second t and lets it run into the turn */
window.TURNIN = async (t = 84.5) => { await D.rw(); const R = window.R_ = D.S.rw; R.turns = R.turns.filter(q => q.key === 'steeple'); R.turn = R.turns[0]; const s = BE(m => m.team === 0 && m.th < t - 8 && m.dead > t + 6, t); return s };
window.WHERE = () => { const R = D.S.rw, q = D.S.sub; return JSON.stringify({ tau: R ? +R.tau.toFixed(1) : null, st: R?.st, sub: q ? [q.st, !!q.ms, q.ms?.constructor?.name] : null, ms: !!D.S.ms, dn: D.S.ms?.dn ? +D.S.ms.dn.t.toFixed(1) : null, cap: document.querySelector('#radio')?.innerText.slice(0, 120), err: ERR.slice(0, 2) }) }; 1
