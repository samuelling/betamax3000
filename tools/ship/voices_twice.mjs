// lines that begin with the same three words share one recording: this shows them. node tools/ship/voices_twice.mjs
import fs from 'fs';
const F = new Set(fs.readdirSync('sounds').filter(f => f.endsWith('.mp3')).map(f => f.replace('.mp3', ''))), key = t => 'vo_' + t.toLowerCase().split(' ').map(w => w.replace(/[^a-z]/g, '')).filter(Boolean).slice(0, 3).join('_');
const walk = d => fs.readdirSync(d).flatMap(f => fs.statSync(d + '/' + f).isDirectory() ? walk(d + '/' + f) : f.endsWith('.js') ? [d + '/' + f] : []); const by = {};
for (const p of walk('src')) { const s = fs.readFileSync(p, 'utf8'); for (const m of s.matchAll(/(['"`])([A-Z](?:\\.|(?!\1)[^\\\n])*)\1/g)) { const t = m[2].replace(/\\'/g, "'"), k = key(t); if (F.has(k)) ((by[k] ||= {})[t] ||= new Set()).add(p.replace('src/', '')) } }
for (const k in by) { const t = Object.keys(by[k]); if (t.length > 1) console.log(k + '\n   ' + t.map(x => x.slice(0, 110) + '  [' + [...by[k][x]].join(' ') + ']').join('\n   ')) }
