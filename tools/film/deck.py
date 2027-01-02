"""deck.py <where the shots are> look|sound|make [chapter ...]: a quarter of a minute at Nell's deck, before every chapter.
She pushes the tape in, its place comes up on her monitor, running backwards, and while she says what happened there she stops it and draws on the glass how each side gets out. Then one goes in.
It lies over the time the graphics chip needs to get ready.    (after clips.py, and shoot.mjs deck shoot)    -> public/a/f/d_<chapter>.mp4, .mp3, .json
env: FONT, the VT323 of the recorder as a .ttf (SIL Open Font License)"""
import sys, os, re, json, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vhs as V, mix as M, piano as P; from vhs import FPS, W, H, ss; from PIL import Image, ImageDraw, ImageFont
IN, DO, *WHICH = sys.argv[1:]; OUT = 'public/a/f'; B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.environ.get('FONT', '/tmp/betamax/font/VT323.ttf')
NORTH, SOUTH, WAX = (.40, .68, 1.), (1., .52, .20), (.96, .95, .90)
# label: what stands on the tape. clock: what time it is there when the tape begins. a, b: how fast the two pieces run back, and a from which second of it; stop: which second of b she stops at. say: her line(s); way: which way out, and what she draws meanwhile, each from the second of that line when it is said
TAPES = {
 'beach': dict(label=('MAYFLOWER BEACH', 'OCT 31'), date='OCT 31 2026', clock=23880, a=(4.1, 1.35), stop=4.9, say=[('this_is_the', 'This is the last tape. This is how it ends.'), ('i_can_only', 'I can only watch it. You can go in.')],
   way=('everybody_goes_out', 'Everybody goes out the way he came in. The South came out of the water. The North landed here, behind the dune.'),
   marks=[('way', SOUTH, [(16, 5, 52), (22, 2, 10), (6, 0, -62)], 3.1, .75), ('word', SOUTH, 'SOUTH', (6, 0, -62), (64, -6), 3.95, .6), ('ring', NORTH, (18, 3, 124), (270, 56), 5.15, .55), ('word', NORTH, 'NORTH', (18, 3, 124), (-110, -156), 5.85, .6)]),
 'sandwich': dict(label=('EAST SANDWICH', 'OCT 30'), date='OCT 30 2026', clock=60060, a=(4.1, 1.2), stop=4.9, say=[('east_sandwich_the', 'East Sandwich, the afternoon before. Ten men and a list, on their way back from Texas.')],
   way=('up_here_in', "Up here in the meadow, that's where the North came down. The South came out of the woods, across the road."),
   marks=[('ring', NORTH, (20, 1, -108), (150, 34), .25, .55), ('word', NORTH, 'NORTH', (20, 1, -108), (170, -34), 1.55, .6), ('way', SOUTH, [(18, 4, -12), (8, 5, 28), (-14, 6, 70)], 3.3, .8), ('word', SOUTH, 'SOUTH', (-14, 6, 70), (122, -96), 4.3, .6)]),
 'ship': dict(label=('THE SHIP', 'OCT 31'), date='OCT 31 2026', clock=4320, a=(4.1, 1.5), stop=4.9, say=[('one_in_the', 'One in the morning, the same night. This is the ship they came on.')],
   way=('the_north_came', 'The North came down on ropes, at both ends of her. The South came up from below, and out of the island.'),
   marks=[('ring', NORTH, (-1, 14, -62), (70, 42), 1.1, .45), ('ring', NORTH, (4, 14, 54), (80, 48), 1.75, .45), ('word', NORTH, 'NORTH', (-1, 14, -62), (-96, -132), 2.3, .6), ('ring', SOUTH, (11, 22, 6), (118, 120), 5.0, .6), ('word', SOUTH, 'SOUTH', (11, 22, 6), (-80, 150), 5.5, .55)]),
 'port': dict(label=('GALVESTON', 'OCT 29'), date='OCT 29 2026', clock=81660, a=(4.1, 1.3), stop=4.9, say=[('galveston_the_night', 'Galveston, the night they sailed.')],
   way=('the_north_fell', "The North fell out of the sky. So that's where you go: up. The South came in by bus, from the west."),
   marks=[('way', NORTH, [(20, 3, 10), (18, 30, 8), (20, 66, 8)], 2.6, .8), ('word', NORTH, 'NORTH', (20, 66, 8), (50, 20), 3.5, .6), ('way', SOUTH, [(-4, 3, 4), (-38, 3, 12), (-70, 3, 26)], 4.9, .7), ('word', SOUTH, 'SOUTH', (-70, 3, 26), (-20, 40), 5.75, .6)]),
 'bomb': dict(label=('ASHLAND', 'OCT 28'), date='OCT 28 2026', clock=58786, a=(4.5, 1.15), stop=4.9, say=[('twenty_past_four', 'Twenty past four, on a Wednesday. Boston is twenty-five miles away.')],
   way=('the_hayfield_is', 'The hayfield is how the North got in. The South came down Main Street, from the west. And in between them comes the wind.'),
   marks=[('ring', NORTH, (6, 5, -112), (210, 36), .2, .6), ('word', NORTH, 'NORTH', (6, 5, -112), (-96, -124), 1.2, .55), ('way', SOUTH, [(-10, 5, 2), (-40, 5, 0), (-70, 5, -3)], 2.9, .75), ('word', SOUTH, 'SOUTH', (-70, 5, -3), (10, 44), 3.9, .55), ('wind', WAX, [(92, 8, -44), (20, 8, -44)], 5.9, .9)]),
 'boston': dict(label=('BOSTON', 'OCT 27'), date='OCT 27 2026', clock=34860, a=(4.5, 1.15), stop=5.4, say=[('boston_the_day', 'Boston, the day before the bomb. One tower over all of it, and both of them wanted it.')],
   way=('past_the_state', "Past the State House, that's the North's way in. The South came up Winter Street. And the tower stands between them."),
   marks=[('way', NORTH, [(8, 20, -70), (-50, 22, -74), (-122, 20, -44)], .4, .9), ('word', NORTH, 'NORTH', (-122, 20, -44), (-10, 44), 1.6, .6), ('way', SOUTH, [(44, 8, 30), (46, 6, 74), (40, 5, 126)], 3.3, .7), ('word', SOUTH, 'SOUTH', (40, 5, 126), (-350, -74), 4.1, .55), ('ring', WAX, (84, 72, -92), (104, 124), 5.0, .65)]),
 'school': dict(label=('WATERTOWN HIGH', 'OCT 27'), date='OCT 27 2026', clock=7800, a=(4.1, 1.3), stop=4.9, say=[('watertown_high_a', 'Watertown High, a quarter past two, the night before Boston. Sixty of ours, asleep in a gymnasium.')],
   way=('if_you_belong', "If you belong here, you go back to bed. If you don't, it's the cellar stairs."),
   marks=[('ring', NORTH, (-24, 2, 3), (128, 62), .9, .6), ('word', NORTH, 'NORTH', (-24, 2, 3), (-96, -150), 1.9, .6), ('ring', SOUTH, (39, 2, -14), (64, 40), 3.8, .5), ('word', SOUTH, 'SOUTH', (39, 2, -14), (-20, -124), 4.35, .6)]),
 'ash': dict(label=('ASHLAND, THE LAKE', 'OCT 26'), date='OCT 26 2026', clock=25460, a=(4.1, 1.15), stop=4.9, say=[('monday_before_sunrise', 'Monday, before sunrise. Two camps asleep in the pines, and a dozen of ours on the path.')],
   way=('along_the_shore', "Along the shore, that's us. Up on the hill, that's them. And in the middle of this path is where it started."),
   marks=[('way', NORTH, [(20, 2, 42), (-26, 2, 41), (-72, 3, 34)], .1, .9), ('word', NORTH, 'NORTH', (-72, 3, 34), (20, 44), 1.2, .6), ('ring', SOUTH, (60, 11, -74), (200, 52), 2.4, .6), ('word', SOUTH, 'SOUTH', (60, 11, -74), (-110, -150), 3.4, .6), ('x', WAX, (-20, 7, -7), 46, 5.2, .5)], clear=((.205, .162, .130), (.80, .69, .615), 1.0), look=dict(contrast=.30, sat=1.0, gain=1.04))
}
# ---------------------------------------------------------------- her hand (src/lv/pen.js, here as lines)
HANDS = json.loads(open('src/lv/scribes.js', encoding='utf8').read().split('export const HANDS = ')[1].rstrip().rstrip(';')); code = lambda s, i: ord(s[i])-(36 if ord(s[i]) > 92 else 35)
def sign(h, c, n):
    l = HANDS[h].get(c)
    if not l: return None
    w, s = l[n % len(l)]; o = []
    for z in s.split(' '):
        x, y = code(z, 0)+91*code(z, 1), code(z, 2)+91*code(z, 3)-60; p = [(x/20, y/20)]
        for i in range(4, len(z)-1, 2): x += code(z, i)-45; y += code(z, i+1)-45; p.append((x/20, y/20))
        o.append(np.array(p))
    return w, o
