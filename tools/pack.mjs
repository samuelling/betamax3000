// Packs every model the game uses into one compressed bundle, with detail levels, merged by material and split into moving parts.
// usage: node tools/pack.mjs            -> public/a/models.json, work/textures.json (list for tools/textures.py)
//        node tools/pack.mjs trooper spear_w     only these are made again (and the clips); everything else is taken from the bundle that is there
//        node tools/pack.mjs arms                -> public/a/arms.json, the weapons you find lying about: fetched while the menu is up
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'; import fs from 'fs'; import path from 'path'; import { fetchPH } from './ph.mjs'; 
const ARMS = process.argv[2] === 'arms', only = process.argv.slice(2), old = only.length && !ARMS ? JSON.parse(fs.readFileSync('public/a/models.json')) : null, oldBin = old && Buffer.from(old.bin, 'base64');
await MeshoptEncoder.ready; await MeshoptSimplifier.ready;
fs.mkdirSync('work', { recursive: true }); const A = 'assets/', io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const mul4 = (a, b) => { const o = new Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o };
const T = (x, y, z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1], S = s => [s, 0, 0, 0, 0, s, 0, 0, 0, 0, s, 0, 0, 0, 0, 1];
const RY = a => { const c = Math.cos(a), s = Math.sin(a); return [c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1] };
const RX = a => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1] };
const xp = (m, x, y, z) => [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]];
const det3 = m => m[0] * (m[5] * m[10] - m[9] * m[6]) - m[4] * (m[1] * m[10] - m[9] * m[2]) + m[8] * (m[1] * m[6] - m[5] * m[2]);
const ident = T(0, 0, 0);

