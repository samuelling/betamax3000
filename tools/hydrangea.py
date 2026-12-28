"""The flower head of the hydrangeas, floret by floret: some 190 little flowers of four broad petals over a dark ball, seen from the front,
each a little higher, lower or more tilted than the next. Paints cell 13 of the plants' picture (public/a/t/plants_b.webp, plants_n.jpg).
usage: tools/hydrangea.py [look.png]      then tools/phone.py base for the phones"""
import os, sys, numpy as np, cv2
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'a', 't'); C, K = 512, 4; S = C*K; R = .855*S/2; r = np.random.default_rng(13)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); X = (xx+.5-S/2)/R; Y = -(yy+.5-S/2)/R                                     # the ball has radius 1; y up
Z = np.full((S, S), -9., np.float32); N = np.zeros((S, S, 3), np.float32); A = np.zeros((S, S, 3), np.float32); W = np.zeros((S, S), np.float32)
lin = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])**2.2; norm = lambda v: v/np.linalg.norm(v)
# the inside of the head: stalks and shade
q = X**2+Y**2; m = q < .885**2; z = np.sqrt(np.clip(.885**2-q, 0, 1)); Z[m] = z[m]-.03; b = np.dstack([X, Y, z])/.885; N[m] = b[m]; A[m] = lin('2c3a4a')*.6
TONE = [lin(h) for h in ('7694f0', '86a4f6', '6a88ee', '8f98f2', '8fb0f6', '9f9cf0', '7f9cf0', 'b0a2ec', '7a9af4')]
n = 192; order = r.permutation(n)
for i in order:
    y = 1-2*(i+.5)/n; h = np.sqrt(1-y*y); a = i*2.399963+r.uniform(-.13, .13); c = norm(np.array([np.cos(a)*h, y, np.sin(a)*h])+r.normal(0, .035, 3))
    if c[2] < -.22: continue
    f = norm(c+r.normal(0, .15, 3)); u = norm(np.cross(f, r.normal(0, 1, 3))); v = np.cross(f, u); size = r.uniform(.172, .222); p = c*r.uniform(.89, .985); tone = TONE[r.integers(len(TONE))]*r.uniform(.86, 1.10)
    if f[2] < .06: continue
    cx, cy = S/2+p[0]*R, S/2-p[1]*R; e = size*1.12*R; x0, x1, y0, y1 = int(max(0, cx-e)), int(min(S, cx+e)), int(max(0, cy-e)), int(min(S, cy+e)); w = (slice(y0, y1), slice(x0, x1)); dx, dy = X[w]-p[0], Y[w]-p[1]; pz = -(dx*f[0]+dy*f[1])/f[2]
    lu = (dx*u[0]+dy*u[1]+pz*u[2])/size; lv = (dx*v[0]+dy*v[1]+pz*v[2])/size                                             # where on the flower's own plane, 1 = the tip of a petal
    for k in range(4):
        t = k*np.pi/2+r.uniform(-.10, .10); L = r.uniform(.90, 1.04); al = (lu*np.cos(t)+lv*np.sin(t))/L; ac = (-lu*np.sin(t)+lv*np.cos(t))/L; half = .47*r.uniform(.92, 1.08)*np.clip(np.sin(np.pi*np.clip(al, 0, 1)**.92), 0, 1)**.62*(1+.05*np.sin(al*9+k)); inside = (al > .015) & (al < 1) & (np.abs(ac) < half)
        if not inside.any(): continue
        s = np.where(half > 1e-4, ac/np.maximum(half, 1e-4), 0); cup = .055*al*al+.045*s*s*al+.030*s*al-.018*np.exp(-(ac/.045)**2)*(1-al)                              # curled up at the rim, one side over its neighbour, a crease down the middle
        zz = p[2]+pz+cup*size*2.2/max(f[2], .25); hit = inside & (zz > Z[w])
        da = .11*al+.045*s*s+.030*s; dc = .09*s*al/np.maximum(half, .12)*.6+.030*al/np.maximum(half, .12)+.036*ac/.045**2*np.exp(-(ac/.045)**2)*(1-al)*.12
        ax = u*np.cos(t)+v*np.sin(t); cr = -u*np.sin(t)+v*np.cos(t); nn = f[None, None]-ax[None, None]*(da*2.2)[..., None]-cr[None, None]*(dc*2.2)[..., None]; nn /= np.linalg.norm(nn, axis=2, keepdims=True)
        vein = 1-.05*(np.abs(np.sin(s*7+al*2)) < .22)*(al > .2); g = np.clip(al, 0, 1); shade = (.76+.34*g)*vein*r.uniform(.90, 1.08)*(1-.16*np.clip((np.abs(s)-.70)/.30, 0, 1)*(1-g))*(1-.10*np.exp(-((1-np.abs(s))/.05)**2)*0); col = tone[None, None]*shade[..., None]; pale = np.clip(1-g/.30, 0, 1)[..., None]*.50; col = col*(1-pale)+lin('dfe6c9')[None, None]*.80*pale
        Z[w] = np.where(hit, zz, Z[w]); N[w] = np.where(hit[..., None], nn, N[w]); A[w] = np.where(hit[..., None], col, A[w]); W[w] = np.where(hit, 1, W[w])
    d = np.hypot(lu, lv); eye = d < .085; zz = p[2]+pz+.035*np.sqrt(np.clip(1-(d/.085)**2, 0, 1)); hit = eye & (zz > Z[w]-.004); Z[w] = np.where(hit, zz, Z[w]); A[w] = np.where(hit[..., None], lin('cfd79a')*.8, A[w]); N[w] = np.where(hit[..., None], f[None, None], N[w]); W[w] = np.where(hit, .3, W[w])
