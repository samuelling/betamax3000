// The Sunday. Ray's tape was in the camera that morning, and under the war there is a wedding: the morning after it, the same beach, the same minute of the day. All of it is shot forwards
// and runs backwards in the film, so the sea goes out and leaves the writing behind.
const JUNE = async () => {
  if (!D.S.rw) await D.rw(); const r = D.S.rw, w = { t: 9, who: m => m.team === 0 && m.rode && m.th < 60 && m.th > 5 }; r.outro(w); let n = 0; while (!r.june && n++ < 9000) { D.step(1 / 60); if (n % 20 === 0) await new Promise(ok => setTimeout(ok, 60)) }
  const j = window.J = r.june, V = j.view.bind(j); j.view = dt => { V(dt); window.NOW?.() }; j.st = 'look'; { const W = j.constructor.waves; W.splice(0, W.length, [42.0, -45.6, 1], [48.2, -45.0, 1], [54.4, -43.4, 1], [59.0, -39.3, 0], [67.2, -42.6, 0], [73.0, -42.5, 0]) } window.JF = f => { j.st = 'look'; j.f = f; j.v = 0; j.ts = 6 };
  /* somebody has cleared the aisle: no driftwood between the chairs */ for (const q of D.WD.twins()) { /* a long lens brings far things near, and they have to be worth looking at */ q.set.dist = q.set.dist.map(v => v * 5); q.set.from = null; if (/branch/.test(q.id)) for (const m of q.list) { const e = m.elements; if (Math.abs(e[12] - 17) < 4.5 && e[14] > -22 && e[14] < 0) for (let i = 0; i < 11; i++) e[i] = 0 } }
};
export default {
  page: '&tape=beach&as=0&june', sets: [JUNE],
  shots: {
    aisle: { n: 132, hand: .7, cam: [[0, 17.0, 1.50, -4.4, 17, 1.35, -40, 41], [1, 17.05, 1.50, -.2, 17, 1.25, -40, 41]], fn: (k, t) => JF(31 + t) },
    ember: { n: 96, hand: .35, cam: [[0, 5.0, 1.02, -1.3, 6.6, .18, -4.4, 40], [1, 5.16, .98, -1.38, 6.7, .20, -4.4, 40]], fn: (k, t) => JF(28 + t) },
    /* against the sun, from low down: two people and their shadows, and nobody's face */ far: { n: 132, hand: .32, cam: [[0, -13.97, .55, -38.17, -4.28, 1.05, -44.9, 24], [1, -13.97, .55, -38.17, -6.31, 1.05, -44.94, 24]], fn: (k, t) => JF(17 + t) },
    wave: { n: 192, hand: .55, cam: [[0, 17.3, 1.95, -37.3, 17.0, .40, -44.6, 57], [1, 17.26, 1.92, -37.36, 17.0, .42, -44.7, 57]], fn: (k, t) => JF(56.7 + t) }
  }
};
