"""Pictures of solved grips: gripview.py <work dir> <geometry dir> src/grips.json <out jpg> name [name...] [@az,el,dist ...]"""
PARTS = {'s': ['mk22_main', 'mk22_bolt', 'mk22_trig'], 'm7': ['spear_main', 'spear_mag', 'spear_side', 'spear_fg', 'spear_trig', 'spear_sel', 'spear_boltrel'], 'p': ['pistol_main', 'pistol_slide', 'pistol_catch', 'pistol_safety', 'pistol_mag', 'pistol_trig'], 'a': ['at4_main', 'at4_cock', 'at4_safe', 'at4_btn'], 'f': ['frag_main', 'frag_lever'], 'm': ['fifty_main', 'fifty_trig'], 'c': ['clacker_main', 'clacker_lev']}
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
WD, GD, GJ, OUT = sys.argv[1:5]; names = [a for a in sys.argv[5:] if a[0] != '@']; vw = [tuple(float(x) for x in a[1:].split(',')) for a in sys.argv[5:] if a[0] == '@'] or [(-60, 12, .5), (60, 12, .5), (0, 40, .5), (150, -25, .42)]
_a = sys.argv; sys.argv = ['x', WD, GD, '/dev/null']; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grip.py')).read().split('#--- grips')[0]); sys.argv = _a; WD, GD, GJ, OUT = _a[1:5]
from forge import *
import cv2
def mat(name, c, r=.6, m=0): k = bpy.data.materials.new(name); k.use_nodes = True; b = k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m; return k
def soup(T, name, m): V, inv = np.unique(np.round(T.reshape(-1, 3), 5), axis=0, return_inverse=True); f = inv.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; o = obj(V, f, 1, 'main', False); bpy.context.view_layer.objects.active = o; o.data.materials.append(m); return o
gj = json.load(open(GJ)); Pg, Wg, Ug = g['P'].astype(float), g['W'].astype(float), g['UV']; Wg = Wg.copy(); Wg[:, 3] += Wg[:, :3].sum(1); Wg[:, :3] = 0; ims = []; res = tuple(int(x) for x in os.environ.get('RES', '480x380').split('x'))
for n in names:
    reset(); G = gj[n] if n in gj else None; mg = mat('gun', (.10, .10, .09), .5); mh = mat('hand', (.33, .36, .38), .8)
    for h in [q for q in (G if isinstance(G, list) else [G])]:
        q = np.array(h['q']); X = pose(q, Pg, Wg) @ np.array(h['R']).T + np.array(h['t']); X = X*np.array([-1, 1, 1]) if h.get('left') else X; V, inv = np.unique(np.round(X, 6), axis=0, return_inverse=True); f = inv.reshape(-1, 3); f = f[:, ::-1] if h.get('left') else f; o = obj(V, f, 1, 'main', True); uv = Ug.copy(); uv[:, 1] = 1-uv[:, 1]; uv = uv.reshape(-1, 3, 2); uv = uv[:, ::-1] if h.get('left') else uv; setuv(o, uv.reshape(-1, 2)); preview_mat(o, 'glove', os.environ.get('TEX', 'work/forge/tex'))
    for p in PARTS[n.split('_')[0]]: soup(np.fromfile(f'{GD}/{p}.f32', np.float32).reshape(-1, 3, 3).astype(float), p, mg)
    c = np.array(h['t'])*([-1, 1, 1] if h.get('left') else [1, 1, 1]) + np.array([0, .0, -.05]); shoot(f'/tmp/_g_{n}.jpg', [(c, *v) for v in vw], res, int(os.environ.get('SPP', 10)), 70, 4); ims.append(cv2.imread(f'/tmp/_g_{n}.jpg')); cv2.putText(ims[-1], n, (10, 26), cv2.FONT_HERSHEY_SIMPLEX, .8, (20, 20, 200), 2)
w = max(i.shape[1] for i in ims); cv2.imwrite(OUT, np.vstack([cv2.copyMakeBorder(i, 0, 4, 0, w-i.shape[1], cv2.BORDER_CONSTANT) for i in ims]), [cv2.IMWRITE_JPEG_QUALITY, 88])
