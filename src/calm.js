// What the recorded people and machines do that nobody does, put right once, when a tape is read: to run against a wall and shake there, to stand inside one another, to turn on a heel at a sprint, and to take a corner in the air like a billiard ball.
import { floorAt, ray, pushOut } from './world.js'; import * as T from 'three';
const p_ = new T.Vector3(), d_ = new T.Vector3();
/** both, with the walls of this place */
export function mend(M) {
  if (M.calm_) return; M.calm_ = true; const t0 = performance.now(), a = calm(M, { push: (x, y, z) => { p_.set(x, y, z); pushOut(p_, .30, 1.7); return [p_.x, p_.z] } });
  const b = apart(M, { free: (x, y, z, dx, dz) => { const l = Math.hypot(dx, dz); d_.set(dx / l, 0, dz / l); for (const h of [.5, 1.2]) { p_.set(x, y + h, z); if (ray(p_, d_, l + .25, false)) return false } return Math.abs(floorAt(x + dx, z + dz, y + .3) - y) < .25 } });
  M.calm_ = [a, b, heel(M), sway(M), Math.round(performance.now() - t0)];
}
const cl = (v, a, b) => v < a ? a : v > b ? b : v, ang_ = (a, b) => { let d = (b - a) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; return d };
/** nine tons at fifty metres a second come round in two seconds or three, and lean into it. Where one stands still in the air or sets down nothing is touched: there people come down on ropes */
export function sway(M) {
  const D = M.D, C = [0, 1, 2, 3, 4, 5].map(j => D['veh.' + j]); if (!C[5]) return 0; let m = 0;
  for (const [k, , , down, t0, at, n] of M.veh || []) { if (k !== 'heli') continue; const end = down >= 0 ? cl(Math.floor((down - t0) * 10), 0, n) : n; if (end < 30) continue; const o = C.map(c => Float64Array.from(c.subarray(at, at + end))), [x, , z, a] = o; /* (the heading without its seam, or half a turn has no middle) */ for (let u = 1; u < end; u++) a[u] = a[u - 1] + ang_(a[u - 1], a[u]); const K = new Float64Array(end), N = C.map(() => new Float64Array(end));
    for (let u = 0; u < end; u++) { const i = Math.max(0, u - 4), j = Math.min(end - 1, u + 4), v = Math.hypot(x[j] - x[i], z[j] - z[i]) / Math.max(.1, (j - i) / 10), q = cl((v - 7) / 14, 0, 1); K[u] = q * q * (3 - 2 * q); const w = Math.min(15, u, end - 1 - u); let l = 0; const s = [0, 0, 0, 0, 0, 0]; for (let e = -w; e <= w; e++) { const g = 1 - Math.abs(e) / (w + 1); l += g; for (let c = 0; c < 6; c++) s[c] += o[c][u + e] * g } for (let c = 0; c < 6; c++) N[c][u] = s[c] / l }
    for (let u = 0; u < end; u++) { const q = K[u], i = Math.max(0, u - 2), j = Math.min(end - 1, u + 2), r = (N[3][j] - N[3][i]) / Math.max(.1, (j - i) / 10), v = Math.hypot(N[0][j] - N[0][i], N[2][j] - N[2][i]) / Math.max(.1, (j - i) / 10); for (const c of [0, 1, 2, 4]) C[c][at + u] = o[c][u] + (N[c][u] - o[c][u]) * q; C[3][at + u] = ang_(0, a[u] + (N[3][u] - a[u]) * q); C[5][at + u] = cl(o[5][u] + (N[5][u] + Math.atan(v * r / 9.81) * .55 - o[5][u]) * q, -.85, .85) } m++ }
  return m
}
/** who runs round a corner takes a step or two for it */
export function heel(M) {
  const D = M.D, A = D['m.yaw'], F = D['m.f'], MOVE = 8; let n = 0;
  for (const [, , , off, m] of M.men) { const hot = new Set(); for (let u = 2; u < m - 2; u++) { const a = off + u; if (F[a] & MOVE && F[a - 1] & MOVE && !(F[a] & 20) && Math.abs(ang_(A[a - 1] / 1e4, A[a] / 1e4)) > .8) { n++; for (let e = -2; e <= 1; e++) hot.add(a + e) } } if (!hot.size) continue; const l = [...hot].sort((a, b) => a - b); for (let p = 0; p < 2; p++) { const o = l.map(a => { const v = [A[a - 1] / 1e4, A[a] / 1e4, A[a + 1] / 1e4]; return Math.atan2(Math.sin(v[0]) + 2 * Math.sin(v[1]) + Math.sin(v[2]), Math.cos(v[0]) + 2 * Math.cos(v[1]) + Math.cos(v[2])) }); l.forEach((a, i) => { A[a] = Math.round(o[i] * 1e4) }) } }
  return n
}
/** M: the tape, D = M.D. Changes m.x, m.z, m.yaw, the clip and its blending, the MOVE flag. Gives back how many places it calmed.
 * o.push(x, y, z) → [x, z]: the same place, moved out of whatever stands there; in the game: p.set(x, y, z), W.pushOut(p, .30, 1.7), [p.x, p.z]. Without it he may stand half in the wall he ran against */
