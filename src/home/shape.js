// The shape of a fieldstone. (From Dry Stack, github.com/samuelling/dry-stack, src/noise.js and stones.js: `makeNoise3` and `makeShape` as they are there, New England stone only.)
import * as T from 'three'; import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const rand = (rng, a, b) => a + (b - a) * rng();

// --- Simplex noise 3D (Stefan Gustavson, public domain) ---
const grad3 = new Float32Array([
  1, 1, 0, -1, 1, 0, 1, -1, 0, -1, -1, 0,
  1, 0, 1, -1, 0, 1, 1, 0, -1, -1, 0, -1,
  0, 1, 1, 0, -1, 1, 0, 1, -1, 0, -1, -1,
]);

function makeNoise3(seed = 1) {
  const rng = mulberry32(seed);
  const p = new Uint8Array(256);
  for (let i = 0; i < 256; i++) p[i] = i;
  for (let i = 255; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    const t = p[i]; p[i] = p[j]; p[j] = t;
  }
  const perm = new Uint8Array(512);
  const permMod12 = new Uint8Array(512);
  for (let i = 0; i < 512; i++) { perm[i] = p[i & 255]; permMod12[i] = perm[i] % 12; }
  const F3 = 1 / 3, G3 = 1 / 6;

  return function noise(xin, yin, zin) {
    let n0, n1, n2, n3;
    const s = (xin + yin + zin) * F3;
    const i = Math.floor(xin + s), j = Math.floor(yin + s), k = Math.floor(zin + s);
    const t = (i + j + k) * G3;
    const x0 = xin - (i - t), y0 = yin - (j - t), z0 = zin - (k - t);
    let i1, j1, k1, i2, j2, k2;
    if (x0 >= y0) {
      if (y0 >= z0) { i1 = 1; j1 = 0; k1 = 0; i2 = 1; j2 = 1; k2 = 0; }
      else if (x0 >= z0) { i1 = 1; j1 = 0; k1 = 0; i2 = 1; j2 = 0; k2 = 1; }
      else { i1 = 0; j1 = 0; k1 = 1; i2 = 1; j2 = 0; k2 = 1; }
    } else {
      if (y0 < z0) { i1 = 0; j1 = 0; k1 = 1; i2 = 0; j2 = 1; k2 = 1; }
      else if (x0 < z0) { i1 = 0; j1 = 1; k1 = 0; i2 = 0; j2 = 1; k2 = 1; }
      else { i1 = 0; j1 = 1; k1 = 0; i2 = 1; j2 = 1; k2 = 0; }
    }
    const x1 = x0 - i1 + G3, y1 = y0 - j1 + G3, z1 = z0 - k1 + G3;
    const x2 = x0 - i2 + 2 * G3, y2 = y0 - j2 + 2 * G3, z2 = z0 - k2 + 2 * G3;
    const x3 = x0 - 1 + 3 * G3, y3 = y0 - 1 + 3 * G3, z3 = z0 - 1 + 3 * G3;
    const ii = i & 255, jj = j & 255, kk = k & 255;
    let t0 = 0.6 - x0 * x0 - y0 * y0 - z0 * z0;
    if (t0 < 0) n0 = 0; else {
      const gi = permMod12[ii + perm[jj + perm[kk]]] * 3;
      t0 *= t0; n0 = t0 * t0 * (grad3[gi] * x0 + grad3[gi + 1] * y0 + grad3[gi + 2] * z0);
    }
    let t1 = 0.6 - x1 * x1 - y1 * y1 - z1 * z1;
    if (t1 < 0) n1 = 0; else {
      const gi = permMod12[ii + i1 + perm[jj + j1 + perm[kk + k1]]] * 3;
      t1 *= t1; n1 = t1 * t1 * (grad3[gi] * x1 + grad3[gi + 1] * y1 + grad3[gi + 2] * z1);
    }
    let t2 = 0.6 - x2 * x2 - y2 * y2 - z2 * z2;
    if (t2 < 0) n2 = 0; else {
      const gi = permMod12[ii + i2 + perm[jj + j2 + perm[kk + k2]]] * 3;
      t2 *= t2; n2 = t2 * t2 * (grad3[gi] * x2 + grad3[gi + 1] * y2 + grad3[gi + 2] * z2);
    }
    let t3 = 0.6 - x3 * x3 - y3 * y3 - z3 * z3;
    if (t3 < 0) n3 = 0; else {
      const gi = permMod12[ii + 1 + perm[jj + 1 + perm[kk + 1]]] * 3;
      t3 *= t3; n3 = t3 * t3 * (grad3[gi] * x3 + grad3[gi + 1] * y3 + grad3[gi + 2] * z3);
    }
    return 32 * (n0 + n1 + n2 + n3);
  };
}

