/* everything a dev page needs: window.TD = 'next/try-<sha>/'; eval this; await BOOT(['stick.js']) */
window.CL = s => String(s).replace(/[?&=;]/g, '~').replace(/https~*:\/\/\S+/g, 'URL').slice(0, 900);
window.g_ = async f => (0, eval)(await (await fetch(TD + f)).text());
window.BOOT = async (more = []) => { sessionStorage.removeItem('hole'); await import(new URL(TD + 'h.js', location.href).href); const u = await up(38000); for (const f of ['s1.js', 'cam.js', 'ramp.js', ...more]) await g_(f); const st = document.createElement('style'); st.textContent = '#pause,#ttl{display:none!important}'; document.head.append(st); return CL(JSON.stringify(u)) };
1;
