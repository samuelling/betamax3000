// The woods of the country. Where trees stand, how closely and how high is known for every ten metres (tools/country); each tree in between is made up, always the same one in the same place.
// Near by there is a card for every tree, further off one for every five or so, and beyond that only what the ground makes of their tops (glsl.js). All of them come from one sheet of pictures.
import * as T from 'three'; import { mk, cast, G } from '../gl.js'; import { F, toQ, fromQ, outside, TS } from './map.js'; import * as TR from '../terrain.js'; import { clamp, grab } from '../util.js';
let mat = null, near = null, mid = null, dusk = null, rows = null;
const hash = (a, b, c) => { let h = Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(c, 1274126177) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296 };
/** one ring of them: squares of L metres, n of them across, a place for a tree every g metres */
class Ring {
  constructor(L, n, g, size, r0, r1) {
    Object.assign(this, { L, n, g, size, m: Math.floor(L / g), at: new Array(n * n).fill(null), q: [] }); this.k = this.m * this.m; const N = n * n * this.k, geo = new T.InstancedBufferGeometry(); this.P = new Float32Array(N * 4); this.C = new Uint8Array(N * 4); geo.setAttribute('position', new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); geo.setAttribute('normal', new T.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3)); geo.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2)); geo.setIndex([0, 1, 2, 0, 2, 3]); this.a = new T.InstancedBufferAttribute(this.P, 4); this.c = new T.InstancedBufferAttribute(this.C, 4, true); geo.setAttribute('aP', this.a); geo.setAttribute('aT', this.c); geo.instanceCount = N; geo.setAttribute('aF', new T.InstancedBufferAttribute(new Float32Array([r0[0], r0[1], r1[0], r1[1]]), 4, false, N)); const me = this.me = new T.Mesh(geo, mat); me.frustumCulled = false; me.matrixAutoUpdate = false; me.visible = false; F.scene.add(me)
  }
  /** which squares have to be planted again. (e, s): where he is */
  look(e, s) {
    const { L, n, at, q } = this, i0 = Math.round(e / L) - (n >> 1), j0 = Math.round(s / L) - (n >> 1); q.length = 0; for (let j = j0; j < j0 + n; j++) for (let i = i0; i < i0 + n; i++) { const k = (((j % n) + n) % n) * n + ((i % n) + n) % n, c = at[k], t = F.tiles.get(this.sq(i, j)); if (c && c.i === i && c.j === j && c.t === t) continue; if (!t && c === null) continue; q.push([i, j, k, t, Math.hypot((i + .5) * L - e, (j + .5) * L - s)]) } q.sort((a, b) => b[4] - a[4])
  }
  sq(i, j) { const x = Math.floor(((i + .5) * this.L + F.p.e) / TS), z = Math.floor(((j + .5) * this.L + F.p.s) / TS); return x * 1000 + z }
  plant([i, j, k, t]) {
    const { L, g, m, P, C, size } = this, o = k * this.k; let p = o * 4; this.at[k] = { i, j, t };
    for (let b = 0; b < m; b++) for (let a = 0; a < m; a++, p += 4) {
      P[p + 3] = 0; if (!t) continue; const A = i * m + a, B = j * m + b, h = hash(A, B, L), e = i * L + (a + hash(A, B, 1)) * g, s = j * L + (b + hash(A, B, 2)) * g, u = e + F.p.e - t.i * TS, v = s + F.p.s - t.j * TS; if (u < 0 || v < 0 || u >= TS || v >= TS) continue; const c = t.K[(v / 16 | 0) * 256 + (u / 16 | 0)] / 15; if (h > c * 1.08) continue; const [x, z] = fromQ(e, s); if (!outside(x, z)) continue;
      const f = (v / 32 | 0) * 128 + (u / 32 | 0), H = clamp(t.Fh[f] / 4, 5, 26) * (.72 + .5 * hash(A, B, 3)), pine = t.Q[f] / 15, r = hash(A, B, 4), y = TR.height(x, z); if (y < .9) continue; const D = ((v / F.c | 0) * F.tn + (u / F.c | 0)) * 4; let id, R = 1, G_ = 1, Bl = 1, dye = 0;
      if (r < .20 + pine * .78) { id = H > 14 ? (r < .3 ? 4 : r < .55 ? 2 : 3) : Math.floor(hash(A, B, 5) * 4); const w = .82 + .36 * hash(A, B, 6); R = w; G_ = w; Bl = w * .96 } else { id = 6 + Math.floor(hash(A, B, 5) * 3.99); dye = 1; const w = hash(A, B, 6), l = .74 + .5 * hash(A, B, 7), px = t.px, q = Math.max(px[D], px[D + 1], 1), rd = px[D] / q, gd = px[D + 1] / q; /* leaves in the last week of October: russet, bronze, a few that have not turned; and it follows what the camera saw from above */ const pa = w < .44 ? [.205, .108, .050] : w < .70 ? [.165, .112, .052] : w < .82 ? [.275, .180, .055] : w < .95 ? [.105, .108, .042] : [.27, .078, .038]; R = pa[0] * l * (.72 + .5 * rd); G_ = pa[1] * l * (.72 + .5 * gd); Bl = pa[2] * l }
      P[p] = x; P[p + 1] = y - .15; P[p + 2] = z; P[p + 3] = H / rows[id][2] * size; const q_ = dye ? 508 : 127; C[p] = clamp(R * q_, 0, 255); C[p + 1] = clamp(G_ * q_, 0, 255); C[p + 2] = clamp(Bl * q_, 0, 255); C[p + 3] = id * 16 + dye * 8
    } this.a.addUpdateRange(o * 4, this.k * 4); this.a.needsUpdate = true; this.c.addUpdateRange(o * 4, this.k * 4); this.c.needsUpdate = true
  }
  tick(e, s, ms) { if (!this.q.length) this.look(e, s); const t = performance.now(); while (this.q.length && performance.now() - t < ms) this.plant(this.q.pop()) }
}
const img = async u => { const im = await createImageBitmap(await grab(u, r => r.blob()), { premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: 'flipY', ...(F.phone ? { resizeWidth: 768, resizeHeight: 1248, resizeQuality: 'high' } : {}) }), t = new T.Texture(im); t.flipY = false; t.colorSpace = T.NoColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 4; t.premultiplyAlpha = false; t.needsUpdate = true; return t };
export async function open() {
  const [r, a, b] = await Promise.all([grab('a/c/trees.json', q => q.json()), img('a/c/trees.webp'), img('a/c/trees_n.webp')]); rows = r; const n = r.length;
  mat = mk({ a2c: true, defines: { LEAFY: 1 }, uniforms: { tI: { value: a }, tJ: { value: b }, uRow: { value: r.map(q => new T.Vector4(...q)) }, uTr: { value: new T.Vector4(0, 0, 0, 0) } }, vpars: `attribute vec4 aP,aT,aF; uniform vec4 uRow[${n}]; varying vec4 vA,vB; varying vec4 vT; varying vec4 vC;`, world: `
 vec3 o_=aP.xyz; vec2 d_=uCam.xz-o_.xz; float D=length(d_); float up_=uCam.y-o_.y,Dh=D;
#ifdef DEPTH
 d_=uSunDir.xz; Dh=length(d_); up_=uSunDir.y;
#endif
 float kd=floor(aT.a*255./16.+.02),dy=step(.4,fract(aT.a*255./16.+.02)),sc=aP.w*smoothstep(aF.x,aF.y,D)*(1.-smoothstep(aF.z,aF.w,D)),hs=hash12(floor(o_.xz*3.7+.5)),th=hs*6.2831853; vec4 R=uRow[int(kd)];
 float ca=atan(d_.x,d_.y),f=mod((ca-th)/6.2831853*8.+16.,8.),i0=floor(f),i1=mod(i0+1.,8.); vec3 rt=vec3(cos(ca),0.,-sin(ca)),fw=vec3(sin(ca),0.,cos(ca)); float mh=R.z*.62*sc,el=
#ifdef DEPTH
 atan(up_,max(Dh,.05))
#else
 atan(up_-mh,max(D,.5))
#endif
 ,ti=clamp(el,0.,1.45)*.86,cu=smoothstep(.45,.95,el); vec3 up=vec3(0.,cos(ti),0.)-fw*sin(ti); float vy=max(position.y,cu*R.w); vec2 wb=uWind*(sin(uTime*1.3+o_.x*.21+o_.z*.17)*.5+.5)*.05*position.y*sc;
 w=vec4(o_+rt*position.x*R.x*sc+vec3(0.,mh,0.)+up*(mix(R.y,R.z,vy)*sc-mh)+vec3(wb.x,0.,wb.y),1.); if(aP.w<=0.||sc<.02) w=vec4(o_,1.); wn=normalize(fw*cos(ti)+vec3(0.,sin(ti),0.)); vC=vec4(normalize(rt*position.x*.95+fw*.42+vec3(0.,(vy-.52)*1.5,0.)),smoothstep(95.,150.,D)); float u=clamp(uv.x,.004,.996),v=(${n}.-1.-kd+mix(.004,.996,vy))/${n}.; vA=vec4((i0+u)/8.,v,(i1+u)/8.,vy); vB=vec4(smoothstep(.25,.75,fract(f)),sin(th),cos(th),hs); vT=vec4(aT.rgb*(dy>.5?.502:2.008),dy);`,
    fpars: 'uniform sampler2D tI,tJ; varying vec4 vA,vB; varying vec4 vT; varying vec4 vC; vec4 imp(sampler2D t){ return mix(texture2D(t,vA.xy),texture2D(t,vA.zy),vB.x); }', alpha: '.5+(imp(tI).a-.34)*1.5', cover: ['.8', 'imp(tI).a*1.32'], surf: 'vec4 a=imp(tI),b=imp(tJ); float c=max(a.a,.04); vec3 al=a.rgb/c,n=clamp(b.rgb/c,0.,1.)*2.-1.; al*=al; float lu=dot(al,vec3(.30,.59,.11)); al=mix(al*vT.rgb,vT.rgb*lu*8.2,vT.a*smoothstep(.10,.26,vA.w)); s.alb=al*mix(.26,1.08,smoothstep(.10,.80,vA.w+(vnoise(vW.xz*.31)-.5)*.3)); s.n=normalize(vec3(n.x*vB.z+n.z*vB.y,n.y,-n.x*vB.y+n.z*vB.z)); s.ao=clamp(b.a/c,.2,1.); s.trans=.42; s.rough=.72; s.spec=.22; { float l_=dot(normalize(vC.xyz),uSunDir); s.alb*=mix(1.,mix(.34,1.,smoothstep(-.55,.62,l_+(vnoise(vW.xz*.9+vW.y)-.5)*.5)),mix(.45,1.,vC.w)); s.ao*=mix(.62,1.,smoothstep(.12,.7,vA.w)); }' });
  const R0 = F.phone ? 360 : 640, R1 = F.phone ? 1300 : 2560; near = new Ring(128, F.phone ? 7 : 13, 5.5, 1, [-2, -1], [R0 * .88, R0]); mid = new Ring(512, F.phone ? 7 : 12, F.phone ? 16 : 12.2, 1.55, [R0 * .86, R0 * .99], [R1 * .88, R1]); if (!F.phone) { /* what throws the shadows: the trees right round him once more, turned to the sun */ dusk = new Ring(128, 5, 5.5, 1, [-2, -1], [170, 185]); dusk.me.userData.sh = false; cast(dusk.me, 3) } F.woods = true
}
export function tick(e, s, low = true) { if (!near) return; near.me.visible = mid.me.visible = F.on; if (dusk) dusk.me.userData.sh = F.on && low; if (!F.on) return; near.tick(e, s, F.phone ? 1.2 : 2); mid.tick(e, s, F.phone ? .8 : 1.5); if (dusk && low) dusk.tick(e, s, .8) }
/** the trunks within r of a spot: f(x, y, z, how thick) */
export function around(x, z, r, f) { if (!near) return; const [e, s] = toQ(x, z), { L, n, k, P } = near; for (let j = Math.floor((s - r) / L); j <= Math.floor((s + r) / L); j++) for (let i = Math.floor((e - r) / L); i <= Math.floor((e + r) / L); i++) { const q = (((j % n) + n) % n) * n + ((i % n) + n) % n, c = near.at[q]; if (!c || c.i !== i || c.j !== j) continue; for (let p = q * k * 4, m = p + k * 4; p < m; p += 4) if (P[p + 3] > 0 && Math.abs(P[p] - x) < r && Math.abs(P[p + 2] - z) < r) f(P[p], P[p + 1], P[p + 2], P[p + 3] * .17, p) } } void G;
