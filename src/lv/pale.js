// Where a battlefield ends. Around every place in the open country runs a belt of wire, with walls of concrete where a road or a lane comes through it, and gates that open for whatever drives in on the tape.
// So there is always something one can see that stops one. (The city has a fence of its own: cordon.js, boston.js. A ship has a rail, and a lake or the sea gets deep: player.js)
import * as WD from '../world.js'; import { S } from '../state.js'; import { cordon } from './cordon.js';
const WALLED = 6.2;
/**
 * pts: round the place with the sun (the inside on the right hand). doors: [x, z, how wide, when it stands open on the tape: [[from, to], …], or nothing: then it is walled up]
 * reach: how far one may go at most, wire or no wire. lines and gates: as in cordon.js, where a place has fences of its own and only the gaps in them have to be shut
 */
const wall = (a, b, stop) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]); return [[a, b], { wall: [[0, L + 1]], stop: stop ? [L / 2] : [] }] }, PALES = {
  beach: { pts: [[-238.5, -284], [238.5, -284], [238.5, 178.5], [-238.5, 178.5], [-238.5, -284]], open: 0, doors: [[238.5, 127, 11], [-238.5, 127, 11]], reach: [-238.5, 238.5, -300, 178.5], signs: [0, 0, 3], every: 1.6 },
  sandwich: { pts: [[-117.4, 121.6], [-117.4, -133.6], [117.4, -133.6], [117.4, 121.6], [-117.4, 121.6]], doors: [[-117.4, -1.3, 9.4, [[62, 66]]], [117.4, -.2, 9.4, [[93, 97]]], [13.2, 121.6, 6]], signs: [0, 2, 3] },
  bomb: { pts: [[-121.4, 117.6], [-121.4, -135.6], [128.6, -135.6], [128.6, 117.6], [-121.4, 117.6]], doors: [[-121.4, -1.3, 11.4, [[84, 88], [140, 144], [206, 210]]], [128.6, -1.6, 15]], signs: [2, 3, 0] },
  ash: { pts: [[-119.6, 52], [-119.6, -119.6], [150, -119.6], [150, -84], [128.6, -62], [128.6, 53]], doors: [[139, -119.6, 11, [[-9, 5]]]], reach: [-119.6, 150, -119.6, 72], signs: [0, 0, 3] },
  port: { reach: [-119.6, 141, -57.2, 60], lines: [[[[-119.6, 60], [-119.6, -57.2]], { signs: [3, 0] }], [[[141, -57.2], [141, 60]], { signs: [3, 0] }], [[[141, 60], [118, 60]]], [[[-116, 60], [-119.6, 60]]], [[[-86.8, 61.2], [-104.2, 61.2]]]], gates: [...[20, 28, 36].map(z => ({ line: 1, at: z + 57.2, w: 5.2 })), { line: 4, at: 8.7, w: 17.4, open: [[-9, 9], [235, 239]] }] },
  school: { reach: [-59.2, 64.2, -50.6, 119.2], lines: [[[[-59.2, -36.2], [-59.2, -50.6], [60.4, -50.6], [60.4, -36.2]], { wall: [[1, 13.2], [135.2, 147.4]], stop: [7, 141], signs: [2, 3] }], wall([-59.4, 5.4], [-59.4, -2.6], 1), wall([60.4, 8], [60.4, 18], 1), [[[59, 59.3], [62.8, 59.3]]], [[[64.2, 92.6], [64.2, 102.4]]]], gates: [{ line: 4, at: 4.9, w: 7.4, open: [[222, 340]] }] },
  bridge: { reach: [-213.6, 215.6, -9.4, 9.4], lines: [wall([-213.6, 9.2], [-213.6, -9.2], 1), wall([215.6, -9.2], [215.6, 9.2], 1)] }
};
/** the wire of this chapter. Is put down when everything else stands: what grows in its way is cut */
export function pale(id) {
  const o = PALES[id]; if (!o) return; if (o.lines) { S.lv.bounds = o.reach; WD.last.push(scene => { S.pale = cordon(scene, { ...o, seed: 1639 }); S.pale.at(1e9) }); return } const P = o.pts, seg = P.slice(1).map((b, i) => ({ a: P[i], b, L: Math.hypot(b[0] - P[i][0], b[1] - P[i][1]) })), box = [Math.min(...P.map(p => p[0])), Math.max(...P.map(p => p[0])), Math.min(...P.map(p => p[1])), Math.max(...P.map(p => p[1]))]; S.lv.bounds = o.reach || box;
  WD.last.push(scene => {
    const off = (x, z) => { let d = 1e9; seg.forEach((s, i) => { if (i === o.open) return; const ux = (s.b[0] - s.a[0]) / s.L, uz = (s.b[1] - s.a[1]) / s.L, u = Math.max(0, Math.min(s.L, (x - s.a[0]) * ux + (z - s.a[1]) * uz)); d = Math.min(d, Math.hypot(x - s.a[0] - ux * u, z - s.a[1] - uz * u)) }); return d };
    WD.thin((k, M) => { const e = M.elements, tall = /^(pine|wp|maple|cedar)/.test(k); return !/^cd_|pole/.test(k) && off(e[12], e[14]) < (tall ? 1.7 : 1.35) }); for (const b of WD.since(0)) if (b.surf === 'wood' && b.hx < .4 && b.hz < .4 && off(b.x, b.z) < 1.7) b.dead = true; const lines = [], gates = [];
    seg.forEach((s, i) => { if (i === o.open) return; const q = { roll: true, wall: [], stop: [], signs: o.signs, every: o.every }, li = lines.length; for (const [x, z, w, open] of o.doors || []) { const ux = (s.b[0] - s.a[0]) / s.L, uz = (s.b[1] - s.a[1]) / s.L, u = (x - s.a[0]) * ux + (z - s.a[1]) * uz; if (u < 0 || u > s.L || Math.abs((x - s.a[0]) * uz - (z - s.a[1]) * ux) > .5) continue; if (open) { q.wall.push([u - w / 2 - WALLED, u - w / 2], [u + w / 2, u + w / 2 + WALLED]); gates.push({ line: li, at: u, w, open }) } else { q.wall.push([u - w / 2 - 1.5, u + w / 2 + 1.5]); q.stop.push(u) } } lines.push([[s.a, s.b], q]) });
    const c = S.pale = cordon(scene, { lines, gates, seed: 1639 }); c.at(1e9)
  })
}
