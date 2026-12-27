// The recorder. A battle is played once with nobody at the controls and everything in it is written down: every man, fall, shot, blast, hole and
// sound, and everything that carried them. What comes out is a tape (tape.js reads it) that can be run either way.  Only in development builds.
import * as T from 'three'; import { S, CAPE, TEXAS } from './state.js'; import * as M from './men.js'; import * as C from './crowd.js'; import * as FX from './fx.js'; import * as AU from './audio.js'; import * as TR from './terrain.js'; import * as LOT from './lot.js'; import * as FR from './frags.js'; import * as MT from './mount.js'; import { W } from './world.js'; import { Writer } from './tape.js'; import { FXN, encodeFX } from './fxtape.js';
const r3 = v => Math.round(v * 1000);
export class Rec {
  constructor() { this.t = 0; this.k = 0; this.men = []; this.veh = []; this.obj = []; this.shots = []; this.blasts = []; this.deaths = []; this.fx = {}; this.snd = []; this.names = []; this.ops = []; this.says = []; this.hull = []; this.doors = []; this.guns = []; this.marks = []; this.guards = [] }
  start() { M.H.rec = this; C.H.fall = b => this.fell(b); C.H.gun = (b, g) => { const m = this.men.find(q => q.b === b); this.guns.push({ g, id: m ? m.id : -1, team: g.team, t0: this.t, s: [] }) }; FX.H.log = (n, a) => this.effect(n, a); AU.H.log = (k, ...a) => this.sound(k, a); TR.H.log = (k, x, z, r, d, b) => this.ops.push([this.t, k, x, z, r, d, b]); LOT.H.log = (i, k, ...a) => this.hull.push([this.t, i, k, ...a]); for (const s of M.list) this.man(s) }
  stop() { M.H.rec = null; C.H.fall = C.H.gun = null; FX.H.log = AU.H.log = TR.H.log = LOT.H.log = null }
  // ---- what the game reports
  man(s) { const m = { id: this.men.length, s, b: s.b, team: s.team, name: s.name, t0: this.k, t: this.t, d: [], doll: null, v: s.from ?? -1, scale: s.b.scale, shade: s.b.shade, pack: s.b.pack, nvg: s.b.nvg, mg: s.mg, end: -1 }; s.rid = m.id; this.men.push(m); return m }
  gone(s) { const m = this.men[s.rid]; if (m && m.end < 0) m.end = this.t }
  die(s, hs) { const m = this.men[s.rid], by = s.by; if (!m) return; m.dead = this.t; m.end = this.t; const k = by?.rid ?? -1; this.deaths.push([this.t, m.id, k, k < 0 ? this.how(by) : by.mnt ? 7 : 0, hs ? 1 : 0]) }
  how(by) { return by?.how === 'charge' ? 2 : by?.how === 'at4' ? 3 : by?.how === 'drone' ? 4 : by?.how === 'frag' ? 5 : by?.isVehicle ? 6 : 1 }
  shot(m, a, b, sf, nx, ny, nz, hit, big) { this.shots.push([this.t, m.rid ?? -1, a.x, a.y, a.z, b.x, b.y, b.z, SF.indexOf(sf), nx, ny, nz, hit?.rid ?? -1, big, m.team]) }
  blast(p, r, dmg) { this.blasts.push([this.t, p.x, p.y, p.z, r, dmg]) }
  fell(b) { const m = this.men.find(q => q.b === b); if (m && !m.doll) m.doll = { t0: 0, s: [], loc: new Float32Array(b.q), done: false } }
  effect(n, a) {
    if (n === 'shell') return null; const l = this.fx[n] ||= [], e = encodeFX(n, a, this); if (e) l.push([this.t, ...e]);
    if (n === 'explosion') { const [p, s, o = {}] = a, g = TR.height(p.x, p.z), inn = !!W.house?.inside(p), wet = !inn && g < .02 && p.y < .6; if (!inn && !wet && p.y <= g + 3 && !o.nodig && (s ?? 1) > .4) TR.crater(p.x, p.z, 1.55 * (s ?? 1) + .35, .55 * (s ?? 1) + .08, .95) }
    if (n === 'smokeScreen') { const [p, dur = 38] = a; FX.smokes.push({ x: p.x, y: p.y + 2, z: p.z, r: 9, from: S.clock + 3, until: S.clock + dur + 4 }) } return n === 'fire' ? {} : null;
  }
  sound(k, a) { if (k === 'music') { this.marks.push([this.t, 'music', a[0]]); return } if (k === 'play') { return } const [n, p, vol, rate, max, unit] = a; let i = this.names.indexOf(n); if (i < 0) i = this.names.push(n) - 1; this.snd.push([this.t, i, p.x, p.y, p.z, vol, rate, max, unit]) }
  say(who, text, d, key) { this.says.push([this.t, who, text, d, key]) }
  mark(k, v) { this.marks.push([this.t, k, v]) }
  // ---- once per step of the simulation (1/30 s)
  frame(vehicles, drones, dt) {
    const k = this.k, b = S.battle; if (k % 3 === 0) for (const m of this.men) { const s = m.s; if (m.end >= 0 && !(m.dead !== undefined && !m.doll && this.t - m.dead < 1)) continue; const q = s.b, w = q.fadeD > 0 ? q.fade / q.fadeD : 0; let y = s.yaw; while (y > Math.PI) y -= 2 * Math.PI; while (y < -Math.PI) y += 2 * Math.PI; m.d.push([Math.round(q.pos.x * 100), Math.round(q.pos.y * 100), Math.round(q.pos.z * 100), Math.round(y * 10000), clip(q.clip), Math.round(Math.max(0, q.t) * 1000), clip(q.pc), Math.round(Math.max(0, q.pt) * 1000), Math.round(w * w * (3 - 2 * w) * 255), Math.round(Math.max(-1, Math.min(1, q.p)) * 120), Math.round(Math.max(-1, Math.min(1, q.lean)) * 120), (s.crouch ? 1 : 0) | (s.mnt || s.sling ? 2 : 0) | (q.hide ? 4 : 0) | (s.moving ? 8 : 0) | (s.rd ? 16 : 0) | (s.wade ? 32 : 0) | (s.inn || s.ind ? 64 : 0)]) }
    if (k % 2 === 0) { for (const m of this.men) { const D = m.doll; if (!D || D.done) continue; const d = m.b.doll; if (!d) { D.done = D.s.length > 0; continue } if (!D.s.length) D.t0 = this.t; const o = [Math.round(d.bs[0].p.x * 100), Math.round(d.bs[0].p.y * 100), Math.round(d.bs[0].p.z * 100)]; for (const x of d.bs) { const g = x.q.w < 0 ? -127 : 127; o.push(Math.round(x.q.x * g), Math.round(x.q.y * g), Math.round(x.q.z * g), Math.round(x.q.w * g)) } D.s.push(o) }
      for (const g of this.guns) if (g.g && this.t - g.t0 < 2.4) g.s.push(rigid(g.g.p, g.g.q)); else g.g = null;
      for (const f of FR.list) { let o = this.obj.find(q => q.o === f); if (!o) this.obj.push(o = { o: f, k: 'frag', t0: this.t, s: [] }); o.s.push(rigid(f.m.position, f.m.quaternion)) }
      for (const d of drones) { let o = this.obj.find(q => q.o === d); if (!o) this.obj.push(o = { o: d, k: 'drone', t0: this.t, s: [] }); o.s.push(rigid(d.g.position, d.g.quaternion)) }
      const H = W.house; if (H) { const a = H.doors.map(d => Math.round(d.a * 100)), l = this.doors[this.doors.length - 1]; if (!l || a.some((v, i) => v !== l[i + 1])) { if (l && this.t - l[0] > .1) this.doors.push([this.t - .067, ...l.slice(1)]); this.doors.push([this.t, ...a]) } } }
    if (k % 3 === 0) for (const v of vehicles) { let q = this.veh.find(o => o.v === v); if (!q) { q = { v, k: v.tk, team: v.team, t0: this.t, s: [], die: -1, down: -1 }; v.rv = this.veh.push(q) - 1 } if (q.die < 0 && !v.alive) q.die = this.t; if (q.down < 0 && v.down) q.down = this.t; q.s.push(v.chan()) }
    this.k++; this.t += dt;
  }
  /** everything, as one file */
  pack(meta) {
    const w = new Writer(meta), ms = this.men.filter(m => m.d.length > 2), nid = new Map(ms.map((m, i) => [m.id, i])), id = i => nid.get(i) ?? -1; w.meta.T = this.t; w.meta.clips = C.clips(); w.meta.house = !!W.house;
    for (const m of ms) { m.d.push(m.d[m.d.length - 1].slice()) } let o = 0; const rows = []; w.meta.men = ms.map(m => { const q = [m.team, m.name, +m.t.toFixed(3), o, m.d.length, m.dead === undefined ? -1 : +m.dead.toFixed(3), +(m.end < 0 ? this.t : m.end).toFixed(3), m.v, +m.scale.toFixed(3), +m.shade.toFixed(3), (m.pack ? 1 : 0) | (m.nvg ? 2 : 0) | (m.mg ? 4 : 0) | (m.torch ? 8 : 0)]; o += m.d.length; rows.push(...m.d); return q });
    const seg = ms.map(m => m.d.length); [['x', 'i16d'], ['y', 'i16d'], ['z', 'i16d'], ['yaw', 'i16d'], ['c', 'u8'], ['ct', 'u16d'], ['pc', 'u8'], ['pt', 'u16d'], ['w', 'u8'], ['p', 'i8d'], ['l', 'i8d'], ['f', 'u8']].forEach(([n, ty], i) => w.col('m.' + n, ty, rows.map(r => r[i]), seg));
    { const D = ms.map((m, i) => [i, m.doll]).filter(q => q[1]?.s.length), fr = [], sg = []; let at = 0; w.meta.dolls = D.map(([i, d]) => { const q = [i, +d.t0.toFixed(3), at, d.s.length]; at += d.s.length; fr.push(...d.s); sg.push(d.s.length); return q }); for (let i = 0; i < 47; i++) w.col('d.' + i, i < 3 ? 'i16d' : 'i8d', fr.map(r => r[i]), sg); w.col('d.loc', 'i8', D.flatMap(([, d]) => [...d.loc].map(v => Math.round(v * 127)))) }
    const tracks = (key, L, info) => { const fr = [], sg = []; let at = 0; w.meta[key] = L.map(q => { const o = [...info(q), +q.t0.toFixed(3), at, q.s.length]; at += q.s.length; fr.push(...q.s); sg.push(q.s.length); return o }); const n = Math.max(0, ...fr.map(r => r.length)); w.meta[key + 'N'] = n; for (let i = 0; i < n; i++) w.col(key + '.' + i, 'q16d', fr.map(r => r[i] ?? 0), sg) };
    tracks('veh', this.veh, q => [q.k, q.team, +q.die.toFixed(3), +q.down.toFixed(3)]); tracks('obj', this.obj.filter(q => q.s.length > 1), q => [q.k]); tracks('guns', this.guns.filter(q => q.s.length > 1), q => [id(q.id), q.team]);
    const table = (key, L, cols) => { w.meta[key] = L.length; L.sort((a, b) => a[0] - b[0]); w.col(key + '.0', 'ms', L.map(r => r[0]), [L.length]); cols.forEach((ty, i) => w.col(key + '.' + (i + 1), ty, L.map(r => r[i + 1]), [L.length])) };
    table('shots', this.shots.map(q => { q = q.slice(); q[1] = id(q[1]); q[12] = id(q[12]); return q }), ['i16', 'q16', 'q16', 'q16', 'q16', 'q16', 'q16', 'i8', 'q8', 'q8', 'q8', 'i16', 'u8', 'u8']); table('blasts', this.blasts, ['q16', 'q16', 'q16', 'q16', 'q16']); table('deaths', this.deaths.map(q => [q[0], id(q[1]), id(q[2]), q[3], q[4]]).filter(q => q[1] >= 0), ['i16', 'i16', 'u8', 'u8']); table('snd', this.snd, ['u8', 'q16', 'q16', 'q16', 'q8', 'q8', 'q16', 'q8']); table('ops', this.ops, ['u8', 'q16', 'q16', 'q16', 'q16', 'q8']); table('hull', this.hull.map(q => [q[0], q[1], q[2], q[3] || 0, q[4] || 0, q[5] || 0]), ['u8', 'u8', 'q16', 'q16', 'q16']); if (this.doors.length) table('doors', this.doors, this.doors[0].slice(1).map(() => 'q8'));
    w.meta.fx = {}; for (const n in this.fx) { const L = this.fx[n], c = L[0].length - 1; w.meta.fx[n] = [L.length, c]; table('fx_' + n, L, Array(c).fill(n === 'puff' || n === 'explosion' ? 'q16' : 'q16')) } w.meta.names = this.names; w.meta.says = this.says.map(q => [+q[0].toFixed(2), ...q.slice(1)]); w.meta.marks = this.marks.map(q => [+q[0].toFixed(2), ...q.slice(1)]); return w.done();
  }
}
const SF = ['sand', 'rock', 'hard', 'wood', 'plaster', 'glass', 'cloth', 'flesh', 'tile', 'grass']; export const SURF = SF;
let CN = null; const clip = n => { CN ||= new Map(C.clips().map((c, i) => [c, i])); return CN.get(n) ?? 0 };
const rigid = (p, q) => [p.x, p.y, p.z, ...(q.w < 0 ? [-q.x, -q.y, -q.z, -q.w] : [q.x, q.y, q.z, q.w])];
