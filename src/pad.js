// The controller: sticks, triggers and buttons coming in; rumble, the push of the triggers and the light going out. Any pad works. A DualSense gets the most, and in Chrome or Edge on
// a computer, once it has been allowed to, the game talks to it directly: then the triggers push back.
import { S, TEXAS } from './state.js'; import { rect } from './screen.js'; import { clamp, lerp, sstep } from './util.js';
/** on: the last thing anybody touched was the pad. ds: it is a DualSense. xb: it is an Xbox one. hid: the direct line is open */
export const PAD = { on: false, ds: false, xb: false, hid: false, name: '', lx: 0, ly: 0, l2: 0, r2: 0, hum: 0, buz: 0, fps: 0 };
const B = { x: 0, o: 1, s: 2, t: 3, l1: 4, r1: 5, l2: 6, r2: 7, cr: 8, op: 9, l3: 10, r3: 11, up: 12, dn: 13, lt: 14, rt: 15, ps: 16, tp: 17 };
const now = new Uint8Array(18), was = new Uint8Array(18), hw = new Uint8Array(18), ax = [0, 0, 0, 0], tr = [0, 0]; let G = null, dev = null, last = null, bt = false, seq = 0, held = 0, full = 0, squareT = -1, squareU = false, run = false, stale = 0;
export const canHid = () => !!navigator.hid, has = () => PAD.hid || !!G; const set = () => S.set;

// ------------------------------------------------------------------ in
const SONY = 0x054c, DS = [0x0ce6, 0x0df2];
function parse(id, v) {                                                    // what a DualSense says about itself, by cable (1), by air (49), and by air before it has been asked for more (1, short)
  const o = id === 0x31 ? 1 : 0; if (id === 1 && v.byteLength < 20) { stick(v.getUint8(0), v.getUint8(1), v.getUint8(2), v.getUint8(3)); tr[0] = v.getUint8(7) / 255; tr[1] = v.getUint8(8) / 255; keys(v.getUint8(4), v.getUint8(5), v.getUint8(6)); return } if (id !== 1 && id !== 0x31) return;
  stick(v.getUint8(o), v.getUint8(o + 1), v.getUint8(o + 2), v.getUint8(o + 3)); tr[0] = v.getUint8(o + 4) / 255; tr[1] = v.getUint8(o + 5) / 255; keys(v.getUint8(o + 7), v.getUint8(o + 8), v.getUint8(o + 9)) }
