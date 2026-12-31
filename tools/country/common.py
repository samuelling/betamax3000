import os, math, numpy as np
os.environ.setdefault('CURL_CA_BUNDLE', os.path.expanduser('~/.ccr/ca-bundle.crt')); os.environ.setdefault('GDAL_HTTP_CAINFO', os.path.expanduser('~/.ccr/ca-bundle.crt'))
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', VSI_CACHE='TRUE', GDAL_HTTP_MAX_RETRY='6', GDAL_HTTP_RETRY_DELAY='1', AWS_NO_SIGN_REQUEST='YES', GDAL_CACHEMAX='256')
import rasterio, warnings; from rasterio.windows import Window; from rasterio.enums import Resampling; import cv2; from pyproj import Transformer, CRS; warnings.filterwarnings('ignore')
# one flat frame for all of New England: metres east and north of 42 N 70.65 W (and one for Galveston Bay)
FR = {'ne': '+proj=tmerc +lat_0=42 +lon_0=-70.65 +k=1 +x_0=0 +y_0=0 +datum=NAD83 +units=m +no_defs', 'gx': '+proj=tmerc +lat_0=29.35 +lon_0=-94.85 +k=1 +x_0=0 +y_0=0 +datum=NAD83 +units=m +no_defs'}
def tf(fr, crs='EPSG:4269'): return Transformer.from_crs(CRS.from_proj4(FR[fr]), CRS.from_user_input(crs), always_xy=True)
def back(fr, crs='EPSG:4269'): return Transformer.from_crs(CRS.from_user_input(crs), CRS.from_proj4(FR[fr]), always_xy=True)
def grid(x0, y1, n, m, c):      # the middles of cells: x0 the left edge, y1 the TOP edge (north), n across, m down, c metres
    return np.meshgrid(x0 + (np.arange(n) + .5) * c, y1 - (np.arange(m) + .5) * c)
def read(src, X, Y, fr, cell, res=Resampling.bilinear, fill=np.nan, inter=cv2.INTER_LINEAR, band=1):   # any raster, at the places X, Y of our frame, averaged over a cell of ours
    with rasterio.open(src) as d:
        x, y = tf(fr, d.crs).transform(X, Y); T = ~d.transform; c = T.a * x + T.b * y + T.c; r = T.d * x + T.e * y + T.f; px = max(1e-6, abs(np.median(np.diff(c, axis=1)))) if c.shape[1] > 1 else 1
        f = max(1, px / 2); c0, c1, r0, r1 = c.min() - 4 * f, c.max() + 4 * f, r.min() - 4 * f, r.max() + 4 * f; w = Window(c0, r0, c1 - c0, r1 - r0); sh = (max(2, int(round((r1 - r0) / f))), max(2, int(round((c1 - c0) / f))))
        bands = [band] if isinstance(band, int) else list(band); nd = d.nodata; a = d.read(bands, window=w, out_shape=(len(bands), *sh), boundless=True, fill_value=nd if nd is not None else 0, resampling=res).astype('f4')
    if nd is not None: a[a == np.float32(nd)] = np.nan
    a[~np.isfinite(a)] = np.nan
    mx = ((c - c0) * sh[1] / (c1 - c0) - .5).astype('f4'); my = ((r - r0) * sh[0] / (r1 - r0) - .5).astype('f4'); out = []
    for b in a:
        ok = np.isfinite(b).astype('f4'); v = cv2.remap(np.nan_to_num(b), mx, my, inter, borderMode=cv2.BORDER_CONSTANT); k = cv2.remap(ok, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); out.append(np.where(k > .5, v / np.maximum(k, 1e-3) if inter == cv2.INTER_LINEAR else v, np.nan))
    return out[0] if isinstance(band, int) else np.stack(out)
URLS = [l.strip().replace('https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/', '/vsicurl/https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/') for l in open('/home/claude/geo/urls.txt') if l.strip().endswith('.tif')]
import re
def cudem(X, Y, fr, cell):      # coast and sea floor, NOAA's ninth of a second
    lo, la = tf(fr).transform(X, Y); out = np.full(X.shape, np.nan, 'f4')
    for u in URLS:
        m = re.search(r'n(\d+)[xX](\d+)_w(\d+)[xX](\d+)', u); n = int(m[1]) + int(m[2]) / 100; w = -(int(m[3]) + int(m[4]) / 100)
        if la.max() < n - .25 - 1e-3 or la.min() > n + 1e-3 or lo.max() < w - 1e-3 or lo.min() > w + .25 + 1e-3: continue
        try: a = read(u, X, Y, fr, cell)
        except Exception as e: print('no', u.split('/')[-1], str(e)[:80]); continue
        out = np.where(np.isfinite(out), out, a)
    return out
