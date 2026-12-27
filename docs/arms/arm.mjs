// arm.mjs: where an elbow goes, how far a wrist bends, and how a hand sits on a handle.
// No dependencies. Points and directions are [x, y, z] in metres, y up, right-handed axes. Angles are in degrees.
// A hand is three unit vectors:  thumb (across the palm, out of the thumb side; a held bar runs along it),
// fingers (from the wrist to the knuckles) and back (out of the back of the hand).
//   left hand:  back = thumb x fingers      right hand:  back = fingers x thumb
// If that does not hold for your model, it is the other hand, whatever it looks like.

export const RANGE = { ext: 66, flex: 74, rad: 22, uln: 38, pro: 80, sup: 87, fold: 146 };

const DEG = 180 / Math.PI, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), over = x => x > 0 ? x * x : 0;
export const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const sub = (a, b) => add(a, b, -1), mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(...a), unit = a => mul(a, 1 / (len(a) || 1));
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const spin = (v, axis, deg) => { const c = Math.cos(deg / DEG), s = Math.sin(deg / DEG); return add(add(mul(v, c), cross(axis, v), s), axis, dot(axis, v) * (1 - c)) };

/** How much of a wrist is used up: 1 is as far as it goes. The two directions share one budget, and the slanting
 *  line on which you throw a dart (back of the hand toward you + thumb side) is the roomy one. */
export const strain = (ext, dev) => { const u = ext / (ext > 0 ? RANGE.ext : RANGE.flex), v = dev / (dev > 0 ? RANGE.rad : RANGE.uln); return Math.sqrt(Math.max(0, u * u + v * v - .7 * u * v)) };

/** The arm for a hand that is already placed.
 *  a: { side: 'L' | 'R', shoulder, upper, fore, mouth, chest: [x, y, z], chestR, rest, near }
 *  h: { wrist, thumb, fingers, back }
 *  Tries the elbow all the way round its circle and keeps the place that suits wrist, forearm and body best. */
export function solveArm(a, h) {
  const m = a.side === 'L' ? 1 : -1, U = a.upper ?? .30, F = a.fore ?? .26; let S = a.shoulder, n = sub(h.wrist, S), D = len(n); n = unit(n);
  const far = (U + F) * .985, near = Math.sqrt(U * U + F * F - 2 * U * F * Math.cos((180 - RANGE.fold) / DEG));
  if (D > far) { S = add(S, n, D - far); D = far } else if (D < near) { S = add(S, n, D - near); D = near }     // out of reach: the shoulder gives, never the bones
  const c = clamp((U * U + D * D - F * F) / (2 * U * D), -1, 1), R = U * Math.sqrt(1 - c * c), C = add(S, n, U * c);  // the circle the elbow can be on
  // phi = 0: the plane in which the elbow would only have to fold to bring the hand to the mouth. That is where an idle elbow hangs.
  let u = sub(h.wrist, a.mouth); u = add(u, n, -dot(u, n)); if (len(u) < .02) u = add([0, -1, 0], n, n[1]); u = unit(u); const v = mul(cross(n, u), m);
  const at = phi => {
    const e = add(mul(u, Math.cos(phi / DEG)), v, Math.sin(phi / DEG)), E = add(C, e, R), d = unit(sub(h.wrist, E)), f = unit(add(mul(e, -1), d, dot(e, d)));
    const cs = clamp(dot(h.fingers, d), -1, 1), t = dot(h.thumb, d), b = dot(h.back, d), sn = Math.hypot(t, b), th = Math.atan2(sn, cs) * DEG;
    const ext = sn > 1e-6 ? -b / sn * th : 0, dev = sn > 1e-6 ? -t / sn * th : 0;                                 // the wrist: + back of the hand toward you, + toward the thumb
    const r = add(h.thumb, add(h.fingers, d), -t / (1 + cs || 1e-6)), pro = Math.atan2(dot(r, mul(cross(d, f), m)), dot(r, f)) * DEG;   // the forearm: 0 thumb up, + palm down
    const x = (ext - (a.rest ?? 5)) / (ext > (a.rest ?? 5) ? 54 : 62), y = (dev + 5) / (dev > -5 ? 17 : 30);
    let q = .9 * (x * x + y * y - .7 * x * y) + 45 * over(strain(ext, dev) - .86)                                 // a wrist near its middle, and never at its end
      + .5 * ((pro - 15) / 72) ** 2 + 45 * over((pro - 70) / 30) + 45 * over((-76 - pro) / 30)                     // a forearm not wound up
      + .30 * (phi / 45) ** 2;                                                                                    // an elbow not far from where it hangs
    if (a.chest) { const k = sub(E, a.chest); q += 30 * over(((a.chestR ?? .19) - Math.hypot(k[0], k[2])) / .1) }  // and not inside the ribs
    if (a.near !== undefined) q += .5 * ((phi - a.near) / DEG) ** 2;                                              // and not somewhere else than a moment ago
    return { q, phi, elbow: E, shoulder: S, wrist: h.wrist, ext, dev, pro, strain: strain(ext, dev), hand: h };
  };
  let best = null; const t = p => { const r = at(p); if (!best || r.q < best.q) best = r };
  if (a.near === undefined) for (let p = -144; p <= 144; p += 16) t(p); else for (let p = -24; p <= 24; p += 8) t(a.near + p);
  for (let s = 8; s > .4; s /= 2) { const p = best.phi; t(p - s); t(p + s) } return best;
}