on = Z > -5; Zf = np.where(on, Z, -.15)
# what lies deeper between the petals is darker: how far below its surroundings, near and wide
occ = np.zeros((S, S), np.float32)
for sg, k, top in ((5, 9.0, .40), (12, 6.0, .50), (30, 3.6, .45), (60, 2.0, .35)): occ += np.clip((cv2.GaussianBlur(Zf, (0, 0), sg*K/4)-Zf)*k, 0, top)
rim = np.clip(np.sqrt(np.clip(1-q, 0, 1)), 0, 1); ao = np.clip(1-occ, .16, 1)*(.72+.28*rim)*(.90+.10*np.clip(Y+.6, 0, 1)); A = A*ao[..., None]
al = on.astype(np.float32); D = lambda a: cv2.resize(a, (C, C), interpolation=cv2.INTER_AREA); al_ = D(al); pre = D(A*al[..., None])/np.maximum(al_, 1e-3)[..., None]; nn = D(N*al[..., None])/np.maximum(al_, 1e-3)[..., None]; nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-3); w_ = D(W*al)/np.maximum(al_, 1e-3)
def spread(a, k):                                                                                                     # colour runs on past the edge, so that no dark seam comes in when the picture is made small
    a = a.copy(); k = k.copy()
    for _ in range(24):
        b_ = cv2.blur(a*k[..., None], (5, 5)); c_ = cv2.blur(k, (5, 5)); n_ = (k < .02) & (c_ > .001); a[n_] = b_[n_]/c_[n_][..., None]; k[n_] = 1
    return a
solid = (al_ > .5).astype(np.float32); pre = spread(pre, solid); nn = spread(nn, solid); w_ = spread(np.dstack([w_]*3), solid)[..., 0]
sr = np.clip(pre, 0, 1)**(1/2.2); fb, fn = T+'/plants_b.webp', T+'/plants_n.jpg'; B = cv2.imread(fb, cv2.IMREAD_UNCHANGED); M = cv2.imread(fn); at = (slice(3*C, 4*C), slice(C, 2*C)); keep = os.environ.get('OUT')
B[at] = np.dstack([sr[..., ::-1], al_])*255+.5; M[at] = np.dstack([(w_*.62+.06), nn[..., 1]*.5+.5, nn[..., 0]*.5+.5]).clip(0, 1)*255+.5
if len(sys.argv) > 1:
    g = np.full((C, C, 3), (30, 52, 40), np.float32)[..., ::-1]; v = sr[..., ::-1]*255*al_[..., None]+g*(1-al_[..., None]); lit = np.clip((nn*norm(np.array([-.5, .7, .6]))).sum(2), 0, 1)[..., None]*.95+.35; cv2.imwrite(sys.argv[1], np.hstack([v, (np.clip(pre*lit, 0, 1)**(1/2.2))[..., ::-1]*255*al_[..., None]+g*(1-al_[..., None]), cv2.resize(cv2.resize(v, (110, 110), interpolation=cv2.INTER_AREA), (C, C), interpolation=cv2.INTER_CUBIC)]).clip(0, 255))
if not keep: cv2.imwrite(fb, B, [cv2.IMWRITE_WEBP_QUALITY, 92]); cv2.imwrite(fn, M, [cv2.IMWRITE_JPEG_QUALITY, 93, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
