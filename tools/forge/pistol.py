"""The sidearm (an M18-pattern service pistol) and a fragmentation grenade.
usage: pistol.py <glb dir> <tex dir>      pistol origin: on the bore line above the trigger; muzzle -Z"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
from PIL import Image, ImageDraw, ImageFont
POLY, SLIDE, STEEL, BRIGHT, BLACK, DOT, WHITE, BRASS, OLIVE, YEL = range(1, 11); F0 = 92.0                       # mm from the back of the slide to the origin
q = lambda f, y: (-(f-F0)/1000, y/1000)                                # side-view point: f forward from the slide's back face, y up from the bore, in mm
def side(pts, w, mid, part='main', bev=.8, seg=2, x=0): return prism([q(*p) for p in pts], w/1000, 'x', mid, part, at=x/1000, bev=bev/1000, seg=seg)
def bx(f, y, x, lf, ly, lx, mid, part='main', r=.4, seg=1, rot=None): z, yy = q(f, y); return box((x/1000, yy, z), (lx/1000, ly/1000, lf/1000), r/1000, seg, mid, part, rot)
def rod(f, y, x0, x1, r, mid, part='main', n=20, bev=.4): z, yy = q(f, y); return cyl((x0/1000, yy, z), (x1/1000, yy, z), r/1000, n, mid, part, bev=bev/1000, bs=1)
def loft(secs, mid, part='main', n=28):
    """superellipse sections: (centre f, centre y, half depth, half width, tilt deg, squareness)"""
    V, F = [], []
    for f, y, a, b, t, e in secs:
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        for k in range(n):
            u = 2*math.pi*k/n; cu, su = math.cos(u), math.sin(u); d = a*np.sign(cu)*abs(cu)**(2/e); w = b*np.sign(su)*abs(su)**(2/e); z, yy = q(f+d*c, y+d*s); V.append((w/1000, yy, z))
    m = len(secs)
    for i in range(m-1):
        for k in range(n): F.append((i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k))
    F += [tuple(range(n))[::-1], tuple(range((m-1)*n, m*n))]; o = obj(V, F, mid, part); fixn(o); return o

def pistol():
    L = []; add = L.append
    # slide: faceted top, serrations front and back, ejection port
    sec = [(-12.7, -12.6), (-12.9, -11.8), (-12.9, 4.6), (-7.2, 11.2), (7.2, 11.2), (12.9, 4.6), (12.9, -11.8), (12.7, -12.6)]; z0, z1 = q(0, 0)[0], q(181, 0)[0]
    sl = prism([(a/1000, b/1000) for a, b in sec], abs(z1-z0), 'z', SLIDE, 'slide', at=(z0+z1)/2, bev=.0007, seg=2); T = []
    for f0, n in ((7, 8), (143, 7)):
        for i in range(n):
            for s in (-1, 1): T.append(bx(f0+i*3.7, -3, s*13.2, 1.7, 26, 1.7, SLIDE, r=0, rot=rx(-14)))
    nose = side([(172, 13), (184, 13), (184, -.5)], 40, SLIDE, bev=0); T.append(nose); T.append(bx(111, 8.6, 6.2, 34, 15.5, 19, SLIDE, r=1.2, seg=2)); bore = cyl((0, 0, z1-.01), (0, 0, z1+.03), .0078, 28); T.append(bore); gd = cyl((0, -.0092, z1-.01), (0, -.0092, z1+.02), .0036, 20); T.append(gd); T.append(bx(90, -13.5, 0, 150, 6, 17, SLIDE, r=0))
    add(cut(sl, *T)); add(bx(.2, -1, 0, 1.4, 19, 19, BLACK, 'slide', .5)); add(rod(0, 0, -1, 1, 0.5, BLACK, 'slide')) if False else None
    add(bx(132.5, 2.2, 12.6, 15, 4.2, 1.6, STEEL, 'slide', .4))                                                  # extractor
    # sights
    z, y = q(171, 13.6); add(prism([q(164.5, 11), q(176, 11), q(176, 14.4), q(172, 16.6), q(166.5, 16.6)], .0036, 'x', BLACK, 'slide', bev=.0003, seg=1)); zf = q(166.4, 0)[0]; add(cyl((0, .0146, zf-.0004), (0, .0146, zf+.0004), .00125, 14, DOT, 'slide')); add(ring((0, .0146, zf+.0002), .0015, .00022, seg=16, k=5, mid=WHITE, part='slide'))
    rs = prism([q(8, 11), q(22, 11), q(20, 14.6), q(14.5, 17.2), q(8.6, 17.2)], .0205, 'x', BLACK, 'slide', bev=.0005, seg=1); rs = cut(rs, bx(12, 16.2, 0, 40, 3.2, 3.9, BLACK, r=0)); add(rs); zr = q(8.4, 0)[0]
    for s in (-1, 1): add(cyl((s*.0056, .0146, zr-.0004), (s*.0056, .0146, zr+.0005), .00115, 12, DOT, 'slide'))
    # barrel in the port and at the muzzle
    zc, zb = q(182.2, 0)[0], q(84, 0)[0]; add(lathe([(zb, .0070), (zc+.0006, .0070), (zc, .0064), (zc, .0050), (zc+.0006, .0046), (zc+.024, .0045), (zc+.024, 1e-9)], 28, mid=BRIGHT, part='barrel')); add(bx(111, 1.6, 0, 33, 16.6, 17.4, BRIGHT, 'barrel', 1.0, 2)); z = q(180.6, 0)[0]; add(cyl((0, -.0092, z), (0, -.0092, z+.06), .0033, 16, STEEL, 'barrel'))
    # frame: dust cover with rail, trigger guard, grip
    fr = side([(-5, -13.0), (174, -13.0), (174, -24.5), (171, -27.5), (119, -27.5), (116, -30), (60, -33), (30, -40), (6, -33), (-3, -23), (-9, -18.5), (-10.5, -15)], 23.6, POLY, bev=2.2, seg=3); fr = cut(fr, *[bx(128+i*11.5, -27.2, 0, 5.2, 5.0, 40, POLY, r=0) for i in range(4)], bx(146, -21, 12.6, 70, 2.2, 3, POLY, r=0), bx(146, -21, -12.6, 70, 2.2, 3, POLY, r=0)); add(fr)
    out = [(56, -30), (114, -28), (121, -32), (122.5, -40), (121, -50), (117, -54.5), (108, -56), (86, -56), (74, -58), (64, -60)]; inn = [(70, -52), (84, -50.4), (107, -50.2), (112.5, -48.5), (115, -44), (114.6, -36), (110, -32.4), (80, -31), (72, -33), (68, -44)]; g = side(round2d(out, 7, 5), 13.5, POLY, bev=0); g = cut(g, side(round2d(inn, 8, 6), 40, POLY, bev=0)); add(bevel(g, .0016, 2, 35))
    add(loft([(41, -29, 30, 11.6, 0, 3.4), (39.5, -38, 28.5, 13.2, 8, 3.2), (38, -50, 26.8, 14.8, 14, 3.0), (35, -64, 26.4, 15.6, 17, 2.9), (31, -80, 26.2, 15.9, 18, 2.9), (26.4, -96, 25.6, 15.7, 18, 2.9), (22, -110, 25.2, 15.4, 18, 3.1), (19.2, -119, 25.8, 15.8, 18, 3.3), (18.2, -122.4, 26.6, 16.6, 18, 3.4)], POLY, n=36))
    add(side([(4, -17), (-9, -16.6), (-12.5, -18.4), (-10, -22), (2, -31), (14, -36)], 17.5, POLY, bev=3.6, seg=4))
    # controls
    tr = side([(83.5, -29), (90, -29), (90.5, -34), (91.6, -39), (94.2, -44.2), (97.2, -47.6), (95.6, -48.9), (91.6, -46.6), (87.6, -41.5), (85.2, -35.5)], 6.6, BLACK, 'trig', 1.0, 2); add(tr); add(side([(86.6, -36), (89.8, -35), (91.2, -40), (94.6, -46), (93.2, -46.6), (89.2, -42)], 2.2, STEEL, 'trig', .4, 1)) 
    for s in (-1, 1):
        add(side([(26, -13.6), (62, -13.6), (62, -16.4), (52, -17.6), (44, -18.2), (30, -17.4)], 2.6, BLACK, 'catch', .6, 1, x=s*12.6)); [add(bx(33+i*2.6, -15.8, s*14.0, 1.1, 2.6, .8, BLACK, 'catch', .2)) for i in range(5)]
        add(side([(4, -18.4), (22, -18.2), (23, -21), (14, -23.6), (3, -22.4)], 3.4, BLACK, 'safety', .8, 2, x=s*12.9)); add(rod(20, -21, s*11.4, s*13.8, 2.6, BLACK, 'safety'))
    add(side([(98, -15.8), (109, -15.8), (110.5, -18.4), (109, -21.6), (99, -21.2), (96.6, -18.6)], 2.6, BLACK, bev=.7, x=-12.6)); add(rod(104, -18.6, 11.4, 12.9, 3.2, BLACK)); add(rod(65.0, -57, -14.4, 13.2, 3.6, BLACK)); add(rod(70, -24.5, -12.4, 12.4, 1.6, STEEL)); add(rod(35, -26, -12.4, 12.4, 1.6, STEEL))
    # magazine
    add(loft([(24, -104, 19.5, 10.2, 18, 4), (19.6, -121, 19.5, 10.2, 18, 4)], STEEL, 'mag', 24)); add(loft([(17.6, -122.6, 24.8, 14.2, 18, 3.6), (16.8, -125.0, 26.6, 15.4, 18, 3.6), (15.6, -128.6, 26.8, 15.5, 18, 3.6), (15.0, -130.6, 25.4, 14.2, 18, 3.6)], BLACK, 'mag', 30)); d = np.array([math.sin(math.radians(18)), math.cos(math.radians(18))])
    add(loft([(24+d[0]*i*12, -104+d[1]*i*12, 18.6-.35*i, 9.8, 18, 4) for i in range(8)], STEEL, 'mag', 24)); c = np.array([24, -104]) + d*86; z, y = q(*(c+np.array([3, 1.5]))); f = Vector((0, .02, -1)).normalized(); a = Vector((0, y, z+.014)); add(cyl(a, a + f*.019, .0048, 16, BRASS, 'mag')); add(cyl(a + f*.019, a + f*.029, .0045, 16, BRASS, 'mag', r2=.0018)); return L

def grenade():
    L = []; add = L.append; b = [(-.0310, 1e-9), (-.0308, .0060), (-.0290, .0135), (-.0235, .0218), (-.0150, .0280), (-.0040, .0313), (-.0012, .0317), (-.0006, .0323), (.0006, .0323), (.0012, .0317), (.0060, .0311), (.0160, .0272), (.0240, .0205), (.0290, .0135), (.0310, .0112), (.0345, .0112), (.0350, .0096)]
    from scipy.interpolate import PchipInterpolator; B0 = np.array(b); t = np.r_[0, np.cumsum(np.hypot(*np.diff(B0, axis=0).T))]; tt = np.unique(np.r_[t, np.interp(np.linspace(0, 1, 34), np.linspace(0, 1, len(t)), t)]); b = [(float(PchipInterpolator(t, B0[:, 0])(k)), max(1e-9, float(PchipInterpolator(t, B0[:, 1])(k)))) for k in tt]; add(lathe(b, 48, 'y', OLIVE)); add(lathe([(.0340, .0098), (.0372, .0098), (.0380, .0090), (.0440, .0086), (.0452, .0074), (.0452, 1e-9)], 26, 'y', STEEL)); add(box((0, .0470, -.0015), (.0118, .0090, .0190), .0014, 2, STEEL)); add(cyl((-.0072, .0476, .0062), (.0072, .0476, .0062), .0018, 12, STEEL))
    pts = [(0, .0516, .0075), (0, .0528, .0020), (0, .0526, -.0060), (0, .0500, -.0130), (0, .0440, -.0190), (0, .0340, -.0255), (0, .0220, -.0318), (0, .0090, -.0350), (0, -.0050, -.0348), (0, -.0170, -.0318), (0, -.0230, -.0296)]; P = [np.array(p) for p in pts]; path = []
    for i in range(len(P)-1): path += [P[i]*(1-t) + P[i+1]*t for t in (0, .5)]
    path.append(P[-1]); add(sweep(path, [(-.0062, 0), (-.0060, .0011), (-.0045, .0004), (.0045, .0004), (.0060, .0011), (.0062, 0), (.0045, -.0007), (-.0045, -.0007)], OLIVE, 'lever', up=(1, 0, 0) if False else [np.cross((1, 0, 0), (path[min(i+1, len(path)-1)]-path[max(i-1, 0)])) for i in range(len(path))]))
    add(cyl((-.0130, .0430, -.0035), (.0110, .0430, -.0035), .0010, 8, BRIGHT, 'pin')); add(ring((.0235, .0400, -.0035), .0125, .0011, (.25, .1, 1), 28, 6, BRIGHT, 'pin')); return L

def engrave():
    W, H = 1900, 260; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
    d.text((520, 92), 'U.S.   9mm   M18', font=f(48), fill=255, anchor='lm'); d.text((1010, 78), 'MAYFLOWER ARSENAL', font=f(24), fill=230, anchor='lm'); d.text((1010, 110), 'DENNIS, MASS.', font=f(22), fill=230, anchor='lm'); return np.asarray(im).astype(np.float32)/255

def paint(B, S, tpm, kind):
    P, mid = B['P'], B['mid']; m = mid > 0; is_ = lambda *i: np.isin(mid, i); ao = np.where(m, B['ao'], 1); edge = np.clip(B['pt']*9, 0, 1)*ss(.35, .75, ao); x, y, z = P[..., 0], P[..., 1], P[..., 2]; k = 2.2 if kind == 'pistol' else 1.6
    f1, f2, f3 = fbm(P, 22*k, 4), fbm(P, 90*k, 3, 2), fbm(P, 420*k, 2, 4)
    C = {POLY: '#4b4437', SLIDE: '#453f34', STEEL: '#25272a', BRIGHT: '#6f7274', BLACK: '#17181a', DOT: '#9ad24a', WHITE: '#dcdcd4', BRASS: '#a8793a', OLIVE: '#414829', YEL: '#c9a227'}; Rg = {POLY: .66, SLIDE: .46, STEEL: .40, BRIGHT: .30, BLACK: .50, DOT: .3, WHITE: .5, BRASS: .30, OLIVE: .52, YEL: .5}; Mt = {SLIDE: .18, STEEL: .6, BRIGHT: .85, BRASS: .9}
    a = np.zeros((S, S, 3), np.float32); r = np.full((S, S), .8, np.float32); h = np.zeros((S, S), np.float32)
    for i, c in C.items(): t = mid == i; a[t] = hexc(c)**2.2; r[t] = Rg[i]
    a *= (1+(f1-.5)*.22+(f2-.5)*.10)[..., None]; r += (f2-.5)*.14; h += (f3-.5)*.000025
    if kind == 'pistol':
        yy = y*1000; ff = F0 - z*1000; grip = is_(POLY)*ss(-46, -50, yy)*ss(-119, -116, yy)*(1-ss(66, 70, ff + (yy+50)*-.33)*ss(-62, -50, yy)); st = noise(P, 1150, 1); st = ss(.50, .72, st); h += grip*(st*.00034); a *= (1-grip*.18*(1-st))[..., None]; r += grip*.10
        E = engrave(); H, W = E.shape; u, v = ((181-ff)/190*W).astype(np.float32), ((6-yy)/26*H).astype(np.float32); t = cv2.remap(E, u, v, cv2.INTER_AREA)*is_(SLIDE)*(x < -.0118); h -= t*.00022; a = a*(1-(t*.55)[..., None]) + .32*(t*.55)[..., None]
        for y0, y1, x0 in ((-104, -56, 13.6),): pass
        wear = ss(.45, 1.15, edge + (f2-.5)*.9); s = is_(SLIDE)*wear*.75; a = a*(1-s[..., None]) + np.array([.19, .185, .175], np.float32)*s[..., None]; r -= s*.12; s = is_(BLACK, STEEL)*wear*.35; a = a*(1-s[..., None]) + .13*s[..., None]
    else:
        ang = np.arctan2(x, z); t = is_(OLIVE)*(np.abs(y-.0195) < .0016)*(np.hypot(x, z) > .02); a = a*(1-t[..., None]) + (hexc(C[YEL])**2.2)*t[..., None]; wear = ss(.6, 1.2, edge + (f2-.5)*1.4)*is_(OLIVE)*.6; a = a*(1-wear[..., None]) + np.array([.12, .12, .115], np.float32)*wear[..., None]; h += is_(OLIVE)*(f2-.5)*.00012
    dirt = np.clip((1-ao)*1.4, 0, 1)*ss(.40, .66, f1*.5+f2*.5)*.55; a = a*(1-dirt[..., None]) + (hexc('#8d7a5a')**2.2)*dirt[..., None]*.8; r = r*(1-dirt)+.95*dirt; a *= (.5+.5*ao)[..., None]; return a.clip(0, 1)**(1/2.2), height2n(h, m, tpm), r.clip(.08, 1), m

if __name__ == '__main__':
    OG, OT = sys.argv[1:3]
    for nm, fn, S, bst in (('pistol', pistol, 1024, {BRASS: .5}), ('frag', grenade, 512, None)):
        reset(); o, names = assemble(fn(), 35, 62, bst); pack(o, .0035); A = arrays(o); tpm = density(A, S*2); B = raster(A, S*2); bk = bake(o, S, ('ao', 'pt'), 64, .02 if nm == 'pistol' else .012, .0007)
        for k, v in bk.items(): B[k] = cv2.resize(v, (S*2, S*2), interpolation=cv2.INTER_LINEAR)
        a, n, r, m = paint(B, S*2, tpm, nm); save(nm, OT, a, n, r, None, m, size=S); print(nm, 'tris', len(A['part']), glb(f'{OG}/{nm}.glb', A, names, nm), 'px/mm %.2f' % (tpm/2000), 'atlas %.2f' % m.mean()); preview_mat(o, nm, OT)
        if nm == 'pistol': shoot('/tmp/pistol.jpg', [((0, -.045, 0), -90, 6, .36), ((0, -.045, 0), 60, 22, .36), ((0, -.02, 0), 10, 22, .28), ((0, -.03, 0), -140, 16, .32)], (960, 620), 24)
        else: shoot('/tmp/frag.jpg', [((0, .01, 0), -60, 15, .17), ((0, .01, 0), 70, 30, .17)], (700, 560), 24)
