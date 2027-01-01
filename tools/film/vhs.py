"""What a worn tape and two heads make of a clean picture, and what one sees where one recording ends and the one underneath comes up. Everything works on float pictures, 0..1, as they
were filmed (shoot.mjs), at the size of the film; the lines the machine writes over the picture (REW, the date) are not in here, the game writes those itself."""
import numpy as np, cv2, subprocess, os
W, H, FPS = 1280, 720, 24; GRAIN = float(os.environ.get('GRAIN', .12))   # (grain is what fills a file: the game strews its own over the picture, src/cutscene.js)
K = H/480.; rs = lambda f, s=0: np.random.default_rng(7919*(f+1)+s); ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); B = lambda a, x, y=0.: cv2.GaussianBlur(a, (0, 0), sigmaX=max(x, .01), sigmaY=max(y, .01), borderType=cv2.BORDER_REPLICATE)
YY = np.arange(H, dtype=np.float32); XX = np.arange(W, dtype=np.float32)
def load(p): a = cv2.imread(p); assert a is not None, p; a = a if a.shape[1] == W else cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA if a.shape[1] > W else cv2.INTER_CUBIC); return a[..., ::-1].astype(np.float32)/255.
def split(im): Y = im@np.array([.299, .587, .114], np.float32); return Y, im[..., 2]-Y, im[..., 0]-Y
def join(Y, Cb, Cr): R, Bl = Y+Cr, Y+Cb; G = (Y-.299*R-.114*Bl)/.587; return np.stack([R, G, Bl], -1)
def shift(a, sh, roll=0.):
    """every line a little too early or too late (sh, in pixels), and the whole picture rolled up by so many lines"""
    my = np.repeat(((YY+roll) % H)[:, None], W, 1).astype(np.float32); mx = (XX[None, :]+np.asarray(sh, np.float32)[:, None]).astype(np.float32); return cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def snow(f, s=1): r = rs(f, 5); a = r.random((H//2, W//3)).astype(np.float32); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST); return np.clip(.16+.95*B(a, .9, .5)**1.6*s, 0, 1)
def dashes(f): r = rs(f, 6); return np.clip(B((r.random((H, W)) > .955).astype(np.float32), 9*K, .35)*7.5, 0, 1.2)
def grade(im, o):
    """the camera: a little warm in what is light and cool in what is not, and the sky goes before the rest does"""
    Y = (im@np.array([.299, .587, .114], np.float32))[..., None]; im = np.clip(im, 0, 1); im = im+(im*im*(3-2*im)-im)*o.get('contrast', .28); im = Y+(im-Y)*o.get('sat', 1.10); im = im*(1+np.array([.030, .004, -.045], np.float32)*ss(.35, 1, Y)*o.get('warm', 1.))+np.array([-.006, .000, .012], np.float32)*(1-ss(0, .4, Y)); return .018+im*o.get('gain', 1.0)*.985
def tape(im, f, trouble=.12, o={}):
    """trouble: 0 a tape that runs as it should, 1 one that is being wound while one looks at it"""
    r = rs(f); Y, Cb, Cr = split(grade(im, o)); Y = B(Y, .78*K, .40*K); Y = Y+.42*(Y-B(Y, 2.1*K, .3)); d = int(2.4*K); Cb, Cr = [B(np.roll(c, d, 1), 4.6*K, 1.2*K) for c in (Cb, Cr)]
    sh = B(r.normal(0, 1, (H, 1)).astype(np.float32), .01, 1.1)[:, 0]*(.07+.6*trouble)*K+(.35+1.1*trouble)*K*np.sin(YY*.013/K+f*.31)*.5; mess = np.zeros(H, np.float32)
    if trouble > .02:                                                       # two bars that wander down the picture when it is not read at the speed it was written at
        for c0, v, s, k in ((.10, .0105, 11, 1.), (.63, .0105, 7, .7)): c = ((c0+f*v*(.35+trouble)) % 1.2-.1)*H; s *= K; g = np.exp(-((YY-c)/s)**2); mess += g*k*min(1, trouble*1.15); sh += (np.exp(-np.clip(YY-c, 0, 9e3)/(30*K))*(YY > c)*10-np.exp(-np.clip(c-YY, 0, 9e3)/(9*K))*(YY <= c)*5)*k*trouble*K
    e = H-7*K; sh += np.where(YY > e, (YY-e)*2.6+10*np.sin(f*1.7), 0); mess = np.maximum(mess, np.where(YY > e, .34, 0))          # where the heads change over
    Y, Cb, Cr = [shift(a, sh) for a in (Y, Cb, Cr)]; return finish(Y, Cb, Cr, f, mess)
def finish(Y, Cb, Cr, f, mess):
    r = rs(f, 3); q = r.random((H, W//3)).astype(np.float32); m = np.clip(mess, 0, 1)[:, None]*np.clip(.15+1.5*B(cv2.resize(q, (W, H)), 16*K, .5), 0, 1)
    if mess.max() > .02: Y = Y*(1-m)+m*np.clip(.20+.95*dashes(f)+.25*snow(f), 0, 1.1); Cb = Cb*(1-m*.9); Cr = Cr*(1-m*.9)
    n = B(r.normal(0, 1, (H, W)).astype(np.float32), .75*K, .35); Y = Y+n*.030*GRAIN*(1.12-np.clip(Y, 0, 1)); q = B(cv2.resize(r.normal(0, 1, (H//4, W//18)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), 5*K, 1.2)*.011*GRAIN; Cb = Cb+q; Cr = Cr-.7*q
    if r.random() < .055: y = int(r.integers(20, H-20)); x = int(r.integers(0, W-200)); l = int(r.integers(40, 190)); Y[y:y+2, x:x+l] = np.clip(Y[y:y+2, x:x+l]+.5*np.linspace(1, 0, l), 0, 1)        # a speck where the oxide has come off
    return np.clip(join(Y, Cb, Cr), 0, 1)
def under(a, b, u, f):
    """a recording ends, and what it was made over comes up from underneath: the erased band runs down the picture, slanted, with nothing in it but noise. a, b: already on tape. u: 0..1"""
    r = rs(f, 9); edge = (-.22+1.42*ss(0, 1, u))*H; wob = 10*K*np.sin(XX/W*5.1+f*.9)+6*K*np.sin(XX/W*13+f*2.1)+(XX/W-.5)*46*K; d = YY[:, None]-(edge+wob)[None, :]; top = ss(0, -26*K, d); band = np.exp(-((d+4*K)/(44*K))**2)
    roll = (ss(.0, .35, u)*(1-ss(.35, .75, u)))*.055*H*np.sin(f*1.9); sh = np.cumsum(r.normal(0, 1.2, H))*.55*K*np.sin(np.pi*u); sh -= sh.mean(); pull = np.exp(-np.abs(YY-edge)/(70*K))*np.sin(YY*.09/K+f*1.3)*26*K
    A, B_ = [shift(q, sh*k+pull*k2, roll*k3) for q, k, k2, k3 in ((a, 1., 1., 1.), (b, .35, .8, .4))]; o = A*(1-top[..., None])+B_*top[..., None]; n = np.clip(.16+.9*dashes(f)+.45*snow(f+3), 0, 1.05); rain = np.stack([.5+.5*np.sin(d/(3.1*K)+XX[None, :]*.011/K+p+f*2.2) for p in (0, 2.1, 4.2)], -1); rain = rain.mean(-1, keepdims=True)*.5+rain*.5; m = np.clip(band*1.15, 0, 1)[..., None]; return np.clip(o*(1-m)+m*(.80*n[..., None]+.20*rain*np.clip(n[..., None]*1.3, 0, 1)), 0, 1)
def jump(b, k, f):
    """the camera has been started again: for a moment the picture does not hold. k: frames since then"""
    if k > 4: return b
    q = (1-k/5.)**1.6; r = rs(f, 12); sh = np.exp(-YY/(90*K))*r.normal(16, 6)*q*K*3+r.normal(0, .8, H)*q*K; o = shift(b, sh, .30*H*q if k < 2 else 0); m = np.clip(np.exp(-((YY-(.30*H*(1-q)+.02*H))/(13*K))**2), 0, 1)[:, None, None]*q; return np.clip(o*(1-m)+m*dashes(f)[..., None], 0, 1)
def closer(im, x, y, a, b, u): z = a*(b/a)**ss(0, 1, u); cx, cy = np.clip(x, .5/z, 1-.5/z)*W, np.clip(y, .5/z, 1-.5/z)*H; return cv2.warpAffine(im, np.float32([[z, 0, W/2-cx*z], [0, z, H/2-cy*z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def encoder(path, crf=21): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-x264-params', 'aq-mode=3:aq-strength=1.05:deblock=1,1', '-profile:v', 'high', '-level', '4.0', '-pix_fmt', 'yuv420p', '-g', '24', '-bf', '2', '-movflags', '+faststart', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', path], stdin=subprocess.PIPE)