def writing(s, x, y, h, hand=1, seed=3, gap=1.):
    """a line of it, h high, as strokes; and where it ends"""
    r = np.random.default_rng(seed); u = h/6; X = x; dy = 0.; n = {}; o = []; up = (r.random()-.5)*.016
    for ch in s.upper():
        if ch == ' ': X += 2.8*u; continue
        n[ch] = n.get(ch, int(r.random()*2))+1; q = sign(hand, ch, n[ch])
        if not q: X += 2*u; continue
        dy = dy*.8+(r.random()-.5)*.42*u; zx, zy, sh, a = .94+r.random()*.13, .96+r.random()*.09, (r.random()-.5)*.07, (r.random()-.5)*.06
        for t in q[1]: o.append(np.stack([X+(t[:, 0]*zx+(6-t[:, 1])*sh)*u, y+dy+(X-x)*up+(6+(t[:, 1]-6)*zy+t[:, 0]*a)*u], 1))
        X += q[0]*zx*u+gap*.86*u*(.82+r.random()*.36)
    return o, X
def even(p, d=1.4):
    """points at equal distances along a rounded line"""
    p = np.asarray(p, float)
    if len(p) > 2: q = [p[0]]+[a*(1-t)**2+b*2*t*(1-t)+c*t*t for a, b, c in [(p[0] if i == 1 else (p[i-1]+p[i])/2, p[i], p[-1] if i == len(p)-2 else (p[i]+p[i+1])/2) for i in range(1, len(p)-1)] for t in np.linspace(.1, 1, 10)]; p = np.array(q)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(2, int(L[-1]/d)+1); s = np.linspace(0, L[-1], n); return np.stack([np.interp(s, L, p[:, k]) for k in (0, 1)], 1)
