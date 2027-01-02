# reads back what tiles.py has written: mosaic(fr, i0, i1, j0, j1) -> dict of arrays, 8 m (H) and 16 m (K, S, M), 32 m (F, Q)
import gzip, struct, numpy as np, os
OUT = '/home/claude/betamax3000/public/a/c'
def un16(b, n):
    b = np.frombuffer(b, 'u1'); N = n * n; v = b[:N].astype('i4') | b[N:2 * N].astype('i4') << 8; d = (v >> 1) ^ -(v & 1); d = d.reshape(n, n); return np.cumsum(np.cumsum(d, 0), 1).astype('i2') if False else _un(d)
def _un(d):      # q[j,i] = q[j,i-1] + q[j-1,i] - q[j-1,i-1] + d ; first row from the left, first column from above
    return np.cumsum(np.cumsum(d, 1), 0)
def un8(b, n):
    d = np.frombuffer(b, 'u1').astype('i4').reshape(n, n).copy(); c = np.cumsum(d[:, 0]) ; d[:, 0] = c; return np.cumsum(d, 1) & 255
def tile(fr, i, j):
    f = f'{OUT}/{fr}/{i + 64}_{j + 64}.bin'
    if not os.path.exists(f): return None
    b = gzip.decompress(open(f, 'rb').read()); n = struct.unpack('<I', b[4:8])[0]; p = 8 + n * 8; o = {}
    for k in range(n): a, l = struct.unpack('<4sI', b[8 + k * 8:16 + k * 8]); o[a.decode().strip()] = b[p:p + l]; p += l
    return o
N = dict(H=512, P=512, K=256, F=128, Q=128, S=256, M=256)
def mosaic(fr, i0, i1, j0, j1, keys=('H', 'K', 'M', 'P')):
    R = {k: np.zeros(((j1 - j0) * N[k], (i1 - i0) * N[k]), 'f4') for k in keys}
    for j in range(j0, j1):
        for i in range(i0, i1):
            t = tile(fr, i, j)
            if t is None: continue
            for k in keys: n = N[k]; a = un16(t[k], n) * .1 if k == 'H' else un8(t[k], n); R[k][(j - j0) * n:(j - j0 + 1) * n, (i - i0) * n:(i - i0 + 1) * n] = a
    return R
