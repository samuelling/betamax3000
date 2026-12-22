// Loads the packed models, textures and sky, and turns material definitions into materials.
import * as T from 'three'; import { MeshoptDecoder } from 'meshoptimizer'; import { G, mk } from './gl.js';
export const A = { tex: {}, models: {}, mats: {}, rig: null, sky: null, small: false }; let onP = () => { };
const BASE = 'a/'; let done = 0, total = 0;
async function get(url, kind) { const r = await fetch(BASE + url); if (!r.ok) throw new Error(url + ' ' + r.status); return kind === 'json' ? r.json() : r.blob() }
let small_ = null; const MIME = { jpg: 'image/jpeg', webp: 'image/webp', png: 'image/png' };
export async function bitmap(url, max) { const s = (await small_)[url], b = s ? new Blob([Uint8Array.from(atob(s), c => c.charCodeAt(0))], { type: MIME[url.split('.').pop()] }) : await get('t/' + url), o = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }; let im = await createImageBitmap(b, o); if (max && Math.max(im.width, im.height) > max) { const k = max / Math.max(im.width, im.height), q = await createImageBitmap(im, { ...o, resizeWidth: Math.round(im.width * k), resizeHeight: Math.round(im.height * k), resizeQuality: 'medium' }); im.close(); im = q } done++; onP(done / total); return im }
export function texOf(im, srgb, o = {}) { const t = new T.Texture(im); t.flipY = false; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 8; t.generateMipmaps = true; t.premultiplyAlpha = false; Object.assign(t, o); t.needsUpdate = true; return t }
const pixels = im => { const c = new OffscreenCanvas(im.width, im.height), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); return x.getImageData(0, 0, im.width, im.height).data };
const tick = () => new Promise(r => setTimeout(r));
export const FX = ['fireball', 'burst', 'dirt', 'splash', 'puff', 'flame', 'plume'];
export async function load(progress, small) {
  onP = progress; A.small = small; small_ = get('tex.json', 'json').catch(() => ({})); const [pack, list, sky] = await Promise.all([get('models.json', 'json'), get('textures.json', 'json'), get('sky.json', 'json')]); await MeshoptDecoder.ready;
  const bin = Uint8Array.from(atob(pack.bin), c => c.charCodeAt(0)); pack.bin = null; A.sky = sky; A.defs = pack.mats;
  const special = new Set(['ground_a', 'ground_n', 'ground_h']), names = Object.entries(list).filter(([k]) => !special.has(k)); total = names.length + 5 + FX.length * 2; const q = [...names];
  const work = async () => { while (q.length) { const [k, f] = q.shift(), im = await bitmap(f, small ? (/^tr_|^glove|^sleeve|^at4|^plants/.test(k) ? 1024 : 512) : 0); A.tex[k] = texOf(im, /_b$|^tr_(cape|texas)/.test(k)) } };
  const fxp = Promise.all(FX.flatMap(n => ['l', 'a'].map(async s => { A.tex['fx_' + n + '_' + s] = await bitmap(`fx_${n}_${s}.jpg`, small ? 768 : 0) }))); const gp = Promise.all(['ground_a', 'ground_n', 'ground_h'].map(k => bitmap(list[k] || k + '.jpg', small ? 2560 : 0))), sp = bitmap('sky.jpg', small ? 4096 : 0), ep = bitmap('env.png');
  await Promise.all(Array.from({ length: 8 }, work)); await fxp; const [ga, gn, gh] = await gp;
  { const S = ga.width, L = ga.height / S, a = pixels(ga), n = pixels(gn), h = pixels(gh), a4 = new Uint8Array(a.length), n4 = new Uint8Array(n.length); for (let i = 0; i < a.length; i += 4) { a4[i] = a[i]; a4[i + 1] = a[i + 1]; a4[i + 2] = a[i + 2]; a4[i + 3] = h[i]; n4[i] = n[i]; n4[i + 1] = n[i + 1]; n4[i + 2] = n[i + 2]; n4[i + 3] = h[i + 1] } const mkA = (d, srgb) => { const t = new T.DataArrayTexture(d, S, S, L); t.format = T.RGBAFormat; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t }; A.tex.groundA = mkA(a4, true); A.tex.groundN = mkA(n4, false); [ga, gn, gh].forEach(b => b.close()) } await tick();
  G.uSky.value = texOf(await sp, false, { wrapT: T.ClampToEdgeWrapping, anisotropy: 4 }); G.uSkyP.value.set(sky.sky.range, sky.sky.sunU, sky.sky.vmax, sky.sunAz / 360); G.uEnv.value = texOf(await ep, false, { minFilter: T.LinearFilter, generateMipmaps: false, wrapT: T.ClampToEdgeWrapping, anisotropy: 1 }); G.uEnvR.value = sky.env; sky.sh.forEach((c, i) => G.uSH.value[i].set(...c));
  const az = sky.sunAz * Math.PI / 180, el = 9.5 * Math.PI / 180; G.uSunDir.value.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)).normalize();
  // geometry
  let n = 0; for (const [id, m] of Object.entries(pack.models)) { const cache = new Map(); m.prims.forEach(p => { p.lods = p.lods.map(l => { const k = l.v[0]; let g = cache.get(k); if (!g) cache.set(k, g = decode(bin, l)); return g }) }); A.models[id] = m; if (++n % 12 === 0) await tick() }
  const rg = pack.rig; for (const c of Object.values(rg.clips)) { c.q = new Int16Array(bin.buffer.slice(c.q[0], c.q[0] + c.q[1])); c.r = new Float32Array(bin.buffer.slice(c.r[0], c.r[0] + c.r[1])) } A.rig = rg; A.hand = pack.hand; materials(); onP(1);
}
function decode(bin, l) {
  const V = new Uint8Array(l.n * l.st), I = new Uint32Array(l.i); MeshoptDecoder.decodeVertexBuffer(V, l.n, l.st, bin.subarray(l.v[0], l.v[0] + l.v[1])); MeshoptDecoder.decodeIndexBuffer(new Uint8Array(I.buffer), l.i, 4, bin.subarray(l.x[0], l.x[0] + l.x[1]));
  const dv = new DataView(V.buffer), P = new Float32Array(l.n * 3), N = new Float32Array(l.n * 3), U = new Float32Array(l.n * 2), g = new T.BufferGeometry(), two = l.f & 1, sk = l.f & 2, U2 = two ? new Float32Array(l.n * 2) : null, J = sk ? new Uint8Array(l.n * 4) : null, W = sk ? new Uint8Array(l.n * 4) : null;
  for (let i = 0; i < l.n; i++) { const o = i * l.st; for (let k = 0; k < 3; k++) { P[i * 3 + k] = l.p[k] + dv.getUint16(o + k * 2, true) / 65535 * (l.p[k + 3] - l.p[k]); N[i * 3 + k] = dv.getInt8(o + 8 + k) / 127 } U[i * 2] = l.u[0] + dv.getUint16(o + 12, true) / 65535 * (l.u[2] - l.u[0]); U[i * 2 + 1] = l.u[1] + dv.getUint16(o + 14, true) / 65535 * (l.u[3] - l.u[1]); let e = 16; if (two) { const a = dv.getUint16(o + e, true); U2[i * 2] = a === 65535 ? -1 : a / 65000; U2[i * 2 + 1] = dv.getUint16(o + e + 2, true) / 65000; e += 4 } if (sk) { J.set(V.subarray(o + e, o + e + 4), i * 4); W.set(V.subarray(o + e + 4, o + e + 8), i * 4) } }
  g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3)); g.setAttribute('uv', new T.BufferAttribute(U, 2)); if (two) g.setAttribute('uv2', new T.BufferAttribute(U2, 2)); if (sk) { g.setAttribute('aJ', new T.BufferAttribute(J, 4)); g.setAttribute('aW', new T.BufferAttribute(W, 4, true)) } g.setIndex(new T.BufferAttribute(l.n < 65536 ? new Uint16Array(I) : I, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
const c3 = (...a) => ({ value: new T.Vector3(...a) });
/* textured surface: base colour, normal.xy + roughness, plus broken-up tone and, for things that sit outdoors, sand blown onto upward faces */
export function pbr(o = {}) {
  const u = { cT: c3(...(o.c || [1, 1, 1])), uvs: { value: o.uvs || 1 }, rk: { value: o.r ?? 1 }, mk_: { value: o.m ?? 0 }, nk: { value: o.nk ?? 1 }, sandy: { value: o.sandy ?? 0 }, spc: { value: o.spec ?? .5 }, em: c3(...(o.e || [0, 0, 0])), burn: o.burn || { value: 0 } }; if (o.b) u.tB = { value: o.b }; if (o.n) u.tN = { value: o.n };
  return mk({
    uniforms: u, side: o.side, vpars: 'varying vec3 vO;' + (o.vpars || ''), vmod: 'vO=p;' + (o.vmod || ''), alpha: o.alpha ? 'texture2D(tB,vUv*uvs).a+' + (.5 - o.alpha).toFixed(3) : null, defines: { ...(o.b ? { HB: 1 } : {}), ...(o.n ? { HN: 1 } : {}) },
    fpars: 'varying vec3 vO; uniform vec3 cT,em; uniform float uvs,rk,mk_,nk,sandy,spc,burn;\n#ifdef HB\nuniform sampler2D tB;\n#endif\n#ifdef HN\nuniform sampler2D tN;\n#endif\n' + (o.fpars || ''),
    surf: `s.alb=cT; s.rough=rk; s.metal=mk_; s.spec=spc; vec2 uv=vUv*uvs;
#ifdef HB
 s.alb*=texture2D(tB,uv).rgb;
#endif
#ifdef HN
 vec3 nr=texture2D(tN,uv).rgb; s.rough=clamp(nr.b*rk,.05,1.); s.n=nrmap(nr.rg,N,vW,uv,nk);
#endif
 float md=${o.still ? '.5' : 'fb3(vW*.9)*.7+fb3(vW*4.1)*.3'}; s.alb*=.80+.42*md; ${o.surf || ''}
 if(sandy>0.){ float k=sandy*smoothstep(.42,.95,s.n.y+md*.5-.18)*smoothstep(.40,.58,md*.72+fb3(vW*11.)*.28); s.alb=mix(s.alb,vec3(.37,.305,.225)*(.8+.4*n3(vW*60.)),k); s.rough=mix(s.rough,.95,k); s.metal*=1.-k; }
 if(burn>0.){ float k=burn*smoothstep(-.25,.35,burn*1.1-.6+fb3(vO*1.7)*.9); s.alb=mix(s.alb,vec3(.018,.015,.014)+vec3(.05,.022,.012)*smoothstep(.5,.7,fb3(vO*3.+9.)),k); s.rough=mix(s.rough,.92,k); s.metal*=1.-k; s.spec*=1.-k*.6; }
 s.em+=em;`});
}
export function craft(paint, rough, metal, salt, rust, grit) {
  return mk({ uniforms: { paint: c3(...paint), k1: { value: new T.Vector4(rough, metal, salt, rust) }, grit: { value: grit }, aoT: { value: A.tex.lcac_ao }, burn: A.lcacBurn }, vpars: 'attribute vec2 uv2; varying vec3 vO,vON; varying vec2 vU2;', vmod: 'vO=p; vON=n; vU2=uv2;', side: T.DoubleSide, fpars: 'varying vec3 vO,vON; varying vec2 vU2; uniform vec3 paint; uniform vec4 k1; uniform float grit,burn; uniform sampler2D aoT;',
    surf: `float ao=vU2.x<0.?1.:texture2D(aoT,vU2).r; float wall=1.-abs(vON.y); float big=fb3(vO*.45),mid=fb3(vO*2.1+11.),fine=fb3(vO*13.),run=fb3(vec3(vO.x*5.,vO.y*.35,vO.z*5.)); vec3 c=paint*(.84+.30*big)*(.93+.14*fine); c*=mix(1.,.74,smoothstep(.5,.75,run)*wall);
 float sl=k1.z*smoothstep(.52,.80,mid*.6+big*.4+.20*smoothstep(4.2,1.2,vO.y)); c=mix(c,vec3(.62,.61,.57),sl*.42); float r=k1.w*smoothstep(.62,.74,mid)*smoothstep(.85,.45,ao)+k1.w*.6*smoothstep(.70,.80,run)*wall*smoothstep(.55,.7,mid); c=mix(c,vec3(.17,.075,.035)*(.7+fine),clamp(r,0.,.85)); c*=mix(1.,.72+.56*fine,grit); c*=mix(.42,1.,ao); s.alb=c; s.ao=ao; s.rough=clamp(k1.x+.3*sl+.35*r+(fine-.5)*.18,.05,1.); s.metal=k1.y*(1.-r); s.spec=.4;
 if(burn>0.){ float k=burn*smoothstep(-.25,.35,burn*1.1-.6+fb3(vO*.7)*.9); s.alb=mix(s.alb,vec3(.018,.015,.014),k); s.rough=mix(s.rough,.92,k); }` });
}
function materials() {
  const t = A.tex, M = A.mats, tile = (id, o) => pbr({ b: t[`tile_${id}_b`], n: t[`tile_${id}_n`], ...o }); A.lcacBurn = { value: 0 };
  M.M_hessian = tile('hessian_230', { c: [.60, .52, .39], uvs: 1.6, nk: 1.3, sandy: .8 }); M.M_container = tile('green_metal_rust', { c: [.62, .60, .56], sandy: .3 }); M.M_container_frame = tile('green_metal_rust', { c: [.36, .35, .33] }); M.M_rust = tile('rusty_metal_02', { c: [.50, .34, .27], nk: 1.4, sandy: .5 }); M.M_fencewood = tile('wood_planks_grey', { c: [.72, .68, .62], uvs: 2 });
  M.M_wire = pbr({ c: [.12, .11, .10], r: .6, m: .7 }); M.M_olive = pbr({ c: [.085, .10, .055], r: .6 }); M.M_rubber = pbr({ c: [.02, .02, .022], r: .85, spec: .3 }); M.M_bark = tile('pine_bark', { c: [.7, .62, .55] }); 
  M.M_glass = pbr({ c: [.01, .015, .02], r: .06, spec: 1 }); M.M_dark = pbr({ c: [.03, .03, .034], r: .5, m: .5 }); M.M_white = pbr({ c: [.62, .62, .59], r: .5 }); M.asphalt = tile('asphalt_02', { c: [.80, .78, .76], sandy: .60 }); M.planks = tile('wood_planks_grey', { c: [1.75, 1.62, 1.44], uvs: .6, sandy: .85 }); M.concrete = tile('concrete_floor_worn_001', { c: [.7, .7, .7] });
  M.M_craft = craft([.13, .148, .165], .55, .05, 1, .8, 0); M.M_craftdeck = craft([.05, .054, .06], .92, 0, .55, .35, 1); M.M_craftrubber = craft([.018, .0185, .02], .70, 0, .32, 0, .35); M.M_craftmark = craft([.56, .55, .46], .7, 0, .3, .5, .3); M.M_steel = craft([.075, .083, .09], .48, .35, .7, 1, 0);
  for (const [k, o] of Object.entries({ at4: { spec: .5, nk: .65 }, pistol: { spec: .55 }, frag: { spec: .4 } })) { const q = { b: t[k + '_b'], n: t[k + '_n'], ...o }; M[k + ':' + k] = pbr(q); M[k + ':hand'] = pbr({ ...q, still: 1 }) }
  for (const [id, d] of Object.entries(A.defs)) { if (/^(at4|pistol|frag|hands):/.test(id)) continue; const house = id.startsWith('house'), v = { c: d.c.slice(0, 3), r: d.nr ? 1 : d.r, m: d.nr ? 0 : Math.min(d.m, .8), b: t[d.b], n: t[d.n], side: d.d ? T.DoubleSide : T.FrontSide, alpha: d.a }; if (d.t && !/polycarb/.test(id)) { v.c = [.02, .025, .03]; v.r = .08; v.spec = 1; delete v.b; delete v.n } if (/rocks|boulder/.test(id)) { v.sandy = .35; v.rk = 1; v.side = T.FrontSide } if (house) v.c = v.c.map(x => x * .85); if (/^wooden_military/.test(id)) v.c = [.42, .60, .40]; if (/^ammo_box/.test(id)) v.c = [.7, .75, .6]; if (/^cement/.test(id)) v.c = [.55, .52, .46]; if (/^btr90/.test(id)) { v.r = .72; v.sandy = .4; v.burn = A.apcBurn || (A.apcBurn = { value: 0 }) } if (/^pickup/.test(id)) { v.r = Math.min(.6, v.r); v.sandy = .35 } M[id] = pbr(v) }
  // rifles come in showroom tan and clear plastic: finish them for the side that carries them
  for (const id of Object.keys(M)) { if (/^spear/.test(id)) { const c = A.defs[id].c, d = A.defs[id], gl = /glass/.test(id), pe = /point_em/.test(id); if (gl) continue; if (/:aluminium/.test(id)) { M[id] = pbr({ c: [.052, .053, .050], r: .50, m: .35, still: 1, surf: gunWear }); continue } M[id] = pbr({ c: pe ? [.9, .05, .03] : [c[0] * .42 + .004, c[1] * .47 + .004, c[2] * .60 + .005], r: Math.max(/anodised|alumin/.test(id) ? .42 : .58, Math.min(d.r, .75)), m: /anodised|alumin|brass|copper/.test(id) ? .55 : 0, still: /^spear:/.test(id), e: pe ? [6, .3, .2] : null, surf: gunWear }) } if (/^bullpup/.test(id)) { const poly = /poly/.test(id); M[id] = pbr({ c: poly ? [.055, .048, .038] : /brass|copper/.test(id) ? [.5, .3, .12] : [.03, .03, .032], r: poly ? .62 : .45, m: poly ? 0 : .6, surf: gunWear }) } }
}
const gunWear = 'float w1=fb3(vO*38.),w2=fb3(vO*150.); s.alb*=.82+.36*w1; s.rough=clamp(s.rough+(w1-.5)*.30+(w2-.5)*.22,.18,1.); s.alb=mix(s.alb,s.alb*1.7+.02,smoothstep(.66,.80,w1)*.35); s.alb=mix(s.alb,vec3(.30,.24,.17),smoothstep(.60,.80,fb3(vO*11.+4.))*.18);';
/* soldiers: painted cloth and kit, soaked to the chest after wading; bones come from one texture for the whole crowd */
export function trooper(b, n, o, x = {}) {
  return mk({ uniforms: { tB: { value: b }, tN: { value: n }, tO: { value: o }, ...(x.uniforms || {}) }, vpars: x.vpars, vmod: x.vmod, world: x.world, side: x.side ?? T.FrontSide, fpars: 'uniform sampler2D tB,tN,tO;' + (x.fpars || ''),
    surf: `vec3 c=texture2D(tB,vUv).rgb*${x.alb || 'vI.x'}, q=texture2D(tN,vUv).rgb, om=texture2D(tO,vUv).rgb; float cloth=smoothstep(.72,.88,q.b)*(1.-om.r); vec2 w=vUv*${x.crowd ? '1050.' : '2400.'}; float fd=clamp(1.-length(fwidth(w))*1.8,0.,1.)*cloth; vec2 e=vec2(sin(w.x*6.2832)*.5+sin((w.x+w.y)*3.1416)*.5,sin(w.y*6.2832))*.030*fd; c*=1.+(e.x+e.y)*1.6; s.n=nrmap(q.rg+e,N,vW,vUv,1.2); s.alb=c; s.rough=clamp(q.b,.2,1.); s.metal=om.r*.8; s.ao=mix(.35,1.,om.g); s.spec=.4; ${x.crowd ? 'float sk=vI.y*smoothstep(1.3,.9,vH); s.alb*=mix(1.,.45,sk*cloth); s.rough=mix(s.rough,.38,sk*.8); s.alb=mix(s.alb,vec3(.30,.24,.17),(1.-cloth*.2)*.35*smoothstep(.75,.05,vH)*smoothstep(.35,.65,fb3(vW*5.)));' : ''}` });
}
/** Gloves and sleeves: bones as uniforms (one set per arm), with thread-level detail where the camera is close enough to see it. */
const SKIN = { vpars: 'attribute vec4 aJ,aW; uniform mat4 uB[19];', vmod: 'mat4 K=uB[int(aJ.x)]*aW.x+uB[int(aJ.y)]*aW.y+uB[int(aJ.z)]*aW.z+uB[int(aJ.w)]*aW.w; p=(K*vec4(p,1.)).xyz; n=normalize(mat3(K)*n);' };
export function handMat(kind, bones) {
  const t = A.tex, sl = kind === 'sleeve', m = pbr({ b: t[kind + '_b'], n: t[kind + '_n'], still: 1, c: sl ? [1.12, 1.03, .90] : [1.34, 1.20, 1.04], nk: sl ? 1.15 : 1.1, spec: .35, ...SKIN, surf: sl
    ? 'vec2 w=vUv*vec2(700.,980.); float fd=clamp(1.-length(fwidth(w))*1.6,0.,1.); vec2 e=vec2(sin(w.x*6.2832)*.6+sin((w.x+w.y)*3.1416)*.4,sin(w.y*6.2832))*.05*fd; s.alb*=1.+(e.x+e.y)*1.4; s.n=nrmap(nr.rg+e*.5,N,vW,uv,nk); float fz=pow(1.-clamp(dot(s.n,normalize(cameraPosition-vW)),0.,1.),3.); s.alb*=1.+fz*.55;'
    : 'float fz=pow(1.-clamp(dot(s.n,normalize(cameraPosition-vW)),0.,1.),3.)*smoothstep(.62,.85,s.rough); s.alb*=1.+fz*.5;' }); m.uniforms.uB = { value: bones }; m.userData.depth.uniforms.uB = m.uniforms.uB; return m;
}
/** Every primitive of a model at one detail level: [{geo, mat, part}] */
export const prims = (id, lod = 0) => A.models[id].prims.map(p => ({ geo: p.lods[Math.min(lod, p.lods.length - 1)], mat: A.mats[p.mat], part: p.part, name: p.mat }));