/** A hand on a bar: p the middle of the palm on the bar, d the direction of the bar toward the thumb end.
 *  roll: how far the hand has gone round the bar (0: back of the hand up). yaw: how far the bar lies slanting across the fingers. */
export function onBar(side, p, d, roll, yaw, hook = .092, deep = .022) {
  let up = unit(add([0, 1, 0], d, -d[1])); up = spin(up, d, side === 'L' ? roll : -roll); let fingers = side === 'L' ? cross(up, d) : cross(d, up);
  const thumb = spin(d, up, yaw); fingers = spin(fingers, up, yaw); return { thumb, fingers, back: up, wrist: add(add(p, fingers, -hook), up, deep), roll, yaw };
}

/** The whole thing for something you hold: the hand looks for its own place on the bar. Call it every frame with last (what it gave you before).
 *  g: { p, d, roll: [lowest, usual, highest], yaw: 20 }   -> solveArm's answer plus { roll, yaw } */
export function holdBar(a, g, last = null, dt = 1 / 60) {
  const [lo, mid, hi] = g.roll ?? [-45, 10, 60], Y = g.yaw ?? 20, B = last ? { ...a, near: last.phi } : a;
  const cost = (roll, yaw) => { roll = clamp(roll, lo, hi); yaw = clamp(yaw, -Y, Y); const r = solveArm(B, onBar(a.side, g.p, g.d, roll, yaw)); r.roll = roll; r.yaw = yaw; r.q += .15 * ((roll - mid) / 40) ** 2 + .35 * (yaw / 20) ** 2 + (last ? .6 * ((roll - last.roll) / 30) ** 2 + .6 * ((yaw - last.yaw) / 30) ** 2 : 0); return r };
  let b = null; const t = (r, y) => { const k = cost(r, y); if (!b || k.q < b.q) b = k };
  if (last) t(last.roll, last.yaw); else for (let r = lo; r <= hi; r += 15) for (let y = -Y; y <= Y; y += 10) t(r, y);
  for (let s = last ? 4 : 8; s > .3; s /= 2) for (let k = 0; k < 2; k++) { const { roll: r, yaw: y } = b; t(r - s, y); t(r + s, y); t(r, y - s); t(r, y + s) }
  if (!last) return b; const w = 1 - Math.exp(-dt * 20), r = last.roll + (b.roll - last.roll) * w, y = last.yaw + (b.yaw - last.yaw) * w; return cost(r, y);
}

/** How much of the forearm's turn each twist bone takes: 0 at the elbow, all of it at the wrist. */
export const twist = (pro, k) => pro * clamp(k, 0, 1);
