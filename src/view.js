// What you see of yourself: the weapon, its working parts, both arms, and everything the hands do (reload, throw, press, swap).
// Weapon space is metres, muzzle -Z, up +Y. Keys are in seconds. Gun tracks are [t, x, y, z] metres and degrees, on top of the held pose.
import * as T from 'three'; import { S } from './state.js'; import { A, prims } from './assets.js'; import { Arm, Hold, initHands, grip, mirror, follow, track, regrip } from './hands.js'; import { play } from './audio.js'; import { clamp, lerp, move, rad, sstep, R } from './util.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Qn = () => new T.Quaternion(), eul = (x, y, z) => Qn().setFromEuler(new T.Euler(rad(x), rad(y), rad(z), 'YXZ'));
const K = (t, g, f, o, s = 1) => ({ t, g, f, o, s });                       // hand key: time, grip, what it is attached to, nudge, stop here
const POUCH = [-.10, -.46, .15];
export const RELOAD = {
  m7: {                                                                  // magazine comes out in the hand, a fresh one goes in, palm slaps it home
    T: 2.12, ammo: 1.36, gp: [[0, 0, 0, 0], [.26, -.030, .058, .02], [.38, -.030, .046, .02], [.52, -.032, .062, .02], [1.14, -.036, .066, .02], [1.29, -.036, .062, .02], [1.35, -.034, .082, .012], [1.44, -.032, .066, .02], [1.55, -.030, .060, .02], [1.60, -.028, .076, .014], [1.74, -.018, .044, .01], [2.05, 0, 0, 0]], gr: [[0, 0, 0, 0], [.26, 10, 17, -30], [.38, 7, 17, -32], [.52, 12, 18, -30], [1.14, 13, 19, -32], [1.29, 12, 19, -32], [1.35, 17, 18, -31], [1.44, 12, 17, -30], [1.55, 11, 15, -27], [1.60, 16, 14, -25], [1.74, 7, 8, -14], [2.05, 0, 0, 0]],
    mp: [[0, 0, 0, 0], [.33, 0, 0, 0, 1], [.42, 0, -.030, .003], [.60, -.03, -.21, .05], [.78, ...POUCH, 1], [.98, ...POUCH, 1], [1.20, -.010, -.120, .018], [1.28, 0, -.050, .002, 1], [1.34, 0, 0, 0, 1], [9, 0, 0, 0]], mr: [[0, 0, 0, 0], [.42, 0, 0, 0, 1], [.60, 14, 0, -16], [.78, 24, 0, -30, 1], [.98, 24, 0, -26, 1], [1.20, 7, 0, -5], [1.28, 0, 0, 0, 1], [9, 0, 0, 0]],
    left: [K(0, 'm7_fore', 'gun'), K(.29, 'm7_mag', 'mag'), K(1.37, 'm7_mag', 'mag'), K(1.50, 'm7_tap', 'gun', [-.01, -.055, .004]), K(1.575, 'm7_tap', 'gun', [0, 0, 0]), K(1.64, 'm7_tap', 'gun', [0, -.014, 0]), K(2.06, 'm7_fore', 'gun')], ev: [[.33, 'mag_out'], [.34, 'press'], [1.33, 'mag_in'], [1.575, 'slap']]
  },
  m7e: {                                                                 // empty: it drops free, and the thumb sends the bolt home
    T: 2.18, ammo: 1.20, drop: .17, bolt: 1.60, gp: [[0, 0, 0, 0], [.16, -.020, .040, .015], [.30, -.030, .060, .02], [.96, -.036, .066, .02], [1.10, -.036, .062, .02], [1.17, -.034, .083, .012], [1.27, -.032, .066, .02], [1.52, -.030, .062, .02], [1.62, -.030, .056, .034], [1.74, -.020, .046, .012], [2.12, 0, 0, 0]], gr: [[0, 0, 0, 0], [.16, 8, 10, -36], [.30, 11, 17, -30], [.96, 13, 19, -32], [1.10, 12, 19, -32], [1.17, 17, 18, -31], [1.27, 12, 17, -30], [1.52, 11, 17, -26], [1.62, 14, 16, -25], [1.74, 8, 9, -15], [2.12, 0, 0, 0]],
    mp: [[0, ...POUCH, 1], [.80, ...POUCH, 1], [1.02, -.010, -.120, .018], [1.10, 0, -.050, .002, 1], [1.16, 0, 0, 0, 1], [9, 0, 0, 0]], mr: [[0, 24, 0, -26, 1], [.80, 24, 0, -26, 1], [1.02, 7, 0, -5], [1.10, 0, 0, 0, 1], [9, 0, 0, 0]],
    left: [K(0, 'm7_fore', 'gun'), K(.08, 'm7_fore', 'gun'), K(.46, 'm7_mag', 'mag'), K(1.20, 'm7_mag', 'mag'), K(1.47, 'm7_bolt', 'gun', [-.012, 0, .004]), K(1.59, 'm7_bolt', 'gun', [.001, 0, 0]), K(1.68, 'm7_bolt', 'gun', [0, 0, 0]), K(2.12, 'm7_fore', 'gun')], ev: [[.13, 'press'], [.15, 'mag_out'], [1.15, 'mag_in'], [1.60, 'bolt']]
  },
  m18: {
    T: 1.62, ammo: 1.0, drop: .15, gp: [[0, 0, 0, 0], [.16, -.012, .034, .06], [.34, -.020, .050, .09], [.86, -.022, .052, .09], [.98, -.022, .048, .09], [1.03, -.020, .066, .085], [1.14, -.014, .040, .06], [1.52, 0, 0, 0]], gr: [[0, 0, 0, 0], [.16, 10, 12, -16], [.34, 16, 22, -22], [.86, 17, 23, -23], [.98, 15, 22, -22], [1.03, 22, 20, -20], [1.14, 12, 12, -12], [1.52, 0, 0, 0]],
    mp: [[0, -.08, -.34, .10, 1], [.58, -.08, -.34, .10, 1], [.80, -.006, -.125, .048], [.90, 0, -.052, .017, 1], [1.02, 0, 0, 0, 1], [9, 0, 0, 0]], mr: [[0, 20, 0, -24, 1], [.58, 20, 0, -24, 1], [.80, 4, 0, -4], [.90, 0, 0, 0, 1], [9, 0, 0, 0]],
    left: [K(0, 'p_sup', 'gun'), K(.38, 'p_mag', 'mag'), K(.92, 'p_mag', 'mag'), K(1.02, 'p_tap', 'gun', [0, 0, 0]), K(1.10, 'p_tap', 'gun', [0, -.012, .004]), K(1.50, 'p_sup', 'gun')], ev: [[.10, 'press'], [.12, 'mag_out'], [1.01, 'mag_in']]
  }
};
RELOAD.m18e = { ...RELOAD.m18, bolt: 1.24, ev: [...RELOAD.m18.ev, [1.24, 'bolt']] };
/** throw: the left hand fetches a grenade, shows it, winds up, lets go. frag keys: where the grenade itself is, in front of the eyes. */
const F = (t, p, r, s, g = 'f_hold') => ({ t, g, f: 'frag', p, r, s });
export const THROW = { T: 1.20, go: .66, left: [K(0, 'left', 'gun'), F(.20, [-.24, -.44, -.24], [0, 20, 0], 1), F(.40, [-.125, -.100, -.40], [-6, 24, 10], 0), F(.47, [-.135, -.085, -.385], [6, 26, 12], 0), F(.58, [-.26, .010, -.27], [74, 48, 6], 1), F(.67, [-.085, .085, -.50], [40, 34, -22], 0), F(.80, [.015, -.120, -.55], [-24, 2, -66], 0, 'f_open'), F(.93, [-.06, -.30, -.42], [-20, 8, -50], 0, 'f_open'), K(1.18, 'left', 'gun')], gp: [[0, 0, 0, 0], [.24, .022, -.038, .03], [.52, .026, -.046, .04], [.68, .012, -.062, .01], [.84, .018, -.040, .02], [1.12, 0, 0, 0]], gr: [[0, 0, 0, 0], [.24, -5, 9, -13], [.52, -3, 14, -18], [.68, -9, 4, -14], [.84, -4, 6, -10], [1.12, 0, 0, 0]] };
const SET = { m7: ['m7_safe', 'm7_trig', 'm7_pull', 'm7_fore'], m18: ['p_safe', 'p_trig', 'p_pull', 'p_sup'], at4: ['a_hold', 'a_hold', 'a_press', 'a_fore'] };
const ELBOW = { m7: [[.31, -.44, .06], [.34, -.50, -.20]], m18: [[.30, -.44, -.02], [.30, -.46, -.02]], at4: [[.44, -.36, .02], [.30, -.52, -.28]] };
const _p = V(), _q = Qn(), gP = V(), gQ = Qn(), mP = V(), mQ = Qn();
const turn = (g, c, ax, a) => { g.quaternion.setFromAxisAngle(ax, a); g.position.copy(c).sub(V().copy(c).applyQuaternion(g.quaternion)) }, X = V(1, 0, 0), Z = V(0, 0, 1);
export class View {
  constructor(pipe) {
    initHands(); const open = grip('f_hold'), fo = new Hold().copy(open); for (let i = 0; i < 21; i++) fo.a[i] = i < 5 ? open.a[i] * .5 : (i - 5) % 4 ? open.a[i] * .32 : open.a[i] * 1.6; this.fo = fo;
    this.root = new T.Group(); pipe.vm.add(this.root); this.gun = new T.Group(); this.root.add(this.gun); this.g = {}; this.right = new Arm(this.root, 1); this.left = new Arm(this.root, -1); this.falls = []; this.trig = 0; this.pull = 0; this.lock = 0; this.dust = 0; this.prs = 0; this.nade = 0; this.id = 'm7'; this.back = 0;
    const add = (id, sub, filt) => { const g = new T.Group(), parts = {}; for (const p of prims(id, 0)) { if (filt && !filt(p)) continue; let q = parts[p.part]; if (!q) { q = parts[p.part] = new T.Group(); g.add(q) } const m = new T.Mesh(p.geo, sub ? A.mats[id + ':hand'] : p.mat); m.frustumCulled = false; q.add(m) } g.parts = parts; return g };
    const r = this.g.m7 = add('spear', 0, p => !/glass|point_em/.test(p.name)); this.gun.add(r); this.gun.add(this.g.m18 = add('pistol', 1)); this.gun.add(this.g.at4 = add('at4', 1)); this.frag = add('frag', 1); this.root.add(this.frag); this.frag.visible = false; if (this.frag.parts.pin) this.frag.parts.pin.visible = false;
    const a4 = this.g.at4.parts; if (a4.pin) a4.pin.visible = false; a4.fcov.position.z = -.024; a4.rcov.position.z = -.030;
    const gl = A.models.spear.prims.find(p => /glass/.test(p.mat)).lods[0].boundingBox, c = gl.getCenter(V()), s = gl.getSize(V()); this.sight = c.clone(); const ret = new T.Mesh(new T.PlaneGeometry(s.x * 1.02, s.y * 1.02), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { gi: { value: new T.Matrix3() }, on: { value: 1 } }, vertexShader: 'varying vec3 w; varying vec2 u; void main(){ u=uv*2.-1.; vec4 q=modelMatrix*vec4(position,1.); w=q.xyz; gl_Position=projectionMatrix*viewMatrix*q; }', fragmentShader: 'uniform mat3 gi; varying vec3 w; varying vec2 u; void main(){ vec2 q=abs(u); float e=1.-smoothstep(.90,1.,pow(pow(q.x,6.)+pow(q.y,6.),1./6.)); vec3 d=gi*normalize(w-cameraPosition); vec2 a=d.xy/-d.z; float r=length(a),px=max(fwidth(r),1e-5); float ring=smoothstep(px*1.5,0.,abs(r-.0125)-.00055); float dt=smoothstep(px*1.2,0.,r-.0009); vec2 b=abs(a); float tk=(smoothstep(px,0.,min(b.x,b.y)-.0005))*step(.0125,r)*step(r,.0155); float k=clamp(ring+dt+tk,0.,1.); gl_FragColor=vec4(vec3(5.,.16,.07)*k*e+vec3(.004,.006,.008),.055*e+k*e*.5); }' })); ret.position.copy(c); r.add(ret); this.ret = ret;
    const mid = (id, k) => { const b = A.models[id].parts[k]; return V((b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2) }; this.mc = { m7: mid('spear', 'mag'), m18: mid('pistol', 'mag') }; this.show('m7');
  }
  show(id) { this.id = id; for (const k in this.g) this.g[k].visible = k === id }
  /** something let go of: it leaves the hands and falls out of sight */
  fall(o, v, w, life = .7) { this.root.add(o); this.falls.push({ o, v, w, t: life }) }
  dropMag() { const g = this.g[this.id], m = g.parts.mag, o = new T.Group(), c = this.mc[this.id]; for (const k of m.children) { const n = new T.Mesh(k.geometry, k.material); n.frustumCulled = false; n.position.copy(k.position).sub(c); o.add(n) } o.position.copy(c).applyQuaternion(this.gun.quaternion).add(this.gun.position); o.quaternion.copy(this.gun.quaternion); const d = V(0, -1, this.id === 'm18' ? .33 : .05).applyQuaternion(o.quaternion); this.fall(o, d.multiplyScalar(.9).add(V(-.12, 0, 0)), V(R.r(1, 3), R.r(-1, 1), R.r(-4, -1))) }
  /** place one hand key in the left arm's space */
  place(k, h) {
    if (k.f === 'frag') { const g = k.g === 'f_open' ? this.fo : grip(k.g); mirror(V(...k.p), eul(...k.r), mP, mQ); h.p.copy(g.p).applyQuaternion(mQ).add(mP); h.q.copy(mQ).multiply(g.q); h.a.set(g.a); return }
    const g = grip(k.g === 'left' ? SET[this.id][3] : k.g); h.p.copy(g.p); h.q.copy(g.q); h.a.set(g.a); if (k.f === 'mag') { const m = this.g[this.id].parts.mag; mirror(m.position, m.quaternion, mP, mQ); h.p.applyQuaternion(mQ).add(mP); h.q.premultiply(mQ) } if (k.o) { h.p.x -= k.o[0]; h.p.y += k.o[1]; h.p.z += k.o[2] } h.p.applyQuaternion(gQ).add(gP); h.q.premultiply(gQ);
  }
  /** s: { p, r (gun pose), w, id, rel (seconds into a reload, or -1), kind, nade (seconds into a throw, or -1), ready, firing, cool, spr, empty } */
  update(dt, s) {
    const g = this.g[this.id], P = g.parts, id = this.id, time = S.clock, rl = s.rel >= 0 ? RELOAD[s.kind] : null, th = s.nade >= 0;
    if (rl) { track(rl.gp, s.rel, _p); s.p.add(_p); track(rl.gr, s.rel, _p); s.r.x += rad(_p.x); s.r.y += rad(_p.y); s.r.z += rad(_p.z) } else if (th) { track(THROW.gp, s.nade, _p); s.p.add(_p); track(THROW.gr, s.nade, _p); s.r.x += rad(_p.x); s.r.y += rad(_p.y); s.r.z += rad(_p.z) }
    this.gun.position.copy(s.p); this.gun.rotation.set(s.r.x, s.r.y, s.r.z, 'YXZ'); this.gun.updateMatrix(); mirror(this.gun.position, this.gun.quaternion, gP, gQ);
    // working parts
    this.trig = move(this.trig, s.ready ? 1 : 0, dt * 8); this.pull = move(this.pull, s.firing ? 1 : 0, dt * (s.firing ? 34 : 15)); const pl = this.pull * this.trig;
    if (P.mag) {
      const seated = !rl || (rl.drop && s.rel < rl.drop), m = P.mag, c = this.mc[id]; if (seated) { m.position.set(0, 0, 0); m.quaternion.identity(); if (rl) this.dr = 1 } else { if (rl.drop && this.dr) this.dropMag(); this.dr = 0; track(rl.mp, s.rel, m.position); track(rl.mr, s.rel, _p); m.quaternion.copy(eul(_p.x, _p.y, _p.z)); m.position.add(c).sub(_p.copy(c).applyQuaternion(m.quaternion)) }
    }
    if (rl?.bolt) this.lock = s.rel < rl.bolt ? 1 : 0; else this.lock = s.empty ? 1 : 0; this.back = this.lock ? 1 : move(this.back, 0, dt * 22);
    if (id === 'm7') {
      const c = clamp((s.w.dt - s.cool) / .055, 0, 1), cyc = s.cool > 0 && !this.lock ? Math.sin(c * Math.PI) : 0; P.bolt.position.z = .055 * Math.max(cyc, this.back); if (s.cool > 0) this.dust = 1; turn(P.dust, DH, Z, -1.95 * (this.dv = move(this.dv || 0, this.dust, dt * 14))); turn(P.trig, TP, X, .26 * pl); P.boltrel.position.x = rl?.bolt && s.rel > rl.bolt - .05 && s.rel < rl.bolt + .10 ? .0016 : 0; P.magrel.position.x = rl && s.rel > (rl.drop || .30) - .05 && s.rel < (rl.drop || .30) + .10 ? -.0016 : 0;
    } else if (id === 'm18') { const c = clamp((s.w.dt - s.cool) / .075, 0, 1), cyc = s.cool > 0 && !this.lock ? Math.sin(c * Math.PI) : 0, b = Math.max(cyc, this.back); P.slide.position.z = .032 * b; P.barrel.position.set(0, -.0016 * Math.min(1, b * 3), .003 * Math.min(1, b * 3)); turn(P.trig, PT, X, .30 * pl); turn(P.catch, PC, X, this.lock ? -.07 : 0) }
    else { turn(P.btn, V(0, 0, 0), X, 0); P.btn.position.copy(BT).multiplyScalar(-.0035 * pl) }
    // right hand: finger along the frame until it is time, then on the trigger, then squeezed
    const st = SET[id], h = this.right.h, a = grip(st[0]), b = grip(st[1]), c = grip(st[2]), f = this.trig * this.trig * (3 - 2 * this.trig); h.p.copy(a.p).applyQuaternion(this.gun.quaternion).add(this.gun.position); h.q.copy(this.gun.quaternion).multiply(a.q); for (let i = 0; i < 21; i++) h.a[i] = lerp(lerp(a.a[i], b.a[i], f), c.a[i], this.pull * f);
    // left hand: holding on, or busy
    const L = this.left, keys = rl ? rl.left : th ? THROW.left : null; if (keys) { follow(keys, rl ? s.rel : s.nade, (k, o) => this.place(k, o), L.h); this.busy = 1 } else { this.place(REST, L.h); if (this.busy) this.busy = 0 }
    if (!keys) { this.fid = (this.fid ?? 3) - dt; if (this.fid < -.7) this.fid = R.r(4, 9); if (this.fid < 0 && s.spr < .1 && !s.firing) for (let q = 0; q < 4; q++) { const u = clamp((-this.fid - q * .09) / .36, 0, 1), k = Math.sin(u * Math.PI); L.h.a[6 + q * 4] -= 13 * k; L.h.a[7 + q * 4] -= 9 * k } }   // now and then the fingers resettle
    this.frag.visible = th && s.nade > .1 && s.nade < THROW.go; if (this.frag.visible) { const g_ = grip('f_hold'); mQ.copy(L.h.q).multiply(_q.copy(g_.q).invert()); mP.copy(L.h.p).sub(V().copy(g_.p).applyQuaternion(mQ)); mirror(mP, mQ, this.frag.position, this.frag.quaternion) }
    const el = ELBOW[id], ik = 1 - Math.pow(.0005, dt); this.right.elbow.lerp(_p.set(el[0][0] + s.p.x * .35, el[0][1] + s.p.y * .3, el[0][2]), ik); if (keys && !rl) _p.set(.34, -.50, -.06); else _p.set(el[1][0] - s.p.x * .35, el[1][1] + s.p.y * .3, el[1][2]); this.left.elbow.lerp(_p, ik); this.right.tight = L.tight = s.firing ? 1.5 : 0; this.right.solve(time); L.solve(time);
    for (let i = this.falls.length - 1; i >= 0; i--) { const o = this.falls[i]; o.t -= dt; o.v.addScaledVector(_p.set(0, -9.8, 0).applyQuaternion(_q.copy(S.cam.quaternion).invert()), dt); o.o.position.addScaledVector(o.v, dt); o.o.quaternion.premultiply(_q.setFromAxisAngle(V().copy(o.w).normalize(), o.w.length() * dt)); if (o.t <= 0) { this.root.remove(o.o); this.falls.splice(i, 1) } }
  }
  /** the lever flies off as the hand opens */
  lever() { const l = this.frag.parts.lever, o = new T.Group(); for (const k of l.children) { const n = new T.Mesh(k.geometry, k.material); n.frustumCulled = false; o.add(n) } o.position.copy(this.frag.position); o.quaternion.copy(this.frag.quaternion); this.fall(o, V(-.5, 1.6, -.8), V(14, 3, 6), .8) }
  hide(v) { this.gun.visible = this.left.g.visible = this.right.g.visible = !v; if (v) this.frag.visible = false }
}
const REST = K(0, 'left', 'gun'), DH = V(.0135, .0056, 0), TP = V(-.0038, -.0095, .0700), PT = V(0, -.0305, .0040), PC = V(0, -.0150, .064), BT = V(.0, 1, 0);
