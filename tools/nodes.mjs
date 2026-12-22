import { NodeIO, getBounds } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
for(const f of process.argv.slice(2)){const d=await io.read(f);console.log('##',f.split('/').pop());
for(const n of d.getRoot().listNodes()){const m=n.getMesh();if(!m)continue;let b=getBounds(n);const r=x=>x.map(v=>+v.toFixed(2)).join(',');
let t=0;for(const q of m.listPrimitives())t+=(q.getIndices()?q.getIndices().getCount():q.getAttribute('POSITION').getCount())/3;
console.log(' ',n.getName(),'|',n.getParentNode()?.getName()||'-','|',Math.round(t),'|',m.listPrimitives().map(p=>p.getMaterial()?.getName()).join(','),'|',r(b.min),'>',r(b.max))}}
