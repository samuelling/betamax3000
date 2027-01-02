// The wireless on the kitchen counter. Real records, all of them older than 1926 and nobody's any more, streamed from Wikimedia Commons one at a time; between them a man who likes them, and now and
// then the news. All of it goes through what a transmitter, a night full of static and a paper cone the size of a saucer do to music. If the records cannot be had, it plays the piano off the start screen.
import { S } from '../state.js'; import * as AU from '../audio.js'; import { clamp, lerp, R } from '../util.js';
const W = 'https://upload.wikimedia.org/wikipedia/commons/', mp3 = (h, n) => `${W}transcoded/${h}/${n}/${n}.mp3`;
/** u: where it is. g: how much louder it has to be than it was cut. n: what is on the label. say: what he says before it */
export const RECORDS = {
  cape: [
    { u: W + '5/5e/By_the_Beautiful_Sea_%281914_recording%29.mp3', g: -1, n: 'By the Beautiful Sea. Heidelberg Quintet, 1914', say: 'The Heidelberg Quintet, nineteen fourteen. Here is one for anybody with sand in his shoes.' },
    { u: mp3('9/9b', 'Nicholas_Orlandos_Orchestra_-_Till_We_Meet_Again_%281919%29.ogg'), g: -1, n: 'Till We Meet Again. Nicholas Orlando’s Orchestra, 1919', say: 'Nicholas Orlando and his orchestra. Nineteen nineteen, and everybody was coming home.' },
    { u: mp3('9/9b', 'Paul_Whiteman_and_His_Ambassador_Orchestra_-_Whispering.flac'), g: 6, n: 'Whispering. Paul Whiteman, 1920', say: 'Paul Whiteman, nineteen twenty. Somebody you are related to danced to this.' },
    { u: mp3('e/e1', 'Ben_Selvin_-_I%27m_Forever_Blowing_Bubbles.ogg'), g: -2, n: 'I’m Forever Blowing Bubbles. Ben Selvin, 1919', say: 'Ben Selvin’s orchestra, nineteen nineteen. Bubbles, the man says.' },
    { u: mp3('6/63', 'Beautiful_Ohio_-_Henry_Burr_%26_Ruth_Lenox%2C_1919.ogg'), g: 2, n: 'Beautiful Ohio. Henry Burr and Ruth Lenox, 1919', say: 'Here is a waltz about a river, a long way from here. Nineteen nineteen.' },
    { u: mp3('6/6a', 'Ada_Jones_and_Billy_Murray_-_Shine_On%2C_Harvest_Moon.ogg'), g: 9, n: 'Shine On, Harvest Moon. Ada Jones and Billy Murray, 1909', say: 'Ada Jones and Billy Murray, nineteen-oh-nine. If there is a moon, go out and look at it.' },
    { u: W + '3/37/Moonlight_Bay_%281911_sound_recording%29.mp3', g: 0, n: 'Moonlight Bay. American Quartet, 1911', say: 'The American Quartet, from the winter of nineteen eleven. If you are out on the water, turn it up.' },
    { u: W + 'f/f1/Look_for_the_silver_lining_%281921_recording%29.mp3', g: 3, n: 'Look for the Silver Lining, 1921', say: 'From nineteen twenty-one. Look for the silver lining, it says here.' },
    { u: mp3('3/32', 'My_Buddy_%281922_sound_recording%29_%28Burr%2C_Pasternack%2C_Bourdon%29.wav'), g: 0, n: 'My Buddy. Henry Burr, 1922', say: 'Henry Burr, nineteen twenty-two. This one is for somebody who did not come back.' },
    { u: mp3('3/37', 'Keep_the_Home_Fires_Burning.ogg'), g: 0, n: 'Keep the Home Fires Burning. John McCormack, 1917', say: 'John McCormack, nineteen seventeen. There was a war on.' },
    { u: mp3('e/ec', 'I%27m_Drifting_Back_to_Dreamland_~_Vernon_Dalhart_with_Orchestra_%281923%29.opus'), g: -1, n: 'I’m Drifting Back to Dreamland. Vernon Dalhart, 1923', say: 'Vernon Dalhart, nineteen twenty-three. You may close your eyes for this one.' },
    { u: mp3('c/cf', '%22Rose_Room%22_-_Joseph_C._Smith%27s_Orchestra_-_Victor_18473_%28B-21882-2%29_6-3-1918.oga'), g: -3, n: 'Rose Room. Joseph C. Smith’s Orchestra, 1918', say: 'Joseph Smith’s orchestra, from the summer of nineteen eighteen.' }
  ],
  hill: [
    { u: mp3('5/55', 'SallieJohnson%26BillyInTheLowground.ogg'), g: -5, n: 'Sallie Johnson and Billy in the Low Ground. Eck Robertson, 1922', say: 'Eck Robertson of Amarillo, Texas, and one fiddle. Nineteen twenty-two.' },
    { u: mp3('4/49', 'WhenTheWorksAllDoneThisFall%28Carl_T._Sprague%29.ogg'), g: 2, n: 'When the Work’s All Done This Fall. Carl T. Sprague, 1925', say: 'Carl Sprague, nineteen twenty-five. A cowboy who is going home as soon as the work is done.' },
    { u: mp3('3/3d', 'Henry_C._Gilliland_and_Eck_Robertson_-_Arkansaw_Traveler.flac'), g: 0, n: 'Arkansaw Traveler. Henry Gilliland and Eck Robertson, 1922', say: 'Two Texans with fiddles walked into a record company in New York, one of them dressed as a cowboy. This is what they played.' },
    { u: mp3('8/88', 'Wreck_Of_The_Old_97_Vernon_Dalhart_%281924%29.oga'), g: -2, n: 'Wreck of the Old 97. Vernon Dalhart, 1924', say: 'Vernon Dalhart, out of Jefferson, Texas, and the wreck of the old ninety-seven.' },
    { u: mp3('3/32', 'Infanta_March_-_Fred_Van_Eps_-_Gregory.flac'), g: 10, n: 'Infanta March. Fred Van Eps, banjo, 1914', say: 'Fred Van Eps and his banjo, nineteen fourteen.' },
    { u: W + 'c/c3/The_Prisoner%27s_Song-Victor_19427-Vernon_Dalhart.mp3', g: 0, n: 'The Prisoner’s Song. Vernon Dalhart, 1924', say: 'Dalhart again, nineteen twenty-four. Millions of people bought this one. My granddad had two.' },
    { u: mp3('2/2b', '%22The_Ship_That_Never_Returned%22_by_Vernon_Dalhart_and_Company_%281925%29.ogg'), g: -1, n: 'The Ship That Never Returned. Vernon Dalhart, 1925', say: 'Here is one about a ship. Nineteen twenty-five.' },
    { u: W + '4/42/Colorado-Victor_19283-Henry_Burr_and_Albert_Campbell.mp3', g: 1, n: 'Colorado. Henry Burr and Albert Campbell, 1924', say: 'Henry Burr and Albert Campbell, for everybody who would rather be in Colorado tonight.' },
    { u: mp3('b/b5', 'THE-TRAIL-OF-THE-LONESOME-PINE-ALBERT-CAMPBELL-and-HENRY-BURR.oga'), g: 12, n: 'The Trail of the Lonesome Pine. Henry Burr and Albert Campbell, 1913', say: 'Nineteen thirteen. Two men and a mountain in Virginia.' }
  ]
};
const IDLE = { cape: ['Old Colony Hour. Records older than anybody you know.', 'The tide is going out. We are staying.', 'If you have work in the morning, that is between you and the morning.'], hill: ['Hill Country Hour. If it has a fiddle on it, we have it.', 'Still no rain. I went out and looked.', 'Whoever left the gate open on Route Sixteen, your cows are at my house.'] };
/** after what the house has to say for itself (home.js, ranch.js): the news for as long as nobody goes to war */
const LATER = ['The talks go on. Each side says the other side should go first.', 'Reservists are reminded to answer their telephones.', 'The Pentagon says it is a drill. Austin says it is a drill.', 'Nothing happened today. We checked.', 'First frost is late again this year.', 'The duty desk would like a word. You know who you are.', 'Another quiet year. We would like to thank whoever is responsible.', 'There is still nothing to report. It is the best news we have had all year.'];
const IN = 'We interrupt this program for a bulletin.', OUT = 'We return you to the music.';
const key = t => 'vo_' + t.toLowerCase().replace(/[^a-z ]/g, '').split(' ').filter(Boolean).slice(0, 3).join('_'), db = v => Math.pow(10, v / 20);
export class Wireless {
  /** id: cape or hill. news: the first bulletins. at: where the set stands */
  constructor(home, id, news, at) {
    this.home = home; this.id = id; this.at = at; this.news = [...news.slice(0, 2), LATER[1], ...news.slice(2, 4), LATER[0], news[4], ...LATER.slice(2)]; this.nn = 0; this.i = 0; const [a, ...l] = RECORDS[id]; for (let i = l.length; i > 1;) { const j = Math.random() * i-- | 0;[l[i], l[j]] = [l[j], l[i]] } this.L = [a, ...l]; this.gap = 2.5; this.st = 'gap'; this.q = []; this.said_ = 0; this.next = 44; this.bad = 0; this.wait = 0; this.pos = 0; this.v = 0; this.duck = 1; this.lvl = 1; this.first = true;
    const el = this.el = new Audio(); el.crossOrigin = 'anonymous'; el.preload = 'auto'; el.addEventListener('ended', () => this.st === 'song' && this.over()); el.addEventListener('error', () => el.src && this.lost());
    this.go = () => { if (this.want && el.paused && !document.hidden) el.play().catch(() => { }) }; for (const e of ['pointerup', 'touchend', 'keydown']) addEventListener(e, this.go, true); document.addEventListener('visibilitychange', () => document.hidden ? el.pause() : this.go()); AU.onHush(on => on ? el.pause() : this.go());
  }
  /** the aerial, the set, the kitchen */
  wire() {
    const s = this.sp = AU.stage(3.2, 60); if (!s) return false; const c = s.ctx, F = (type, f, Q = .707, g = 0) => { const n = c.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = Q; n.gain.value = g; return n }, A = v => { const n = c.createGain(); n.gain.value = v; return n }, run = (...l) => l.reduce((a, b) => (a.connect(b), b));
    this.rec = A(0); this.vox = A(1.5); c.createMediaElementSource(this.el).connect(this.rec); const one = A(1); one.channelCount = 1; one.channelCountMode = 'explicit'; this.rec.connect(one); this.vox.connect(one);
    // the station: everything squeezed to the same loudness, and nothing let through that would spill over into the next station
    const sq = c.createDynamicsCompressor(); sq.threshold.value = -32; sq.knee.value = 12; sq.ratio.value = 9; sq.attack.value = .006; sq.release.value = .24; const cut = run(one, F('highpass', 170), F('highpass', 210, .9), F('lowpass', 3700, .55), F('lowpass', 4100, 1.25), sq, A(1.7));
    // the air: it comes and goes, and while it does a slice of it goes missing somewhere in the middle
    this.fade = A(1); this.slice = F('peaking', 1200, 1.6, -5); run(cut, this.fade, this.slice); const mix = A(1); this.slice.connect(mix);
    { const n = c.sampleRate * 5 | 0, b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); let lo = 0; for (let i = 0; i < n; i++) { const t = i / c.sampleRate, w = Math.random() * 2 - 1; lo += (w - lo) * .42; d[i] = lo * .030 * (1 + .5 * Math.sin(t * 6.283 / 5 * 2)) + .0045 * Math.sin(t * 6.2832 * 120) + .0018 * Math.sin(t * 6.2832 * 240) } for (let k = 0; k < 34; k++) { let i = Math.random() * n | 0, a = (Math.random() ** 3) * .30 + .02, m = 20 + Math.random() * 190 | 0; for (let j = 0; j < m && i + j < n; j++) d[i + j] += (Math.random() * 2 - 1) * a * Math.exp(-j / m * 4) } const q = c.createBufferSource(); q.buffer = b; q.loop = true; this.hiss = A(1); run(q, this.hiss, F('highpass', 260), F('lowpass', 4600), mix); q.start(); const o = c.createOscillator(), og = A(.0016); this.wh = o; o.frequency.value = 2740; run(o, og, mix); o.start() }
    // the set: a tube that leans to one side, a small cone, a wooden box
    const tube = c.createWaveShaper(), k = new Float32Array(1025); for (let i = 0; i < 1025; i++) { const x = i / 512 - 1; k[i] = (Math.tanh(1.9 * x + .16) - Math.tanh(.16)) * .74 } tube.curve = k; tube.oversample = '2x'; this.out = A(0); run(mix, tube, F('highpass', 180), F('peaking', 430, 1.2, 4.5), F('peaking', 1750, 1.8, 6), F('peaking', 2900, 3.5, 3), F('lowpass', 4400, .7), this.out, s.in); return true;
  }
  load(o) { this.cur = o; this.el.src = o.u; this.el.loop = !!o.loop; this.wait = 0; this.pos = -1 }
  /** nobody answers at the other end, or what comes is no good */
  lost() { if (this.st === 'gap' && !this.cur) return; if (++this.bad >= 3) { if (this.cur?.loop) { this.dead = true; this.want = false; return } this.load({ u: 'a/x/piano.mp3', g: 2, n: '', loop: 1 }) } else { this.i++; this.load(this.L[this.i % this.L.length]) } if (this.st === 'song') { this.want = true; this.go() } }
  over() { this.want = false; this.i++; this.st = 'gap'; this.gap = .9; this.cur = null }
  /** one after the other, through the same aerial */
  talk(l, then) { this.q = [...l]; this.then = then; this.st2 = 1 }
  speak(dt, near) {
    if (this.vs > 0) { this.vs -= dt; return true } const t = this.q.shift(); if (t === undefined) { if (this.then) { const f = this.then; this.then = null; f() } return false } if (typeof t === 'number') { this.vs = t; return true } const d = AU.dur(key(t)); if (near) this.home.said('Radio', t, d ? d + .6 : 0); if (d) { AU.into(key(t), this.vox); this.vs = d + .35 } else this.vs = .1; return true;
  }
  /** quiet: how far to turn it down for something else (0..1). fast: years go by, so there is more news */
  tick(dt, { off = false, quiet = 1, fast = false, busy = false } = {}) {
    if (this.dead) return; if (!this.sp && !this.wire()) return; const c = S.cam.position, H = this.home.H, d = c.distanceTo(this.at), in_ = H.inside(c), near = d < 10 && !off, t = this.sp.ctx.currentTime; this.t = (this.t || 0) + dt;
    this.on = lerp(this.on ?? 0, off ? 0 : 1, 1 - Math.exp(-dt * 9)); this.lvl = lerp(this.lvl, quiet, 1 - Math.exp(-dt * 2.4)); this.out.gain.setTargetAtTime(this.on * this.lvl * .46, t, .05); this.sp.at(this.at, in_ ? .36 : .40 + .30 * clamp((d - 10) / 25, 0, 1), in_ ? d < 6.5 ? 2e4 : 3400 : 2300, dt); /* it is in the house, and not on your ears */
    // the weather between here and the station
    const w = this.t; this.fade.gain.setTargetAtTime(clamp(.86 + .16 * Math.sin(w * .43) + .13 * Math.sin(w * .171 + 1), .5, 1.1), t, .2); this.slice.frequency.setTargetAtTime(1500 + 900 * Math.sin(w * .19) + 250 * Math.sin(w * .53), t, .2); this.slice.gain.setTargetAtTime(-5 - 6 * Math.sin(w * .27) ** 2, t, .2); this.hiss.gain.setTargetAtTime(1.15 - .4 * Math.sin(w * .43) + (this.cur ? 0 : .35), t, .2); this.wh.frequency.setTargetAtTime(2740 + 190 * Math.sin(w * .061), t, .4);
    if (off) { if (this.want) { this.want = false; this.el.pause(); this.was = 1 } return } if (this.was) { this.was = 0; if (this.st === 'song') { this.want = true; this.go() } }
    const talking = this.speak(dt, near); this.duck = lerp(this.duck, talking && this.st === 'song' ? this.cutin ? .05 : .16 : 1, 1 - Math.exp(-dt * (talking ? 7 : 2.2))); this.rec.gain.setTargetAtTime(this.cur ? db((this.cur.g || 0) - 3) * this.duck : 0, t, .05);
    if (this.st === 'gap') { if (talking || (this.gap -= dt) > 0) return; const o = this.L[this.i % this.L.length]; if (!this.cur) this.load(this.bad >= 3 ? { u: 'a/x/piano.mp3', g: 2, n: '', loop: 1 } : o); this.st = 'song'; this.want = true; const start = () => this.go(); if (this.first) { this.first = false; start() } else { const l = []; if (this.i % 3 === 2) l.push(IDLE[this.id][this.said_++ % 3], .5); if (this.cur.say) l.push(this.cur.say); this.talk(l, null); this.lead = l.length ? 1.4 : 0; start() } return }
    // on the turntable
    const el = this.el; if (el.currentTime > this.pos + .02) { this.pos = el.currentTime; this.wait = 0; if (this.pos > 5 && !this.cur?.loop) this.bad = 0 } else if (this.want && !document.hidden && (this.wait += dt) > (this.pos < 0 ? 18 : 9)) { this.wait = 0; if (el.paused) this.go(); else this.lost() }
    if (near && !talking && this.cur?.n && this.pos > 3 && !this.cur.told) { this.cur.told = 1; this.home.said('Radio', '♪ ' + this.cur.n, 5) }
    if (!talking && !busy && (this.next -= dt * (fast ? 1.6 : 1)) <= 0 && this.pos > 14 && (!isFinite(el.duration) || el.duration - this.pos > 24)) { this.next = 78 + Math.random() * 60; this.cutin = true; const n = this.nn++, l = n < this.news.length ? this.news[n] : this.news[this.news.length - LATER.length + (n * 5 + 2) % LATER.length]; this.talk([.5, IN, .5, l, .7, OUT], () => { this.cutin = false }) }
  }
}
