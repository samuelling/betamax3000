// The same places in October, for the two ends of The Sunday (sunday.mjs): what is on the tape before the wedding comes through, and after it. The cameras stand where they stand there.
const TAPE = async () => { await D.S.more; await D.rw(); const r = D.S.rw; r.st = 'film'; r.osd.clear(); r.osd.tick = () => { }; r.goal.tick = () => { }; r.tune = () => { }; r.radio = () => { }; r.ghostOn = false; r.me = null; D.S.player.alive = false; D.S.hud.tick = () => { }; /* t: which second of the tape, v: how fast it runs, in seconds a second */ window.AT = (t, v, dt) => { r.v = r.want = v; r.tau = t - v * dt; window.T_ = t } };
export default {
  page: '&tape=beach&as=0', sets: [TAPE],
  shots: {
    war: { n: 84, sub: 1, at: [0, .5, 1], hand: .7, cam: [[0, 17.05, 1.50, -.2, 17, 1.25, -40, 41]], fn: (k, t, dt) => AT(246.5 - t * 4, -4, dt), after: () => { D.S.rw.tau = T_ } },
    sand: { n: 108, at: [0, .5, 1], hand: .55, cam: [[0, 17.3, 1.95, -37.3, 17.0, .40, -44.6, 57]], fn: (k, t, dt) => AT(338 + t, 1, dt), after: () => { D.S.rw.tau = T_ } }
  }
};
