// The buildings everybody knows can be shot to pieces as well (ruin.js). Each is built by hand, stone by stone (landmarks.js, stone.js); when somebody has a mind to break one, it is built a second time, this time as a design that can be taken apart:
// the same stones in a frame of their own, small things whole, walls in pieces as wide as a man is tall, and rooms behind them.
import * as T from 'three'; import { A, pbr } from '../../assets.js'; import { count, since } from '../../world.js'; import * as RU from '../../ruin.js'; import { fall, gather, give, land, none, reach, vary } from '../../raze.js'; import { D } from '../../ruin.js'; import * as FX from '../../fx.js'; import { S } from '../../state.js'; import { playD } from '../../audio.js'; import { Mason, mats } from './stone.js'; import { ahead_, drops } from './block.js'; import { clamp, lerp } from '../../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), ONE = V(1, 1, 1), YA = V(0, 1, 0);
/** what each surface is, to whoever breaks it */ const KIND = { brick: 'brick', church: 'brick', yellow: 'brick', lime: 'ashlar', gran: 'ashlar', rough: 'ashlar', brown: 'ashlar', marble: 'ashlar', white: 'paint', cream: 'paint', green: 'paint', black: 'paint', gold: 'gilt', copper: 'roof', slate: 'roof', glass: 'glass', iron: 'iron', bronze: 'iron', tube: 'iron', ply: 'ply', dark: 'k', net: 'rug', lamp: 'glass', oak: 'wood', plaster: 'stucco', carpet: 'rug' };
/** somebody who builds, and nobody ever runs into it: that is only for taking apart */
class Notes extends Mason { constructor(M4) { super(); this.m = M4; this.notes = true } box() { return {} } free() { return {} } }
/** the insides are only ever seen through a hole */
const inner = () => { const M = mats(); M.oak ||= pbr({ mic: 'wood', c: [.170, .118, .078], r: .72, still: 1, surf: '{ float up=step(.7,abs(N.y)), u=(up>.5?vO.x:vO.y)/.19, i=floor(u), h=h3(vec3(i,3.,7.)), g=n3(vec3(up>.5?vO.x*41.:(vO.x+vO.z)*2.3,vO.y*37.,vO.z*2.3+h*9.)); s.alb*=(.52+.62*g)*(.74+.5*h); float j=smoothstep(.06,.0,min(fract(u),1.-fract(u))); s.alb*=1.-.7*j*up; }' }); M.plaster ||= pbr({ mic: 'plaster', c: [.66, .63, .55], r: .92, still: 1, surf: 's.alb*=.80+.28*fb3(vO*1.3);' }); M.carpet ||= pbr({ c: [.20, .035, .040], r: .97, spec: .1, still: 1, surf: 's.alb*=.7+.5*n3(vO*31.);' }); return M };
export const marks = [];
/**
 * A building that stands there and can be broken. f: { x, z, yaw, y: the height of the pavement, abs: the plan counts its heights from the sea and not from there }. build(m, open): all that belongs to it; open: also what is inside, which nobody sees until then.
 * o: { bl: [{ x, z, w, d, H, top, lv }] where its walls are and at what heights it has floors, hard, tough, stay, heap, brick, big: how wide a wall piece, hung: [[x0, x1, z, deep]] what hangs in front of it there comes down as well, down(u) }
 */
export function mark(scene, id, f, build, o = {}) {
  const M = inner(), name = new Map(Object.entries(M).map(([k, m]) => [m, k])), n0 = count(), m = new Mason(); m.at(f.x, f.abs ? 0 : f.y, f.z, f.yaw, () => build(m, false)); const F = new T.Matrix4().compose(V(f.x, f.y, f.z), new T.Quaternion().setFromAxisAngle(YA, f.yaw), ONE), I = F.clone().invert();
  // how far it reaches, in its own frame
  const bb = reach(m.k.l.values(), I);
  const grp = m.put(scene, 3), boxes = since(n0), uF = { value: F }, nm = q => `${KIND[name.get(q)] || 'k'}_${id}_${name.get(q)}`, ph = S.phone; let kept = null;
  const make = () => { if (!kept) { const n = new Notes(new T.Matrix4()); if (f.abs) n.at(0, -f.y, 0, 0, () => build(n, true)); else build(n, true); kept = new Map(gather(n.k.l).map(q => [q.mat, q.geo])) } return kept };
  const all = [...new Set([...m.k.l.keys(), ...(o.inn || []).map(k => M[k])])]; for (const q of all) A.mats[nm(q)] ||= vary(q, uF);
  const prims = all.map((q, i) => ({ part: 'main', mat: nm(q), gut: !m.k.l.has(q) ? 1 : 0, get lods() { const g = make().get(q) || none(); if (i === all.length - 1) setTimeout(() => { kept = null }); return [g] } })), lv = b => ({ id: 0, M: new T.Matrix4().makeTranslation(b.x || 0, b.y || 0, b.z || 0), w: b.w, d: b.d, H: b.H, top: b.top ?? b.H, lv: b.lv || [0], in: .85 });
  A.models[id] = { bb: [bb.min.x, bb.min.y, bb.min.z, bb.max.x, bb.max.y, bb.max.z], cs: (o.cs || 2.6) * (ph ? 1.3 : 1), cy: (o.cy || 2.2) * (ph ? 1.3 : 1), vx: o.vx || .56, fine: (o.fine || 2.6) * (ph ? 1.4 : 1), parts: {}, lods: 1, dist: [], prims, gutf: { gut: () => ({ geos: {}, blocks: (o.bl || []).map(lv) }) } };
  const site = RU.add(id, F, { boxes, dull: true, tough: o.tough ?? .8, hard: o.hard ?? .8, heap: o.heap || 3.2, bulk: 1.7, burn: false, stay: o.stay, topple: o.topple, hide: on => { for (const q of grp.children) q.visible = !on; o.hide?.(on) }, leans: (u, B) => leans(u, B, o), gives: (u, l) => give(u, l, o), falls: (u, B) => falls(u, B, o), hits: (u, B, x, z, n) => { land(u, B, x, z, n, o); o.hits?.(u, B, x, z, n) } }); site.mark = true; site.mound = o.brick ? 1 : 0; marks.push(site); return { site, grp, F };
}
/** it goes: the dust that is squeezed out of it, and the noise */
function falls(u, B, o) {
  const M = u.M, c = fall(u, B, o), q = new T.Matrix4().extractRotation(M); const t0 = D.t, z0 = o.hung ? drops(o.hung.map(([x0, x1, z, deep]) => { const a = V(x0, 0, z).applyMatrix4(M), t = V(1, 0, 0).applyMatrix4(q); return [a.x, a.z, t.x, t.z, x1 - x0, deep, c.y] })) : null, f = z0 && (t => z0.at(t - t0)); if (f) { (u.also ||= []).push(f); u.log.push({ t: D.t, undo: () => { z0.off(); u.also.splice(u.also.indexOf(f), 1) } }) } o.down?.(u, B, c);
}
/** which way it leans, a second before it goes: the houses that will get it on the head are taken apart on paper in the meantime */
function leans(u, B, o) { if (!o.topple) return; const L = B.b.top; for (let d = 6; d < L + 4; d += 7) ahead_(B.h.x + B.dir.x * d, B.h.z + B.dir.z * d, 6) }
