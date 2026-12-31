from common import *; from scipy.ndimage import map_coordinates, gaussian_filter; from scipy.optimize import minimize
H = np.load('may4.npy'); n = H.shape[0]; c = 4; cx, cy = back('ne').transform(-70.2205, 41.7425); ex0, ny1 = cx - n * c / 2, cy + n * c / 2
real = lambda E, N: map_coordinates(H, [(ny1 - N) / c - .5, (E - ex0) / c - .5], order=1, mode='nearest')
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def setH(x, z):
    t = np.clip((-60 - z) / 260, 0, 1); a = .30 - .80 * t - np.maximum(0, -330 - z) * .022 - 3.2 * ss(-268, -304, z)
    a = np.where(z < -268, a, a); b = .30 + (2.05 - .30) * ss(-60, 5, z); d = 2.05 + 1.2 * ss(5, 70, z); h = np.where(z <= -60, a, np.where(z <= 5, b, d)); h = h + 4.9 * np.exp(-((z - 34) / np.where(z < 34, 12, 14)) ** 2) * .85; return np.where(z > 114, 3.3 + 1.5 * ss(140, 200, z), h)
zz = np.arange(-440, 201, 8.); xx = np.arange(-320, 321, 16.); P = np.concatenate([np.stack([np.full_like(zz, -320), zz], 1), np.stack([np.full_like(zz, 320), zz], 1), np.stack([xx, np.full_like(xx, 200)], 1), np.stack([xx, np.full_like(xx, -440)], 1)]); S = setH(P[:, 0], P[:, 1]); wt = np.where((P[:, 1] > -120) & (P[:, 1] < 80), 2.5, 1.)
def err(p, full=False):
    a, e, m, L = p; ca, sa = math.cos(a), math.sin(a); E = e + P[:, 0] * ca + P[:, 1] * sa; N = m + P[:, 0] * sa - P[:, 1] * ca; r = real(E, N) + L; d = r - S; return (d if full else (np.minimum(np.abs(d), 3) * wt).sum() / wt.sum())
best = []
for L in (.8, 1.0, 1.2, 1.4):
    for a in np.radians(np.arange(8, 40, 2)):
        for u in range(-500, 1500, 60):       # along the shore
            for v in range(-260, 261, 20):     # across it
                e = cx + u * math.cos(math.radians(24)) - v * math.sin(math.radians(24)); m = cy + u * math.sin(math.radians(24)) + v * math.cos(math.radians(24)); best.append((err((a, e, m, L)), a, e, m, L))
best.sort(key=lambda q: q[0]); out = []
for q in best[:40]:
    r = minimize(err, q[1:], method='Nelder-Mead', options=dict(xatol=.01, fatol=1e-4, maxiter=600)); out.append((r.fun, *r.x))
out.sort(); inv = tf('ne')
for q in out[:8]: lo, la = inv.transform(q[2], q[3]); print('err %.3f  turn %.2f°  E %.1f N %.1f  sea +%.2f  = %.5f %.5f  from centre of the real beach %.0f m' % (q[0], math.degrees(q[1]), q[2], q[3], q[4], la, lo, math.hypot(q[2] - back('ne').transform(-70.21757, 41.7416)[0], q[3] - back('ne').transform(-70.21757, 41.7416)[1])))
print('---- low tide')
for L in (.8, 1.0, 1.2):
    b = min((minimize(lambda p: err((p[0], p[1], p[2], L)), q[1:4], method='Nelder-Mead', options=dict(xatol=.01, fatol=1e-4, maxiter=600)) for q in best[:30]), key=lambda r: r.fun); a, e, m = b.x; lo, la = inv.transform(e, m); print('L', L, 'err %.3f turn %.2f E %.1f N %.1f %.5f %.5f' % (b.fun, math.degrees(a), e, m, la, lo)); d = err((a, e, m, L), True); k = len(zz)
    print(' west edge', ' '.join('%d:%.1f/%.1f' % (z, s + q, s) for z, s, q in list(zip(zz, S[:k], d[:k]))[::6])); print(' east edge', ' '.join('%d:%.1f/%.1f' % (z, s + q, s) for z, s, q in list(zip(zz, S[k:2 * k], d[k:2 * k]))[::6])); print(' south edge', ' '.join('%d:%.1f/%.1f' % (z, s + q, s) for z, s, q in list(zip(xx, S[2 * k:], d[2 * k:]))[:len(xx)][::4])); print(' north edge', ' '.join('%d:%.1f/%.1f' % (z, s + q, s) for z, s, q in list(zip(xx, S[2 * k + len(xx):], d[2 * k + len(xx):]))[::4]))
