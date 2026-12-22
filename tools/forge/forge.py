"""Forge: model things in code, unwrap them into one sheet, bake what the paint needs, and paint in 3D.
Blender runs as a Python module (pip install bpy). Working axes are the game's: +Y up, muzzle/front -Z, +X right, metres."""
import os, sys, math, numpy as np, cv2
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from scipy.ndimage import map_coordinates
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/godot'))
from gltfw import GLB

def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def only(o):
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
# ---------------------------------------------------------------- shapes (all return objects; mid = paint id, part = moving part)
def obj(V, F, mid=1, part='main', smooth=True, name='o'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(dict.fromkeys(int(i) for i in f)) for f in F]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o['mid'] = mid; o['part'] = part
    me.polygons.foreach_set('use_smooth', [smooth]*len(me.polygons)); return o
def lathe(prof, seg=48, axis='z', mid=1, part='main', at=(0, 0, 0), arc=(0, 360), close=False):
    """prof = [(along, radius)...]; spun round the axis"""
    full = abs(arc[1]-arc[0]) > 359; n = seg if full else seg+1; A = np.radians(np.linspace(arc[0], arc[1], seg+1))[:n]; V, F = [], []; m = len(prof)
    for a in A:
        for t, r in prof:
            c, s = r*math.cos(a), r*math.sin(a); p = (c, s, t) if axis == 'z' else (t, c, s) if axis == 'x' else (s, t, c); V.append(np.add(p, at))
    for i in range(seg if full else seg):
        for k in range(m-1): a, b = i*m+k, ((i+1) % n)*m+k; F.append((a, b, b+1, a+1) if prof[k][1] > 1e-7 and prof[k+1][1] > 1e-7 else (a, b, b+1) if prof[k+1][1] > 1e-7 else (a, b, a+1))
    o = obj(V, F, mid, part)
    if min(q[1] for q in prof) > 1e-7:                                  # a wall: unrolled into one straight strip, seam at the start angle
        T = np.r_[0, np.cumsum([math.hypot(prof[k+1][0]-prof[k][0], prof[k+1][1]-prof[k][1]) for k in range(m-1)])]; w = math.radians(abs(arc[1]-arc[0]))/seg*np.mean([q[1] for q in prof]); uv = []
        for i in range(seg):
            for k in range(m-1): uv += [(T[k], i*w), (T[k], (i+1)*w), (T[k+1], (i+1)*w), (T[k+1], i*w)]
        setuv(o, uv); o['uvd'] = 1
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def box(c, s, r=0.0, seg=2, mid=1, part='main', rot=None):
    x, y, z = [q/2 for q in s]; V = [(a*x, b*y, d*z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]; F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = obj(V, F, mid, part, False); fixn(o)
    if r > 0: bevel(o, r, seg, 30)
    M = Matrix.Translation(Vector(c)) @ (Matrix(rot).to_4x4() if rot is not None else Matrix.Identity(4)); o.data.transform(M); return o
def cyl(a, b, r, seg=24, mid=1, part='main', r2=None, bev=0.0, bs=2):
    a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.linalg.norm(d); r2 = r if r2 is None else r2; p = [(0, 0), (0, r), (L, r2), (L, 0)] if not bev else [(0, 0)] + [(bev*(1-math.cos(t)) if True else 0, r-bev+bev*math.sin(t)) for t in np.linspace(0, math.pi/2, bs+1)] + [(L-bev+bev*math.sin(t), r2-bev+bev*math.cos(t)) for t in np.linspace(0, math.pi/2, bs+1)] + [(L, 0)]
    o = lathe(p, seg, 'z', mid, part); q = Vector((0, 0, 1)).rotation_difference(Vector(d/L)).to_matrix().to_4x4(); o.data.transform(Matrix.Translation(Vector(a)) @ q); return o
def prism(poly, depth, axis='x', mid=1, part='main', at=0.0, bev=0.0, seg=2):
    """2D outline pushed along an axis, centred. poly in the two other axes (z,y) for x; (x,z) for y; (x,y) for z"""
    n = len(poly); V = []
    for d in (-depth/2, depth/2):
        for a, b in poly: V.append((at+d, b, a) if axis == 'x' else (a, at+d, b) if axis == 'y' else (a, b, at+d))
    F = [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    o = obj(V, F, mid, part, False); fixn(o)
    if bev: bevel(o, bev, seg, 28)
    return o
def round2d(pts, r, n=5):
    """round the corners of an outline"""
    P = np.asarray(pts, float); m = len(P); o = []
    for i in range(m):
        a, b, c = P[i-1], P[i], P[(i+1) % m]; u, v = a-b, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv; k = min(r, lu*.48, lv*.48); p, q = b+u*k, b+v*k
        for t in np.linspace(0, 1, n): o.append(tuple(p*(1-t)**2 + b*2*t*(1-t) + q*t*t))
    return o
def sweep(path, sec, mid=1, part='main', up=(0, 1, 0), caps=True, scale=None, twist=None):
    """closed section (k,2) carried along a path; section x = side, y = up"""
    P = np.asarray(path, float); n = len(P); k = len(sec); V, F = [], []; u0 = np.array(up, float)
    for i in range(n):
        t = P[min(i+1, n-1)] - P[max(i-1, 0)]; t /= np.linalg.norm(t); u = u0 if np.ndim(u0) == 1 else u0[i]; x = np.cross(t, u); x /= np.linalg.norm(x)+1e-12; y = np.cross(x, t)
        if twist is not None: c, s = math.cos(twist[i]), math.sin(twist[i]); x, y = x*c+y*s, y*c-x*s
        q = 1 if scale is None else scale[i]
        for a, b in sec: V.append(P[i] + (x*a + y*b)*q)
    for i in range(n-1):
        for j in range(k): F.append((i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j))
    if caps: F += [tuple(range(k))[::-1], tuple(range((n-1)*k, n*k))]
    o = obj(V, F, mid, part); fixn(o); return o
def ring(c, R, r, ax=(0, 0, 1), seg=24, k=8, mid=1, part='main'):
    a = np.array(ax, float); a /= np.linalg.norm(a); u = np.cross(a, [0, 1, 0] if abs(a[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(a, u); V, F = [], []
    for i in range(seg):
        t = 2*math.pi*i/seg; d = u*math.cos(t) + w*math.sin(t)
        for j in range(k): q = 2*math.pi*j/k; V.append(np.array(c) + d*(R + r*math.cos(q)) + a*r*math.sin(q))
    for i in range(seg):
        for j in range(k): F.append((i*k+j, ((i+1) % seg)*k+j, ((i+1) % seg)*k+(j+1) % k, i*k+(j+1) % k))
    o = obj(V, F, mid, part); fixn(o); return o
def fixn(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
def bevel(o, w, seg=2, angle=30):
    only(o); m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); m.use_clamp_overlap = True; m.harden_normals = False; bpy.ops.object.modifier_apply(modifier='b'); o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons)); return o
def cut(o, *tools, op='DIFFERENCE'):
    for t in tools:
        only(o); m = o.modifiers.new('c', 'BOOLEAN'); m.operation = op; m.object = t; m.solver = 'EXACT'; bpy.ops.object.modifier_apply(modifier='c'); bpy.data.objects.remove(t)
    return o
def move(o, t=(0, 0, 0), rot=None, about=(0, 0, 0)):
    M = Matrix.Translation(Vector(about)) @ (Matrix(rot).to_4x4() if rot is not None else Matrix.Identity(4)) @ Matrix.Translation(-Vector(about)); o.data.transform(Matrix.Translation(Vector(t)) @ M); return o
def copy(o, **k):
    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q)
    for a, b in k.items(): q[a] = b
    return q
def rx(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return ((1, 0, 0), (0, c, -s), (0, s, c))
def ry(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return ((c, 0, s), (0, 1, 0), (-s, 0, c))
def rz(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return ((c, -s, 0), (s, c, 0), (0, 0, 1))
# ---------------------------------------------------------------- one mesh with paint ids and parts
def assemble(objs, smooth_angle=38, uv_angle=60, boost=None):
    """-> joined object, unwrapped; face attributes 'mid' (float) and 'part' (int), list of part names. boost = {mid: texel density}"""
    names = []
    for o in objs:
        if not o.get('uvd'):
            only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(uv_angle), island_margin=.001, area_weight=.5, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); o.data.uv_layers.active.name = 'UVMap'
    for o in objs:
        p = o['part']; me = o.data; n = len(me.polygons)
        if p not in names: names.append(p)
        a = me.attributes.new('mid', 'FLOAT', 'FACE'); a.data.foreach_set('value', [float(o['mid'])]*n); b = me.attributes.new('part', 'INT', 'FACE'); b.data.foreach_set('value', [names.index(p)]*n)
    only(objs[0])
    for o in objs: o.select_set(True)
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY', ngon_method='BEAUTY'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    if smooth_angle: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_angle))
    if boost:
        q = np.empty(len(o.data.polygons), np.float32); o.data.attributes['mid'].data.foreach_get('value', q); k = np.ones(len(q))
        for a, b in boost.items(): k[q.round() == a] = b
        setuv(o, getuv(o)*np.repeat(k, 3)[:, None])
    return o, names
def unwrap(o, angle=60, margin=.004, boost=None):
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0, area_weight=.5, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    if boost is not None:
        me = o.data; uv = getuv(o); uv *= np.repeat(boost, 3)[:, None]; setuv(o, uv)
    pack(o, margin)
def pack(o, margin=.004): only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', margin_method='FRACTION', margin=margin, scale=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
def getuv(o): me = o.data; a = np.empty(len(me.loops)*2, np.float32); me.uv_layers.active.data.foreach_get('uv', a); return a.reshape(-1, 2)
def setuv(o, uv):
    me = o.data
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    me.uv_layers.active.data.foreach_set('uv', np.asarray(uv, np.float32).reshape(-1))
def arrays(o):
    """per-corner position, normal, uv (v down, as the game samples it), per-face mid and part"""
    me = o.data; nl = len(me.loops); lv = np.empty(nl, int); me.loops.foreach_get('vertex_index', lv); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    cn = np.empty(nl*3, np.float32); me.corner_normals.foreach_get('vector', cn); uv = getuv(o).copy(); uv[:, 1] = 1-uv[:, 1]; mid = np.empty(len(me.polygons), np.float32); me.attributes['mid'].data.foreach_get('value', mid); pt = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', pt)
    return dict(P=co[lv], N=cn.reshape(-1, 3), UV=uv, mid=mid.round().astype(int), part=pt, lv=lv, nv=len(co))
def raster(A, S, extra=None):
    """position, normal, id (and extra per-corner channels) for every texel; v down"""
    H = np.zeros((S, S, 6 + (extra.shape[1] if extra is not None else 0)), np.float32); M = np.zeros((S, S), np.int32); uv = A['UV'].reshape(-1, 3, 2)*S - .5; at = np.concatenate([A['P'], A['N']] + ([extra] if extra is not None else []), 1).reshape(-1, 3, H.shape[2])
    for i in range(len(uv)):
        a, b, c = uv[i]; x0, y0 = np.floor(uv[i].min(0)).astype(int); x1, y1 = np.ceil(uv[i].max(0)).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S-1), min(y1, S-1)
        if x1 < x0 or y1 < y0: continue
        d = (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1), np.arange(y0, y1+1)); w1 = ((X-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(Y-a[1]))/d; w2 = ((b[0]-a[0])*(Y-a[1]) - (X-a[0])*(b[1]-a[1]))/d; w0 = 1-w1-w2; e = -.02; m = (w0 >= e) & (w1 >= e) & (w2 >= e)
        if not m.any(): continue
        yy, xx = Y[m], X[m]; H[yy, xx] = w0[m][:, None]*at[i, 0] + w1[m][:, None]*at[i, 1] + w2[m][:, None]*at[i, 2]; M[yy, xx] = A['mid'][i]
    n = H[..., 3:6]; n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6); return dict(P=H[..., :3], N=n, X=H[..., 6:], mid=M, S=S)
def bake(o, S, kinds=('ao', 'pt'), spp=48, dist=.06, edge=.0012):
    """occlusion and edge convexity from Cycles, v down"""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.bake.margin = 0; sc.render.bake.use_clear = True; sc.render.bake.use_selected_to_active = False; sc.render.threads_mode = 'AUTO'
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = dist; out = {}
    for k in kinds:
        im = bpy.data.images.new(k, S, S, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = im; nt.nodes.active = tn
        if k == 'pt':                                                   # how far a rounded-off normal strays from the true one: a band along every edge
            em = nt.nodes.new('ShaderNodeEmission'); g = nt.nodes.new('ShaderNodeNewGeometry'); bv = nt.nodes.new('ShaderNodeBevel'); bv.samples = 12; bv.inputs['Radius'].default_value = edge; dt = nt.nodes.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; nt.links.new(bv.outputs[0], dt.inputs[0]); nt.links.new(g.outputs['True Normal'], dt.inputs[1]); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'SUBTRACT'; mt.inputs[0].default_value = 1; nt.links.new(dt.outputs['Value'], mt.inputs[1]); nt.links.new(mt.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0])
        else: b = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(b.outputs[0], ou.inputs[0])
        o.data.materials.clear(); o.data.materials.append(m); only(o); sc.cycles.samples = spp if k == 'ao' else 8; bpy.ops.object.bake(type='AO' if k == 'ao' else 'EMIT'); px = np.empty(S*S*4, np.float32); im.pixels.foreach_get(px); out[k] = px.reshape(S, S, 4)[::-1, :, 0].copy(); bpy.data.images.remove(im)
    return out
# ---------------------------------------------------------------- painting
_r = np.random.default_rng(7); GR = [_r.random((32, 32, 32)).astype(np.float32) for _ in range(6)]
def noise(P, f, g=0): q = (P*f).reshape(-1, 3).T; return map_coordinates(GR[g], q % 32, order=1, mode='grid-wrap').reshape(P.shape[:-1])
def fbm(P, f, o=4, g=0): return sum(noise(P+3.1*i, f*2**i, (g+i) % 6)*.5**i for i in range(o))/sum(.5**i for i in range(o))
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
def fill(a, mask, it=24):
    a = a.astype(np.float32).copy(); m = mask.astype(np.uint8); k = np.ones((3, 3), np.float32)
    for _ in range(it):
        w = cv2.filter2D(m.astype(np.float32), -1, k, borderType=cv2.BORDER_CONSTANT); s = cv2.filter2D(a*(m[..., None] if a.ndim == 3 else m), -1, k, borderType=cv2.BORDER_CONSTANT); new = (m == 0) & (w > 0); a[new] = s[new]/(w[new][:, None] if a.ndim == 3 else w[new]); m[new] = 1
    a[m == 0] = a[m > 0].mean(0); return a
def density(A, S):
    """texels per metre, per texel of a uniform unwrap"""
    p = A['P'].reshape(-1, 3, 3); u = A['UV'].reshape(-1, 3, 2)*S; a3 = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1).sum()/2; e1, e2 = u[:, 1]-u[:, 0], u[:, 2]-u[:, 0]; a2 = np.abs(e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]).sum()/2; return math.sqrt(a2/max(a3, 1e-12))
