"""The pictures for the kitchen things and the bare arms: pictures.py <sandwichestime dir>  -> public/a/h/*.webp      (_n: the normal in red and green, how rough it is in blue)"""
import sys, os, cv2, numpy as np
SRC = sys.argv[1]+'/assets/'; T = SRC+'house/tex/'; H = SRC+'hands/'; OUT = 'public/a/h/'
def rd(p, s=None, gray=False): a = cv2.imread(p, cv2.IMREAD_GRAYSCALE if gray else cv2.IMREAD_UNCHANGED); assert a is not None, p; return a if not s else cv2.resize(a, (s, int(round(a.shape[0]*s/a.shape[1]))), interpolation=cv2.INTER_AREA)
def wr(n, a, q=82): cv2.imwrite(f'{OUT}{n}.webp', a, [cv2.IMWRITE_WEBP_QUALITY, q]); print(n, a.shape, os.path.getsize(f'{OUT}{n}.webp')//1024, 'KB')
def nr(n, normal, rough, s, q=86): a = rd(normal, s)[..., :3]; b = np.full(a.shape[:2], int(rough*255), np.uint8) if isinstance(rough, float) else cv2.resize(rd(rough, None, True), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA); wr(n, np.dstack([b, a[..., 1], a[..., 2]]), q)
for i in range(1, 6): wr(f'skin{i}', rd(f'{H}skin_tone{i}.jpg', 1024))
nr('skin_n', H+'skin_n.jpg', H+'skin_r.jpg', 1024)
wr('bread', rd(T+'bread.jpg', 1024)); nr('bread_n', T+'bread_n.jpg', .92, 1024); wr('crust', rd(T+'crust.jpg', 512)); nr('crust_n', T+'crust_n.jpg', .58, 512); wr('label_pb', rd(T+'label_pb.jpg', 1024)); wr('label_jelly', rd(T+'label_jelly.jpg', 1024)); wr('label_bag', rd(T+'label_bag.webp', 1024)); wr('gingham', rd(T+'gingham.jpg', 512)); nr('gingham_n', T+'gingham_n.jpg', .95, 512); wr('plate', rd(T+'plate.jpg', 512)); nr('spread_n', T+'spread_n.jpg', .30, 512); wr('shirt', rd(T+'shirt.jpg', 512)); nr('linen_n', T+'linen_n.jpg', .90, 512)
