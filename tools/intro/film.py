"""Puts the war on the television, and everything together: film.py <work dir> look [frame ...] | make        (after room.py film, room.py plates and clips.mjs film)
Up to frame 107 the pictures come from Blender as they are. From then on the camera stands still: the room as the lamps light it, plus the room as a white screen would light it, times
whatever is on the screen just then, plus the screen itself, looked up through the curved glass. All of it in light, not in colours, and the same film stock (AgX) at the end."""
import bpy, sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, DO = sys.argv[1:3]; ARG = [int(a) for a in sys.argv[3:]]; FPS = 24; W, H = 1408, 640; F0 = 108; CW, CH = 480, 360; HERE = os.path.dirname(os.path.abspath(__file__))
# what is on the tape, from the end to the beginning: clip, date, seconds after midnight where it starts, and seconds of tape per second of film
CLIPS = [('beach', 'OCT 31 2026', 6*3600+41*60+57, 1.7), ('ship', 'OCT 31 2026', 1*3600+16*60+1, 3.4), ('church', 'OCT 30 2026', 16*3600+42*60+32, 3.4), ('barn', 'OCT 30 2026', 16*3600+42*60+7, 2.5), ('port', 'OCT 29 2026', 22*3600+42*60+41, 1.6), ('bomb', 'OCT 28 2026', 16*3600+20*60+3, 2.1), ('boston', 'OCT 27 2026', 9*3600+46*60+8, 3.1), ('school', 'OCT 27 2026', 2*3600+14*60+54, 2.3), ('ash', 'OCT 26 2026', 7*3600+4*60+34, 3), ('home', 'AUG 22 2026', 19*3600+12*60+30, -1)]
SN = 7                                                                     # frames of snow between the end and the beginning, when it goes round
N = {c[0]: len(os.listdir(f'{OUT}/clips/{c[0]}')) for c in CLIPS if os.path.isdir(f'{OUT}/clips/{c[0]}')}; LEN = SN+sum(N.values())+SN; END = F0+LEN
exec(compile(''.join(l for l in open(HERE+'/room.py').read().split('# ------------------------------------------------------------------ materials')[0].splitlines(True)[4:] if not l.startswith('SRC, OUT')), 'room.py', 'exec'))   # snow(), vfd(), the fonts
W, H = 1408, 640
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def exr(n): im = bpy.data.images.load(f'{OUT}/plates/{n}.exr'); a = np.empty(W*H*4, np.float32); im.pixels.foreach_get(a); return a.reshape(H, W, 4)[::-1, :, :3].copy()
sc = bpy.context.scene; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .45; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 5; big = bpy.data.images.new('o', W, H, float_buffer=True)
def develop(a, p): q = np.ones((H, W, 4), np.float32); q[..., :3] = a[::-1]; big.pixels.foreach_set(q.ravel()); big.update(); big.save_render(p, scene=sc); return cv2.imread(p)[..., ::-1]
# ------------------------------------------------------------------ a tape, looked for backwards
osdF = ImageFont.truetype(OUT+'/vt.ttf', 40)
def osd(f, date, s, rew=True):
    """what the machine writes over the picture"""
    L = Image.new('L', (CW, CH), 0); d = ImageDraw.Draw(L); x, y = 44, 34
    if rew: [d.polygon([(x+20+k*17, y+7), (x+20+k*17, y+31), (x+3+k*17, y+19)], fill=255) for k in (0, 1)]; d.text((x+50, y-2), 'REW', font=osdF, fill=255)
    else: d.polygon([(x+4, y+6), (x+4, y+32), (x+24, y+19)], fill=255); d.text((x+38, y-2), 'PLAY', font=osdF, fill=255)
    if date: h = int(s//3600); m = int(s//60) % 60; d.text((x, CH-108), f'{(h-1) % 12+1:2d}:{m:02d}:{int(s) % 60:02d} {"AM" if h < 12 else "PM"}', font=osdF, fill=255); d.text((x, CH-74), date, font=osdF, fill=255)
    return np.asarray(L, np.float32)/255.
def tape(im, f, txt=None, trouble=1., cut=99, bars=True):
    """im: 0..1, as filmed. What two heads and a worn ribbon make of it at search speed; cut: frames since the picture changed"""
    r = np.random.RandomState(9000+f); h, w = CH, CW; Y = im@np.array([.299, .587, .114], np.float32); Cb, Cr = im[..., 2]-Y, im[..., 0]-Y; B = lambda a, x, y=0: cv2.GaussianBlur(a, (0, 0), sigmaX=x, sigmaY=max(y, .01))
    Y = B(Y, .9, .5); Y = Y+.55*(Y-B(Y, 2.4, .3)); Cb = B(np.roll(Cb, 3, 1), 5, 1.4); Cr = B(np.roll(Cr, 3, 1), 6, 1.4); y = np.arange(h, dtype=np.float32); sh = r.normal(0, .30, h)+.8*np.sin(y*.021+f*.9)*.5; mess = np.zeros(h)
    if bars and trouble > 0:
        for c0, v, s, k in ((.18, .0115, 11, 1.), (.66, .0115, 8, .8)): c = ((c0+f*v) % 1.16-.08)*h; g = np.exp(-((y-c)/s)**2); mess += g*k*trouble; sh += (np.exp(-np.clip(y-c, 0, 999)/26)*(y > c)*9-np.exp(-np.clip(c-y, 0, 999)/9)*(y <= c)*5)*k*trouble
    if cut < 6: k = (1-cut/6.)**1.5; roll = int(h*.42*k); Y, Cb, Cr = [np.roll(a, roll, 0) for a in (Y, Cb, Cr)]; mess = np.clip(mess+k*.55*(r.rand(h) < .5), 0, 1); sh += np.cumsum(r.normal(0, 1.1, h))*.35*k
    mx = np.arange(w, dtype=np.float32)[None, :]+sh[:, None].astype(np.float32); my = np.repeat(y[:, None], w, 1); Y, Cb, Cr = [cv2.remap(a.astype(np.float32), mx.astype(np.float32), my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for a in (Y, Cb, Cr)]
    n = r.rand(h, w//2).repeat(2, 1); dash = B((r.rand(h, w) > .93).astype(np.float32), 5)*5.5; m = np.clip(mess, 0, 1)[:, None]*np.clip(.35+1.3*B(r.rand(h, w).astype(np.float32), 14, .6)*1.0, 0, 1); Y = Y*(1-m)+m*np.clip(.22+.95*dash+.25*n, 0, 1.15); Cb *= 1-m*.9; Cr *= 1-m*.9
    Y += r.normal(0, .020, (h, w))*(1.1-Y); Y = .025+Y*.965; q = B(cv2.resize(r.normal(0, 1, (h//3, w//16)).astype(np.float32), (w, h)), 4, 1)*.022; Cb += q; Cr -= q*.6; Cb *= 1.12; Cr *= 1.12
    if txt is not None: t = np.clip(B(txt, .8, .4), 0, 1); ed = np.clip(B(txt, 2.2, 1.6)*1.4, 0, 1); Y = Y*(1-.62*ed); Y = Y*(1-t)+t*1.0; Cb = Cb*(1-ed)+(np.roll(t, 1, 1)-t)*.35; Cr = Cr*(1-ed)+(np.roll(t, -1, 1)-t)*.35
    R, Bl = Y+Cr, Y+Cb; G = (Y-.299*R-.114*Bl)/.587; return np.clip(np.stack([R, G, Bl], -1), 0, 1.15).astype(np.float32)
light = lambda a, k=1.42: np.power(np.clip(a, 0, 1.2), 2.42)*np.array([.98, 1, 1.05], np.float32)*k
def screen(i):
    """what is on the set, i frames after the camera has come to rest: in light. And what the deck's counter says"""
    f = F0+i
    if i < SN: return snow(f-57).astype(np.float32)*1.87, -i*3
    j = i-SN
    for name, date, s, v in CLIPS:
        if j < N[name]:
            im = cv2.imread(f'{OUT}/clips/{name}/{j:03d}.jpg')[..., ::-1].astype(np.float32)/255.; im = cv2.resize(im, (CW, CH)) if im.shape[1] != CW else im; home = name == 'home'; calm = ss(10, 30, j) if home else 0
            return light(tape(im, f, osd(f, date, s-(j/FPS)*v, not home or j < 14), 1-calm, j)), -(i*3)
        j -= N[name]
    return snow(f-57).astype(np.float32)*1.87, -(i*3)
# ------------------------------------------------------------------ the picture of the picture
class Set:
    def __init__(s):
        s.room, s.tv, s.mv = exr('room'), exr('tv')/40, exr('maskv')[..., :1]; s.uv, s.uvv = exr('uv'), exr('uvv'); s.m = s.tube(4)[..., None]; s.tv *= 1-s.m; s.far = ss(20, 120, cv2.distanceTransform((s.m[..., 0] < .5).astype(np.uint8), cv2.DIST_L2, 5))[..., None]; s.uv *= s.tube(1, .985)[..., None] > .5; s.uvv *= s.mv > .5          # (the maps are pictures of something that shines, and what it shines on is in them too)
        s.mv = ss(.15, .85, s.mv); s.a = s.look(s.uv, s.m, CW, CH); s.b = s.look(s.uvv, s.mv, 900, 240)
    def tube(s, k, z=1.):
        """the outline of the tube as the camera sees it, k times finer and then averaged (the same numbers as in src/open.js)"""
        a = np.linspace(0, 2*np.pi, 720, endpoint=False); e = 2/5.2; q = np.stack([(.47565+.25630/2*z*np.sign(np.cos(a))*np.abs(np.cos(a))**e)*W, (.42080+.42540/2*z*np.sign(np.sin(a))*np.abs(np.sin(a))**e)*H], 1)*k; im = np.zeros((H*k, W*k), np.uint8); cv2.fillPoly(im, [np.round(q*16-8).astype(np.int32)], 255, cv2.LINE_AA, 4); return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255.
    def look(s, uv, m, w, h):                                               # the edge pixels look past the edge: give them their neighbours' place
        u, v = uv[..., 0].copy(), uv[..., 1].copy(); ok = ((u > 0)|(v > 0)).astype(np.uint8)
        for _ in range(12): k = np.ones((3, 3), np.float32); n = cv2.filter2D(ok.astype(np.float32), -1, k); U = cv2.filter2D(u*ok, -1, k)/np.maximum(n, 1); Vv = cv2.filter2D(v*ok, -1, k)/np.maximum(n, 1); g = (ok == 0)&(n > 0); u[g] = U[g]; v[g] = Vv[g]; ok[g] = 1
        return (u*w-.5).astype(np.float32), ((1-v)*h-.5).astype(np.float32)
    def frame(s, i):
        E, n = screen(i); E = cv2.GaussianBlur(E, (0, 0), .65); c = E[20:-20, 20:-20].mean((0, 1)); P = cv2.remap(E, *s.a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); D = np.power(np.asarray(vfd('play', n), np.float32)/255., 2.2)*3.2; Q = cv2.remap(D, *s.b, cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); k = ss(4, 64, i)*(1-ss(LEN-46, LEN-8, i)); g = s.tv*c*(1+(4.5+22*s.far)*k); return s.room*(1-.46*k)+g/(1+g*1.6)+P*s.m+Q*s.mv          # the eye gets used to the set: the lamps step back, and what the picture throws into the room comes forward
def finish(a, f):
    """the lens and the film: a little bloom round what is bright, darker corners, grain"""
    a = a.astype(np.float32)/255.; b = np.clip(a-.62, 0, 1)*1.6; q = cv2.resize(b, (W//4, H//4), interpolation=cv2.INTER_AREA); g = cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.6), (W, H))*.20+cv2.resize(cv2.GaussianBlur(q, (0, 0), 9), (W, H))*.16; a = 1-(1-a)*(1-np.clip(g, 0, 1)); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x-W/2)/(W/2), (y-H/2)/(H/2)*.62); a *= (1-.20*ss(.55, 1.25, r))[..., None]; n = np.random.RandomState(f).normal(0, 1, (H, W)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .7)*1.7; l = a.mean(-1); a += (n*.0045*(.55+1.4*np.sqrt(np.clip(l, 0, 1))*(1-l*.6)))[..., None]; return np.clip(a*255+.5, 0, 255).astype(np.uint8)          # little grain: it is most of what a film weighs
def shot(f):
    """a frame from Blender; while it is still at it, the nearest one there is"""
    g = min((int(q[:4]) for q in os.listdir(OUT+'/film') if q.endswith('.png')), key=lambda q: abs(q-f)); return cv2.imread(f'{OUT}/film/{g:04d}.png')[..., ::-1]
def still(s, i, f): p = f'{OUT}/dev/{f:04d}.png'; os.makedirs(OUT+'/dev', exist_ok=True); return cv2.imread(p)[..., ::-1] if os.environ.get('REUSE') and os.path.exists(p) else develop(s.frame(i), p)
if DO == 'look':
    s = Set()
    for f in ARG: a = finish(still(s, f-F0, f) if f >= F0 else shot(f), f); cv2.imwrite(f'{OUT}/see_{f:04d}.png', a[..., ::-1])
    print('all of it', END, 'frames', END/FPS, 's', N)
if DO == 'make':
    s = Set(); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', os.environ.get('CRF', '23'), '-maxrate', '4200k', '-bufsize', '5000k', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-g', '48', '-force_key_frames', f'{F0/FPS:.4f}', '-x264-params', 'colorprim=bt709:transfer=bt709:colormatrix=bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', f'{OUT}/film_mute.mp4'], stdin=subprocess.PIPE)
    for f in range(END): p.stdin.write(finish(still(s, f-F0, f) if f >= F0 else shot(f), f).tobytes()); f % 40 or print(f, flush=True)
    p.stdin.close(); p.wait(); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{OUT}/film_mute.mp4', '-i', f'{OUT}/film.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '112k', '-shortest', '-movflags', '+faststart', f'{OUT}/opening.mp4'], check=True); j = F0+SN; print('where each chapter is on it:', {c[0]: (round((j+sum(N[k[0]] for k in CLIPS[:i]))/FPS, 2)) for i, c in enumerate(CLIPS)}); print('all of it', END, 'frames', END/FPS, 's', os.path.getsize(f'{OUT}/opening.mp4')//1024, 'KB')
