"""What lies on the ground of a port, as one stack of pictures like g2 (tools/phone.py and assets.js read both): gp_a colour, gp_n slope and roughness, gp_h height and how deep in a crack something lies.
0 stony soil and 3 rubble and 4 grass come from g2; 1 a damaged concrete floor, 2 dirty concrete, 5 cracked asphalt (g2), 7 an airfield seen from above with all its tyre marks, 8 old grey asphalt: scans from
Poly Haven (CC0); 6 is railway ballast, and that is made here: three thousand broken stones, each cut by nine planes, thrown on a tile of 1.6 m. usage: ground.py <folder with the scans>"""
import sys, numpy as np, cv2
from PIL import Image
S = sys.argv[1]; N = 1024; rd = lambda n, s: cv2.resize(cv2.imread(f'{S}/{n}_{s}.jpg').astype(np.float32)/255, (N, N), interpolation=cv2.INTER_AREA)[..., ::-1]; wrap = lambda a, s: cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), s)[N:2*N, N:2*N]
G = {k: np.asarray(Image.open(f'public/a/x/g2_{k}.webp').convert('RGB')) for k in 'anh'}; old = lambda i: [G[k][i*N:(i+1)*N] for k in 'anh']; u8 = lambda a: (np.clip(a, 0, 1)*255+.5).astype(np.uint8)
def cav(d, k=5.): return np.clip(.86+(d-wrap(d, 5))*k+(d-wrap(d, 20))*k*.4, .15, 1)
def scan(n, rough=1., gain=1.):
    a, t, r, d = rd(n, 'diff'), rd(n, 'nor_gl'), rd(n, 'rough')[..., 0], rd(n, 'disp')[..., 0]; d = (d-d.min())/(d.max()-d.min()+1e-6); h = cav(d); return [u8(a*gain), u8(np.stack([t[..., 0], t[..., 1], r*rough], -1)), u8(np.stack([d, h, h], -1))]
def ballast(M=2048, W=1.6):
    r = np.random.default_rng(1909); H = np.full((M, M), -.03, np.float32); K = np.zeros((M, M), np.int32); px = W/M; n = 3400; col = np.zeros((n+1, 3), np.float32); col[0] = (.03, .027, .024); tone = r.random(n)
    for i in range(1, n+1):
        R = float(np.clip(r.lognormal(np.log(.021), .26), .010, .036)); x, y = r.random(2)*M; w = int(R*1.75/px)+2; gy, gx = np.mgrid[-w:w+1, -w:w+1].astype(np.float32); cx, cy = int(x), int(y); gx = (gx+cx-x)*px; gy = (gy+cy-y)*px; h = np.full(gx.shape, 9., np.float32); a0 = r.random()*6.283; el = r.uniform(.75, 1.3)
        ca, sa = np.cos(a0), np.sin(a0); u = (gx*ca+gy*sa)/el; v = (-gx*sa+gy*ca)*el
        for j in range(10):
            t = r.uniform(.0, .35) if j < 2 else r.uniform(.5, 1.38); p = j*2.399+r.uniform(-.5, .5); nx, ny, nz = np.sin(t)*np.cos(p), np.sin(t)*np.sin(p), np.cos(t); h = np.minimum(h, (R*r.uniform(.72, 1.)-nx*u-ny*v)/nz)
        h = h+r.uniform(-.75, .15)*R+.008*(i/n); iy = (np.arange(-w, w+1)+cy) % M; ix = (np.arange(-w, w+1)+cx) % M; sub = H[np.ix_(iy, ix)]; k = h > sub; H[np.ix_(iy, ix)] = np.where(k, h, sub); q = K[np.ix_(iy, ix)]; K[np.ix_(iy, ix)] = np.where(k, i, q)
        t = tone[i-1]; g = r.uniform(.60, 1.25); col[i] = np.array((.165, .160, .155) if t < .55 else (.125, .120, .122) if t < .78 else (.205, .190, .170) if t < .94 else (.150, .105, .080))*g
    f = np.tile(H, (2, 2)); nz = r.normal(size=(M, M)).astype(np.float32); W2 = lambda a, s: cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), s)[M:2*M, M:2*M]; gr = W2(nz, 1.2)*2.4+W2(nz, 4)*5; H = H+gr*.00035; dx = (np.roll(H, 1, 1)-np.roll(H, -1, 1))/(2*px); dy = (np.roll(H, -1, 0)-np.roll(H, 1, 0))/(2*px); L = np.sqrt(1+dx*dx+dy*dy); lo = lambda a: cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA)
    ao = np.ones((M, M), np.float32); 
    for s in (4, 9, 20, 42): ao *= np.clip(1-np.clip(W2(H, s)-H, 0, 1)*(5.5/s**.35)*3.2, .22, 1)
    c = col[K]*(1+.16*gr)[..., None]; up = np.clip(1/L, 0, 1); c *= (.82+.22*up)[..., None]; c = 1.055*np.clip(c, 1e-5, 1)**(1/2.4)-.055; h = (H-np.percentile(H, .5))/(np.percentile(H, 99.7)-np.percentile(H, .5)); return [u8(lo(c)), u8(np.stack([lo(dx/L)*.5+.5, lo(dy/L)*.5+.5, .78+.10*lo(gr)], -1)), u8(np.stack([lo(h), lo(ao), lo(ao)], -1))]
B = ballast(); L = [old(0), scan('concrete_floor_damaged_01'), scan('dirty_concrete'), old(3), old(4), old(5), B, scan('aerial_asphalt_01'), scan('asphalt_04')]; import os
for j, (k, q) in enumerate((('a', 84), ('n', 84), ('h', 74))): Image.fromarray(np.concatenate([l[j] for l in L])).save(f'public/a/x/gp_{k}.webp', quality=q, method=5); print(k, os.path.getsize(f'public/a/x/gp_{k}.webp')//1024, 'KB')
cv2.imwrite('/tmp/port/ballast.jpg', np.hstack([B[0][..., ::-1], B[1][..., ::-1], B[2][..., ::-1]])[:700])
