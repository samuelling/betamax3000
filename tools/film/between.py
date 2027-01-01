"""between.py <folder of a shot>: the frames that were left out (shoot.mjs, STEP=2), each from its two neighbours. Good for a camera that hardly moves"""
import sys, glob, os, cv2, numpy as np
D = sys.argv[1]; L = sorted(int(os.path.basename(f)[:4]) for f in glob.glob(D+'/*.jpg') if os.path.getmtime(f) >= float(os.environ.get('SINCE', 0)))
for a, b in zip(L, L[1:]):
    if b-a < 2: continue
    p, q = (cv2.imread(f'{D}/{i:04d}.jpg') for i in (a, b)); f = cv2.calcOpticalFlowFarneback(*(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (p, q)), None, .5, 4, 21, 3, 7, 1.5, 0); h, w = f.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    for i in range(a+1, b): u = (i-a)/(b-a); m = lambda im, k: cv2.remap(im, X+f[..., 0]*k, Y+f[..., 1]*k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); cv2.imwrite(f'{D}/{i:04d}.jpg', np.clip(m(p, -u)*(1-u)+m(q, 1-u)*u, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
print(D, len(L), 'shot')
