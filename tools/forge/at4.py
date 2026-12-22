"""The AT4: a fibreglass tube with rubber ends, pop-up sights, a firing mechanism you work with the right hand, shoulder stop and sling.
usage: at4.py <out dir for glb> <out dir for textures> [size]     origin = middle of the tube, on the bore line; muzzle -Z"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
from PIL import Image, ImageDraw, ImageFont
FIBER, RUBBER, PLASTIC, STEEL, RED, WEB, CAP, ALU, MARK = range(1, 10); R = .0475

def around(o, phi, r, z):                                              # local x = round the tube, y = out of it, z = along
    move(o, rot=rz(-phi)); return move(o, (r*math.sin(math.radians(phi)), r*math.cos(math.radians(phi)), z))
def rbar(w, h, l, r, mid, part='main', seg=3): return box((0, h/2, 0), (w, h, l), r, seg, mid, part)

def build(hi=True):
    L = []; add = L.append; S = 72 if hi else 40
    # tube: single wrap, double wrap where it is held, band by each bumper
    add(lathe([(-.462, R), (-.445, R+.0032), (-.424, R+.0032), (-.4205, R), (-.105, R), (-.098, R+.0030), (.205, R+.0030), (.212, R), (.300, R), (.303, R+.0045), (.322, R+.0045), (.3255, R+.0012), (.350, R+.0025), (.385, .0555), (.420, .0625), (.450, .0665)], S, mid=FIBER))
    # front bumper, with its thin cover
    fr = [(-.512, .0445), (-.514, .0500), (-.5135, .0560), (-.5100, .0605), (-.5040, .0630), (-.4960, .0637), (-.4945, .0618), (-.4905, .0618), (-.4890, .0640), (-.4770, .0640), (-.4755, .0618), (-.4715, .0618), (-.4700, .0637), (-.4590, .0622), (-.4480, .0570), (-.4420, .0508)]
    add(lathe(fr, S, mid=RUBBER)); add(lathe([(-.5075, 1e-9), (-.5075, .0100), (-.5088, .0112), (-.5075, .0126), (-.5075, .0270), (-.5088, .0282), (-.5075, .0296), (-.5072, .0400), (-.5095, .0420), (-.5120, .0446)], S, mid=CAP))
    # rear bumper and blow-out cap in the flare
    rr = [(.4120, .0600), (.4180, .0680), (.4260, .0725), (.4300, .0738), (.4420, .0742), (.4435, .0720), (.4475, .0720), (.4490, .0744), (.4660, .0746), (.4675, .0724), (.4715, .0724), (.4730, .0746), (.4900, .0744), (.5000, .0732), (.5070, .0705), (.5105, .0668), (.5100, .0632), (.4980, .0612)]
    add(lathe(rr, S, mid=RUBBER)); add(lathe([(.4880, 1e-9), (.4880, .0090), (.4900, .0100), (.4880, .0112), (.4880, .0240), (.4902, .0252), (.4880, .0266), (.4882, .0400), (.4904, .0412), (.4884, .0426), (.4890, .0580), (.4985, .0615)], S, mid=CAP))
    for i in range(8 if hi else 0): add(move(box((0, .036, .4884), (.0026, .044, .0030), .001, 1, CAP), rot=rz(i*45)))
    # firing mechanism: long housing, front block, red button in its well, folded cocking lever, forward safety
    add(around(rbar(.024, .0195, .262, .0055, PLASTIC), 36, R-.001, .172)); add(around(rbar(.0125, .0025, .200, .001, STEEL, seg=1), 36, R+.0185, .165))
    blk = rbar(.0350, .0285, .0780, .0070, PLASTIC); w = cyl((0, .040, -.016), (0, .0235, -.016), .0112, 32); blk = cut(blk, w) if hi else blk; add(around(blk, 30, R-.001, .005))
    btn = cyl((0, .0215, -.016), (0, .0335, -.016), .0092, 28, RED, 'btn', bev=.0022, bs=3); add(around(btn, 30, R-.001, .005))
    add(around(rbar(.0310, .0040, .0300, .0015, STEEL), 30, R+.0245, .026));
    for a, b in ((-.0105, .016), (.0105, .016), (-.0105, .036), (.0105, .036)): add(around(cyl((a, .0275, b-.005), (a, .0302, b-.005), .0026, 12, STEEL, bev=.0006, bs=1), 30, R-.001, .005))
    lev = prism([(-.030, -.0035), (.020, -.0035), (.030, .0010), (.047, .0125), (.0485, .0165), (.0450, .0180), (.0270, .0065), (.0180, .0035), (-.030, .0035)], .0070, 'x', STEEL, 'cock', bev=.0014); add(around(move(lev, (.0225, .012, 0)), 36, R, .072)); add(around(cyl((.0165, .012, -.022), (.0285, .012, -.022), .0062, 18, STEEL, 'cock', bev=.0012), 36, R, .072))
    saf = prism([(-.030, 0), (.026, 0), (.031, .0045), (.027, .0095), (.012, .0100), (-.024, .0058), (-.030, .0040)], .0105, 'x', RED, 'safe', bev=.0018); add(around(saf, 6, R+.0025, -.012)); add(around(rbar(.0165, .0060, .0240, .0018, PLASTIC), 6, R-.001, .012))
    for z in (.095, .262): add(lathe([(z-.0045, R+.0030), (z-.0040, R+.0042), (z+.0040, R+.0042), (z+.0045, R+.0030)], S//2, mid=STEEL, arc=(-28, 118)))
    # sights: saddles on the tube, sliding covers, leaves that spring up. The line of sight is x=-.038, y=.098
    X = -.038
    for z, l, w, nm in ((-.292, .072, .0300, 'f'), (.036, .086, .0360, 'r')):
        b = prism([(X+w/2, .0370), (X+w/2, .0550), (X-w/2, .0550), (X-w/2, .0440), (X-w/2+.0150, .0200)], l, 'z', PLASTIC, at=z, bev=.0030, seg=3); t = cyl((0, 0, z-.1), (0, 0, z+.1), R-.0005, 64); add(cut(b, t)); add(box((X, .0565, z), (w-.004, .0045, l-.006), .0010, 1, PLASTIC))
        cv = box((X, .0600, z), (w+.0030, .0100, l*.62), .0036, 3, PLASTIC, nm+'cov'); add(cv)
        for k in range(5 if hi else 0): add(box((X, .0652, z - .012 + k*.006), (w*.62, .0016, .0024), .0007, 1, PLASTIC, nm+'cov'))
    # front leaf: open frame, centre post with a white dot, lead marks
    z = -.300; fl = box((X, .0850, z), (.0290, .0480, .0032), .0012, 2, STEEL, 'fs'); fl = cut(fl, box((X, .0880, z), (.0225, .0330, .02), .0025, 2)); add(fl); add(box((X, .0830, z), (.0022, .0300, .0024), .0004, 1, STEEL, 'fs')); add(cyl((X, .0980, z+.0004), (X, .0980, z+.0019), .0017, 14, MARK, 'fs'))
    for k in (-1, 1): add(box((X+k*.0068, .0905, z), (.0013, .0090, .0022), .0003, 1, STEEL, 'fs')); add(box((X+k*.0068, .0868, z), (.0136, .0012, .0020), .0002, 1, STEEL, 'fs'))
    # rear leaf: ghost ring in a hooded plate, range drum
    z = .050; rl = box((X, .0850, z), (.0300, .0520, .0036), .0024, 3, STEEL, 'rs'); rl = cut(rl, cyl((X, .0980, z-.02), (X, .0980, z+.02), .0074, 40), box((X, .0760, z), (.0150, .0140, .02), .0025, 2)); add(rl); add(lathe([(z-.0032, .0074), (z-.0036, .0082), (z-.0036, .0094), (z-.0030, .0102), (z+.0030, .0102), (z+.0036, .0094), (z+.0036, .0082), (z+.0032, .0074), (z-.0032, .0074)], 40, at=(X, .0980, 0), mid=STEEL, part='rs'))
    add(cyl((X-.0225, .0600, z+.0150), (X+.0225, .0600, z+.0150), .0070, 24, PLASTIC, 'rs', bev=.0012));
    for k in range(10 if hi else 0): a = k*36; add(move(box((X-.0225, .0600+.0068, z+.0150), (.0060, .0014, .0018), .0003, 1, PLASTIC, 'rs'), rot=rx(a), about=(X, .0600, z+.0150)))
    # shoulder stop, folded open under the tube
    ar = [math.radians(a) for a in np.linspace(118, 242, 15)]; pad = [((R+.0125)*math.sin(a), (R+.0125)*math.cos(a)) for a in ar] + [((R+.0050)*math.sin(a), (R+.0050)*math.cos(a)) for a in ar[::-1]]
    add(prism(pad, .066, 'z', RUBBER, at=.268, bev=.0018, seg=2)); add(box((0, -R-.018, .268), (.030, .016, .052), .004, 2, PLASTIC)); st = prism([(.2, -.0600), (.2, -.0720), (.262, -.1240), (.300, -.1300), (.318, -.1250), (.318, -.1130), (.300, -.1160), (.270, -.1110), (.222, -.0600)], .052, 'x', PLASTIC, bev=.0030); add(st)
    # sling: webbing in two keepers, a little slack along the lower left
    pts = []; ph = [];
    for t in np.linspace(0, 1, 40 if hi else 16): z = -.395 + t*.72; sag = math.sin(math.pi*t); p = -128 - 6*sag; r = R + .0055 + .030*sag*sag + .004*math.sin(t*23)*sag; pts.append((r*math.sin(math.radians(p)), r*math.cos(math.radians(p)), z)); ph.append((math.sin(math.radians(p)), math.cos(math.radians(p)), 0))
    add(sweep(pts, [(-.0125, -.0011), (.0125, -.0011), (.0127, 0), (.0125, .0011), (-.0125, .0011), (-.0127, 0)], WEB, 'sling', up=ph))
    for z in (-.395, .325): k = ring((0, 0, 0), .0125, .0016, (0, 0, 1), 20, 6, STEEL); move(k, rot=rx(90)); k.data.transform(Matrix.Diagonal((1.15, .45, .45, 1))); add(around(k, -128, R+.0050, z)); add(around(rbar(.0180, .0050, .0110, .0015, STEEL), -128, R-.0005, z))
    # transport pin and its ribbon, pulled when the launcher is taken up
    add(around(cyl((-.016, .0085, 0), (.018, .0085, 0), .0018, 10, STEEL, 'pin'), -66, R, .238)); add(around(ring((-.026, .0085, 0), .0105, .0013, (0, 1, .3), 22, 6, STEEL, 'pin'), -66, R, .238)); add(around(rbar(.0200, .0125, .0240, .0030, PLASTIC), -66, R-.001, .238))
    q = [np.array([-.036, .0085, 0]) + np.array([-.016*t - .012*math.sin(t*3), -.055*t - .02*t*t, .015*math.sin(t*5)]) for t in np.linspace(0, 1.25, 12)]; add(around(sweep(q, [(-.0085, -.0004), (.0085, -.0004), (.0085, .0004), (-.0085, .0004)], RED, 'pin', up=(1, .2, .1)), -66, R, .238))
    return L

def font(sz, bold=True): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else ''), sz)
def decal():
    """printed labels: x = along the tube from the muzzle, y = round it (from -180 to 180 degrees, top = 0). 3000 px = 1.05 m"""
    W, H = 3000, 860; mm = 3000/1050; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); X = lambda z: (z+.525)*1000*mm; Y = lambda a: (180-a)/360*H; YE, BK, WH = (214, 170, 40, 255), (20, 21, 19, 255), (208, 206, 190, 255)
    d.rectangle([X(-.4185), 0, X(-.4065), H], fill=YE)                                     # high-explosive band
    def line(z, a, t, f, c):                                                               # on the right-hand side the words run the other way
        b = f.getbbox(t); q = Image.new('RGBA', (b[2]+6, b[3]+8), (0, 0, 0, 0)); ImageDraw.Draw(q).text((3, 3), t, font=f, fill=c); q = q.rotate(180) if a > 0 else q; im.alpha_composite(q, (max(0, int(X(z))), int(Y(a))-q.height//2))
    line(-.395, -56, 'LAUNCHER AND CTG, 84MM: HEAT', font(26), YE); line(-.395, -74, 'M136 (AT4)', font(40), YE); line(-.395, -90, 'LOT CCU26K014-003', font(18), YE); line(-.395, -98, 'NSN 1315-01-245-4950  C995', font(15, False), YE)
    # instructions, four steps
    x0, x1 = X(-.236), X(-.012); y0, y1 = Y(-52), Y(-112); d.rounded_rectangle([x0, y0, x1, y1], 10, fill=(198, 194, 174, 255)); d.rectangle([x0+6, y0+6, x1-6, y0+30], fill=BK); d.text(((x0+x1)/2, y0+18), 'TO FIRE', font=font(18), fill=(198, 194, 174, 255), anchor='mm'); w = (x1-x0-16)/4
    for i, t in enumerate(('1  PULL PIN', '2  OPEN SIGHTS', '3  COCK', '4  PRESS RED')):
        a = x0+8+i*w; d.rectangle([a+2, y0+34, a+w-2, y1-6], outline=BK, width=2); d.text((a+w/2, y1-15), t, font=font(12), fill=BK, anchor='mm'); cx, cy = a+w/2, (y0+34+y1-24)/2; d.rounded_rectangle([cx-56, cy-9, cx+56, cy+9], 5, outline=BK, width=3)
        if i == 0: d.ellipse([cx-10, cy+8, cx+10, cy+28], outline=BK, width=3); d.line([cx, cy+30, cx, cy+40], fill=BK, width=3); d.polygon([(cx-7, cy+36), (cx+7, cy+36), (cx, cy+46)], fill=BK)
        if i == 1: [d.rectangle([cx+k-5, cy-32, cx+k+5, cy-9], outline=BK, width=3) for k in (-34, 6)]; d.arc([cx-4, cy-44, cx+36, cy-14], 200, 330, fill=BK, width=3)
        if i == 2: d.line([cx+4, cy-9, cx+26, cy-34], fill=BK, width=5); d.arc([cx-28, cy-40, cx+22, cy+4], 230, 320, fill=BK, width=3)
        if i == 3: d.ellipse([cx-8, cy-24, cx+8, cy-9], fill=(170, 30, 22, 255)); d.line([cx, cy-46, cx, cy-30], fill=BK, width=4); d.polygon([(cx-7, cy-34), (cx+7, cy-34), (cx, cy-26)], fill=BK)
    for z, a in ((.352, -84), (.352, 96)): im2 = Image.new('RGBA', (250, 74), (0, 0, 0, 0)); e = ImageDraw.Draw(im2); e.text((0, 20), 'DANGER', font=font(34), fill=(196, 44, 32, 255), anchor='lm'); e.text((0, 54), 'BACKBLAST AREA', font=font(20), fill=(196, 44, 32, 255), anchor='lm'); im2 = im2.rotate(180) if a > 0 else im2; im.alpha_composite(im2, (int(X(.110)), int(Y(a))-37))
    line(-.08, 62, 'COCK', font(17), WH); line(.052, 80, 'SAFE', font(15), WH);
    for z in (-.33, -.10, .20): d.polygon([(X(z)+34, Y(150)-13), (X(z)+34, Y(150)+13), (X(z), Y(150))], fill=YE)
    line(-.395, 100, 'FRONT', font(30), YE); line(-.36, 112, 'INSPECT SEAL BEFORE USE', font(13, False), YE); return np.asarray(im).astype(np.float32)/255

def paint(A, B, S, tpm):
    P, N, mid = B['P'], B['N'], B['mid']; m = mid > 0; is_ = lambda *i: np.isin(mid, i); ao = np.where(m, B['ao'], 1); edge = np.clip(B['pt']*9, 0, 1)*ss(.35, .75, ao); x, y, z = P[..., 0], P[..., 1], P[..., 2]; ang = np.degrees(np.arctan2(x, y))
    f1, f2, f3, f4 = fbm(P, 14, 4), fbm(P, 60, 3, 2), fbm(P, 240, 2, 4), fbm(P*np.array([1, 1, .12]), 90, 3, 1)
    C = {FIBER: '#494d37', RUBBER: '#191a1b', PLASTIC: '#23251f', STEEL: '#2a2c2e', RED: '#9c1c12', WEB: '#4a4f36', CAP: '#26241f', ALU: '#8a8d8e', MARK: '#d8d6c8'}; Rg = {FIBER: .56, RUBBER: .82, PLASTIC: .52, STEEL: .40, RED: .42, WEB: .92, CAP: .70, ALU: .35, MARK: .6}; Mt = {STEEL: .55, ALU: .85}
    a = np.zeros((S, S, 3), np.float32); r = np.full((S, S), .8, np.float32); mt = np.zeros((S, S), np.float32); h = np.zeros((S, S), np.float32)
    for k, c in C.items(): q = mid == k; a[q] = hexc(c)**2.2; r[q] = Rg[k]; mt[q] = Mt.get(k, 0)
    # wound fibreglass under the paint: two crossing helices and a faint weave
    t = is_(FIBER); s = np.radians(ang)*R; w1, w2 = np.sin((s+z*.55)*2*np.pi/.0034), np.sin((s-z*.55)*2*np.pi/.0034); h[t] += ((np.maximum(w1, w2)*.000045 + (f2-.5)*.00016 + (f1-.5)*.0004))[t]
    web = is_(WEB); h[web] += (np.sin(z*2*np.pi/.0021)*np.sin((x-y)*2*np.pi/.0030)*.00020)[web]; ru = is_(RUBBER); h[ru] += ((f3-.5)*.00014 + (f2-.5)*.0001)[ru]; pl = is_(PLASTIC, CAP); h[pl] += ((f3-.5)*.00005)[pl]
    a *= (1 + (f1-.5)*.30 + (f2-.5)*.14)[..., None]; r += (f2-.5)*.16
    # labels: printed on the tube only
    D = decal(); H, W = D.shape[:2]; u, v = ((z+.525)/1.05*W).astype(np.float32), ((180-ang)/360*H).astype(np.float32); L = cv2.remap(D, u, v, cv2.INTER_AREA); k = L[..., 3]*t*(np.hypot(x, y) > R-.002)*ss(.33, .30, f2)*1.0; k = L[..., 3]*t*(1 - ss(.60, .72, f2*.6+f1*.4)*.9); a = a*(1-k[..., None]) + (L[..., :3]**2.2)*k[..., None]; h += k*.00006; r = r*(1-k)+.62*k
    # wear: bright edges, rubbed paint down to fibre, scratches along the tube, dust and sand in the corners
    e = np.maximum(edge, 0); wr = ss(.45, 1.15, e + (f2-.5)*1.1); a = a*(1-(wr*is_(PLASTIC, RED)*.55)[..., None]) + (hexc('#6d6a60')**2.2)*(wr*is_(PLASTIC, RED)*.55)[..., None]; q = ss(.75, 1.25, e + (f2-.5)*1.1)*is_(STEEL)*.5; a = a*(1-q[..., None]) + np.array([.20, .20, .20], np.float32)*q[..., None]; r -= q*.12
    rub = t*ss(.60, .70, f1*.55+f4*.45)*.65; a = a*(1-rub[..., None]) + (hexc('#7c7a58')**2.2)*rub[..., None]; r += rub*.12; h -= rub*.00005
    rng = np.random.default_rng(4); sc = np.zeros((S, S), np.float32)
    for _ in range(70): c = rng.uniform(-180, 180); z0 = rng.uniform(-.45, .40); ln = rng.uniform(.01, .09); sl = rng.uniform(-60, 60); d = np.abs(((ang-c-sl*(z-z0)) + 180) % 360-180)*np.pi/180*R; sc = np.maximum(sc, (d < rng.uniform(.0002, .00055))*(z > z0)*(z < z0+ln)*rng.uniform(.3, 1))
    sc *= t; a = a*(1-(sc*.55)[..., None]) + (hexc('#a19c7c')**2.2)*(sc*.55)[..., None]; h -= sc*.00012
    dirt = np.clip((1-ao)*1.5, 0, 1)*ss(.35, .65, f1*.5+f2*.5)*.75 + ss(.56, .80, f1)*.22; dirt *= ~is_(MARK); dirt *= np.where(is_(RUBBER), .55*ss(.3, .7, f3+f2*.4), 1); a = a*(1-dirt[..., None]) + (hexc('#8d7a5a')**2.2)*(.75+.5*f3[..., None])*dirt[..., None]; r = r*(1-dirt)+.95*dirt; mt *= 1-dirt
    a *= (.45+.55*ao)[..., None]; return a.clip(0, 1)**(1/2.2), height2n(h, m, tpm, 1.0), r.clip(.08, 1), np.dstack([mt, ao, np.zeros_like(ao)]), m

if __name__ == '__main__':
    OG, OT = sys.argv[1:3]; S = int(sys.argv[3]) if len(sys.argv) > 3 else 2048; reset(); L = build(); o, names = assemble(L, 40, 62, {CAP: .6, WEB: .7}); o.name = 'at4'
    pack(o, .0022); A = arrays(o); tpm = density(A, S); B = raster(A, S); bk = bake(o, S//2, ('ao', 'pt'), 64, .05)
    for k, v in bk.items(): B[k] = cv2.resize(v, (S, S), interpolation=cv2.INTER_LINEAR)
    a, n, r, e, m = paint(A, B, S, tpm); save('at4', OT, a, n, r, None, m); print('at4 tris', len(A['part']), glb(OG+'/at4.glb', A, names, 'at4'), 'px/mm %.2f' % (tpm/1000), 'atlas %.2f' % m.mean())
    np.savez('/tmp/at4_e.npz', e=e.astype(np.float16)); preview_mat(o, 'at4', OT); shoot('/tmp/at4.jpg', [((0, 0, 0), 40, 18, 1.55), ((0, .02, -.05), -48, 28, .95), ((.02, .03, .03), 62, 30, .42), ((-.03, .06, -.1), -20, 25, .62)], (960, 620), 24)
