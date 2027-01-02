// What Nell sees on her monitor before each chapter: two pieces of every tape. One is what happened there (a), the other all of it from above, for her to draw on (b). They are taken the right way round and run backwards when they are cut (deck.py).
//   node tools/film/shoot.mjs deck look beach_a beach_b …       W=960 H=720
const STAGE = async () => {
  await D.rw(); const S = D.S, r = S.rw; r.wd = null; r.s_film = () => { }; r.go('film'); r.ahead = null; S.hud.tick = () => { }; for (const e of document.querySelectorAll('#ui, #h')) e.style.display = 'none'; r.osd.tick = () => { }; r.radio = () => { }; r.goal.tick = () => { }; if (r.guide) r.guide.tick = () => { }; S.player.view.hide(true); S.player.alive = false; window.SPD = 1; window.RW_ = r;
  /* to that second of the tape, with the smoke that hangs there then */ window.GOTO = (t, v = 1) => { r.st = 'film'; r.want = r.v = 0; r.tau = t; r.TL.ch.clear(); r.TL.jump(); r.world(.001); r.world(.001); window.SPD = v; r.ease = 1e3; r.want = r.v = v }; /* where it ought to be by now */ window.ROLL = k => { const s = window.CUR, w = s.t + k * (s.n - 1) / 24 * s.v; if (Math.abs(r.tau - w) > s.v * .6) GOTO(w - .3 * s.v, s.v); r.st = 'film'; r.want = r.v = s.v; window.NOW?.() }
};
/** a: [the tape, from which second, how fast, how many frames, where the camera stands and what it looks at, first and last, more] */
const shot = (tape, t, v, n, c0, c1, o = {}) => ({ page: '&tape=' + tape, t, v, n, sub: 1, at: [0, .5, 1], abs: 1, hand: .25, cam: [[0, ...c0], [1, ...c1]], ...o, begin: new Function(`GOTO(${t}-.34*${v}, ${v}); ${o.first || ''}`), fn: k => ROLL(k) });
export default {
  page: '&tape=beach', sets: [STAGE],
  shots: {
    beach_a: shot('beach', 214, 1.6, 100, [-92, 5.5, -62, -36, 3, -22, 46], [-88, 6.2, -58, -32, 3.2, -18, 44]),
    beach_b: shot('beach', 250, 4, 150, [6, 88, 212, 6, 0, 80, 46], [6, 84, 204, 6, 0, 77, 44], { hand: .1 }),
    sandwich_a: shot('sandwich', 8.6, 1.0, 100, [24, 9.6, 64, -26, 22, 122, 56], [23, 9.6, 66, 0, 12, 103, 52]),
    sandwich_b: shot('sandwich', 120, 4, 150, [4, 80, 150, 4, 0, -22, 50], [4, 77, 144, 4, 0, -23, 48], { hand: .1 }),
    ship_a: shot('ship', 56, 1.3, 100, [62, 26, -120, -2, 13, -18, 44], [58, 25, -116, -2, 13, -18, 42]),
    ship_b: shot('ship', 200, 4, 150, [96, 94, 44, 0, 9, 3, 49], [92, 90, 42, 0, 9, 2, 47], { hand: .1 }),
    port_a: shot('port', 41, 1.4, 100, [-34, 5.2, 6, 2, 46, 34, 62], [-32, 5.2, 8, 4, 40, 34, 60]),
    port_b: shot('port', 205, 4, 150, [8, 98, 142, 8, 0, -6, 50], [8, 94, 136, 8, 0, -7, 48], { hand: .1 }),
    bomb_a: shot('bomb', 13.5, 1.25, 110, [-60, 8.2, 10, 50, 30, -4, 62], [-59, 8.4, 10, 50, 31, -4, 60]),
    bomb_b: shot('bomb', 5, .95, 150, [2, 74, 126, 2, 0, -24, 50], [2, 71, 120, 2, 0, -25, 48], { hand: .1 }),
    boston_a: shot('boston', 300.2, 1.5, 110, [-22, 44, 34, 74, 70, -92, 58], [-21, 44, 32, 74, 58, -92, 56]),
    boston_b: shot('boston', 250, 3, 150, [-6, 205, 236, 8, 20, 6, 50], [-6, 198, 228, 8, 20, 4, 48], { hand: .1 }),
    school_a: shot('school', 116.4, 1.2, 100, [-9, 2.4, 40, -21, 5.4, 12, 60], [-9.3, 2.4, 38.5, -21, 5.4, 12, 59]),
    school_b: shot('school', 150, 3, 150, [0, 82, 122, 0, 0, 8, 48], [0, 79, 117, 0, 0, 7, 46], { hand: .1 }),
    ash_a: shot('ash', 57.1, 1.0, 100, [-7.5, 8.7, 6.5, -20, 8.6, -8, 54], [-7.9, 8.7, 6.0, -20, 8.6, -8, 52]),
    ash_b: shot('ash', 203, 1.6, 150, [4, 100, 168, 4, 0, -20, 50], [4, 96, 162, 4, 0, -21, 48], { hand: .1 })
  }
};