const stick = (a, b, c, d) => { ax[0] = (a - 127.5) / 127.5; ax[1] = (b - 127.5) / 127.5; ax[2] = (c - 127.5) / 127.5; ax[3] = (d - 127.5) / 127.5; last = performance.now() };
const keys = (a, b, c) => { const h = a & 15; hw[B.up] = h === 7 || h === 0 || h === 1; hw[B.rt] = h >= 1 && h <= 3; hw[B.dn] = h >= 3 && h <= 5; hw[B.lt] = h >= 5 && h <= 7; hw[B.s] = a >> 4 & 1; hw[B.x] = a >> 5 & 1; hw[B.o] = a >> 6 & 1; hw[B.t] = a >> 7 & 1; hw[B.l1] = b & 1; hw[B.r1] = b >> 1 & 1; hw[B.cr] = b >> 4 & 1; hw[B.op] = b >> 5 & 1; hw[B.l3] = b >> 6 & 1; hw[B.r3] = b >> 7 & 1; hw[B.ps] = c & 1; hw[B.tp] = c >> 1 & 1 };
function read() {
  if (PAD.hid) { if (last && performance.now() - last < 1500) { now.set(hw); return true } } G = null; let l = null; try { l = navigator.getGamepads?.() } catch (e) { } if (l) for (const g of l) if (g && g.connected && (!G || (g.mapping === 'standard' && G.mapping !== 'standard'))) G = g; if (!G) return false;
  if (PAD.name !== G.id) { PAD.name = G.id; PAD.ds = /dualsense|0ce6|0df2/i.test(G.id) || (/054c/i.test(G.id) && !/09cc|05c4|0268/i.test(G.id)); PAD.xb = /xbox|xinput|045e/i.test(G.id); S.padUI?.() } for (let i = 0; i < 18; i++) now[i] = (G.buttons[i]?.value || 0) > .4 || G.buttons[i]?.pressed && i !== 6 && i !== 7 ? 1 : 0; for (let i = 0; i < 4; i++) ax[i] = G.axes[i] || 0; tr[0] = G.buttons[6]?.value || 0; tr[1] = G.buttons[7]?.value || 0; return true;
}
/** the middle of a stick is never quite the middle, and its edge never quite the edge. Round, so that a slow diagonal is as slow as a slow turn */
const bend = (x, y, a, b, o) => { const m = Math.hypot(x, y); if (m < a) { o[0] = o[1] = 0; return 0 } const k = Math.min(1, (m - a) / (b - a)); o[0] = x / m * k; o[1] = y / m * k; return k };
const L = [0, 0], Rr = [0, 0];
/** one look at the controller. I: what the game reads. press: a button has gone down */
export function poll(I, press, playing) {
  was.set(now); if (!read()) { if (PAD.on) { PAD.on = false; relabel() } now.fill(0); return null } const dz = set().dead ?? .09; bend(ax[0], ax[1], .14, .96, L); const m = bend(ax[2], ax[3], dz, .97, Rr), P = S.player, w = P?.w?.[P.cur];
  // how far a trigger goes before it counts: with the push on, right behind the click
  const need = PAD.hid && set().trig !== false ? { mk22: .62, m107: .64, at4: .66, m32: .55 }[w?.id] ?? .45 : .30; now[B.r2] = tr[1] > (was[B.r2] ? need - .14 : need) ? 1 : 0; now[B.l2] = tr[0] > (was[B.l2] ? .16 : .28) ? 1 : 0;
  let any = L[0] || L[1] || m > .15; for (let i = 0; i < 18; i++) if (now[i] && !was[i]) any = true; if (any && !PAD.on) { PAD.on = true; relabel() } if (!playing) return null; const hit = i => now[i] && !was[i], dt = PAD.dt || .016;
  const c = m * (.25 + .75 * Math.pow(m, 1.35)) / (m || 1), aim = P?.ads || 0; full = m > .94 && aim < .5 ? full + dt : 0; const kick = 1 + .55 * sstep(.12, .5, full), q = (set().stick ?? 1); PAD.lx = Rr[0] * c * kick * q; PAD.ly = Rr[1] * c * q;                // slow in the middle, quick at the edge, and quicker still if you hold it there
  PAD.l2 = tr[0]; PAD.r2 = tr[1]; PAD.fast = !!(now[B.rt] || now[B.up] || now[B.tp]); if (hit(B.r2)) press('fire'); if (hit(B.x)) press('jump'); if (hit(B.o)) press('crouch'); if (hit(B.r1)) press('nade'); if (hit(B.r3)) press('melee'); if (hit(B.l1)) press('charge'); if (hit(B.op)) press('pause'); if (hit(B.tp)) press('fast'); const glass = !!S.scope;
  if (hit(B.t)) press('wn'); if (glass) { if (hit(B.up)) press('wu'); if (hit(B.dn)) press('wd') } else { if (hit(B.dn)) press('use'); if (S.rw || S.ms || S.hm) { if (hit(B.rt) || hit(B.up)) press('fast'); if (hit(B.lt)) press('map') } else { if (hit(B.up)) press('c_mortar'); if (hit(B.lt)) press('c_drone'); if (hit(B.rt)) press('c_gunship') } }
  // square: a tap reloads and a hold uses what is in front of you; with a full magazine, or nothing else it could mean, a tap does as well
  const offer = S.hud?.last?.pr || S.hm || S.rw?.osd?.asked; if (hit(B.s)) { const need_ = w && w.rl && w.ammo < w.mag && w.res > 0 && !S.hm && !S.rw?.osd?.asked; if (offer && !need_) { press('use'); squareT = -1 } else if (offer) { squareT = 0; squareU = false } else press('reload') } if (squareT >= 0) { if (now[B.s]) { squareT += dt; if (squareT > .28 && !squareU) { squareU = true; press('use') } } else { if (!squareU) press('reload'); squareT = -1 } }
  if (hit(B.l3)) run = true; if (Math.hypot(L[0], L[1]) < .3 || L[1] > .2) run = false; return { mx: L[0], mz: -L[1], move: !!(L[0] || L[1]), fire: !!now[B.r2], aim: !!now[B.l2], run: run || !!now[B.l3], hop: !!now[B.x], cr: !!now[B.o] };
}

