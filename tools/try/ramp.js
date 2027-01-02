/* the Texan's way out, behind the gun on the ramp: await RA0(); RS() where it stands; RG(sec, hold) lets it run; RV(x,y,z, tx,ty,tz, fov) a camera in the frame of the hovercraft, RW(...) one in the world */
window.RR = () => D.S.rw.ramp;
window.RS = () => { const r = D.S.rw, s = r.ramp; if (!s) return JSON.stringify(['no ramp', r.st, r.tau, ERR.slice(-1)]); return JSON.stringify([r.st, s.st, 'ts ' + s.ts.toFixed(1), 'tau ' + r.tau.toFixed(2), 'v ' + r.v.toFixed(2), 'n ' + s.n, 'sand ' + s.sand, 'bs ' + s.bs.toFixed(2), 'ext ' + s.ext.toFixed(1), 'sees ' + s.sees, 'rdy ' + !!s.ready, 'try ' + s.tries, document.querySelector('#o-tc')?.classList.contains('on') ? document.querySelector('#o-tc').textContent : '', document.querySelector('#radio')?.textContent, ERR.length, ERR.slice(-1)]).slice(0, 760) };
window.RD = n => { D.pipe.have = false; for (let i = 0; i < (n || 5); i++) D.render(); };
window.RG = (sec, h, until) => { const n = Math.round(sec * 60); for (let i = 0; i < n; i++) { if (until && RR() && until(RR(), D.S.rw)) break; if (h !== window.H_) { window.H_ = h; mb(0, !!h) } D.step(1 / 60); if (i % 24 === 0) D.S.hud.tick(.2, innerWidth, innerHeight) } D.S.hud.tick(.2, innerWidth, innerHeight); RD(); return RS() };
window.RA0 = async () => { await D.rw(); D.IN.inp.active = D.IN.inp.nolock = true; return RS() };
/* a camera of my own */
window.RC = (a, b, f) => { const c = D.S.cam; c.position.copy(a); c.up.set(0, 1, 0); c.lookAt(b); c.fov = f || 60; c.updateProjectionMatrix(); c.updateMatrixWorld(true); D.pipe.vm.visible = false; D.FX.tick(0); RD(6); return RS() };
window.RV = (x, y, z, tx, ty, tz, f) => { const P = RR().P; return RC(new D.T.Vector3(x, y, z).applyMatrix4(P.matrixWorld), new D.T.Vector3(tx, ty, tz).applyMatrix4(P.matrixWorld), f) };
window.RW = (x, y, z, tx, ty, tz, f) => RC(new D.T.Vector3(x, y, z), new D.T.Vector3(tx, ty, tz), f);
1;
