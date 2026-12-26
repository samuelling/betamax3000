// The roof of the silos in Galveston, for whoever spends the night up there with a rifle: something to stand on, a low wall towards the yard, four doors in the gallery behind,
// a few of her things, and the sign overhead. The sign is dead while the elevator is down. When the elevator gets up again, so does the power.
import * as T from 'three'; import { cast } from '../gl.js'; import { pbr } from '../assets.js'; import { addBox, boxes, prop } from '../world.js'; import * as LP from '../lamps.js'; import { V } from './kit.js'; import { Kit } from './portkit.js'; import { rng } from '../util.js';
export const Y = 36.9, X0 = 74.85, X1 = 117.9, Z0 = -24.62, Z1 = -19.62, DOORS = [81.4, 90.6, 99.8, 109.0], HOME = [76.15, -20.7]; const red = [], him = [], her = [];
/** where the man with the rifle was that night (the mission knows the rest). Each place has a small light of its own, that reaches him and the plank he is on, or nobody would ever find him */
export const PERCH = [[-99, 28.2, -66], [-73, 9.88, -13.1], [-61.6, 29, 14], [-28, 36.65, -27.2], [6.6, 11.1, 2.2], [73.95, 50.35, -20.9]];
/** a case from a big rifle, lying where it fell: it was there before she was */
export const brass = () => { const g = new T.LatheGeometry([[0, 0], [.0074, 0], [.0074, .003], [.0064, .004], [.0074, .006], [.0072, .055], [.0050, .063], [.0047, .069], [.0040, .069], [.0040, .055], [0, .054]].map(p => new T.Vector2(...p)), 14); const m = new T.Mesh(g, pbr({ c: [.80, .56, .20], r: .22, m: 1, spec: 1, still: 1 })); m.frustumCulled = false; return m };
export function nest(scene, M) {
  const k = new Kit(), r = rng(77), ph = .93, C = (m, a, b, c, d, e, f) => k.c(m, a, b, c, d, e, f);
  for (const b of boxes) if (b.surf === 'rock' && b.hy === 17 && b.x > 78 && b.x < 115) { b.hy = 16.84; b.y -= .16 }                 // the silos end under the roof, not above it
  addBox(96.4, Y - .35, -27.8, 22, .35, 8.8, 0, 'rock'); addBox(96.5, Y + 2.45, -27.8, 21.5, 2.45, 2.8, 0, 'rock');
  // towards the yard a wall to lean on; at the end towards the harbour only a kerb and a rail, because that is the view
  C(M.conc, 74.4, 118.4, Y - .1, Y + ph - .05, -19.30, -19.04); C(M.steel, 74.4, 118.4, Y + ph - .05, Y + ph, -19.33, -19.01); addBox(96.4, Y + ph / 2, -19.17, 22, ph / 2, .15, 0, 'rock'); C(M.conc, 118.14, 118.4, Y - .1, Y + ph, -25, -19.04); addBox(118.27, Y + ph / 2, -22, .13, ph / 2, 3, 0, 'rock');
  C(M.conc, 74.4, 74.62, Y - .1, Y + .24, -25, -19.04); addBox(74.51, Y + .12, -22, .11, .12, 3, 0, 'rock'); for (const z of [-24.7, -22.9, -21.1, -19.35]) C(M.steel, 74.48, 74.53, Y + .2, Y + .78, z - .025, z + .025); C(M.steel, 74.48, 74.53, Y + .74, Y + .78, -24.7, -19.35);
  // the gallery: doors, a pipe along the foot of the wall, a ladder, vents
  for (const x of DOORS) { C(M.dark, x - .52, x + .52, Y, Y + 2.12, -25.02, -24.985); C(M.steel, x - .62, x - .52, Y, Y + 2.2, -25.02, -24.95); C(M.steel, x + .52, x + .62, Y, Y + 2.2, -25.02, -24.95); C(M.steel, x - .62, x + .62, Y + 2.12, Y + 2.22, -25.02, -24.95); k.box(M.steel, x + .95, Y + 1.06, -24.62, .44, 1.04, .025, { yaw: 1.05 }) }
  C(M.steel, 75.2, 80.4, Y + .16, Y + .28, -24.86, -24.74); for (let i = 0; i < 3; i++) { const a = [82.6, 91.8, 101][i]; C(M.steel, a, a + 6.6, Y + .16, Y + .28, -24.86, -24.74) } for (const x of [86.6, 95.4, 104.4, 113]) { C(M.sheet, x - .4, x + .4, Y, Y + .62, -24.6, -23.9); k.box(M.dark, x, Y + .70, -24.25, .52, .07, .44); addBox(x, Y + .38, -24.25, .45, .38, .4, 0, 'hard') }
  // what is left of a roof after forty winters: patches of tar, a puddle's rim, gravel in the corners
  { const G = []; for (let i = 0; i < 900; i++) { const e = r(), x = 74.8 + r() * 43, z = e < .6 ? -19.36 - r() * r() * .5 : -24.95 + r() * r() * .7, s = .008 + r() * .016; G.push({ m: new T.Matrix4().compose(V(x, Y + s * .5, z), new T.Quaternion().setFromEuler(new T.Euler(r() * 3, r() * 3, r() * 3)), V(1, 1, 1)), s: [s, s * .7, s], uv: 1 }) } for (const g of G) k.add(M.conc, g) }
  k.put(scene, 3);
  // hers: sandbags along the kerb, high enough to be behind on one knee; a crate, a radio, a blanket, coffee
  const [hx, hz] = HOME; for (const [z, a] of [[-20.62, 90], [-23.36, 92]]) prop('sandbag_wall', 75.14, z, a, .88, 0, 'box', false, 'sand', Y); prop('wooden_military_crate', hx + 2.3, -24.0, 8, .8, 0, 'box', false, 'wood', Y); prop('vintage_radio_transceiver', hx + 2.25, -24.0, 24, 1, 0, null, false, 'hard', Y + .37);
  { const h = new Kit(), w = pbr({ c: [.070, .078, .060], r: .98, still: 1 }), t = pbr({ c: [.05, .17, .13], r: .35, still: 1 }); h.box(w, hx + .35, Y + .012, hz - .5, .42, .012, .95, { yaw: 1.42 }); h.box(w, hx + 1.35, Y + .05, hz - .62, .40, .05, .13, { yaw: 1.42 }); h.turn(t, [[0, 0], [0, .041], [.20, .041], [.215, .030]], 18, new T.Matrix4().makeTranslation(hx + 1.0, Y, hz + .72)); h.turn(M.steel, [[.215, .033], [.27, .033], [.275, 0]], 18, new T.Matrix4().makeTranslation(hx + 1.0, Y, hz + .72)); const g = h.group(1); scene.add(g) }
  for (const [x, y, z] of PERCH) { const d = V(hx - x, 0, hz - z).normalize(); him.push(LP.lamp([x + d.x * 1.5 - d.z * 1.3, y + 2.1, z + d.z * 1.5 + d.x * 1.3], 4.6, [15, 10.4, 6.2], { y0: y - .7, glow: 0 })) }
  { const d = V(-99 - hx, 0, -66 - hz).normalize(); her.push(LP.lamp([hx + d.x * 2.2, Y + 2.5, hz + d.z * 2.2 + 1.6], 9, [21, 26.5, 34], { y0: Y - 1.5, glow: 0 }), LP.lamp([hx - d.x * 1.4, Y + 2.9, hz - d.z * 1.4 - 1.2], 7, [22, 13.6, 7.5], { y0: Y - .4, glow: 0 })) } for (const l of [...him, ...her]) l.k = 0;
  // the sign, as light
  for (const x of [79.5, 88, 96.4, 105, 113.5]) red.push(LP.lamp([x, Y + 7.2, -20.4], 15, [118, 9.5, 3.4], { y0: Y - 1.2, glow: .05 }));
}
/** neon: how alive the sign is, 0 to 1 */
export const at = k => { for (const l of red) LP.dim(l, k) };
/** the light at one of his places, or at none; and the one on you, for when it is his turn to look */
export const seen = i => him.forEach((l, j) => LP.dim(l, i === j ? 1 : 0)); export const hers = k => her.forEach(l => LP.dim(l, k));
export default { nest, at, inside: { nest, at } };
