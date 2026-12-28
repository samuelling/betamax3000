"""The pines, taken from life: Poly Haven's "Pine Tree 01" and "Pine Sapling Medium" (CC0), which are millions of needles each, turned into something a
graphics card can draw a hundred of. Where every twig, branch and trunk of the six trees is gets written to forge/pines.json; the seven kinds of twig, and
eight whole branches with everything on them for further off, are photographed from above into one picture (colour and cut-out, bend and light let through).
usage: python tools/forge/pines.py <dir with pine_tree_01/pine_tree_01.blend and pine_sapling_medium/...> [parse] [bake]"""
import sys, os, json, math, pickle, numpy as np
D = sys.argv[1]; WHAT = set(sys.argv[2:]) or {'parse', 'bake'}; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE+'/../..'; WORK = D+'/_pines'; os.makedirs(WORK, exist_ok=True); rng = np.random.default_rng(4)
SRC = [('pine_tree_01', 'abc'), ('pine_sapling_medium', 'abc')]; TW = 'abcdefg'; CELL = 512
yup = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)                                                # Blender's up is z, ours is y
FR = {**{k: (-.45, .45, -.04, .86) for k in 'abcfg'}, **{k: (-.25, .25, -.02, .48) for k in 'de'}}                # what each twig's picture covers, metres: x0 x1 y0 y1

def kabsch(S, V):
    a = S.mean(0); b = V.mean(0); U, s, Vt = np.linalg.svd((S-a).T@(V-b)); E = np.array([1, 1, np.sign(np.linalg.det(Vt.T@U.T))]); R = Vt.T@np.diag(E)@U.T; c = (s*E).sum()/((S-a)**2).sum(); t = b-c*R@a; return R, c, t, np.abs((c*(R@S.T)).T+t-V).max()
def rings(P):
    """a tube's points, five or three round: where its middle runs, and how thick it is"""
    best = None
    for k in (5, 3, 13, 18, 9, 6, 26, 27, 8, 10, 12):
        if len(P) % k: continue
        q = P.reshape(-1, k, 3); c = q.mean(1); r = np.linalg.norm(q-c[:, None], axis=2); e = (r.std(1)/(r.mean(1)+1e-9)).mean()
        if best is None or e < best[0]-.004: best = (e, c, r.mean(1), k)
    return best
def thin(C, R, n):
    """fewer points along a line, evenly"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, C[:, i]) for i in range(3)], 1), np.interp(t, s, R), s[-1]
def near(P, C):
    """each point's nearest place on a line: how far off, and how far along (0 to 1)"""
    a, b = C[:-1], C[1:]; d = b-a; t = np.clip(((P[:, None]-a)*d).sum(2)/np.maximum((d*d).sum(1), 1e-9), 0, 1); q = a+d*t[..., None]; e = np.linalg.norm(P[:, None]-q, axis=2); i = e.argmin(1); return e[np.arange(len(P)), i], (i+t[np.arange(len(P)), i])/len(a)