const N = makeNoise3(7);
const SHAPE = { h: 0.8, round: 0.13, p: 2.1, cuts: [3, 6], cutDepth: [0.6, 0.92], bed: 0, noise: 0.085, freq: 1.25, detail: 0.01, asym: 0.25, taper: 0.3 };
export const SIZE = { foundation: { L: [0.46, 0.64], W: [0.32, 0.44], H: [0.2, 0.28] }, builder: { L: [0.26, 0.46], W: [0.18, 0.3], H: [0.11, 0.2] }, cope: { L: [0.36, 0.46], W: [0.24, 0.32], H: [0.08, 0.13] }, hearting: { L: [0.07, 0.13], W: [0.06, 0.10], H: [0.04, 0.07] }, pinning: { L: [0.06, 0.14], W: [0.04, 0.085], H: [0.012, 0.026] } };
const unit = r => { const u = r() * 2 - 1, th = r() * Math.PI * 2, s = Math.sqrt(1 - u * u); return new T.Vector3(s * Math.cos(th), u, s * Math.sin(th)) };
// Build the radius function for one stone.
function makeShape(type, cls, rng) {
  const sc = SIZE[cls];
  const sh = SHAPE;
  let L = rand(rng, ...sc.L), W = rand(rng, ...sc.W), H = rand(rng, ...sc.H);
  // character: some stones blocky, some flat, most just stone-shaped
  const charR = rng();
  const small = cls === 'hearting' || cls === 'pinning';
  const blocky = !small && charR < 0.3;
  const flat = !small && charR > 0.78;
  if (flat) H *= 0.68;
  if (cls === 'pinning') {
    H *= 0.75 + sh.h * 0.4;
  } else if (cls !== 'hearting') {
    H *= sh.h * (cls === 'cope' ? 1.0 : 1.15);
    if (cls === 'cope') { H = Math.max(H, 0.06); }
  } else {
    H *= 0.7 + sh.h * 0.5;
  }
  if (cls === 'through' || cls === 'cope') { /* keep long */ }
  // Half extents: x = length, y = height (bed), z = width.
  const ex = L / 2, ey = H / 2, ez = W / 2;
  const p = sh.p * rand(rng, 0.9, 1.1) * (blocky ? 1.35 : 1);
  const pv = p < 2.8 ? p * 1.45 : p * 1.12;   // (as drawn: the same length, breadth and height)
  const as = sh.asym || 0;
  const exP = ex * rand(rng, 1 - as * 0.3, 1 + as * 0.2), exN = ex * rand(rng, 1 - as, 1);
  const ezP = ez * rand(rng, 1 - as * 0.3, 1 + as * 0.2), ezN = ez * rand(rng, 1 - as, 1);
  let taperX = rand(rng, -1, 1) * (sh.taper || 0), taperZ = rand(rng, -1, 1) * (sh.taper || 0) * 0.6;
  if (cls === 'pinning') taperX = (rng() < 0.5 ? -1 : 1) * rand(rng, 0.5, 0.8); // a wedge
  const bedded = sh.bed > 0 && !small;
  const eyS = bedded ? ey / sh.bed : ey;
  const planes = [];
  if (bedded) {
    const tilt = 0.07;
    const n1 = new T.Vector3(rand(rng, -tilt, tilt), 1, rand(rng, -tilt, tilt)).normalize();
    const n2 = new T.Vector3(rand(rng, -tilt, tilt), -1, rand(rng, -tilt, tilt)).normalize();
    planes.push({ n: n1, h: ey * rand(rng, 0.96, 1.04) }, { n: n2, h: ey * rand(rng, 0.96, 1.04) });
  }
  const nc = Math.floor(rand(rng, sh.cuts[0], sh.cuts[1] + 0.999)) + (blocky ? 2 : 0);
  for (let i = 0; i < nc; i++) {
    let n = unit(rng);
    if (bedded) { n.y *= 0.35; n.normalize(); } // fractures roughly across the beds
    // Faces of builders: favour a flattish face on the long sides (that's what wallers look for)
    if (i === 0 && !small) n = new T.Vector3(rand(rng, -0.2, 0.2), rand(rng, -0.15, 0.15), rng() < 0.5 ? 1 : -1).normalize();
    const sup = Math.sqrt((ex * n.x) ** 2 + (eyS * n.y) ** 2 + (ez * n.z) ** 2);
    planes.push({ n, h: sup * rand(rng, ...sh.cutDepth) });
  }
  const k = sh.round * (blocky ? 0.6 : 1) * Math.min(ex, ey, ez) * 2.0 + 0.0015;
  const seed = rng() * 100;
  const noiseAmp = sh.noise * (cls === 'hearting' ? 1.6 : cls === 'pinning' ? 0.6 : 1);
  const cuts = []; // fresh faces knocked off with the hammer: {n, h}
  const floorR = Math.min(ex, ey, ez) * 0.25;
  let lastFresh = 0;

  // polynomial smooth-min with a tight radius, for crisp fresh arrises
  const smin = (a, b, k2) => { const h = Math.max(k2 - Math.abs(a - b), 0) / k2; return Math.min(a, b) - h * h * k2 * 0.25; };

  function r(dx, dy, dz, q = p) {
    let rr = rWeathered(dx, dy, dz, q);
    lastFresh = 0;
    if (cuts.length) {
      let tc = Infinity;
      for (const c of cuts) {
        const nd = c.n.x * dx + c.n.y * dy + c.n.z * dz;
        if (nd > 1e-4) tc = Math.min(tc, c.h / nd);
      }
      if (tc < Infinity) {
        // dressed faces: flat, with the faint ripple of hammer blows
        tc *= 1 + 0.004 * N(dx * 14 + seed, dy * 14, dz * 14);
        const before = rr;
        rr = smin(rr, tc, 0.004);
        lastFresh = T.MathUtils.clamp((before - rr) / 0.002, 0, 1);
      }
    }
    return Math.max(rr, floorR);
  }

  function rWeathered(dx, dy, dz, p) {
    const exd = dx > 0 ? exP : exN, ezd = dz > 0 ? ezP : ezN;
    const eyd = eyS * (1 + taperX * dx + taperZ * dz);
    const s = Math.pow(Math.abs(dx / exd), p) + Math.pow(Math.abs(dy / eyd), p) + Math.pow(Math.abs(dz / ezd), p);
    const ts = Math.pow(s, -1 / p);
    let tmin = ts;
    const ts_list = [ts];
    for (const pl of planes) {
      const nd = pl.n.x * dx + pl.n.y * dy + pl.n.z * dz;
      if (nd > 1e-4) { const t = pl.h / nd; ts_list.push(t); if (t < tmin) tmin = t; }
    }
    // soft-min (log-sum-exp) for rounded arrises
    let sum = 0;
    for (const t of ts_list) sum += Math.exp(-(t - tmin) / k);
    let rr = tmin - k * Math.log(sum);
    const n1 = N(dx * sh.freq + seed, dy * sh.freq, dz * sh.freq);
    const n2 = N(dx * sh.freq * 2.3 + seed, dy * sh.freq * 2.3 + 5, dz * sh.freq * 2.3);
    const n3 = N(dx * 7 + seed, dy * 7, dz * 7);
    rr *= 1 + noiseAmp * (n1 * 0.7 + n2 * 0.3) + sh.detail * n3;
    return rr;
  }
  return { r, rWeathered, cuts, fresh: () => lastFresh, L, W, H, pv };
}

