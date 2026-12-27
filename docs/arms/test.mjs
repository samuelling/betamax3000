// node test.mjs : one stroke each on the erg, with two oars and with one, 240 frames, and what the wrists had to do. Then the same with the hands fastened to the oars.
import { holdBar, solveArm, onBar } from './arm.mjs'; import * as stroke from './stroke.mjs';
const N = 240, f = (a, n = 0) => a.map(x => x.toFixed(n)).join(' .. ');
const share = { scullL: .12, scullR: .12, sweepR: .3 }, slant = { sweepL: 40 };          // how much of the oar's quarter turn the hand goes along with; how slanting it may lie
for (const kind of ['erg', 'scull', 'sweep']) for (const side of ['L', 'R']) {
  let last = null, step = 0; const range = { ext: [999, -999], dev: [999, -999], pro: [999, -999], strain: [9, -9] };
  for (let i = 0; i < 2 * N; i++) {
    const s = stroke[kind](i % N / N * 2, side), usual = (share[kind + side] ?? 0) * (s.feather ?? 0);
    const now = holdBar({ side, shoulder: s.b[side], mouth: s.b.mouth, chest: s.b.chest }, { p: s.p, d: s.d, roll: [-35, usual, 60], yaw: slant[kind + side] ?? 20 }, last, 1 / 100);
    if (i >= N) { for (const q in range) range[q] = [Math.min(range[q][0], now[q]), Math.max(range[q][1], now[q])]; step = Math.max(step, Math.abs(now.ext - last.ext), Math.abs(now.dev - last.dev), Math.abs(now.pro - last.pro)) }
    last = now;
  }
  console.log(kind, side, ' back/forward', f(range.ext), '  sideways', f(range.dev), '  forearm', f(range.pro), '  used up', f(range.strain, 2), '  biggest step in a frame', step.toFixed(1));
}
for (const side of ['L', 'R']) {
  const m = stroke.scull(.45, side), g = holdBar({ side, shoulder: m.b[side], mouth: m.b.mouth, chest: m.b.chest }, { p: m.p, d: m.d }); let worst = 0, bad = 0;
  for (let i = 0; i < N; i++) { const s = stroke.scull(i / N * 2, side), r = solveArm({ side, shoulder: s.b[side], mouth: s.b.mouth, chest: s.b.chest }, onBar(side, s.p, s.d, g.roll + s.feather, g.yaw)); worst = Math.max(worst, r.ext); bad += r.strain > 1 }
  console.log('hand fastened to the oar', side, ' wrist bent back up to', worst.toFixed(0), ' further than a wrist goes for', (bad / N * 100).toFixed(0) + '% of the stroke');
}
