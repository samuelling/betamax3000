// where a chapter ends and nothing stands there: the stretches of its border one can walk right up to (Explore; window.STEP_ metres between the places tried)
await D.ms(); for (let i = 0; i < 40; i++) { D.step(1 / 30); if (i % 10 === 0) await new Promise(r => setTimeout(r, 1)) }
const { S, WD, V } = D, b = S.ms?.pen || S.lv.bounds || [-236, 236, -300, 176], st = window.STEP_ || 2, out = [`border ${b}`], p = S.player, ok = (x, z) => { const y = WD.floorAt(x, z, 60, 1), q = V(x, y, z); if (!isFinite(y)) return null; const f = WD.floorAt(x, z, p.pos.y + 6, 1.2), u = V(x, f, z); WD.pushOut(u, .34, 1.7); return Math.hypot(u.x - x, u.z - z) < .06 ? f : null };
for (const [n, a, c, at] of [['north, z ' + b[2], b[0], b[1], t => [t, b[2] + .5]], ['south, z ' + b[3], b[0], b[1], t => [t, b[3] - .5]], ['west, x ' + b[0], b[2], b[3], t => [b[0] + .5, t]], ['east, x ' + b[1], b[2], b[3], t => [b[1] - .5, t]]]) {
  let run = null; const l = [], end = () => { if (run) l.push(`${run.a.toFixed(0)}…${run.b.toFixed(0)} (ground ${run.lo.toFixed(1)}…${run.hi.toFixed(1)})`); run = null }; let free = 0, all = 0;
  for (let t = a + 1; t < c; t += st) { all++; const [x, z] = at(t), y = ok(x, z); if (y === null) { end(); continue } free++; if (!run) run = { a: t, b: t, lo: y, hi: y }; run.b = t; run.lo = Math.min(run.lo, y); run.hi = Math.max(run.hi, y) } end(); out.push(`${n}: ${Math.round(free / all * 100)} % open: ${l.join(', ')}`)
}
return out.join('\n')
