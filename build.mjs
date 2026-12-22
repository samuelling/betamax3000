import * as esbuild from 'esbuild'; import fs from 'fs'; import path from 'path';
const cp = (a, b) => { fs.mkdirSync(b, { recursive: true }); for (const f of fs.readdirSync(a)) { const s = path.join(a, f), d = path.join(b, f); if (fs.statSync(s).isDirectory()) cp(s, d); else if (!fs.existsSync(d) || fs.statSync(d).mtimeMs < fs.statSync(s).mtimeMs || fs.statSync(d).size !== fs.statSync(s).size) fs.copyFileSync(s, d) } };
await esbuild.build({ entryPoints: ['src/main.js'], bundle: true, minify: !process.argv.includes('--dev'), format: 'esm', target: 'es2022', outfile: 'dist/game.js', legalComments: 'none' });
cp('public', 'dist'); fs.copyFileSync('src/index.html', 'dist/index.html'); console.log('built', (fs.statSync('dist/game.js').size / 1024 | 0) + ' KB');