def height2n(h, mask, tpm, k=1.0):
    """height in metres -> normal.xy as the game's nrmap() reads it"""
    hf = fill(h, mask, 6); gx = cv2.Sobel(hf, cv2.CV_32F, 1, 0, ksize=3)/8*tpm*k; gy = cv2.Sobel(hf, cv2.CV_32F, 0, 1, ksize=3)/8*tpm*k; gx[~mask] = 0; gy[~mask] = 0; l = np.sqrt(gx*gx+gy*gy+1); return np.dstack([-gx/l, gy/l])
J444 = [cv2.IMWRITE_JPEG_QUALITY, 90, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
def save(name, out, rgb=None, nxy=None, rough=None, extra=None, mask=None, q=90, size=None):
    """name_b.jpg base colour; name_n.jpg normal.x, normal.y, roughness; name_o.jpg extra (metal, ao)"""
    rs = lambda a: a if not size or a.shape[0] == size else cv2.resize(a, (size, size), interpolation=cv2.INTER_AREA)
    if rgb is not None: cv2.imwrite(f'{out}/{name}_b.jpg', (rs(fill(rgb, mask))*255+.5).clip(0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])
    if nxy is not None: a = np.dstack([fill(nxy, mask)*.5+.5, fill(rough, mask)]); cv2.imwrite(f'{out}/{name}_n.jpg', (rs(a)*255+.5).clip(0, 255).astype(np.uint8)[..., ::-1], J444)
    if extra is not None: cv2.imwrite(f'{out}/{name}_o.jpg', (rs(fill(extra, mask))*255+.5).clip(0, 255).astype(np.uint8)[..., ::-1], J444)
def glb(path, A, names, mat, extra=None, origins=None):
    """one node per part, one material"""
    g = GLB(); m = g.material(mat); nodes = []; tri = {}
    for i, n in enumerate(names):
        f = np.nonzero(A['part'] == i)[0]
        if not len(f): continue
        c = (f[:, None]*3 + np.arange(3)).reshape(-1); key = np.round(np.c_[A['P'][c], A['N'][c], A['UV'][c]], 5); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); q = c[first]; pr = dict(pos=A['P'][q], nrm=A['N'][q], uv=A['UV'][q], idx=inv.reshape(-1), material=m)
        if extra: pr.update({k: v[q] for k, v in extra.items()})
        nodes.append(g.node(name=n, mesh=g.mesh(n, [pr]))); tri[n] = len(f)
    g.j['scenes'][0]['nodes'] = nodes; g.save(path); return tri
