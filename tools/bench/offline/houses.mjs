// which houses stand in a part of Boston, with their corners: offline.sh houses.mjs "[x0,x1,z0,z1]"
import * as MAP from 'game/lv/boston/map.js';
const [x0, x1, z0, z1] = JSON.parse(process.argv[2] || '[110,175,-80,30]'); const all = [...MAP.HOUSES.map((h, i) => ['H' + i, h]), ...MAP.BIG.map((h, i) => ['B' + i, h])];
for (const [n, h] of all) { const p = h.p || h[0]; const P = Array.isArray(p?.[0]) ? p : null; if (!P) { console.log(n, JSON.stringify(h).slice(0, 200)); continue } const xs = P.map(q => q[0]), zs = P.map(q => q[1]); if (Math.max(...xs) < x0 || Math.min(...xs) > x1 || Math.max(...zs) < z0 || Math.min(...zs) > z1) continue; console.log(n, h.n || '', 'h', h.h, P.map(q => q.map(v => +v.toFixed(1)).join(',')).join(' ')) }
