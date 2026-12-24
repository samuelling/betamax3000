// Goes through a finished tape and looks at everybody who is lying down: is there anything under him? Some were let go of while they were still in the air, and what others lay on
// was taken away later (a crater, a roof, a wreck). They fall on from there, and the rest of the way down is written behind what the tape already has. The rifles of the dead were
// written down as lying in one place under the ground: each is taken out of the hand that held it again, and falls beside him.  Only in development builds.
import * as T from 'three'; import { S } from './state.js'; import { floorAt } from './world.js'; import { R } from './util.js'; import * as C from './crowd.js'; import * as SH from './shatter.js'; import * as LOT from './lot.js'; import { Writer } from './tape.js';
const r1 = (v, k) => Math.round(v * k);
/** raw: the tape as bytes, unpacked. Gives it back with the wakes in it, and says what was done */
export async function mend(rw, raw) {
  const dt = 1 / 30, men = rw.men.filter(m => m.doll && m.dead >= 0), st = new Map(), segs = [], log = [], id = new Map(rw.M.dolls.map((d, i) => [d[0], i])); rw.st = 'none'; rw.v = 0; S.player.alive = false; const gs = [], rif = rw.rifles.map((g, i) => ({ i, id: g.id, t0: g.t0 })).filter(g => rw.men[g.id]), rigid = o => { const s = o.q.w < 0 ? -1 : 1; return [o.p.x, o.p.y, o.p.z, o.q.x * s, o.q.y * s, o.q.z * s, o.q.w * s] }; let far = 0, again = 0;
  const frame = D => { const o = [r1(D.bs[0].p.x, 100), r1(D.bs[0].p.y, 100), r1(D.bs[0].p.z, 100)]; for (const x of D.bs) { const g = x.q.w < 0 ? -127 : 127; o.push(r1(x.q.x, g), r1(x.q.y, g), r1(x.q.z, g), r1(x.q.w, g)) } return o };
  for (let k = 0, t = 0; t < rw.T - .05; k++, t = k * dt) {
    rw.tau = t; SH.at(t); rw.L.at?.(t, 0, rw); rw.gnd?.at(t); if (rw.hev.length) LOT.tape(rw.hev, t); if (k % 300 === 0) await new Promise(r => setTimeout(r));
    for (const g of rif) {
      if (t < g.t0) continue; const m = rw.men[g.id];
      if (!g.g) { m.free(); m.at(Math.max(m.t0 + .01, g.t0 - .02), 0); const b = m.b; if (!b) { g.off = true; continue } b.d = 5; b.gun = true; b.nogun = false; b.solve(); b.write(); const o = C.gunAt(b), w = m.pos.clone(), v = new T.Vector3(); if (m.doll) { const d = m.doll, i = Math.min(d.n - 1, 2); v.set(rw.D['d.0'][d.at + i] - rw.D['d.0'][d.at], 0, rw.D['d.2'][d.at + i] - rw.D['d.2'][d.at]).multiplyScalar(.15 / Math.max(1, i)).clampLength(0, 5) } g.g = { ...o, v: v.multiplyScalar(.8).add(new T.Vector3(R.r(-.4, .4), R.r(.5, 1.6), R.r(-.4, .4))), w: new T.Vector3(R.r(-4, 4), R.r(-3, 3), R.r(-4, 4)), t: 0 }; if (o.p.distanceTo(w) > 3) { g.off = true; far++; m.free(); continue } m.free(); g.k = 0; g.sg = { i: g.i, t0: t, s: [] }; gs.push(g.sg) }
      if (g.off) continue; const o = g.g; if (!g.sg) { if ((k + g.i) % 15 || o.p.y - floorAt(o.p.x, o.p.z, o.p.y + .2) < .17) continue; o.t = 0; o.v.set(0, 0, 0); g.k = 0; g.sg = { i: g.i, t0: t, s: [] }; gs.push(g.sg); again++ }
      if (g.k++ % 2 === 0) g.sg.s.push(rigid(o)); if (C.gunFall(o, dt) || o.low && o.t > 6) { g.sg.s.push(rigid(o)); g.sg = null }
    }
    for (const m of men) {
      const d = m.doll, te = d.t0 + (d.n - 1) / 15; if (t < te) continue; let q = st.get(m);
      if (!q) {                                                             // where the tape left him, and how fast he was going
        d.more = null; const take = u => { m.rest = false; m.at(u, 0); return m.b.pup.bs.map(b => ({ d: b.d, p: b.p.clone(), q: b.q.clone() })) }, a = take(Math.max(d.t0, te - 1 / 15)), b = take(te + .001), D = { bs: b.map((x, i) => ({ ...x, pp: x.p.clone(), pq: x.q.clone(), v: d.n > 1 ? x.p.clone().sub(a[i].p).multiplyScalar(15) : new T.Vector3(), w: new T.Vector3() })), t: 0, still: 0, over: 0, loc: d.loc }; m.free(); st.set(m, q = { D, on: false, k: 0, y0: D.bs[0].p.y, n: 0 }); if (!C.lies(D, .20)) begin(q, m, t, 'let go in the air')
      }
      if (!q.on) { if ((k + m.i) % 5 === 0 && !C.lies(q.D, .26)) { for (const b of q.D.bs) { b.v.set(0, 0, 0); b.w.set(0, 0, 0); b.pp.copy(b.p); b.pq.copy(b.q) } Object.assign(q.D, { t: 0, still: 0, over: 0, free: 0 }); begin(q, m, t, 'nothing left under him') } else continue }
      if (q.k++ % 2 === 0) q.seg.s.push(frame(q.D)); const e = C.sink(q.D, dt); if (e) { q.seg.s.push(frame(q.D)); q.on = false; q.k = 0; log.push(`#${m.i} ${m.name}: ${q.seg.why} at ${q.seg.t0.toFixed(1)}, down ${(q.seg.y - q.D.bs[0].p.y).toFixed(1)} m in ${((q.seg.s.length - 1) / 15).toFixed(1)} s`) }
    }
  }
  function begin(q, m, t, why) { q.on = true; q.k = 0; q.n++; q.seg = { i: id.get(m.i), t0: t, s: [], why, y: q.D.bs[0].p.y }; segs.push(q.seg) }
  for (const m of men) m.free();
  // the tape as it is, without anything an earlier mending left and without the rifles, and these columns behind it
  const dv = new DataView(raw.buffer, raw.byteOffset), n = dv.getUint32(0, true), M = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + n))), body = raw.subarray(4 + n), BY = { u8: 1, i8: 1, i16: 2, u16: 2, i8d: 1, i16d: 2, u16d: 2, q16: 2, q16d: 2, q8: 1, ms: 4 }, keep = []; let base = 0;
  for (const c of Object.keys(M.cols)) if (/^(e|guns)\./.test(c)) delete M.cols[c]; for (const [, c] of Object.entries(M.cols).sort((a, b) => a[1][1] - b[1][1])) { const l = c[2] * BY[c[0]]; keep.push(body.subarray(c[1], c[1] + l)); c[1] = base; base += l } delete M.wakes; delete M.gunw;
  const w = new Writer({}), put = (key, L, tys, w0) => { const fr = L.flatMap(q => q.s), sg = L.map(q => q.s.length); tys.forEach((ty, i) => w.col(key + i, ty, fr.map(r => r[i]), sg)); let at = 0; return L.map(q => { const o = w0(q, at); at += q.s.length; return o }) };
  const L = segs.filter(q => q.s.length > 1).sort((a, b) => a.i - b.i || a.t0 - b.t0); if (L.length) M.wakes = put('e.', L, [...Array(3).fill('i16d'), ...Array(44).fill('i8d')], (q, at) => [q.i, +q.t0.toFixed(3), at, q.s.length]);
  const seen = new Set(), G = gs.filter(q => q.s.length > 1), first = G.filter(q => !seen.has(q.i) && seen.add(q.i)), rest = G.filter(q => !first.includes(q)).sort((a, b) => a.i - b.i || a.t0 - b.t0), idx = new Map(first.map((q, i) => [q.i, i])), al = put('guns.', [...first, ...rest], Array(7).fill('q16d'), (q, at) => ({ q, at })); M.guns = al.slice(0, first.length).map(({ q, at }) => [rw.rifles[q.i].id, rw.rifles[q.i].team, +rw.rifles[q.i].t0.toFixed(3), at, q.s.length]); M.gunw = al.slice(first.length).map(({ q, at }) => [idx.get(q.i), +q.t0.toFixed(3), at, q.s.length]);
  const s0 = M.segs.length, sg = w.meta.segs || []; for (const c in w.meta.cols) { const q = w.meta.cols[c].slice(); q[1] += base; q[q.length - 1] += s0; M.cols[c] = q } M.segs.push(...sg); const used = new Map(); for (const c of Object.values(M.cols)) if (c[0].endsWith('d')) { const k = c[c.length - 1]; if (!used.has(k)) used.set(k, used.size); c[c.length - 1] = used.get(k) } M.segs = [...used.keys()].map(k => M.segs[k]);
  const h = new TextEncoder().encode(JSON.stringify(M)), out = new Uint8Array(4 + h.length + base + w.o); new DataView(out.buffer).setUint32(0, h.length, true); out.set(h, 4); let o = 4 + h.length; for (const b of [...keep, ...w.b]) { out.set(b, o); o += b.length } log.push(`${M.guns.length} rifles put back beside their men, ${again} of them fell again later, ${far} had no hand to come from`); return { out, log, n: L.length, frames: L.reduce((a, q) => a + q.s.length, 0) };
}
