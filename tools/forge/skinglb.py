"""Glove and sleeve with their joint weights (strongest four per corner) -> one .glb: skinglb.py <work dir> <out.glb>"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/godot'))
from gltfw import GLB
WD, OUT = sys.argv[1:3]; g = GLB(); nodes = []
for n in ('glove', 'sleeve'):
    z = np.load(f'{WD}/{n}.npz'); P, N, U, W = (z[k].astype(np.float32) for k in ('P', 'N', 'UV', 'W')); j = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, j, 1); w[w < .004] = 0; w /= w.sum(1, keepdims=True); j[w == 0] = 0
    key = np.round(np.c_[P*1e5, N*200, U*8192], 0); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    nodes.append(g.node(name=n, mesh=g.mesh(n, [dict(pos=P[first], nrm=N[first], uv=U[first], joints=j[first], weights=w[first], idx=inv.reshape(-1), material=g.material(n))]))); print(n, len(first), 'verts', len(inv)//3, 'tris')
g.j['scenes'][0]['nodes'] = nodes; g.save(OUT)
