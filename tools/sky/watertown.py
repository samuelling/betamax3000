"""The sky over Watertown, ten past two in the morning on the 27th of October 2026: the moon is a day past full and high in the south-west, a cold front has gone through, and what is left of it is a field of small
clouds at two and a half thousand metres that the moon shines through and along the edges of. The towns are blacked out. Only in the east, over Boston, something is burning. Worked out here, no photograph.
usage: watertown.py out.hdr [width]"""
import sys, numpy as np, cv2
out = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 6144; H = W//2; rs = np.random.default_rng(2710); N = 1024; f32 = np.float32
def grid(n, k=0): g = np.random.default_rng(410+k).random((n, n), f32); g = np.concatenate([g, g[:3]], 0); g = np.concatenate([g, g[:, :3]], 1); return g
G = [grid(N, k) for k in range(10)]
def noise(x, y, k): x = np.mod(x, N).astype(f32); y = np.mod(y, N).astype(f32); ix = np.floor(x); iy = np.floor(y); fx = x-ix; fy = y-iy; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy); return cv2.remap(G[k], ix+fx, iy+fy, cv2.INTER_LINEAR)
def fbm(x, y, s, o, k=0, g=.5, l=2.03):
    a = 1.; t = 0.; w = 0.; c, d = .8, .6
    for i in range(o): t = t+a*noise(x/s+17.3*i, y/s-9.1*i, (k+i) % 10); w += a; a *= g; s /= l; x, y = c*x-d*y, d*x+c*y
    return t/w
def cells(x, y, s, k):                                                         # small heaps in rows: how near to the middle of the nearest one
    X = x/s; Y = y/s; ix = np.floor(X); iy = np.floor(Y); m = np.full(X.shape, 9., f32)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            a = ix+i; b = iy+j; u = np.mod(a*3.+b*7., N).astype(int); v = np.mod(b*5.-a*2., N).astype(int); px = a+.15+.7*G[k][v, u]; py = b+.15+.7*G[(k+1) % 10][v, u]; m = np.minimum(m, (px-X)**2+(py-Y)**2)
    return np.sqrt(m)
v = (np.arange(H, dtype=f32)+.5)/H*np.pi; u = ((np.arange(W, dtype=f32)+.5)/W-.5)*2*np.pi; el = np.pi/2-v[:, None]; se = np.sin(el); ce = np.cos(el); dx = ce*np.sin(u)[None]; dz = -ce*np.cos(u)[None]; dy = np.broadcast_to(se, dx.shape).astype(f32); S = np.maximum(dy, .002)
R = 6.371e6; h = 2500.; t = -R*S+np.sqrt((R*S)**2+2*R*h+h*h); px = dx*t; pz = dz*t
ma, me = np.radians(230), np.radians(41); m = np.array([np.cos(me)*np.sin(ma), np.sin(me), -np.cos(me)*np.cos(ma)]); mu = np.clip(dx*m[0]+dy*m[1]+dz*m[2], -1, 1); an = np.degrees(np.arccos(mu))
# rows of them lie across the wind, which blows from the north-west
a = np.radians(28); qx = px*np.cos(a)-pz*np.sin(a); qz = (px*np.sin(a)+pz*np.cos(a))*1.55; wx = (fbm(px, pz, 5200, 4, 2)-.5)*2600; wz = (fbm(px+900, pz-700, 5200, 4, 5)-.5)*2600
far = np.clip(t/26000, 0, 1); c0 = cells(qx+wx, qz+wz, 760, 3); c1 = cells(qx+wx*.9+300, qz+wz*.9, 330, 6); big = fbm(px, pz, 9500, 4, 0, .5); det = fbm(px+wx*.5, pz+wz*.5, 260, 5, 4, .55); fine = fbm(px+wx*.3, pz+wz*.3, 70, 3, 7, .55)*(1-far)+.5*far
def dens(c0, c1, det): return (1-c0)*.52+(1-c1)*.24*(1-far*.5)+det*.34
field = np.clip((big-.40)/.24, 0, 1); near = np.exp(-(an/13.)**2)               # (where the moon stands there is a hole, or there would be no light at all down here)
d = dens(c0, c1, det)+.50*field-.14*near-.35+.05*(fine-.5); cov = np.clip((d-.50)/.17, 0, 1); cov = cov*cov*(3-2*cov); thick = np.clip((d-.53)/.34, 0, 1)
# which way each heap leans against the light: taken from the density a little way towards the moon
e = 110.; ox, oz = m[0]/np.hypot(m[0], m[2])*e, m[2]/np.hypot(m[0], m[2])*e; qx2 = (px+ox)*np.cos(a)-(pz+oz)*np.sin(a); qz2 = ((px+ox)*np.sin(a)+(pz+oz)*np.cos(a))*1.55
d2 = dens(cells(qx2+wx, qz2+wz, 760, 3), cells(qx2+wx*.9+300, qz2+wz*.9, 330, 6), fbm(px+ox+wx*.5, pz+oz+wz*.5, 260, 4, 4, .55))+.50*field-.14*near-.35; side = np.clip(.5-(d2-d)*2.6, .0, 1.35)
M = np.array([.80, .90, 1.], f32); ph = .060+.62*np.exp(-an/8.5)+.20*np.exp(-an/26.); trans = np.exp(-thick*3.1)
lit = ph*(.16+.84*trans)*(.45+.85*side)+.030*side*(1-trans)
col = lit[..., None]*M+np.array([.0040, .0052, .0085], f32)*(1-.45*thick)[..., None]
# behind them: a deep clean blue, paler towards the moon and low down, and not many stars, for the moon outshines them
sky = np.array([.0042, .0078, .0178], f32)*(1+1.2*np.exp(-S*4.5))[..., None]+M*(.100*np.exp(-an/5.)+.020*np.exp(-an/22.))[..., None]
st = np.zeros(dx.shape+(3,), f32); n = 1500; sy = np.arccos(rs.uniform(.06, 1, n)); sx = rs.uniform(0, W, n); mag = np.minimum(rs.pareto(1.35, n)*.011+.006, .55); tint = rs.uniform(0, 1, n)
for A, B, C, K in zip(sy/np.pi*H, sx, mag, tint):
    i, j = int(A), int(B) % W; fx, fy = B-int(B), A-i; q = np.array([1., .84, .66] if K > .86 else [.72, .84, 1.] if K < .35 else [.94, .97, 1.], f32)*C
    for a_, b_, w_ in ((0, 0, (1-fx)*(1-fy)), (0, 1, fx*(1-fy)), (1, 0, (1-fx)*fy), (1, 1, fx*fy)): st[min(H-1, i+a_), (j+b_) % W] += q*w_
