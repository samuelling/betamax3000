// Fetches scanned models from Poly Haven (CC0) into work/ph/<id>.glb: node tools/ph.mjs [id ...]   (pack.mjs calls this for whatever is missing)
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { execFileSync } from 'child_process'; import fs from 'fs'; import path from 'path';
const get = (u, f) => { execFileSync('curl', ['-sSL', '--fail', '--retry', '3', '-m', '180', '-o', f, u]) };
export async function fetchPH(id) {
  const out = `work/ph/${id}.glb`; if (fs.existsSync(out)) return out; const d = `work/ph/_${id}`; fs.mkdirSync(d, { recursive: true }); get(`https://api.polyhaven.com/files/${id}`, `${d}/files.json`); const g = JSON.parse(fs.readFileSync(`${d}/files.json`)).gltf['1k'].gltf; get(g.url, `${d}/m.gltf`);
  for (const [p, f] of Object.entries(g.include)) { const q = path.join(d, p); fs.mkdirSync(path.dirname(q), { recursive: true }); get(f.url, q) } const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); await io.write(out, await io.read(`${d}/m.gltf`)); fs.rmSync(d, { recursive: true }); return out;
}
if (process.argv[1].endsWith('ph.mjs')) for (const id of process.argv.slice(2)) console.log(await fetchPH(id), (fs.statSync(`work/ph/${id}.glb`).size / 1e6).toFixed(1) + ' MB');
