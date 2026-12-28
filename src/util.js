export const clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t, sstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t) };
export const move = (a, b, d) => a < b ? Math.min(b, a + d) : Math.max(b, a - d), TAU = Math.PI * 2, rad = d => d * Math.PI / 180;
export const angd = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d }, lerpA = (a, b, t) => a + angd(a, b) * t;
export function rng(seed) { let s = seed >>> 0; const f = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 }; f.seed = v => { const o = s; s = v >>> 0; return o }; /** as if it had been thrown n times */ f.skip = n => { s = s + Math.imul(n, 0x6D2B79F5) | 0 }; f.r = (a, b) => a + (b - a) * f(); f.i = (a, b) => a + Math.floor(f() * (b - a + 1)); f.pick = a => a[Math.floor(f() * a.length)]; return f }
export const R = rng((typeof location !== 'undefined' && /seed=(\d+)/.exec(location.search)?.[1]) || Date.now());
/** a number from two whole numbers, always the same one */
export const hash = (a, b = 0) => { let h = Math.imul(a ^ 0x9E3779B9, 0x85EBCA6B) ^ Math.imul(b + 0x7F4A7C15 | 0, 0xC2B2AE35); h ^= h >>> 15; h = Math.imul(h, 0x2545F491); return (h ^ h >>> 13) >>> 0 };
/** the same, from 0 up to 1 */ export const h01 = (a, b = 0) => hash(a, b) / 4294967296;
export const gauss = () => Math.sqrt(-2 * Math.log(R() + 1e-9)) * Math.cos(TAU * R());
export function noise2(seed) {                                          // smooth gradient noise, about -1..1
  const r = rng(seed), P = new Uint8Array(512), gx = new Float32Array(256), gy = new Float32Array(256); for (let i = 0; i < 256; i++) { P[i] = i; const a = r() * TAU; gx[i] = Math.cos(a); gy[i] = Math.sin(a) } for (let i = 255; i > 0; i--) { const j = r.i(0, i), t = P[i]; P[i] = P[j]; P[j] = t } for (let i = 0; i < 256; i++) P[i + 256] = P[i];
  const one = (x, y) => { const X = Math.floor(x), Y = Math.floor(y), f = x - X, g = y - Y, u = f * f * f * (f * (f * 6 - 15) + 10), v = g * g * g * (g * (g * 6 - 15) + 10), a = X & 255, b = Y & 255, A = P[P[a] + b], B = P[P[a + 1] + b], C = P[P[a] + b + 1], D = P[P[a + 1] + b + 1]; return 1.5 * lerp(lerp(gx[A] * f + gy[A] * g, gx[B] * (f - 1) + gy[B] * g, u), lerp(gx[C] * f + gy[C] * (g - 1), gx[D] * (f - 1) + gy[D] * (g - 1), u), v) };
  return (x, y, o = 1) => { let s = 0, a = 1, w = 0; for (let i = 0; i < o; i++) { s += one(x, y) * a; w += a; a *= .5; x = x * 2 + 17.3; y = y * 2 - 9.1 } return s / w };
}
export function cell2(seed) { return (x, y) => { const X = Math.floor(x), Y = Math.floor(y); let m = 9; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const h = Math.imul((X + i) * 374761393 + (Y + j) * 668265263 + seed * 97 | 0, 1274126177), h2 = Math.imul(h ^ h >>> 13, 1103515245), a = ((h ^ h >>> 16) >>> 0) / 4294967296, b = ((h2 ^ h2 >>> 16) >>> 0) / 4294967296, dx = X + i + a - x, dy = Y + j + b - y; m = Math.min(m, dx * dx + dy * dy) } return Math.sqrt(m) } }
// a tag on every file's address, so a page that has just been updated never mixes old files with new (set by build.mjs --site)
export const V = typeof __V__ === 'string' ? __V__ : '';
/** What is in each of the game's files, as a short mark (set by build.mjs --site). A file is asked for under its mark and kept in the browser's own store, so a new version of the game only has to fetch what changed in it. */
const MARKS = typeof __H__ === 'object' ? __H__ : {}; let shop = null; const at = (p, h) => `${h[8] ? 'next/' : ''}${p}?${h}`;
/** read one of the game's files: grab('a/models.json', r => r.json()). Whatever the store cannot give, or gives broken, comes over the net. */
export async function grab(p, f) {
  const h = MARKS[p], u = h ? at(p, h) : p + V; let c = null; if (h) try { c = await (shop ||= caches.open('betamax3000')) } catch (e) { } if (c) try { const r = await c.match(u); if (r) return await f(r) } catch (e) { c.delete(u).catch(() => { }) }
/* a train goes into a tunnel, a server hiccups: ask again before giving up */
  let e = null; for (const w of [0, 400, 1300, 3500]) { if (w) await new Promise(q => setTimeout(q, w)); try { const r = await fetch(u); if (r.ok) { if (c) c.put(u, r.clone()).catch(() => { }); return await f(r) } e = new Error(p + ' ' + r.status); if (r.status === 404 && w > 1000) break } catch (q) { e = q } } throw e;
}
/** letters back into bytes (base64). The browser does this itself, two hundred times faster, where it knows how */
export function bytes(s) { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const b = atob(s), n = b.length, u = new Uint8Array(n); for (let i = 0; i < n; i++) u[i] = b.charCodeAt(i); return u }
/** clear out of the store what this version of the game no longer asks for */
export async function sweep() { try { const c = await shop; if (!c) return; const keep = new Set(Object.entries(MARKS).map(([p, h]) => new URL(at(p, h), document.baseURI).href)); for (const q of await c.keys()) if (!keep.has(q.url)) await c.delete(q) } catch (e) { } }
