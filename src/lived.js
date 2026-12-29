// A house somebody has lived in (inside.js, world.js furnish), when one may bring it down (Explore): what stands in it goes with its floor, and what hangs on a wall goes with the wall. In the story it stays up: men fight in it.
import * as T from 'three'; import { G } from './gl.js'; import { W, boxes, placed, vanish } from './world.js'; import * as RU from './ruin.js';
export function lived(site) {
  const H = W.house, { x, y, z } = H.o, inn = (a, h, c) => Math.abs(a - x) < 6 && Math.abs(c - z) < 4.6 && h > y - .2 && h < y + 8.6, V = (a, b, c) => new T.Vector3(a, b, c), on_ = (a, h, c, set, far = 1.5) => RU.hang(V(a, h, c), set, far);
  /* its things: chairs, books, lamps, the stove */ placed((id, M) => { const e = M.elements; if (!/^house_/.test(id) && inn(e[12], e[13] + .1, e[14])) on_(e[12], e[13] + .1, e[14], vanish(id, M)) });
  for (const b of boxes) if (!b.site && !b.ref && b.prop && inn(b.x, b.y, b.z)) { let was = false; on_(b.x, b.y - b.hy + .1, b.z, on => { if (on) { was = b.dead; b.dead = true } else b.dead = was }) }
  for (const e of [...H.doors.map(d => d.g), ...H.soft || [], H.tvm]) if (e) e.userData.keep = 1; for (const d of H.doors) on_(d.g.position.x, y + 1.6, d.z, on => { d.g.visible = !on; d.off = on; d.box.dead = on || d.a > .3 }); for (const c of H.soft || []) on_(c.position.x, c.position.y, c.position.z, on => { c.visible = !on }, 1.2); if (H.tvm) { const p = H.tvm.getWorldPosition(V(0, 0, 0)); on_(p.x, y + .6, p.z, on => { H.tvm.visible = !on }) }
  /* the light in the rooms was worked out beforehand, with a roof over them */ on_(x, y + 6.2, z, on => { G.uGIo.value.w = on ? 0 : 1 }, 2.6); return site;
}
W.lived = lived;