// ------------------------------------------------------------------ what a thing feels like: [the heavy side, the light side, thousandths of a second at full, thousandths to die away]
const FEEL = {
  shot_player: [.62, 1, 24, 44], shot_pistol: [.46, .92, 22, 38], shot_338: [1, 1, 95, 260], shot_107: [1, 1, 140, 420], shot_50p: [.95, .75, 34, 50], shot_40: [.85, .35, 60, 140], rocket: [1, 1, 170, 520], mag_out: [0, .32, 14, 20], mag_in: [.44, .5, 18, 34], bolt: [.48, .6, 16, 30], bolt_up: [0, .3, 10, 14], bolt_back: [.2, .45, 14, 26], bolt_fwd: [.24, .48, 16, 26], bolt_dn: [.12, .36, 10, 16], slap: [.3, .3, 12, 22],
  dry: [0, .26, 8, 10], gun_rack: [.32, .5, 24, 40], drum_open: [.1, .3, 14, 24], drum_close: [.3, .45, 14, 26], drum_click: [0, .24, 8, 10], shell_in: [.16, .32, 12, 18], hurt: [.8, .55, 55, 150], down: [1, .5, 180, 700], melee: [.35, .4, 60, 60], melee_hit: [1, 1, 70, 190], vault: [.26, .2, 30, 60], slide_in: [.5, .4, 50, 160], catch: [.5, .9, 18, 50], kill: [0, .4, 10, 22], hit_tick: [0, .17, 8, 8], throw: [.1, .22, 14, 30], pin: [0, .28, 8, 12], tape_go: [.2, .5, 60, 160],
  tape_stop: [.35, .5, 40, 120], heart: [.46, 0, 46, 60], pickup: [.1, .3, 12, 20], switch: [0, .15, 10, 14], switch_big: [.12, .2, 14, 24], reward: [0, .35, 26, 60], hammer: [.55, .75, 16, 34], tamp: [.8, .35, 34, 80], digger: [.75, .5, 30, 80], whiz: [0, .34, 8, 16], land: [.7, .3, 24, 70], blast: [1, .75, 130, 420], clack: [.1, .4, 12, 20], explosion_small: null, tank_shot: [1, 1, 240, 760], tank_mg: [.34, .6, 18, 26], tank_load: [.30, .35, 30, 60], tank_hatch: [.4, .4, 30, 80] };