GW, GH = 1440, 1080
class Glass:
    """what has been drawn on the glass, what colour it is, and when"""
    def __init__(s): s.a = np.zeros((GH, GW), np.float32); s.t = np.full((GH, GW), 1e3, np.float32); s.c = np.zeros((GH, GW, 3), np.float32); r = np.random.default_rng(8); g = B(r.normal(0, 1, (GH, GW)).astype(np.float32), 1.1); h = B(r.normal(0, 1, (GH, GW)).astype(np.float32), 3.2); s.g = np.clip(.80+.42*g/g.std()*.45+.25*h/h.std()*.4, .25, 1)
    def line(s, p, col, w, t0, t1):
        p = even(p); n = len(p); R = int(w/2+3); y, x = np.mgrid[-R:R+1, -R:R+1].astype(np.float32); r = np.random.default_rng(int(abs(p[0]).sum())); pr = np.interp(np.arange(n), np.linspace(0, n, 9), r.uniform(.86, 1.12, 9))
        for i, (X, Y) in enumerate(p):
            a, b = int(round(X)), int(round(Y))
            if not (R < a < GW-R-1 and R < b < GH-R-1): continue
            k = np.clip(w/2*pr[i]+.8-np.hypot(x-(X-a), y-(Y-b)), 0, 1.6)/1.6; q = np.s_[b-R:b+R+1, a-R:a+R+1]; t = t0+(t1-t0)*i/max(1, n-1); m = (k > .2) & (s.t[q] > t); s.t[q][m] = t; s.c[q][k > s.a[q]] = col; s.a[q] = np.maximum(s.a[q], k)
    def many(s, L, col, w, t0, t1):
        n = np.array([np.hypot(*np.diff(p, axis=0).T).sum()+14 for p in L]); e = np.r_[0, np.cumsum(n)]/n.sum()
        for p, a, b in zip(L, e, e[1:]): s.line(p, col, w, t0+(t1-t0)*a, t0+(t1-t0)*(a+(b-a)*.86))
def shake(p, d, seed): r = np.random.default_rng(seed); n = len(p); k = max(3, n//60); return p+np.stack([np.interp(np.arange(n), np.linspace(0, n, k), r.normal(0, d, k)) for _ in (0, 1)], 1)
def camera(k):
    """from where that piece of a tape was filmed, at its frame 0..1 (deck.mjs)"""
    m = re.search(k+r": shot\('\w+', ([\d.]+), ([\d.]+), (\d+), \[([^\]]*)\], \[([^\]]*)\]", open(HERE+'/deck.mjs').read()); a, b = [np.array([float(v) for v in m[i].split(',')]) for i in (4, 5)]; return float(m[1]), float(m[2]), int(m[3]), lambda u: a+(b-a)*u*u*(3-2*u)
def seen(c, p):
    """where a place in the world lies on the glass"""
    f = c[3:6]-c[:3]; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.array(p, float)-c[:3]; z = d@f; t = np.tan(np.radians(c[6])/2); return np.array([(d@r/(z*t*4/3)+1)/2*GW, (1-d@u/(z*t))/2*GH])
def draw(c, marks, t0):
    g = Glass()
    for i, (k, col, *m) in enumerate(marks):
        if k == 'way':
            q = [seen(c, p) for p in m[0]]; p = shake(even(q), 3.2, i); a, b = t0+m[1], t0+m[1]+m[2]; g.line(p, col, 13, a, b-.24); e = p[-1]-p[-26]; w = np.arctan2(e[1], e[0])
            for j, s in enumerate((-1, 1)): g.line(np.array([p[-1]-np.array([np.cos(w+s*.55), np.sin(w+s*.55)])*46, p[-1]+np.array([np.cos(w), np.sin(w)])*3]), col, 13, b-.22+j*.12, b-.12+j*.12)
        elif k == 'wind':
            q = [seen(c, p) for p in m[0]]; n = 150; u = np.linspace(0, 1, n)[:, None]
            for j, o in enumerate((-26, 8)): p = q[0]*(1-u)+q[1]*u+np.array([0, o])+np.stack([0*u[:, 0], 13*np.sin(u[:, 0]*17+j)*np.clip(6*(1-u[:, 0]), 0, 1)], 1); g.line(p, col, 9, t0+m[1]+j*.38, t0+m[1]+.42+j*.38); g.line(np.array([p[-1]+(30, -20), p[-1], p[-1]+(30, 20)]), col, 9, t0+m[1]+.44+j*.38, t0+m[1]+.54+j*.38)
        elif k == 'ring': x, y = seen(c, m[0]); a = np.linspace(-2.2, -2.2+2*np.pi*1.09, 200); R = 1+.035*np.sin(a*.5+1); g.line(shake(np.stack([x+m[1][0]*R*np.cos(a), y+m[1][1]*R*np.sin(a)+np.linspace(-5, 5, 200)], 1), 2.2, i+40), col, 12, t0+m[2], t0+m[2]+m[3])
        elif k == 'word': x, y = seen(c, m[1])+np.array(m[2], float); L, _ = writing(m[0], min(max(x, 90), GW-390), min(max(y, 96), GH-180), 74, seed=i+5); g.many(L, col, 11.5, t0+m[3], t0+m[3]+m[4])
        elif k == 'x': x, y = seen(c, m[0]); s = m[1]; g.line(np.array([(x-s, y-s), (x+s, y+s)]), col, 14, t0+m[2], t0+m[2]+m[3]*.4); g.line(np.array([(x+s, y-s), (x-s, y+s)]), col, 14, t0+m[2]+m[3]*.55, t0+m[2]+m[3])
    return g
# ---------------------------------------------------------------- the tape that goes in, with its name on it
def label():
    """the four corners of the white label, in every frame in which all of it can be seen"""
    Q = []
    for i in range(55):
        im = cv2.imread(f'{IN}/deck/r_hand/{i:04d}.jpg'); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = ((hsv[..., 2] > 96) & (hsv[..., 1] < 74)).astype(np.uint8); m[:300] = 0; m[440:] = 0; m[:, :400] = 0; m[:, 905:] = 0; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 25), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(m); k = 1+int(st[1:, 4].argmax()); y, x = np.nonzero(l == k); x0, x1 = np.percentile(x, 1), np.percentile(x, 99)
        fit = lambda s: np.polyfit(*np.array([(c, (np.nonzero(l[:, c] == k)[0][[0, -1]])[s]) for c in range(int(x0)+14, int(x1)-14, 4)]).T, 1); a, b = fit(0), fit(1); Q.append([(x0, np.polyval(a, x0)), (x1, np.polyval(a, x1)), (x1, np.polyval(b, x1)), (x0, np.polyval(b, x0))])
    Q = np.array(Q); t = np.arange(len(Q)); return np.stack([np.stack([np.polyval(np.polyfit(t, Q[:, c, d], 7), t) for d in (0, 1)], 1) for c in range(4)], 1)
