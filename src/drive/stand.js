// What stands on the road with room under it. Hardly any sky gets in there, and no camera can see that by itself: the corner pass (gl.js) is told where the eight nearest are.
import * as T from 'three'; import { S } from '../state.js'; import { W } from '../world.js'; import { A } from '../assets.js'; import { hulls } from '../cars.js';
const V = () => new T.Vector3(), E = new T.Euler(0, 0, 0, 'YXZ'), Q = new T.Quaternion(), ONE = new T.Vector3(1, 1, 1), L = [], out = { n: 0, m: Array.from({ length: 8 }, () => new T.Matrix4()), h: Array.from({ length: 8 }, () => new T.Vector4()) }, M = new T.Matrix4(), P = V();
const say = (cam, x, y, z, yaw, hw, hl, mx = null) => { const dx = x - cam.position.x, dz = z - cam.position.z, d = Math.hypot(dx, dz); if (d > 75 || Math.abs(y - cam.position.y) > 40) return; L.push({ d: d - hl, x, y, z, yaw, hw, hl, mx }) };
/** each picture, before it is drawn */
export function stand(cam) {
  L.length = 0; for (const h of hulls) { const c = h.car || h.at0; if (!c || h.dead || h.torn || c.off || c.a && c.a[1] || h.flat_) continue; const b = A.models[c.id]?.bb; if (!b || c.id === 'lcac') continue; const bird = c.id === 'uh60', oz = bird ? 0 : (b[2] + b[5]) / 2; say(cam, c.p.x + oz * Math.sin(c.yaw), c.p.y, c.p.z + oz * Math.cos(c.yaw), c.yaw, bird ? 1.1 : (b[3] - b[0]) / 2, bird ? 4 : (b[5] - b[2]) / 2) }
  for (const v of W.dyn) { if (v.p && v.g && v.s?.hw) { if (v.alive && v.kind !== 'hover') say(cam, v.p.x, v.y, v.p.z, v.yaw, v.s.hw, v.s.hl, v.g.matrixWorld) } else if (v.tk === 'apc' && v.g?.visible) say(cam, v.pos.x, v.pos.y, v.pos.z, v.yaw, 1.45, 3.7, v.g.matrixWorld) }
  L.sort((a, b) => a.d - b.d); const n = out.n = Math.min(8, L.length); for (let i = 0; i < n; i++) { const q = L[i]; if (q.mx) M.copy(q.mx); else M.compose(P.set(q.x, q.y, q.z), Q.setFromEuler(E.set(0, q.yaw, 0)), ONE); out.m[i].copy(M).invert().multiply(cam.matrixWorld); out.h[i].set(q.hw, q.hl, 0, 0) } return S.pipe.stands = out
}
