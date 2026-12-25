// A tape: one file of tightly packed columns. The first part says what is where; the rest is numbers.
//   i16d: each value as its difference from the one before, starting afresh at every segment.  q16: stretched over the range the column covers.  ms: times in thousandths.
import { grab } from './util.js';
const TY = { u8: Uint8Array, i8: Int8Array, i16: Int16Array, u16: Uint16Array, i8d: Int8Array, i16d: Int16Array, u16d: Uint16Array, q16: Uint16Array, q16d: Uint16Array, q8: Uint8Array, ms: Uint32Array };
export class Writer {
  constructor(meta) { this.meta = { ...meta, cols: {} }; this.b = []; this.o = 0 }
  col(name, ty, v, seg) {
    const n = v.length, A = new TY[ty](n), c = [ty, this.o, n]; if (ty[0] === 'q') { let a = Infinity, b = -Infinity; for (const x of v) { if (x < a) a = x; if (x > b) b = x } if (!n) a = b = 0; const m = ty === 'q8' ? 255 : 65535, s = (b - a) / m || 1; c.push(+a.toPrecision(9), +s.toPrecision(9)); v = v.map(x => Math.round((x - a) / s)) } if (ty === 'ms') { let p = 0; for (let i = 0; i < n; i++) { const t = Math.round(v[i] * 1000), d = t - p; if (d < 0) throw new Error(name + ' time gap ' + d); A[i] = d; p = t } } else if (ty.endsWith('d')) { let i = 0; for (const l of seg) { let p = 0; for (let k = 0; k < l; k++, i++) { A[i] = v[i] - p; p = v[i] } } } else A.set(v);
    // low bytes, then high bytes: slow-moving numbers squeeze better that way
    const by = new Uint8Array(A.buffer), W = A.BYTES_PER_ELEMENT, out = new Uint8Array(by.length); for (let i = 0; i < n; i++) for (let k = 0; k < W; k++) out[k * n + i] = by[i * W + k]; this.b.push(out); this.o += out.length; if (seg && ty.endsWith('d')) c.push(this.seg(seg)); this.meta.cols[name] = c }
  seg(s) { const k = s.join(); this.sg ||= new Map(); if (!this.sg.has(k)) { this.sg.set(k, this.sg.size); (this.meta.segs ||= []).push(s) } return this.sg.get(k) }
  done() { const h = new TextEncoder().encode(JSON.stringify(this.meta)), r = new Uint8Array(4 + h.length + this.o); new DataView(r.buffer).setUint32(0, h.length, true); r.set(h, 4); let o = 4 + h.length; for (const b of this.b) { r.set(b, o); o += b.length } return r }
}
export function read(u8) {
  const n = new DataView(u8.buffer, u8.byteOffset).getUint32(0, true), M = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + n))), at = 4 + n, D = {}; for (const [k, c] of Object.entries(M.cols)) { const [ty, off, l] = c, A = new TY[ty](l), W = A.BYTES_PER_ELEMENT, by = new Uint8Array(A.buffer), s = at + off; for (let i = 0; i < l; i++) for (let q = 0; q < W; q++) by[i * W + q] = u8[s + q * l + i];
    if (ty === 'ms') { const t = new Float32Array(l); let p = 0; for (let i = 0; i < l; i++) { p += A[i]; t[i] = p / 1000 } D[k] = t; continue } if (ty.endsWith('d')) { let i = 0; for (const g of M.segs[c[c.length - 1]]) { let p = 0; for (let j = 0; j < g; j++, i++) { p += A[i]; A[i] = p; p = A[i] } } } if (ty[0] === 'q') { const f = new Float32Array(l), a = c[3], b = c[4]; for (let i = 0; i < l; i++) f[i] = a + A[i] * b; D[k] = f } else D[k] = A } delete M.cols; delete M.segs; M.D = D; return M;
}
/** first index whose time is not before t */
export function lower(a, t, n = a.length) { let lo = 0, hi = n; while (lo < hi) { const m = lo + hi >> 1; if (a[m] < t) lo = m + 1; else hi = m } return lo }
/** the whole tape is read inside grab, so one that is broken in the browser's store is fetched again */
export const fetchTape = url => grab(url, async r => { const b = await r.arrayBuffer(), h = new Uint8Array(b, 0, 2); return read(new Uint8Array(h[0] === 0x1f && h[1] === 0x8b ? await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b)) });
