// Looking through glass. The eye comes up behind the scope, the picture opens, and then there is only breath: hold it and the cross stands still, for as long as you have air.
// The reticle is marked in thousandths of the distance (mils) and true at every magnification: a round that falls 40 cm at 200 metres is two marks low.
import * as T from 'three'; import { S } from './state.js'; import * as M from './men.js'; import { ray, hit, topAt } from './world.js'; import { height } from './terrain.js'; import { play } from './audio.js'; import { clamp, lerp, move, sstep, rad, R, TAU } from './util.js'; import { fall } from './shots.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), OPEN = .72, RING = .0196, EZ = .1516, AIR = 5.2, o = V(), d = V(), c = V();
export const init = p => Object.assign(p, { zi: 1, zm: 8, air: AIR, puff: 0, hold: 0, gasp: false, rest: false, restK: 0, rng: 0, rngOn: false, D: 150, swx: 0, swy: 0, thump: 0, rt_: 0 });
export const on = (p, w) => !!w.scope && p.ads > OPEN && p.alive && !p.mnt;
/** the mouse wheel, or the switch key, turns the magnification ring */
export function ring(p, w, by) { const n = w.scope.z.length, i = by ? clamp(p.zi + by, 0, n - 1) : (p.zi + 1) % n; if (i !== p.zi) { p.zi = i; play('zoom', -14, 1 + i * .06) } }
/** how much narrower the view is: the tangent of half the angle, against the open eye */
export const zoom = (p, w, e) => !w.scope ? lerp(1, w.zoom, e) : e > OPEN ? 1 / p.zm : lerp(1, w.zoom, e / OPEN);
/** Something to lean on: a wall, a sill, a sandbag, the lip of the ground, a little below the eye. */
function lean(p) { const ey = p.pos.y + p.eh, fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw); for (const s of [.45, .65, .85, 1.05]) { const x = p.pos.x + fx * s, z = p.pos.z + fz * s, t = topAt(x, z, p.pos.y + .25, ey + .02); if (t === -1) return false; if (t !== null && t > ey - .62) return true; if (height(x, z) > ey - .55 && height(x, z) < ey - .04) return true } return false }
/** said once or twice, the first times you look through one */
function lesson(p, dt) { const n = S.set.glass || 0; if (p.taught || n > 2) return; p.lookT = (p.lookT || 0) + dt; if (p.lookT < .5) return; p.taught = true; S.set.glass = n + 1; const t = S.touch ? 'Keep still and your breath steadies by itself. The amber mark is where the round will land' : 'Hold <em>Shift</em> to hold your breath. The amber mark is where the round will land. The wheel changes the magnification'; S.rw ? S.rw.osd.teach(t, 9) : S.hud.feed(t.replace(/<[^>]+>/g, '')) }
export function tick(p, dt, I, w, e) {
  const sc = w.scope, open = sc && e > OPEN; if (!sc || p.ads < .05) { p.hold = 0; p.swx = p.swy = 0; p.rest = false } p.zm = open ? lerp(p.zm, sc.z[Math.min(p.zi, sc.z.length - 1)], clamp(dt * 16, 0, 1)) : sc ? sc.z[Math.min(p.zi, sc.z.length - 1)] : 1;
  if (open) lesson(p, dt); if (sc && p.ads > .3) {
    if ((p.rt_ -= dt) <= 0) { p.rt_ = .12; const was = p.rest; p.rest = p.spd < .4 && (p.lie || p.flat || lean(p)); if (p.rest && !was) play('bipod', -10, R.r(.96, 1.04)) }
    // breath: held while the run key is down, five seconds of it; run dry and you are the worse for it for a while
    const want = open && (I.run || (I.touch && p.air > .4)) && !p.gasp && p.air > 0; if (want && p.hold < .02) play('breath_in', -8, R.r(.96, 1.04)); const h0 = p.hold; p.hold = move(p.hold, want ? 1 : 0, dt * (want ? 4.5 : 2.6)); if (want) { p.air -= dt * (p.rest ? .6 : 1); if (p.air <= 0) { p.air = 0; p.gasp = true; play('breath_out', -4, .94) } } else { if (h0 > .9 && !p.gasp) play('breath_out', -12); p.air = Math.min(AIR, p.air + dt * (p.gasp ? 1.1 : 1.7)); if (p.air > AIR * .7) p.gasp = false }
    if (p.hold > .8 && (p.thump -= dt) <= 0) { p.thump = lerp(.62, .95, p.air / AIR); play('heart', -13 - p.air) }
    const t = S.clock, sit = p.rest ? .20 : p.crouch ? .52 : 1, mv = 1 + Math.min(2.6, p.spd * .9), a = .0040 * sc.sway * sit * mv * (1 - .94 * p.hold) * (p.gasp ? 1.9 : 1) * (I.touch ? .5 : 1) * clamp((p.ads - .3) / .4, 0, 1) * [.6, 1, 1.15][S.set.diff ?? 1] * (1 + p.sup * 1.6);
    p.swx = a * (Math.sin(t * .83) + .52 * Math.sin(t * 1.71 + 1.3) + .20 * Math.sin(t * 4.3)); p.swy = a * (.62 * Math.sin(t * 1.07 + .6) + .42 * Math.sin(t * 2.03) + .95 * Math.sin(t * (p.gasp ? 3.1 : 1.52)));
  } else { p.air = Math.min(AIR, p.air + dt * 1.5); if (p.air > AIR * .7) p.gasp = false }
}
/** after the camera is where it will be: how far off is what the cross is on; what the picture and everything with levels of detail need to know */
export function after(p, dt, w, e, view) {
  const fx = S.pipe.fx, cam = S.cam; if (!on(p, w)) { S.scope = null; if (w.scope && e > .56) overlay(p, w, e, view, fx); else fx.scope = null; p.rngOn = false; return }
  const m = cam.matrixWorld.elements; o.copy(cam.position); d.set(-m[8], -m[9], -m[10]); let r = ray(o, d, 1400) ? hit.t : 0; for (const s of S.rw ? M.list : M.teams[1 - p.team]) { const q = p.test(o, d, s, r || 1400); if (q) r = q[0] } p.rngOn = r > 0; if (r) p.rng = r;
  const want = r ? clamp(r, 8, 420) : 260; p.D = p.fresh ? lerp(p.D, want, 1 - Math.exp(-dt * 9)) : want; p.fresh = true; const s = S.scope ||= { p: V(), D: 0, z: 1 }; s.D = p.D; s.z = p.zm; s.p.copy(d).multiplyScalar(p.D).add(o); overlay(p, w, e, view, fx);
}
function overlay(p, w, e, view, fx) {
  const g = view.gun, tan = Math.tan(rad(p.vfov) / 2), asp = S.cam.aspect, s = fx.scope ||= {}; c.set(0, w.scope.y, EZ).applyMatrix4(g.matrix); const z = -c.z, x = c.x / z / (2 * tan), y = c.y / z / (2 * tan); s.x = .5 + x / asp; s.y = .5 + y; s.r = RING / z / (2 * tan); s.k = (.0236 / (z - .0078)) / (RING / z); s.a = sstep(.58, OPEN, e); s.open = sstep(OPEN + .02, .92, e); s.sx = clamp(x / s.r * 1.6, -.8, .8); s.sy = clamp(y / s.r * 1.6, -.8, .8); const hz = S.lv?.haze0 ?? (S.lv?.lamps || S.lv?.wet ? 0 : 1); s.haze = hz * .00030 * clamp((p.D - 60) / 240, 0, 1) * p.zm / 8;
}
export const off = () => { S.scope = null; if (S.pipe) S.pipe.fx.scope = null };
/** the glass as you see it */
export function draw(x, W, H, p) {
  const s = S.pipe.fx.scope, w = p.w[p.cur]; if (!s || !S.scope) return; const a = s.open, X = W / 2, Y = H / 2, cx = s.x * W, cy = (1 - s.y) * H, Rr = s.r * H * .985, mil = .001 / (2 * Math.tan(rad(S.cam.fov) / 2)) * H, lit = S.lv?.lamps || S.lv?.dark, k = clamp(H / 900, .6, 1.5); if (a < .02) return;
  x.save(); x.globalAlpha = a; x.beginPath(); x.arc(cx, cy, Rr, 0, TAU); x.clip(); const ink = lit ? 'rgba(255,74,40,.92)' : 'rgba(8,9,8,.94)', thin = Math.max(1, .055 * mil), ln = (a, b, c_, e_, w_) => { x.lineWidth = w_; x.beginPath(); x.moveTo(a, b); x.lineTo(c_, e_); x.stroke() }; x.strokeStyle = ink; x.lineCap = 'butt';
  const far = Rr * 1.3, gap = Math.max(5, .5 * mil), post = Math.max(10 * mil, Rr * .62), fat = Math.max(4 * k, .34 * mil); for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { ln(X + i * gap, Y + j * gap, X + i * far, Y + j * far, thin); if (j !== -1) ln(X + i * post, Y + j * post, X + i * far, Y + j * far, fat) }
  const st = mil < 4.2 ? 2 : 1; x.fillStyle = ink; x.font = `${Math.round(clamp(mil * 1.25, 9, 16))}px "Barlow Condensed",sans-serif`; x.textBaseline = 'middle'; for (let i = st; i * mil < post && i <= 20; i += st) { const l = (i % 5 ? .26 : .48) * Math.max(mil, 7), q = i * mil; ln(X + q, Y - l, X + q, Y + l, thin); ln(X - q, Y - l, X - q, Y + l, thin); ln(X - l, Y + q, X + l, Y + q, thin); if (i <= 10) ln(X - l, Y - q, X + l, Y - q, thin); if (i % (mil < 7 ? 4 : 2) === 0) { x.textAlign = 'left'; x.fillText(i, X + l + 4, Y + q) } }
  x.fillStyle = '#ff3b22'; x.beginPath(); x.arc(X, Y, Math.max(1.5, .10 * mil), 0, TAU); x.fill();
  // hold your breath and the rangefinder works out where the round will be when it gets there
  const f = p.rngOn && p.rng > 12 ? fall(w, p.rng) : null; if (f && p.hold > .3 && (S.set.diff ?? 1) < 2) { const y = Y + f.drop / p.rng * 1000 * mil, b = clamp((p.hold - .3) / .5, 0, 1) * a, l = 6.5 * k; x.globalAlpha = b; x.strokeStyle = '#ffc24a'; x.fillStyle = '#ffc24a'; x.lineWidth = 2; x.beginPath(); x.moveTo(X - l, y + l * .8); x.lineTo(X, y); x.lineTo(X + l, y + l * .8); x.stroke(); for (const v of [1.5, 4.6]) { const q = v * f.t / p.rng * 1000 * mil; for (const i of [-1, 1]) { x.beginPath(); x.arc(X + i * q, y, 1.9 * k, 0, TAU); x.fill() } } x.globalAlpha = a }
  x.restore(); x.save(); x.globalAlpha = a * .95; x.font = `${Math.round(24 * k)}px VT323,monospace`; x.textBaseline = 'alphabetic'; x.shadowColor = 'rgba(0,0,0,.9)'; x.shadowBlur = 5; x.fillStyle = '#ffc24a'; const by = cy + Rr * .72, bx = Rr * .40; x.textAlign = 'right'; x.fillText(p.rngOn ? Math.round(p.rng) + ' m' : '--- m', cx + bx, by); x.textAlign = 'left'; x.fillText((p.zm < 9.5 ? p.zm.toFixed(p.zm % 1 > .05 && p.zm % 1 < .95 ? 1 : 0) : Math.round(p.zm)) + '×', cx - bx, by); if (p.rest) { x.textAlign = 'center'; x.fillText('STEADY', cx, by + 24 * k) }
  const q = p.air / AIR; if (q < .99 || p.hold > .05) { x.lineCap = 'round'; x.shadowBlur = 0; x.lineWidth = 5 * k; x.strokeStyle = 'rgba(0,0,0,.4)'; x.beginPath(); x.arc(cx, cy, Rr * .90, Math.PI - .42, Math.PI + .42); x.stroke(); x.lineWidth = 3 * k; x.strokeStyle = p.gasp ? '#ff5a3a' : '#ffc24a'; x.beginPath(); x.arc(cx, cy, Rr * .90, Math.PI + .42 - .84 * q, Math.PI + .42); x.stroke() } x.restore();
}
