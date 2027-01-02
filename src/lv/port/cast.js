// Who carries The Port. Five big things lie broken on these wharves and get up again one after the other: a ship, the harbour master's tower, a crane, the grain elevator, a tank car on fire. Each time there is somebody who
// stands right in front of it, on whichever side you are, and it is you. He holds his place until it has happened; then the tape goes on with the next one.
import { S } from '../../state.js';
const is = (...l) => m => l.includes(m.i), mine = (q, ...l) => q.team === (S.rw?.me?.team ?? S.rw?.was_ ?? S.player.team) && l.includes(q.i), by = (at, what, from) => (t, f) => t > from ? '' : `${what} ${f(Math.max(0, t - at))}`;
export const cast = {
  posts: [
    /* the ship: three fires go out and she comes up, twenty metres in front of him */ { who: is(199), t1: 278, t0: 264, till: 263.4, at: [-55, 3.3, -49], waves: [2, 2], name: 'THE EDGE OF THE QUAY', say: by(266, 'THE SHIP COMES UP IN', 276) },
    /* the tower at the gate */ { who: is(312), t1: 242, t0: 231, till: 230.5, at: [-58, 3.2, -3.8], waves: [3, 2], name: 'THE GATE', say: by(232, 'THE TOWER STANDS IN', 246) },
    /* the bow of the ship on one side, and the crane lying across the quay on the other */ { who: is(246), t1: 228, t0: 200, at: [43, 3.2, -41], waves: [3, 3], name: 'THE EAST QUAY' }, { who: is(254), t1: 205, t0: 199.5, at: [43, 3.2, -41], waves: [3], name: 'THE EAST QUAY' },
    /* and then right between its legs, while it gets up over him */ { who: is(246, 254), t1: 196, t0: 187, till: 186, at: [55, 3.2, -33], waves: [2, 2], name: 'THE CRANE RAILS', say: by(186, 'THE CRANE STANDS IN', 196) },
    /* the fire in the rail yard, which goes back into its car */ { who: is(98, 174), t1: 129, t0: 97, till: 96.6, at: [0, 3.2, 24.5], waves: [3, 4], name: 'THE BURNING CAR', say: by(98, 'THE FIRE GOES BACK IN', 112) }
  ],
  /** who it is about, and when */ star: (q, t) => mine(q, 246) && t > 196 && t < 240 || mine(q, 98) && t > 100 && t < 140 || mine(q, 254) && t > 196 && t < 207.5 || mine(q, 174) && t > 100 && t < 134.5 ? 24 : mine(q, 312) && t > 234 && t < 256 ? 16 : 0,
  /** where it goes on with somebody else, because the next thing gets up at the other end of the quay */
  must: [{ i: 246, team: 0, on: [199], t1: 240, t0: 214, say: ['THE EAST QUAY.', 'goes back to the silver cars'] }, { i: 312, team: 1, on: [315], t1: 245, t0: 236, say: ['THE GATE.', 'goes back along the quay'] }]
};
