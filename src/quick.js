// Drawing without the paperwork. three.js looks up and checks everything about a thing every time it draws it, about nine microseconds a time on a fast Mac, and there
// are fifteen hundred draws in a frame. Nearly all of them are exactly as they were a frame ago. So three.js draws each thing once, and from then on its vertex array,
// its program and its settings are known here and it goes straight to the driver. Whatever has changed shape goes back to three.js for a frame. Every value is still set
// through three's own setters and state, so the two can take turns without confusing each other.
import * as T from 'three';
const SAMP = new Set([0x8b5e, 0x8b5f, 0x8b60, 0x8b62, 0x8dc1, 0x8dc4, 0x8dc5, 0x8dca, 0x8dcb, 0x8dcc, 0x8dcf, 0x8dd2, 0x8dd3, 0x8dd4, 0x8dd7]), P0 = new T.Vector3(), PV = new T.Matrix4(), NOP = T.Object3D.prototype.onBeforeRender;
const vers = a => { let n = 0; for (let i = 0; i < a.length; i++) n += a[i].version; return n };
export class Quick {
  constructor(r, G) {
    Object.assign(this, { r, G, gl: r.getContext(), on: true, want: false, slot: 0, ep: 1, tex: null, act: [], hid: [], mats: new WeakMap(), seen: new WeakSet(), F: new T.Frustum(), cam: null, n: 0 }); const rb = r.renderBufferDirect;
    r.renderBufferDirect = (c, s, g, m, o, gr) => { rb.call(r, c, s, g, m, o, gr); if (this.want && gr === null) this.learn(o, g, m) };
  }
  /** three.js has just drawn this: remember how */
  learn(o, g, m) {
    if (!o.isMesh || o.isSkinnedMesh || o.isBatchedMesh || !m.isShaderMaterial || m.transparent || m.wireframe || o.morphTargetInfluences || o.onBeforeRender !== NOP) return; const p = this.r.properties.get(m).currentProgram; if (!p) return; const U = p.getUniforms(), M = U.map; if (M.modelViewMatrix || M.normalMatrix) return;
    if (!this.tex) { const C = U.constructor, up = C.upload; if (!this.spy) { this.spy = true; C.upload = (a, b, c, t) => { this.tex = t; C.upload = up; return up.call(C, a, b, c, t) } } }
    let k = this.mats.get(m); if (!k) this.mats.set(m, k = []); const v = (o.isInstancedMesh ? 1 : 0) + (o.matrixWorld.determinant() < 0 ? 2 : 0); let b = k[v];
    if (!b || b.p !== p || b.v !== m.version) { const G = this.G, u = m.uniforms, a = U.seq.filter(q => u[q.id]), ty = q => SAMP.has(q.type); b = k[v] = { m, p, v: m.version, cw: v > 1, sh: a.filter(q => !ty(q) && G[q.id] === u[q.id]), own: a.filter(q => ty(q) || G[q.id] !== u[q.id]), over: a.some(q => !ty(q) && G[q.id] && G[q.id] !== u[q.id]), smp: a.some(ty), M: M.modelMatrix, P: M.projectionMatrix, V: M.viewMatrix, C: M.cameraPosition, O: M.isOrthographic, it: [], n: 0, ep: 0 } }
    if (!this.seen.has(g)) { this.seen.add(g); g.addEventListener('dispose', () => { g.gone = (g.gone || 0) + 1 }) }
    const at = Object.values(g.attributes).map(a => a.isInterleavedBufferAttribute ? a.data : a), im = o.isInstancedMesh ? o.instanceMatrix : null; if (g.index) at.push(g.index); if (im) at.push(im); if (o.instanceColor) at.push(o.instanceColor); const A = g.index?.array, gl = this.gl;
    o[this.slot ? '_q1' : '_q0'] = { o, b, g, at, im, x: g.index, d: g.gone || 0, v: vers(at), vao: gl.getParameter(gl.VERTEX_ARRAY_BINDING), ty: A ? A.BYTES_PER_ELEMENT === 4 ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT : 0, sz: A ? A.BYTES_PER_ELEMENT : 0, c: 0 };
  }
  /** what is known about drawing this, if it is still true */
  known(o, m, slot) { const q = slot ? o._q1 : o._q0; if (!q) return null; const b = q.b, g = q.g; return b.m === m && b.v === m.version && o.geometry === g && g.index === q.x && (g.gone || 0) === q.d && (!q.im || o.instanceMatrix === q.im) && vers(q.at) === q.v && (this.tex || !b.smp) ? q : null }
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
        if (I < 0) q.x ? gl.drawElements(gl.TRIANGLES, n, q.ty, s * q.sz) : gl.drawArrays(gl.TRIANGLES, s, n); else q.x ? gl.drawElementsInstanced(gl.TRIANGLES, n, q.ty, s * q.sz, I) : gl.drawArraysInstanced(gl.TRIANGLES, s, n, I); inf.calls++; inf.triangles += n / 3 * (I < 0 ? 1 : I);
      }
    }
    gl.bindVertexArray(keep); act.length = 0;
  }
  walk(o) { const C = o.children; for (let i = 0; i < C.length; i++) { const c = C[i]; if (!c.visible) continue; if (c.isMesh && c.renderOrder === 0 && c.children.length === 0) { const q = this.known(c, c.material, 0); if (q) { this.add(q); c.visible = false; this.hid.push(c) } } else if (c.children.length) this.walk(c) } }
  /** the same as r.render(root, cam) */
  render(root, cam) {
    const r = this.r; if (!this.on) { r.render(root, cam); return } this.begin(cam); this.walk(root); try { this.draw(); this.want = true; this.slot = 0; r.render(root, cam) } finally { this.want = false; for (const o of this.hid) o.visible = true; this.hid.length = 0 }
  }
  /** one mesh with one material, nothing else in the picture */
  one(mesh, mat, cam) { const q = this.on && this.known(mesh, mat, 0); if (!q) return false; this.begin(cam); this.add(q); this.draw(); return true }
}
