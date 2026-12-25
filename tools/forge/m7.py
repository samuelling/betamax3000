"""The rifle you carry most of the time, and the sight you look through: one sheet each, with rounded edges, wear, dirt and engraving.
usage: m7.py <pieces.json> <glb dir> <tex dir> [m7] [holo]      pieces.json: node tools/forge/m7dump.mjs spear pieces.json
The shape of the rifle stays as it was, to the last corner, because the hands were solved for it: only its surface is made here. The sight is new.
Weapon space: muzzle -Z, +Y up, metres; the rifle's own middle is at x = -4 mm."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
import sniper as S_
from sniper import bx, cy, pz, px, joined, screw, mm, slot
from PIL import Image, ImageDraw, ImageFont
BLK, TAN, POLY, HAND, STEEL, BRASS, COPPER, RUBBER, MAG, BRIGHT, GLASS, INNER, CAP = range(1, 14); X0 = -4.0
MATS = {'anodised_aluminium': BLK, 'cerakote_coyote_tan': TAN, 'coyote_brown_1': POLY, 'coyote_brown_1_bump': POLY, 'resin': RUBBER, 'coyote_tan': HAND, 'nylon': BLK, 'aluminium': BLK, 'coyote_brown_2': TAN, 'brass': BRASS, 'copper': COPPER, 'material': MAG}
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; COND = next((f for f in ('/usr/share/fonts/truetype/google-fonts/ofl/barlowcondensed/BarlowCondensed-SemiBold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf') if os.path.exists(f)), SANS)

def pieces(path):
    """the rifle, welded, with its hard edges where its own normals had them; the old sight left out"""
    L = []
    for p in json.load(open(path)):
        k = p['mat'].split(':')[1]
        if k in ('glass', 'point_emission') or p['part'] == 'optic': continue
        P = np.array(p['P'], np.float64).reshape(-1, 3); N = np.array(p['N'], np.float64).reshape(-1, 3); I = np.array(p['I']).reshape(-1, 3)
        if p['part'] == 'main':                                         # what hangs together and stands above the rail is the old sight
            key = np.unique(np.round(P, 5), axis=0, return_inverse=True)[1].reshape(-1); par = np.arange(key.max()+1)
            def f(i):
                while par[i] != i: par[i] = par[par[i]]; i = par[i]
                return i
            for a, b, c in key[I]: r = f(a); par[f(b)] = r; par[f(c)] = r
            root = np.array([f(i) for i in key[I[:, 0]]]); top = {r: P[I[root == r].reshape(-1), 1].max() for r in set(root)}; I = I[np.array([top[r] < .0779 for r in root])]
            if not len(I): continue
        V, ix = np.unique(np.round(P[I.reshape(-1)], 5), axis=0, return_inverse=True); F = ix.reshape(-1, 3); NF = N[I]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, NF = F[ok], NF[ok]; seen = set(); keep = []
        for i, f_ in enumerate(F):
            t = tuple(sorted(f_)); keep.append(t not in seen); seen.add(t)
        F, NF = F[keep], NF[keep]; me = bpy.data.meshes.new(k); me.from_pydata([tuple(v) for v in V], [], [tuple(int(q) for q in f_) for f_ in F]); o = bpy.data.objects.new(k, me); bpy.context.scene.collection.objects.link(o); o['mid'] = MATS[k]; o['part'] = p['part']; me.polygons.foreach_set('use_smooth', [True]*len(F))
        E = {}                                                          # an edge is hard where the two faces do not agree about the light
        for i, f_ in enumerate(F):
            for j in range(3): a, b = f_[j], f_[(j+1) % 3]; E.setdefault((min(a, b), max(a, b)), []).append((NF[i][j], NF[i][(j+1) % 3]) if a < b else (NF[i][(j+1) % 3], NF[i][j]))
        sh = me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE'); ev = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', ev); ev = ev.reshape(-1, 2); h = []
        for a, b in ev: q = E.get((min(a, b), max(a, b)), []); h.append(len(q) != 2 or min(np.dot(q[0][0], q[1][0]), np.dot(q[0][1], q[1][1])) < .96)
        sh.data.foreach_set('value', [bool(q) for q in h]); o['hard'] = 1; L.append(o)
    return L

def rr(w, h, r, cx=0, cy_=0, n=7): return [(cx+a, cy_+b) for a, b in round2d([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], r, n)]
def holo():
    """a holographic sight: hood, window, keypad, battery cap, lever. u = x + 4 mm"""
    L = []; add = L.append; x = lambda u: X0+u; O = lambda p: [(x(a), b) for a, b in p]
    # the housing: a long low box, sloped at the nose, chamfered all along
    b = px(O([(-22, 80.4), (-23.4, 82.5), (-23.4, 92.5), (-20.6, 97.0), (20.6, 97.0), (23.4, 92.5), (23.4, 82.5), (22, 80.4)]), -11.6, -90, BLK, bev=.8, seg=2)
    b = cut(b, pz([(-66, 99), (-93, 99), (-93, 89.5), (-88, 92.4), (-72, 96.0)], 60, X0, BLK, bev=0), px(O(rr(39.5, 12.6, 2.4, 0, 88.0)), -8, -13.4, BLK, bev=0)); add(b)
    add(px(O(rr(39.1, 12.2, 2.2, 0, 88.0)), -13.2, -14.4, INNER, bev=0))                                    # the panel the keys sit in
    for s in (-1, 1):                                                                                       # a groove and a rib down each side
        add(bx((x(s*23.5), 87.4, -52), (1.0, 5.2, 58), BLK, r=.45, seg=2)); add(bx((x(s*23.9), 87.4, -34), (1.0, 1.0, 20), BLK, r=.3))
    # keys: down, night, up
    for u, w in ((-12.6, 10.4), (0, 9.4), (12.6, 10.4)): k = px(O(rr(w, 8.2, 2.2, u, 88.0, 8)), -9.4, -13.6, RUBBER, bev=1.1, seg=3); add(k)
    for u, sg in ((-12.6, -1), (12.6, 1)): add(px(O([(u-2.9, 88-1.8*sg), (u+2.9, 88-1.8*sg), (u, 88+2.4*sg)]), -9.05, -9.8, CAP, bev=.18))
    # the hood: a bent plate that stands off the window, open at both ends
    HO = round2d([(-24.6, 83.5), (-24.6, 107), (-21.8, 128.4), (21.8, 128.4), (24.6, 107), (24.6, 83.5)], 7.5, 9); HI = round2d([(-22.1, 78), (-22.1, 107), (-19.6, 125.9), (19.6, 125.9), (22.1, 107), (22.1, 78)], 5.4, 9)
    hd = px(O(HO), -9.4, -66, BLK, bev=.55, seg=2); hd = cut(hd, px(O(HI), 0, -80, BLK, bev=0)); T = [pz([(-6, 131), (-6, 121.5), (-16, 131)], 80, X0, BLK, bev=0), pz([(-70, 131), (-70, 117), (-60, 131)], 80, X0, BLK, bev=0)]; hd = cut(hd, *T); add(hd)
    for i in range(5): add(bx((x(0), 128.5, -24-i*7.4), (25, .7, 2.2), BLK, r=.32, seg=2))                    # ribs on top against glare
    for s in (-1, 1):
        for z, y in ((-17.4, 91.2), (-58, 91.2)): add(screw((x(s*24.6), y, z), (s, 0, 0), 2.7, BRIGHT))
        add(bx((x(s*24.4), 100, -38), (.9, 13, 24), BLK, r=.42, seg=2)); [add(bx((x(s*24.95), 96.6+i*2.3, -38), (.8, .9, 21), BLK, r=.3)) for i in range(4)]
    # the window: a thick frame with the corners rounded, two panes
    fr = px(O(round2d([(-20.6, 94), (-20.6, 118), (-17.8, 124.9), (17.8, 124.9), (20.6, 118), (20.6, 94)], 5.0, 8)), -24.2, -52.4, INNER, bev=.7, seg=2); W = px(O(rr(30.2, 24.2, 4.2, .2, 110.5, 9)), 0, -80, INNER, bev=0); fr = cut(fr, W, px(O(rr(33.0, 27.0, 5.4, .2, 110.5, 9)), -22, -25.6, INNER, bev=0)); add(fr)
    # screws that hold it together, and the little dials for windage and height
    for u in (-17.8, 17.8): add(screw((x(u), 95.4, -11.9), (0, 0, 1), 1.9, BRIGHT))
    for z in (-34, -46): add(cy((x(22.6), 89.6, z), (x(24.6), 89.6, z), 4.3, BLK, n=28, bev=.4)); d = cy((x(23.9), 89.6, z), (x(25.2), 89.6, z), 3.2, BRIGHT, n=28, bev=.35); add(cut(d, bx((x(25.3), 89.6, z), (1.2, 1.0, 9), BRIGHT, r=0)))
    # battery: a tube across the nose with a knurled cap on a leash
    add(cy((x(-19), 87.6, -80), (x(24.0), 87.6, -80), 8.7, BLK, n=36, bev=.8)); add(cy((x(-20.0), 87.6, -80), (x(-28.2), 87.6, -80), 8.9, CAP+0, n=36, bev=1.0, bs=2)); c = cy((x(-27.6), 87.6, -80), (x(-29.2), 87.6, -80), 6.2, CAP, n=30, bev=.5); add(cut(c, bx((x(-29.4), 87.6, -80), (1.5, 1.8, 14), CAP, r=0))); [add(move(bx((x(-23.8), 87.6+8.9, -80), (6.2, .9, .9), CAP, r=.28), rot=rx(k*12), about=mm(0, 87.6, -80))) for k in range(30)]
    # what holds it to the rail: two jaws, a cross bolt, a lever with a lock
    add(bx((x(0), 79.6, -42), (39, 3.4, 65), BLK, r=.7)); J = [(10.4, 80.4), (20.6, 80.4), (21.2, 78.6), (20.4, 72.2), (18.2, 71.0), (12.6, 71.0), (10.2, 73.2), (12.4, 75.6), (12.4, 77.0), (10.4, 78.0)]
    for s in (-1, 1): add(px(O([(s*a, q) for a, q in J][::s]), -10.2, -73.8, BLK, bev=.6, seg=2))
    add(cy((x(-21), 75.2, -36), (x(-25.6), 75.2, -36), 6.0, BRIGHT, n=30, bev=.7)); add(screw((x(-25.5), 75.2, -36), (-1, 0, 0), 3.0, BRIGHT)); lv = pz([(-33, 79.4), (-62, 78.6), (-69, 77.4), (-70, 74.2), (-62, 72.4), (-33, 71.0)], 3.0, x(-23.6), BLK, bev=.8, seg=2); add(lv); [add(bx((x(-25.3), 75.4, -56.5-i*2.5), (.9, 4.6, 1.1), BLK, r=.3)) for i in range(5)]
    return L

def assemble2(objs, hard=34, density_=None):
    """like forge.assemble, but what brought its own hard edges keeps them, and what the eye sees most of gets more of the sheet"""
    for o in objs:
        if not o.get('hard'): only(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(hard))
    o, names = assemble(objs, 0, 62)
    if density_:
        A = arrays(o); c = A['P'].reshape(-1, 3, 3).mean(1); e = A['P'].reshape(-1, 3, 3); n = np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); isl = islands(o); k = density_(c, n, A['mid']); w = np.linalg.norm(np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0]), axis=1)+1e-12
        s = np.bincount(isl, k*w)/np.bincount(isl, w); setuv(o, getuv(o)*np.repeat(s[isl], 3)[:, None])   # a whole island at a time, or it would tear
    return o, names
def islands(o):
    uv = np.round(getuv(o)*1e5).astype(np.int64); me = o.data; lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); _, key = np.unique(np.c_[lv, uv], axis=0, return_inverse=True); key = key.reshape(-1, 3); par = np.arange(key.max()+1)
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b, c in key: r = f(a); par[f(b)] = r; par[f(c)] = r
    return np.unique([f(i) for i in key[:, 0]], return_inverse=True)[1].reshape(-1)
def soften(o, S, r):
    """edges rounded off in the light: a tangent-space normal map of the shape with a radius on every corner"""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.render.bake.margin = 0; im = bpy.data.images.new('nb', S, S, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; m = bpy.data.materials.new('nb'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = im; nt.nodes.active = tn; bv = nt.nodes.new('ShaderNodeBevel'); bv.samples = 16; bv.inputs['Radius'].default_value = r; b = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(bv.outputs[0], b.inputs['Normal']); nt.links.new(b.outputs[0], ou.inputs[0]); o.data.materials.clear(); o.data.materials.append(m); only(o); sc.cycles.samples = 24; sc.render.bake.normal_space = 'TANGENT'; bpy.ops.object.bake(type='NORMAL'); px_ = np.empty(S*S*4, np.float32); im.pixels.foreach_get(px_); a = px_.reshape(S, S, 4)[::-1].copy(); bpy.data.images.remove(im); return a[..., :2]*2-1

def label(items, W, H, font=COND):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for X, Y, s, t in items: d.text((X, Y), t, font=ImageFont.truetype(font, s), fill=255, anchor='mm')
    return np.asarray(im, np.float32)/255
def lay(E, u, v): H, W = E.shape; ok = (u > 0) & (u < 1) & (v > 0) & (v < 1); return np.where(ok, cv2.remap(E, (u*W).astype(np.float32), (v*H).astype(np.float32), cv2.INTER_AREA), 0)
C = {BLK: '#1d1e20', TAN: '#77654a', POLY: '#5c4e3a', HAND: '#7a684c', STEEL: '#2a2b2c', BRASS: '#b48a48', COPPER: '#9a5836', RUBBER: '#141414', MAG: '#54482f', BRIGHT: '#3b3c3e', GLASS: '#0a1414', INNER: '#141517', CAP: '#26272a'}
Rg = {BLK: .50, TAN: .60, POLY: .72, HAND: .58, STEEL: .42, BRASS: .28, COPPER: .32, RUBBER: .90, MAG: .74, BRIGHT: .36, GLASS: .08, INNER: .62, CAP: .46}
WHITE = np.array([.60, .55, .44], np.float32)
def paint(B, S, tpm, kind):
    P, N, mid = B['P'], B['N'], B['mid']; m = mid > 0; is_ = lambda *i: np.isin(mid, i); ao = np.where(m, B['ao'], 1); edge = np.clip(B['pt']*9, 0, 1)*ss(.30, .75, ao); x, y, z = P[..., 0], P[..., 1], P[..., 2]; k_ = 1 if kind == 'm7' else 2.2; f1, f2, f3, f4 = fbm(P, 24*k_, 4), fbm(P, 95*k_, 3, 2), fbm(P, 420*k_, 3, 4), fbm(P, 1500, 2, 1)
    a = np.zeros((S, S, 3), np.float32); r = np.full((S, S), .8, np.float32); h = np.zeros((S, S), np.float32)
    for i, c in C.items(): t = mid == i; a[t] = hexc(c)**2.2; r[t] = Rg[i]
    a *= (1+(f1-.5)*.26+(f2-.5)*.14)[..., None]; r += (f2-.5)*.16+(f3-.5)*.10; soft = is_(POLY, MAG, RUBBER); h += np.where(soft, (f3-.5)*.00010+(f4-.5)*.00006, (f4-.5)*.000022)   # moulded parts are pebbled, coated ones have a fine tooth
    rub = lambda t, col, q: a*(1-(t*q)[..., None])+np.array(col, np.float32)*(t*q)[..., None]
    if kind == 'm7':
        left = (N[..., 0] < -.6)*(x < -.010)*is_(TAN, POLY, BLK); E = label([(170, 88, 176, 'M7'), (640, 58, 88, 'CAL  6.8 × 51'), (640, 146, 74, 'SER  DF-20471'), (460, 250, 78, 'MAYFLOWER  ARSENAL'), (460, 336, 70, 'DENNIS   MASSACHUSETTS')], 920, 400)
        t = lay(E, (z+.0415)/.050, (.0100-y)/.0217)*left; h -= t*.00026; a = rub(t, [.050, .042, .030], .80); r = r+t*.15                      # cut into the magazine well
        E = label([(100, 100, 150, 'S'), (330, 70, 150, '1')], 660, 200); t = lay(E, (z-.0920)/.0215, (.0112-y)/.0065)*left; a = rub(t, WHITE, .85); E = label([(560, 100, 150, 'F')], 660, 200); t = lay(E, (z-.0920)/.0215, (.0112-y)/.0065)*left; a = rub(t, [.42, .030, .018], .9)
        top = (N[..., 1] > .85)*(y > .0762)*(y < .0785)*(np.abs(x*1000-X0) < 9)*m; hz, be = np.histogram(z[top], 3000, (-.36, .16)); on = cv2.blur((hz > hz.max()*.08).astype(np.float32).reshape(1, -1), (5, 1)).reshape(-1) > .5; d_ = np.diff(np.r_[0, on.astype(int), 0]); a0, a1 = np.nonzero(d_ == 1)[0], np.nonzero(d_ == -1)[0]; w_ = (a1-a0)*(be[1]-be[0]); lands = np.array([(be[p_]+be[q_])/2 for p_, q_, w in zip(a0, a1, w_) if .003 < w < .0085])[::-1]; print('lands', len(lands), 'pitch %.2f mm' % (np.median(-np.diff(lands))*1000))
        n = np.abs(z[..., None]-lands[None, None]).argmin(-1) if len(lands) < 8 else np.searchsorted(-(lands[:-1]+lands[1:])/2, -z); lz = z-lands[np.clip(n, 0, len(lands)-1)]; At = np.zeros((64*60, 150), np.float32)     # the numbers on the rail, on every second land
        for i_ in range(0, 60, 2):
            im = Image.new('L', (150, 60), 0); ImageDraw.Draw(im).text((75, 31), f'{i_:02d}', font=ImageFont.truetype(COND, 66), fill=255, anchor='mm'); At[i_*60:(i_+1)*60] = np.asarray(im, np.float32)/255
        t = np.where(top & (n >= 0) & (n < 60) & (np.abs(lz) < .0021), cv2.remap(At, (np.clip((x*1000-X0)/10+.5, 0, 1)*149).astype(np.float32), ((n+np.clip(lz/.0042+.5, .02, .98))*60).astype(np.float32), cv2.INTER_LINEAR), 0); a = rub(t, WHITE, .62)
        s = is_(MAG)*(z < .03)*ss(.35, .75, f1)*.25; a = rub(s, [.13, .115, .09], .6)
    else:
        rear = N[..., 2] > .75; u = x*1000-X0; E = label([(200, 62, 104, 'NV')], 400, 124); t = lay(E, (u+6)/12, (89.8-y*1000)/3.7)*rear*is_(RUBBER); a = rub(t, WHITE, .85); a = np.where((is_(CAP) & rear)[..., None], WHITE*.92, a); r = np.where(is_(CAP) & rear, .7, r)
        E = label([(620, 66, 88, 'HWS-7    S/N 011896')], 1240, 130); t = lay(E, (u+11)/22, (96.86-y*1000)/2.31)*(N[..., 2] > .55)*(y > .0944)*is_(BLK); a = rub(t, WHITE, .62)
        side = N[..., 0] < -.75; E = label([(400, 112, 104, 'MAYFLOWER'), (400, 200, 50, 'O P T I C A L   W O R K S'), (400, 268, 45, 'DENNIS, MASS.   PAT. PEND.')], 800, 350); t = lay(E, (z*1000+55)/35, (122.0-y*1000)/15.3)*(N[..., 0] < -.6)*is_(BLK)*(y > .1062)*(u < -20); a = rub(t, WHITE, .60)
        E = label([(400, 60, 84, 'CLASS II LASER   650 nm')], 800, 120); t = lay(E, (-20-z*1000)/22, (104.6-y*1000)/3.3+3)*(N[..., 0] > .6)*is_(BLK); E = label([(400, 60, 84, 'AVOID EXPOSURE   CLASS II LASER')], 1000, 120); t = np.maximum(t, lay(E, (-22-z*1000)/32, (116-y*1000)/3.84)*(N[..., 0] > .6)*is_(BLK)); a = rub(t, WHITE, .5)
    # rubbed through where hands, slings and door frames have been: first the coat goes pale, then there is metal
    hard = is_(BLK, TAN, HAND, STEEL, BRIGHT, CAP); hold = np.ones_like(f1) if kind != 'm7' else .75+.5*ss(.05, .30, np.abs(z))*1.0; w1 = ss(.34, .95, edge*hold+(f2-.5)*1.1+(f1-.5)*.5)*hard; w2 = ss(.62, 1.10, edge*hold+(f2-.5)*1.2+(f3-.5)*.5)*hard; a = rub(w1*is_(TAN, HAND), [.30, .245, .17], .42); a = rub(w1*is_(BLK, CAP, STEEL, BRIGHT), [.085, .087, .092], .55); r = r-w1*.10; bare = w2*np.where(is_(TAN, HAND), .80, .62); a = a*(1-bare[..., None])+np.array([.46, .455, .445], np.float32)*bare[..., None]; r = r*(1-bare)+.30*bare
    w3 = ss(.45, 1.0, edge+(f2-.5)*.9)*is_(POLY, MAG); a = rub(w3, [.245, .205, .145], .38); r = r-w3*.08
    rg = np.random.default_rng(11 if kind == 'm7' else 5); sc = np.zeros((S, S), np.float32); lo, hi = (P[m].min(0), P[m].max(0)); q3 = np.stack([x, y, z], -1)                      # scratches: short straight strokes, mostly along the gun
    from scipy.spatial import cKDTree; idx = np.flatnonzero(m.reshape(-1)[::1]); Q = q3.reshape(-1, 3)[idx]; tree = cKDTree(Q, balanced_tree=False, compact_nodes=False); fl = np.zeros(len(idx), np.float32)
    for i in range(120 if kind == 'm7' else 46):
        c = Q[rg.integers(len(Q))]; d = np.array([rg.normal(0, .25), rg.normal(0, .5), rg.normal(0, 1)]); d /= np.linalg.norm(d); Lg = rg.uniform(.004, .022)/k_**.5; g = np.array(tree.query_ball_point(c, Lg*1.02)); v = Q[g]-c; s = v@d; o_ = np.linalg.norm(v-s[:, None]*d, axis=1); wd = rg.uniform(.00010, .00022); fl[g] = np.maximum(fl[g], (np.abs(s) < Lg)*(1-ss(wd*.5, wd*1.3, o_))*ss(0, .3, 1-np.abs(s)/Lg)*rg.uniform(.3, 1))
    sc.reshape(-1)[idx] = fl
    sc *= hard*ss(.5, .8, ao); a = a*(1-(sc*.45)[..., None])+np.array([.36, .355, .345], np.float32)*(sc*.45)[..., None]; h -= sc*.00004
    dirt = np.clip((1-ao)*1.45, 0, 1)*ss(.36, .66, f1*.55+f2*.45)*(~is_(GLASS)); a = rub(dirt, hexc('#8d7a5a')**2.2, .42); r = r*(1-dirt*.8)+.95*dirt*.8; dust = ss(.55, .8, f1*.6+f2*.4)*ss(.2, .9, N[..., 1])*.20; a = rub(dust, hexc('#a08e6d')**2.2, 1.0); r = r*(1-dust)+.9*dust
    if kind == 'm7': soot = ss(-.36, -.43, z)*.7; a = a*(1-soot[..., None]*.6); r += soot*.1
    a *= (.40+.60*ao)[..., None]; gl = is_(GLASS); a[gl] = hexc('#0b1716')**2.2; r[gl] = .06; return a.clip(0, 1)**(1/2.2), height2n(h, m, tpm), r.clip(.08, 1), m

def seen(c, n, mid):
    """how much of the sheet each face is worth: you see the left, the top and the back; hardly ever the right side, the belly or the muzzle end"""
    k = 1.0+.55*np.clip(-n[:, 0], 0, 1)+.45*np.clip(n[:, 1], 0, 1)+.45*np.clip(n[:, 2], 0, 1)-.42*np.clip(n[:, 0], 0, 1)-.35*np.clip(-n[:, 1], 0, 1)-.40*np.clip(-n[:, 2], 0, 1); return k*np.interp(c[:, 2], [-.43, -.20, 0, .20, .42], [.62, .95, 1.15, 1.0, .65])
def seen2(c, n, mid): return (1.0+2.0*np.clip(n[:, 2], 0, 1)**2+.5*np.clip(-n[:, 0], 0, 1)+.35*np.clip(n[:, 1], 0, 1)-.45*np.clip(-n[:, 1], 0, 1)-.45*np.clip(-n[:, 2], 0, 1))*np.where(np.isin(mid, (RUBBER, CAP)) & (n[:, 2] > .5), 1.35, 1)
if __name__ == '__main__':
    src, OG, OT = sys.argv[1:4]; want = sys.argv[4:] or ['m7', 'holo']; LOOK = os.environ.get('LOOK'); VW = {'m7': [((0, .02, -.02), -90, 4, 1.35), ((0, .02, -.02), 90, 4, 1.35), ((-.004, .05, .05), -38, 24, .55), ((-.004, .03, -.15), -62, 18, .50), ((-.004, .00, .04), -90, 4, .42), ((-.004, .09, .05), -8, 26, .40)], 'holo': [((-.004, .101, -.02), 0, 3, .215), ((-.004, .100, -.04), -40, 22, .26), ((-.004, .100, -.045), -90, 6, .25), ((-.004, .100, -.045), 52, 24, .27)]}
    for nm in want:
        reset(); o, names = assemble2(pieces(src) if nm == 'm7' else holo(), 34, seen if nm == 'm7' else seen2); S = 2048 if nm == 'm7' else 1024; tr = len(o.data.polygons)
        if LOOK: shoot(f'/tmp/m7/{nm}_look.jpg', VW[nm], (900, 620), 20, cols=2, strength=1.1); print(nm, 'tris', tr); continue
        pack(o, .0018 if nm == 'm7' else .003); A = arrays(o); tpm = density(A, S*2); B = raster(A, S*2); ck = f'/tmp/m7/{nm}_{tr}_{int(A["UV"].sum()*1e3)}.npz'; bk = dict(np.load(ck)) if os.path.exists(ck) else {**bake(o, S, ('ao', 'pt'), 64, .035 if nm == 'm7' else .012, .0008 if nm == 'm7' else .0005), 'sf': soften(o, S, .0009 if nm == 'm7' else .00035)}; np.savez(ck, **bk); sf = bk.pop('sf')
        for k, v in bk.items(): B[k] = cv2.resize(v, (S*2, S*2), interpolation=cv2.INTER_LINEAR)
        sf = cv2.resize(sf, (S*2, S*2), interpolation=cv2.INTER_LINEAR); a, n, r, m = paint(B, S*2, tpm, nm); n = np.clip(n+sf, -.92, .92); save(nm, OT, a, n, r, None, m, size=S, q=88); print(nm, 'tris', tr, glb(f'{OG}/{nm}.glb', A, names, nm), 'px/mm %.2f' % (tpm/2000), 'atlas %.2f' % m.mean()); preview_mat(o, nm, OT); shoot(f'/tmp/m7/{nm}.jpg', VW[nm], (900, 620), 24, cols=2, strength=1.1)