export function calm(M, o = {}) {
  const PUSH = o.push, Y = M.D['m.y'];
  const D = M.D, X = D['m.x'], Z = D['m.z'], A = D['m.yaw'], C = D['m.c'], T = D['m.ct'], P = D['m.pc'], Q = D['m.pt'], W = D['m.w'], F = D['m.f'], id = n => M.clips.indexOf(n), GO = new Set(['walk', 'run', 'run2', 'sprint', 'aim_walk', 'aim_run', 'aim_back', 'crouch_walk'].map(id)), AIM = id('aim'), LEN = 3133, OFF = 4 | 16, MOVE = 8, FADE = [243, 115, 3], PI = Math.PI, lerp = (a, b, k) => a + (b - a) * k;
  let n = 0;
  for (const [, , t0, off, m, dead] of M.men) { const o = off;
    const end = dead >= 0 ? Math.min(m, Math.floor((dead - Math.ceil(t0 * 10 - .01) / 10) * 10) - 1) : m, back = []; /* the samples at which he turns on his heel while his legs run */
    for (let u = 2; u < end; u++) { const a = o + u, x = X[a] - X[a - 1], z = Z[a] - Z[a - 1], q = X[a - 1] - X[a - 2], r = Z[a - 1] - Z[a - 2]; if (x * q + z * r < 0 && Math.hypot(x, z) > 9 && Math.hypot(q, r) > 9 && GO.has(C[a]) && !((F[a] | F[a - 1] | F[a - 2]) & OFF)) back.push(a - 1) }
    for (let i = 0; i < back.length;) {
      let j = i; while (j + 1 < back.length && back[j + 1] - back[j] <= 5) j++; const k = j - i + 1, a = back[i] - 1, b = back[j] + 1; i = j + 1; if (k < 3 || b >= o + end) continue; n++;
      // where he is and where he looks on the whole: the mean over eight tenths of a second to either side, so that somebody who does get on a little while he shakes walks there slowly
      const w = b - a - 1, e = Math.min(4, w / 2), x0 = Array.from(X.subarray(a, b + 1)), z0 = Array.from(Z.subarray(a, b + 1)), y0 = Array.from(A.subarray(a, b + 1), v => v / 1e4);
      for (let s = a + 1; s < b; s++) { let sx = 0, sz = 0, cs = 0, sn = 0, l = 0; for (let t = Math.max(a + 1, s - 8); t <= Math.min(b - 1, s + 8); t++) { sx += x0[t - a]; sz += z0[t - a]; cs += Math.cos(y0[t - a]); sn += Math.sin(y0[t - a]); l++ } let g = Math.min(1, (s - a) / e, (b - s) / e), y = y0[s - a]; g = g * g * (3 - 2 * g); X[s] = Math.round(x0[s - a] + (sx / l - x0[s - a]) * g); Z[s] = Math.round(z0[s - a] + (sz / l - z0[s - a]) * g); y += (((Math.atan2(sn, cs) - y) % (2 * PI) + 3 * PI) % (2 * PI) - PI) * g; if (y > PI) y -= 2 * PI; if (y < -PI) y += 2 * PI; A[s] = Math.round(y * 1e4); if (PUSH) { const q = PUSH(X[s] / 100, Y[s] / 100, Z[s] / 100), d = Math.hypot(q[0] - X[s] / 100, q[1] - Z[s] / 100); if (d > .01 && d < .8) { X[s] = Math.round(lerp(X[s], q[0] * 100, g)); Z[s] = Math.round(lerp(Z[s], q[1] * 100, g)) } } }
      // the legs: where he gets on with less than .8 m/s he stands, rifle up; two tenths of the run first, then into the stance in three tenths, and out of it again. Where he does get on he keeps his run, on the smoothed way
      for (let s = a + 3; s < b - 1;) {
        const slow = t => Math.hypot(X[t + 1] - X[t - 1], Z[t + 1] - Z[t - 1]) < 16; if (!slow(s)) { s++; continue } let t = s; while (t < b - 1 && slow(t)) t++; if (t - s < 4) { s = t; continue }
        const c0 = C[s - 1], q0 = T[s - 1]; for (let r = s, f = 0; r < t; r++, f++) { C[r] = AIM; T[r] = (400 + f * 100) % LEN; P[r] = c0; Q[r] = q0; W[r] = FADE[f] || 0; F[r] &= ~MOVE } const q1 = T[t - 1]; for (let f = 0; f < 3 && t + f < o + end && GO.has(C[t + f]) && !W[t + f]; f++) { P[t + f] = AIM; Q[t + f] = q1; W[t + f] = FADE[f] } s = t + 1
      }
    }
  }
  return n;
}
/** Two living people who stand in the same place for half a second and longer step apart, each half of what is missing to .55 m.
 * o.free(x, y, z, dx, dz) → whether somebody who stands at x, y, z (metres) can be moved by dx, dz: in the game, no wall within that way at knee and chest height (W.ray) and the floor there no more than .25 m higher or lower (floorAt). Who cannot be moved stays, and the other one takes the whole step; if neither can, both stay */
