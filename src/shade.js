// The shadows of lamps. Each of the strong ones has a tile on one big sheet of depths: the world as the lamp sees it. Nothing much moves in most of them, so they are drawn when the place stands and then
// gone round again one after the other (things fall down here); the two whose light matters most where you are looking are drawn every frame, with everybody who walks through them.
// And what falls on the ground comes up again: a small picture of the ground, lit by every lamp, tells whatever hangs over it how bright it is down there and what colour.
import * as T from 'three'; import { G, Q, casters, fsMat, LSHG } from './gl.js'; import * as LP from './lamps.js'; import * as WD from './world.js'; import { S } from './state.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), F0 = V();
export class Shade {
  /** unit: how many points a big tile is wide; every: how many frames from one of the quiet ones to the next; live: how many are drawn each frame */
  constructor(pipe, { unit = 1024, every = 2, live = 2 } = {}) {
    Object.assign(this, { pipe, every, live, n: 0, at: 0, hero: [] }); const L = this.L = LP.list.filter(l => l.sh).sort((a, b) => b.sh - a.sh); if (!L.length) return; const big = L.filter(l => l.sh > 1).length, R = Math.ceil(big / 4) + Math.ceil((L.length - big) / 16), W = unit * 4, H = unit * R; let i = 0, j = 0;
    for (const l of L) { const B = l.sh > 1, s = B ? unit : unit / 2, c = B ? [i % 4 * unit, (i >> 2) * unit] : [j % 8 * s, Math.ceil(big / 4) * unit + (j >> 3) * s]; B ? i++ : j++; l.tile = [c[0], c[1], s]; this.eye(l); const n = l.near ?? .35, f = l.r; l.ls = [c[0] / W, c[1] / H, s / W, l.tan, f / (f - n), f * n / (f - n), s, 0] }
    const d = new T.DepthTexture(W, H, T.UnsignedShortType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; this.rt = new T.WebGLRenderTarget(W, H, { depthTexture: d, depthBuffer: true, format: T.RedFormat, type: T.UnsignedByteType, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); G.uLsT.value = d; G.uLsP.value.set(1 / W, 1 / H, W / H, 1); LP.again(); this.tw = WD.twins(); this.ground()
  }
  /** how it looks out: straight down unless it points somewhere, and as wide as its cone */
  eye(l) { const d = V(...l.dir).normalize(), a = l.cos > -1.5 ? Math.min(3.6, Math.tan(Math.min(1.302, Math.acos(Math.max(.05, l.cos))))) : 3.6; l.tan = l.wide || a; const n = l.near ?? .35, c = l.cam = new T.PerspectiveCamera(2 * Math.atan(l.tan) * 180 / Math.PI, 1, n, l.r); c.matrixAutoUpdate = c.matrixWorldAutoUpdate = false; c.updateProjectionMatrix(); const r = Math.abs(d.y) > .995 ? V(1, 0, 0) : V().crossVectors(d, UP).normalize(), q = V().crossVectors(r, d); c.matrixWorld.makeBasis(r, q, d.clone().negate()).setPosition(V(...l.at)); c.matrixWorldInverse.copy(c.matrixWorld).invert(); c.updateMatrixWorld = () => { } }
  /** all: with everybody in it */
  draw(l, all) {
    const p = this.pipe, r = p.r, q = p.quick, [x, y, s] = l.tile, R = this.rt, D = all ? 1 : 0, slow = this.sl ||= []; slow.length = 0; R.viewport.set(x, y, s, s); R.scissor.set(x, y, s, s); R.scissorTest = true; r.setRenderTarget(R); r.state.buffers.depth.setMask(true); r.clear(false, true, false); q.begin(l.cam);
    for (const m of this.list(D)) { const k = q.on && q.known(m, m.userData.depthMat || m.material.userData.depth, 1); if (k) q.add(k, -1); else if (!m.frustumCulled || q.F.intersectsObject(m)) slow.push(m) } q.draw(); if (slow.length) { const near = slow.map(m => m.userData.near); slow.forEach(m => { m.userData.near = undefined }); p.slowly(slow, l.cam, -1); slow.forEach((m, i) => { m.userData.near = near[i] }) }
  }
  /** who is in the picture: what stands; and (1) what moves, too. What is put about in many copies comes in one plain shape each */
  list(dyn) {
    if (this.ln !== this.n) { this.ln = this.n; const a = this.l0 ||= [], b = this.l1 ||= []; a.length = b.length = 0; for (const id of WD.stale()) for (const t of this.tw) if (t.id === id) { for (const m of t.l) { t.list.forEach((M, i) => m.setMatrixAt(i, M)); m.instanceMatrix.needsUpdate = true } } for (const t of this.tw) for (const m of t.l) { a.push(m); b.push(m) }
      for (const m of casters) { const u = m.userData; if (u.near || u.nolamp) continue; if (u.sh !== undefined) { if (!u.sh || u.only) continue } else { let v = true; for (let p = m; p; p = p.parent) if (!p.visible) { v = false; break } if (!v) continue } if (m.isInstancedMesh && !m.count) continue; b.push(m); if (u.moves || m.geometry.isInstancedBufferGeometry || m._wv !== u.wv_) { u.wv_ = m._wv; u.st_ = this.n; continue } if (this.n - (u.st_ ?? -99) < 20) continue; a.push(m) } }
    return dyn ? this.l1 : this.l0;
  }
  /** once a frame */
  tick(cam) {
    if (!this.rt) return; this.n++; const e = cam.matrixWorld.elements, fx = cam.position.x - e[8] * 5, fy = cam.position.y - 1, fz = cam.position.z - e[10] * 5, c = []; for (const l of this.L) { if (l.out || l.k <= 0) continue; const d2 = (l.at[0] - fx) ** 2 + (l.at[1] - fy) ** 2 + (l.at[2] - fz) ** 2, w = d2 / (l.r * l.r); if (w >= 1) continue; c.push([Math.max(...l.c) * l.k * (1 - w * w) ** 2 / (d2 + 4) * (this.hero.includes(l) ? 1.35 : 1), l]) } c.sort((a, b) => b[0] - a[0]); const was = this.hero; this.hero = c.slice(0, this.live).map(q => q[1]);
    for (const l of this.hero) this.draw(l, 1); for (const l of was) if (!this.hero.includes(l)) this.draw(l, 0);   // whoever walked there is gone from it
    if (this.n % this.every === 0) { for (let k = 0; k < this.L.length; k++) { const l = this.L[this.at++ % this.L.length]; if (this.hero.includes(l)) continue; this.draw(l, 0); break } } if (this.n % 15 === 1) this.glow(); this.pipe.r.setRenderTarget(null);
  }
  /** everything at once: when the place has just been put up, or a whole stretch of tape has gone by */
  all() { if (!this.rt) return; this.n += 50; for (const l of this.L) this.draw(l, 0); this.glow(); this.pipe.r.setRenderTarget(null) }
  ground() {
    const b = S.lv.glow || {}, N = 256, L = LP.list; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const l of L) { x0 = Math.min(x0, l.at[0]); x1 = Math.max(x1, l.at[0]); z0 = Math.min(z0, l.at[2]); z1 = Math.max(z1, l.at[2]) } const w = Math.min(360, Math.max(x1 - x0, z1 - z0) + 60), a = b.box || [(x0 + x1 - w) / 2, (z0 + z1 - w) / 2, w]; G.uBnP.value.set(a[0], a[1], 1 / a[2], b.y ?? 0);
    this.gr = new T.WebGLRenderTarget(N, N, { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, generateMipmaps: true, depthBuffer: false }); G.uBnc.value = this.gr.texture; G.uBnT.value = N / a[2];
    this.gm = fsMat(`${LSHG}\nuniform int uN; uniform float alb; float ign(){ return .37; }\n` + 'void main(){ vec3 P=vec3(uBnP.x+vUv.x/uBnP.z,uBnP.w+.05,uBnP.y+vUv.y/uBnP.z), c=vec3(0.); for(int i=1;i<=uN;i++){ vec4 p=texelFetch(uLampD,ivec2(0,i),0), h=texelFetch(uLampD,ivec2(1,i),0), u=texelFetch(uLampD,ivec2(2,i),0), b=texelFetch(uLampD,ivec2(3,i),0); vec3 L=p.xyz-P; float d2=dot(L,L), w=d2/(p.w*p.w); if(w>=1.||L.y<=0.||P.y<b.x||P.y>b.y) continue; L/=sqrt(d2+1e-4); w=1.-w*w; w*=w/(d2+.5)*L.y; if(h.w>-1.5) w*=smoothstep(h.w,mix(h.w,1.,.45),-dot(L,u.xyz)); if(w*max(h.r,h.g)<.0005) continue; vec4 t=texelFetch(uLampD,ivec2(4,i),0); if(t.w>0.) w*=lsh(P,vec3(0.,1.,0.),p.xyz,u.xyz,t,texelFetch(uLampD,ivec2(5,i),0)); c+=h.rgb*w; } vec2 e=min(vUv,1.-vUv); gl_FragColor=vec4(c*alb*smoothstep(0.,.03,min(e.x,e.y)),1.); }', { uN: { value: 0 }, alb: { value: b.k ?? .16 } }, { g: 1, defines: { LSH: 4 } });
  }
  glow() { this.gm.uniforms.uN.value = LP.list.length; this.pipe.pass(this.gm, this.gr) }
}