async function read(file, filter, partOf) {              // -> pieces: {part, mat, P,N,U,U2,J,W, I, name}
  const d = await io.read(A + file), out = [], mats = new Map();
  for (const n of d.getRoot().listNodes()) {
    const m = n.getMesh(); if (!m) continue;
    const chain = []; for (let q = n; q; q = q.getParentNode()) chain.push(q.getName()); const nm = chain.join('/');
    if (filter && !filter(nm)) continue;
    const skinned = !!n.getSkin(), M = skinned ? ident : n.getWorldMatrix(), flip = det3(M) < 0;
    for (const p of m.listPrimitives()) {
      const gp = p.getAttribute('POSITION'), gn = p.getAttribute('NORMAL'), gu = p.getAttribute('TEXCOORD_0'), gu2 = p.getAttribute('TEXCOORD_1'), gj = p.getAttribute('JOINTS_0'), gw = p.getAttribute('WEIGHTS_0'), nv = gp.getCount();
      const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), U = new Float32Array(nv * 2), U2 = gu2 ? new Float32Array(nv * 2) : null, J = gj ? new Uint8Array(nv * 4) : null, W = gw ? new Uint8Array(nv * 4) : null, t = [];
      for (let i = 0; i < nv; i++) {
        gp.getElement(i, t); P.set(xp(M, t[0], t[1], t[2]), i * 3);
        if (gn) { gn.getElement(i, t); let x = M[0] * t[0] + M[4] * t[1] + M[8] * t[2], y = M[1] * t[0] + M[5] * t[1] + M[9] * t[2], z = M[2] * t[0] + M[6] * t[1] + M[10] * t[2], l = Math.hypot(x, y, z) || 1; N.set([x / l, y / l, z / l], i * 3) }
        if (gu) { gu.getElement(i, t); U[i * 2] = t[0]; U[i * 2 + 1] = t[1] }
        if (gu2) { gu2.getElement(i, t); U2[i * 2] = t[0]; U2[i * 2 + 1] = t[1] }
        if (gj) { gj.getElement(i, t); J.set(t, i * 4) }
        if (gw) { gw.getElement(i, t); let s = t[0] + t[1] + t[2] + t[3] || 1, q = t.map(v => Math.round(v / s * 255)); q[0] += 255 - (q[0] + q[1] + q[2] + q[3]); W.set(q, i * 4) }
      }
      const ix = p.getIndices(), I = new Uint32Array(ix ? ix.getCount() : nv); for (let i = 0; i < I.length; i++) I[i] = ix ? ix.getScalar(i) : i;
      if (flip) for (let i = 0; i < I.length; i += 3) { const a = I[i]; I[i] = I[i + 1]; I[i + 1] = a }
      const gm = p.getMaterial(); if (gm) mats.set(gm.getName(), gm);
      out.push({ part: partOf ? partOf(nm) : 'main', mat: gm ? gm.getName() : '-', name: nm, P, N, U, U2, J, W, I });
    }
  }
  return { pieces: out, mats, doc: d };
}
const bounds = (ps) => { const a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; for (const p of ps) for (const i of p.I) for (let k = 0; k < 3; k++) { const v = p.P[i * 3 + k]; if (v < a[k]) a[k] = v; if (v > b[k]) b[k] = v } return { a, b, c: a.map((v, k) => (v + b[k]) / 2), s: a.map((v, k) => b[k] - v) } };
function xform(ps, M) { const s = Math.cbrt(Math.abs(det3(M))); for (const p of ps) for (let i = 0; i < p.P.length; i += 3) { p.P.set(xp(M, p.P[i], p.P[i + 1], p.P[i + 2]), i); const x = p.N[i], y = p.N[i + 1], z = p.N[i + 2]; p.N[i] = (M[0] * x + M[4] * y + M[8] * z) / s; p.N[i + 1] = (M[1] * x + M[5] * y + M[9] * z) / s; p.N[i + 2] = (M[2] * x + M[6] * y + M[10] * z) / s } }
// split pieces into connected components; assign(comp bounds, piece) -> part name or null
function splitComp(ps, assign) {
  const out = [];
  for (const p of ps) {
    const nv = p.P.length / 3, par = new Uint32Array(nv).map((_, i) => i), f = i => { while (par[i] !== i) { par[i] = par[par[i]]; i = par[i] } return i }, h = new Map();
    for (let i = 0; i < nv; i++) { const k = p.P[i * 3].toFixed(4) + ',' + p.P[i * 3 + 1].toFixed(4) + ',' + p.P[i * 3 + 2].toFixed(4); const o = h.get(k); if (o === undefined) h.set(k, i); else par[f(i)] = f(o) }
    for (let i = 0; i < p.I.length; i += 3) { const a = f(p.I[i]); par[f(p.I[i + 1])] = a; par[f(p.I[i + 2])] = f(a) }
    const g = new Map(); for (let i = 0; i < p.I.length; i += 3) { const r = f(p.I[i]); let l = g.get(r); if (!l) g.set(r, l = []); l.push(p.I[i], p.I[i + 1], p.I[i + 2]) }
    const parts = new Map(); for (const l of g.values()) { const q = { P: p.P, I: l }, part = assign(bounds([q]), p) || p.part; let t = parts.get(part); if (!t) parts.set(part, t = []); for (const v of l) t.push(v) }
    for (const [part, l] of parts) out.push({ ...p, part, I: new Uint32Array(l) });
  }
  return out;
}
function merge(ps) {
  let nv = 0, ni = 0; for (const p of ps) { nv += p.P.length / 3; ni += p.I.length } const o = { P: new Float32Array(nv * 3), N: new Float32Array(nv * 3), U: new Float32Array(nv * 2), U2: ps.some(p => p.U2) ? new Float32Array(nv * 2).fill(-1) : null, J: ps[0].J ? new Uint8Array(nv * 4) : null, W: ps[0].W ? new Uint8Array(nv * 4) : null, I: new Uint32Array(ni) }; let v = 0, i = 0;
  for (const p of ps) { o.P.set(p.P, v * 3); o.N.set(p.N, v * 3); o.U.set(p.U, v * 2); if (p.U2) o.U2.set(p.U2, v * 2); if (p.J) { o.J.set(p.J, v * 4); o.W.set(p.W, v * 4) } for (const k of p.I) o.I[i++] = k + v; v += p.P.length / 3 } return o;
}
fs.mkdirSync('public/a', { recursive: true }); fs.mkdirSync('work', { recursive: true });
const chunks = []; let off = 0; const put = u8 => { const r = [off, u8.length]; chunks.push(u8); off += u8.length; const pad = (4 - off % 4) % 4; if (pad) { chunks.push(new Uint8Array(pad)); off += pad } return r };
function encode(g, targets, err) {                      // one merged primitive -> list of lods
  const lods = [], full = g.I.length / 3; let last = null;
  for (const t of targets) {
    let I = g.I; if (t < full) {
      const na = g.J ? 8 : 5, attr = new Float32Array(g.P.length / 3 * na); for (let i = 0; i < g.P.length / 3; i++) { const o = i * na; attr[o] = g.N[i * 3]; attr[o + 1] = g.N[i * 3 + 1]; attr[o + 2] = g.N[i * 3 + 2]; attr[o + 3] = g.U[i * 2]; attr[o + 4] = g.U[i * 2 + 1]; if (g.J) for (let k = 0; k < 4; k++) { const w = g.W[i * 4 + k] / 255, j = g.J[i * 4 + k]; attr[o + 5] += w * (j * .618 % 1); attr[o + 6] += w * (j * .755 % 1); attr[o + 7] += w * (j * .569 % 1) } }   // bends keep their rings of edges
      I = MeshoptSimplifier.simplifyWithAttributes(g.I, g.P, 3, attr, na, [.35, .35, .35, .15, .15, .5, .5, .5].slice(0, na), null, Math.max(3, Math.round(t) * 3), err || 0.08, [])[0];
      if (I.length / 3 > t * 1.5) I = MeshoptSimplifier.simplifySloppy(g.I, g.P, 3, null, Math.max(3, Math.round(t) * 3), 0.25)[0];
    }
    if (!I.length) I = g.I.slice(0, 3);
    if (last && I.length > last * .8) { lods.push(lods[lods.length - 1]); continue } last = I.length;
    const { P, N, U, U2, J, W } = g, key = new Map(), order = [], J2 = new Uint32Array(I.length);  // weld identical vertices
    for (let i = 0; i < I.length; i++) { const v = I[i], k = [P[v * 3].toFixed(5), P[v * 3 + 1].toFixed(5), P[v * 3 + 2].toFixed(5), N[v * 3].toFixed(1), N[v * 3 + 1].toFixed(1), N[v * 3 + 2].toFixed(1), U[v * 2].toFixed(3), U[v * 2 + 1].toFixed(3)].join(); let r = key.get(k); if (r === undefined) { r = order.length; key.set(k, r); order.push(v) } J2[i] = r }
    const [remap, uniq] = MeshoptEncoder.reorderMesh(J2, true, true), n = uniq, inv = new Uint32Array(n); for (let i = 0; i < order.length; i++) if (remap[i] < n) inv[remap[i]] = order[i];
    const b = { a: [1e9, 1e9, 1e9], b: [-1e9, -1e9, -1e9] }, ua = [1e9, 1e9], ub = [-1e9, -1e9]; for (const v of inv) { for (let k = 0; k < 3; k++) { b.a[k] = Math.min(b.a[k], P[v * 3 + k]); b.b[k] = Math.max(b.b[k], P[v * 3 + k]) } for (let k = 0; k < 2; k++) { ua[k] = Math.min(ua[k], U[v * 2 + k]); ub[k] = Math.max(ub[k], U[v * 2 + k]) } }
    const st = 16 + (U2 ? 4 : 0) + (J ? 8 : 0), buf = new Uint8Array(n * st), dv = new DataView(buf.buffer), q = (x, a, b) => b > a ? Math.max(0, Math.min(65535, Math.round((x - a) / (b - a) * 65535))) : 0;
    inv.forEach((v, i) => { const o = i * st; for (let k = 0; k < 3; k++) dv.setUint16(o + k * 2, q(P[v * 3 + k], b.a[k], b.b[k]), true); for (let k = 0; k < 3; k++) dv.setInt8(o + 8 + k, Math.max(-127, Math.min(127, Math.round(N[v * 3 + k] * 127)))); dv.setUint16(o + 12, q(U[v * 2], ua[0], ub[0]), true); dv.setUint16(o + 14, q(U[v * 2 + 1], ua[1], ub[1]), true); let e = 16; if (U2) { dv.setUint16(o + e, U2[v * 2] < 0 ? 65535 : Math.round(U2[v * 2] * 65000), true); dv.setUint16(o + e + 2, U2[v * 2] < 0 ? 65535 : Math.round(U2[v * 2 + 1] * 65000), true); e += 4 } if (J) { buf.set(J.subarray(v * 4, v * 4 + 4), o + e); buf.set(W.subarray(v * 4, v * 4 + 4), o + e + 4) } });
    lods.push({ n, st, i: J2.length, v: put(MeshoptEncoder.encodeVertexBuffer(buf, n, st)), x: put(MeshoptEncoder.encodeIndexBuffer(new Uint8Array(J2.buffer, J2.byteOffset, J2.byteLength), J2.length, 4)), p: [...b.a, ...b.b].map(v => +v.toFixed(5)), u: [...ua, ...ub].map(v => +v.toFixed(5)), f: (U2 ? 1 : 0) | (J ? 2 : 0) });
  }
  return lods;
}
const models = {}, texjobs = {}, matdefs = {};
function texName(tex, base) { return path.basename(tex.getURI() || tex.getName() || '').replace(/\.[a-z]+$/, '') || base }
function matdef(model, name, gm, size) {
  const id = name.startsWith('M_') ? name : model + ':' + name; if (matdefs[id] || name.startsWith('M_') || !gm) return id;
  const b = gm.getBaseColorTexture(), n = gm.getNormalTexture(), o = gm.getMetallicRoughnessTexture(), oc = gm.getOcclusionTexture(), key = id.replace(/[^a-zA-Z0-9_]+/g, '_'), def = { c: gm.getBaseColorFactor().map(v => +v.toFixed(4)), r: +gm.getRoughnessFactor().toFixed(3), m: +gm.getMetallicFactor().toFixed(3) };
  const em = gm.getEmissiveFactor(); if (em.some(v => v > 0)) def.e = em;
  if (gm.getAlphaMode() === 'MASK') def.a = gm.getAlphaCutoff(); if (gm.getAlphaMode() === 'BLEND') def.t = 1; if (gm.getDoubleSided()) def.d = 1;
  const dump = (t, s) => { const f = `work/tex/${key}_${s}.` + (t.getMimeType().split('/')[1]); fs.mkdirSync('work/tex', { recursive: true }); fs.writeFileSync(f, t.getImage()); return f };
  if (/^cars:Body/.test(id)) { def.b = key + '_b'; def.n = key + '_n'; const f = dump(b, 'b'), g = dump(o, 'o'); texjobs[def.b] = { kind: 'car', src: f, rm: g, size }; matdefs[id] = def; return id }   // paint masked off so it can be any colour
  if (b) { def.b = key + '_b'; texjobs[def.b] = { kind: 'base', src: dump(b, 'b'), ao: (o || oc) ? dump(oc || o, 'o') : null, size } }
  if (n) { def.n = key + '_n'; texjobs[def.n] = { kind: 'nr', src: dump(n, 'n'), rm: o ? dump(o, 'o') : null, size, rf: def.r }; def.nr = !!o }
  matdefs[id] = def; return id;
}
/** a model already in the bundle, moved over as it is */
function keep(id) { const m = old.models[id], at = new Map(), mv = r => { const k = r[0]; if (!at.has(k)) at.set(k, put(new Uint8Array(oldBin.subarray(r[0], r[0] + r[1])))); return at.get(k) }; for (const p of m.prims) { if (old.mats[p.mat]) matdefs[p.mat] = old.mats[p.mat]; p.lods = p.lods.map(l => ({ ...l, v: mv(l.v), x: mv(l.x) })) } models[id] = m }
async function model(id, file, o) {
  if (old && !only.includes(id)) return keep(id);
  let { pieces, mats } = o.data || await read(file, o.filter, o.part); if (o.pre) pieces = o.pre(pieces) || pieces;
  if (o.M) xform(pieces, typeof o.M === 'function' ? o.M(bounds(pieces), pieces) : o.M); if (o.split) pieces = splitComp(pieces, o.split); if (o.post) o.post(pieces);
  const bb = bounds(pieces), parts = {}, tot = pieces.reduce((s, p) => s + p.I.length / 3, 0), g = new Map();
  for (const p of pieces) { const k = p.part + '|' + p.mat; let l = g.get(k); if (!l) g.set(k, l = []); l.push(p) }
  const out = [];
  for (const [k, l] of g) { const [part, mat] = k.split('|'), m = merge(l), f = m.I.length / 3 / tot; out.push({ part, mat: matdef(o.as || id, mat, mats.get(mat), o.tex || 512), lods: encode(m, o.lods.map(t => Math.max(t * f, 8)), o.err) }) }
  const pp = {}; for (const p of new Set(pieces.map(p => p.part))) { const b = bounds(pieces.filter(q => q.part === p)); pp[p] = [...b.a, ...b.b].map(v => +v.toFixed(4)) }
  models[id] = { bb: [...bb.a, ...bb.b].map(v => +v.toFixed(4)), parts: pp, prims: out, lods: o.lods.length }; console.log(id, 'tris', Math.round(tot), '->', o.lods.map((_, i) => out.reduce((s, p) => s + p.lods[i].i / 3, 0)).join('/'), 'prims', out.length, 'bb', models[id].bb.map(v => v.toFixed(2)).join(' '));
  return { pieces, mats };
}
if (ARMS) {
  for (const [id, lods] of [['mk22', [34000, 3600, 700]], ['m107', [34000, 3600, 700]], ['m32', [26000, 3000, 600]], ['round40', [900]]]) if (fs.existsSync(`forge/${id}.glb`)) await model(id, `../forge/${id}.glb`, { lods, part: n => n.split('/')[0], err: .02 });
  const bin = Buffer.concat(chunks.map(c => Buffer.from(c.buffer, c.byteOffset, c.byteLength))); fs.writeFileSync('public/a/arms.json', JSON.stringify({ models, bin: bin.toString('base64') })); console.log('arms.json', fs.statSync('public/a/arms.json').size); process.exit()
}
// a model of any scale -> `length` metres long, nose toward -Z, centred, standing on y=0
const fit = (length, front) => b => { const lx = b.s[0] > b.s[2], s = length / Math.max(b.s[0], b.s[2]), yaw = lx ? (front > 0 ? Math.PI / 2 : -Math.PI / 2) : (front > 0 ? Math.PI : 0); return mul4(mul4(RY(yaw), S(s)), T(-b.c[0], -b.a[1], -b.c[2])) };
const P = (id, lods, o = {}) => model(id, `ph/${id}.glb`, { lods, ...o }), Mo = (id, lods, o = {}) => model(id, `models/${o.src || id}.glb`, { lods, ...o });

