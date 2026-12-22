import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import fs from 'fs';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
for(const f of process.argv.slice(2)){const d=await io.read(f);const r=d.getRoot();let t=0,p=0;for(const n of r.listNodes()){const m=n.getMesh();if(m)for(const q of m.listPrimitives()){p++;t+=(q.getIndices()?q.getIndices().getCount():q.getAttribute('POSITION').getCount())/3}}
console.log(f.split('/').pop(),'tris',Math.round(t),'prims',p,'mats',r.listMaterials().length,'nodes',r.listNodes().length,'attr',r.listMeshes()[0]?.listPrimitives()[0]?.listSemantics().join(','),'anims',r.listAnimations().length)}
