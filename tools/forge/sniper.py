"""Long guns and one short fat one: a bolt-action .338 on a chassis (mk22), a semi-automatic .50 (m107), and a six-shot 40 mm launcher (m32).
usage: sniper.py <glb dir> <tex dir> <geometry dir> [mk22|m107|m32 ...]
Weapon space as the M7 has it (muzzle -Z, +Y up, metres), with the grip, the trigger and the part of the handguard the left hand holds in the same place,
so that the holds solved for that rifle fit these as well. The grip itself is the M7's, cut out of its surface (dump.mjs)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
from PIL import Image, ImageDraw, ImageFont
ALU, STEEL, BRIGHT, POLY, RUBBER, SCOPE, GLASS, BRASS, BLACK, WHITE, COPPER, RED = range(1, 13)
MARK = next(f for f in ('/usr/share/fonts/truetype/google-fonts/apache/permanentmarker/PermanentMarker-Regular.ttf', '/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(f)); mm = lambda *a: tuple(v/1000 for v in a)
def bx(c, s, mid, part='main', r=.8, seg=1, rot=None): return box(mm(*c), mm(*s), r/1000, seg, mid, part, rot)
def cy(a, b, r, mid, part='main', n=24, bev=.5, r2=None, bs=1): return cyl(mm(*a), mm(*b), r/1000, n, mid, part, r2=None if r2 is None else r2/1000, bev=bev/1000, bs=bs)
def pz(pts, w, x, mid, part='main', bev=.8, seg=1): return prism([mm(*p) for p in pts], w/1000, 'x', mid, part, at=x/1000, bev=bev/1000, seg=seg)      # outline in (z, y)
def px(pts, z0, z1, mid, part='main', bev=.8, seg=1): return prism([mm(*p) for p in pts], abs(z1-z0)/1000, 'z', mid, part, at=(z0+z1)/2000, bev=bev/1000, seg=seg)      # outline in (x, y)
def tube(pr, mid, part='main', n=44, y=0, x=0): return lathe([(z/1000, max(r, 1e-6)/1000) for z, r in pr], n, 'z', mid, part, at=mm(x, y, 0))
def joined(T):
    if len(T) == 1: return T[0]
    only(T[0]); [q.select_set(True) for q in T]; bpy.context.view_layer.objects.active = T[0]; bpy.ops.object.join(); return bpy.context.active_object
def slot(c, l, h, d, mid=ALU, rot=None):
    """a stadium-shaped cutter lying along z, pushed in along x, turned about the bore afterwards"""
    p = [(math.cos(a)*h/2 + (l-h)/2*(1 if math.cos(a) > 0 else -1), math.sin(a)*h/2) for a in np.linspace(-math.pi/2, 1.5*math.pi, 21)[:-1]]; o = prism([mm(c[2]+a, c[1]+b) for a, b in p], d/1000, 'x', mid, at=c[0]/1000); return o if rot is None else move(o, rot=rz(rot[0]), about=mm(0, rot[1], 0))
def rail(z0, z1, y, mid=ALU, part='main', w=21.2):
    """Picatinny: z0 behind, z1 in front; y is where it stands"""
    s = [(-w/2+2.6, -.5), (-w/2+2.6, 3.0), (-w/2, 5.6), (-w/2, 6.9), (-w/2+2.3, 9.4), (w/2-2.3, 9.4), (w/2, 6.9), (w/2, 5.6), (w/2-2.6, 3.0), (w/2-2.6, -.5)]; o = px([(a, y+b) for a, b in s], z0, z1, mid, part, .35); n = int(abs(z0-z1)/10.01)
    return cut(o, joined([bx((0, y+8.2, z0-6-i*10.01), (40, 5.2, 5.35), mid, part, 0) for i in range(n)]))
def screw(p, d, r=3.2, mid=BLACK, part='main'):
    """a hex socket head: p on the surface, d outward"""
    p, d = np.array(p, float), np.array(d, float); o = cy(p-d*1.2, p+d*1.6, r, mid, part, 16, .5); q = cyl(mm(*(p+d*.5)), mm(*(p+d*4)), r*.52/1000, 6, mid, part); return cut(o, q)
def m7(geo):
    """the pistol grip of the M7 as the hand knows it"""
    T = np.fromfile(f'{geo}/spear_main.f32', np.float32).reshape(-1, 3, 3); c = T.mean(1); T = T[(c[:, 2] > .088) & (c[:, 2] < .175) & (c[:, 1] < -.0185)]; V, ix = np.unique(np.round(T.reshape(-1, 3), 5), axis=0, return_inverse=True); F = [tuple(f) for f in ix.reshape(-1, 3) if len(set(f)) == 3]; o = obj(V, F, POLY, 'main', False); o['uvd'] = 0; del o['uvd']; bevel(o, .0004, 1, 40) if False else None; return o
def guard(front=36, rear=96):
    out = [(rear+2, -17), (rear+1, -46), (rear-6, -49.5), (front+24, -51), (front+8, -49), (front, -43), (front, -17)]; inn = [(rear-5.5, -21), (rear-6.5, -44.5), (front+24, -46.6), (front+10, -45), (front+4, -40), (front+4, -21)]; return cut(pz(out, 13.5, 0, ALU, bev=1.2, seg=2), pz(inn, 40, 0, ALU, bev=0))
def trigger(part='trig'): return [pz([(72, -9), (64.5, -9), (64.2, -20), (66.2, -30), (69.5, -37.5), (68.0, -40.5), (71.0, -40.8), (73.2, -36.5), (72.6, -27), (72.2, -18)], 7.2, -.2, STEEL, part, bev=1.4, seg=2)]
def forend(z0, z1, top=68, mid=ALU, slots=True, y=36):
    """the octagon the left hand knows, hollow, with its rows of slots"""
    S = [(-11.5, 12), (11.5, 12), (20.6, 22), (20.6, 43), (10.4, top), (-10.4, top), (-20.6, 43), (-20.6, 22)]; o = px(S, z0, z1, mid, bev=1.0, seg=2); o = cut(o, px([(a*.80, 36+(b-36)*.80) for a, b in S], z0-3, z1-20, mid, bev=0), cy((0, y, z0+40), (0, y, z1-40), 16.4, mid, n=36, bev=0))
    if slots:
        T = []; n = int((z0-z1-34)/46)
        for i in range(n):
            z = z0-34-i*46; T += [slot((s*20, 32.5, z), 33, 7.4, 16) for s in (-1, 1)]; T.append(slot((0, 12, z), 33, 7.4, 16, rot=(90, 12))); T += [move(slot((0, 0, 0), 33, 6.6, 14), t=mm(s*15.6, 56, z), rot=rz(-s*22)) for s in (-1, 1)]; T += [move(slot((0, 0, 0), 33, 6.2, 14), t=mm(s*16.2, 17, z), rot=rz(s*48)) for s in (-1, 1)]
        o = cut(o, joined(T))
    return o
def scope(Y, zr, zf, part='scope', big=32):
    """a 34 mm tube on two rings; zr behind, zf in front"""
    L = []; add = L.append; c = (zr+zf)/2
    add(tube([(zf, big-3.2), (zf, big), (zf+3, big+.6), (zf+58, big+.6), (zf+62, big-.6), (zf+98, 18.2), (zf+104, 17), (c-26, 17), (c-22, 20.5), (c+20, 20.5), (c+24, 17), (zr-86, 17), (zr-82, 19.4), (zr-60, 21.8), (zr-56, 22.6), (zr-3, 22.6), (zr, 21.6), (zr, 19.4), (zr-9, 18.4)], SCOPE, part, 56, y=Y)); add(tube([(zf+9, big-3.2), (zf, big-3.2)], SCOPE, part, 48, y=Y))
    add(tube([(zf+6.5, 0), (zf+8, big-3.0), (zf+9, big-3.0), (zf+9, 0)], GLASS, part, 48, y=Y)); add(tube([(zr-4.4, 20.6), (zr+1.2, 23.6), (zr+3.4, 23.6), (zr+3.4, 19.8), (zr-4, 19.6)], RUBBER, 'ocu', 56, y=Y))
    mr = tube([(zr-55, 22.4), (zr-55, 24), (zr-40, 24), (zr-40, 22.4)], RUBBER, part, 56, y=Y); add(mr); [add(move(bx((0, Y+24.0, zr-47.5), (1.5, 1.4, 13), RUBBER, part, .3), rot=rz(k*15), about=mm(0, Y, 0))) for k in range(24)]; add(move(bx((0, Y+30, zr-47.5), (5, 14, 8), BLACK, part, 1.6, 2), rot=rz(62), about=mm(0, Y, 0)))
    add(bx((0, Y, c), (41, 41, 40), SCOPE, part, 6, 3))
    def knob(d, h, r, name):
        o = [cy((0, 0, 0), (0, 5, 0), r+1.2, SCOPE, part, 40, .8), cy((0, 4, 0), (0, h, 0), r, SCOPE, part, 40, 1.2)] + [move(bx((0, 5.8+(h-7)/2, r), (1.5, h-8.5, 1.5), SCOPE, part, .3), rot=ry(k*15)) for k in range(24)]; o.append(cy((0, h-.4, 0), (0, h+1.0, 0), r*.42, BLACK, part, 20, .3)); R = {'up': None, 'r': rz(-90), 'l': rz(90)}[d]; t = {'up': (0, Y+20, c), 'r': (20, Y, c), 'l': (-20, Y, c)}[d]
        for q in o: move(q, t=mm(*t), rot=R); add(q)
    knob('up', 27, 15.5, 'e'); knob('r', 20, 13.5, 'w'); knob('l', 17, 15, 'p')
    for z in (c-58, c+46):                                                                                        # rings, their caps and screws
        add(tube([(z-11, 17), (z-11, 22.4), (z+11, 22.4), (z+11, 17)], ALU, part, 44, y=Y)); [add(bx((s*22.5, Y, z), (7, 11, 21), ALU, part, 1.2)) for s in (-1, 1)]; [add(screw((s*22.5, Y+5.4, z+e), (0, 1, 0), 2.3, part=part)) for s in (-1, 1) for e in (-6, 6)]; add(bx((0, Y-26, z), (26, 22, 20.6), ALU, part, 1.6, 2))
    add(bx((0, 82.5, c-6), (31, 11, 128), ALU, part, 1.6, 2)); [add(bx((-17.5, 79, z), (6, 13, 26), ALU, part, 1.2)) for z in (c-52, c+40)]; [add(cy((-19, 79, z), (-26, 79, z), 5.6, BLACK, part, 6, .6)) for z in (c-52, c+40)]; return L
def ocular(Y, zr): return tube([(zr-3.5, 0), (zr-5, 19.4), (zr-6, 19.4), (zr-6, 0)], GLASS, 'lens', 48, y=Y)
def text(items, W=2400, H=420):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
    for x, y, s, t in items: d.text((x, y), t, font=f(s), fill=255, anchor='lm')
    return np.asarray(im, np.float32)/255

def mk22(geo):
    L = []; add = L.append; B = 36; Y = 121
    # upper: a long flat-sided tube with the port on the right and a slot for the handle
    U = [(-13, 11), (13, 11), (19.5, 17), (21, 24), (21, 46), (17, 57), (10.6, 68), (-10.6, 68), (-17, 57), (-21, 46), (-21, 24), (-19.5, 17)]; u = px(U, 152, -92, ALU, bev=1.2, seg=2)
    u = cut(u, cy((0, B, 170), (0, B, -60), 13.2, ALU, n=40, bev=0), px([(9, 23), (40, 20), (40, 54), (9, 50)], 44, -52, ALU, bev=0), px([(6, 14), (40, 2), (40, 40), (10, 44)], 136, 104, ALU, bev=0), bx((26, 48, -4), (12, 18, 176), ALU, r=0), bx((-26, 48, 20), (12, 18, 200), ALU, r=0)); add(u); add(px([(-9, 10.6), (9, 10.6), (9, 24), (-9, 24)], 42, -50, BLACK, bev=0))
    add(rail(151, -412, 68)); add(forend(-92, -412)); add(bx((0, 40, -91), (43, 60, 4), ALU, r=1.4, seg=2)); [add(screw((s*21, y, -80), (s, 0, 0), 3.4)) for s in (-1, 1) for y in (28, 42)]; [add(screw((s*21, 20, z), (s, 0, 0), 3)) for s in (-1, 1) for z in (90, 146)]
    # lower: magazine well, trigger housing, grip
    lo = pz([(150, 13), (-54, 13), (-56, -14), (-50, -22), (42, -26), (46, -19), (98, -19), (126, -21), (142, -12), (150, -4)], 31, 0, ALU, bev=2.2, seg=3); lo = cut(lo, px([(-12.4, 20), (12.4, 20), (12.4, -40), (-12.4, -40)], 36.5, -44.5, ALU, bev=0)); add(lo); [add(bx((s*15.6, -8, -4), (3, 26, 70), ALU, r=1.4, seg=2)) for s in (-1, 1)]; [add(bx((s*17.0, -8, 20-i*12), (1.6, 22, 4), ALU, r=.5)) for s in (-1, 1) for i in range(5)]
    add(guard(34, 96)); L.extend(trigger()); add(m7(geo)); add(pz([(150, 6), (128, -12), (126, -28), (140, -38), (150, -30), (160, -14), (160, 6)], 20, 0, ALU, bev=3, seg=3)); [add(cy((s*15, 0, 118), (s*19, 0, 118), 5, BLACK, n=18)) for s in (-1, 1)]; [add(move(bx((s*18.6, 0, 108), (2.6, 5, 22), BLACK, r=1), rot=rx(-28), about=mm(0, 0, 118))) for s in (-1, 1)]; add(bx((17, -4, 44), (4, 9, 18), BLACK, r=1.4)); [add(cy((s*14, 4, z), (s*17.4, 4, z), 3.4, STEEL, n=14)) for s in (-1, 1) for z in (68, 92)]
    # barrel: heavy, fluted, a brake on the end
    b = tube([(-60, 15.6), (-420, 15.2), (-470, 13.6), (-706, 12.2), (-706, 8)], STEEL, n=48, y=B); b = cut(b, joined([move(cy((0, B+16.2, -442), (0, B+15.0, -664), 4.2, STEEL, n=12, bev=0), rot=rz(k*60+30), about=mm(0, B, 0)) for k in range(6)])); add(b); add(tube([(-700, 14.6), (-712, 14.6), (-714, 12)], STEEL, n=40, y=B))
    k = tube([(-711, 12), (-713, 17.4), (-722, 18.6), (-806, 18.6), (-810, 17), (-810, 5.2), (-760, 5.2)], STEEL, n=48, y=B); k = cut(k, joined([bx((s*18, B, -738-i*22), (24, 21, 12), STEEL, r=1.4) for i in range(3) for s in (-1, 1)]), bx((0, B+22, -765), (30, 9, 90), STEEL, r=0), bx((0, B-22, -765), (30, 9, 90), STEEL, r=0)); add(k); add(cy((0, B, -700), (0, B, -780), 6.2, BLACK, n=24, bev=0))
    # folding stock: hinge, spine, strut, cheek piece, butt
    add(bx((0, 14, 162), (38, 40, 26), ALU, r=3, seg=3)); add(cy((-20, 32, 164), (-20, -4, 164), 6.4, STEEL, n=22, bev=1)); add(bx((-24, 14, 178), (6, 18, 26), BLACK, r=1.6))
    st = pz([(172, 27), (388, 27), (402, 40), (402, -62), (386, -62), (378, -40), (270, -10), (236, -4), (172, -4)], 27, 0, ALU, bev=3, seg=3); st = cut(st, pz([(286, 14), (372, 14), (372, -28), (292, -6)], 60, 0, ALU, bev=4, seg=3), slot((0, 12, 232), 62, 13, 60)); add(st)
    add(px([(-19, 30), (19, 30), (21, 48), (18, 68), (8, 78), (-8, 78), (-18, 68), (-21, 48)], 268, 384, POLY, bev=4, seg=4)); [add(cy((s*13, 20, z), (s*17.5, 20, z), 8, BLACK, n=22, bev=1.4)) for s in (-1, 1) for z in (286, 366)]
    add(pz([(402, 58), (416, 58), (420, 52), (420, -66), (416, -72), (402, -72)], 36, 0, ALU, bev=3, seg=2)); add(pz([(420, 60), (436, 54), (441, 30), (438, -10), (441, -48), (434, -74), (420, -74)], 40, 0, RUBBER, bev=5, seg=4)); [add(bx((0, 46-i*13, 440), (34, 4, 5), RUBBER, r=1.2)) for i in range(9)]
    # bipod folded forward under the front, on its own so that it can be let down
    add(bx((0, 5.5, -386), (30, 12, 34), BLACK, r=2, seg=2)); add(cy((-19, 1, -390), (19, 1, -390), 5, BLACK, n=18))
    for s in (-1, 1): add(cy((s*17, 1, -390), (s*23, 0, -536), 6.6, BLACK, 'legs', 20, 1)); add(cy((s*23, 0, -530), (s*26, -1, -640), 4.6, STEEL, 'legs', 16, .8)); add(cy((s*23, 0, -528), (s*23.3, 0, -546), 8.4, BLACK, 'legs', 20, 1.6)); add(cy((s*26, -1, -636), (s*26.6, -1, -662), 8.2, RUBBER, 'legs', 16, 3))
    # bolt: body, fluted, shroud behind, handle down on the right
    bo = tube([(150, 6), (156, 12.6), (174, 12.6), (178, 9), (178, 0)], STEEL, 'bolt', 32, y=B); add(bo); bd = tube([(152, 11.4), (-50, 11.4), (-54, 10), (-54, 0)], BRIGHT, 'bolt', 36, y=B); bd = cut(bd, joined([move(cy((0, B+12.6, 90), (0, B+12.6, -34), 2.6, BRIGHT, n=10, bev=0), rot=rz(q*45), about=mm(0, B, 0)) for q in range(8)])); add(bd)
    add(sweep([mm(8, B-2, 120), mm(20, B-8, 120), mm(34, B-15, 121), mm(50, B-24, 124), mm(62, B-31, 127)], [mm(5.6*math.cos(a), 5.6*math.sin(a)) for a in np.linspace(0, 2*math.pi, 13)[:-1]], STEEL, 'bolt', up=(0, 0, 1))); d = np.array([12, -7, 3])/math.sqrt(202); p = np.array([60, B-30, 126.6]); K = [cy(p, p+d*30, 9.6, BLACK, 'bolt', 26, 3.4, bs=3)]; K += [cy(p+d*(8+i*5), p+d*(10.4+i*5), 10.2, BLACK, 'bolt', 26, .8) for i in range(4)]; L.extend(K)
    # magazine, a round at its lips
    add(px([(-11.6, 14), (11.6, 14), (11.6, -118), (-11.6, -118)], 33.5, -42, BLACK, 'mag', bev=1.4, seg=2)); [add(bx((s*11.8, -58, -4), (1.4, 92, 6), BLACK, 'mag', .5)) for s in (-1, 1)]; [add(bx((0, -44-i*12, -42.6), (15, 5, 1.6), BLACK, 'mag', .5)) for i in range(6)]; add(px([(-13.4, -116), (13.4, -116), (13.4, -126), (-13.4, -126)], 36, -45, POLY, 'mag', bev=2, seg=2)); add(tube([(32, 0), (32, 7.2), (-8, 7.0), (-15, 4.4), (-40, .6)], BRASS, 'mag', 20, y=16))
    L.extend(scope(Y, 156, -196)); add(ocular(Y, 156)); return L

def m107(geo):
    L = []; add = L.append; B = 36; Y = 127
    # one long box of a receiver, the barrel sliding in it, a slot down the right side for the handle to run in
    U = [(-15, 9), (15, 9), (22, 15), (22, 58), (15, 68), (-15, 68), (-22, 58), (-22, 15)]; u = px(U, 236, -92, ALU, bev=1.4, seg=2)
    u = cut(u, cy((0, B, 260), (0, B, -70), 14.2, ALU, n=40, bev=0), px([(10, 22), (40, 18), (40, 58), (10, 54)], 40, -66, ALU, bev=0), px([(6, 16), (40, 2), (40, 41), (10, 44)], 228, 104, ALU, bev=0), *[bx((s*27, 57, z), (12, 7, 40), ALU, r=0) for s in (-1, 1) for z in (170, 60)]); add(u); add(px([(-10, 10), (10, 10), (10, 24), (-10, 24)], 38, -64, BLACK, bev=0))
    add(rail(234, -412, 68)); add(forend(-92, -412, slots=False)); f = L.pop(); add(cut(f, joined([cy((-40, y, z), (40, y, z), 8.6, ALU, n=26, bev=0) for z in range(-120, -400, -34) for y in (33,)]+[cy((0, -10, z), (0, 20, z), 6.4, ALU, n=22, bev=0) for z in range(-137, -390, -34)])))
    add(bx((0, 40, -91), (46, 62, 7), ALU, r=1.6, seg=2)); add(bx((0, 38, 238), (47, 66, 10), ALU, r=2.4, seg=2)); [add(screw((s*22, y, z), (s, 0, 0), 3.8)) for s in (-1, 1) for y, z in ((50, -80), (24, -80), (18, 96), (18, 232), (56, 232))]
    lo = pz([(236, 12), (-56, 12), (-60, -16), (-52, -26), (42, -29), (47, -19), (98, -19), (126, -21), (142, -10), (236, -6)], 34, 0, ALU, bev=2.4, seg=3); lo = cut(lo, px([(-13.4, 20), (13.4, 20), (13.4, -40), (-13.4, -40)], 38.5, -47, ALU, bev=0)); add(lo); [add(pz([(30, 6), (-48, 6), (-52, -18), (34, -22)], 3, s*17.2, ALU, bev=1)) for s in (-1, 1)]
    add(guard(34, 96)); L.extend(trigger()); add(m7(geo)); [add(cy((s*16, 1, 118), (s*21, 1, 118), 5.6, BLACK, n=18)) for s in (-1, 1)]; [add(move(bx((s*20.4, 1, 107), (3, 5.6, 24), BLACK, r=1), rot=rx(-28), about=mm(0, 1, 118))) for s in (-1, 1)]; add(bx((18.4, -8, 44), (4, 10, 20), BLACK, r=1.4))
    # butt: two bars, a plate, the grip for the other hand and its little leg
    add(pz([(234, 58), (400, 58), (400, 34), (234, 30)], 26, 0, ALU, bev=3, seg=3)); add(px([(-17, 52), (17, 52), (21, 62), (17, 76), (7, 82), (-7, 82), (-17, 76), (-21, 62)], 262, 396, RUBBER, bev=5, seg=4)); add(pz([(236, 6), (300, -4), (330, -58), (352, -62), (346, -2), (402, 6), (402, 20), (236, 24)], 22, 0, ALU, bev=3.4, seg=3)); add(pz([(398, 66), (418, 66), (420, 58), (420, -74), (416, -80), (398, -80)], 40, 0, ALU, bev=3, seg=2)); add(pz([(420, 68), (440, 60), (446, 34), (442, -12), (446, -54), (436, -84), (420, -84)], 46, 0, RUBBER, bev=6, seg=4)); [add(bx((0, 52-i*14, 445), (38, 4.4, 5), RUBBER, r=1.3)) for i in range(9)]; add(cy((0, -60, 341), (0, -92, 341), 7.6, STEEL, n=20, bev=1)); add(cy((0, -92, 341), (0, -101, 341), 14, RUBBER, n=24, bev=3))
    # barrel, thick, with cooling flutes; the arrowhead on the end of it
    b = tube([(-60, 21), (-420, 20.4), (-440, 18.2), (-748, 16.4), (-748, 9)], STEEL, n=52, y=B); b = cut(b, joined([move(cy((0, B+21.4, -452), (0, B+19.6, -716), 5, STEEL, n=12, bev=0), rot=rz(k*45+22.5), about=mm(0, B, 0)) for k in range(8)])); add(b); add(tube([(-738, 20), (-756, 20), (-758, 15)], STEEL, n=40, y=B))
    for z0, w1, w2 in ((-756, 20, 44), (-806, 22, 47)):
        q = prism([mm(*v) for v in ((-w1, -z0+0), (-w2, -z0+34), (-w2, -z0+46), (-w1, -z0+44), (w1, -z0+44), (w2, -z0+46), (w2, -z0+34), (w1, -z0+0))], .038, 'y', STEEL, 'main', at=B/1000, bev=.0014, seg=2); m_ = [v.co.copy() for v in q.data.vertices]
        if max(v.z for v in m_) > 0 and min(v.z for v in m_) > 0:
            for v in q.data.vertices: v.co.z = -v.co.z
            q.data.flip_normals()
        q = cut(q, joined([bx((s*(w2-6), B, z0-24), (30, 24, 13), STEEL, r=1.2) for s in (-1, 1)]), cy((0, B, z0+10), (0, B, z0-60), 9.5, STEEL, n=28, bev=0)); add(q)
    add(cy((0, B, -740), (0, B, -846), 9.4, BLACK, n=24, bev=0)); add(tube([(-846, 9), (-846, 20), (-858, 20), (-860, 17), (-860, 8)], STEEL, n=40, y=B))
    add(bx((0, 5, -386), (36, 14, 40), BLACK, r=2.4, seg=2)); add(cy((-23, 1, -390), (23, 1, -390), 6, BLACK, n=18))
    for s in (-1, 1): add(cy((s*20, 1, -390), (s*27, 0, -540), 8, BLACK, 'legs', 20, 1)); add(cy((s*27, 0, -534), (s*30, -1, -650), 5.6, STEEL, 'legs', 16, .8)); add(cy((s*27, 0, -532), (s*27.4, 0, -552), 10, BLACK, 'legs', 20, 1.6)); add(cy((s*30, -1, -646), (s*30.6, -1, -676), 9.6, RUBBER, 'legs', 16, 3))
    bd = tube([(232, 0), (232, 11), (226, 12.6), (-62, 12.6), (-68, 10.6), (-68, 0)], BRIGHT, 'bolt', 36, y=B); add(bd); add(sweep([mm(8, B-2, 120), mm(20, B-8, 120), mm(34, B-15, 121), mm(50, B-24, 124), mm(62, B-31, 127)], [mm(6.2*math.cos(a), 6.2*math.sin(a)) for a in np.linspace(0, 2*math.pi, 13)[:-1]], STEEL, 'bolt', up=(0, 0, 1))); d = np.array([12, -7, 3])/math.sqrt(202); p = np.array([60, B-30, 126.6]); L.extend([cy(p, p+d*30, 9.6, BLACK, 'bolt', 26, 3.4, bs=3)]+[cy(p+d*(8+i*5), p+d*(10.4+i*5), 10.2, BLACK, 'bolt', 26, .8) for i in range(4)])
    add(px([(-12.6, 14), (12.6, 14), (12.6, -138), (-12.6, -138)], 35.5, -44.5, STEEL, 'mag', bev=1.4, seg=2)); [add(bx((s*12.8, -66, z), (1.6, 118, 7), STEEL, 'mag', .6)) for s in (-1, 1) for z in (-24, 14)]; add(px([(-14.6, -136), (14.6, -136), (14.6, -146), (-14.6, -146)], 38, -47, BLACK, 'mag', bev=2, seg=2)); add(tube([(34, 0), (34, 10), (-14, 9.6), (-22, 6.2), (-44, .8)], BRASS, 'mag', 22, y=16))
    L.extend(scope(Y, 156, -196, big=34)); add(ocular(Y, 156)); return L

def m32(geo):
    """revolver of a launcher: the drum hangs below the barrel; the chamber at the top is the one that fires"""
    L = []; add = L.append; B = 36; D = 0
    def ring_(z0, z1, ro, ri, mid, part='main', y=0, n=48): return tube([(z0, ri), (z0, ro), (z1, ro), (z1, ri)], mid, part, n, y=y)
    dr = tube([(-22, 0), (-22, 56), (-26, 60), (-146, 60), (-150, 56), (-150, 0)], ALU, 'cyl', 72, y=D); a6 = [k*60 for k in range(6)]; dr = cut(dr, joined([cy((36*math.sin(math.radians(a)), 36*math.cos(math.radians(a)), -10), (36*math.sin(math.radians(a)), 36*math.cos(math.radians(a)), -170), 17.2, ALU, n=30, bev=0) for a in a6]), joined([cy((63*math.sin(math.radians(a+30)), 63*math.cos(math.radians(a+30)), -8), (63*math.sin(math.radians(a+30)), 63*math.cos(math.radians(a+30)), -122), 13, ALU, n=26, bev=0) for a in a6])); add(dr)
    for a in a6: x, y = 36*math.sin(math.radians(a)), 36*math.cos(math.radians(a)); add(tube([(-21, 0), (-21, 17), (-24, 17), (-24, 16.2), (-60, 16.2)], BRASS, 'cyl', 30, y=y, x=x)); add(tube([(-20.4, 0), (-20.4, 4.6), (-21.2, 4.6)], COPPER, 'cyl', 18, y=y, x=x)); add(tube([(-62, 16.4), (-104, 16.2), (-122, 11), (-128, 0)], RED if a % 120 else SCOPE, 'cyl', 28, y=y, x=x))
    add(cy((0, D, -8), (0, D, -166), 6.5, STEEL, n=24)); [add(cut(px([(62*math.cos(t), 62*math.sin(t)) for t in np.linspace(0, 2*math.pi, 49)[:-1]], z0, z1, ALU, bev=1.4, seg=2), *[cy((36*math.sin(math.radians(a)), 36*math.cos(math.radians(a)), z0+9), (36*math.sin(math.radians(a)), 36*math.cos(math.radians(a)), z1-9), 15, ALU, n=26, bev=0) for a in ((60, 120, 180, 240, 300) if z1 > -50 else (0,))])) for z0, z1 in ((-8, -19), (-153, -165))]
    add(px([(-16, 58), (16, 58), (19, 64), (15, 72), (-15, 72), (-19, 64)], 46, -330, ALU, bev=1.4, seg=2)); add(rail(44, -326, 71.5)); [add(px([(s*12, 58), (s*40, 46), (s*48, 40), (s*46, 34), (s*12, 46)], -6, -21, ALU, bev=1)) for s in (-1, 1)]; [add(px([(s*12, 58), (s*40, 46), (s*48, 40), (s*46, 34), (s*12, 46)], -151, -167, ALU, bev=1)) for s in (-1, 1)]
    br = tube([(-160, 20.5), (-160, 25.5), (-396, 24.5), (-400, 26.5), (-416, 26.5), (-419, 24), (-419, 20.4), (-160, 20.4)], STEEL, n=52, y=B); add(br); [add(ring_(z, z-14, 28.5, 24, ALU, y=B)) for z in (-196, -262, -330)]; add(cy((0, B, -170), (0, B, -400), 20.45, BLACK, n=36, bev=0)) if False else None
    add(px([(-13, 8), (13, 8), (17, 14), (17, 22), (-17, 22), (-17, 14)], -196, -344, ALU, bev=1.2, seg=2)); [add(bx((0, 9, -210-i*20), (21.2, 5.2, 9), ALU, r=.6)) for i in range(7)]
    # the frame behind the drum, the grip, the butt
    add(pz([(58, 72), (-8, 72), (-8, -52), (6, -60), (22, -44), (30, -19), (98, -19), (126, -21), (146, -8), (150, 14), (150, 46), (120, 58)], 30, 0, ALU, bev=2.6, seg=3)); add(guard(34, 96)); L.extend(trigger()); add(m7(geo)); [add(cy((s*14, 4, 116), (s*19, 4, 116), 5.4, BLACK, n=18)) for s in (-1, 1)]; [add(move(bx((s*18.4, 4, 106), (2.8, 5.4, 22), BLACK, r=1), rot=rx(-28), about=mm(0, 4, 116))) for s in (-1, 1)]; [add(screw((s*15, y, z), (s, 0, 0), 3.4)) for s in (-1, 1) for y, z in ((52, 20), (-34, 6), (30, 130))]
    add(tube([(146, 0), (146, 15.4), (392, 15.4), (396, 13), (396, 0)], STEEL, n=36, y=30)); add(px([(-15, 12), (15, 12), (18, 22), (18, 40), (9, 56), (-9, 56), (-18, 40), (-18, 22)], 262, 400, POLY, bev=4, seg=3)); add(pz([(398, 58), (398, -58), (386, -62), (372, -48), (330, 8), (300, 14), (300, 30), (398, 40)], 24, 0, POLY, bev=4, seg=3)); add(pz([(398, 62), (414, 58), (418, 20), (414, -50), (404, -66), (398, -66)], 36, 0, RUBBER, bev=5, seg=4))
    # a small open sight, and what holds it
    add(bx((0, 86, -30), (24, 9, 44), BLACK, r=1.6, seg=2)); w = px([(-17, 90), (17, 90), (19, 96), (19, 122), (14, 128), (-14, 128), (-19, 122), (-19, 96)], -24, -46, BLACK, bev=1.6, seg=2); w = cut(w, px([(-14, 95), (14, 95), (15.4, 98), (15.4, 120), (12, 124), (-12, 124), (-15.4, 120), (-15.4, 98)], 0, -90, BLACK, bev=0)); add(w); add(bx((14, 88, -30), (8, 9, 14), BLACK, r=1.4)); return L
def round40(geo): return [tube([(23, 0), (23, 17), (20, 17), (20, 16.2), (-16, 16.2)], BRASS, n=30), tube([(23.6, 0), (23.6, 4.6), (22.8, 4.6)], COPPER, n=16), tube([(-18, 16.4), (-60, 16.2), (-78, 11), (-84, 0)], RED, n=28)]

def paint(B, S, tpm, kind):
    P, mid = B['P'], B['mid']; m = mid > 0; is_ = lambda *i: np.isin(mid, i); ao = np.where(m, B['ao'], 1); edge = np.clip(B['pt']*9, 0, 1)*ss(.35, .75, ao); x, y, z = P[..., 0], P[..., 1], P[..., 2]; f1, f2, f3 = fbm(P, 26, 4), fbm(P, 105, 3, 2), fbm(P, 560, 2, 4)
    base = {'mk22': '#6e6650', 'm107': '#7d6c4d', 'm32': '#3b3d2c', 'round40': '#3b3d2c'}[kind]; C = {ALU: base, STEEL: '#2b2c2d', BRIGHT: '#8f918f', POLY: '#1d1d1c', RUBBER: '#121212', SCOPE: '#232322', GLASS: '#0a1414', BRASS: '#a27a3c', BLACK: '#17181a', WHITE: '#c9c7bd', COPPER: '#8a4a2a', RED: '#7a1a12'}; Rg = {ALU: .62, STEEL: .46, BRIGHT: .30, POLY: .78, RUBBER: .92, SCOPE: .56, GLASS: .08, BRASS: .32, BLACK: .58, WHITE: .6, COPPER: .36, RED: .5}; Mt = {ALU: .10, STEEL: .55, BRIGHT: .9, BRASS: .9, COPPER: .9, SCOPE: .25}
    a = np.zeros((S, S, 3), np.float32); r = np.full((S, S), .8, np.float32); h = np.zeros((S, S), np.float32)
    for i, c in C.items(): t = mid == i; a[t] = hexc(c)**2.2; r[t] = Rg[i]
    if kind == 'mk22':                                                  # sprayed on in the field: dune sand, bands of green and brown through a handful of beach grass
        sk = is_(ALU, STEEL, SCOPE, POLY) * (1-ss(.62, .80, f2*.5+.5*f3)*.0); along = z*1000 + 26*np.sin(y*61) + 34*(f1-.5)*2; t = np.stack([np.sin(z*0+along/47.0), np.sin(along/47.0+2.2)]); gr = ss(.15, .55, t[0]+(f1-.5)*1.4)
        bl = np.zeros((S, S), np.float32); rg = np.random.default_rng(4)
        for q in range(46):                                             # blades: thin slanting lines the paint did not get behind
            z0, sl, w, off = rg.uniform(-.82, .44), rg.uniform(-1.2, 1.2), rg.uniform(.0010, .0022), rg.uniform(-9, 9); d = np.abs((z-z0) - sl*(y-.03) - .012*np.sin(y*off*4)); bl = np.maximum(bl, 1-ss(w*.6, w*1.5, d))
        sand, green, brown = (hexc(q)**2.2 for q in ('#8b7f63', '#474a32', '#4b3d2c')); br = ss(.35, .75, t[1]+(fbm(P, 19, 3, 5)-.5)*1.6)*(1-gr); col = np.where(is_(ALU)[..., None], a, sand); col = col*(1-gr[..., None]*.92) + green*(gr[..., None]*.92); col = col*(1-br[..., None]*.85) + brown*(br[..., None]*.85); col = col*(1-(bl*np.maximum(gr, br)*.85)[..., None]) + sand*(bl*np.maximum(gr, br)*.85)[..., None]
        cover = np.where(is_(ALU), 1, np.where(is_(SCOPE), .90, np.where(is_(STEEL)*(np.hypot(x, y-.036) < .0135)*(z > -.42), 0, .86)))*sk; cover = cover*(1-ss(.10, .32, np.clip(1-ao, 0, 1)-.35)*.6); cover *= 1-is_(SCOPE)*ss(.140, .152, z); a = a*(1-cover[..., None]) + col*cover[..., None]; r = r*(1-cover) + .78*cover; h += cover*(f3-.5)*.00003
    a *= (1+(f1-.5)*.20+(f2-.5)*.12)[..., None]; r += (f2-.5)*.14; h += (f3-.5)*.00002
    if kind == 'm107':                                                  # somebody has written on it, on the flat of the receiver
        im = Image.new('L', (2600, 520), 0); d_ = ImageDraw.Draw(im); d_.text((60, 250), 'SAY WHEN', font=ImageFont.truetype(MARK, 420), fill=255, anchor='lm'); E = np.asarray(im, np.float32)/255; H, W = E.shape; u, v = np.where(x < 0, (z-.012)/.170*W, -1).astype(np.float32), ((.0535-y)/.034*H).astype(np.float32); t = cv2.remap(E, u, v, cv2.INTER_AREA)*(x < -.0195)*is_(ALU)*(.72+.28*ss(.3, .6, f2)); a = a*(1-t[..., None]*.86) + .62*t[..., None]*.86; r = r*(1-t)+.7*t
    if kind in ('mk22', 'm107'):                                        # the maker's marks, cut into the left side. Seen from there the muzzle is on the left, so letters run with z
        E = text([(40, 120, 92, {'mk22': 'MK 22  MOD 0', 'm107': 'M107  A2'}[kind]), (40, 250, 60, {'mk22': 'CAL  .338 NM', 'm107': 'CAL  .50 BMG'}[kind]), (900, 110, 56, 'MAYFLOWER ARSENAL'), (900, 190, 50, 'DENNIS  MASS.'), (900, 290, 60, {'mk22': 'DF-0611', 'm107': 'DF-3118'}[kind])]); H, W = E.shape; zc, yc, sc = (.062, .0055, .098) if kind == 'mk22' else (.08, .0, .12); u, v = ((z-(zc-sc/2))/sc*W).astype(np.float32), ((yc+sc*H/W/2-y)/(sc*H/W)*H).astype(np.float32); t = cv2.remap(E, u, v, cv2.INTER_AREA)*(x < -.0125)*is_(ALU); h -= t*.00025; a = a*(1-(t*.6)[..., None]) + .30*(t*.6)[..., None]
        if kind == 'mk22':                                              # numbers round the turret
            T = text([(i*200+40, 210, 120, str(i)) for i in range(12)]); H, W = T.shape; cx, cz, Yt = 0, -.020, .121; an = np.arctan2(x-cx, z-cz); u, v = ((an/(2*math.pi)+.5)*W).astype(np.float32), ((.1475-y)/.007*H).astype(np.float32); t = cv2.remap(T, u, v, cv2.INTER_AREA)*is_(SCOPE)*(y > .140)*(y < .148)*(np.hypot(x, z-cz) < .0185); a = a*(1-t[..., None]*.8) + .55*t[..., None]*.8
    wear = ss(.42, 1.05, edge + (f2-.5)*.95); s = is_(ALU)*wear*.72; a = a*(1-s[..., None]) + np.array([.20, .195, .185], np.float32)*s[..., None]; r -= s*.16; s = is_(STEEL, BLACK, SCOPE)*wear*.42; a = a*(1-s[..., None]) + .15*s[..., None]; r -= s*.10
    if kind == 'mk22': hd = is_(BLACK)*(x > .055)*.35*ss(.3, .9, f2*.5+edge); a = a*(1-hd[..., None]) + .10*hd[..., None]
    dirt = np.clip((1-ao)*1.35, 0, 1)*ss(.40, .66, f1*.5+f2*.5)*.55*(~is_(GLASS)); a = a*(1-dirt[..., None]) + (hexc('#8d7a5a')**2.2)*dirt[..., None]*.7; r = r*(1-dirt)+.95*dirt; a *= (.45+.55*ao)[..., None]; gl = is_(GLASS); a[gl] = hexc('#0b1716')**2.2; r[gl] = .06
    return a.clip(0, 1)**(1/2.2), height2n(h, m, tpm), r.clip(.04, 1), m

if __name__ == '__main__':
    OG, OT, GEO = sys.argv[1:4]; want = sys.argv[4:] or ['mk22']; LOOK = os.environ.get('LOOK')
    for nm in want:
        reset(); o, names = assemble(globals()[nm](GEO), 35, 62, {GLASS: .3, BRASS: .6, RUBBER: .7}); S = 2048
        if LOOK:                                                        # only the shape, grey
            shoot(f'/tmp/sn/{nm}_look.jpg', [((0, .02, -.17), 90, 4, 1.75), ((0, .02, -.17), -90, 4, 1.75), ((0, .05, .05), 58, 28, .62), ((0, .06, .06), -140, 26, .56), ((0, .03, -.10), 40, -24, .70), ((0, .09, .02), 90, 10, .52)], (1000, 520), 20, cols=2); print(nm, 'tris', len(o.data.polygons)); continue
        pack(o, .0016); A = arrays(o); tpm = density(A, S*2); B = raster(A, S*2); bk = bake(o, S, ('ao', 'pt'), 48, .03, .0008)
        for k, v in bk.items(): B[k] = cv2.resize(v, (S*2, S*2), interpolation=cv2.INTER_LINEAR)
        a, n, r, m = paint(B, S*2, tpm, nm); save(nm, OT, a, n, r, None, m, size=S); print(nm, 'tris', len(A['part']), glb(f'{OG}/{nm}.glb', A, names, nm), 'px/mm %.2f' % (tpm/2000), 'atlas %.2f' % m.mean()); preview_mat(o, nm, OT)
        shoot(f'/tmp/sn/{nm}.jpg', [((0, .02, -.17), 90, 4, 1.75), ((0, .02, -.17), -90, 4, 1.75), ((0, .05, .05), 58, 28, .62), ((0, .06, .06), -140, 26, .56), ((0, .03, -.10), 40, -24, .70), ((0, .09, .02), 90, 10, .52)], (1000, 520), 24, cols=2)