def name(t):
    """felt pen on paper"""
    w, h = 1748, 236; m = np.zeros((h, w), np.float32); z = 104; L, x = writing(t[0], 46, 66, z, seed=len(t[0]))
    if x > w*.72: z *= w*.72/x; L, x = writing(t[0], 46, 118-z/2, z, seed=len(t[0]))
    D, e = writing(t[1], 0, 0, 62, seed=4); D = [p+(w-60-e, 100) for p in D]
    for L_, k in ((L, 13), (D, 9)):
        for p in L_: cv2.polylines(m, [(even(p, 2)*16).round().astype(np.int32)], False, 1., k, cv2.LINE_AA, 4)
    return B(m, 1.6)
def handed(i, Q, N):
    im = V.load(f'{IN}/deck/r_hand/{i:04d}.jpg'); h, w = N.shape; T = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(Q[i])); k = B(cv2.warpPerspective(N, T, (W, H), flags=cv2.INTER_AREA), .8)[..., None]; return im*(1-k*np.array([.90, .88, .80], np.float32))
# ---- and it goes in: the clip has the hand for that, but not the machine. So behind his fingers stands the recorder as it was while it was open, the tape is drawn back into it, and the flap falls (as it is at the end of the clip)
FROM, IN_AT = 30, 25; FINGERS = (55, 57, 59, 61, 64, 68, 72, 76, 79, 81, 83, 84, 85, 86); SLOT, FLAP, TAPE = (340, 282, 966, 402), (341, 292, 965, 392), (436, 306, 898, 388); PLATE = {}
def hand_(i):
    im = cv2.imread(f'{IN}/deck/r_hand/{i:04d}.jpg'); q = cv2.cvtColor(im, cv2.COLOR_BGR2LAB); m = ((q[..., 1].astype(int) > 134) & (q[..., 0] > 48)).astype(np.uint8); m[398:] |= ((q[398:, :, 1].astype(int) > 131) & (q[398:, :, 0] > 34)).astype(np.uint8); m[:, :760] = 0; m[:262] = 0; E = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); m = np.vstack([cv2.morphologyEx(m, cv2.MORPH_CLOSE, E(17))[:398], cv2.morphologyEx(m, cv2.MORPH_CLOSE, E(41))[398:]]); n, l, st, _ = cv2.connectedComponentsWithStats(m); k = 1+int(st[1:, 4].argmax()); c, _ = cv2.findContours((l == k).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); o = np.zeros(m.shape, np.float32); cv2.drawContours(o, c, -1, 1., -1); return B(o, 1.4)[..., None]
