// What hangs in the house where mirrors hung. A mirror in here would show a room with nobody in it, and what there was instead was a flat white pane. Now there are paintings in the same frames:
// the way over the dunes, the bridge over the canal, and in Texas the oaks in the evening. All of them are places in this game, painted over (tools/paint.py).
import * as T from 'three'; import { A, pbr, BUMP } from './assets.js'; import { grab } from './util.js';
const FILE = ['dunes', 'canal', 'oaks'], FRAME = 'ornate_mirror_01', Z = .0074, W = .212, Y0 = -.378, Y1 = .148, TOP = .143;
/** the frame without its glass: whatever lies flat in that plane goes */
const empty = g => { const P = g.attributes.position, N = g.attributes.normal, I = g.index.array, l = []; for (let i = 0; i < I.length; i += 3) { const t = [I[i], I[i + 1], I[i + 2]]; if (!t.every(q => Math.abs(P.getZ(q) - Z) < 6e-4 && N.getZ(q) > .98)) l.push(...t) } const o = new T.BufferGeometry(); for (const k in g.attributes) o.setAttribute(k, g.attributes[k]); o.setIndex(l); o.userData = { ...g.userData }; return o };
/** a canvas that fits behind it, round at the top */
const canvas = () => { const P = [0, -.1], I = []; P.push(-W, Y0, W, Y0); for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI; P.push(Math.cos(a) * W, Y1 + Math.sin(a) * TOP) } const n = P.length / 2; for (let i = 1; i < n; i++) I.push(0, i, i === n - 1 ? 1 : i + 1); const g = new T.BufferGeometry(), at = f => { const o = []; for (let i = 0; i < n; i++) o.push(...f(P[i * 2], P[i * 2 + 1])); return new Float32Array(o) }; g.setAttribute('position', new T.BufferAttribute(at((x, y) => [x, y, Z + .0006]), 3)); g.setAttribute('normal', new T.BufferAttribute(at(() => [0, 0, 1]), 3)); g.setAttribute('uv', new T.BufferAttribute(at((x, y) => [(x + W) / (2 * W), (Y1 + TOP - y) / (Y1 + TOP - Y0)]), 2)); g.setIndex(I); return g };
/** k: which of them. Gives back the name under which it can be put up */
export function painting(k) {
  const id = 'painting_' + k, m = A.models[FRAME]; if (A.models[id]) return id; if (!m?.prims?.[0]?.lods?.[0]?.index) return FRAME;
  const t = new T.Texture(); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; grab(`a/h/pt_${FILE[k]}.webp`, r => r.blob()).then(b => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })).then(im => { t.image = im; t.needsUpdate = true }).catch(() => { });
  /* oil: it stands up where the brush lifted, and under the varnish it shines a little */ A.mats['M_' + id] = pbr({ b: t, r: .46, spec: .45, still: 1, fpars: BUMP, surf: '{ float l=dot(s.alb,vec3(.3,.5,.2)), k=1.-smoothstep(1.2,3.5,length(vW-cameraPosition)); s.n=bump(s.n,l*.0011*k); s.rough=mix(s.rough,.62,smoothstep(.5,.1,l)); }' });
  const g = canvas(), P = m.prims[0]; A.models[id] = { ...m, prims: [{ ...P, lods: P.lods.map(empty) }, { mat: 'M_' + id, part: P.part, lods: P.lods.map(() => g) }] }; return id
}