# ---------------------------------------------------------------- a look at it
def shoot(path, views, res=(640, 480), spp=16, lens=60, cols=0, bg=(.55, .62, .72), sun=(50, 0, -40), dirs=None, strength=.8):
    """views: [(target, azimuth, elevation, distance)] in game axes; azimuth 0 looks from +Z (behind), 90 from +X (right)"""
    from PIL import Image
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True; bgn = sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground'); bgn.inputs[0].default_value = (*bg, 1); bgn.inputs[1].default_value = strength
    if 'sun' not in bpy.data.objects: l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.4; l.angle = .03; s = bpy.data.objects.new('sun', l); sc.collection.objects.link(s); c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_start = .005
    L = Vector((.55, .75, .35)).normalized(); bpy.data.objects['sun'].rotation_euler = L.to_track_quat('Z', 'Y').to_euler(); co = bpy.data.objects['cam']; co.data.lens = lens; ims = []
    for i, (t, az, el, d) in enumerate(views):
        a, e = math.radians(az), math.radians(el); t = Vector(t); p = t + Vector((math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)))*d; f = (t-p).normalized(); r = f.cross(Vector((0, 1, 0))).normalized(); u = r.cross(f); co.matrix_world = Matrix.Translation(p) @ Matrix((r, u, -f)).transposed().to_4x4()
        sc.render.filepath = f'/tmp/_f{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(f'/tmp/_f{i}.png').convert('RGB'))
    n = len(ims); cols = cols or (1 if n == 1 else 2 if n <= 4 else 3); rows = -(-n//cols); sh = Image.new('RGB', (res[0]*cols, res[1]*rows))
    for i, m in enumerate(ims): sh.paste(m, ((i % cols)*res[0], (i//cols)*res[1]))
    sh.save(path, quality=90)
def preview_mat(o, name, d):
    """show the painted textures on the object in Blender"""
    m = bpy.data.materials.new('pv'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{d}/{name}_b.jpg'); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{d}/{name}_n.jpg'); n.image.colorspace_settings.name = 'Non-Color'; sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(n.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[2], b.inputs['Roughness']); cb = nt.nodes.new('ShaderNodeCombineColor'); cb.inputs[2].default_value = 1; nt.links.new(sp.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs[1], cb.inputs[1]); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(cb.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    o.data.materials.clear(); o.data.materials.append(m)