const A = []; const t_ = () => performance.now();
/** k: how much of it. The names are the names of the sounds: what you hear is what you feel, and there is only one list. wait, back: a sound off the tape runs the other way, so it swells and stops dead, that many thousandths from now */
export function buzz(n, k = 1, wait = 0, back = false) {
  const f = FEEL[n.replace(/_[ph]$/, '')]; if (!f || !PAD.on || k < .03 || !((set().rumble ?? 1) > 0)) return; if (A.length > 14) A.shift(); const d = f[3] * (.6 + .4 * k); A.push(back ? [t_() + wait - f[2] * .5, f[0] * k, f[1] * k, f[2] * .5, 26, d] : [t_() + wait, f[0] * k, f[1] * k, f[2], d, 0]); if (!wait) PAD.fresh = true; if (/^shot_/.test(n) || n === 'rocket') { shotT = t_(); lamp = 1 }
}
let shotT = -1e9, lamp = 0, fresh1 = 0, sent = '', sentT = 0, sl = 0, ss = 0;
/** Triggers. off: nothing there. wall(from, strength): it pushes back from there on. click(from, to, strength): slack, then a wall that breaks. drum(from, strength, hertz): it hammers. Tenths of the way down, strength one to eight */
const zones = (p, s) => { let z = 0, f = 0; for (let i = p; i < 10; i++) { z |= 1 << i; f += (s - 1 & 7) * Math.pow(2, 3 * i) } return [z & 255, z >> 8 & 255, f & 255, Math.floor(f / 256) & 255, Math.floor(f / 65536) & 255, Math.floor(f / 16777216) & 255] };
const off = [5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], wall = (p, s) => [0x21, ...zones(p, s), 0, 0, 0, 0], click = (a, b, s) => { const m = 1 << a | 1 << b; return [0x25, m & 255, m >> 8, s - 1, 0, 0, 0, 0, 0, 0, 0] }, drum = (p, s, hz) => [0x26, ...zones(p, s), 0, 0, hz, 0];
const PULL = { m7: click(2, 4, 4), m18: click(2, 4, 6), mk22: click(4, 6, 8), m107: click(4, 6, 8), m32: click(3, 5, 7), at4: click(3, 7, 8) }, LIFT = { m7: wall(1, 2), m18: wall(1, 1), mk22: wall(1, 4), m107: wall(1, 6), m32: wall(1, 3), at4: wall(1, 4) }; let show = null;
function hands(playing) {
  if (show) { if (t_() < show[1]) return [LIFT[show[0]] || off, t_() - shotT < 60 && show[0] !== 'm7' ? drum(0, 8, 40) : PULL[show[0]] || click(3, 6, 6)]; show = null } const p = S.player, w = p?.w?.[p.cur]; if (!playing || !p?.alive || !w || set().trig === false) return [off, off]; const d = t_() - shotT; if (p.mnt) return [wall(0, 4), p.mnt.lock > 0 ? off : p.trg ? drum(1, 8, 9) : click(3, 6, 7)];
  if (p.nt >= 0 || p.ck >= 0) return [off, off]; const l = LIFT[w.id] || off; if (p.rk || p.sw > 0 || w.ammo <= 0) return [l, off]; if (w.auto) return [l, p.trg ? drum(1, 6, 12) : PULL.m7]; if (d < 70) return [l, drum(0, 8, 38)]; if (p.cy >= 0) return [l, off]; return [l, PULL[w.id] || click(3, 5, 5)];
}
const CRC = (() => { const t = new Uint32Array(256); for (let i = 0; i < 256; i++) { let c = i; for (let k = 0; k < 8; k++) c = c & 1 ? c >>> 1 ^ 0xedb88320 : c >>> 1; t[i] = c >>> 0 } return t })();
function report(lo, hi, l2, r2, rgb, dots) {
  const d = new Uint8Array(bt ? 77 : 47), o = bt ? 2 : 0; if (bt) { d[0] = seq << 4; seq = seq + 1 & 15; d[1] = 0x10 } d[o] = 0x0f; d[o + 1] = 0x14; d[o + 2] = hi * 255; d[o + 3] = lo * 255; d.set(r2, o + 10); d.set(l2, o + 21); if (fresh1 > 0) { fresh1--; d[o + 38] = 2; d[o + 41] = 2 } d[o + 43] = dots; d.set(rgb, o + 44);
  if (bt) { let c = 0xffffffff; for (const b of [0xa2, 0x31]) c = CRC[(c ^ b) & 255] ^ c >>> 8; for (let i = 0; i < 73; i++) c = CRC[(c ^ d[i]) & 255] ^ c >>> 8; c = ~c >>> 0; d[73] = c & 255; d[74] = c >>> 8 & 255; d[75] = c >>> 16 & 255; d[76] = c >>> 24 } return d;
}
const send = d => dev?.sendReport(bt ? 0x31 : 2, d).catch(() => { }), quiet = () => { A.length = 0; if (PAD.hid) send(report(0, 0, off, off, [0, 40, 120], 0)); else if (sl || ss) try { G?.vibrationActuator?.reset?.() } catch (e) { } sl = ss = 0; sent = '' };
/** every frame, whatever the game is doing: add up what is being felt and pass it on */
export function frame(dt, playing) {
  PAD.dt = dt; if (!PAD.on && !PAD.hid) return; const t = t_(), R = set().rumble ?? 1; let lo = 0, hi = 0; for (let i = A.length - 1; i >= 0; i--) { const a = A[i], x = t - a[0] - a[3], y = a[0] - t, k = y > 0 ? a[5] ? Math.exp(-y / a[5] * 2.2) : 0 : x < 0 ? 1 : Math.exp(-x / a[4] * 2.2); if (y <= 0 && k < .04) { A.splice(i, 1); continue } lo += a[1] * k; hi += a[2] * k } if (playing) { lo += PAD.hum; hi += PAD.buz } PAD.hum *= Math.exp(-dt * 9); PAD.buz *= Math.exp(-dt * 9); lo = clamp(lo * R, 0, 1); hi = clamp(hi * R, 0, 1); lamp *= Math.exp(-dt * 16);
  if (PAD.hid) { if (t - sentT < (bt ? 15 : 7)) return; const [l2, r2] = hands(playing), p = S.player, w = p?.w?.[p.cur], x = p?.team === TEXAS, c = x ? [150, 46, 0] : [0, 44, 150], hp = playing && p?.alive ? clamp(p.hp / 45, 0, 1) : 1, pu = hp < 1 ? (1 - hp) * (.5 + .5 * Math.sin(t * .009)) : 0, rgb = c.map((v, i) => clamp(lerp(lerp(v, i ? 0 : 255, pu), [255, 190, 110][i], lamp), 0, 255) | 0), n = playing && w && p.alive && !p.mnt ? Math.ceil(w.ammo / w.mag * 5) : 0, dots = [0, 4, 10, 21, 27, 31][clamp(n, 0, 5)], sig = `${lo * 60 | 0},${hi * 60 | 0},${l2},${r2},${rgb.map(v => v >> 3)},${dots}`; if (sig === sent && t - sentT < 900) return; sent = sig; sentT = t; send(report(lo, hi, l2, r2, rgb, dots)); return }
  const v = G?.vibrationActuator; if (!v?.playEffect) return; if (lo < .015 && hi < .015) { if (sl || ss) { sl = ss = 0; try { v.reset?.() } catch (e) { } } PAD.fresh = false; return } if (!PAD.fresh && t - sentT < 45) return; PAD.fresh = false; sentT = t; sl = lo; ss = hi; try { v.playEffect('dual-rumble', { startDelay: 0, duration: 110, strongMagnitude: lo, weakMagnitude: hi })?.catch?.(() => { }) } catch (e) { }
}