if 'parse' in WHAT:
    import bpy; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; trees = {}
    for src, which in SRC:
        bpy.ops.wm.open_mainfile(filepath=f'{D}/{src}/{src}.blend')
        def verts(m): v = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(np.float64)
        def ints(c, a): v = np.empty(len(c), np.int32); c.foreach_get(a, v); return v
        tw = {k: verts(bpy.data.objects[f'{src}_twig_{k}_LOD2'].data) for k in TW}
        for w in which:
            o = bpy.data.objects[f'{src}_{w}_LOD2']; m = o.data; V = verts(m); n = len(V); mats = [s.material.name if s.material else '' for s in o.material_slots]; mi, lt, ls, li = ints(m.polygons, 'material_index'), ints(m.polygons, 'loop_total'), ints(m.polygons, 'loop_start'), ints(m.loops, 'vertex_index')
            dV = np.linalg.norm(np.diff(V, axis=0), axis=1); used = np.zeros(n, bool); T = []
            for k, S in sorted(tw.items(), key=lambda x: -len(x[1])):       # a twig is the same points in the same order, moved: find the run of points whose spacing matches
                q = len(S); dS = np.linalg.norm(np.diff(S, axis=0), axis=1); J = [j for j in np.argsort(-dS)[:9] if dS[j] > 1e-4]; N = n-q+1; R = np.stack([dV[j:j+N]/dS[j] for j in J]); mu = R.mean(0)
                for i in np.nonzero((R.std(0) < .02*mu) & (mu > .05))[0]:
                    if used[i:i+q].any(): continue
                    Ro, c, t, e = kabsch(S, V[i:i+q])
                    if e < .02*c: T.append(({'c': 'cg', 'a': 'af'}.get(k, k)[rng.integers(2)] if k in 'ac' else k, Ro, c, t)); used[i:i+q] = True
            def parts(name):
                f = np.nonzero(mi == [i for i, x in enumerate(mats) if name in x][0])[0]; e = np.concatenate([np.stack([li[ls[f]+s], li[ls[f]+(s+1) % 3]], 1) for s in range(3)]+[np.stack([li[ls[f[lt[f] == 4]]+2], li[ls[f[lt[f] == 4]]+3]], 1)]); lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1]; vs = np.unique(e); return [V[vs[lab[vs] == u]] for u in np.unique(lab[vs])]
            B = [rings(p) for p in parts('_bark')]
            if src == 'pine_tree_01':                                        # the scanned trunk: cut across at thirty heights, and how far out it is all round
                P = parts('_trunk_')[0]; top = P[:, 2].max(); zs = np.r_[-.06, .02, .10, .22, .40, .65, 1.0, 1.5, np.linspace(2.2, top-.15, 19)]; ring = []; c = P[P[:, 2] < .6][:, :2].mean(0)
                for z in zs:
                    h = .05+.012*z; q = P[np.argsort(np.abs(P[:, 2]-z))[:max(24, (np.abs(P[:, 2]-z) < h).sum())]][:, :2]; c = np.median(q, axis=0)
                    for _ in range(6): r = np.linalg.norm(q-c, axis=1); r0 = np.median(r); c = q[r <= 1.6*r0].mean(0)
                    r = np.linalg.norm(q-c, axis=1); a = np.arctan2(q[:, 1]-c[1], q[:, 0]-c[0]); ra = []
                    for j in range(12): d = np.abs((a-j/12*2*np.pi+np.pi) % (2*np.pi)-np.pi); s = (d < .32) & (r < (2.6 if z < .3 else 1.45)*r0); ra.append(np.median(r[s]) if s.sum() > 2 else r0)
                    ring.append([c[0], c[1], z, *ra])
                trunk = np.array(ring)
            else: i = max(range(len(B)), key=lambda i: B[i][1][:, 2].max()-B[i][1][:, 2].min()); e, C, R, k = B.pop(i); C, R, L = thin(C, R, 16); trunk = np.c_[C, np.repeat(R[:, None], 12, 1)]
            tc = trunk[:, :3]; br = []
            for e, C, R, k in B:
                if np.linalg.norm(C[0]-C[-1]) < .12: continue
                if R[0] < R[-1]: C, R = C[::-1], R[::-1]
                d = near(C[:1], tc)[0][0]; r_ = np.interp(C[0, 2], tc[:, 2], trunk[:, 3:].mean(1)); br.append(dict(C=C, R=R, L=np.linalg.norm(np.diff(C, axis=0), axis=1).sum(), main=d < r_+.12))
            # which branch each twig and side branch grows on, and so what a whole branch is made of
            M = [b for b in br if b['main']]; pos = np.array([t[3] for t in T]); dist = np.stack([near(pos, b['C'])[0] for b in br], 1); own = dist.argmin(1)
            for i, b in enumerate(br): b['up'] = i if b['main'] else None
            for _ in range(4):
                for i, b in enumerate(br):
                    if b['up'] is None:
                        d = [(near(b['C'][:1], a['C'])[0][0] if a is not b and a['up'] is not None else 9, a['up']) for a in br]; q = min(d, key=lambda x: x[0])
                        if q[0] < .3: b['up'] = q[1]
            dead = [rings(p) for p in parts('dead')]
            trees[f'{"pt" if src == "pine_tree_01" else "ps"}_{w}'] = dict(trunk=trunk, br=br, tw=T, own=own, dead=[p for p in parts('dead')]); print(src, w, 'twigs', len(T), 'branches', len(br), 'from the trunk', len(M), 'height %.1f' % V[:, 2].max(), 'twigs left without a branch', sum(1 for i in own if br[i]['up'] is None), 'lengths', np.percentile([b['L'] for b in M], [0, 25, 50, 75, 100]).round(1))
    pickle.dump(trees, open(WORK+'/trees.pkl', 'wb'))

