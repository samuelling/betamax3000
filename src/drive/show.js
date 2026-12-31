// only for looking at it: puts one of each down somewhere
import * as T from 'three'; import { S } from '../state.js'; import { Rig } from './rig.js'; export { Rig };
export function show(x, y, z, yaw, side = 0, n = 0) { const r = new Rig(S.scene, side, n); r.g.position.set(x, y, z); r.g.rotation.y = yaw; r.run(0, 0, 0); r.g.updateMatrixWorld(true); return r } void T;
