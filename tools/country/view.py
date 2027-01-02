# draws the real country in the set's own frame: view.py place e s turn up half out [hg.json box...]
import sys, json, math, cv2; from sq import *; from common import *; from vec import pull, lines, streets, houses
from scipy.ndimage import map_coordinates
T = 4096
def view(fr, e, s, deg, up, half, out, box=None, n=900, hs=True, labels=True):
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); g = (np.arange(n) + .5) / n * 2 * half - half; X, Z = np.meshgrid(g, g); E = e + X * ca + Z * sa; S = s + Z * ca - X * sa
    i0, i1, j0, j1 = int(E.min() // T), int(E.max() // T) + 1, int(S.min() // T), int(S.max() // T) + 1; R = mosaic(fr, i0, i1, j0, j1)
    at = lambda A, c: map_coordinates(A, [(S - j0 * T) / c - .5, (E - i0 * T) / c - .5], order=1, mode='nearest')
    H = at(R['H'], 8) + up; K = at(R['K'], 16) / 15; M = at(R['M'], 16) / 15; P = at(R['P'], 8)
    gy, gx = np.gradient(H, 2 * half / n); sh = np.clip(.75 + (-gx - gy) * 2.2, .3, 1.3)[..., None]; C = np.array([150, 190, 200.]) * np.ones((n, n, 1)); C = C * (1 - K[..., None]) + np.array([70, 120, 70.]) * K[..., None]; C = C * (1 - M[..., None] * .8) + np.array([90, 190, 220.]) * M[..., None] * .8; C = C * sh
    w = H < 0; C[w] = np.array([190, 120, 60]) * np.clip(1 + H[w][:, None] / 12, .35, 1); C[P > 129] = [220, 150, 70]; C = np.ascontiguousarray(C.clip(0, 255).astype('u1'))
    def px(p): d = np.asarray(p)[:, :2] - [e, s]; x = d[:, 0] * ca - d[:, 1] * sa; z = d[:, 0] * sa + d[:, 1] * ca; return np.round((np.column_stack([x, z]) + half) / (2 * half) * n * 16).astype('i4')
    r = half * 1.5; 
    for k, hw, b, p in streets(fr, e - r, s - r, e + r, s + r): cv2.polylines(C, [px(p)], False, (40, 40, 230) if k < 4 else (30, 30, 30) if k < 6 else (90, 90, 90) if k < 8 else (200, 60, 200) if k == 10 else (160, 160, 160), 2 if k < 5 else 1, cv2.LINE_AA, 4)
    if hs:
        for h in houses(fr, e - r, s - r, e + r, s + r)[0]:
            u = np.array([-math.sin(h[4]), math.cos(h[4])]); v = np.array([-u[1], u[0]]); c = np.array(h[:2]); cv2.fillPoly(C, [px([c + u * h[3] * a_ + v * h[2] * b_ for a_, b_ in ((1, 1), (-1, 1), (-1, -1), (1, -1))])], (255, 255, 255) if h[7] != 1 else (200, 160, 255), cv2.LINE_AA, 4)
    if box: x0, x1, z0, z1 = box; f = lambda x, z: (int((x + half) / (2 * half) * n), int((z + half) / (2 * half) * n)); cv2.rectangle(C, f(x0, z0), f(x1, z1), (0, 255, 255), 1); cv2.line(C, f(0, -10), f(0, 10), (0, 255, 255), 1); cv2.line(C, f(-10, 0), f(10, 0), (0, 255, 255), 1)
    cv2.imwrite(out, C); return H, K, M
if __name__ == '__main__':
    fr, e, s, d, up, half, out = sys.argv[1], *map(float, sys.argv[2:7]), sys.argv[7]; box = list(map(float, sys.argv[8].split(','))) if len(sys.argv) > 8 else None; H, K, M = view(fr, e, s, d, up, half, out, box); n = H.shape[0]
    for z in np.linspace(-half, half, 17): j = min(n - 1, int((z + half) / (2 * half) * n)); print('%6.0f' % z, np.round(H[j, ::n // 16], 1))
