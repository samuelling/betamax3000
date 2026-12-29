// Explore: whatever nobody has given a way of its own to break gets a simple one here: a sign on two posts, a flagpole, a stone for the fallen, a searchlight. It is there or it is not, and what it was made of flies about.
// What a building, a timed fall or somebody else looks after already is found out by asking: everybody is told to put his things away for a moment, and what disappears is his.
import * as T from 'three'; import { S } from './state.js'; import { W, boxes } from './world.js'; import * as RU from './ruin.js'; import * as SH from './shatter.js'; import * as FR from './frail.js'; import { height } from './terrain.js'; import { clamp } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
/** the colour something is painted in, as far as one can tell */
const tone = m => { const u = m.uniforms, c = u?.cT?.value; return c && !(u.tB && Math.min(c.x, c.y, c.z) > .7) ? [c.x, c.y, c.z] : [.30, .28, .25] };
export function find() {
  const sc = S.scene, L = [], bb = new T.Box3(), b = new T.Box3(), z = V(); sc.updateMatrixWorld(true);
  for (const o of sc.children) {
    /* (what one can still use, and what has been told what to do already, says keep) */ if (!o.visible || o.isSkinnedMesh || o.userData.keep || o.userData.only || o.isLight || o.isCamera || o.frustumCulled === false) continue; const l = []; let no = false; bb.makeEmpty();
    o.traverseVisible(m => { if (no || !m.isMesh && !m.isLine && !m.isPoints) return; const g = m.geometry, t = m.material; if (m.isInstancedMesh || m.isSkinnedMesh || g?.isInstancedBufferGeometry || Array.isArray(t) || !g?.attributes.position?.count) { no = true; return } if (t.blending === T.AdditiveBlending || t.defines && ('RUIN' in t.defines || 'CHUNK' in t.defines)) return; if (!g.boundingBox) { if (g.attributes.position.array) g.computeBoundingBox(); else if (g.boundingSphere) g.boundingBox = g.boundingSphere.getBoundingBox(new T.Box3()); else { no = true; return } } bb.union(b.copy(g.boundingBox).applyMatrix4(m.matrixWorld)); l.push(m) }); if (no || !l.length || bb.isEmpty()) continue;
    bb.getSize(z); const D = z.length(); if (D < .5 || D > (o.userData.loose ? 20 : 9.2) || !Number.isFinite(D)) continue; /* (where nearly everything has a way of its own, only what is said to be loose) */ if (S.lv.own && !o.userData.loose) continue; const c = bb.getCenter(V()), g_ = height(c.x, c.z); /* nothing that flies, no patch of road, nothing far below */ if (bb.min.y > g_ + 60 || bb.max.y < g_ - 2 || z.y < .3 && bb.min.y < g_ + .4) continue; L.push({ o, l, c, D, lo: bb.min.clone(), hi: bb.max.clone() })
  }
  const vis = q => q.o.visible ? q.o.children.reduce((a, e) => a + (e.visible ? 1 : 0), 1) : 0, gone = new Set(), ask = f => { const was = L.map(vis); f(true); L.forEach((q, i) => { if (vis(q) !== was[i]) gone.add(q) }); f(false) };
  for (const s of RU.sites) if (!s.r && s.o.hide && !s.o.dead?.()) ask(s.o.hide); const own = new Set([...SH.made.flatMap(s => [s.whole, s.broken]), ...FR.mine()]); return L.filter(q => !gone.has(q) && !own.has(q.o) && !q.l.some(m => own.has(m)));
}
/** each of them can be blown up from now on. -> how many there are */
export function adopt() {
  const L = find(), z = V(); for (const q of L) {
    const { o, l, c, D, lo, hi } = q, sz = z.copy(hi).sub(lo), s0 = o.scale.clone(), r = .25, w = [Math.max(0, sz.x / 2 - .25), Math.max(0, sz.z / 2 - .25)], in_ = b => !b.site && !b.ref && !b.heap && b.x > lo.x - .15 && b.x < hi.x + .15 && b.z > lo.z - .15 && b.z < hi.z + .15 && b.y > lo.y - .3 && b.y < hi.y + .3 && Math.max(b.hx, b.hz) < Math.max(sz.x, sz.z) * .5 + .6, k = clamp(D * 1.5, 3, 12), bits = []; const m = l.slice().sort((a, b) => b.geometry.attributes.position.count - a.geometry.attributes.position.count).slice(0, 3); for (const e of m) { const t = e.material, metal = (t.uniforms?.mk_?.value ?? 0) > .15, col = tone(t); bits.push([metal ? 'metal' : D > 3 ? 'board' : 'stick', col, Math.ceil(k / m.length), metal ? [.5, 1, .4] : [1.1, 1, 1.1]], ['lump', col, Math.ceil(k / m.length / 2), .14]) }
    q.f = FR.add({ p: [c.x, lo.y, c.z], h: sz.y, r, w, need: clamp(.40 + D * .045, .45, 1.0), snd: m.some(e => (e.material.uniforms?.mk_?.value ?? 0) > .15) ? 'impact_metal' : 'impact_wood', bits, b: boxes.filter(in_), set: u => { o.scale.copy(s0); if (u >= 0) o.scale.multiplyScalar(1e-4); o.updateMatrix(); o.updateMatrixWorld(true); /* a lamp, a beam: what goes with it */ o.userData.broke?.(u >= 0) } })
  } return L;
}