// ------------------------------------------------------------------ the direct line
async function open(d) { try { if (!d.opened) await d.open(); dev = d; bt = !!d.collections?.some(c => c.outputReports?.some(r => r.reportId === 0x31)); PAD.hid = true; PAD.ds = true; PAD.name = d.productName || 'DualSense'; last = 0; d.oninputreport = e => parse(e.reportId, e.data); if (bt) try { await d.receiveFeatureReport(5) } catch (e) { } sent = ''; fresh1 = 2; relabel(); S.padUI?.(); return true } catch (e) { console.warn('controller', e); return false } }
/** has to come from a click: the browser asks which controller */
export async function link() { if (!canHid()) return false; const l = await navigator.hid.requestDevice({ filters: DS.map(productId => ({ vendorId: SONY, productId })) }); return l[0] ? open(l[0]) : false }
/** press a gun in the settings and feel it. Its trigger stays as it is for a few seconds */
export function demo(id, snd) { PAD.on = true; show = [id, t_() + 6000]; buzz(snd) }
export function init() {
  if (canHid()) { navigator.hid.getDevices().then(l => { const d = l.find(d => d.vendorId === SONY && DS.includes(d.productId)); if (d) open(d) }).catch(() => { }); navigator.hid.addEventListener('disconnect', e => { if (e.device === dev) { dev = null; PAD.hid = false; PAD.on = false; relabel(); S.padUI?.() } }); navigator.hid.addEventListener('connect', e => { if (DS.includes(e.device.productId) && e.device.vendorId === SONY && !dev) open(e.device) }) }
  addEventListener('gamepadconnected', () => { read(); S.padUI?.() }); addEventListener('gamepaddisconnected', () => { G = null; PAD.name = ''; S.padUI?.() }); addEventListener('pagehide', quiet); document.addEventListener('visibilitychange', () => { if (document.hidden) quiet() }); for (const e of ['mousedown', 'keydown', 'touchstart']) addEventListener(e, () => { if (PAD.on) { PAD.on = false; relabel() } }, { capture: true, passive: true }); addEventListener('mousemove', e => { if (PAD.on && Math.abs(e.movementX) + Math.abs(e.movementY) > 6 && ++stale > 6) { stale = 0; PAD.on = false; relabel() } });
}

