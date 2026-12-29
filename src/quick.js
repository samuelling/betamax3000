// Drawing without the paperwork. three.js looks up and checks everything about a thing every time it draws it, about nine microseconds a time on a fast Mac, and there
// are fifteen hundred draws in a frame. Nearly all of them are exactly as they were a frame ago. So three.js draws each thing once, and from then on its vertex array,
// its program and its settings are known here and it goes straight to the driver. Numbers that have changed are sent straight to their buffers; whatever has changed shape goes back to three.js for a frame. Every value is still set
// through three's own setters and state, so the two can take turns without confusing each other.
import * as T from 'three';
const SAMP = new Set([0x8b5e, 0x8b5f, 0x8b60, 0x8b62, 0x8dc1, 0x8dc4, 0x8dc5, 0x8dca, 0x8dcb, 0x8dcc, 0x8dcf, 0x8dd2, 0x8dd3, 0x8dd4, 0x8dd7]), P0 = new T.Vector3(), PV = new T.Matrix4(), NOP = T.Object3D.prototype.onBeforeRender;
/** three's updateMatrixWorld works out every matrix in the world again each frame. This one only does what has moved, and whatever hangs from it. */
let stamp = 0; const UMW = T.Object3D.prototype.updateMatrixWorld, UM = T.Object3D.prototype.updateMatrix; T.Object3D.prototype.updateMatrix = function () { UM.call(this); this._s = true }; for (const k of ['add', 'remove']) { const f = T.Object3D.prototype[k]; T.Object3D.prototype[k] = function (...a) { this._mn = -1; if (__DEV__ && globalThis.WHO) for (const c of a) c._by ||= new Error().stack; return f.apply(this, a) } }   /* one gone and one come in the same moment is a new family too */
 export function settle(o, pv = 0) {
  if (o.updateMatrixWorld !== UMW) { o.updateMatrixWorld(true); o._wv = ++stamp } else {
    let ch = o.matrixWorldNeedsUpdate || o._s === true; if (o.matrixAutoUpdate) { const p = o.position, q = o.quaternion, s = o.scale, k = o._k ||= new Float64Array(10).fill(NaN); if (k[0] !== p.x || k[1] !== p.y || k[2] !== p.z || k[3] !== q._x || k[4] !== q._y || k[5] !== q._z || k[6] !== q._w || k[7] !== s.x || k[8] !== s.y || k[9] !== s.z) { k[0] = p.x; k[1] = p.y; k[2] = p.z; k[3] = q._x; k[4] = q._y; k[5] = q._z; k[6] = q._w; k[7] = s.x; k[8] = s.y; k[9] = s.z; o.updateMatrix(); ch = true } }
    if (ch || o._pv !== pv) { if (o.matrixWorldAutoUpdate) o.parent ? o.matrixWorld.multiplyMatrices(o.parent.matrixWorld, o.matrix) : o.matrixWorld.copy(o.matrix); o.matrixWorldNeedsUpdate = false; o._pv = pv; o._wv = ++stamp } if (ch) o._s = false;
  } const C = o.children, v = o._wv, n = C.length; if (!n) return;
  if (n < 24) { for (let i = 0; i < n; i++) settle(C[i], v); return } if (o._mn !== n || o._mt < stamp - 4e4 || o._mv !== v) { o._mn = n; o._mt = stamp; if (o._mv !== v) { o._mv = v; for (let i = 0; i < n; i++) settle(C[i], v) } o._ml = C.filter(c => c.matrixAutoUpdate || c.userData.moves || c.children.length || c.updateMatrixWorld !== UMW) } const L = o._ml; for (let i = 0; i < L.length; i++) settle(L[i], v);   // of a big family, only those who can move
}
export class Quick {
  constructor(r, G) {
    Object.assign(this, { r, G, gl: r.getContext(), on: true, want: false, slot: 0, ep: 1, tex: null, act: [], hid: [], mats: new WeakMap(), bufs: new WeakMap(), seen: new WeakSet(), F: new T.Frustum(), cam: null, n: 0 }); const rb = r.renderBufferDirect;
    this.gen = 0; r.domElement.addEventListener('webglcontextrestored', () => { this.gen++; this.mats = new WeakMap(); this.bufs = new WeakMap(); this.tex = null; this.spy = false });
    r.renderBufferDirect = (c, s, g, m, o, gr) => { rb.call(r, c, s, g, m, o, gr); if (this.want && gr === null) this.learn(o, g, m) };
  }
  /** three.js has just drawn this: remember how */
  learn(o, g, m) {
    if (!o.isMesh || o.isSkinnedMesh || o.isBatchedMesh || !m.isShaderMaterial || m.transparent || m.wireframe || o.morphTargetInfluences || o.onBeforeRender !== NOP) return; const p = this.r.properties.get(m).currentProgram; if (!p) return; const U = p.getUniforms(), M = U.map; if (M.modelViewMatrix || M.normalMatrix) return;
    if (!this.tex) { const C = U.constructor, up = C.upload; if (!this.spy) { this.spy = true; C.upload = (a, b, c, t) => { this.tex = t; C.upload = up; return up.call(C, a, b, c, t) } } }
    let k = this.mats.get(m); if (!k) this.mats.set(m, k = []); const v = (o.isInstancedMesh ? 1 : 0) + (o.matrixWorld.determinant() < 0 ? 2 : 0); let b = k[v];
    if (!b || b.p !== p || b.v !== m.version) { const G = this.G, u = m.uniforms, a = U.seq.filter(q => u[q.id]), ty = q => SAMP.has(q.type); b = k[v] = { m, p, v: m.version, cw: v > 1, sh: a.filter(q => !ty(q) && G[q.id] === u[q.id]), own: a.filter(q => ty(q) || G[q.id] !== u[q.id]), over: a.some(q => !ty(q) && G[q.id] && G[q.id] !== u[q.id]), smp: a.some(ty), M: M.modelMatrix, P: M.projectionMatrix, V: M.viewMatrix, C: M.cameraPosition, O: M.isOrthographic, it: [], n: 0, ep: 0 } }
    if (!this.seen.has(g)) { this.seen.add(g); g.addEventListener('dispose', () => { g.gone = (g.gone || 0) + 1 }) }
    const gl = this.gl, pa = p.getAttributes(), im = o.isInstancedMesh ? o.instanceMatrix : null, at = [], A = g.index?.array; for (const n in pa) { const l = pa[n].location; if (l < 0) continue; let a = g.attributes[n] || (n === 'instanceMatrix' ? im : n === 'instanceColor' ? o.instanceColor : null); if (!a) continue; if (a.isInterleavedBufferAttribute) a = a.data; let e = this.bufs.get(a); const b = gl.getVertexAttrib(l, gl.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING); if (!e || e.b !== b) this.bufs.set(a, e = { a, b, v: a.version, n: a.array ? a.array.byteLength : -1 }); if (!at.includes(e)) at.push(e) }
    o[this.slot ? '_q1' : '_q0'] = { gen: this.gen, o, b, g, at, im, x: g.index, xv: g.index ? g.index.version : 0, d: g.gone || 0, vao: gl.getParameter(gl.VERTEX_ARRAY_BINDING), ty: A ? A.BYTES_PER_ELEMENT === 4 ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT : 0, sz: A ? A.BYTES_PER_ELEMENT : 0, c: 0 };
  }
  /** what is known about drawing this, if it is still true */
known(o, m, slot) {
    const q = slot ? o._q1 : o._q0; if (!q) return null; const b = q.b, g = q.g, A = q.at; if (q.gen !== this.gen || b.m !== m || b.v !== m.version || o.geometry !== g || g.index !== q.x || (q.x && q.x.version !== q.xv) || (g.gone || 0) !== q.d || (q.im && o.instanceMatrix !== q.im) || (b.smp && !this.tex) || o.matrixWorld.determinantAffine() < 0 !== b.cw) return null;
    for (let i = 0; i < A.length; i++) { const e = A[i], a = e.a; if (a.version === e.v) continue; const r = a.array, gl = this.gl, R = a.updateRanges; if (r.byteLength !== e.n) return null; gl.bindBuffer(gl.ARRAY_BUFFER, e.b); if (R && R.length) { for (const u of R) gl.bufferSubData(gl.ARRAY_BUFFER, u.start * r.BYTES_PER_ELEMENT, r, u.start, u.count); a.clearUpdateRanges() } else gl.bufferSubData(gl.ARRAY_BUFFER, 0, r); e.v = a.version } return q }
  begin(cam) { this.cam = cam; this.ep++; this.act.length = 0; this.F.setFromProjectionMatrix(PV.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)) }
  add(q, count = -1) { const o = q.o; if (o.frustumCulled && !this.F.intersectsObject(o)) return; const b = q.b; if (b.ep !== this.ep) { b.ep = this.ep; b.n = 0; this.act.push(b) } q.c = count; b.it[b.n++] = q }
  draw() {
    const { r, gl, act, cam, ep, G, tex } = this, st = r.state, inf = r.info.render; if (!act.length) return; const keep = gl.getParameter(gl.VERTEX_ARRAY_BINDING); let va = null, pr = null; act.sort((a, b) => a.p.id - b.p.id || a.m.id - b.m.id);
    for (let j = 0; j < act.length; j++) {
      const b = act[j], p = b.p, u = b.m.uniforms; if (p !== pr) { st.useProgram(p.program); pr = p }
      if (p.qe !== ep) { p.qe = ep; b.P?.setValue(gl, cam.projectionMatrix); b.V?.setValue(gl, cam.matrixWorldInverse); b.C?.setValue(gl, P0.setFromMatrixPosition(cam.matrixWorld)); b.O?.setValue(gl, cam.isOrthographicCamera === true); for (const q of b.sh) q.setValue(gl, G[q.id].value) }
      if (b.own.length) { if (b.smp) tex.resetTextureUnits(); for (const q of b.own) q.setValue(gl, u[q.id].value, tex); if (b.over) p.qe = 0 } st.setMaterial(b.m, b.cw);
      for (let i = 0; i < b.n; i++) {
        const q = b.it[i], o = q.o, g = q.g, d = g.drawRange, N = q.x ? q.x.count : g.attributes.position.count, s = Math.max(0, d.start), n = Math.min(d.start + d.count, N) - s, I = o.isInstancedMesh ? q.c >= 0 ? q.c : o.count : g.isInstancedBufferGeometry ? Math.min(g.instanceCount, g._maxInstanceCount ?? Infinity) : -1; if (n <= 0 || I === 0) continue;
        if (b.M) b.M.setValue(gl, o.matrixWorld); if (q.vao !== va) gl.bindVertexArray(va = q.vao);
        if (__DEV__) globalThis.QO = o; if (I < 0) q.x ? gl.drawElements(gl.TRIANGLES, n, q.ty, s * q.sz) : gl.drawArrays(gl.TRIANGLES, s, n); else q.x ? gl.drawElementsInstanced(gl.TRIANGLES, n, q.ty, s * q.sz, I) : gl.drawArraysInstanced(gl.TRIANGLES, s, n, I); inf.calls++; inf.triangles += n / 3 * (I < 0 ? 1 : I);
      }
    }
    gl.bindVertexArray(keep); act.length = 0;
  }
  walk(o) { const C = o.children; for (let i = 0; i < C.length; i++) { const c = C[i]; if (!c.visible) continue; if (this.shy && c.material && !this.hot.has(c.material)) { c.visible = false; this.hid.push(c); continue } if (c.isMesh && c.renderOrder === 0 && c.children.length === 0) { const q = this.known(c, c.material, 0); if (q) { this.add(q); c.visible = false; this.hid.push(c) } } else if (c.children.length) this.walk(c) } }
  /** the same as r.render(root, cam) */
  render(root, cam) {
    const r = this.r; if (!this.on) { r.render(root, cam); return } this.begin(cam); this.walk(root); try { this.draw(); this.want = true; this.slot = 0; r.render(root, cam) } finally { this.want = false; for (const o of this.hid) o.visible = true; this.hid.length = 0 }
  }
  /** one mesh with one material, nothing else in the picture */
  one(mesh, mat, cam) { const q = this.on && this.known(mesh, mat, 0); if (!q) return false; this.begin(cam); this.add(q); this.draw(); return true }
}