ext = np.clip(np.exp(-.10/S)*1.1, 0, 1); sky += st*ext[..., None]*(1-np.exp(-an/7.)*.9)[..., None]
# the moon itself: half a degree of it, with its seas
r = an/.268; disc = np.clip((1-r)*6, 0, 1); e1 = np.cross([0, 1, 0], m); e1 /= np.linalg.norm(e1); e2 = np.cross(m, e1); mx = (dx*e1[0]+dy*e1[1]+dz*e1[2])/np.sin(np.radians(.268)); my = (dx*e2[0]+dy*e2[1]+dz*e2[2])/np.sin(np.radians(.268)); sea = np.zeros(dx.shape, f32)
for a_, b_, s_, k_ in ((-.35, .30, .32, .5), (.05, .42, .26, .45), (.38, .18, .24, .5), (.55, -.05, .18, .4), (-.52, -.05, .40, .42), (-.12, -.30, .22, .30), (.30, .48, .18, .4)): sea = np.maximum(sea, k_*np.exp(-(((mx-a_)**2+(my-b_)**2)/s_**2)**1.5))
sky += (disc*(1-sea)*2.6)[..., None]*np.array([1., .97, .90], f32)
# thin high stuff that the moon makes a ring in
t2 = t*3.2; ci = np.clip((fbm(dx*t2*.35+3e3, dz*t2+9e3, 9000, 6, 1, .58)-.47)/.30, 0, 1)*(1-far*.5); ring = np.exp(-((an-22.)/1.3)**2)*.010+np.exp(-an/12.)*.055+.0035; sky += (ci*ring)[..., None]*M
c = cov[..., None]; im = sky*(1-c)+col*c
# low down: cold haze; in the east the fires
az = np.arctan2(dx, -dz); fire = np.exp(-(np.angle(np.exp(1j*(az-np.radians(97))))/.42)**2); fire2 = np.exp(-(np.angle(np.exp(1j*(az-np.radians(91))))/.12)**2); hz = np.exp(-S/.060)[..., None]; hz2 = np.exp(-S/.20)[..., None]
glow = np.array([.0120, .0165, .0255], f32)*(1+1.5*np.exp(-np.abs(np.angle(np.exp(1j*(az-ma))))*1.6))[..., None]; fl = fire[..., None]*np.array([1., .40, .11], f32)*.060+fire2[..., None]*np.array([1., .46, .14], f32)*.070
im = im*(1-hz*.75)+(glow+fl)*hz+fl*hz2*(.25+.9*c)*.55
im = np.where((dy < 0)[..., None], glow*.35, im); cv2.imwrite(out, im[..., ::-1].astype(f32)); l = im[:H//2]@np.array([.2126, .7152, .0722], f32); print('mean', im[:H//2].mean((0, 1)), 'percentiles', np.percentile(l, [5, 50, 95, 99.9]))
v8 = np.clip((im[:H//2]*3.2)/(1+im[:H//2]*1.6), 0, 1)**(1/2.2); cv2.imwrite(out.replace('.hdr', '_v.jpg'), cv2.resize((v8[..., ::-1]*255).astype(np.uint8), (1600, 400), interpolation=cv2.INTER_AREA))
