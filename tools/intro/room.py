"""The opening: a tape goes into the deck, the set comes on. Built and lit in Blender (pip install bpy), rendered on the processor.
usage: room.py <sandwichestime dir> <work dir> look [frame ...] | film [first last] | plates        (hand.mjs first; then clips.mjs and film.py)
Blender's axes: x right, y away from you, z up. The front of the deck is y = 0, the middle of its slot the origin. Metres."""
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector as V, Matrix, Euler
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT, DO = sys.argv[1:4]; ARG = [int(a) for a in sys.argv[4:]]; TEX = SRC+'/assets/house/tex/'; HANDS = SRC+'/assets/hands/'; FPS = 24; W, H = 1408, 640
F_ON, F_END = 57, 107                                                    # the frame the set comes on, and the last one
rnd = np.random.RandomState(7); C = bpy.context
def ss(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a, b, t): return a+(b-a)*t
# ------------------------------------------------------------------ pictures: labels, dials, what is on the screen
FONT = lambda n, s: ImageFont.truetype(f'{OUT}/{n}.ttf', s)
def paper(w, h, tint=(236, 230, 214)):
    a = np.ones((h, w, 3))*np.array(tint); a += rnd.normal(0, 3.2, (h, w, 1)); y = np.linspace(-1, 1, h)[:, None, None]; x = np.linspace(-1, 1, w)[None, :, None]; a *= 1-.07*(np.abs(x)**6+np.abs(y)**6); b = Image.fromarray(np.clip(rnd.normal(128, 90, (h//24+2, w//24+2)), 0, 255).astype('uint8')).resize((w, h), Image.BICUBIC); a *= (1-.045*(np.asarray(b)/255.))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
def write(im, xy, t, size, font='marker', ink=(24, 22, 34), rot=0, wob=1.):
    """a hand with a felt pen: letters neither quite level nor quite the same"""
    f = FONT(font, size); x = xy[0]
    for ch in t:
        L = Image.new('L', (size*2, size*2), 0); ImageDraw.Draw(L).text((size*.5, size*.35), ch, font=f, fill=235); L = L.rotate(rot+rnd.normal(0, 1.6)*wob, Image.BICUBIC, center=(size, size)); im.paste(ink, (int(x-size*.5), int(xy[1]-size*.35+rnd.normal(0, size*.018)*wob)), L); x += f.getlength(ch)*(1+rnd.normal(0, .012))
def spine(name, date, k, w=1360, h=200):
    im = paper(w, h); d = ImageDraw.Draw(im); S = [(206, 82, 40), (222, 142, 44), (196, 48, 58), (84, 58, 120), (38, 104, 128)]
    for i in range(4): d.rectangle([0, 14+i*13, w, 14+i*13+8], fill=S[(i+k) % 5])
    d.rectangle([0, 0, 118, h], fill=S[k % 5]); d.text((26, 92), 'L-750', font=FONT('cond', 34), fill=(240, 232, 214)); write(im, (150, 82), name, 84); write(im, (w-40-FONT('marker', 58).getlength(date), 104), date, 58, ink=(150, 26, 30)); return im
def face(name, date, w=1300, h=700):
    im = paper(w, h); d = ImageDraw.Draw(im); S = [(206, 82, 40), (222, 142, 44), (196, 48, 58), (84, 58, 120)]
    for i in range(4): d.rectangle([0, 34+i*26, w, 34+i*26+17], fill=S[i])
    for y in (330, 440, 550): d.line([(60, y), (w-60, y)], fill=(150, 150, 160), width=3)
    write(im, (70, 208), name, 118); write(im, (70, 356), date, 86, ink=(150, 26, 30)); write(im, (70, 470), 'LAST TAPE. DO NOT TAPE OVER', 60); return im
def vfd(state, n=0):
    im = Image.new('RGB', (900, 240), (0, 4, 4)); d = ImageDraw.Draw(im); c = (90, 255, 224); f = FONT('vt', 210); g = FONT('cond', 40)
    if state == 'none': pass
    elif state == 'clock': d.text((330, 0), '12:00', font=f, fill=c); d.text((190, 128), 'AM', font=g, fill=c)
    elif state == 'off': d.text((190, 128), 'AM', font=g, fill=c)
    else: [d.polygon(q, fill=c) for q in ([[(70, 66), (70, 172), (160, 119)]] if n >= 0 else [[(112, 72), (112, 166), (52, 119)], [(172, 72), (172, 166), (112, 119)]])]; d.text((330, 0), f'{int(n) % 10000:04d}', font=f, fill=c); n >= 0 and d.text((190, 128), 'SP', font=g, fill=c)       # the counter; going backwards, it counts down from nought
    d.text((20, 14), 'VTR', font=FONT('cond', 34), fill=(20, 90, 80) if state != 'play' else c); b = im.filter(ImageFilter.GaussianBlur(9)); a = np.asarray(im).astype(float)+np.asarray(b)*.75; x = np.arange(900); a *= (.80+.20*(np.arange(240) % 6 < 4))[:, None, None]; return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
def snow(f, w=480, h=360):
    """what the set shows, f frames after it was switched on: a line that opens, then a tape finding its place"""
    r = np.random.RandomState(1000+f); y = np.linspace(-1, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
    if f < 0: return np.zeros((h, w, 3))
    n = r.rand(h, w)**1.6; n = np.asarray(Image.fromarray((n*255).astype('uint8')).resize((w//2, h)).resize((w, h)))/255.; bar = sum(np.exp(-((y-c)/s)**2)*k for c, s, k in [(-.55+.9*((f*.043) % 2.2)-.4, .10, .9), (.4-((f*.061) % 1.9)*.8, .05, .6)]); a = .10+.62*n*(.55+bar)+.25*bar*(r.rand(h, 1) > .35); rgb = np.stack([a*.86, a*.97, a*1.14], -1); rgb += (r.rand(h, w//8+1).repeat(8, 1)[:, :w, None]-.5)*.10*np.array([1, -.4, .8])
    o = min(1, (f+1)/7.); hh, ww = (.004+.996*ss(.30, 1, o)), ss(0, .42, o)*1.02; m = (np.abs(y) < hh)*(np.abs(x) < ww+.02); g = np.exp(-(y/(hh+.02))**2*(1.2 if o < 1 else 0))*np.exp(-(np.clip(np.abs(x)-ww, 0, 9)/.03)**2); k = 1+3.4*(1-ss(.35, 1, o)); return np.clip(rgb*(m*g)[..., None]*k+(g*(1-ss(.3, 1, o))*1.5)[..., None], 0, 6)
def pic(a, name):
    p = f'{OUT}/{name}'; (a if isinstance(a, Image.Image) else Image.fromarray(np.clip(np.asarray(a)*255, 0, 255).astype('uint8'))).save(p); return p
# ------------------------------------------------------------------ materials
def nodes(name): m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes['Principled BSDF']
def load(p, data=False): im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return im
def mat(name, c, r=.5, metal=0, spec=.5, bump=0, scale=400, dust=0, coat=0, aniso=None, wear=0):
    m, t, b = nodes(name); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06; L = t.links.new; N = t.nodes.new; tc = N('ShaderNodeTexCoord')
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = aniso or (1, 1, 1); L(tc.outputs['Object'], mp.inputs['Vector'])
    if bump: n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4; L(mp.outputs[0], n.inputs['Vector']); q = N('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .0004; L(n.outputs[0], q.inputs['Height']); L(q.outputs[0], b.inputs['Normal'])
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 9; n2.inputs['Detail'].default_value = 8; n2.inputs['Roughness'].default_value = .62; L(tc.outputs['Object'], n2.inputs['Vector']); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .32; mr.inputs['From Max'].default_value = .72; mr.inputs['To Min'].default_value = r*.82; mr.inputs['To Max'].default_value = min(1, r*1.35); L(n2.outputs[0], mr.inputs['Value']); L(mr.outputs[0], b.inputs['Roughness'])
    if dust:
        g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], s.inputs[0]); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.use_clamp = True; L(s.outputs['Z'], k.inputs[0]); L(n2.outputs[0], k.inputs[1]); j = N('ShaderNodeMath'); j.operation = 'MULTIPLY'; j.inputs[1].default_value = dust; L(k.outputs[0], j.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*c, 1); mx.inputs[7].default_value = (.34, .31, .27, 1); L(j.outputs[0], mx.inputs[0]); L(mx.outputs[2], b.inputs['Base Color'])
    return m
def picmat(name, col=None, nor=None, rou=None, r=.7, spec=.4, uv=(1, 1), k=(1, 1, 1), nk=1., emit=0, sss=0, box=0, sat=1, sheen=0):
    m, t, b = nodes(name); L = t.links.new; N = t.nodes.new; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (*uv, uv[0]) if box else (*uv, 1); L(tc.outputs['Object' if box else 'UV'], mp.inputs['Vector']); b.inputs['Roughness'].default_value = r; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Sheen Weight'].default_value = sheen
    def img(p, data): i = N('ShaderNodeTexImage'); i.image = load(p, data) if isinstance(p, str) else p; L(mp.outputs[0], i.inputs['Vector']); (box and (setattr(i, 'projection', 'BOX'), setattr(i, 'projection_blend', .1))); return i
    if col: i = img(col, 0); h = N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; L(i.outputs[0], h.inputs['Color']); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*k, 1); L(h.outputs[0], x.inputs[6]); L(x.outputs[2], b.inputs['Base Color']); m['img'] = 1
    if col and emit: L(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit; b.inputs['Base Color'].default_value = (.004, .005, .005, 1); [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]
    if nor: i2 = img(nor, 1); q = N('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nk; L(i2.outputs[0], q.inputs['Color']); L(q.outputs[0], b.inputs['Normal'])
    if rou: i3 = img(rou, 1); L(i3.outputs[0], b.inputs['Roughness'])
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .36, .16); b.inputs['Subsurface Scale'].default_value = .006
    return m
def glow(name, c, k): m, t, b = nodes(name); b.inputs['Base Color'].default_value = (.01, .01, .01, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = k; return m
# ------------------------------------------------------------------ shapes
def put(o, m, smooth=True):
    if m: o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o
def box(x0, x1, y0, y1, z0, z1, m, b=.002, seg=3, name='b'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); o = C.object; o.name = name; o.scale = (abs(x1-x0), abs(y1-y0), abs(z1-z0)); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if b: q = o.modifiers.new('b', 'BEVEL'); q.width = b; q.segments = seg; q.limit_method = 'NONE'; q.harden_normals = True
    return put(o, m)
def cyl(p, r, h, m, ax='y', n=48, b=.001, name='c'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=n, location=p, rotation={'y': (math.pi/2, 0, 0), 'z': (0, 0, 0), 'x': (0, math.pi/2, 0)}[ax]); o = C.object; o.name = name
    if b: q = o.modifiers.new('b', 'BEVEL'); q.width = b; q.segments = 3; q.limit_method = 'ANGLE'; q.harden_normals = True
    return put(o, m)
def mesh(name, P, F, uv=None, m=None): d = bpy.data.meshes.new(name); d.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in f) for f in F]); (uv is not None) and (d.uv_layers.new().data.foreach_set('uv', np.asarray(uv, np.float32)[np.asarray(F).ravel()].ravel())); d.update(); o = bpy.data.objects.new(name, d); C.collection.objects.link(o); return put(o, m)
def quad(x0, x1, z0, z1, y, m, name='q'): return mesh(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], m)
def frame(x0, x1, z0, z1, X0, X1, Z0, Z1, y0, y1, m, b=.002, r=0): return [box(X0, X1, y0, y1, Z1, z1, m, b), box(X0, X1, y0, y1, z0, Z0, m, b), box(x0, X0, y0, y1, z0, z1, m, b), box(X1, x1, y0, y1, z0, z1, m, b)]
def text(t, x, y, z, s, m, al='LEFT'): bpy.ops.object.text_add(location=(x, y, z), rotation=(math.pi/2, 0, 0)); o = C.object; o.data.body = t; o.data.size = s; o.data.font = bpy.data.fonts.load(OUT+'/cond.ttf', check_existing=True); o.data.align_x = al; o.data.materials.append(m); return o
def cassette(m, lab_s=None, lab_t=None):
    """156 x 96 x 25 mm, its back edge towards you"""
    a = C.scene.objects.keys(); w, d, h = .156, .096, .025; e = bpy.data.objects.new('tape', None); C.collection.objects.link(e); L = [box(-w/2, w/2, -d/2, d/2, -h/2, -.0003, m['tape'], .0016), box(-w/2, w/2, -d/2, d/2, .0003, h/2, m['tape'], .0016)]
    for x in np.linspace(-.070, .070, 29): L.append(box(x-.0009, x+.0009, -d/2+.004, -d/2+.016, h/2-.0006, h/2+.0004, m['tape'], .0003, 1))
    L += [box(-w/2+.004, w/2-.004, d/2-.022, d/2+.0006, -.010, h/2+.0005, m['tape'], .001)]                     # the lid over the tape itself, at the front
    if lab_t: L.append(mesh('lt', [(-.066, -.029, h/2+.0005), (.026, -.029, h/2+.0005), (.026, .021, h/2+.0005), (-.066, .021, h/2+.0005)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], lab_t))
    for s in (1,): L.append(box(.034, .070, -.026, .018, h/2-.001, h/2+.0003, m['smoke'], .0004)); L.append(cyl((.052, -.004, h/2-.004), .0135, .006, m['cream'], 'z'))
    if lab_s: L.append(quad(-.068, .068, -.0098, .0098, -d/2-.0004, lab_s))
    for o in L: o.parent = e
    return e
# ------------------------------------------------------------------ the room
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = C.scene; M = {}
    M['black'] = mat('black', (.013, .013, .015), .36, bump=.25, scale=900, dust=.55); M['matte'] = mat('matte', (.017, .017, .018), .62, bump=.5, scale=1400, dust=.4); M['alu'] = mat('alu', (.62, .61, .58), .30, 1, bump=.22, scale=60, aniso=(1.2, 40, 60)); M['chrome'] = mat('chrome', (.80, .79, .76), .12, 1); M['tape'] = mat('tapeP', (.011, .011, .012), .44, bump=.35, scale=1800, dust=.10); M['smoke'] = mat('smoke', (.02, .017, .015), .08, spec=.6); M['cream'] = mat('cream', (.62, .60, .54), .4); M['hole'] = mat('hole', (.002, .002, .002), .9); M['ink'] = mat('ink', (.60, .58, .52), .6); M['inkd'] = mat('inkd', (.05, .05, .05), .6); M['red'] = mat('red', (.42, .02, .015), .35)
    M['wood'] = picmat('wood', TEX+'oak.jpg', TEX+'oak_n.jpg', None, r=.38, spec=.5, uv=(1.5, 1.5), k=(.42, .215, .105), nk=.35, box=1); M['table'] = picmat('table', TEX+'oak.jpg', TEX+'oak_n.jpg', None, r=.34, spec=.5, uv=(1.1, 1.1), k=(.33, .165, .080), nk=.5, box=1); M['wall'] = picmat('wall', TEX+'plaster_n.jpg', TEX+'plaster_n.jpg', None, r=.85, uv=(1.2, 1.2), k=(.20, .24, .20), nk=.5, box=1, sat=0)
    # the table, the wall
    zt = -.066; box(-1.5, 1.6, -.17, .52, zt-.03, zt, M['table'], .004); box(-1.5, 1.6, -.14, .50, zt-.7, zt-.03, M['table'], .003); box(-2.5, 2.6, .60, .62, -1, 1.8, M['wall'], 0)
    for x in np.arange(-2.4, 2.5, .092): box(x-.0022, x+.0022, .5975, .601, -1, 1.8, M['hole'], 0)
    # the deck: x -.118 to .326, z -.055 to .045
    X0, X1, Z0, Z1, D = -.118, .326, -.056, .046, .33; box(X0, X1, .006, D, Z0, Z1, M['matte'], .003, name='deck'); sx, sz = .0835, .0172
    frame(X0, X1, -.029, Z1, -sx, sx, -sz, sz, 0, .012, M['black'], .0016); [frame(-sx-.0035, sx+.0035, -sz-.0035, sz+.0035, -sx, sx, -sz, sz, -.0012, .006, M['chrome'], .0007)]; box(-sx, sx, .020, .24, -sz-.004, sz+.004, M['hole'], 0)
    e = bpy.data.objects.new('flap', None); C.collection.objects.link(e); e.location = (0, .0045, sz-.0008); f = box(-sx+.0006, sx-.0006, .0030, .0056, -sz+.0008, sz-.0014, M['black'], .0008); f.parent = e; f.matrix_parent_inverse = Matrix.Translation(V((0, .0045, sz-.0008))).inverted(); g = text('INSERT  VIDEO  CASSETTE', 0, .00285, -.0058, .0052, M['ink'], 'CENTER'); g.parent = e; g.matrix_parent_inverse = f.matrix_parent_inverse
    box(X0, X1, -.0015, .02, -.0545, -.0305, M['alu'], .0012); keys = [('REW', .0), ('PLAY', 0), ('F.FWD', 0), ('REC', 1), ('PAUSE', 0), ('STOP', 0), ('EJECT', 0)]
    for i, (n, r) in enumerate(keys): x = -.103+i*.0335; box(x, x+.0300, -.0072, .004, -.0500, -.0385, M['black'] if not r else M['red'], .0011, name='key_'+n); text(n, x+.015, -.00165, -.0360, .0043, M['inkd'], 'CENTER')
    for i in range(3): cyl((.166+i*.026, -.004, -.0425), .0062, .012, M['chrome'])
    for i, n in enumerate(['TRACKING', 'SHARP', 'VOL']): text(n, .166+i*.026, -.00165, -.0535, .0036, M['inkd'], 'CENTER')
    cyl((.292, -.003, -.0425), .0085, .010, M['black']); text('POWER', .292, -.00165, -.0540, .0036, M['inkd'], 'CENTER'); M['led'] = glow('led', (.10, 1, .22), 0); cyl((.268, -.0016, -.0425), .0019, .003, M['led'])
    box(.1150, .3060, -.0016, .003, -.0175, .0290, M['smoke'], .0014); M['vfd'] = picmat('vfd', pic(vfd('clock'), 'vfd_clock.png'), emit=3.2); quad(.1500, .2700, -.0103, .0217, -.00185, M['vfd'], 'vfd'); text('VIDEO CASSETTE RECORDER', -.0835, -.0004, .0345, .0062, M['ink']); text('4-HEAD   HI-FI', .3055, -.0004, .0345, .0052, M['ink'], 'RIGHT')
    for i in range(26): box(.0+i*.0105, .0062+i*.0105, .07, .28, Z1-.0004, Z1+.0004, M['hole'], 0)
    for x in (X0+.03, X1-.03): [cyl((x, y, Z0-.005), .012, .010, M['matte'], 'z') for y in (.04, .29)]
    # the set: x -.150 to .358
    T0, T1, B0, B1, TD, y = -.150, .358, .058, .466, .37, .010; box(T0+.001, T1-.001, y+.052, TD, B0+.001, B1-.001, M['wood'], .006, 4, name='set'); frame(T0, T1, B0, B1, T0+.014, T1-.014, B0+.014, B1-.014, y, y+.056, M['wood'], .005); box(T0+.013, T1-.013, y+.044, y+.054, B0+.013, B1-.013, M['hole'], 0); [cyl((x, q, .0525), .013, .012, M['matte'], 'z') for x in (T0+.05, T1-.05) for q in (.06, .30)]
    cx, cz, sw, sh = .047, .262, .152, .117; ox0, ox1, oz0, oz1 = cx-sw, cx+sw, cz-sh, cz+sh; frame(T0+.012, .2215, B0+.012, B1-.012, ox0-.004, ox1+.004, oz0-.004, oz1+.004, y+.006, y+.034, M['black'], .004); box(.2215, T1-.012, y+.006, y+.034, B0+.012, B1-.012, M['black'], .003)
    # the opening round the glass: rounded, and sloping in towards it
    n, R = 96, 5.2; ang = np.linspace(0, 2*np.pi, n, endpoint=False); se = lambda a, w, h, p=R: (np.sign(np.cos(a))*np.abs(np.cos(a))**(2/p)*w, np.sign(np.sin(a))*np.abs(np.sin(a))**(2/p)*h); P, F = [], []; rings = [(sw+.0045, sh+.0045, y+.004, 40), (sw+.003, sh+.003, y+.004, 12), (sw-.002, sh-.002, y+.0065, 7), (sw-.0085, sh-.0085, y+.020, R), (sw-.0095, sh-.0095, y+.030, R)]
    for w, h, yy, p in rings: u, v = se(ang, w, h, p); P += [(cx+a, yy, cz+b) for a, b in zip(u, v)]
    for r in range(len(rings)-1): F += [(r*n+i, r*n+(i+1) % n, (r+1)*n+(i+1) % n, (r+1)*n+i) for i in range(n)]
    mesh('surround', P, F, None, M['matte']); P, F, U = [], [], []; k = 40
    for j in range(k+1): u, v = se(ang, (sw-.004)*(j/k), (sh-.004)*(j/k), lerp(2.2, R, j/k)); P += [(cx+a, y+.0195+.0125*((a/sw)**2*.75+(b/sh)**2*.55), cz+b) for a, b in zip(u, v)]; U += [(.5+a/sw/2*1.03, .5+b/sh/2*1.03) for a, b in zip(u, v)]
    for j in range(k): F += [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for i in range(n)]
    im = load(pic(snow(-1), 'snow.png'), 1); M['crt'], t, b = nodes('crt'); b.inputs['Base Color'].default_value = (.010, .013, .012, 1); b.inputs['Roughness'].default_value = .035; b.inputs['Specular IOR Level'].default_value = .55; i = t.nodes.new('ShaderNodeTexImage'); i.image = im; i.name = 'pic'; t.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 5.6; mesh('crt', P, F, U, M['crt'])
    # its right-hand side: two dials, a loudspeaker, a switch
    for q, zc in ((.030, .398), (.030, .322)):
        cyl((.289, y+.004, zc), q, .006, M['alu']); cyl((.289, y-.004, zc), .019, .018, M['black']); box(.2868, .2912, y-.020, y-.004, zc-.020, zc+.020, M['black'], .0015); box(.2884, .2896, y-.0205, y-.018, zc+.006, zc+.018, M['ink'], .0002)
        for a in range(12): t_ = a/12*2*math.pi; text(str(a+2) if zc > .36 else '.', .289+math.sin(t_)*.0255, y+.0008, zc+math.cos(t_)*.0255-.0018, .0048, M['inkd'], 'CENTER')
    for i in range(15): box(.236, .342, y+.0035, y+.009, .104+i*.0112, .1105+i*.0112, M['matte'], .0012); box(.238, .340, y+.0062, y+.0075, .1105+i*.0112, .1152+i*.0112, M['hole'], 0)
    M['pwr'] = glow('pwr', (1, .06, .03), 0); cyl((.250, y+.004, .084), .0024, .004, M['pwr']); box(.300, .336, y, y+.010, .0775, .0905, M['alu'], .0015); frame(ox0-.0055, ox1+.0055, oz0-.0055, oz1+.0055, ox0-.0035, ox1+.0035, oz0-.0035, oz1+.0035, y+.0030, y+.008, M['chrome'], .0006)
    # the other tapes, a photograph, a cup
    for i, (a, b_, dx, yaw) in enumerate([('AUGUST', 'HOME', .006, .05), ('ASHLAND', 'OCT 26', -.004, -.04), ('BOSTON', 'OCT 27', .003, .03), ('GALVESTON', 'OCT 29', -.006, -.02), ('SAN JACINTO', 'OCT 31', .004, .06), ('E. SANDWICH', 'OCT 30', -.002, -.035)]): c = cassette(M, picmat('sp%d' % i, pic(spine(a, b_, i), 'spine_%d.png' % i), r=.75), None); c.location = (.470+dx, .10, zt+.0128+i*.0254); c.rotation_euler = (0, 0, yaw)
    box(-.352, -.206, .19, .205, zt, zt+.196, M['wood'], .003).rotation_euler = (-.16, 0, .22)
    p = SRC+'/assets/house/tex/print_1.jpg'; photo = pic(Image.open('/home/claude/betamax3000/public/a/x/ph_ash.jpg').convert('RGB'), 'photo.png') if os.path.exists('/home/claude/betamax3000/public/a/x/ph_ash.jpg') else p; q = quad(-.336, -.222, zt+.030, zt+.168, .1885, picmat('photo', photo, r=.25, k=(.8, .8, .8))); q.rotation_euler = (0, 0, 0); q.location = (0, 0, 0); q.parent = None; piv = Matrix.Translation(V((-.279, .1975, zt+.098)))@Euler((-.16, 0, .22)).to_matrix().to_4x4()@Matrix.Translation(-V((-.279, .1975, zt+.098))); q.matrix_world = piv
    cup = [(0, .033), (.004, .036), (.05, .0395), (.090, .0405), (.0925, .0395), (.090, .0375), (.02, .034), (.012, 0)]; P, F, n = [], [], 48
    for h, r in cup: P += [(math.cos(a/n*2*math.pi)*r, math.sin(a/n*2*math.pi)*r, h) for a in range(n)]
    for j in range(len(cup)-1): F += [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for i in range(n)]
    c = mesh('cup', P, F, None, mat('glaze', (.09, .16, .22), .18, coat=.6)); c.location = (-.225, -.035, zt); bpy.ops.mesh.primitive_torus_add(major_radius=.026, minor_radius=.0052, location=(-.273, -.035, zt+.048), rotation=(math.pi/2, 0, 0), major_segments=40, minor_segments=14); o = put(C.object, bpy.data.materials['glaze']); o.scale = (.85, 1.1, 1); co = cyl((-.225, -.035, zt+.079), .0368, .001, mat('coffee', (.025, .010, .005), .08), 'z', b=0)
    # the tape
    M['ls'] = picmat('ls', pic(spine('MAYFLOWER BEACH', 'OCT 31', 2), 'spine_x.png'), r=.75); M['lt'] = picmat('lt', pic(face('MAYFLOWER BEACH', 'OCT 31 2026'), 'face_x.png'), r=.75); tape = cassette(M, M['ls'], M['lt']); tape.name = 'TAPE'
    hand(M); lights(); return M
def hand(M):
    J = json.load(open(OUT+'/hand.json')); n = J['n']; sk = picmat('skin', HANDS+'skin_tone2.jpg', HANDS+'skin_n.jpg', HANDS+'skin_r.jpg', sss=.16, nk=1.1, spec=.42); cl = picmat('cloth', TEX+'shirt.jpg', None, None, r=.9, spec=.2, uv=(3.2, 3.2), k=(.80, .84, .92), sheen=.3)
    for part, m in (('skin', sk), ('sleeve', cl)):
        k = J['verts'][part]; P = np.fromfile(f'{OUT}/hand_{part}.f32', np.float32).reshape(n, k, 3); P = np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); I = np.fromfile(f'{OUT}/hand_{part}.idx', np.uint32).reshape(-1, 3); uv = np.fromfile(f'{OUT}/hand_{part}.uv', np.float32).reshape(-1, 2).copy()
        o = mesh('hand_'+part, P[0], I, uv, m); o.shape_key_add(name='b'); last = 60
        for f in range(1, last+1):
            q = o.shape_key_add(name=f'f{f}'); q.data.foreach_set('co', P[f].ravel()); [(setattr(q, 'value', v), q.keyframe_insert('value', frame=t)) for t, v in ((f-1, 0), (f, 1), (f+1, 0 if f < last else 1))]
        linear(o.data.shape_keys); q = o.modifiers.new('w', 'WEIGHTED_NORMAL') if part == 'x' else None; d = o.modifiers.new('sub', 'SUBSURF'); d.levels = d.render_levels = 1
        for h, f in ((False, 0), (True, last)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
def curves(idb):
    a = idb.animation_data and idb.animation_data.action
    if not a: return []
    if hasattr(a, 'fcurves'): return list(a.fcurves)
    return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def linear(idb):
    for c in curves(idb):
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
def lights():
    def area(p, at, size, e, c, name): d = bpy.data.lights.new(name, 'AREA'); d.shape = 'DISK'; d.size = size; d.energy = e; d.color = c; o = bpy.data.objects.new(name, d); C.collection.objects.link(o); o.location = p; o.rotation_euler = (V(at)-V(p)).to_track_quat('-Z', 'Y').to_euler(); return o
    area((-.45, -.75, .40), (.05, -.1, .02), .35, 2.6, (1, .70, .46), 'fill').visible_glossy = False; area((.62, -.52, .72), (.02, .02, 0), .16, 11.5, (1, .64, .36), 'lamp'); area((-1.3, -.5, 1.1), (0, .1, .2), .7, 9.0, (.33, .50, 1), 'window'); area((.2, .50, 1.3), (.1, .55, .3), .3, 2.0, (1, .66, .40), 'wallwash'); w = bpy.data.worlds.new('w'); C.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .016, .026, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1
CAM = [  # frame, where it stands, what it looks at, focal length, stop
  (0, (-.215, -.372, .150), (.026, -.070, .000), 37, 5.6), (30, (-.190, -.350, .132), (.020, -.010, .000), 38, 5.0), (46, (-.165, -.372, .122), (.028, .0, .008), 38, 5.0), (62, (-.080, -.590, .180), (.050, .0, .120), 36, 7.0), (92, (.074, -.990, .222), (.074, 0, .222), 34, 11.0), (107, (.074, -1.010, .222), (.074, 0, .222), 34, 11.0)]
def animate():
    s = C.scene; s.render.fps = FPS; s.frame_start, s.frame_end = 0, F_END; J = json.load(open(OUT+'/hand.json')); t = bpy.data.objects['TAPE']; t.rotation_mode = 'QUATERNION'
    for f, (x, y, z, p, yw, r) in enumerate(J['tape']):          # hand.mjs has y up and z towards you
        R = Euler((0, 0, 0)).to_matrix(); q = Euler((p, yw, r), 'ZXY').to_matrix(); c = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); t.location = (x, -z, y); t.rotation_quaternion = (c@q@c.transposed()).to_quaternion(); t.keyframe_insert('location', frame=f); t.keyframe_insert('rotation_quaternion', frame=f)
    linear(t); fl = bpy.data.objects['flap']
    for f in range(0, F_END+1):                                              # it lies on the tape as long as there is any in the slot
        z = J['tape'][min(f, len(J['tape'])-1)][2]; front, back = -z+.048, -z-.048; a = 0 if front < .004 else min(1.40, math.acos(max(-1, min(1, .0045/.034)))*ss(.0, .020, front-.004)) if back < .010 else 1.40*(1-ss(.010, .040, back)); fl.rotation_euler = (a, 0, 0); fl.keyframe_insert('rotation_euler', frame=f)
    linear(fl); d = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', d); C.collection.objects.link(o); s.camera = o; d.sensor_width = 36; d.dof.use_dof = True; d.clip_start = .01; o.rotation_mode = 'QUATERNION'
    for f in range(0, F_END+1):
        i = max(k for k in range(len(CAM)) if CAM[k][0] <= f); a, b = CAM[i], CAM[min(i+1, len(CAM)-1)]; k = (f-a[0])/max(1, b[0]-a[0]); P = [CAM[max(0, i-1)], a, b, CAM[min(i+2, len(CAM)-1)]]
        def cr(g):                                                           # through the points, without stopping at them
            p = [np.array(g(q), float) for q in P]; T = [q[0] for q in P]; h = max(1, T[2]-T[1]); m1 = (p[2]-p[0])/max(1, T[2]-T[0])*h if i > 0 else (p[2]-p[1])*.6; m2 = (p[3]-p[1])/max(1, T[3]-T[1])*h if i+2 < len(CAM) else np.zeros_like(p[1])*0; k2, k3 = k*k, k**3; return (2*k3-3*k2+1)*p[1]+(k3-2*k2+k)*m1+(-2*k3+3*k2)*p[2]+(k3-k2)*m2
        p, at = V(cr(lambda q: q[1])), V(cr(lambda q: q[2])); hh = 1-ss(70, 100, f); p += V((math.sin(f*.21)*.0012, math.sin(f*.13+1)*.0008, math.sin(f*.17+2)*.0012))*hh; o.location = p; o.rotation_quaternion = (at-p).to_track_quat('-Z', 'Y') if f < 92 else Euler((math.pi/2, 0, 0)).to_quaternion(); d.lens = float(cr(lambda q: [q[3]])[0]); d.dof.aperture_fstop = float(cr(lambda q: [q[4]])[0]); d.dof.focus_distance = float((lerp(V((.02, -.03, .0)), V((.05, .02, .24)), ss(44, 78, f))-p).length)
        for q, n in ((o, 'location'), (o, 'rotation_quaternion'), (d, 'lens'), (d.dof, 'aperture_fstop'), (d.dof, 'focus_distance')): (d if q is d.dof else q).keyframe_insert(('dof.' if q is d.dof else '')+n, frame=f)
    linear(o); linear(d)
def setup(w=W, h=H, spp=16, blur=True):
    s = C.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .10; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; s.render.resolution_x, s.render.resolution_y = w, h; s.render.use_motion_blur = blur; s.render.motion_blur_shutter = .45; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .45; s.render.use_persistent_data = True; s.render.image_settings.file_format = 'PNG'; s.render.threads_mode = 'FIXED'; s.render.threads = 2
def state(f, M, crt=None):
    """what is lit in this frame"""
    s = C.scene; s.frame_set(f); a = snow(f-F_ON) if crt is None else crt; os.makedirs(OUT+'/snow', exist_ok=True); n = M['crt'].node_tree.nodes['pic']; was = n.image; n.image = load(pic(a/3., f'snow/{f:04d}.png'), 1); (was and was != n.image) and bpy.data.images.remove(was); v = 'play' if f >= 47 else 'off' if (f // 12) % 2 else 'clock'; p = f'{OUT}/vfd_{v}.png'
    if not os.path.exists(p): vfd(v).save(p)
    n = [q for q in M['vfd'].node_tree.nodes if q.type == 'TEX_IMAGE'][0]; n.image = load(p); M['led'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 26 if f >= 47 else 0; M['pwr'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 22 if f >= F_ON-3 else 0
def shoot(p): C.scene.render.filepath = p; bpy.ops.render.render(write_still=True)
def plates(M, to=''):
    """the last view, taken apart: what the lamps light, what a white screen would light, and where on the screen (and on the deck's display) every pixel looks. film.py puts them back together with something on"""
    s = C.scene; c = s.cycles; os.makedirs(OUT+'/plates', exist_ok=True); setup(spp=128, blur=False); c.adaptive_threshold = .015; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; state(F_END, M, np.zeros((360, 480, 3))); P = lambda m: M[m].node_tree.nodes['Principled BSDF']; lamps = [o for o in s.objects if o.type == 'LIGHT']; bg = s.world.node_tree.nodes['Background']
    only = os.environ.get('ONLY'); vfd('none').save(OUT+'/vfd_none.png'); q = [n for n in M['vfd'].node_tree.nodes if n.type == 'TEX_IMAGE'][0]; q.image = load(OUT+'/vfd_none.png'); only or (shoot(OUT+'/plates/'+to+'room.exr'), print('room', flush=True))
    white = pic(np.ones((8, 8, 3)), 'white.png'); M['crt'].node_tree.nodes['pic'].image = load(white, 1); P('crt').inputs['Emission Strength'].default_value = 40; bg.inputs[1].default_value = 0; tube = bpy.data.objects['crt']; tube.visible_camera = False          # forty times as bright as it is taken for, or there would be nothing but noise; and not in the picture itself
    for o in lamps: o.hide_render = True
    for k in ('vfd', 'led', 'pwr'): P(k).inputs['Emission Strength'].default_value = 0
    c.sample_clamp_indirect = 0; c.samples = 192; c.adaptive_threshold = .03; shoot(OUT+'/plates/'+to+'tv.exr'); print('tv', flush=True); tube.visible_camera = True
    if only or to: return
    c.max_bounces = 0; c.use_denoising = False; c.samples = 96; c.use_adaptive_sampling = False; 
    P('crt').inputs['Emission Strength'].default_value = 0; q.image = load(white); P('vfd').inputs['Emission Strength'].default_value = 1; shoot(OUT+'/plates/maskv.exr'); s.camera.data.dof.use_dof = False; c.samples = 1; c.pixel_filter_type = 'BOX'; c.filter_width = .01
    for k, n in (('vfd', 'uvv'), ('crt', 'uv')):
        t = M[k].node_tree; tc = t.nodes.new('ShaderNodeTexCoord'); e = t.nodes.new('ShaderNodeEmission'); t.links.new(tc.outputs['UV'], e.inputs[0]); t.links.new(e.outputs[0], t.nodes['Material Output'].inputs['Surface']); shoot(f'{OUT}/plates/{n}.exr'); t.links.new(P(k).outputs[0], t.nodes['Material Output'].inputs['Surface']); P(k).inputs['Emission Strength'].default_value = 0
    print('masks', flush=True)
if __name__ == '__main__':
    import time; M = build(); animate()
    if DO == 'look':
        setup(W//2, H//2, 24, False)
        for f in ARG or [0, 14, 26, 40, 60, 107]: t = time.time(); state(f, M); shoot(f'{OUT}/look_{f:03d}.png'); print('frame', f, round(time.time()-t, 1), 's', flush=True)
    if DO == 'plates': plates(M)
    if DO == 'pile':                                                         # something changed on the pile of tapes and nowhere else: only that corner of every picture again, laid over what is there
        from bpy_extras.object_utils import world_to_camera_view as wc; setup(); s = C.scene; s.render.use_border = True; s.render.use_crop_to_border = False; X = [V((x, y, z)) for x in (.385, .555) for y in (-.005, .205) for z in (.0, .165)]
        def corner(f):
            s.frame_set(f); q = [wc(s, s.camera, p) for p in X]; q = [p for p in q if p.z > 0]; x0, x1, y0, y1 = min(p.x for p in q)-.012, max(p.x for p in q)+.012, min(p.y for p in q)-.012, max(p.y for p in q)+.012; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(1, x1), min(1, y1)
            if x1-x0 < .004 or y1-y0 < .004: return None
            s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, y0, y1; return [math.ceil(x0*W)+3, math.floor(x1*W)-3, H-math.floor(y1*H)+3, H-math.ceil(y0*H)-3]
        def over(old, new, b): a, n = np.asarray(Image.open(old).convert('RGB')).copy(), np.asarray(Image.open(new).convert('RGB')); x0, x1, y0, y1 = b; x1 = W if x1 > W-6 else x1; y1 = H if y1 > H-6 else y1; a[y0:y1, x0:x1] = n[y0:y1, x0:x1]; Image.fromarray(a).save(old)
        a, b = ARG or (0, F_END)
        for f in range(a, b+1):
            q = corner(f)
            if not q: print('frame', f, 'not in the picture', flush=True); continue
            t = time.time(); state(f, M); corner(f); shoot(OUT+'/corner.png'); over(f'{OUT}/film/{f:04d}.png', OUT+'/corner.png', q); print('frame', f, q, round(time.time()-t, 1), 's', flush=True)
        x0, x1, y0, y1 = corner(F_END); plates(M, 'c_')                          # and the two halves of the last view
        def exr(p): im = bpy.data.images.load(p); a = np.empty(W*H*4, np.float32); im.pixels.foreach_get(a); return a.reshape(H, W, 4)[::-1].copy()
        for n in ('room', 'tv'):
            a, c = exr(f'{OUT}/plates/{n}.exr'), exr(f'{OUT}/plates/c_{n}.exr'); a[y0:y1, x0:x1] = c[y0:y1, x0:x1]; im = bpy.data.images.new(n, W, H, alpha=True, float_buffer=True); im.pixels.foreach_set(a[::-1].ravel()); im.filepath_raw = f'{OUT}/plates/{n}.exr'; im.file_format = 'OPEN_EXR'; im.save(); print(n, flush=True)
    if DO == 'film':
        setup(); a, b = ARG or (0, F_END); os.makedirs(OUT+'/film', exist_ok=True)
        for f in range(a, b+1):
            p = f'{OUT}/film/{f:04d}.png'
            if os.path.exists(p): continue
            t = time.time(); state(f, M); shoot(p); print('frame', f, round(time.time()-t, 1), 's', flush=True)
