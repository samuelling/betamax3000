// Which rooms to draw. Standing in a corridor one sees a corridor, whatever sixty cots there are behind the wall (see.js is worked out by tools/see.mjs).
import { ROOMS } from './plan.js'; import { SEE, PART } from './see.js';
export const N = ROOMS.length, IX = new Map(ROOMS.map((r, i) => [r[0], i])); const U = s => Uint8Array.from(s, Number), M = SEE.map(U), MP = Object.fromEntries(Object.entries(PART).map(([k, l]) => [k, l.map(U)]));
/** the number of the room a point is in; 30 to 33 for north, south, east and west of the building; -1 inside a wall */
export function cell(x, y, z) { for (let i = 0; i < N; i++) { const r = ROOMS[i]; if (x > r[1] && x < r[2] && z > r[3] && z < r[4] && y > r[5] && y < r[6]) return i } if (x > -42.2 && x < 42.2 && z > -26.2 && z < -7.8 || x > -12.2 && x < 12.2 && z > -29.2 && z < -19 || x > -42.2 && x < -10.9 && z > -9 && z < 15.1 || x > 13 && x < 42.2 && z > -9 && z < 12.1) return y > 9 ? N - 1 : -1; return z < -26 ? N : z > 14.9 ? N + 1 : x > 42 ? N + 2 : x < -42 ? N + 3 : 26 }
export class Seen {
  constructor() { this.v = new Uint8Array(N + 4).fill(1); this.key = ''; this.all = false; this.L = [] }
  /** things that belong to a room (or to two, or to somewhere outside): hidden with it. far: from how many metres off nobody can make them out any more */
  add(o, rooms, far = 0) { const r = rooms.map(q => typeof q === 'number' ? q : IX.get(q)).filter(q => q !== undefined); if (r.length) this.L.push({ o, r, far }); return o }
  at(c) { const l = []; for (let i = 0; i < N; i++) { const r = ROOMS[i]; if (c.x > r[1] - .7 && c.x < r[2] + .7 && c.z > r[3] - .7 && c.z < r[4] + .7 && c.y > r[5] - .3 && c.y < r[6] + .3) l.push(i) } const k = cell(c.x, c.y, c.z); if (k >= 0 && !l.includes(k)) l.push(k); return l }
  tick(c) { const l = this.at(c), pt = Math.min(5, Math.max(0, Math.floor((c.x + 42) / 14))), long = l.some(i => MP[i]), key = l.join() + (long ? ':' + pt : ''); if (key !== this.key) { this.key = key; if (!l.length || this.all) this.v.fill(1); else for (let j = 0; j < N + 4; j++) { this.v[j] = 0; for (const i of l) if ((MP[i] ? MP[i][pt] : M[i])[j]) { this.v[j] = 1; break } } } for (const q of this.L) { let on = false; for (const i of q.r) if (this.v[i]) { if (q.far && i < N && !l.includes(i)) { const r = ROOMS[i], d = Math.hypot(Math.max(r[1] - c.x, c.x - r[2], 0), Math.max(r[3] - c.z, c.z - r[4], 0)); if (d > q.far) continue } on = true; break } if (q.o.visible !== on && !(q.o.userData.off && on)) q.o.visible = on } }
  /** can a man standing there be seen at all */
  one(p) { const i = cell(p.x, p.y + .9, p.z); return i < 0 || this.v[i] === 1 }
}
