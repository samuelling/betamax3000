"""The sky over Galveston on the night of the fleet: it has rained, the cloud hangs at seven hundred metres and has the light of the town on its belly, orange in the south, and over the harbour to the
north only the flares of Texas City. In the south-east the moon comes through where it is thin. Worked out here, no photograph. usage: wharf.py out.hdr [width]"""
import sys, numpy as np, cv2
out = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 6144; H = W//2; rs = np.random.default_rng(1900); N = 1024; f32 = np.float32
def grid(n, k=0): g = np.random.default_rng(77+k).random((n, n), f32); g = np.concatenate([g, g[:3]], 0); g = np.concatenate([g, g[:, :3]], 1); return g
G = [grid(N, k) for k in range(10)]
def noise(x, y, k): x = np.mod(x, N).astype(f32); y = np.mod(y, N).astype(f32); ix = np.floor(x); iy = np.floor(y); fx = x-ix; fy = y-iy; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy); return cv2.remap(G[k], ix+fx, iy+fy, cv2.INTER_LINEAR)
def fbm(x, y, s, o, k=0, g=.5, l=2.03):
    a = 1.; t = 0.; w = 0.; c, d = .8, .6
    for i in range(o): t = t+a*noise(x/s+17.3*i, y/s-9.1*i, (k+i) % 10); w += a; a *= g; s /= l; x, y = c*x-d*y, d*x+c*y
    return t/w
v = (np.arange(H, dtype=f32)+.5)/H*np.pi; u = ((np.arange(W, dtype=f32)+.5)/W-.5)*2*np.pi; el = np.pi/2-v[:, None]; se = np.sin(el); ce = np.cos(el); dx = ce*np.sin(u)[None]; dz = -ce*np.cos(u)[None]; dy = np.broadcast_to(se, dx.shape).copy(); S = np.maximum(dy, .0025)
R = 6.371e6; h = 700.; t = -R*S+np.sqrt((R*S)**2+2*R*h+h*h); px = dx*t; pz = dz*t; del el
wx = (fbm(px, pz, 2600, 4, 2)-.5)*1500; wz = (fbm(px+900, pz-700, 2600, 4, 5)-.5)*1500
big = fbm(px+wx, pz*.72+wz, 1700, 5, 0, .52); det = fbm(px+wx*.6, pz*.8+wz*.6, 420, 6, 4, .56); fine = fbm(px+wx*.3, pz+wz*.3, 95, 4, 7, .55); far = np.clip(t/9000, 0, 1); fine = fine*(1-far)+.5*far; det = det*(1-far*.7)+.5*far*.7
d = big*.62+det*.29+fine*.09; cov = np.clip((d-.335)/.15, 0, 1); cov = cov*cov*(3-2*cov); thick = np.clip((d-.40)/.24, 0, 1)
e = 60.                                                                       # the lumps have an under side: whichever way a light comes from, the near flank of a lump is the brighter one
def bump(ox, oz): return (fbm(px+ox+wx, pz*.72+oz+wz, 1700, 4, 0, .52)*.62+fbm(px+ox+wx*.6, pz*.8+oz+wz*.6, 420, 4, 4, .56)*.38)
b0 = bump(0, 0); gx = (bump(e, 0)-b0)/e; gz = (bump(0, e)-b0)/e
def lit(x, z, c, k, sp, by=420.):
    qx = x-px; qz = z-pz; r2 = qx*qx+qz*qz; r = np.sqrt(r2)+1; l = k/(r2+sp*sp)*sp*sp; rel = 1+np.clip(-(gx*qx+gz*qz)/r*by, -.85, 1.6)*np.clip(r/900, 0, 1); return l[..., None]*rel[..., None]*np.array(c, f32)
