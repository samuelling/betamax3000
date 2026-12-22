"""The heavy gun (an M2-pattern .50 on a post mount), the hand detonator for the beach charges, and the small attack drone.
usage: fifty.py <glb dir> <tex dir> [fifty|clacker|quad ...]     gun origin: on the bore line over the trunnion; muzzle -Z"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
from PIL import Image, ImageDraw, ImageFont
PARK, BLUE, WORN, GRIP, OLIVE, BRASS, COPPER, LINK, RUBBER, CARBON, YEL, RED, BLACK, TAPE = range(1, 15)
mm = lambda *a: tuple(v/1000 for v in a)
def bx(c, s, mid, part='main', r=.8, seg=1, rot=None): return box(mm(*c), mm(*s), r/1000, seg, mid, part, rot)
def cy(a, b, r, mid, part='main', n=20, bev=.5, r2=None): return cyl(mm(*a), mm(*b), r/1000, n, mid, part, r2=None if r2 is None else r2/1000, bev=bev/1000, bs=1)
def pz(pts, w, x, mid, part='main', bev=.8, seg=1): return prism([mm(*p) for p in pts], w/1000, 'x', mid, part, at=x/1000, bev=bev/1000, seg=seg)      # outline in (z, y)
def px(pts, l, z, mid, part='main', bev=.8, seg=1): return prism([mm(*p) for p in pts], l/1000, 'z', mid, part, at=z/1000, bev=bev/1000, seg=seg)      # outline in (x, y)

def fifty(hi=True):
    L = []; add = L.append; S = 40 if hi else 20
    # receiver: side plates, floor, trunnion block, rivets
    add(bx((0, -10, 190), (66, 128, 424), PARK, r=1.6, seg=2))
    for s in (-1, 1):
        add(bx((s*35, -14, 200), (6, 116, 396), PARK, r=1.0)); add(bx((s*38.6, -52, 206), (4, 22, 372), PARK, r=.8)); add(bx((s*38.6, 34, 250), (4, 12, 280), PARK, r=.8))
        for z in (18, 52, 92, 150, 210, 270, 330, 384): add(cy((s*37, -52, z), (s*42.4, -52, z), 4.2, PARK, n=10, bev=1.4))
        for z, y in ((14, 20), (14, -12), (392, 14), (392, -26), (318, 34), (214, 34)): add(cy((s*37, y, z), (s*41.6, y, z), 3.8, PARK, n=10, bev=1.2))
    add(bx((0, -2, -14), (76, 104, 40), PARK, r=3, seg=2)); add(bx((0, -66, 40), (52, 22, 96), PARK, r=2)); add(cy((-46, -66, 30), (46, -66, 30), 9.5, WORN, n=22))                       # trunnion pin
    # top cover: stepped, with its latch at the back and the feed hump
    add(pz([(-30, 54), (372, 54), (378, 60), (378, 74), (350, 80), (232, 80), (214, 88), (40, 88), (18, 80), (-24, 78), (-32, 70)], 64, 0, PARK, bev=2.0, seg=2)); add(bx((0, 88.5, 128), (44, 6, 150), PARK, r=2)); add(cy((-38, 66, -22), (38, 66, -22), 8, PARK, n=18)); add(bx((0, 78, 362), (26, 14, 18), WORN, r=2)); add(cy((-23, 82, 366), (23, 82, 366), 4.6, WORN, n=14))
    for z in (70, 186): add(cy((-14, 91, z), (-14, 94, z), 5, WORN, n=12)); add(cy((14, 91, z), (14, 94, z), 5, WORN, n=12))
    # feed tray, left and right of the slot
    add(bx((-52, 24, 128), (34, 5, 164), PARK, r=1)); add(bx((-66, 34, 48), (8, 26, 6), PARK, r=1)); add(bx((-66, 34, 208), (8, 26, 6), PARK, r=1)); add(bx((47, 30, 128), (20, 24, 150), PARK, r=2)); add(bx((0, 50, 128), (74, 9, 166), BLACK, r=.5))
    # rear sight: base, windage knob, leaf with its slide and peep
    add(bx((0, 84, 292), (46, 10, 62), PARK, r=1.4)); add(cy((22, 90, 300), (40, 90, 300), 13, WORN, n=26, bev=1.2)); [add(move(bx((31, 103, 300), (16, 2.2, 2.2), WORN, r=.3), rot=rx(k*24), about=mm(31, 90, 300))) for k in range(15 if hi else 0)]
    fr = bx((0, 112, 292), (34, 50, 4.4), PARK, 'leaf', 1.4, 2); fr = cut(fr, bx((0, 116, 292), (21, 34, 20), PARK, r=1)); add(fr); sl = bx((0, 104, 292), (32, 9, 7), WORN, 'leaf', .8); sl = cut(sl, cy((0, 104, 270), (0, 104, 310), 2.3, WORN, bev=0)); add(sl); add(cy((16, 104, 292), (22, 104, 292), 4.2, WORN, 'leaf', 12))
    # front sight: blade between ears
    add(bx((0, 76, -34), (26, 12, 24), PARK, r=1.4)); add(pz([(-42, 80), (-26, 80), (-32, 103.5), (-36, 103.5)], 2.4, 0, PARK, bev=.3)); [add(pz([(-46, 80), (-22, 80), (-24, 106), (-44, 106)], 2.6, s*11, PARK, bev=1.0)) for s in (-1, 1)]
    # bolt handle on the right, and its slide
    add(bx((42.5, 4, 214), (7, 22, 250), PARK, r=1.2)); add(bx((48, 4, 176), (10, 30, 40), WORN, 'rack', 2)); add(cy((52, 4, 176), (104, 4, 176), 8.4, WORN, 'rack', 18, 1.6)); add(cy((92, 4, 176), (108, 4, 176), 11.6, GRIP, 'rack', 20, 3))
    # back plate, buffer tube, spade grips, butterfly
    add(bx((0, -8, 410), (72, 124, 20), PARK, r=2.4, seg=2)); add(lathe([(.418, .0230), (.462, .0230), (.468, .0205), (.470, .0140), (.470, 1e-9)], S, mid=PARK, at=mm(0, 2, 0))); [add(bx((0, 2+22.4*math.cos(a), 440), (3, 3, 40), PARK, r=.4)) for a in (0,)]
    for s in (-1, 1):
        for y in (57, -61): add(sweep([mm(s*30, y*.86, 412), mm(s*44, y*.96, 436), mm(s*55, y, 462), mm(s*58, y, 500), mm(s*58, y*.985, 512)], [mm(-7, -5), mm(7, -5), mm(7, 5), mm(-7, 5)], PARK, up=(0, 1, 0)))
        g = [(-.056, .0100), (-.0545, .0150), (-.050, .0168), (-.034, .0162), (-.016, .0172), (.004, .0178), (.024, .0172), (.040, .0162), (.048, .0166), (.0525, .0150), (.054, .0100)]; add(lathe([(g[0][0], 1e-9)]+g+[(g[-1][0], 1e-9)], S, 'y', mid=GRIP, at=mm(s*58, -2, 500)))
        for y in (57, -61): add(cy((s*58, y-7, 500), (s*58, y+7, 500), 10.5, PARK, n=20, bev=1.4))
    bt = prism([mm(*p) for p in [(-31, 18), (-24, 25), (-7, 22), (7, 22), (24, 25), (31, 18), (31, 2), (25, -4), (8, 3), (-8, 3), (-25, -4), (-31, 2)]], .0055, 'z', WORN, 'trig', at=.482, bev=.0014, seg=2); add(bt); add(bx((0, 13, 476), (13, 16, 18), PARK, 'trig', 1.6)); add(cy((-9, 20, 476), (9, 20, 476), 3, WORN, 'trig', 12))
    add(pz([(462, -28), (484, -28), (488, -34), (484, -40), (462, -40)], 20, 0, WORN, bev=1.4)); add(cy((0, -16, 418), (0, -16, 452), 7, WORN, n=16))
    # barrel support with its rows of holes, barrel, carrying handle, flash hider
    js = lathe([(-.270, .0300), (-.270, .0350), (-.262, .0372), (-.040, .0372), (-.032, .0395), (-.020, .0395), (-.020, .0300), (-.270, .0300)], S if not hi else 48, mid=PARK)
    if hi:
        T = []
        for i in range(6):
            for k in range(6): a = math.radians(60*k + (30 if i & 1 else 0)); z = -62-i*34.5; d = np.array([math.sin(a), math.cos(a)]); T.append(cy((d[0]*22, d[1]*22, z), (d[0]*50, d[1]*50, z), 9.6, PARK, n=18, bev=0))
        t = T[0]; only(t); [q.select_set(True) for q in T]; bpy.context.view_layer.objects.active = t; bpy.ops.object.join(); js = cut(js, bpy.context.active_object)
    add(js); add(lathe([(-.030, .0262), (-.300, .0262), (-.306, .0290), (-.330, .0290), (-.336, .0258), (-.700, .0232), (-1.040, .0208), (-1.052, .0208), (-1.056, .0240), (-1.066, .0240), (-1.070, .0212)], S, mid=BLUE, close=False))
    fh = lathe([(-1.066, .0205), (-1.078, .0228), (-1.150, .0232), (-1.153, .0222), (-1.153, .0165), (-1.140, .0150), (-1.080, .0140), (-1.080, 1e-9)], S, mid=BLUE); fh = cut(fh, *[move(bx((0, 20, -1122), (7.5, 24, 78), BLUE, r=3, seg=3), rot=rz(k*90+45)) for k in range(4)]) if hi else fh; add(fh)
    add(cy((0, 24, -322), (0, 36, -322), 9, WORN, n=16)); add(sweep([mm(0, 38, -322), mm(26, 46, -324), mm(52, 52, -330), mm(66, 54, -346), mm(70, 54, -380), mm(70, 54, -450)], [mm(-4.5, -4.5), mm(4.5, -4.5), mm(4.5, 4.5), mm(-4.5, 4.5)], WORN, up=(0, 1, 0))); add(cy((70, 54, -374), (70, 54, -462), 10.5, GRIP, n=18, bev=2.4))
    # the can on its bracket, lid back
    add(bx((-160, -92, 132), (150, 176, 292), OLIVE, 'can', 5, 2)); add(bx((-160, -168, 132), (142, 8, 284), OLIVE, 'can', 3)); add(bx((-160, -6, 132), (154, 7, 296), OLIVE, 'can', 1.6)); cn = L[-3]; hole = bx((-160, 10, 132), (138, 150, 278), OLIVE, r=0); L[-3] = cut(cn, hole); L[-1] = cut(L[-1], bx((-160, 0, 132), (138, 40, 278), OLIVE, r=0))
    add(move(bx((-242, 62, 132), (7, 140, 292), OLIVE, 'can', 2), rot=rz(16), about=mm(-238, -6, 132))); [add(bx((-160, -92, 132+s*147), (112, 120, 3), OLIVE, 'can', 1.4)) for s in (-1, 1)]; add(bx((-236, -88, 132), (3.4, 130, 236), OLIVE, 'can', 1.4)); add(bx((-62, -72, 132), (50, 16, 190), PARK, 'can', 2)); add(bx((-160, -186, 132), (120, 12, 220), PARK, 'can', 2))
    # one round in its link, on its own: they are laid along the belt in the game
    r = [(-.0700, 1e-9), (-.0690, .0012), (-.0600, .0040), (-.0480, .0060), (-.0360, .0065), (-.0330, .0065)]; add(lathe(r, 14, mid=COPPER, part='rnd')); add(lathe([(-.0340, .0070), (-.0230, .0072), (-.0110, .0098), (.0560, .0102), (.0580, .0088), (.0600, .0088), (.0612, .0101), (.0650, .0101), (.0655, .0090), (.0650, 1e-9)], 16, mid=BRASS, part='rnd'))
    for z in (-.004, .034): add(lathe([(z-.0085, .0113), (z-.0085, .0121), (z+.0085, .0121), (z+.0085, .0113)], 16, mid=LINK, part='rnd', arc=(-150, 150)))
    add(bx((-12.4, 0, 15), (3, 9, 40), LINK, 'rnd', .8)); return L

def post():
    """what it stands on: a welded post with three feet, a swivel head, and a cradle; origin at the trunnion as well"""
    L = []; add = L.append; H = 1.17
    add(lathe([(-H+.012, .056), (-H+.030, .052), (-.32, .044), (-.31, .060), (-.29, .060), (-.285, .046), (-.215, .046), (-.21, .062), (-.18, .062), (-.176, .030)], 28, 'y', mid=PARK, part='foot'))
    for k in range(3):
        a = math.radians(120*k+60); d = np.array([math.sin(a), 0, math.cos(a)]); add(sweep([d*.03+[0, -H+.34, 0], d*.22+[0, -H+.15, 0], d*.52+[0, -H+.030, 0]], [(-.022, -.014), (.022, -.014), (.022, .014), (-.022, .014)], PARK, 'foot')); add(move(box((0, -H+.012, 0), (.17, .016, .20), .003, 1, PARK, 'foot'), tuple(d*.55), ry(math.degrees(a)))); add(sweep([d*.05+[0, -H+.05, 0], d*.45+[0, -H+.035, 0]], [(-.010, -.010), (.010, -.010), (.010, .010), (-.010, .010)], PARK, 'foot'))
    for s in (-1, 1): add(box((s*.056, -.100, .030), (.012, .150, .070), .004, 2, PARK, 'yoke')); add(cyl((s*.048, -.066, .030), (s*.074, -.066, .030), .020, 22, WORN, 'yoke', bev=.002))
    add(box((0, -.172, .030), (.124, .016, .084), .003, 2, PARK, 'yoke')); add(cyl((.062, -.150, .030), (.150, -.150, .060), .007, 14, WORN, 'yoke', bev=.001)); add(cyl((.142, -.147, .058), (.176, -.158, .070), .013, 16, GRIP, 'yoke', bev=.003)); return L

def clacker():
    """held in the left hand: lever under the fingers, wire out of the front (-Z)"""
    L = []; add = L.append
    b = prism([(-.050, -.012), (.038, -.012), (.047, -.006), (.048, .006), (.036, .015), (-.030, .017), (-.050, .011)], .034, 'x', OLIVE, bev=.0045, seg=3); add(b); add(box((0, .004, -.052), (.026, .018, .012), .003, 2, OLIVE)); add(lathe([(-.074, .0045), (-.070, .0068), (-.058, .0072), (-.056, .0055)], 18, mid=RUBBER, at=(0, .003, 0)))
    add(prism([(-.040, -.020), (-.034, -.0165), (.030, -.0245), (.045, -.0325), (.047, -.0370), (.043, -.0385), (.026, -.0310), (-.036, -.0235)], .026, 'x', OLIVE, 'lev', bev=.0016, seg=2)); add(cyl((-.0165, -.0185, -.036), (.0165, -.0185, -.036), .0040, 14, WORN, 'lev', bev=.0006)); [add(box((0, -.0275-.0012*k, -.012+k*.010), (.022, .0024, .0030), .0008, 1, OLIVE, 'lev')) for k in range(5)]
    add(sweep([(.0, .0245, .034), (.013, .0215, .036), (.0175, .004, .038), (.0165, -.020, .036), (0, -.0260, .034), (-.0165, -.020, .036), (-.0175, .004, .038), (-.013, .0215, .036), (-.001, .0245, .034)], [(-.0011, -.0011), (.0011, -.0011), (.0011, .0011), (-.0011, .0011)], WORN, up=(0, 0, 1)))                                                                   # the wire bail that keeps it safe
    w = [np.array([0, .003, -.072]) + np.array([-.02*math.sin(t*2.2), -.16*t*t-.01*t, -.05*math.sin(t*1.9)]) for t in np.linspace(0, 1.7, 26)]
    for s in (-1, 1): add(sweep([p+[s*.0016, 0, 0] for p in w], [(.0016*math.cos(a), .0016*math.sin(a)) for a in np.linspace(0, 2*math.pi, 7)[:-1]], RUBBER, 'wire', up=(1, 0, 0)))
    return L

def quad(hi=True):
    """a seven-inch racing quad with a charge strapped under it; nose -Z"""
    L = []; add = L.append; add(prism([(-.028, -.085), (.028, -.085), (.032, -.040), (.032, .040), (.028, .085), (-.028, .085), (-.032, .040), (-.032, -.040)], .004, 'y', CARBON, at=0, bev=.0008)); add(prism([(-.024, -.095), (.024, -.095), (.026, .080), (-.026, .080)], .003, 'y', CARBON, at=.030, bev=.0006))
    for x in (-1, 1):
        for z in (-1, 1):
            add(cyl((x*.021, .002, z*.062), (x*.021, .030, z*.062), .0028, 8, RED)); a = np.array([x*.022, 0, z*.045]); b = np.array([x*.125, 0, z*.118]); add(sweep([a, b], [(-.0085, -.0028), (.0085, -.0028), (.0085, .0028), (-.0085, .0028)], CARBON)); add(cyl((b[0], .002, b[2]), (b[0], .009, b[2]), .0150, 20, BLACK, bev=.001)); add(cyl((b[0], .009, b[2]), (b[0], .022, b[2]), .0142, 24, WORN, bev=.002)); add(cyl((b[0], .022, b[2]), (b[0], .031, b[2]), .0035, 10, BRASS)); add(box(tuple((a+b)/2+[0, .0045, 0]), (.012, .004, .022), .001, 1, BLACK, rot=ry(math.degrees(math.atan2(b[0]-a[0], b[2]-a[2])))))
            for k in (0, 1): p = sweep([(t*math.cos(.4+k*math.pi)+b[0], .028+.002*math.sin(3*t/.09), t*math.sin(.4+k*math.pi)+b[2]) for t in np.linspace(.004, .088, 6)], [(-.007, -.0006), (.007, .0006), (.007, .0012), (-.007, 0)], BLACK, 'prop', up=(0, 1, 0), scale=[.7, 1.3, 1.5, 1.35, 1.1, .5]); add(p)
    add(box((0, .016, -.002), (.030, .018, .040), .002, 1, BLACK)); add(box((0, .052, .012), (.040, .038, .110), .006, 2, BLACK)); add(box((0, .052, .012), (.0425, .0405, .020), .003, 1, YEL)); add(box((0, .052, -.028), (.0425, .0405, .008), .003, 1, RED))
    add(box((0, .016, -.088), (.026, .024, .020), .004, 2, BLACK, rot=rx(24))); add(cyl((0, .020, -.096), (0, .028, -.112), .0085, 18, BLACK, bev=.001)); add(cyl((.012, .034, .076), (.026, .108, .100), .0018, 8, BLACK)); add(cyl((.026, .108, .100), (.030, .126, .106), .0065, 12, RED, bev=.002))
    add(lathe([(-.150, 1e-9), (-.148, .006), (-.120, .020), (-.092, .033), (-.030, .034), (.020, .026), (.060, .014), (.110, .013), (.114, 1e-9)], 22, mid=OLIVE, at=(0, -.040, 0))); add(cyl((0, -.040, -.166), (0, -.040, -.146), .0045, 12, BRASS))
    for z in (-.060, .010): add(lathe([(z-.006, .0348), (z-.006, .0362), (z+.006, .0362), (z+.006, .0348)], 22, mid=TAPE, at=(0, -.040, 0)))
    add(box((0, -.012, -.025), (.030, .022, .085), .004, 1, TAPE)); return L

def stencil():
    W, H = 1400, 700; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
    for y, s, t in ((120, 118, '100 CARTRIDGES'), (260, 118, 'CAL .50 LINKED'), (400, 84, '4 BALL M33  -  1 TRCR M17'), (530, 74, 'MAYFLOWER ARSENAL'), (630, 60, 'DENNIS MA  LOT 6-14-27')): d.text((W/2, y), t, font=f(s), fill=255, anchor='mm')
    return np.asarray(im).astype(np.float32)/255

def paint(B, S, tpm, kind):
    P, mid = B['P'], B['mid']; m = mid > 0; is_ = lambda *i: np.isin(mid, i); ao = np.where(m, B['ao'], 1); edge = np.clip(B['pt']*9, 0, 1)*ss(.35, .75, ao); x, y, z = P[..., 0], P[..., 1], P[..., 2]; k = {'fifty': 1.0, 'clacker': 2.2, 'quad': 1.6}[kind]; f1, f2, f3 = fbm(P, 16*k, 4), fbm(P, 70*k, 3, 2), fbm(P, 380*k, 2, 4)
    C = {PARK: '#35373a', BLUE: '#222427', WORN: '#4a4c4e', GRIP: '#3a2415', OLIVE: '#4a5030', BRASS: '#b08440', COPPER: '#a5643c', LINK: '#3a3b3c', RUBBER: '#141516', CARBON: '#1a1b1d', YEL: '#c9a227', RED: '#a8261c', BLACK: '#141518', TAPE: '#2b2d30'}; Rg = {PARK: .60, BLUE: .42, WORN: .42, GRIP: .46, OLIVE: .55, BRASS: .28, COPPER: .30, LINK: .5, RUBBER: .8, CARBON: .34, YEL: .5, RED: .42, BLACK: .5, TAPE: .62}
    a = np.zeros((S, S, 3), np.float32); r = np.full((S, S), .8, np.float32); h = np.zeros((S, S), np.float32)
    for i, c in C.items(): t = mid == i; a[t] = hexc(c)**2.2; r[t] = Rg[i]
    a *= (1+(f1-.5)*.34+(f2-.5)*.16)[..., None]; r += (f2-.5)*.18+(f1-.5)*.10; h += (f3-.5)*.00005*is_(PARK, OLIVE, LINK)
    steel = is_(PARK, BLUE, WORN, LINK); wear = ss(.42, 1.1, edge+(f2-.5)*1.0); s = steel*wear*.72; a = a*(1-s[..., None])+np.array([.20, .195, .185], np.float32)*s[..., None]; r -= s*.14
    s = is_(OLIVE)*ss(.55, 1.2, edge+(f2-.5)*1.3)*.75; a = a*(1-s[..., None])+np.array([.13, .125, .115], np.float32)*s[..., None]
    if kind == 'fifty':
        t = is_(GRIP); w = fbm(P*np.array([1, .12, 1]), 420, 3, 1); a *= (1+t*(w-.5)*.8)[..., None]; h += t*(w-.5)*.00010; hot = is_(BLUE)*ss(-.30, -.42, z)*ss(-.95, -.55, z); a = a*(1-(hot*.35)[..., None])+np.array([.060, .040, .034], np.float32)*(hot*.35*(.6+.8*f1))[..., None]                                     # straw and plum from heat
        E = stencil(); H, W = E.shape; u, v = ((z-.012)/.240*W).astype(np.float32), ((.0-.030-y)/.120*H).astype(np.float32); t = cv2.remap(E, u, v, cv2.INTER_AREA)*is_(OLIVE)*(B['N'][..., 0] < -.8)*(z > .012)*(z < .252)*(y < -.030)*(y > -.150); t = t*ss(.25, .5, f2+.18); a = a*(1-t[..., None])+(hexc('#c8a33a')**2.2)*t[..., None]
        tip = is_(COPPER)*(z < -.052); a = a*(1-(tip*.0)[..., None])
    if kind == 'quad': w = ((x*900).astype(int)+(z*900).astype(int)) & 1; a *= (1+is_(CARBON)*(w-.5)*.5)[..., None]
    dirt = np.clip((1-ao)*1.5, 0, 1)*ss(.36, .64, f1*.5+f2*.5)*.60; a = a*(1-dirt[..., None])+(hexc('#97835f')**2.2)*dirt[..., None]*.75; r = r*(1-dirt)+.95*dirt; a *= (.45+.55*ao)[..., None]; return a.clip(0, 1)**(1/2.2), height2n(h, m, tpm), r.clip(.10, 1), m

if __name__ == '__main__':
    OG, OT = sys.argv[1:3]; want = sys.argv[3:] or ['fifty', 'clacker', 'quad']
    for nm, fn, S, bst, dist, ed in (('fifty', lambda: fifty()+post(), 1536, {GRIP: 1.5, WORN: 1.15}, .05, .0014), ('clacker', clacker, 512, None, .02, .0008), ('quad', quad, 512, None, .03, .0008)):
        if nm not in want: continue
        reset(); O = fn(); base = {}
        o, names = assemble(O, 35, 62, bst)
        if nm == 'fifty':                                               # the post and the rounds get less paper than what is in front of the eyes
            me = o.data; q = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', q); kk = np.ones(len(q)); kk[np.isin(q, [names.index(n) for n in ('foot', 'yoke')])] = .34; setuv(o, getuv(o)*np.repeat(kk, 3)[:, None])
        pack(o, .003); A = arrays(o); tpm = density(A, S*2); B = raster(A, S*2); bk = bake(o, S, ('ao', 'pt'), 48, dist, ed)
        for k, v in bk.items(): B[k] = cv2.resize(v, (S*2, S*2), interpolation=cv2.INTER_LINEAR)
        a, n, r, m = paint(B, S*2, tpm, nm); save(nm, OT, a, n, r, None, m, size=S); print(nm, 'tris', len(A['part']), glb(f'{OG}/{nm}.glb', A, names, nm), 'px/mm %.2f' % (tpm/2000), 'atlas %.2f' % m.mean()); preview_mat(o, nm, OT)
        if nm == 'fifty': shoot('/tmp/fifty.jpg', [((0, 0, .15), 40, 24, 1.1), ((0, .02, .3), -40, 26, .95), ((0, 0, -.3), -70, 12, 2.0), ((0, -.4, .1), 130, 10, 2.6)], (960, 640), 24)
        elif nm == 'clacker': shoot('/tmp/clacker.jpg', [((0, -.01, 0), -60, 20, .28), ((0, -.01, 0), 60, -20, .28)], (700, 520), 24)
        else: shoot('/tmp/quad.jpg', [((0, 0, 0), 150, 24, .62), ((0, 0, 0), -120, -14, .62)], (700, 520), 24)