def taken(j, Q, N):
    if not PLATE: PLATE.update(a=handed(54, Q, N), c=V.load(f'{IN}/deck/r_hand/0094.jpg'))
    a, c = PLATE['a'], PLATE['c']; y = c.copy(); x0, y0, x1, y1 = TAPE; s0, t0, s1, t1 = SLOT; f0, g0, f1, g1 = FLAP; l = a[t0:t1, s0:x0-2]; n = s1-x1; y[t0:t1, s0:x0-2] = l; y[t0:t1, x0-2:x1] = B(l[:, -14:-2].mean(1, keepdims=True)[:, :, :], 1.)[:, None].reshape(t1-t0, 1, 3)*.55; y[t0:t1, x1:s1] = l[:, :n][:, ::-1]     # open and empty: what one sees of it on the left, the same on the right, and nothing in between
    if j < 6: k = 1-.045*(j+1); g = (.80, .52, .30, .17, .10, .06)[j]; w, h = int((x1-x0)*k), int((y1-y0)*k); t = cv2.resize(a[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_AREA)*g; X, Z = (x0+x1-w)//2, y0+3*(j+1); y[Z:Z+h, X:X+w] = np.maximum(t, y[Z:Z+h, X:X+w]); y = y if j > 2 else cv2.GaussianBlur(y, (0, 0), sigmaX=.4, sigmaY=.5)
    d = (0, 0, 0, 0, .34, .78)[j] if j < 6 else 1.
    if d >= 1: y[t0:t1, s0:s1] = c[t0:t1, s0:s1]
    elif d: h = int((g1-g0)*d); y[g0:g0+h, f0:f1] = cv2.resize(c[g0:g1, f0:f1], (f1-f0, h), interpolation=cv2.INTER_AREA)*(.55+.45*d)
    base = V.load(f'{IN}/deck/r_hand/{FINGERS[j]:04d}.jpg'); R = np.zeros(a.shape[:2], np.float32); R[262:500, 186:960] = 1; R = B(R, 5)[..., None]; m = R*(1-hand_(FINGERS[j])); return base*(1-m)+y*m
# ---------------------------------------------------------------- the monitor
F_ = {}; font = lambda z: F_.setdefault(z, ImageFont.truetype(FONT, z))
def written(im, state, t, T, day=True):
    """what the recorder writes over its picture; im is 960 by 720. Nothing at the bottom: that is where the game writes what she says"""
    m = Image.new('L', (960, 720), 0); d = ImageDraw.Draw(m); x, y = 46, 40
    if state == 'REW': [d.polygon([(x+k*26, y+21), (x+k*26+22, y+7), (x+k*26+22, y+35)], fill=255) for k in (0, 1)]
    else: [d.rectangle([x+k*20, y+7, x+k*20+11, y+35], fill=255) for k in (0, 1)]
    clock = lambda s: f'{int(s)//3600:02d}:{int(s)//60 % 60:02d}:{int(s) % 60:02d}'; d.text((x+66, y-8), state, font=font(58), fill=255); d.text((x, y+44), clock(t), font=font(38), fill=235); s = T['clock']+t; h = int(s)//3600 % 24
    for w_, y_ in ((T['date'], 32), (f"{'PM' if h > 11 else 'AM'} {(h+11) % 12+1}:{int(s)//60 % 60:02d}:{int(s) % 60:02d}", 70)) if day else (): d.text((960-x-d.textlength(w_, font=font(42)), y_), w_, font=font(42), fill=245)
   
    k = np.asarray(m, np.float32)/255.; s = B(k, 3)[..., None]*.55; im = im*(1-s); return im*(1-k[..., None])+np.stack([np.roll(k, 1, 1), k, np.roll(k, -1, 1)], -1)*.96
remap = lambda a, x, y, *o, **k: cv2.remap(a.astype(np.float32), x.astype(np.float32), y.astype(np.float32), *o, **k)
xx, yy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); SW, SH = 452., 339.; NEAR = .87; ROOM = None      # as near as one may be, so that a telephone, which cuts off the top and the bottom, still shows all of the glass
def box(x, y, w, h, r): q, p = np.abs(x)-w+r, np.abs(y)-h+r; return np.minimum(np.maximum(q, p), 0)+np.hypot(np.maximum(q, 0), np.maximum(p, 0))-r
def crt(S, f, z=1., o=(0., 0.), g=None, t=0., face=None, k=1.):
    """S: its picture (any size, 0..1), as somebody sees it who sits in front of it. z: how near; g: what is drawn on it, t: until when; face: who sees herself in the glass"""
    global ROOM
    if ROOM is None: r = V.load(f'{IN}/deck/r_hand/0092.jpg'); ROOM = B(r, 26)*.62; n = np.random.default_rng(4).normal(0, 1, (H, W)).astype(np.float32); ROOM = ROOM+B(n, .9)[..., None]*.004
    h, w = S.shape[:2]; q = cv2.resize(S, (W//4, H//4), interpolation=cv2.INTER_AREA); S = S*.90+cv2.resize(B(q, 2.6), (w, h))*.16+cv2.resize(B(q, 13), (w, h))*.12; X, Y = (xx-W/2-o[0])/(z*SW), (yy-H/2-o[1])/(z*SH); r2 = X*X+Y*Y; c = 1+.040*(r2-1); U, V_ = X*c, Y*c*(1+.012*X*X); u, v = (U+1)/2, (V_+1)/2
    I = remap(S, u*w-.5, v*h-.5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); I = np.clip(I, 0, 1.2)*1.04
    p = z*2*SH/480
    if p > 2.6: I *= (1-ss(2.6, 5, p)*.30*(.5+.5*np.cos(2*np.pi*v*480)))[..., None]
    p = z*2*SW/900
    if p > 2.8: a = ss(2.8, 5.4, p)*.62; I *= np.stack([1-a*(.5+.5*np.cos(2*np.pi*(u*900-j/3.))) for j in (0, 1, 2)], -1)*(1+a*.55)
    I *= (1+.045*np.sin((v*1.15+f*.043)*2*np.pi))[..., None]*(1-.16*np.clip(r2-.35, 0, 2))[..., None]
    if face is not None: R = remap(face, np.clip((1-u)*.86+.07, 0, 1)*face.shape[1], np.clip(v*.9+.05, 0, 1)*face.shape[0], cv2.INTER_LINEAR); I = I+R*np.array([.115, .12, .14], np.float32)*(1-.75*np.clip(I, 0, 1))
    if g is not None:
        G = lambda a, d, s=0.: remap(a, ((u-.5)*(1+d)+.5)*GW-.5+s, ((v-.5)*(1+d)+.5)*GH-.5+s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); A = g.a*g.g*np.clip((t-g.t)/.035, 0, 1); k2 = (.5*G(B(A, 5), .002)+.3*G(A, .002, -4.))[..., None]; I = I*(1-np.clip(.9*k2, 0, .55)); A_ = G(A, .002)[..., None]; C = G(g.c, .002); lit = .80+.20*I.mean(-1, keepdims=True); I = I*(1-.95*A_)+C*lit*.95*A_
    d = box(X*SW, Y*SH, SW, SH, 34)*z; m = np.clip(.5-d/1.6, 0, 1)[..., None]; e = remap(B(q, 7), np.clip(u, .02, .98)*(W//4), np.clip(v, .02, .98)*(H//4), cv2.INTER_LINEAR); D = np.maximum(d, 0)/z
    hb = box(X*SW, Y*SH, SW+104, SH+70, 30)*z; lip = np.exp(-((D-15)/5)**2)*.5+np.exp(-((D-27)/3)**2)*.35; sh = (np.array([.030, .031, .034], np.float32)*(1+.8*np.clip((xx-700)/600, 0, 1))[..., None]+e*(.30*np.exp(-D/16)+.07*np.exp(-D/90)+.10*lip)[..., None])*(.25+.75*np.clip(D/9, 0, 1))[..., None]; hm = np.clip(.5-hb/2, 0, 1)[..., None]; back = ROOM+e*.035; return ((back*(1-hm)+sh*hm)*(1-m)+I*m)*k
def film(im, f, gain=1.):
    """a picture from her room: no tape, only film"""
    r = np.random.default_rng(900+f); im = im*gain; im = im+(im*im*(3-2*np.clip(im, 0, 1))-im)*.16; n = B(r.normal(0, 1, (H, W)).astype(np.float32), .7); return np.clip(im+n[..., None]*.016*(1.1-im.mean(-1, keepdims=True))+.006, 0, 1)
# ---------------------------------------------------------------- the cut
LONG = {}; long = lambda k: LONG.setdefault(k, len(M.snd('vo_'+k))/M.SR)
def plan(T):
    """when everything happens"""
    s = [.55]; HAND = (IN_AT+len(FINGERS))/FPS
    for k, _ in T['say'][:-1]: s.append(s[-1]+long(k)+.25)
    e = s[-1]+long(T['say'][-1][0]); two = len(s) > 1; f0 = s[1]+.35 if two else max(HAND+1.9, e-1.45); f1 = e+.10 if two else max(f0+1.75, e+.05); way = f1+.12; end = way+long(T['way'][0])+.15; r = lambda t: round(t*FPS)/FPS; return dict(hand=r(HAND), face=r(f0), b=r(f1), say=s, way=way, stop=r(way+min(1.0, T['marks'][0][-2]-.05) if T['marks'][0][-2] > .3 else f1+.25), go=r(end), all=r(end+.95))
def clear(im, k):
    """what the morning lays over it taken off again: k, how dark the darkest and how bright the brightest of it is"""
    return im if k is None else np.clip((im-np.float32(k[0]))/(np.float32(k[1])-np.float32(k[0])), 0, 1.2)**k[2]
def frames(n, step=1, only=None):
    T = TAPES[n]; p = plan(T); Q = label(); N = name(T['label']); ta, va, na, _ = camera(n+'_a'); tb, vb, nb, cam = camera(n+'_b'); pick = lambda k, i: clear(V.load_(f'{IN}/deck/{n}_{k}', i), T.get('clear') if k == 'b' else None); hold = min(nb-1, int(T['stop']*FPS)); g = draw(cam(hold/(nb-1)), T['marks'], p['way'])
    for f in (only if only is not None else range(0, int(p['all']*FPS), step)):
        t = f/FPS; dx, dy = 2.2*np.sin(t*1.1)+1.1*np.sin(t*2.7+1), 1.6*np.sin(t*.9+2)
        if t < p['hand']: yield f, film(V.closer(handed(FROM+f, Q, N) if f < IN_AT else taken(min(f-IN_AT, len(FINGERS)-1), Q, N), .5, .53, 1.03, 1.10, t/p['hand']), f, 1.22); continue
        if p['face'] <= t < p['b']: u = t-p['face']; i = int((22 if len(p['say']) < 2 else 10)+u*FPS); yield f, film(V.closer(V.load(f'{IN}/deck/r_nell/{min(96, i):04d}.jpg'), .42, .5, 1.02, 1.06, u/3), f, 1.20); continue
        glass = B(V.load(f'{IN}/deck/r_nell/{int(t*FPS) % 90:04d}.jpg'), 3)
        if t < p['face']:
            i = T['a'][0]*FPS-(t-p['hand'])*FPS*T['a'][1]; im = pick('a', max(0, i)); s = ta+max(0, i)/FPS*va; S = V.tape(cv2.resize(written(im, 'REW', s, T), (W, H)), f, .34, dict(contrast=.24, sat=1.05, gain=1.02)); yield f, film(crt(S, f, NEAR+.03*(t-p['hand']), (dx, dy), face=glass), f); continue
        u = t-p['b']; st = p['stop']-p['b']
        if t < p['go']: i = hold+max(0, st-u)*FPS; on = u >= st
        else: i = hold-(t-p['go'])*FPS*1.6; on = False
        im = pick('b', i); d_ = ss(0, .4, u-st)*(1-ss(0, .35, t-p['go'])); im = (im*(1-.3*d_)+im.mean(-1, keepdims=True)*.3*d_)*(1-.30*d_); s = tb+i/FPS*vb;                 # what she draws on stands back a little
        S = V.tape(cv2.resize(written(im, 'PAUSE' if on else 'REW', s, T, False), (W, H)), 700+f % 2 if on else f, .09+.30*max(0, 1-(u-st)*5) if on else .36, T.get('look', dict(contrast=.24, sat=1.05, gain=1.04))); v = max(0, t-p['go'])/(p['all']-p['go']); z = (NEAR+.045*u/6)*(1+5.2*v**2.6); y = crt(S, f, z, (dx, dy), g, t, glass, 1+.35*v**3)
        if f >= int(p['all']*FPS)-3: y = y*.25+V.snow(f, 1.3)[..., None]*.75
        yield f, film(y, f)
# ---------------------------------------------------------------- what is heard at her deck
# from the little loudspeaker of the monitor, and backwards like its picture: what goes on all the time, and what happens. tune: her piano, so many semitones from C minor
HEARD = {
 'beach': (('surf_loop', 'battle_loop', 'front_loop'), ('explosion_big_1', 'shot_50_1', 'shot_near_3', 'explosion_small_2', 'shot_near_1', 'shot_mg_0', 'explosion_big_3'), 0),
 'sandwich': (('woods_loop', 'battle_loop', 'wind_loop'), ('rpg_0', 'explosion_big_2', 'shot_mid_1', 'shot_mid_3', 'explosion_small_0', 'shot_near_0', 'shot_mg_2'), -3),
 'ship': (('bow_loop', 'rain_loop', 'heli_loop'), ('klaxon', 'autocannon_0', 'shot_mg_0', 'explosion_big_0', 'klaxon', 'autocannon_2', 'shot_50_2'), 2),
 'port': (('quay_loop', 'props_loop', 'battle_loop'), ('flak_0', 'flak_2', 'explosion_big_3', 'flak_1', 'autocannon_1', 'flak_0', 'explosion_big_1'), -5),
 'bomb': (('rush_loop', 'front_loop', 'wind_loop'), ('car_alarm', 'explosion_big_2', 'bus_horn', 'collapse_1', 'shot_mid_2', 'glass_big', 'collapse_0'), -4),
 'boston': (('front_loop', 'battle_loop', 'wind_loop'), ('tank_shot_1', 'collapse_0', 'shot_50_0', 'glass_big', 'collapse_2', 'tank_shot_0', 'shot_mg_3'), 3),
 'school': (('shower_loop', 'wind_loop', 'hum_loop'), ('school_bell', 'shot_near_2', 'glass_2', 'shot_hush_1', 'shot_near_4', 'explosion_small_1', 'glass_0'), -2),
 'ash': (('woods_loop', 'wind_loop', 'fire_loop'), ('loon', 'shot_338_0', 'crows', 'shot_far_2', 'loon', 'shot_far_4', 'crows'), 5)}
def sound(n):
    T = TAPES[n]; p = plan(T); A = p['all']; beds, things, tune = HEARD[n]; m = M.Track(A+.6); under = M.Track(A+.6); r = np.random.default_rng(len(n)*7+ord(n[0])); loop = lambda k, t, o=0.: np.concatenate([M.snd(k)]*(int((t+o)/(len(M.snd(k))/M.SR))+2))[int(o*M.SR):int((t+o)*M.SR)]
    # her room: a clock, the lamp, the set
    m.put(M.fade(M.eq(loop('hum_loop', A, 2.), 50, 700), .2, .1), 0, -40); m.put(M.fade(M.room(M.eq(loop('clock_loop', A), 300, 5200), .5, .3), .3, .1), 0, -27)
    # the tape slides in between its two rails, and the machine takes it
    x = M.eq(M.speed(M.snd('cloth_2'), .62), 700, 7000); m.put(M.fade(M.pan(x, .1), .08, .2), .05, -13); x = M.fade(M.eq(M.cut(M.free(1679), 21.6, 22.9), 260, 8000), .05, .2); m.put(M.pan(x, .05), .08, -1); m.put(M.rev(M.free(13864)), (IN_AT+4)/FPS-.80, 4); m.put(M.fade(M.cut(M.snd('tape_in'), .42, 2.2), .01, .5), p['hand']-.06, -12)
    # it runs back, until she stops it
    def whir(a, b, g, k=1.): x = M.eq(M.speed(M.cut(M.free(11893), 46, 46+(b-a)*k+1), k)[:int((b-a)*M.SR)], 200, 6500); under.put(M.fade(x*M.db(-30-M.rms(x)), .12, .03), a, g)
    a, b, go = p['hand']+.08, p['stop'], p['go']; m.put(M.snd('tape_go'), a-.05, -17); whir(a, b, 1.5); m.put(M.snd('tape_stop'), b-.04, -12); m.put(M.fade(M.eq(loop('hiss_loop', go-b), 300, 6000), .05, .05), b, -37); m.put(M.snd('tape_go'), go-.05, -11); whir(go, A-.02, 5, 1.25)
    # the little loudspeaker: everything turned round, and then nothing, because a picture that stands says nothing
    def speaker(a, b, g, seed):
        t = b-a; z = M.Track(t*1.25+.4); q = np.random.default_rng(seed); [z.put(M.eq(loop(k, t*1.25+.3, 1.+j), None, None), 0, (-17, -19, -25)[j]-(6 if k in ('rain_loop', 'shower_loop', 'hum_loop') else 0)) for j, k in enumerate(beds)]; w = .25
        for k in np.roll(things, seed): x = M.rev(M.cut(M.snd(k), 0, 2.4)); x = x*M.db(-16-20*np.log10(np.abs(x).max()+1e-9)); z.put(M.fade(x, .1, .02), w-.1, 6); w += q.uniform(.55, 1.05)
        x = M.speed(z.x, 1.25)[:int(t*M.SR)]; x = M.peak(M.eq(M.eq(x, 260, 4300), 300, 4300), 1500, 4, .8); e = np.sqrt(M.sosfiltfilt(M.butter(1, 2.2, 'low', fs=M.SR, output='sos'), (x**2).mean(1)).clip(1e-10)); x = x/(e+.25*e.mean())[:, None]**.72; x = np.tanh(x*M.db(-15-M.rms(x))*2.2)/2.2; x = M.pan(x*M.db(-31-M.rms(x)), -.12); under.put(M.fade(M.room(M.wow(x, .0016), .4, .14, 3600)[:int(t*M.SR)], .05, .02), a, g)
    speaker(a+.1, b, 3, 1); speaker(go+.05, A, 7, 3)
    # a grease pencil on glass
    sl = M.eq(M.free(824), 900, 8500); sl = sl*M.db(-26-M.rms(sl[int(.6*M.SR):int(3.0*M.SR)])); pos = .55
    for k, col, *o in T['marks']:
        t, d = p['way']+o[-2], o[-1]; word = k == 'word'; k_ = {'way': .74, 'ring': .86, 'wind': .9, 'word': 1.18, 'x': 1.0}[k]; L_ = d*k_; pos = pos if pos+L_ < 3.1 else .55+r.uniform(0, .3); x = M.speed(M.cut(sl, pos, pos+L_+.05), k_)[:int(d*M.SR)]; pos += L_; e = np.ones(len(x))
        if word or k == 'x': u = np.arange(len(x))/M.SR; n_ = 9 if word else 2; e = np.clip(np.abs(np.sin(u/d*np.pi*n_))*2.2, .12, 1)
        x = M.fade(x*e[:, None], .012, .05); x = M.pan(M.room(x, .25, .10), .05); under.put(x, t, 3 if word else 4.5); y = M.eq(M.cut(M.snd('knob'), 0, .10), 300, 3000); m.put(M.fade(y*M.db(-24-20*np.log10(np.abs(y).max()+1e-9)), .002, .05), t-.01, 4)
    # two rooms away from a piano
    up = 2**(tune/12.)
    for t, c, v, l, g in ((.06, 'C2 G2 Eb3', 4.4, 6.0, -9), (p['face']-.1, 'Ab1 Eb2 C3 G3', 4.6, 6.0, -9), (p['way']-.05, 'F1 C2 Ab2 Eb3', 4.4, 6.5, -9), ((p['way']+p['go'])/2+.3, 'G1 D2 Bb2 F3', 4.2, 5.0, -11), (p['go']-.02, 'C1 C2 G2 Eb3 C4', 6.6, 4.0, -5)):
        if t+.4 < A: m.put(M.fade(M.room(M.eq(M.speed(P.chord(c, v, l), up), 45, 5200), 2.2, .34, 3800)[:int((A+.55-t)*M.SR)], .002, .2), t, g)
    # and into it
    x = M.eq(M.speed(M.snd('rush_loop'), 1.1), 120, 7000)[:int((A-go)*M.SR)]; x = x*(np.linspace(0, 1, len(x))[:, None]**2.4); m.put(x*M.db(-16-20*np.log10(np.abs(x).max()+1e-9)), go, 8); m.put(M.fade(M.snd('static'), .01, .2), A-.14, -3)
    # Nell, close
    v = M.Track(A+.6)
    for (k, _), t in zip([*T['say'], T['way']], [*p['say'], p['way']]): x = M.fade(M.snd('vo_'+k), .01, .06); v.put(M.room(M.eq(x, 70), .32, .07, 5200), t, 2.5)
    e = np.sqrt(M.sosfiltfilt(M.butter(1, 1.6, 'low', fs=M.SR, output='sos'), (v.x**2).mean(1)).clip(1e-12)); duck = np.clip((20*np.log10(e+1e-9)+44)/12, 0, 1); m.x += v.x+under.x*M.db(-10.5*duck)[:, None]                       # while she speaks, what lies under her goes down
    x = m.x[:int(A*M.SR)].copy(); x += np.random.default_rng(2).normal(0, 1, x.shape)*M.db(-72); x[-int(.03*M.SR):] *= np.linspace(1, 0, int(.03*M.SR))[:, None]; return M.master(x, -18.)
def story(n):
    T = TAPES[n]; p = plan(T); r = lambda v: round(float(v), 2); return dict(len=r(p['all']), deck=1, grain=.07, state=[], date=[], says=[[r(t), 'Nell', s, r(long(k)+.4)] for (k, s), t in zip([*T['say'], T['way']], [*p['say'], p['way']])])
def load_(d, i):
    """a frame of a piece of tape, also one that lies between two; 960 by 720"""
    a = int(np.floor(i)); w = i-a; L = [cv2.resize(cv2.imread(f'{d}/{j:04d}.jpg'), (960, 720), interpolation=cv2.INTER_CUBIC)[..., ::-1].astype(np.float32)/255. for j in ((a, a+1) if w > .03 and os.path.exists(f'{d}/{a+1:04d}.jpg') else (a,))]; return L[0] if len(L) < 2 else L[0]*(1-w)+L[1]*w
V.load_ = load_
if __name__ == '__main__':
    for n in WHICH or TAPES:
        T = TAPES[n]; p = plan(T); print(n, {k: np.round(v, 2).tolist() for k, v in p.items()})
        if DO == 'look':
            at = [.4, 1.6, p['hand']+.3, p['face']-.15, p['face']+.3, p['b']-.1, p['b']+.2, p['way']+T['marks'][1][-2]+.2, p['way']+T['marks'][-1][-2]+.8, p['go']+.3, p['go']+.62, p['go']+.82]; L = [cv2.resize(y, (640, 360), interpolation=cv2.INTER_AREA) for _, y in frames(n, only=[int(t*FPS) for t in at])]; S = np.vstack([np.hstack(L[i:i+3]) for i in range(0, 12, 3)]); cv2.imwrite(f'{IN}/deck_{n}.jpg', (S[..., ::-1]*255).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
        if DO in ('sound', 'make'): x = sound(n); print('  loud', round(M.loud(x), 1), 'peak', round(20*np.log10(abs(x).max()), 1)); M.save(x, f'{OUT}/d_{n}.mp3', 112); json.dump(story(n), open(f'{OUT}/d_{n}.json', 'w'), ensure_ascii=False)
        if DO == 'make':
            o = f'{OUT}/d_{n}_.mp4'; e = V.encoder(o, int(os.environ.get('CRF', 26))); [e.stdin.write((y*255+.5).clip(0, 255).astype(np.uint8).tobytes()) for _, y in frames(n)]; e.stdin.close(); assert e.wait() == 0; os.replace(o, o.replace('_.mp4', '.mp4')); print('  ', round(os.path.getsize(o.replace('_.mp4', '.mp4'))/1e6, 2), 'MB')
