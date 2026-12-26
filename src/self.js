// Your own body. The sun sees all of it, so you have a shadow that runs when you run; you see its legs when a slide brings them up in front of you, and all of it but the arms and the head when you look down at yourself.
import * as T from 'three'; import * as C from './crowd.js'; import { S } from './state.js'; import * as CI from './callins.js'; import { angd, clamp, lerp } from './util.js';
let b = null, l = null, yaw = 0, ox = 0, oz = .1; const nk = new T.Vector3(); const me = { b: null, l: null, on: false };
const wear = team => { if (b && b.team === team) return; b?.release(); l?.release(); b = new C.Body(team); l = new C.Body(team); b.scale = l.scale = 1; b.shade = l.shade = 1; b.pack = b.nvg = l.pack = l.nvg = false; l.nogun = true; l.gun = false; l.legs = .3; me.b = b; C.self(me) };
/** what the legs are doing: [clip, how fast it runs, blend] */
function gait(p) {
  const v = p.spd; if (p.prone) return p.dive ? ['swim', 1, .12] : p.prA > .3 ? ['crawl', Math.max(.4, v / 1.15), .22] : ['prone', 1, .28]; if (p.flat || p.lie) return ['supine', p.slide ? 1.6 : .25, .16]; if (p.slide) return ['slide', 1.4, .15]; if (p.vlt || p.clb || !p.gnd) return ['run', .25, .15]; const back = p.fwd < -.2 ? -1 : 1;
  if (p.crouch) return v > .5 ? ['crouch_walk', v / 1.07 * back, .22] : ['kneel_aim', 1, .25]; if (v < .5) return [p.ads > .3 || S.clock < p.hot ? 'aim' : 'idle', 1, .25]; if (p.spr > .5) return ['sprint', v / 5.07, .2]; return v > 2.2 ? ['aim_run', v / 2.52 * back, .2] : ['aim_walk', v / 1.36 * back, .2];
}
export function tick(dt, on) {
  const p = S.player; me.on = false; if (!on || !p || !p.alive || p.mnt || CI.fpv || (S.rw && S.rw.st !== 'run')) return; wear(p.team); me.on = true; const [clip, sp, bl] = gait(p), low = p.slK > .01 || p.lieK > .01, down = !low && p.pitch < -.25 && p.gnd && !p.clb && !p.vlt && !p.prone && !(p.prK > .02) && !S.lv?.peace && !S.film && !S.ms?.bare; b.nogun = !!S.ms?.bare; me.l = low || down ? l : null; l.legs = low ? lerp(.30, .06, p.lieK) : 0; l.cut = down;
  if (p.slide) yaw = p.slD; else if (p.lie) { const d = angd(yaw, p.yaw); if (Math.abs(d) > .5) yaw += (d - Math.sign(d) * .5) * clamp(dt * 9, 0, 1) } else yaw += angd(yaw, p.yaw) * clamp(dt * (p.spd > .5 ? 14 : 9), 0, 1);
  const s = Math.sin(yaw), c = Math.cos(yaw), back = low ? 0 : .09; for (const q of [b, l]) { q.pos.set(p.pos.x + s * back, p.pos.y, p.pos.z + c * back); q.yaw = yaw; q.pitch = q === b ? p.pitch : 0; q.play(clip, bl, sp); q.step(dt) }
  // his neck belongs under your eyes, however he happens to stand
  if (down) { const e = S.cam.position; C.joint(l, 'neck', nk); const x = e.x - nk.x, z = e.z - nk.z, r = x * c - z * s, f = x * s + z * c, k = me.dn ? clamp(dt * 6, 0, 1) : 1; ox += (r - ox) * k; oz += (f - oz) * k; const u = oz + .17; l.pos.x += c * ox + s * u; l.pos.z += -s * ox + c * u } me.dn = down
}