// ------------------------------------------------------------------ what the buttons are called on the screen
const PS = { E: '□', R: '□', T: '▶', X: 'L1', G: 'R1', C: '○', V: 'R3', Q: '△', F: '□', 4: '▲', 5: '◀', 6: '▶', TAP: '□', Space: '✕', Shift: 'L3', Use: '□', Fire: 'R2' }, XB = { E: 'X', R: 'X', T: '▶', X: 'LB', G: 'RB', C: 'B', V: 'RS', Q: 'Y', F: 'X', 4: '▲', 5: '◀', 6: '▶', TAP: 'X', Space: 'A', Shift: 'LS', Use: 'X', Fire: 'RT' };
export const cap = k => PAD.on ? (PAD.xb ? XB : PS)[k] ?? k : k;
/** put the right names on every key that is on the screen; called again whenever somebody picks up the other thing */
export function relabel(root = document) { document.body.classList.toggle('pad', PAD.on); for (const e of root.querySelectorAll('#ui kbd')) { const k = e.dataset.k ||= e.textContent, c = cap(k); if (e.textContent !== c) e.textContent = c; e.classList.toggle('pk', PAD.on && c !== k); e.dataset.g = PAD.on && !PAD.xb ? { '□': 's', '○': 'o', '△': 't', '✕': 'x' }[c] || '' : '' } }

// ------------------------------------------------------------------ menus: the stick or the cross walks from one thing to the next
let cur = null, rep = 0, dir0 = ''; const seen = e => e.offsetParent !== null && !e.disabled && getComputedStyle(e).visibility !== 'hidden';
export function menu(dt, back) {
  if (!PAD.on) { if (cur) { cur.classList.remove('pf'); cur = null } return } const box = [...document.querySelectorAll('.scr.on')].pop(); if (!box) return; const l = [...box.querySelectorAll('button,select,input,summary')].filter(seen); if (!l.length) return; if (!cur || !l.includes(cur)) { cur?.classList.remove('pf'); cur = l[0]; cur.classList.add('pf') }
  const hit = i => now[i] && !was[i], x = Math.abs(L[0]) > .55 ? Math.sign(L[0]) : now[B.rt] - now[B.lt], y = Math.abs(L[1]) > .55 ? Math.sign(L[1]) : now[B.dn] - now[B.up], d = y ? (y > 0 ? 'd' : 'u') : x ? (x > 0 ? 'r' : 'l') : ''; if (d !== dir0) { dir0 = d; rep = 0 } else rep -= dt; if (d && rep <= 0) { rep = rep === 0 ? .34 : .11; step(l, d) }
  if (hit(B.x)) { buzz('hit_tick', 2); if (cur.type !== 'range' && cur.tagName !== 'SELECT') cur.click() } if (hit(B.o) || hit(B.op)) { buzz('hit_tick', 2); back(hit(B.op)) }
}
function step(l, d) {
  if ((d === 'l' || d === 'r') && (cur.type === 'range' || cur.tagName === 'SELECT')) { const s = d === 'r' ? 1 : -1; if (cur.type === 'range') { const st = +cur.step || 1, big = Math.max(st, (cur.max - cur.min) / 24); cur.value = +cur.value + s * Math.round(big / st) * st } else cur.selectedIndex = clamp(cur.selectedIndex + s, 0, cur.options.length - 1); cur.dispatchEvent(new Event('input')); cur.dispatchEvent(new Event('change')); buzz('hit_tick', 1.4); return }
  const r = rect(cur), cx = r.left + r.width / 2, cy = r.top + r.height / 2; let b = null, m = 1e9; for (const e of l) { if (e === cur) continue; const q = rect(e), dx = q.left + q.width / 2 - cx, dy = q.top + q.height / 2 - cy, f = d === 'd' ? dy : d === 'u' ? -dy : d === 'r' ? dx : -dx, s = d === 'd' || d === 'u' ? Math.max(0, Math.abs(dx) - (q.width + r.width) / 2) + Math.abs(dx) * .08 : Math.abs(dy) * 2.4; if (f < 4) continue; const k = f + s * 1.8; if (k < m) { m = k; b = e } } if (!b) return; cur.classList.remove('pf'); cur = b; cur.classList.add('pf'); cur.scrollIntoView({ block: 'nearest', inline: 'nearest' }); buzz('hit_tick', 1.6);
}
