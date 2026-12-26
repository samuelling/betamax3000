// A hole in the tape. Something happened in another place, and the chapter cannot go on before somebody has been there. The page goes away for that, so everything the chapter was is written down first,
// and when it comes back the tape runs on from the same second, with the same people in it and the same people lying where they fell.
const KEY = 'hole', KEEP = 6 * 3600e3;
/** what was written down, if it was not too long ago */
export const read = () => { try { const o = JSON.parse(sessionStorage.getItem(KEY)); return o && Date.now() - o.t < KEEP ? o : null } catch (e) { return null } };
export const write = o => { try { sessionStorage.setItem(KEY, JSON.stringify({ ...o, t: Date.now() })); return true } catch (e) { return false } };
export const clear = () => { try { sessionStorage.removeItem(KEY) } catch (e) { } };
const r3 = v => [v.x, v.y, v.z].map(n => +n.toFixed(3)), r4 = l => Array.from(l, n => +n.toFixed(4));
/** everything the tape has to remember */
export function pack(rw, p, shots) {
  const lying = q => { const b = q.m.b, D = b?.doll || b?.lie; return D ? { i: q.m.i, p: r3(D.bs[0].p), q: r4(D.bs.flatMap(k => [k.q.x, k.q.y, k.q.z, k.q.w])), l: r4(D.loc) } : { i: q.m.i } };
  return { lv: rw.L.id, tau: rw.tau, me: rw.me.i, pos: r3(p.pos), yaw: +p.yaw.toFixed(4), crouch: p.crouch, hp: p.hp, trk: rw.trk, slow: rw.slow, fell: rw.fell, lives: rw.lives, stats: rw.stats, judged: [...rw.judged], done: [...rw.done], res: [...rw.res], taught: rw.taught, brought: rw.brought, spared: rw.spared.map(m => m.i), slain: rw.slain.slice(-24).map(lying), arms: p.w.map(w => [w.id, w.ammo, w.res]), cur: p.cur, nades: p.nades, shots };
}
