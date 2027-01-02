# the coarse map of everything as far as one can see from a place: python3 wide.py beach
import sys, struct, json; from tiles import *
PL = {'beach': ('ne', 35807, 28545), 'sandwich': ('ne', 18001, 29122), 'school': ('ne', -43441, -41206), 'boston': ('ne', -33976, -39670), 'ash': ('ne', -68088, -27654), 'bomb': ('ne', -67115, -29333), 'bridge': ('ne', 8866, 24830), 'port': ('gx', 5220, 4613)}
def wide(k):
    fr, e, s = PL[k]; m, c = 1024, 64.; e0, s0 = e - m * c / 2, s - m * c / 2; X, Y = grid(e0, -s0, m, m, c); H = np.nan_to_num(heights(X, Y, fr, c), nan=-25.); D = np.nan_to_num(dye(X, Y, fr, c, ('B04', 'B03', 'B02', 'B08')), nan=.02); K, TH = canopy(X, Y, fr, c); print('maps', H.min(), H.max(), K.mean())
    low = np.clip((.6 - H) / .8, 0, 1); flat = np.array([.17, .145, .105])[:, None, None]; V = D[:3] * (1 - low) + flat * low; K = K * np.clip((H - 1.3) / .8, 0, 1)
    q = np.round(H.clip(-300, 3000) * 10).astype('i4'); P = [('H', pack16(q)), ('K', pack8(np.round(down(K, 2) * 15))), ('O', struct.pack('<3f', e0, s0, c))]; body = gzip.compress(struct.pack('<4sI', b'CT01', len(P)) + b''.join(struct.pack('<4sI', a.encode().ljust(4), len(v)) for a, v in P) + b''.join(v for _, v in P), 9, mtime=0)
    img = webp(np.sqrt(V.clip(0, 1)), 88); open(f'{OUT}/w_{k}.bin', 'wb').write(body); open(f'{OUT}/w_{k}.webp', 'wb').write(img); print(k, len(body) >> 10, '+', len(img) >> 10, 'kB'); cv2.imwrite('/tmp/geo/wide.jpg', cv2.imdecode(np.frombuffer(img, 'u1'), 1))
def lists():
    for fr in os.listdir(OUT):
        if os.path.isdir(f'{OUT}/{fr}'): L = sorted([int(a) - 64, int(b) - 64] for a, b in (f[:-4].split('_') for f in os.listdir(f'{OUT}/{fr}') if f.endswith('.bin'))); json.dump(L, open(f'{OUT}/{fr}/list.json', 'w'), separators=(',', ':')); print(fr, len(L), 'squares')
if __name__ == '__main__':
    for k in sys.argv[1:]: wide(k)
    lists()
