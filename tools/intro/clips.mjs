// The war, running backwards, as it is on the television in the opening: filmed in the game itself.
// node build.mjs --dev && node tools/intro/clips.mjs <work dir> look|film [shot ...]        look: three moments of each; film: every frame, 480 x 360, as jpg
// A shot: which tape, from which second back to which, and where the camera stands and looks at the start and at the end (metres; y above the ground unless abs).
import http from 'http'; import fs from 'fs'; import path from 'path'; const { chromium } = await import('playwright').catch(() => import('/opt/npm-tools/node_modules/playwright/index.mjs'));
const [, , OUT, DO, ...WHICH] = process.argv, W = 480, H = 360, FPS = 24;
const SHOTS = {
  beach: { tape: 'beach', t: [237.2, 234.0], a: [[14, 2.2, 16], [30, 1.0, -30]], b: [[16, 2.4, 17], [28, .8, -30]], fov: [58, 54], n: 46 },                    // the shells go back up
  ship: { tape: 'ship', abs: 1, t: [241.4, 235.2], a: [[-6, 16.3, 44], [8, 14.6, 31]], b: [[-6, 16.3, 43], [8, 14.6, 31]], fov: [64, 62], n: 44 },              // a helicopter slides back on board
  barn: { tape: 'sandwich', t: [67, 62.7], a: [[40, 1.8, 34], [62, 5, 49]], b: [[41, 1.9, 34], [62, 6, 49]], fov: [62, 60], n: 42 },
  church: { tape: 'sandwich', t: [92.2, 86.6], a: [[-26, 1.7, 14], [-42, 13, -26]], b: [[-27, 1.8, 12], [-42, 14, -26]], fov: [62, 60], n: 40 },
  port: { tape: 'port', t: [100.8, 97.8], a: [[-10, 1.9, 46], [16, 7, 27]], b: [[-9, 2.0, 45], [17, 7, 27]], fov: [60, 56], n: 44 },                         // parachutes go up, a tank car is whole again
  bomb: { tape: 'bomb', t: [17.2, 13.3], a: [[-34, 1.8, -3.0], [20, 14, -8]], b: [[-33, 1.8, -3.0], [20, 14, -8]], fov: [62, 60], n: 44 },                    // the flash goes out, and it is a quiet afternoon
  boston: { tape: 'boston', abs: 1, t: [307.4, 301.2], a: [[-62, 46, 58], [58, 58, -126]], b: [[-60, 47, 55], [60, 60, -126]], fov: [55, 53], n: 48 },                    // a tower of thirty-four floors stands up again
  school: { tape: 'school', t: [294.4, 290.6], a: [[2, 1.6, 34], [-14, 3.2, 53]], b: [[1, 1.7, 35], [-14, 2.8, 53]], fov: [58, 54], n: 40 },                    // a school bus stops burning
  ash: { tape: 'ash', t: [14, 9], a: [[-37.5, 1.25, -24.0], [-41.5, 1.0, -30]], b: [[-38.0, 1.25, -24.7], [-41.5, 1.0, -30]], fov: [56, 54], n: 40 },          // a fire, a few hours before the first shot
  home: { tape: 'home', still: 1, t: [0, 1], a: [[2.6, 1.5, 131.0], [1.6, 3.6, 150]], b: [[2.2, 1.5, 132.0], [1.6, 3.6, 150]], fov: [56, 54], n: 60 }
};
const S = process.env.SHOTS ? JSON.parse(process.env.SHOTS) : SHOTS, L = (WHICH.length ? WHICH : Object.keys(S)).filter(k => S[k]);
const MT = { html: 'text/html', js: 'text/javascript', json: 'application/json', jpg: 'image/jpeg', webp: 'image/webp', png: 'image/png' };
const srv = http.createServer((q, r) => fs.readFile(path.join('dist', decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')), (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': MT[q.url.split('?')[0].replace(/\/$/, '/i.html').split('.').pop()] || 'application/octet-stream' }); r.end(d || '') })).listen(0); await new Promise(r => srv.once('listening', r));
const b = await chromium.launch({ ...(fs.existsSync('/usr/bin/google-chrome') ? { executablePath: '/usr/bin/google-chrome' } : {}), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox', '--mute-audio'] });
const setup = async ({ still }) => {                                       // the tape is threaded, and from then on only its clock is turned
  for (const e of document.body.children) if (e.id !== 'c') e.style.display = 'none'; const d = window.D; if (!still) { await d.S.more; await d.rw() } const r = d.S.rw; if (r) { r.st = 'film'; r.osd.clear(); r.osd.tick = () => { }; r.goal.tick = () => { }; r.tune = () => { }; r.radio = () => { }; r.ghostOn = false; r.me = null } d.S.player.alive = false; d.S.hud.tick = () => { };
  window.SHOOT = (s, k, dt, n = 1) => {
    const m = (p, q) => p.map((v, i) => v + (q[i] - v) * k), T = d.T, [a, A] = s.a, [z, Z] = s.b || s.a, g = (x, zz) => s.abs ? 0 : d.WD.floorAt(x, zz, 60, 1), p = m(a, z), q = m(A, Z), P = new T.Vector3(p[0], p[1] + (s.abs ? 0 : g(a[0], a[2]) + (g(z[0], z[2]) - g(a[0], a[2])) * k), p[2]), Q = new T.Vector3(q[0], q[1] + (s.abs ? 0 : g(a[0], a[2])), q[2]), v = Q.sub(P), c = d.cam, f = s.fov || [58, 58], h = Math.sin(k * 9) * .0035;
    const pose = () => { c.position.copy(P); c.rotation.set(Math.atan2(v.y, Math.hypot(v.x, v.z)) + h, Math.atan2(-v.x, -v.z) + h * .7, 0); c.fov = f[0] + (f[1] - f[0]) * k; c.updateProjectionMatrix(); c.updateMatrixWorld() }; pose(); const t = s.t[0] + (s.t[1] - s.t[0]) * k, r = d.S.rw;
    if (r) { r.v = r.want = (s.t[1] - s.t[0]) / (s.n / 24); r.tau = t - r.v * dt; d.step(dt); r.tau = t } else d.step(dt); pose(); d.pipe.vm.visible = false; const F = d.pipe.fx; F.fade = 0; F.vcr = 0; F.flash = 0; for (let i = 0; i < n; i++) d.render(); return document.getElementById('c').toDataURL('image/jpeg', .93)
  }; return r ? [r.T, r.men.length] : 'still'
};
const save = (f, u) => fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64'));
for (const tp of [...new Set(L.map(k => S[k].tape))]) {
  const l = L.filter(k => S[k].tape === tp), pg = await b.newPage({ viewport: { width: W, height: H } }); pg.on('pageerror', e => console.log(tp, 'PAGEERR', e.message)); const t0 = Date.now(); await pg.goto(`http://localhost:${srv.address().port}/?dev&quiet&seed=5&px=1&q=${process.env.Q || 2}${S[l[0]].qs || (tp === 'beach' ? '' : '&tape=' + tp)}`); await pg.waitForFunction('window.ready===true', null, { timeout: 600000 }); console.log(tp, await pg.evaluate(setup, { still: !!S[l[0]].still }), ((Date.now() - t0) / 1000 | 0) + ' s');
  for (const k of l) {
    const s = S[k]; s.n ||= 44; const t = Date.now();
    if (DO === 'look') for (const q of (s.at || [0, .5, 1])) { await pg.evaluate(([s, k]) => { for (let i = 8; i > 0; i--) SHOOT(s, Math.max(0, k - i / s.n), 1 / 24, 0) }, [s, q]); save(`${OUT}/clips/look_${k}_${q}.jpg`, await pg.evaluate(([s, k]) => SHOOT(s, k, 1 / 24, 4), [s, q])) }
    else { fs.mkdirSync(`${OUT}/clips/${k}`, { recursive: true }); await pg.evaluate(s => { for (let i = 0; i < 10; i++) SHOOT(s, 0, 1 / 24, i > 6 ? 1 : 0) }, s); for (let i = 0; i < s.n; i++) save(`${OUT}/clips/${k}/${String(i).padStart(3, '0')}.jpg`, await pg.evaluate(([s, k]) => SHOOT(s, k, 1 / 24), [s, i / (s.n - 1)])) }
    console.log(k, ((Date.now() - t) / 1000).toFixed(0) + ' s')
  } await pg.close()
} await b.close(); srv.close();
