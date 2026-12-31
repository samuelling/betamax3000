// What is left standing where a tree has been shot off or blown over: a stump, torn open on top. It is there for as long as the tree lies on the ground, and goes when the tape takes the tree back up.
import * as T from 'three'; import { S } from './state.js'; import { cast } from './gl.js'; import { A, pbr, prims } from './assets.js'; import { rng, clamp, lerp, TAU } from './util.js';
const N = 90, NIL = new T.Matrix4().makeScale(1e-4, 1e-4, 1e-4), m1 = new T.Matrix4(); let Q = null, L = [], n = 0;
/** how thick the trunk of a kind of tree is (y metres up, in its own metres) and where its middle is there. Measured from the wood itself, once, while its numbers are still here */
const G = new Map(), STEP = .35;
export function measure(id) {
  if (G.has(id)) return G.get(id); const a = A.models[id], g = a && prims(id, 0)[0].geo.getAttribute('position'), out = []; G.set(id, out); if (!g?.array?.length && !g?.data?.array?.length) return out;
  const H = a.bb[4], m = Math.ceil(H * .8 / STEP), B = Array.from({ length: m }, () => []); for (let i = 0; i < g.count; i++) { const k = Math.round(g.getY(i) / STEP); if (k >= 0 && k < m) B[k].push(g.getX(i), g.getZ(i)) }
  let cx = 0, cz = 0, r = .34; for (let k = 0; k < m; k++) { const b = B[k], d = []; for (let i = 0; i < b.length; i += 2) { const q = Math.hypot(b[i] - cx, b[i + 1] - cz); if (q < r * 1.7 + .05) d.push([q, b[i], b[i + 1]]) } if (d.length > 5) { const x = d.reduce((s, q) => s + q[1], 0) / d.length, z = d.reduce((s, q) => s + q[2], 0) / d.length, l = d.map(q => Math.hypot(q[1] - x, q[2] - z)).sort((u, v) => u - v); cx = x; cz = z; r = Math.min(r * 1.05, Math.max(.03, l[l.length >> 1])) } out.push([r, cx, cz]) } return out
}
export function girth(id, y) { const l = measure(id); if (!l.length) return [.16, 0, 0]; const f = clamp(y / STEP, 0, l.length - 1.001), i = f | 0, u = f - i, a = l[i], b = l[Math.min(l.length - 1, i + 1)]; return [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)] }
/** a piece of trunk as thick as 1 and as high as 1: wider where it goes into the ground, and on top the long splinters of a tree that did not want to break */
function body() {
  const r = rng(77), P = [], C = [], I = [], K = 20, ring = (y, R, w, up) => { const o = P.length / 3; for (let k = 0; k < K; k++) { const a = k / K * TAU, f = 1 + .07 * Math.sin(a * 3 + 1) + .05 * Math.sin(a * 5 + 2) + (y < .3 ? (.3 - y) * .5 * Math.max(0, Math.sin(a * 5 + .7)) : 0); P.push(Math.cos(a) * R * f, y + (up ? up[k] : 0), Math.sin(a) * R * f); C.push(w) } return o }, join = (a, b) => { for (let k = 0; k < K; k++) { const l = (k + 1) % K; I.push(a + k, b + k, a + l, a + l, b + k, b + l) } };
  const long = Array.from({ length: K }, (_, k) => (k % 2 ? r.r(-.02, .06) : r.r(.05, .16)) + .20 * Math.max(0, Math.cos(k / K * TAU - .6)) ** 3), a = ring(-.35, 1.75, 0), b = ring(0, 1.42, 0), c = ring(.16, 1.14, 0), d = ring(.5, 1.02, 0), e = ring(.86, .98, 0, long.map(v => v * .5)), f = ring(.92, .96, 0, long); join(a, b); join(b, c); join(c, d); join(d, e); join(e, f);
  /* the wood inside: another colour, and never flat */ const g = ring(.92, .95, 1, long), h = ring(.86, .72, 1, Array.from({ length: K }, () => r.r(-.10, .20))), i = ring(.84, .40, 1, Array.from({ length: K }, () => r.r(-.14, .12))); join(g, h); join(h, i); const o = P.length / 3; P.push(.04, .80, .02); C.push(1); for (let k = 0; k < K; k++) I.push(i + k, o, i + (k + 1) % K);
  const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(P, 3)); q.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(C.length * 2).map((_, j) => j % 2 ? 0 : C[j >> 1]), 2)); q.setIndex(I); q.computeVertexNormals(); return q
}
export function init(scene) {
  if (Q) return; for (const id of Object.keys(A.models)) if (/^(pine|wp|maple|cedar|bare|elm|roak|mlate|oak)_/.test(id)) measure(id);
  const g = body(), a = new T.InstancedBufferAttribute(new Float32Array(N * 4), 4); g.setAttribute('aT', a); g.boundingSphere = new T.Sphere(new T.Vector3(), 1e9);
  const m = pbr({ r: .93, spec: .25, vpars: 'attribute vec4 aT; varying vec4 vT;', vmod: 'vT=aT;', fpars: 'varying vec4 vT;', surf: '{ float a=atan(vO.z,vO.x), y=vO.y*vT.w, k=smoothstep(.55,.75,vUv.x); vec3 q=vec3(vO.x*vT.w*3.,y,vO.z*vT.w*3.); float f=fb3(vec3(q.xz*2.4,y*1.6)), pl=n3(vec3(cos(a)*5.,y*3.4,sin(a)*5.)), cr=smoothstep(.34,.52,n3(vec3(cos(a)*8.,y*2.6+pl*1.2,sin(a)*8.))); vec3 bark=vT.rgb*.62*(.55+.70*f)*(.72+.45*pl)*mix(.42,1.,cr); float gr=n3(vec3(q.x*16.,y*1.4,q.z*16.)); vec3 raw=mix(vec3(.36,.215,.10),vec3(.60,.42,.235),gr)*(.55+.7*f); s.alb=mix(bark,raw,k); s.n=normalize(N+(vec3(n3(vec3(cos(a)*11.,y*7.,sin(a)*11.)),n3(vec3(cos(a)*11.,y*7.+9.,sin(a)*11.)),n3(vec3(cos(a)*11.,y*7.+19.,sin(a)*11.)))-.5)*mix(.8,.55,k)); }' });
  const q = new T.InstancedMesh(g, m, N); q.frustumCulled = false; q.count = 0; q.visible = false; scene.add(q); cast(q, 1); Q = { q, a }; L = []; n = 0
}
export const clear = () => { Q = null; L = []; n = 0; G.clear() };
const BARK = [[/^(wp|pine)_/, [.20, .145, .10]], [/^cedar_/, [.24, .17, .12]], [/^roak_/, [.15, .135, .12]], [/^elm_/, [.20, .18, .155]], [/./, [.21, .19, .165]]];
/** the stump of this one, cut metres high. -> on(true) shows it, on(false) takes it away */
export function put(id, M, cut) {
  if (!Q) return null; const e = M.elements, s = Math.hypot(e[0], e[1], e[2]), [r, x, z] = girth(id, Math.min(1.4, cut / s)), i = n++ % N, w = r * s * 1.03, c = BARK.find(k => k[0].test(id))[1], p = new T.Vector3(x, 0, z).applyMatrix4(M), o = { i, on: false }; if (L[i]) L[i].off = true; L[i] = o;
  o.m = new T.Matrix4().compose(new T.Vector3(p.x, e[13], p.z), new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), (e[12] * 3.7 + e[14] * 1.9) % TAU), new T.Vector3(w, cut, w)); o.r = w; Q.a.setXYZW(i, c[0], c[1], c[2], Math.max(.25, cut)); Q.a.needsUpdate = true;
  o.show = v => { if (o.off || v === o.on) return; o.on = v; Q.q.setMatrixAt(i, v ? o.m : NIL); Q.q.instanceMatrix.needsUpdate = true; Q.q.count = Math.min(N, n); Q.q.visible = L.some(k => k.on) }; for (let k = Q.q.count; k < Math.min(N, n); k++) Q.q.setMatrixAt(k, NIL); return o
} void m1; void S;
