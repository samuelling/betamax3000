// Explore, the Sagamore Bridge. It is whole to begin with. Every length of the road is a thing of its own that hangs from the arches: a charge on it, and it drops into the canal. The arches take more than one. Then they
// come down as a whole, from where they were hit towards both ends, and take along whatever still hangs on them. Where everything is depends on nothing but the clock of ruin.js: hold T, and it comes up out of the water again.
import * as T from 'three'; import { S } from '../state.js'; import { touch } from '../world.js'; import { D } from '../ruin.js'; import * as FR from '../frail.js'; import * as FX from '../fx.js'; import { play3, playD } from '../audio.js'; import { Shatter } from '../shatter.js'; import { R, clamp, hash } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
/** RUN: how fast it goes along the arches, in metres a second. HOLD: how much they take (a charge is 1.5, a rocket 1.25, what falls out of the sky a little less) */
const RUN = 38, HOLD = 2.6, CONC = [.42, .41, .39], HZ = 30, a1 = V();
export class Span {
  /** o: slabs: the lengths of road and what else falls as one (Slab), steel: the arches (Kit), boxes: what is solid about them, loose: [[id, matrix]…] what stands on the road or up there, hang: meshes that hang on the arches, ride: [{ x, l: [meshes] }] lamps on the road, way: a ladder up them, panels: [[x, z, y0, y1]…] where one can hit them, half: half as long as such a panel, DK */
  constructor(scene, o) {
    Object.assign(this, o, { T0: Infinity, h0: null, hits: [], spl: [], tl: 0, said: 0 }); const { DK } = o;
    this.sh = new Shatter(scene, o.steel.parts(), { t: 100, th: 0, size: 7.6, tall: 1.1, dur: 8.5, seed: 1935, jit: .9, spin: 6, bounce: .1, heap: 1.2, bulk: .06, dust: 0, surf: 'hard', rubble: false, sea: 0, deep: 4 }); this.sh.clock = () => this.T0 < Infinity ? 100 + D.t - this.T0 : 99;
    for (const s of o.slabs) { if (s.steel) continue; s.f = FR.add({ p: [s.c.x, DK - .6, 0], h: 1.3, r: .2, w: [s.hx - .25, 7.4], need: 1.7, snd: 'impact_rock', bits: [['lump', CONC, 16, [.5, .34, .46]], ['lump', CONC, 12, .17]], run: 7, set: u => { if (u === 0) this.drop(s) } }) }
    const hit = (p, s) => { const l = this.hits.at(-1); if (l && l.t === D.t && l.x === p.x && l.z === p.z) return; this.hits.push({ t: D.t, x: p.x, z: p.z, s }); this.wound(p) }; for (const [x, z, y0, y1] of o.panels) FR.add({ p: [x, y0, z], h: y1 - y0, r: .7, w: [o.half, .5], need: 1.25, hit });
    // what stands on it, and what hangs up there
    this.rid = []; for (const [id, M] of o.loose) { const x = M.elements[12], y = M.elements[13], z = M.elements[14], s = y < DK + 3 ? o.slabs.find(q => !q.steel && Math.abs(q.c.x - x) <= q.hx) : null; if (s || y > DK + 3) this.rid.push({ id, M, base: M.clone(), s, p: V(x, y, z), on: false }) } for (const m of o.ride) { const s = o.slabs.find(q => !q.steel && Math.abs(q.c.x - m.x) <= q.hx); if (!s) continue; for (const q of m.l) { q.matrixAutoUpdate = false; q.updateMatrix(); this.rid.push({ m: q, M: q.matrix, base: q.matrix.clone(), s, on: false }) } } this.hng = o.hang.map(m => { m.updateMatrix(); m.updateMatrixWorld(true); m.matrixAutoUpdate = false; return { m, base: m.matrix.clone(), p: V().setFromMatrixPosition(m.matrixWorld) } }); if (o.way) o.way.dead = () => D.t >= this.T0 + this.lag(o.way.x);
  }
  lag(x) { return Math.max(0, Math.abs(x - this.x0) - 6) / RUN }
  /** a length of the road lets go */
  drop(s) {
    if (D.back) return; const { DK } = this, x = s.c.x; playD('collapse', V(x, DK, 0), 5, R.r(1, 1.15), 700, 60); play3('impact_rock', V(x, DK, 0), 5, .5, 400, 30); for (let i = 0; i < 12; i++) FX.dust(x + (i & 1 ? 1 : -1) * s.hx + R.r(-.6, .6), DK - R.r(0, 1.2), R.r(-7, 7), R.r(1.6, 3), .36, [R.r(-1, 1), R.r(-2.4, -.4), R.r(-1, 1)]); FX.shake(V(x, DK, 0), .34, 46);
    if (!this.said) { this.said = 1; S.ms?.b.after(6, () => { if (this.T0 === Infinity) S.ms.tell('arch', 'The arches can come down too: two charges, where the steel meets the road', 7) }) }
  }
  /** hit, and it holds */
  wound(p) {
    for (let i = 0; i < 5; i++) FX.impact(a1.set(p.x + R.r(-1.6, 1.6), p.y + R.r(-.4, 1.8), p.z + R.r(-.5, .5)), V(R.r(-1, 1), 1, R.r(-1, 1)).normalize(), 'metal'); const q = V(p.x, p.y + 3, p.z); play3('impact_metal', q, 7, .42, 600, 40); S.ms?.groan?.(q, 7, R.r(.85, 1)); this.said = 1; let s = 0; for (const h of this.hits) s += h.s; if (s < HOLD) S.ms?.tell('held', 'The steel is holding. Hit it again', 3.6)
  }
  /** and now it does not */
  begin(h) {
    this.x0 = h.x; const j = q => hash(q.i, 5) % 997 / 997 * .22; this.sh.wait((c, q) => this.lag(c.x) + j(q)); const { sh } = this, { n, ch, F, Tk } = sh; for (const r of this.rid) if (!r.s) r.i = sh.nearest(r.p); for (const r of this.hng) r.i = sh.nearest(r.p);
    // where each piece goes into the water, and when
    const l = []; for (const q of ch) { for (let f = 1; f < F; f++) { const e = (f * n + q.i) * 7; if (q.c.y + Tk[e + 1] > .4) continue; const x = q.c.x + Tk[e]; if (Math.abs(x) < 78) l.push({ t: f / HZ + this.lag(q.c.x) + j(q), x, z: q.c.z + Tk[e + 2], A: q.A }); break } } l.sort((a, b) => b.A - a.A); this.spl = l.slice(0, S.light ? 14 : 34).sort((a, b) => a.t - b.t).map(q => ({ ...q, sz: clamp(Math.sqrt(q.A) * .11, .5, 1.5), p: null }));
    this.end = Math.max(...this.sh.lag) / HZ; this.mk = []; for (let x = -88; x <= 88; x += 16) this.mk.push({ x, t: this.lag(x) }); this.tl = -1
  }
  /** is any of it moving? (so that nobody skips over it when it runs backwards) */
  get live() { const t = D.t; return t > this.T0 && t < this.T0 + (this.end || 0) + 5 || this.slabs.some(s => s.u > 0 && s.u < 4.2) }
  tick() {
    const t = D.t, { hits, DK } = this; while (hits.length && hits.at(-1).t > t) hits.pop(); let sum = 0, h0 = null; for (const h of hits) { sum += h.s; if (sum >= HOLD) { h0 = h; break } } if (h0 && h0 !== this.h0) this.begin(h0); this.h0 = h0; this.T0 = h0 ? h0.t + .5 : Infinity; const u = h0 ? t - this.T0 : -1;
    for (const s of this.slabs) { const b = Math.min(s.f?.t0 ?? Infinity, Math.abs(s.c.x) < 96 && h0 ? this.T0 + this.lag(s.c.x) + .15 : Infinity); s.at(b === Infinity ? -9 : t - b) }
    // what is solid about the arches goes where they go
    if (h0 || this.off) { let any = false; for (const b of this.boxes) { const d = h0 ? u >= this.lag(b.x) + .05 : false; if (d) any = true; if (b.dead !== d) b.dead = d } this.off = any }
    for (const r of this.rid) { const on = r.s ? r.s.u > 0 : u > 0; if (!on && !r.on || r.id && FR.lost(r.M)) continue; if (on) { if (r.s) r.M.copy(r.s.F[0].g.matrix).multiply(r.base); else this.sh.carry(r.i, r.base, r.M) } else r.M.copy(r.base); r.on = on; if (r.m) { r.m.visible = !r.s || r.s.F[0].g.visible; r.m.updateMatrixWorld(true) } else touch(r.id) }
    if (u > 0 || this.hon) { for (const r of this.hng) { if (u > 0) this.sh.carry(r.i, r.base, r.m.matrix); else r.m.matrix.copy(r.base); r.m.updateMatrixWorld(true) } this.hon = u > 0 }
    // ---- what one hears of it
    if (u > 0 && !D.back) { for (const k of this.mk) if (k.t > this.tl && k.t <= u) { const q = V(k.x, DK + 14, 0); play3('impact_metal', q, 8, R.r(.32, .5), 900, 70); if ((this.nk = (this.nk || 0) + 1) & 1) playD('collapse', q, 6, R.r(.75, .95), 1300, 110); else S.ms?.groan?.(q, 8, R.r(.6, .85)); FX.shake(q, .5, 90) } for (const q of this.spl) if (q.t > this.tl && q.t <= u && S.clock - (this.ts || 0) > .10) { this.ts = S.clock; play3('splash_big', a1.set(q.x, 0, q.z).clone(), 5, R.r(.62, .85), 700, 60) } } this.tl = u
  }
  /** the water it throws up. It is worked out from how long ago it went in, so it goes back down as well */
  puffs(o, cp, fw) {
    const u = this.h0 ? D.t - this.T0 : -1; if (u < 0) return; for (const q of this.spl) { const a = u - q.t; if (a < 0 || a > 3.4) continue; q.p ||= [0, .9, 1.7].map((_, i) => { const c = FX.capture('puff', ['splash', q.x + (i ? (i - 1.5) * 6 * q.sz : 0), 0, q.z + (i ? (i & 1 ? 3 : -3) * q.sz : 0), { life: 2.3 + i * .3, size: [9 * q.sz * (1 - i * .18), 12 * q.sz * (1 - i * .16)], col: [.40, .43, .45], alpha: .9, anchor: 0 }], 7 + i, 0).p[0]; c.b = i * .10; return c }); for (const p of q.p) { const t = a - p.b; if (t < 0 || t >= p.life) continue; p.t = t; p.d = (p.x - cp.x) * fw.x + (p.y - cp.y) * fw.y + (p.z - cp.z) * fw.z; if (p.d > -p.s1) o.push(p) } }
  }
}