const BALL = new Map(), ball = d => { if (!BALL.has(d)) { const g = new T.IcosahedronGeometry(1, d); g.deleteAttribute('normal'); g.deleteAttribute('uv'); BALL.set(d, mergeVertices(g)) } return BALL.get(d) };
/** one stone: { geo, hull, min, max, size, cls, mass }. detail: how finely it is drawn */
export function stone(cls, seed, detail = 9) {
  const r = mulberry32(seed), sh = makeShape({}, cls, r), g = ball(detail).clone(), p = g.attributes.position, v = new T.Vector3(), lo = new T.Vector3(1e9, 1e9, 1e9), hi = new T.Vector3(-1e9, -1e9, -1e9); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); v.multiplyScalar(sh.r(v.x, v.y, v.z, sh.pv)); p.setXYZ(i, v.x, v.y, v.z); lo.min(v); hi.max(v) } g.computeVertexNormals(); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(p.count * 2), 2)); g.computeBoundingSphere();
  const b = ball(2).attributes.position, H = []; for (let i = 0; i < b.count; i++) { v.fromBufferAttribute(b, i).normalize(); v.multiplyScalar(sh.r(v.x, v.y, v.z)); H.push(v.x, v.y, v.z) } return { geo: g, hull: new Float32Array(H), min: lo, max: hi, size: hi.clone().sub(lo), cls, seed };
}
