// A soldier's left hand on his own rifle. The clips were captured with an open hand under a handguard, on one kind of rifle; here the
// arm is bent again every frame so that the closed hand (tools/forge/clasp.py, fist.py) goes round the bare handguard of the rifle he really carries.
// Bones are turns (x y z w) and places in the man's own space; the gun hangs from the right hand. Nothing here makes garbage.
const q_ = () => new Float64Array(4), v_ = () => new Float64Array(3);
const mul = (o, a, b) => { const ax = a[0], ay = a[1], az = a[2], aw = a[3], bx = b[0], by = b[1], bz = b[2], bw = b[3]; o[0] = aw * bx + ax * bw + ay * bz - az * by; o[1] = aw * by - ax * bz + ay * bw + az * bx; o[2] = aw * bz + ax * by - ay * bx + az * bw; o[3] = aw * bw - ax * bx - ay * by - az * bz; return o };
const rot = (o, q, v, s = 1) => { const x = q[0], y = q[1], z = q[2], w = q[3] * s, vx = v[0], vy = v[1], vz = v[2], a = 2 * (y * vz - z * vy), b = 2 * (z * vx - x * vz), c = 2 * (x * vy - y * vx); o[0] = vx + w * a + y * c - z * b; o[1] = vy + w * b + z * a - x * c; o[2] = vz + w * c + x * b - y * a; return o };        // s -1: the other way round
const add = (o, a, b, k = 1) => { o[0] = a[0] + b[0] * k; o[1] = a[1] + b[1] * k; o[2] = a[2] + b[2] * k; return o }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.sqrt(dot(a, a)), unit = a => { const l = 1 / (len(a) || 1); a[0] *= l; a[1] *= l; a[2] *= l; return a }, norm = q => { const l = 1 / (Math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3]) || 1); for (let i = 0; i < 4; i++) q[i] *= l; return q };
/** the shortest turn from one direction to another */
const arc = (o, a, b) => { const d = dot(a, b); if (d < -.9999) { o[0] = 1; o[1] = o[2] = o[3] = 0; return o } o[0] = a[1] * b[2] - a[2] * b[1]; o[1] = a[2] * b[0] - a[0] * b[2]; o[2] = a[0] * b[1] - a[1] * b[0]; o[3] = 1 + d; return norm(o) };
/** a turn about an axis */
const about = (o, a, w) => { const n = Math.sin(w / 2); o[0] = a[0] * n; o[1] = a[1] * n; o[2] = a[2] * n; o[3] = Math.cos(w / 2); return o };
/** part of the way from one turn to another */
const mix = (o, a, b, k) => { const c = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -k : k; for (let i = 0; i < 4; i++) o[i] = a[i] * (1 - k) + b[i] * c; return norm(o) };
const quat = r => { const w = Math.sqrt(1 + r[0][0] + r[1][1] + r[2][2]) / 2, s = .25 / w; return norm(Float64Array.of((r[2][1] - r[1][2]) * s, (r[0][2] - r[2][0]) * s, (r[1][0] - r[0][1]) * s, w)) };
/** the rifle in the right hand, per side: turn (rows) and origin, from the hand bone. As the clips have it, and as a hand really closes round that grip (tools/hero/export.py) */
const CLIP = [{ R: [[.87099, -.48116, -.09934], [.46769, .75005, .46765], [-.1505, -.45378, .87831]], o: [-.02636, -.08579, -.18553] }, { R: [[.86689, -.46739, -.17332], [.47751, .67879, .55788], [-.1431, -.56638, .81162]], o: [-.02241, -.0686, -.11087] }];
export const HELD = [{ R: [[.84635, -.48323, -.22405], [.49395, .55465, .66961], [-.1993, -.6774, .7081]], o: [.01351, -.11805, -.20413] }, { R: [[.84081, -.45267, -.29687], [.50492, .45805, .7316], [-.19519, -.76504, .61368]], o: [.00837, -.0816, -.13683] }];
/** the left hand on the bare handguard, per side (tools/forge/fist.py): in the shoulder it clamps it, thumb over the top; carried across the chest it lies under it, thumb up the left side */
const FORE = [[{ R: [[-.03464, -.99831, -.04652], [.95562, -.01946, -.29398], [.29258, -.05464, .95468]], t: [-.05512, -.00085, -.11635] }, { R: [[-.61551, -.6691, -.41648], [.73054, -.68266, .01707], [-.29573, -.29375, .90898]], t: [-.06904, -.003, -.17181] }], [{ R: [[-.55336, -.8325, -.02727], [.82974, -.5538, .06952], [-.07298, .01584, .99721]], t: [-.04429, -.02208, -.11654] }, { R: [[-.61219, -.68495, -.39506], [.75013, -.66109, -.01623], [-.25005, -.30628, .91852]], t: [-.05791, -.02666, -.15048] }]];
const back = q => Float64Array.of(-q[0], -q[1], -q[2], q[3]), GUN = CLIP.map((h, i) => ({ q: quat(h.R), o: Float64Array.from(h.o), iq: back(quat(HELD[i].R)), no: Float64Array.from(HELD[i].o), h: FORE[i].map(f => quat(f.R)), t: FORE[i].map(f => Float64Array.from(f.t)), z: [.30, .24][i] })), LINE = [-.065, -.007, -.186], ALONG = [-.038, -.003, .100], AL = dot(ALONG, ALONG), LOW = [-.09, -.285, .03], P = v_();
const O = v_(), qR = q_(), qG = q_(), qH = q_(), ua = q_(), fa = q_(), tw = q_(), a1 = q_(), a2 = q_(), pR = v_(), W = v_(), S = v_(), E = v_(), T = v_(), D = v_(), B = v_(), F = v_(), oE = v_(), oT = v_(), oH = v_(), x = v_(), y = v_();
const getQ = (o, a, j) => { for (let i = 0; i < 4; i++) o[i] = a[j * 4 + i]; return o }, getV = (o, a, j) => { for (let i = 0; i < 3; i++) o[i] = a[j * 3 + i]; return o };
/** Bend one arm (upper arm, forearm, its turning half, hand) so that the wrist is at T and the hand is turned as qH. The elbow stays on the side it was, or goes toward `to`. */
function arm(g, p, off, uL, fL, tL, hL, T, qH, to) {
  getV(S, p, uL); getV(E, p, fL); getV(oE, off, fL); getV(oT, off, tL); getV(oH, off, hL); const l1 = len(oE), l2 = len(oT) + len(oH); add(D, T, S, -1); let d = len(D); unit(D); if (d > (l1 + l2) * .995) { d = (l1 + l2) * .995; add(T, S, D, d) }
  const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)); add(x, E, S, -1); { const e = to || x; unit(add(B, e, D, -dot(e, D))) } add(F, add(F, S, D, a), B, h);
  arc(a1, unit(x), unit(add(y, F, S, -1))); mul(ua, a1, getQ(a2, g, uL)); mul(fa, a1, getQ(a2, g, fL)); arc(a1, unit(rot(x, fa, oT)), unit(add(y, T, F, -1))); mul(fa, a1, fa);
  // the forearm takes up the hand's turn along its length
  unit(oH); a2[0] = -fa[0]; a2[1] = -fa[1]; a2[2] = -fa[2]; a2[3] = fa[3]; mul(a2, a2, qH); let w = 2 * Math.atan2(a2[0] * oH[0] + a2[1] * oH[1] + a2[2] * oH[2], a2[3]); if (w > Math.PI) w -= 2 * Math.PI; else if (w < -Math.PI) w += 2 * Math.PI; mul(tw, fa, about(a1, oH, w * .62)); mul(fa, fa, about(a1, oH, w * .2)); add(E, F, rot(x, fa, oT));
  for (let i = 0; i < 4; i++) { g[uL * 4 + i] = ua[i]; g[fL * 4 + i] = fa[i]; g[tL * 4 + i] = tw[i]; g[hL * 4 + i] = qH[i] } for (let i = 0; i < 3; i++) { p[fL * 3 + i] = F[i]; p[tL * 3 + i] = E[i]; p[hL * 3 + i] = T[i] } grasp.twist = w * 57.3; grasp.reach = d / (l1 + l2);
}
/** lying down nobody was captured, so there the rifle comes first and the man goes round it. yaw, pitch: where it points; o: its place from his right shoulder (from his own middle for a crawl, where it lies across his forearms); r, l: where his elbows go; one: only the right hand is on it */
export const LAY = { prone: { yaw: 0, pitch: 0, o: [-.045, .035, -.262], r: [.62, -.78, .05], l: [-.42, -.9, .1] }, supine: { yaw: 0, pitch: .10, o: [-.045, .115, -.255], r: [.75, -.62, .1], l: [-.7, -.7, .1] }, crawl: { yaw: 1.12, pitch: .06, roll: .35, o: [.06, .175, -.36], r: [.6, -.75, .3], one: true, abs: true } }, qL = q_(), O2 = v_();
/** Both hands on the rifle. g: turns, p: places, ix: bone numbers, off: each bone from its parent, s: his size; near: worth bending the arms for; lay, w, aim: how he lies on it, how far he has got into that, and how far up he aims. Returns how much of the left hand is on the gun. */
export function grasp(g, p, ix, off, side, s = 1, near = true, lay = null, w = 1, aim = 0) {
  const G = GUN[side], hL = ix.hdL; getQ(qR, g, ix.hdR); getV(pR, p, ix.hdR); getV(W, p, hL);
  // is the clip holding the rifle at all? It slides its hand along one short line; anywhere else it is busy with something
  rot(x, qR, add(x, W, pR, -1), -1); rot(x, GUN[0].q, add(x, x, GUN[0].o, -1), -1); add(x, x, LINE, -1); const u = Math.min(1, Math.max(0, dot(x, ALONG) / AL)); let k = Math.min(1, Math.max(0, (.115 - len(add(x, x, ALONG, -u))) / .085)); k = k * k * (3 - 2 * k); if (lay) k = lay.one ? k * (1 - w) : k + (1 - k) * w;
  // the rifle stays where the clip has it; the right hand and its arm go to it
  mul(qG, qR, G.q); add(O, pR, rot(x, qR, G.o), 1 / s); if (lay) { const u = (lay.pitch + (lay.abs ? 0 : aim)) / 2; x[0] = 0; x[1] = 1; x[2] = 0; about(a1, x, lay.yaw); x[0] = 1; x[1] = 0; about(a2, x, u * 2); mul(qL, a1, a2); if (lay.roll) { x[0] = 0; x[2] = 1; about(a1, x, lay.roll); mul(qL, qL, a1) } if (lay.abs) for (let i = 0; i < 3; i++) O2[i] = lay.o[i] + (i ? 0 : getV(x, p, ix.chest)[0]) + (i === 2 ? p[ix.chest * 3 + 2] : 0); else add(O2, getV(O2, p, ix.uaR), rot(x, a2, lay.o)); mix(qG, qG, qL, w); for (let i = 0; i < 3; i++) O[i] += (O2[i] - O[i]) * w } mul(qH, qG, G.iq); add(T, O, rot(x, qH, G.no), -1 / s); if (near) arm(g, p, off, ix.uaR, ix.faR, ix.twR, ix.hdR, T, qH, lay && w > .5 ? lay.r : undefined); else { for (let i = 0; i < 4; i++) g[ix.hdR * 4 + i] = qH[i]; for (let i = 0; i < 3; i++) p[ix.hdR * 3 + i] = T[i] }
  if (k < .004 || !near) return k < .004 ? 0 : k; for (let i = 0; i < 3; i++) T[i] = O[i];
  // where his shoulder is behind the rifle says how he carries it
  rot(x, qG, add(x, getV(S, p, ix.uaL), T, -s), -1); let c = Math.min(1, Math.max(0, (G.z - x[2]) / .12)); c *= c * (3 - 2 * c); mix(a1, G.h[0], G.h[1], c); mul(qH, qG, a1); for (let i = 0; i < 3; i++) y[i] = G.t[0][i] + (G.t[1][i] - G.t[0][i]) * c; add(T, T, rot(x, qG, y), 1 / s); if (k < 1) { for (let i = 0; i < 3; i++) T[i] = W[i] + (T[i] - W[i]) * k; mix(qH, getQ(a1, g, hL), qH, k) }
  if (lay && w > .5) for (let i = 0; i < 3; i++) P[i] = lay.l[i]; else add(P, add(P, getV(E, p, ix.faL), S, -1), LOW, k);        // and his elbow hangs
  // an arm that is nearly straight brings its shoulder forward
  getV(D, p, ix.claL); add(B, S, D, -1); add(F, T, S, -1); const far = len(F) - .95 * (len(getV(oE, off, ix.faL)) + len(getV(oT, off, ix.twL)) + len(getV(oH, off, hL)));
  if (far > 0) { unit(F); x[0] = B[1] * F[2] - B[2] * F[1]; x[1] = B[2] * F[0] - B[0] * F[2]; x[2] = B[0] * F[1] - B[1] * F[0]; const l = len(x) || 1, w = Math.min(.3, far / l) * k; about(a1, unit(x), w); getQ(a2, g, ix.claL); mul(a2, a1, a2); for (let i = 0; i < 4; i++) g[ix.claL * 4 + i] = a2[i]; add(S, D, rot(x, a1, B)); for (let i = 0; i < 3; i++) p[ix.uaL * 3 + i] = S[i] }
  arm(g, p, off, ix.uaL, ix.faL, ix.twL, hL, T, qH, P); return k;
}
/** Both hands on the spade grips of a mounted gun: P is where it turns, seen from the man; yaw and pitch are the gun's, less his own. */
const SPADE = [-1, 1].map(m => ({ el: [.62 * m, -.78, .15], t: Float64Array.of(.06869 * m, -.03735, .58255), h: quat([[.87462, .4272 * m, -.22922 * m], [-.38341 * m, .32013, -.86632], [-.29672 * m, .84559, .44378]]) })), qY = q_(), qP = q_(), P_ = v_();
export function clasp(g, p, ix, off, px, py, pz, yaw, pitch, s = 1) {
  P_[0] = px; P_[1] = py; P_[2] = pz; qY[1] = Math.sin(yaw / 2); qY[3] = Math.cos(yaw / 2); qP[0] = Math.sin(pitch / 2); qP[3] = Math.cos(pitch / 2); mul(qG, qY, qP);
  for (let i = 0; i < 2; i++) { const h = SPADE[i]; rot(T, qG, h.t); for (let k = 0; k < 3; k++) T[k] = (P_[k] + T[k]) / s; mul(qH, qG, h.h); if (i) arm(g, p, off, ix.uaR, ix.faR, ix.twR, ix.hdR, T, qH, h.el); else arm(g, p, off, ix.uaL, ix.faL, ix.twL, ix.hdL, T, qH, h.el) }
}
/** One hand of his goes to a place of its own: he reaches for something, or for somebody. T_: where his wrist is to be, in his own space; k: how much of it; to: which way his elbow goes. The hand stays in the line of the forearm */
const T2 = v_(), D0 = v_(), D1 = v_(), qK = q_(), qJ = q_();
export function reachTo(g, p, ix, off, T_, k = 1, left = false, to = null, hd = null, qk = 1) {
  const u = left ? ix.uaL : ix.uaR, f = left ? ix.faL : ix.faR, t = left ? ix.twL : ix.twR, h = left ? ix.hdL : ix.hdR; getV(T2, p, h); getV(D0, p, f); add(D0, T2, D0, -1); for (let i = 0; i < 3; i++) T2[i] += (T_[i] - T2[i]) * k; getQ(qK, g, h); const w = Float64Array.from(T2);
  arm(g, p, off, u, f, t, h, w, qK, to); getV(D1, p, f); add(D1, w, D1, -1); arc(qJ, unit(D0), unit(D1)); mul(qK, qJ, Float64Array.from(qK)); if (hd) mix(qK, Float64Array.from(qK), hd, k * qk); arm(g, p, off, u, f, t, h, w, norm(qK), to)
}
/** how a hand has to be turned for its fingers to point along d and its palm to look along n (both in his own space: x to his right, -z ahead). At rest, measured on the figure: */
export function palm(d, n, left) {
  const base = (a, b) => { a = unit(Float64Array.from(a)); b = Float64Array.from(b); unit(add(b, b, a, -dot(a, b))); return [a, b, [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]] }, m = left ? -1 : 1, a = base([.377 * m, -.518, -.767], [-.7787 * m, -.6248, .039]), b = base(d, n); return quat([0, 1, 2].map(i => [0, 1, 2].map(j => b[0][i] * a[0][j] + b[1][i] * a[1][j] + b[2][i] * a[2][j])));
}
