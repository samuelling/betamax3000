// A flashlight with a bent neck, the kind that has hung on a belt since 1944: a stick for the fist, and a lens that looks forward. In the foot of it sits a red glass, and that is what one uses among people who are asleep.
// It sways like everything that is carried (film.js: carry), and so does a cup of soup.
import * as T from 'three'; import { S } from '../state.js'; import { pbr } from '../assets.js'; import { Hands, hold } from '../home/hands.js'; import { MATS } from '../home/stuff.js'; import { uncast } from '../gl.js'; import { merge, Kit } from '../lv/portkit.js'; import { carry } from '../film.js'; import { play } from '../audio.js'; import * as FX from '../fx.js'; import { clamp, lerp, R } from '../util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), PI = Math.PI, at = (g, x, y, z, rx = 0, ry = 0, rz = 0) => g.applyMatrix4(new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz, 'YXZ')), V(1, 1, 1))), turn = (p, n = 40) => new T.LatheGeometry(p.map(([y, r]) => new T.Vector2(Math.max(r, 1e-5), y)), n), a1 = V(), a2 = V(), a3 = V();
const POSE = { rest: [[-.172, -.148, -.390], [6, -8, 6]], run: [[-.180, -.205, -.340], [16, 10, 10]], away: [[-.21, -.62, -.12], [-52, -8, 18]] }, CUP = { rest: [[-.135, -.215, -.430], [0, 12, 0]], run: [[-.145, -.240, -.400], [0, 14, 2]], away: [[-.21, -.64, -.12], [-12, -8, 8]] }; for (const p of [POSE, CUP]) p.film = p.rest;
let M = null; const mats = () => M ||= { od: pbr({ c: [.050, .058, .030], r: .52, spec: .42, still: 1, surf: '{ float a=n3(vO*760.), w=fb3(vO*31.), e=smoothstep(.62,.80,fb3(vO*17.+4.)); s.rough=clamp(s.rough+(a-.5)*.18+w*.10,.2,1.); s.alb*=.72+.5*w; s.alb=mix(s.alb,vec3(.10,.105,.075),e*.45); }' }), rub: pbr({ c: [.016, .016, .017], r: .85, spec: .25, still: 1 }), clip: pbr({ c: [.20, .20, .19], r: .42, m: .8, still: 1 }), lens: pbr({ c: [.5, .5, .48], r: .12, spec: .9, still: 1, e: [0, 0, 0] }) };
/** the thing itself. y: up along the stick, its lens looks along -z */
export function torch() {
  const m = mats(), g = new T.Group(), put = (k, l) => { const e = new T.Mesh(l.length > 1 ? merge(l) : l[0], m[k]); e.frustumCulled = false; g.add(e); return e }, L = [[-.176, 0], [-.176, .0178], [-.172, .0194], [-.158, .0194], [-.156, .0182], [-.150, .0182], [-.148, .0192], [-.136, .0192], [-.134, .0168], [-.010, .0164], [.000, .0186], [.018, .0196], [.040, .0190], [.047, .0168], [.049, .0110], [.0495, 0]];
  const rib = []; for (let i = 0; i < 18; i++) { const a = i / 18 * PI * 2; rib.push(at(new T.BoxGeometry(.0016, .012, .0016), Math.cos(a) * .0194, -.166, Math.sin(a) * .0194, 0, -a)) } put('od', [turn(L), ...rib, at(new T.CylinderGeometry(.0205, .0190, .030, 40), 0, .026, -.020, PI / 2), at(new T.CylinderGeometry(.0262, .0208, .014, 44), 0, .026, -.040, -PI / 2), at(turn([[0, .0262], [.010, .0268], [.0115, .0258], [.0115, .0226], [.004, .0220]], 44), 0, .026, -.046, -PI / 2), at(new T.BoxGeometry(.012, .020, .006), 0, .020, .0205)]);
  put('rub', [at(new T.CylinderGeometry(.0052, .0052, .004, 18), 0, .024, .0245, PI / 2), at(turn([[-.1525, .0189], [-.1535, .0197], [-.1545, .0189]], 40), 0, 0, 0)]); put('clip', [at(new T.BoxGeometry(.011, .096, .0014), 0, -.022, .0232, -.03), at(new T.BoxGeometry(.011, .0014, .008), 0, .026, .0200), at(new T.TorusGeometry(.0085, .0011, 8, 24), 0, -.186, 0)]);
  g.lens = put('lens', [at(new T.CircleGeometry(.0226, 40), 0, .026, -.0545, 0, PI)]); return g
}
let C = null; /** a white mug with a blue line round it, and what is in it */
export function mug() {
  C ||= { china: pbr({ c: [.62, .60, .54], r: .16, spec: .8, still: 1, surf: '{ float y=vO.y; s.alb=mix(s.alb,vec3(.03,.07,.20),step(.076,y)*step(y,.081)*step(.036,length(vO.xz))); s.alb*=.86+.2*fb3(vO*40.); }' }), soup: pbr({ c: [.16, .095, .030], r: .10, spec: .8, still: 1, surf: 's.alb=mix(s.alb,vec3(.035,.075,.020),smoothstep(.52,.60,fb3(vO*150.))); s.alb=mix(s.alb,vec3(.30,.10,.03),smoothstep(.66,.70,fb3(vO*120.+9.)));' }) };
  const g = new T.Group(), a = new T.Mesh(turn([[0, 0], [0, .030], [.003, .0345], [.010, .0385], [.090, .0405], [.0930, .0400], [.0925, .0380], [.082, .0372], [.012, .0350], [.008, .030], [.007, 0]], 44), C.china), h = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([V(0, .0665, .038), V(0, .0690, .056), V(0, .0520, .0685), V(0, .029, .063), V(0, .017, .038)]), 26, .0056, 10), C.china), s = new T.Mesh(at(new T.CircleGeometry(.0370, 36), 0, .080, 0, -PI / 2), C.soup); for (const e of [a, h, s]) { e.frustumCulled = false; g.add(e) } return g
}
/** something in your own left hand while you walk about: the thing, and the bare hand that holds it. grip(body): the hold, in front of your eyes (home/hands.js) */
class Held {
  constructor(view, pose, grip) { Object.assign(this, { view, pose, grip, a: 0, on: false, f: null, stow: 1, kick: 0, t: 0, p: V(...pose.away[0]), q: new T.Quaternion(), vv: V(), g: new T.Group(), rt: new T.Group() }); this.rt.add(this.g) }
  get h() { if (!this.h_ && MATS.skin) { const h = this.h_ = new Hands(this.rt), a = h.L; h.floor = -9; h.eye = V(); h.reach = 0; for (const e of [h.L, h.R]) { e.sh.set(-e.m * .20, -.27, .05); e.w.set(-e.m * .3, -.6, .1) } a.to(() => this.grip(this.g), .01, 0) } return this.h_ }
  hand(view, dt, s) { this.t += dt; const st = carry(this, this.g, dt, s, this.pose), h = this.h; this.g.visible = !(s.hold && st > .96); if (h) { h.off = !this.g.visible; h.tick(Math.max(dt, 1e-4)) } }
  take() { this.stow = 1; this.p.set(...this.pose.away[0]); this.view.carries(this); this.view.root.remove(this.g); this.rt.add(this.g); this.view.root.add(this.rt); return this }
  drop() { this.view.carries(null); this.view.root.remove(this.rt) }
  off() { this.view.root.remove(this.rt); this.rt.traverse(m => { if (m.isMesh) uncast(m) }) }
}
const on = (g, x, y, z) => V(x, y, z).applyQuaternion(g.quaternion).add(g.position), way = (g, x, y, z) => V(x, y, z).applyQuaternion(g.quaternion);
/** the cup, by its handle */
export class Cup extends Held { constructor(view) { super(view, CUP, g => hold.grip(1, on(g, 0, .050, .061), way(g, 0, 1, 0), way(g, .55, 0, -.83), .024)); const m = this.m = mug(); this.g.add(m) } tick(dt) { const c = S.cam; if ((this.st = (this.st || 0) - dt) < 0) { this.st = .16; a1.set(-.13, -.20, -.52).applyMatrix4(c.matrixWorld); FX.puff('dust', a1.x, a1.y, a1.z, { life: R.r(.7, 1.2), size: [.012, .05], col: [.6, .6, .6], vel: [R.r(-.03, .03), R.r(.08, .16), R.r(-.03, .03)], drag: .5, grav: -.02, alpha: .10 }) } } }
/** the light. own: what lv/school/torch.js is to do with it. red: the red glass is over it */
export class Flash extends Held {
  constructor(view) { super(view, POSE, g => hold.grip(1, on(g, 0, -.066, 0), way(g, 0, 1, 0), way(g, .40, 0, -.92), .031)); const m = this.m = torch(); this.g.add(m); this.lit = 0; this.red = false; this.rk = 0; this.d = V(0, 0, -1); this.own = { p: V(), d: V(0, 0, -1), k: 0, cos: .905, e: 11, c: [1, .92, .78], fw: .36 } }
  light(on, quiet) { if (on === this.lit > 0) return; this.lit = on ? 1 : 0; if (!quiet) play('switch', -6, on ? 1 : .92) }
  glass(on) { if (on === this.red) return; this.red = on; play('switch', -9, on ? 1.35 : 1.2) }
  tick(dt) {
    const o = this.own, c = S.cam, e = c.matrixWorld.elements, k = 1 - Math.exp(-dt * 26); o.k = lerp(o.k, this.lit, k); this.rk = lerp(this.rk, this.red ? 1 : 0, 1 - Math.exp(-dt * 18)); a1.set(-e[8], -e[9], -e[10]); /* it follows your eyes, a little late */ this.d.lerp(a1, 1 - Math.exp(-dt * 15)).normalize(); o.d.copy(this.d); if (!this.held) { a2.set(e[0], e[1], e[2]); a3.set(e[4], e[5], e[6]); o.p.set(e[12], e[13], e[14]).addScaledVector(a2, -.14).addScaledVector(a3, -.13).addScaledVector(a1, .22) }
    const r = this.rk; o.e = lerp(11, 6, r); o.c[0] = lerp(1, 1, r); o.c[1] = lerp(.92, .055, r); o.c[2] = lerp(.78, .022, r); o.cos = lerp(.905, .88, r); const g = 16 * o.k; mats().lens.uniforms.em.value.set(g, g * lerp(.94, .05, r), g * lerp(.82, .02, r))
  }
}
void Kit; void clamp;
