# Wrists and arms that look right, for a rowing app

For whoever is animating the rower, person or Claude. These are the working notes from a first-person game in which hands hold rifles, climb poles, plant flowers and pour coffee, rewritten for oars. Nothing in here is about guns. The code at the end is complete, has no dependencies and is only vector math, so it moves to Swift, C# or anything else as it is.

## What is probably wrong

1. **The hand is fastened to the oar.** An oar turns a quarter turn on its own axis twice per stroke. A rower's wrist hardly does: the handle rolls in the fingers. If the hand is a child of the oar, the wrist has to do all of it. On the test stroke here that bends it back 110 degrees, and a wrist stops at 66. With the hand free on the handle it stays within 20.
2. **It is the other hand.** A mirrored or wrongly bound hand looks "contorted" whatever the angles are. Test: left hand, `back = thumb × fingers`; right hand, `back = fingers × thumb` (right-handed axes).
3. **The elbow follows a fixed pole target.** It flips, or sticks out like a chicken wing. Let the elbow look for its own place on every frame.
4. **All of the twist sits in the wrist joint.** The skin wrings like a towel. A real forearm turns along its whole length: nothing at the elbow, all of it at the wrist.
5. **The bones stretch, or the arms are too long.** Upper arm about 0.30 m, forearm about 0.26 m, joint to joint. When something is out of reach the shoulder comes forward. The bones never give.

## The order that works

Handle first, hand second, elbow third, fingers last.

1. Work out where the handle is and which way it points.
2. Let the hand find its own place on the handle. It may go round it (`roll`) and lie a little slanting across it (`yaw`). It is not locked to either.
3. The wrist follows from the hand.
4. Try the elbow all the way round the circle it can be on, and keep the place that asks least of the wrist and forearm.
5. Spread the forearm's turn over two to four twist bones (`twist`).
6. Fingers take up whatever turn of the handle is left: `oar roll - hand roll`.

## The numbers

| Joint | As far as it goes | Where it likes to be |
|---|---|---|
| Wrist, back of the hand toward you | 66° | 0 to 15° |
| Wrist, palm toward you | 74° | |
| Wrist, toward the thumb | 22° | |
| Wrist, toward the little finger | 38° | about 5° |
| Forearm, palm down from thumb up | 80° | 15 to 70° when rowing |
| Forearm, palm up from thumb up | 87° | |
| Elbow | 0 to 146° | never quite straight |

The two wrist directions share one budget. Half of one and half of the other is not "half": `strain()` in the code gives the sum, and 1 is the end. Stay below 0.9.

## Rowing

**On the erg** the handle never turns. Wrists stay flat for the whole stroke, fingers hook over the bar, thumbs go underneath and stay loose. The handle travels level and stops just below the ribs, forearms about level with it. Use `roll: [-35, 0, 60], yaw: 20`.

**Two oars.** Each hand feathers its own, by rolling the handle out into the fingers with the thumb on its end. The wrist stays nearly flat. Let the hand go along with about an eighth of the turn: `roll: [-35, 0.12 * feather, 60], yaw: 20`.

**One oar.** The two hands have different jobs.
- The *outside* hand, on the end of the oar, is a hook in which the handle turns. Its wrist stays flat and it does not feather: `roll: [-35, 0, 60], yaw: 40`.
- The *inside* hand does the turning, with the fingers, some wrist and a little forearm: `roll: [-35, 0.3 * feather, 60], yaw: 20`.
- At the finish a British Rowing coach puts the inside forearm at 90° to the handle and the outside one near 150°. The code arrives at 89° and 155° without being told. That is a good check of yours.

**Which way it turns.** After the blade leaves the water the top of the handle rolls *toward* the rower. If the wrists cock the other way, the oar is rolling the wrong way.

**When.** Square through the whole drive. Feather once the blade is out, within the first tenth or so of the way forward. Square up again in the last third, before the catch.

**Fingers.** A quarter turn of a 35 mm handle is 27 mm of rolling, about one finger bone. On the drive the handle lies in the hook of the fingers, near their base. Feathered, it lies about one bone nearer the tips, and the fingers are that much straighter. They never let go and never make a fist.

**The catch.** Arms look straight there, but leave 5 to 8 degrees in the elbow. A perfectly straight arm has no elbow direction, and that is where it pops.

The 0.12, the 0.3 and the yaw limits are my settings, tuned on the test stroke. Put your animation beside slow-motion video and adjust them.

**If the app is a flat side view:** the back of the hand continues the line of the forearm. Turn the hand with the forearm, never with the handle. When the oar feathers, only the fingers move.

## Check it with numbers, then with your eyes

- Print `ext`, `dev`, `pro` and `strain` for every frame of one stroke. The test stroke gives, at most: erg 13° back or forward and 19° sideways; two oars 20° and 35°; one oar 28° and 40° for the outside hand, 20° and 30° for the inside one.
- Look at the biggest change from one frame to the next. On the test stroke (25 a minute, 100 frames a second) it is under 4°. A jump several times that is a pop.
- Look from four places: the rower's own eyes, the front, the side, above. A hand that looks fine from one is often broken from another. Painting the thumbs red helps.
- `node test.mjs` runs all of this on a rough stroke (`stroke.mjs`) and also shows what happens with the hands fastened to the oars.