# where everything is in the picture, 2048 square: name -> x y w h in pixels
AT = {**{f'{k}_t': (i*512, 0, 512, 512) for i, k in enumerate('abcf')}, 'g_t': (0, 512, 512, 512), 'd_t': (512, 512, 256, 256), 'e_t': (768, 512, 256, 256), 'd_s': (512, 768, 256, 256), 'e_s': (768, 768, 256, 256), **{f'{k}_s': (1024+(i % 2)*512, 512+(i//2)*256, 512, 256) for i, k in enumerate('abcf')}, **{f'{i}_t': (i*256, 1024, 256, 256) for i in range(8)}, **{f'{i}_s': (i*256, 1280, 256, 256) for i in range(8)}}
AT['g_s'] = AT['c_s']; AT['f_s'] = AT['a_s']                                                                     # f and g are a and c with a few more needles
def frame(b, trees_=None):
    """a branch's own directions: across, along, up"""
    a = b['C'][-1]-b['C'][0]; a = a/np.linalg.norm(a); u = np.array([0, 0, 1.])-a*a[2]; u = np.array([1., 0, 0]) if np.linalg.norm(u) < .15 else u; u = u/np.linalg.norm(u); return np.stack([np.cross(a, u), a, u], 1), b['C'][0]
def whole(t, i):
    """branch i with all that grows on it: its lines, and its twigs"""
    return [b for b in t['br'] if b['up'] == i], [w for w, o in zip(t['tw'], t['own']) if t['br'][o]['up'] == i]
if 'bake' in WHAT:
    import bpy; from mathutils import Matrix, Vector; trees = pickle.load(open(WORK+'/trees.pkl', 'rb')); src = 'pine_tree_01'; bpy.ops.wm.open_mainfile(filepath=f'{D}/{src}/{src}.blend'); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    for o in list(sc.objects): o.hide_render = True
    twig = {}
    for k in TW:
        o = bpy.data.objects[f'{src}_twig_{k}']; g = o.modifiers[0].node_group; out = [n for n in g.nodes if n.type == 'GROUP_OUTPUT' and n.is_active_output][0]; l = out.inputs[0].links[0]; r = g.nodes.new('GeometryNodeRealizeInstances'); a = l.from_socket; g.links.remove(l); g.links.new(a, r.inputs[0]); g.links.new(r.outputs[0], out.inputs[0])
    dg.update()
    for k in TW:
        o = bpy.data.objects[f'{src}_twig_{k}']; o.hide_set(False) if o.name in bpy.context.view_layer.objects else None
        if o.name not in sc.collection.all_objects: sc.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get(); mt = bpy.data.materials[f'{src}_twig']
    for k in TW: o = bpy.data.objects[f'{src}_twig_{k}']; me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.materials.clear(); me.materials.append(mt); twig[k] = me; print('twig', k, len(me.polygons), 'faces')
    nt = mt.node_tree; mo = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output][0]; tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and 'diff' in n.image.name][0]; em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(em.outputs[0], mo.inputs[0]); gm = nt.nodes.new('ShaderNodeNewGeometry'); ma = nt.nodes.new('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = (.5, .5, .5); ma.inputs[2].default_value = (.5, .5, .5); nt.links.new(gm.outputs['Normal'], ma.inputs[0]); ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .16; ao.samples = 8
    bk = bpy.data.materials.new('wood'); bk.use_nodes = True; bn = bk.node_tree; bo = [n for n in bn.nodes if n.type == 'OUTPUT_MATERIAL'][0]; be = bn.nodes.new('ShaderNodeEmission'); bn.links.new(be.outputs[0], bo.inputs[0]); bg = bn.nodes.new('ShaderNodeNewGeometry'); bm = bn.nodes.new('ShaderNodeVectorMath'); bm.operation = 'MULTIPLY_ADD'; bm.inputs[1].default_value = (.5, .5, .5); bm.inputs[2].default_value = (.5, .5, .5); bn.links.new(bg.outputs['Normal'], bm.inputs[0]); bc = bn.nodes.new('ShaderNodeRGB'); bc.outputs[0].default_value = (.085, .062, .046, 1); ba = bn.nodes.new('ShaderNodeAmbientOcclusion'); ba.inputs['Distance'].default_value = .16; ba.samples = 8
    PASS = {'col': (tex.outputs[0], bc.outputs[0]), 'nor': (ma.outputs[0], bm.outputs[0]), 'ao': (ao.outputs[1] if ao.outputs[1].name == 'AO' else ao.outputs['AO'], ba.outputs['AO'])}
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.type = 'ORTHO'; sc.camera = cam; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'; sc.render.use_compositing = False; sc.render.use_sequencer = False
    def shot(name, x0, x1, y0, y1, side):
        """from above: across is to the right, along is up. From its side: along is to the right, up is up"""
        w, h = AT[name][2:]; sc.render.resolution_x, sc.render.resolution_y = w*2, h*2; sc.render.resolution_percentage = 100; cam.data.ortho_scale = x1-x0; cx, cy = (x0+x1)/2, (y0+y1)/2; cam.data.clip_end = 30
        cam.matrix_world = Matrix(((0, 0, 1, 10), (1, 0, 0, cx), (0, 1, 0, cy), (0, 0, 0, 1))) if side else Matrix(((1, 0, 0, cx), (0, 1, 0, cy), (0, 0, 1, 10), (0, 0, 0, 1)))
        for p, (a, b) in PASS.items(): nt.links.new(a, em.inputs[0]); bn.links.new(b, be.inputs[0]); sc.view_settings.view_transform = 'Standard' if p == 'col' else 'Raw'; sc.render.filepath = f'{WORK}/{name}_{p}.png'; bpy.ops.render.render(write_still=True)
    def put(me, m): o = bpy.data.objects.new('x', me); o.matrix_world = Matrix(np.asarray(m).tolist()); sc.collection.objects.link(o); return o
    def rod(C, R):
        c = bpy.data.curves.new('b', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1.; c.bevel_resolution = 1; q = c.splines.new('POLY'); q.points.add(len(C)-1)
        for a, v, r in zip(q.points, C, R): a.co = (*v, 1); a.radius = max(r, .004)
        c.materials.append(bk); o = bpy.data.objects.new('b', c); sc.collection.objects.link(o); return o
    I4 = np.eye(4)
    for k in TW:
        o = put(twig[k], I4); x0, x1, y0, y1 = FR[k]; shot(k+'_t', x0, x1, y0, y1, False)
        if k in 'abc': shot(k+'_s', y0, y1, -.28, .17, True)
        if k in 'de': shot(k+'_s', y0, y1, -.25, .25, True)
        bpy.data.objects.remove(o)
    # eight whole branches, long and short, broad and narrow; how far each reaches along and across is what one is chosen by for a branch that has no picture of its own
    def size(t, i):
        F, o = frame(t['br'][i]); br, tws = whole(t, i); P = np.concatenate([b['C'] for b in br]+[np.array([w[3]+w[2]*w[1]@np.array([x, y, z]) for w in tws for x, y, z in ((-.22, .5, 0), (.22, .5, 0), (0, .75, 0), (0, .4, -.18), (0, .4, .1))]).reshape(-1, 3)]); q = (P-o)@F; return [np.percentile(q[:, 1], 99.5), np.percentile(np.abs(q[:, 0]), 99), *np.percentile(q[:, 2], [.5, 99.5]), len(tws)]
    ALL = [(n, i, size(t, i)) for n, t in trees.items() for i, b in enumerate(t['br']) if b['main'] and len(whole(t, i)[1]) > 2]; pick = []
    for lo, hi, wide in ((3.2, 9, 1), (3.0, 9, 0), (2.4, 3.2, 1), (2.4, 3.2, 0), (1.7, 2.4, 1), (1.7, 2.4, 0), (1.1, 1.7, 1), (.6, 1.3, 0)):
        c = [x for x in ALL if lo <= x[2][0] < hi and x[:2] not in [y[:2] for y in pick]]; c.sort(key=lambda x: x[2][1]/x[2][0]); pick.append(c[int(len(c)*(.72 if wide else .28))])
    CL = []
    for j, (n, i, z) in enumerate(pick):
        t = trees[n]; F, o = frame(t['br'][i]); br, tws = whole(t, i); ob = [rod((b['C']-o)@F, b['R']) for b in br]; m = np.eye(4)
        for k, R, c, p in tws: m[:3, :3] = F.T@(R*c); m[:3, 3] = F.T@(p-o); ob.append(put(twig[k], m))
        L = z[0]*1.03; W = max(L*.5, z[1]*1.02); S = max(L, 2*W); shot(f'{j}_t', -S/2, S/2, -.02*S, .98*S, False); c = (z[2]+z[3])/2; shot(f'{j}_s', -.02*S, .98*S, c-S/2, c+S/2, True); CL.append(dict(S=S, along=z[0], wide=z[1], z=[z[2], z[3]], c=c, n=len(tws))); print('branch', j, n, i, np.round(z, 2), 'S %.2f' % S)
        for x in ob: bpy.data.objects.remove(x)
    pickle.dump((CL, ALL), open(WORK+'/clusters.pkl', 'wb'))
if 'bake' in WHAT or 'join' in WHAT:
    from PIL import Image; import cv2; N = 2048; A = np.zeros((N, N, 4), np.float32); B = np.zeros((N, N, 3), np.float32); B[..., :2] = .5; done = set()
    for name, (x, y, w, h) in AT.items():
        if not os.path.exists(f'{WORK}/{name}_col.png'): continue
        r = lambda p: cv2.cvtColor(cv2.imread(f'{WORK}/{name}_{p}.png', -1), cv2.COLOR_BGRA2RGBA).astype(np.float32)/65535; c, n, o = r('col'), r('nor'), r('ao'); a = c[..., 3:]; big = name[0].isdigit()
        col = (c[..., :3]**2.2)*(o[..., :1]**.75*.8+.2); half = lambda v: v.reshape(h, 2, w, 2, -1).mean((1, 3)); al = half(a); C = half(col*a)/np.maximum(al, 1e-4); nn = half(n[..., :3]*a)/np.maximum(al, 1e-4)*2-1
        # seen from its side the picture's right is along the branch and its depth is across: turn the bend into the card's own directions
        nn = np.stack([nn[..., 1], nn[..., 2], nn[..., 0]], -1) if name.endswith('_s') else nn; nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-3); nn[..., :2] *= np.sign(nn[..., 2:3])
        # (how much of a pixel is really covered, and no more than that: whoever cuts it out makes it stronger, src/plants.js. A needle thinner than a pixel lets the rest of the sky through)
        for _ in range(24):                                                                                        # colour runs out past the edge, so nothing dark bleeds in when it is made small
            m = al[..., 0] > .02 if _ == 0 else m2; K = np.ones((3, 3), np.float32); wsum = cv2.filter2D(m.astype(np.float32), -1, K); g = lambda v: cv2.filter2D(v*m[..., None], -1, K)/np.maximum(wsum, 1e-3)[..., None]; e = (~m) & (wsum > 0); C[e] = g(C)[e]; nn[e] = g(nn)[e]; m2 = m | e
        C[~m2] = C[m2].mean(0) if m2.any() else 0; green = np.clip((C[..., 1]-C[..., 0]*.82)/np.maximum(C[..., 1], 1e-3)*4, 0, 1)
        A[y:y+h, x:x+w, :3] = np.clip(C, 0, 1)**(1/2.2); A[y:y+h, x:x+w, 3] = al[..., 0]; B[y:y+h, x:x+w, 0] = nn[..., 0]*.5+.5; B[y:y+h, x:x+w, 1] = nn[..., 1]*.5+.5; B[y:y+h, x:x+w, 2] = green*.62; done.add(name)
    a8 = (A*255+.5).clip(0, 255).astype(np.uint8); Image.fromarray(a8, 'RGBA').save(WORK+'/pines_b.png'); Image.fromarray((B*255+.5).clip(0, 255).astype(np.uint8)).save(WORK+'/pines_n.png'); print('cells', len(done), 'covered %.1f%%' % ((A[..., 3] > .5).mean()*100))
    X = ROOT+'/public/a/x'; Image.fromarray(a8, 'RGBA').save(X+'/pines_b.webp', quality=88, method=6, alpha_quality=90); Image.fromarray((B*255+.5).clip(0, 255).astype(np.uint8)).save(X+'/pines_n.jpg', quality=88, subsampling=0)
    # the trees themselves, in whole centimetres (directions in hundredths): trunk rings, branches, twigs, and for further off whole branches by the picture they look most like
    trees = pickle.load(open(WORK+'/trees.pkl', 'rb')); CL, _ = pickle.load(open(WORK+'/clusters.pkl', 'rb')); I = lambda v, k=100: [int(round(float(x)*k)) for x in np.ravel(v)]; out = dict(at={k: list(v) for k, v in AT.items() if k in done or k in ('g_s', 'f_s')}, fr={k: list(v) for k, v in FR.items()}, cl=[dict(S=round(c['S'], 3), c=round(c['c'], 3)) for c in CL], trees={})
    for n, t in trees.items():
        T = t['trunk'].copy(); z = T[:, 2]; r = T[:, 3:]; k0 = np.argmin(np.abs(z-.65)); base = r[k0].mean()
        for i in range(k0): lob = np.clip(r[i]/max(r[i].mean(), 1e-3), .72, 1.4); r[i] = base*(1+.95*math.exp(-max(z[i], 0)/.16))*(1+(lob-1)*.8)
        br = []; cl = []
        for i, b in enumerate(t['br']):
            C, R, L = thin(b['C'], b['R'], max(3, min(6, int(round(b['L']/.45))+1))); br.append([int(b['main']), int(R[0]*1000), int(R[-1]*1000), *I(yup(C))])
            if b['main']:
                F, o = frame(b); bs, tws = whole(t, i)
                if len(tws) < 1: continue
                P = np.array([w[3]+w[2]*w[1]@np.array([x, y, zz]) for w in tws for x, y, zz in ((-.22, .5, 0), (.22, .5, 0), (0, .75, 0))]); q = (P-o)@F; al, wd = np.percentile(q[:, 1], 99), np.percentile(np.abs(q[:, 0]), 98); e = [abs(math.log(max(wd/al, .05)/(c['wide']/c['along'])))+.35*abs(math.log(al/c['along'])) for c in CL]; j = int(np.argmin([x+.05*rng.random() for x in e])); cl.append([j, *I(yup(o)), *I(yup(F[:, 1])), *I(yup(F[:, 2])), int(CL[j]['S']*al/CL[j]['along']*100)])
        tw = [[TW.index(k), *I(yup(p)), *I(yup(R[:, 1])), *I(yup(R[:, 2])), int(c*100)] for k, R, c, p in t['tw']]
        out['trees'][n] = dict(H=round(float(max(w[3][2] for w in t['tw']))+.4, 2), trunk=[[*I(yup(a[:3])), *I(a[3:], 1000)] for a in np.c_[T[:, :3], r]], br=br, tw=tw, cl=cl); print(n, 'H', out['trees'][n]['H'], len(tw), 'twigs', len(cl), 'whole branches')
    json.dump(out, open(X+'/pines.json', 'w'), separators=(',', ':')); print({f: os.path.getsize(f'{X}/{f}')//1024 for f in ('pines_b.webp', 'pines_n.jpg', 'pines.json')}, 'KB')