L = np.zeros(dx.shape+(3,), f32)
for a in [(-120, 1500, (1., .50, .20), .150, 1900), (1500, 1900, (1., .55, .25), .075, 1700), (-2300, 1300, (1., .52, .22), .080, 1700),          # the town, from one end of the island to the other
          (-10, 0, (1., .74, .44), .070, 620),                                                                                                        # the wharves themselves
          (-7200, -8600, (1., .47, .15), .190, 1500), (-9400, -7400, (1., .52, .20), .10, 1700), (-5200, -10200, (1., .58, .28), .07, 1900),         # Texas City, and its flares
          (-26000, -52000, (1., .62, .34), .050, 17000), (1200, -2600, (.78, .88, 1.), .022, 900)]: L += lit(*a)                                      # Houston, and the yards on Pelican Island
L *= .36; body = (.20+.80*thick)[..., None]; col = L*body*np.clip(.15+1.7*det+.9*(fine-.5), .1, 2)[..., None]
col += np.array([.0105, .0135, .0200], f32)*(.55+.9*(1-thick))[..., None]*(.7+.6*big)[..., None]                                                   # what comes through from above: the moon is up there
ma, me = np.radians(150), np.radians(44); m = np.array([np.cos(me)*np.sin(ma), np.sin(me), -np.cos(me)*np.cos(ma)]); mu = np.clip(dx*m[0]+dy*m[1]+dz*m[2], -1, 1); an = np.degrees(np.arccos(mu)); thin = np.exp(-thick*2.6-cov*.5)
col += (np.array([.72, .86, 1.], f32)*(.30*np.exp(-(an/3.2)**2)+.085*np.exp(-an/7.)+.022*np.exp(-an/24.))[..., None])*(thin*(.45+1.1*det))[..., None]
sky = np.array([.0030, .0046, .0092], f32)*(1+1.6*np.exp(-S*5))[..., None]+np.array([.72, .86, 1.], f32)*(.055*np.exp(-an/9.)+.012*np.exp(-an/30.))[..., None]+np.array([1., .97, .9], f32)*(an < .30)[..., None]*1.4
st = np.zeros(dx.shape, f32); n = 2600; sy = np.arccos(rs.uniform(.12, 1, n)); sx = rs.uniform(0, W, n); mag = rs.pareto(1.6, n)*.012+.006
for a, b, c in zip(sy/np.pi*H, sx, np.minimum(mag, .35)): i, j = int(a), int(b) % W; fx, fy = b-int(b), a-i; st[i, j] += c*(1-fx)*(1-fy); st[i, (j+1) % W] += c*fx*(1-fy); st[min(H-1, i+1), j] += c*(1-fx)*fy; st[min(H-1, i+1), (j+1) % W] += c*fx*fy
sky += st[..., None]*np.array([.9, .96, 1.], f32); c = cov[..., None]; im = sky*(1-c)+col*c
# low down one looks through miles of wet air with lights in it
az = np.arctan2(dx, -dz); town = (.5+.5*np.cos(az-np.pi))**1.6; tc = np.exp(-(np.angle(np.exp(1j*(az-np.radians(-39))))/.20)**2); tc2 = np.exp(-(np.angle(np.exp(1j*(az-np.radians(-39))))/.055)**2); hou = np.exp(-(np.angle(np.exp(1j*(az-np.radians(-26))))/.55)**2); hz = np.exp(-S/.055)[..., None]; hz2 = np.exp(-S/.18)[..., None]
glow = town[..., None]*np.array([1., .53, .23], f32)*.105+tc[..., None]*np.array([1., .46, .15], f32)*.085+tc2[..., None]*np.array([1., .52, .18], f32)*.050+hou[..., None]*np.array([1., .60, .33], f32)*.060+np.array([.0135, .0150, .0190], f32)
im = im*(1-hz*.80)+glow*hz+glow*hz2*.30
im = np.where((dy < 0)[..., None], glow*.35, im); cv2.imwrite(out, im[..., ::-1].astype(f32)); l = im[:H//2]@np.array([.2126, .7152, .0722], f32); print('mean', im[:H//2].mean((0, 1)), 'percentiles', np.percentile(l, [5, 50, 95, 99.9]))