## Using it

```js
import { holdBar, twist } from './arm.mjs';
// every frame, for each hand; keep `now` and pass it back in as `last`
const now = holdBar(
  { side: 'L', shoulder, mouth, chest, upper: .30, fore: .26 },   // points in the world; mouth and chest keep the elbow natural and out of the ribs
  { p, d, roll: [-35, 0.12 * feather, 60], yaw: 20 },             // p: middle of the palm on the handle, d: along the handle toward the thumb end
  last, dt);
// now.shoulder, now.elbow, now.wrist   the joints
// now.hand.thumb / fingers / back      the hand's three axes: build its rotation from these, not from Euler angles
// now.pro                              the forearm's turn: twist(now.pro, 1/3), twist(now.pro, 2/3) ...
// feather - now.roll                   how far the fingers have rolled the handle
```

## The code (`arm.mjs`)

```js
// arm.mjs: where an elbow goes, how far a wrist bends, and how a hand sits on a handle.
// No dependencies. Points and directions are [x, y, z] in metres, y up, right-handed axes. Angles are in degrees.
// A hand is three unit vectors:  thumb (across the palm, out of the thumb side; a held bar runs along it),
// fingers (from the wrist to the knuckles) and back (out of the back of the hand).
//   left hand:  back = thumb x fingers      right hand:  back = fingers x thumb
// If that does not hold for your model, it is the other hand, whatever it looks like.

export const RANGE = { ext: 66, flex: 74, rad: 22, uln: 38, pro: 80, sup: 87, fold: 146 };

const DEG = 180 / Math.PI, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), over = x => x > 0 ? x * x : 0;
export const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const sub = (a, b) => add(a, b, -1), mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(...a), unit = a => mul(a, 1 / (len(a) || 1));
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const spin = (v, axis, deg) => { const c = Math.cos(deg / DEG), s = Math.sin(deg / DEG); return add(add(mul(v, c), cross(axis, v), s), axis, dot(axis, v) * (1 - c)) };

/** How much of a wrist is used up: 1 is as far as it goes. The two directions share one budget, and the slanting
 *  line on which you throw a dart (back of the hand toward you + thumb side) is the roomy one. */
export const strain = (ext, dev) => { const u = ext / (ext > 0 ? RANGE.ext : RANGE.flex), v = dev / (dev > 0 ? RANGE.rad : RANGE.uln); return Math.sqrt(Math.max(0, u * u + v * v - .7 * u * v)) };

/** The arm for a hand that is already placed.
 *  a: { side: 'L' | 'R', shoulder, upper, fore, mouth, chest: [x, y, z], chestR, rest, near }
 *  h: { wrist, thumb, fingers, back }
 *  Tries the elbow all the way round its circle and keeps the place that suits wrist, forearm and body best. */
export function solveArm(a, h) {
  const m = a.side === 'L' ? 1 : -1, U = a.upper ?? .30, F = a.fore ?? .26; let S = a.shoulder, n = sub(h.wrist, S), D = len(n); n = unit(n);
  const far = (U + F) * .985, near = Math.sqrt(U * U + F * F - 2 * U * F * Math.cos((180 - RANGE.fold) / DEG));
  if (D > far) { S = add(S, n, D - far); D = far } else if (D < near) { S = add(S, n, D - near); D = near }     // out of reach: the shoulder gives, never the bones
  const c = clamp((U * U + D * D - F * F) / (2 * U * D), -1, 1), R = U * Math.sqrt(1 - c * c), C = add(S, n, U * c);  // the circle the elbow can be on
  // phi = 0: the plane in which the elbow would only have to fold to bring the hand to the mouth. That is where an idle elbow hangs.
  let u = sub(h.wrist, a.mouth); u = add(u, n, -dot(u, n)); if (len(u) < .02) u = add([0, -1, 0], n, n[1]); u = unit(u); const v = mul(cross(n, u), m);
  const at = phi => {
    const e = add(mul(u, Math.cos(phi / DEG)), v, Math.sin(phi / DEG)), E = add(C, e, R), d = unit(sub(h.wrist, E)), f = unit(add(mul(e, -1), d, dot(e, d)));
    const cs = clamp(dot(h.fingers, d), -1, 1), t = dot(h.thumb, d), b = dot(h.back, d), sn = Math.hypot(t, b), th = Math.atan2(sn, cs) * DEG;
    const ext = sn > 1e-6 ? -b / sn * th : 0, dev = sn > 1e-6 ? -t / sn * th : 0;                                 // the wrist: + back of the hand toward you, + toward the thumb
    const r = add(h.thumb, add(h.fingers, d), -t / (1 + cs || 1e-6)), pro = Math.atan2(dot(r, mul(cross(d, f), m)), dot(r, f)) * DEG;   // the forearm: 0 thumb up, + palm down
    const x = (ext - (a.rest ?? 5)) / (ext > (a.rest ?? 5) ? 54 : 62), y = (dev + 5) / (dev > -5 ? 17 : 30);
    let q = .9 * (x * x + y * y - .7 * x * y) + 45 * over(strain(ext, dev) - .86)                                 // a wrist near its middle, and never at its end
      + .5 * ((pro - 15) / 72) ** 2 + 45 * over((pro - 70) / 30) + 45 * over((-76 - pro) / 30)                     // a forearm not wound up
      + .30 * (phi / 45) ** 2;                                                                                    // an elbow not far from where it hangs
    if (a.chest) { const k = sub(E, a.chest); q += 30 * over(((a.chestR ?? .19) - Math.hypot(k[0], k[2])) / .1) }  // and not inside the ribs
    if (a.near !== undefined) q += .5 * ((phi - a.near) / DEG) ** 2;                                              // and not somewhere else than a moment ago
    return { q, phi, elbow: E, shoulder: S, wrist: h.wrist, ext, dev, pro, strain: strain(ext, dev), hand: h };
  };
  let best = null; const t = p => { const r = at(p); if (!best || r.q < best.q) best = r };
  if (a.near === undefined) for (let p = -144; p <= 144; p += 16) t(p); else for (let p = -24; p <= 24; p += 8) t(a.near + p);
  for (let s = 8; s > .4; s /= 2) { const p = best.phi; t(p - s); t(p + s) } return best;
}

/** A hand on a bar: p the middle of the palm on the bar, d the direction of the bar toward the thumb end.
 *  roll: how far the hand has gone round the bar (0: back of the hand up). yaw: how far the bar lies slanting across the fingers. */
export function onBar(side, p, d, roll, yaw, hook = .092, deep = .022) {
  let up = unit(add([0, 1, 0], d, -d[1])); up = spin(up, d, side === 'L' ? roll : -roll); let fingers = side === 'L' ? cross(up, d) : cross(d, up);
  const thumb = spin(d, up, yaw); fingers = spin(fingers, up, yaw); return { thumb, fingers, back: up, wrist: add(add(p, fingers, -hook), up, deep), roll, yaw };
}

/** The whole thing for something you hold: the hand looks for its own place on the bar. Call it every frame with last (what it gave you before).
 *  g: { p, d, roll: [lowest, usual, highest], yaw: 20 }   -> solveArm's answer plus { roll, yaw } */
export function holdBar(a, g, last = null, dt = 1 / 60) {
  const [lo, mid, hi] = g.roll ?? [-45, 10, 60], Y = g.yaw ?? 20, B = last ? { ...a, near: last.phi } : a;
  const cost = (roll, yaw) => { roll = clamp(roll, lo, hi); yaw = clamp(yaw, -Y, Y); const r = solveArm(B, onBar(a.side, g.p, g.d, roll, yaw)); r.roll = roll; r.yaw = yaw; r.q += .15 * ((roll - mid) / 40) ** 2 + .35 * (yaw / 20) ** 2 + (last ? .6 * ((roll - last.roll) / 30) ** 2 + .6 * ((yaw - last.yaw) / 30) ** 2 : 0); return r };
  let b = null; const t = (r, y) => { const k = cost(r, y); if (!b || k.q < b.q) b = k };
  if (last) t(last.roll, last.yaw); else for (let r = lo; r <= hi; r += 15) for (let y = -Y; y <= Y; y += 10) t(r, y);
  for (let s = last ? 4 : 8; s > .3; s /= 2) for (let k = 0; k < 2; k++) { const { roll: r, yaw: y } = b; t(r - s, y); t(r + s, y); t(r, y - s); t(r, y + s) }
  if (!last) return b; const w = 1 - Math.exp(-dt * 20), r = last.roll + (b.roll - last.roll) * w, y = last.yaw + (b.yaw - last.yaw) * w; return cost(r, y);
}

/** How much of the forearm's turn each twist bone takes: 0 at the elbow, all of it at the wrist. */
export const twist = (pro, k) => pro * clamp(k, 0, 1);
```

## Where the numbers come from

- Elbow and forearm: Zwerus et al. 2019. Wrist, and its slanting line: Crisco et al. 2011. Where a gripping wrist settles: O'Driscoll et al. 1992. Where the elbow hangs: Kim and Rosen 2012.
- Rowing hands: [Robin Williams for British Rowing](https://plus.britishrowing.org/app/uploads/2022/11/RR_June2011_Get-a-grip.pdf), [Rowperfect on grip](https://rowperfect.co.uk/rowing-stroke-cycle-part-6-grip), [Concept2 on technique](https://www.concept2.com/training/improve-your-rowing-technique).
- The same arm at work in the game: [`src/limb.js`](https://github.com/samuelling/betamax3000/blob/main/src/limb.js).