export function apart(M, o = {}) {
  const D = M.D, X = D['m.x'], Y = D['m.y'], Z = D['m.z'], A = D['m.yaw'], F = D['m.f'], NEAR = o.near ?? 45, WANT = o.want ?? 55, STEP = 3, EASE = 5, L = M.men.map(([, , t0, off, n, dead], i) => { const s = Math.ceil(t0 * 10 - .01); return { i, o: off - s, a: s, b: Math.min(s + n, dead >= 0 ? Math.floor(dead * 10) - 1 : 1e9) } }), runs = new Map(), on = (m, t) => t >= m.a && t < m.b && !(F[m.o + t] & 22) /* hidden, aboard, or at a machine gun: he stays where his gun is */;
  for (let t = 0, T = Math.ceil(M.T * 10); t < T; t += STEP) {
    const grid = new Map(); for (const m of L) { if (!on(m, t)) continue; const k = m.o + t, gx = Math.floor(X[k] / 100), gz = Math.floor(Z[k] / 100); for (let x = gx - 1; x <= gx + 1; x++) for (let z = gz - 1; z <= gz + 1; z++) for (const q of grid.get(x * 4096 + z) || []) { const j = q.o + t; if (Math.hypot(X[j] - X[k], Z[j] - Z[k]) < NEAR && Math.abs(Y[j] - Y[k]) < 100) { const key = q.i * 1e4 + m.i, l = runs.get(key) || runs.set(key, []).get(key), r = l[l.length - 1]; if (r && t - r[1] <= STEP * 2) r[1] = t; else l.push([t, t]) } } const c = gx * 4096 + gz; (grid.get(c) || grid.set(c, []).get(c)).push(m) }
  }
  let n = 0; for (const [key, l] of runs) { const p = L[Math.floor(key / 1e4)], q = L[key % 1e4]; for (const [a, b] of l) { if (b - a < 5) continue; n++; let ux = 0, uz = 0; /* one direction for the whole time: from the one to the other, on the mean; if there is none, across the way he looks */
    for (let t = a; t <= b; t++) { ux += X[q.o + t] - X[p.o + t]; uz += Z[q.o + t] - Z[p.o + t] } let u = Math.hypot(ux, uz); if (u / (b - a + 1) < 4) { const y = A[p.o + a] / 1e4; ux = Math.cos(y); uz = -Math.sin(y); u = 1 } ux /= u; uz /= u; let wp = .5, wq = .5; if (o.free) { const t = Math.min(Math.max((a + b) >> 1, p.a, q.a), p.b - 1, q.b - 1), i = p.o + t, j = q.o + t, w = .45, fp = o.free(X[i] / 100, Y[i] / 100, Z[i] / 100, -ux * w, -uz * w), fq = o.free(X[j] / 100, Y[j] / 100, Z[j] / 100, ux * w, uz * w); if (!fp && !fq) continue; if (!fp) { wp = 0; wq = 1 } else if (!fq) { wp = 1; wq = 0 } }
    for (let t = a - EASE; t <= b + EASE; t++) { if (!on(p, t) || !on(q, t)) continue; const i = p.o + t, j = q.o + t, dx = X[j] - X[i], dz = Z[j] - Z[i], al = dx * ux + dz * uz, ac = dx * uz - dz * ux, need = Math.sqrt(Math.max(0, WANT * WANT - ac * ac)) - al; if (need <= 0) continue; let g = Math.min(1, (t - a + EASE) / EASE, (b + EASE - t) / EASE); g = Math.max(0, g * g * (3 - 2 * g)) * need; X[i] -= Math.round(ux * g * wp); Z[i] -= Math.round(uz * g * wp); X[j] += Math.round(ux * g * wq); Z[j] += Math.round(uz * g * wq) } } }
  return n;
}