for (const [id, l, tex] of [['ammo_box', [2200, 500], 512], ['metal_jerrycan_green', [2200, 400], 512], ['wooden_military_crate', [2600, 400], 1024], ['old_military_crate', [2600, 500], 512], ['wooden_crate_02', [2400, 400], 512], ['Barrel_01', [2000, 400], 512], ['barrel_03', [1400, 300], 512], ['concrete_road_barrier', [2499, 500], 1024], ['concrete_road_barrier_02', [2499, 500], 1024],
['dead_tree_trunk_02', [6000, 1200], 1024], ['dry_branches_medium_01', [6000, 1200], 512], ['old_tyre', [1800, 400], 512], ['tree_stump_01', [3000, 600], 512], ['lateral_sea_marker', [4000, 800], 512], ['ocean_buoy', [4000, 800], 512], ['coast_rocks_01', [16000, 3500], 1024], ['coast_rocks_02', [16000, 3500], 1024], ['coast_rocks_03', [16000, 3500], 1024], ['coast_rocks_05', [6000, 1200], 1024], ['coast_land_rocks_02', [8000, 1500], 1024], ['boulder_01', [6000, 1200], 1024], ['sand_rocks_small_01', [4000, 800], 512],
['wooden_picnic_table', [3500, 700], 512], ['vintage_radio_transceiver', [5000, 800], 512], ['portable_generator', [6000, 900], 512], ['old_military_compressor', [8000, 1200], 512], ['flood_lights', [9000, 1500], 512], ['cement_bag', [844, 300], 512], ['lifebuoy', [2000, 400], 512], ['medical_box', [2000, 400], 512], ['plastic_crate_01', [3000, 500], 512]]) await P(id, l, { tex });
for (const [id, l] of [['sandbag_arc', [26000, 6000]], ['sandbag_wall', [12000, 2800]], ['sandbag_low', [10000, 2200]], ['hedgehog', [756, 300]], ['container', [2400, 500]], ['dune_fence', [1400, 300]]]) await Mo(id, l);
await Mo('pickup', [20000, 4500], { tex: 1024, M: fit(5.6, 1) });
await Mo('lcac', [70000, 14000], { part: n => /Ramp/.test(n) ? 'ramp' : /PropL/.test(n) ? 'propL' : /PropR/.test(n) ? 'propR' : 'main' });
const TUR = /0008|0009|0012|0013|0219|0918|0920/;
await Mo('btr90', [32000, 7000], { tex: 1024, M: fit(7.6, -1), part: n => TUR.test(n) ? 'turret' : 'main', split: (b, p) => p.part === 'main' && b.b[1] < 1.35 && b.s[1] < 1.35 && Math.abs(b.c[0]) > .85 && b.s[2] < 1.4 && b.s[0] < .8 ? 'wheels' : null });
await Mo('uh60', [34000, 7000], { tex: 1024, M: b => fit(19.7, 1)(b), split: b => b.s[0] > 5 && b.s[1] < 1.2 && b.a[1] > 3 ? 'rotor' : null });
// the house and the lot, fetched from Poly Haven the first time
const mid = b => T(-b.c[0], -b.a[1], -b.c[2]), H = async (id, lods, o = {}) => { if (!old || only.includes(id)) await fetchPH(id); await model(id, `../work/ph/${id}.glb`, { lods, tex: 512, ...o }) };
for (const [id, l, o] of [['Sofa_01', [4100, 900]], ['ArmChair_01', [4200, 900]], ['Rockingchair_01', [4200, 900]], ['painted_wooden_sofa', [4000, 800]], ['television_02', [2310, 500]], ['painted_wooden_cabinet', [2227, 500]], ['painted_wooden_cabinet_02', [966, 300]], ['wooden_bookshelf_worn', [2600, 500]], ['book_encyclopedia_set_01', [1500, 260]], ['hanging_picture_frame_02', [700, 120], { filter: n => !/glass/.test(n) }], ['hanging_picture_frame_03', [1100, 160], { filter: n => !/glass/.test(n) }], ['fancy_picture_frame_01', [700, 120]], ['ornate_mirror_01', [1500, 240]], ['bronze_whale_statue', [2400, 400]], ['mantel_clock_01', [1700, 260], { filter: n => !/glass/.test(n) }], ['vintage_oil_lamp', [2200, 300], { filter: n => !/glass|flame/.test(n) }], ['round_wooden_table_01', [2600, 500]], ['painted_wooden_chair_02', [1246, 360]], ['electric_stove', [3600, 600]], ['vintage_microwave', [2000, 300]], ['brass_pot_01', [1400, 240]], ['jug_01', [1600, 260]], ['vintage_day_bed', [2715, 600]], ['painted_wooden_nightstand', [470, 180]], ['vintage_wooden_drawer_01', [2600, 500]], ['vintage_suitcase', [2400, 400], { filter: n => !/_02_/.test(n), M: mid }], ['side_table_01', [900, 200]], ['CoffeeTable_01', [3400, 600]], ['potted_plant_04', [3200, 500]], ['throw_pillows_01', [2200, 400]], ['wooden_stool_01', [2200, 400]], ['rubber_duck_toy', [1400, 240]],
['propane_tank', [2400, 400]], ['metal_trash_can', [3000, 500], { filter: n => !/rust/.test(n), M: mid }], ['trashbag', [2200, 400]], ['plastic_monobloc_chair_01', [2400, 400]], ['standing_chalkboard_01', [1400, 260]], ['exterior_aircon_unit', [2600, 400], { filter: n => !/rusted/.test(n), M: mid }], ['life_jacket', [2200, 400]], ['CashRegister_01', [2600, 400]], ['garden_hose_wall_mounted_01', [2600, 400]], ['covered_car', [5200, 1200], { tex: 1024 }], ['utility_box_02', [2200, 400]], ['cardboard_box_01', [1600, 260]]]) await H(id, l, o);
// ordinary cars, parked in a ring in their file, noses inward: straighten each one and give it its own four wheels
{
  const all = await read('models/cars.glb'), wheels = all.pieces.filter(p => /Wheel/.test(p.name.split('/').slice(0, 2).join('/')));
  for (const [id, nm] of Object.entries({ compact: 'Compact Body', coupe: 'Coupe Body', hatch: 'Hatchback Body', van: 'minivan body', jeep: 'Offroad Body', truck: 'Pickup Body', sedan: 'Sedan Body', suv: 'SUV Body', wagon: 'Wagon Body' })) {
    const body = all.pieces.filter(p => p.name.split('/').includes(nm)), pts = body.flatMap(p => { const o = []; for (const i of p.I) o.push([p.P[i * 3], p.P[i * 3 + 2]]); return o }); let best = [1e9]; for (let d = 0; d < 180; d += .5) { const a = d * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const [x, z] of pts) { const u = x * c + z * s, v = -x * s + z * c; if (u < x0) x0 = u; if (u > x1) x1 = u; if (v < z0) z0 = v; if (v > z1) z1 = v } const A = (x1 - x0) * (z1 - z0); if (A < best[0] - 1e-6 && z1 - z0 > x1 - x0) best = [A, a, (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2] }
    let [, a, u, v, hx, hz] = best; const c = Math.cos(a), s = Math.sin(a), wx = u * c - v * s, wz = u * s + v * c, fx = s, fz = -c, flip = fx * -wx + fz * -wz < 0 ? Math.PI : 0, mine = wheels.filter(p => { const b = bounds([p]).c, dx = b[0] - wx, dz = b[2] - wz; return Math.abs(dx * c + dz * s) < hx + .1 && Math.abs(-dx * s + dz * c) < hz }); const cp = p => ({ ...p, P: p.P.slice(), N: p.N.slice(), part: /^Glass/.test(p.mat) ? 'glass' : 'main' }), ps = [...body, ...mine].map(cp), y0 = bounds(ps).a[1]; xform(ps, mul4(RY(flip + a), T(-wx, -y0, -wz))); console.log(id, 'wheels', new Set(mine.map(p => p.name)).size, 'yaw', (a * 57.3).toFixed(1));
    await model('car_' + id, '', { data: { pieces: ps, mats: all.mats }, as: 'cars', lods: [7000, 1800, 420], tex: 1024, err: .03 });
  }
}
// guns: muzzle -Z, up +Y, centred, metres
const gunM = len => (b) => mul4(mul4(RY(Math.PI / 2), S(len / Math.max(...b.s))), T(-b.c[0], -b.c[1], -b.c[2]));
const spearF = n => !/suppressor|empty|\/277_0|Object_[456]\/277_0/i.test(n), spearP = n => /mag 30rnd/i.test(n) ? 'mag' : /bolt carrier/i.test(n) ? 'bolt' : /charging/i.test(n) ? 'charge' : /trigga/i.test(n) ? 'trig' : /mode&safe/i.test(n) ? 'sel' : /mag release/i.test(n) ? 'magrel' : /bolt release/i.test(n) ? 'boltrel' : /shutter/i.test(n) ? 'dust' : 'main', FG = '../forge/';
if (!old || only.includes('spear')) {   // the surface of the rifle, and its sight, come from tools/forge/m7.py; the panes are still the original's
  const g = await read('models/spear.glb', spearF, spearP), a = await read('../forge/m7.glb', null, n => n.split('/')[0]), h = await read('../forge/holo.glb', null, () => 'main'); xform(g.pieces, gunM(.87)(bounds(g.pieces))); await model('spear', '', { data: { pieces: [...a.pieces, ...h.pieces, ...g.pieces.filter(p => /glass|point_em/.test(p.mat))], mats: g.mats }, lods: [60000] });
} else keep('spear');
await Mo('spear_w', [12000, 1300], { src: 'spear', filter: spearF, M: gunM(.87), err: .05 });
const magfix = ps => { const mg = ps.filter(p => /vhs2 30rnd mag/i.test(p.name)), c = bounds(mg).c; xform(mg, mul4(mul4(T(0, -.062, .152), RX(-72 * Math.PI / 180)), T(...c.map(v => -v)))) };
const bullF = n => !/empty/i.test(n), loose = p => /55645_3|5\.56x45/i.test(p.name);
await Mo('bullpup_w', [9000, 1500], { src: 'bullpup', filter: bullF, M: gunM(.76), post: ps => { for (let i = ps.length - 1; i >= 0; i--) if (loose(ps[i])) ps.splice(i, 1); magfix(ps) }, err: .1 });
// made in tools/forge: launcher, sidearm, grenade, and the player's gloved hands and sleeves
const node = n => n.split('/')[0]; await model('at4', FG + 'at4.glb', { lods: [18500, 3200, 600], part: node, err: .02 }); await model('pistol', FG + 'pistol.glb', { lods: [8400], part: node }); await model('frag', FG + 'frag.glb', { lods: [4200, 500], part: node }); await model('fifty', FG + 'fifty.glb', { lods: [18200, 4200, 900], part: node, err: .02 }); await model('clacker', FG + 'clacker.glb', { lods: [1800], part: node }); await model('quad', FG + 'quad.glb', { lods: [4400, 900], part: node, err: .03 });
await model('hands', FG + 'hands.glb', { lods: [31000], part: node, err: .01 });
// soldiers
const { doc } = await read('models/trooper_cape.glb');
await model('trooper', 'models/trooper_cape.glb', { lods: [40000, 9000], filter: n => !/far/.test(n), part: n => /pack/.test(n) ? 'pack' : /nvg/.test(n) ? 'nvg' : 'main' });
await model('trooper_far', 'models/trooper_cape.glb', { lods: [4500, 1300], filter: n => /far/.test(n) });
const skin = doc.getRoot().listSkins()[0], joints = skin.listJoints(), names = joints.map(j => j.getName());
const rig = { names, parent: joints.map(j => names.indexOf(j.getParentNode()?.getName())), rest: joints.map(j => j.getWorldTranslation().map(v => +v.toFixed(5))), rot: joints.map(j => j.getRotation()), clips: {} };
for (const a of doc.getRoot().listAnimations()) {
  let dur = 0; for (const c of a.listChannels()) { const t = c.getSampler().getInput(); dur = Math.max(dur, t.getScalar(t.getCount() - 1)) } const n = Math.max(2, Math.round(dur * 30) + 1), Q = new Int16Array(n * names.length * 4), R = new Float32Array(n * 3);
  for (const c of a.listChannels()) {
    const j = names.indexOf(c.getTargetNode().getName()), inp = c.getSampler().getInput(), o = c.getSampler().getOutput(), path = c.getTargetPath(); if (j < 0) { console.log('skip', c.getTargetNode().getName(), path); continue } let k = 0; const A = [], B = [];
    for (let f = 0; f < n; f++) { const t = Math.min(dur, f / (n - 1) * dur); while (k < inp.getCount() - 2 && inp.getScalar(k + 1) < t) k++; const t0 = inp.getScalar(k), t1 = inp.getScalar(Math.min(k + 1, inp.getCount() - 1)), u = t1 > t0 ? Math.max(0, Math.min(1, (t - t0) / (t1 - t0))) : 0; o.getElement(k, A); o.getElement(Math.min(k + 1, o.getCount() - 1), B);
      if (path === 'rotation') { let d = A[0] * B[0] + A[1] * B[1] + A[2] * B[2] + A[3] * B[3], s = d < 0 ? -1 : 1, q = A.map((v, i) => v * (1 - u) + B[i] * u * s), l = Math.hypot(...q); for (let i = 0; i < 4; i++) Q[(f * names.length + j) * 4 + i] = Math.round(q[i] / l * 32767) } else if (path === 'translation' && j === 0) for (let i = 0; i < 3; i++) R[f * 3 + i] = A[i] * (1 - u) + B[i] * u }
  }
  rig.clips[a.getName()] = { d: +dur.toFixed(4), n, q: put(new Uint8Array(Q.buffer)), r: put(new Uint8Array(R.buffer)) };
}
const hand = { rig: JSON.parse(fs.readFileSync('forge/rig.json')) };
console.log('rig', names.join(' '), JSON.stringify(rig.parent)); console.log('rest rot nonzero', rig.rot.filter(r => Math.abs(r[3]) < .9999).length); delete rig.rot;
const bin = Buffer.concat(chunks.map(c => Buffer.from(c.buffer, c.byteOffset, c.byteLength)));
 fs.writeFileSync('public/a/models.json', JSON.stringify({ models, mats: matdefs, rig, hand, bin: bin.toString('base64') })); if (!old) fs.writeFileSync('work/textures.json', JSON.stringify(texjobs, null, 1));
console.log('bundle MB', (fs.statSync('public/a/models.json').size / 1e6).toFixed(1), 'textures', Object.keys(texjobs).length);
