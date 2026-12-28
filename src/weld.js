// Corners that are alike in everything are kept once and named as often as they are needed, in the smallest numbers that will do; and once the graphics chip has them, not here any more. A town that can be shot to pieces is a million
// triangles, and a phone has no room for each of their corners three times over.
import * as T from 'three'; import { late } from './idle.js'; import { S } from './state.js';
/** nobody here asks for these numbers again. (An index is still asked how wide its numbers are) */
export function once() { if (this.keep_) { this.due_ = true; return } if (this.array) this.array = this.ix_ ? new this.array.constructor(0) : null }
/** somebody still wants to read it (shatter.js cuts it into pieces in an idle moment). When he is done, what has been put off is made up for */
export const hold = (g, on) => { for (const a of [...Object.values(g?.attributes || {}), g?.index]) { if (!a?.isBufferAttribute) continue; a.keep_ = on; if (!on && a.due_) once.call(a) } };
/** The same for a whole geometry that is ready to be drawn and that nobody will change or read any more: what stands where it stands. On a phone its directions are kept in bytes, which is half a degree */
export function forget(g) {
  if (!g.boundingSphere) g.computeBoundingSphere(); const N = g.attributes.normal; if (S.phone && N?.isBufferAttribute && N.itemSize === 3 && N.array instanceof Float32Array) { const a = N.array, n = N.count, o = new Int8Array(n * 4); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) o[i * 4 + k] = Math.max(-127, Math.min(127, Math.round(a[i * 3 + k] * 127))); g.setAttribute('normal', new T.BufferAttribute(o, 4, true)) }
  for (const k in g.attributes) { const a = g.attributes[k]; if (a.isBufferAttribute && !a.isInstancedBufferAttribute && a.usage === T.StaticDrawUsage) a.onUpload(once) } if (g.index) { g.index.ix_ = true; g.index.onUpload(once) } return g
}
/** a picture that was worked out here: once it is over there, this copy goes */
export const sent = t => { t.onUpdate = () => { const { width, height, depth } = t.image; t.source.data = { width, height, depth }; t.onUpdate = null }; return t };
/** directions: a hundredth of a right angle is as fine as anybody sees on a splinter */
export function* dirs(a, n) { const o = new Int8Array(n * 4); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) o[i * 4 + k] = Math.max(-127, Math.min(127, Math.round(a[i * 3 + k] * 127))); if ((i & 4095) === 4095 && late()) yield } return ['normal', 4, o, true] }
/** colours and the like: between nothing and one they take half the room. Whatever goes beyond stays as it is */
export function* tint(k, w, a, n) { let lo = 0, hi = 0; const N = n * w; for (let i = 0; i < N; i++) { const v = a[i]; if (v < lo) lo = v; if (v > hi) hi = v } if (late()) yield; if (w & 1 || lo < 0 || hi > 1.0001) return [k, w, a instanceof Float32Array ? a : Float32Array.from(a), false]; const o = new Uint16Array(N); for (let i = 0; i < N; i++) o[i] = Math.min(65535, a[i] * 65535 + .5); return [k, w, o, true] }
/** n corners, three to a triangle, in columns [name, how many numbers, the numbers, whether they stand for zero to one]. Every column takes a whole number of four bytes for each corner */
export function* weld(n, cols) {
  const C = cols.map(([, w, a]) => { const b = w * a.BYTES_PER_ELEMENT; return { a, w, u: new Uint32Array(a.buffer, a.byteOffset, n * b >> 2), s: b >> 2 } }), L = C.length, cap = 2 ** Math.ceil(Math.log2(n * 1.4 + 16)), tab = new Int32Array(cap), ix = n > 65535 ? new Uint32Array(n) : new Uint16Array(n), rep = new Uint32Array(n), mul = Math.imul; let m = 0;
  for (let i = 0; i < n; i++) {
    let h = 0x9e3779b9 | 0; for (let q = 0; q < L; q++) { const { u, s } = C[q]; for (let j = i * s, e = j + s; j < e; j++) { h = mul(h ^ u[j], 0x5bd1e995); h ^= h >>> 15 } } h = (mul(h, 0x27d4eb2d) ^ h >>> 13) & cap - 1;
    for (; ;) { const t = tab[h]; if (!t) { tab[h] = m + 1; rep[m] = i; ix[i] = m++; break } const r = rep[t - 1]; let same = true; for (let q = 0; q < L && same; q++) { const { u, s } = C[q]; for (let j = i * s, o = r * s, e = j + s; j < e; j++, o++) if (u[j] !== u[o]) { same = false; break } } if (same) { ix[i] = t - 1; break } h = h + 1 & cap - 1 }
    if ((i & 1023) === 1023 && late()) yield
  }
  const g = new T.BufferGeometry(); for (let q = 0; q < L; q++) { const { a, w } = C[q], o = new a.constructor(m * w); for (let i = 0; i < m; i++) { const r = rep[i] * w; for (let k = 0; k < w; k++) o[i * w + k] = a[r + k] } g.setAttribute(cols[q][0], new T.BufferAttribute(o, w, !!cols[q][3])); if (late()) yield }
  g.setIndex(new T.BufferAttribute(m < 65536 && ix instanceof Uint32Array ? Uint16Array.from(ix) : ix, 1)); return forget(g)
}
