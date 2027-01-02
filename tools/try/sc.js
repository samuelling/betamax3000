// Watertown High in the running game (?peek&side=walk, after ex.js): BM_([[x, y, z] …], gap) sets off charges; AT3 stands you there; SEE([[x, y, z, dx, dz, pitch, name] …]) shows those views; HOLD_(sec, [moments]) holds T
window.V3 = (x, y, z) => PEEK.S.cam.position.clone().set(x, y, z); window.BM_ = async (l, gap = .25) => { for (const [x, y, z] of l) { PEEK.FX.explosion(V3(x, y, z), 1.5, { w: 1.45, nodig: true }); await w_(gap) } };
window.AT3 = (x, y, z, dx, dz, p) => { STAND(x, z, dx, dz, p); PEEK.S.player.pos.y = y };
window.SEE = async (l, wait = 2.2, cols = 2) => { const o = []; for (const [x, y, z, dx, dz, p, n] of l) { AT3(x, y, z, dx, dz, p); await w_(wait); AT3(x, y, z, dx, dz, p); await SHOOT_(.3, [.1]); o.push([SH_[0][0], n || '']) } PUT(o, cols); return ERR.join('|') };
window.HOLD_ = async (sec, T) => { const r = await SHOOT_(sec, T, async () => { key('KeyT', 1); await w_(sec); key('KeyT', 0) }); return r };
window.WG = () => PEEK.RU.sites.filter(s => /^wh/.test(s.id)).map(s => s.id + ' ' + (s.r ? s.r.gone + '/' + s.r.s.n + ' moving ' + s.r.mv.length : 'whole')).join(', ') + ' ready ' + PEEK.S.lv.ex.goes.net.P.map(q => q.done ? 1 : 0).join('');
window.INN = async () => { const r = await EX(); let t = 0; while (!PEEK.S.ms && t++ < 60) await w_(.25); await w_(2); return r };
'sc';
