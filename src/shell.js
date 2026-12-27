// A big building whose light was worked out beforehand (tools/bake.mjs): fetches its walls, the sheet of light that lies on them and the light in the air, and hands them to the renderer. Eight kinds of light, each of which can be turned up and down at any moment.
import * as T from 'three'; import { G, cast, uncast } from './gl.js'; import { A, bitmap, get, pixels } from './assets.js';
const unzip = async b => { const h = new Uint8Array(b, 0, 2); return h[0] === 31 && h[1] === 139 ? await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b };
export class Shell {
  /** id: which building. tint: what each kind of light looks like, [r, g, b] */
  static async fetch(id, tint) {
    const small = A.small, [b, air] = await Promise.all([get(`m/${id}.bin`, 'buf').then(unzip), get(`m/lv_${id}.bin`, 'buf').then(unzip)]), s = new Shell(), n = new DataView(b).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); Object.assign(s, { id, h, b, o: 4 + n, tint, k: new Float32Array(8), range: h.range });
    const w = small ? h.W / 2 : h.W, H = small ? h.H / 2 : h.H, px = new Uint8Array(w * H * 8); let i = 0; await Promise.all([0, 1, 2].map(async () => { while (i < 8) { const g = i++, im = await bitmap(`x/lm${small ? 's' : ''}_${id}_${g}.webp`), d = pixels(im), o = (g >> 2) * w * H * 4 + (g & 3); im.close(); for (let k = 0, q = o; k < w * H; k++, q += 4) px[q] = d[k * 4] } }));
    const t = new T.DataArrayTexture(px, w, H, 2); t.format = T.RGBAFormat; t.minFilter = t.magFilter = T.LinearFilter; t.wrapS = t.wrapT = T.ClampToEdgeWrapping; t.generateMipmaps = false; t.unpackAlignment = 1; t.colorSpace = T.NoColorSpace; t.onUpdate = () => { t.image.data = null; t.onUpdate = null }; t.needsUpdate = true; G.uLm.value = t;
    const [X, Y, Z] = h.air.n, a = new Uint8Array(air), v = new T.Data3DTexture(a, X, Y, Z * 12); v.format = T.RGBAFormat; v.minFilter = v.magFilter = T.LinearFilter; v.wrapS = v.wrapT = v.wrapR = T.ClampToEdgeWrapping; v.unpackAlignment = 1; v.needsUpdate = true; G.uGI.value = v; s.air = a; G.uGIl.value.set(...h.air.lo); G.uGIs.value.set(...h.air.st); G.uGIn.value.set(X, Y, Z); G.uGIo.value.set(0, 0, 0, 3); G.uLdk.value = 0; return s;
  }
  /** how bright each kind is now. k: a number for each */
  light(k) { for (let g = 0; g < 8; g++) { this.k[g] = k[g]; const r = this.range[g] * k[g], c = this.tint[g]; G.uLc.value[g].set(c[0] * r, c[1] * r, c[2] * r) } }
  /** how much light there is at a place, by the same numbers the picture is lit with */
  at(x, y, z) { const { lo, st, n } = this.h.air, i = Math.round((x - lo[0]) / st[0]), j = Math.round((y - lo[1]) / st[1]), k = Math.round((z - lo[2]) / st[2]); if (i < 0 || j < 0 || k < 0 || i >= n[0] || j >= n[1] || k >= n[2]) return -1; let s = 0; const a = this.air, C = G.uLc.value; for (let f = 0; f < 6; f++) for (let t = 0; t < 2; t++) { const q = (((f * 2 + t) * n[2] + k) * n[1] + j) * n[0] + i; for (let g = 0; g < 4; g++) { const v = a[q * 4 + g] / 255, c = C[t * 4 + g]; s += v * v * (c.x * .3 + c.y * .55 + c.z * .15) } } return s / 6 }
  /** how much sky there is out in the open */
  open(x, y, z) { const { lo, st, n } = this.h.air, i = Math.round((x - lo[0]) / st[0]), j = Math.round((y - lo[1]) / st[1]), k = Math.round((z - lo[2]) / st[2]), v = this.air[(((4 * n[2] + k) * n[1] + j) * n[0] + i) * 4 + 2] / 255; return v * v }
  /** the walls. mats: a surface for each name in the plan (those without one are not drawn) */
  raise(scene, mats, casc = 2) {
    const g = new T.Group(), F = (C, p, n) => new C(this.b, this.o + p, n); this.g = g; for (const p of this.h.parts) { const m = mats[p.m]; if (!m) { if (m === undefined) console.warn('no surface for', p.m); continue } const e = new T.BufferGeometry(); e.setAttribute('position', new T.BufferAttribute(F(Float32Array, p.pos, p.n * 3), 3)); e.setAttribute('normal', new T.BufferAttribute(F(Int8Array, p.nor, p.n * 4), 4, true)); e.setAttribute('aL', new T.BufferAttribute(F(Uint16Array, p.uv, p.n * 2), 2, true)); e.setAttribute('aC', new T.BufferAttribute(F(Uint8Array, p.col, p.n * 4), 4, true)); e.setIndex(new T.BufferAttribute(F(Uint32Array, p.ix, p.i), 1)); e.computeBoundingBox(); e.computeBoundingSphere(); const q = new T.Mesh(e, m); q.name = p.m; q.frustumCulled = false; if (__DEV__) q._by = 'shell ' + p.m; g.add(q); if (!m.userData.nocast) cast(q, casc) } scene.add(g); return g;
  }
}
void uncast;
