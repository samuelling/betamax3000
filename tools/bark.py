# The bark of oak, maple and elm: a scan with real depth (ambientCG Bark001, CC0, levelled for the World Edition of Orders of Magnitude so that one does not see where it comes again).
# x/mbark_b.webp: the colour; x/mbark_n.webp: how far out it stands. Which way it lies the shader works out from that, and it looks into it at an angle (assets.js, M_mbark).
# python3 tools/bark.py <folder m of the World Edition>
import sys, os, numpy as np, cv2
M = sys.argv[1]; OUT = 'public/a/x/'; S = 1024; c = cv2.imread(f'{M}/b_deep.webp')[..., ::-1].astype('f4') / 255; c = c * c; h = cv2.imread(f'{M}/b_deep_h.webp', 0).astype('f4') / 255
blur = lambda a, s: cv2.GaussianBlur(np.tile(a, (3, 3) + (1,) * (a.ndim - 2)), (0, 0), s)[S:2 * S, S:2 * S]
h = .6 * h + .4 * blur(h, 1.3); g = c.mean(-1, keepdims=True); c = g + (c - g) * .8      # (its greens are the scan's own tree)
c *= .150 / c.mean(); cav = np.clip((h - blur(h, 14)) * 1.5 + .5, 0, 1); c = c * (.60 + .55 * cav[..., None]) * np.array([1.03, 1., .94], 'f4'); c *= .150 / c.mean()
srgb = lambda l: np.where(l < .0031308, l * 12.92, 1.055 * np.clip(l, 1e-6, None) ** (1 / 2.4) - .055)
cv2.imwrite(OUT + 'mbark_b.webp', (np.clip(srgb(c), 0, 1) * 255 + .5).astype('u1')[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 80]); cv2.imwrite(OUT + 'mbark_n.webp', np.dstack([h * 255] * 3).clip(0, 255).astype('u1'), [cv2.IMWRITE_WEBP_QUALITY, 70])
print([os.path.getsize(OUT + f) >> 10 for f in ('mbark_b.webp', 'mbark_n.webp')], 'kB, mean', c.mean((0, 1)).round(3), 'height', np.percentile(h, [1, 10, 50, 90, 99]).round(2))
