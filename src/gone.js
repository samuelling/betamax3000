// What stands in a building, or hangs on it, goes where the wall or the floor next to it goes. A net of half metres over all of it knows for every place which bit of which part is nearest. The surfaces of everything in there ask
// the net whether that is still up (gl.js, goes), and so does whatever is solid; and it says how far the sky is open by now over a place that used to have a roof.
import * as T from 'three'; import { G } from './gl.js'; import { late } from './idle.js';
const HOLE = 128;
export class Gone {
  /** B: [x0, x1, y0, y1, z0, z1] of all of it. c: how wide a cell is, the same as in the designs (raze.js, vx) */
  constructor(B, c = .5) {
    const n = [0, 1, 2].map(k => Math.ceil((B[k * 2 + 1] - B[k * 2]) / c / 2) * 2), N = n[0] * n[1] * n[2]; Object.assign(this, { B, c, n, F: new Uint8Array(N * 2), who: new Uint8Array(N), far: new Uint8Array(N).fill(255), src: new Int32Array(N).fill(-1), over: new Uint8Array(N), P: [], things: [], t: 0, ch: false });
    const t = this.tex = new T.Data3DTexture(this.F, n[0], n[1], n[2]); t.format = T.RGFormat; t.minFilter = t.magFilter = T.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; G.uGn.value = t; G.uGo.value.set(B[0], B[2], B[4]); G.uGs.value.set(1 / (n[0] * c), 1 / (n[1] * c), 1 / (n[2] * c));
  }
  cell(x, y, z) { const { B, c, n } = this, i = Math.floor((x - B[0]) / c), j = Math.floor((y - B[2]) / c), k = Math.floor((z - B[4]) / c); return i < 0 || j < 0 || k < 0 || i >= n[0] || j >= n[1] || k >= n[2] ? -1 : (k * n[1] + j) * n[0] + i }
  /** One part of it. R: where its roof is overhead, box: its own walls (outside of those only what is higher than low is under it). -> what is to be done once its design is there (raze.js, after) */
  part(site, R, box, low) { const { B, c, n } = this, p = { site, box, low, id: this.P.length + 1, cv: -2, R: [0, 1, 2].flatMap(k => [Math.max(0, Math.floor((R[k * 2] - B[k * 2]) / c)), Math.min(n[k], Math.ceil((R[k * 2 + 1] - B[k * 2]) / c))]) }; this.P.push(p); return p }
  /** which bit of the design every place in there belongs to: whatever is nearest. Where two parts meet, that may well be a bit of the other one */
  *map(p, sp, M) {
    const { B, c, n, src, who, far, over } = this, [i0, i1, j0, j1, k0, k1] = p.R, g = sp.g, e = M.elements, X = n[0], Y = n[0] * n[1], q = [], was = p.was = new Uint8Array((i1 - i0) * (j1 - j0) * (k1 - k0)), at = p.at = new Int32Array(was.length).fill(-1); let w = 0;
    for (let k = k0; k < k1; k++) { for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++, w++) { const x = B[0] + (i + .5) * c, y = B[2] + (j + .5) * c, z = B[4] + (k + .5) * c, a = Math.floor((x - e[12]) / sp.vx) - g.x, b = Math.floor((y - e[13]) / sp.vx) - g.y, d = Math.floor((z - e[14]) / sp.vx) - g.z, s = k * Y + j * X + i, inn = x > p.box[0] && x < p.box[1] && z > p.box[4] && z < p.box[5]; if (inn || !over[s] && y >= p.low) over[s] = p.id; if (a < 0 || b < 0 || d < 0 || a >= g.nx || b >= g.ny || d >= g.nz) continue; const v = (b * g.nz + d) * g.nx + a; if (g.own[v] >= 0) { at[w] = v; if (far[s] && (inn || y >= p.low)) { far[s] = 0; who[s] = p.id; src[s] = v; q.push(s) } } } if (late()) yield }
    /* outwards from there, but no further than five metres */ let a = 0, end = q.length; for (let r = 1; r < 11; r++) { for (; a < end; a++) { const s = q[a], i = s % X, j = (s % Y - i) / X, k = (s - s % Y) / Y; for (let f = 0; f < 6; f++) { if (f === 0 ? i + 1 >= X : f === 1 ? !i : f === 2 ? j + 1 >= n[1] : f === 3 ? !j : f === 4 ? k + 1 >= n[2] : !k) continue; const t = s + (f & 1 ? -1 : 1) * (f < 2 ? 1 : f < 4 ? X : Y); if (far[t] <= r) continue; far[t] = r; who[t] = p.id; src[t] = src[s]; q.push(t) } if ((a & 2047) === 0 && late()) yield } end = q.length }
    this.sky(p, null, was); p.done = true; for (const o of this.P) { o.l = null; o.cv = -2 }
  }
  /** from where one sees the sky straight above: down every column to the first thing that stands. And sideways, a little less with every step */
  sky(p, u, o) {
    const [i0, i1, j0, j1, k0, k1] = p.R, ni = i1 - i0, nj = j1 - j0, nk = k1 - k0, at = p.at, up = u ? v => u.d[v] < HOLE && !u.st[u.s.g.own[v]] : () => true; for (let k = 0; k < nk; k++) for (let i = 0; i < ni; i++) { let l = 255; for (let j = nj - 1; j >= 0; j--) { const w = (k * nj + j) * ni + i; if (l && at[w] >= 0 && up(at[w])) l = 0; o[w] = l } }
    for (const [d, m, len] of [[1, ni, ni], [ni * nj, nk, nk]]) for (let w0 = 0; w0 < o.length; w0++) { const x = d === 1 ? w0 % ni : Math.floor(w0 / d); if (x) continue; let l = 0; for (let i = 0, w = w0; i < len; i++, w += d) { l = Math.max(o[w], l * .80 - 2); o[w] = l } l = 0; for (let i = len - 1, w = w0 + (m - 1) * d; i >= 0; i--, w -= d) { l = Math.max(o[w], l * .80 - 2); o[w] = l } } return o
  }
  /** something solid, or a lamp: P: [[x, y, z] …] the places it covers. off(gone) */
  thing(P, off) { this.things.push({ P: P.map(p => this.cell(...p)).filter(s => s >= 0), off, is: false }) }
  /** an ordinary solid block */
  block(b) { const P = [], m = Math.max(1, Math.round(b.hx * 2 / this.c)), n = Math.max(1, Math.round(b.hz * 2 / this.c)), h = Math.max(1, Math.round(b.hy * 2 / 1.2)); for (let i = 0; i < m; i++) for (let k = 0; k < n; k++) for (let j = 0; j < h; j++) { const u = ((i + .5) / m * 2 - 1) * b.hx, v = ((k + .5) / n * 2 - 1) * b.hz; P.push([b.x + u * b.c + v * b.s, b.y + ((j + .5) / h * 2 - 1) * b.hy, b.z - u * b.s + v * b.c]) } this.thing(P, on => { if (on) { b.was_ = b.dead; b.dead = true } else b.dead = b.was_ }) }
  /** what has happened since: at most eight times a second. -> how many parts of it are broken (ch: something solid has gone, or is back) */
  tick(dt) {
    let n = 0, ch = false; this.ch = false; this.t -= dt; for (const p of this.P) { const u = p.site.r; if (u) n++; if (!p.done || (u ? u.cv : -1) === p.cv || this.t > 0 && u) continue; p.cv = u ? u.cv : -1; ch = true; this.fill(p, u) } if (!ch) return n; this.t = .12; this.tex.needsUpdate = true;
    for (const q of this.things) { let a = 0; for (const s of q.P) if (this.F[s * 2]) a++; const is = a > q.P.length * .45; if (is !== q.is) { q.off(q.is = is); this.ch = true } } return n
  }
  fill(p, u) {
    const { n, F, src, who, over } = this, [i0, i1, j0, j1, k0, k1] = p.R, X = n[0], Y = n[0] * n[1], d = u?.d, st = u?.st, own = u?.s.g.own, o = u ? this.sky(p, u, p.now ||= new Uint8Array(p.was.length)) : null; let w = 0;
    if (!p.l) { let m = 0; for (let s = 0; s < who.length; s++) if (who[s] === p.id) m++; const l = p.l = new Int32Array(m); m = 0; for (let s = 0; s < who.length; s++) if (who[s] === p.id) l[m++] = s } for (const s of p.l) { const v = src[s]; F[s * 2] = u && (d[v] >= HOLE || st[own[v]]) ? 255 : 0 }
    for (let k = k0; k < k1; k++) for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++, w++) { const s = k * Y + j * X + i; if (over[s] === p.id) F[s * 2 + 1] = o ? Math.max(0, o[w] - p.was[w]) : 0 }
  }
}
