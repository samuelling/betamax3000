// Night vision. Flip it down and there is a wood where there was nothing; look into a torch with it on and there is nothing where there was a wood. The picture itself is made in the last pass (gl.js, nv).
import { S } from '../state.js'; import { play } from '../audio.js'; import * as FX from '../fx.js'; import { clamp, lerp } from '../util.js';
/** a lamp that stays lit as long as somebody asks for it every frame, however long a frame is. h: whoever holds it */
export const lamp = (h, x, y, z, c, e, r) => { let l = h.l; if (e <= 0) { if (l?.by === h) l.t = 0; h.l = null; return } if (l?.by !== h) { l = h.l = FX.light(x, y, z, c, e, r, 1); if (!l) return; l.by = h } Object.assign(l, { x, y, z, c, e, r, t: 1, dur: 1 }) };
export class Goggles {
  constructor(gain = 10, ir = 2.6) { this.gain = gain; this.ir = ir; this.on = false; this.a = 0; this.t = 9; this.glare = 0; S.pipe.fx.nv = { on: 0, gain, glare: 0, grey: 0 } }
  flip(on = !this.on, quiet) { if (on === this.on) return; this.on = on; this.t = 0; if (!quiet) play(on ? 'nv_on' : 'nv_off', -7); else { this.a = +on; this.t = 9 } }
  /** light: how hard something is shining into them, 0 to 1 and more */
  tick(dt, light = 0) {
    this.t += dt; const f = S.pipe.fx, t = this.t; this.a = this.on ? clamp((t - .16) / .55, 0, 1) : t < .12 ? 1 : 0; this.glare = lerp(this.glare, light, 1 - Math.exp(-dt * (light > this.glare ? 16 : 3.2)));
    f.nv.on = this.a > 0 ? 1 : 0; f.nv.gain = this.gain * (this.on ? .10 + .90 * this.a * this.a : 1); f.nv.glare = clamp(this.glare, 0, 1.4); /* the thing itself goes past your eyes */ this.dip = clamp(1 - Math.abs(t - .14) / .12, 0, 1); if (this.dip > 0 || this.fd) { f.fade = this.dip * .97; this.fd = this.dip > 0 }
    /* a lamp of their own over the brow, which nobody can see who has none: what is near stands out, what is far sinks away */ { const e = S.cam.matrixWorld.elements; lamp(this, e[12] + e[8] * 1.1 + e[4] * .5, e[13] + e[9] * 1.1 + .6, e[14] + e[10] * 1.1 + e[6] * .5, [1, 1, 1], this.a > .02 ? this.ir * this.a / (1 + 2 * this.glare) : 0, 19) }
  }
  off() { S.pipe.fx.nv = null; lamp(this, 0, 0, 0, null, 0) }
}
