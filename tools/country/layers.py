# what the public maps say about any square of our frame
from common import *
S2 = {'ne': [('19/T/DG', 'S2B_19TDG_20261025_0_L2A'), ('19/T/CG', 'S2B_19TCG_20261025_0_L2A'), ('19/T/CH', 'S2B_19TCH_20261025_0_L2A'), ('19/T/DH', 'S2B_19TDH_20261025_0_L2A'), ('19/T/BG', 'S2B_19TBG_20261025_0_L2A'), ('18/T/YM', 'S2B_18TYM_20261025_0_L2A')], 'gx': [('15/R/UN', 'S2A_15RUN_20251031_0_L2A'), ('15/R/TN', 'S2A_15RTN_20251031_0_L2A')]}
def dye(X, Y, fr, cell, bands=('B04', 'B03', 'B02', 'B08')):    # what share of the light the ground sends back: red, green, blue, near infrared. One clear day in October
    out = np.full((len(bands), *X.shape), np.nan, 'f4')
    for p, s in S2[fr]:
        if np.isfinite(out[0]).all(): break
        ym = s.split('_')[2]; b = f'/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/{p}/{ym[:4]}/{int(ym[4:6])}/{s}/'
        try: a = np.stack([read(b + k + '.tif', X, Y, fr, cell, fill=0, inter=cv2.INTER_CUBIC) for k in bands])
        except Exception as e: print('no', s, str(e)[:100]); continue
        ok = np.isfinite(a).all(0) & (a > 1).all(0); out = np.where(np.isfinite(out), out, np.where(ok, a / 1e4, np.nan))
    return out
def ned(X, Y, fr, cell):        # bare ground of the whole country, 10 m (USGS)
    lo, la = tf(fr).transform(X, Y); out = np.full(X.shape, np.nan, 'f4')
    for n in range(math.ceil(la.min()), math.ceil(la.max()) + 1):
        for w in range(math.floor(lo.min()), math.floor(lo.max()) + 1):
            u = f'/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n{n:02d}w{-w:03d}/USGS_13_n{n:02d}w{-w:03d}.tif'
            try: a = read(u, X, Y, fr, cell)
            except Exception as e: print('no', u[-24:], str(e)[:80]); continue
            out = np.where(np.isfinite(out), out, a)
    return out
def heights(X, Y, fr, cell):
    a = cudem(X, Y, fr, cell); m = ~np.isfinite(a)
    if m.any():
        b = ned(X, Y, fr, cell)
        if (~m).any():          # the two meet softly
            d = cv2.distanceTransform((~m).astype('u1'), cv2.DIST_L2, 5) * cell; w = np.clip(d / 200, 0, 1); a = np.where(m, b, np.where(np.isfinite(b), a * w + b * (1 - w), a))
        else: a = b
    return a
def qk(x, y, z): return ''.join(str((x >> i & 1) + 2 * (y >> i & 1)) for i in range(z - 1, -1, -1))
def canopy(X, Y, fr, cell):     # how closely trees stand (0..1) and how high they are (m): Meta and WRI, 10 m
    lo, la = tf(fr, 'EPSG:4326').transform(X, Y); n = 128; tx = (lo + 180) / 360 * n; s = np.sin(np.radians(la)); ty = (.5 - np.log((1 + s) / (1 - s)) / (4 * math.pi)) * n; B = '/vsicurl/https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3_10m_'; C = np.zeros(X.shape, 'f4'); H = np.zeros(X.shape, 'f4')
    for j in range(int(ty.min()), int(ty.max()) + 1):
        for i in range(int(tx.min()), int(tx.max()) + 1):
            q = qk(i, j, 7)
            try: a, b = read(B + f'mean/chm/{q}.tif', X, Y, fr, cell), read(B + f'p95/chm/{q}.tif', X, Y, fr, cell)
            except Exception as e: print('no trees', q, str(e)[:80]); continue
            a = np.nan_to_num(a); b = np.nan_to_num(b); a[a > 200] = 0; b[b > 200] = 0; c = np.where(b >= 3, np.clip(a / (.70 * np.maximum(b, 4)), 0, 1), 0); C = np.maximum(C, c); H = np.maximum(H, b)
    return C, H
WC = [10, 20, 30, 40, 50, 60, 80, 90]
def cover(X, Y, fr, cell):      # shares of: trees, shrubs, grass, fields, built, bare, water, marsh (ESA, 10 m)
    lo, la = tf(fr, 'EPSG:4326').transform(X, Y); out = np.zeros((len(WC), *X.shape), 'f4')
    for a0 in range(math.floor(la.min() / 3) * 3, math.floor(la.max() / 3) * 3 + 1, 3):
        for o0 in range(math.floor(lo.min() / 3) * 3, math.floor(lo.max() / 3) * 3 + 1, 3):
            u = f"/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{'N' if a0 >= 0 else 'S'}{abs(a0):02d}{'E' if o0 >= 0 else 'W'}{abs(o0):03d}_Map.tif"
            with rasterio.open(u) as d:
                x, y = tf(fr, d.crs).transform(X, Y); T = ~d.transform; c = T.a * x + T.c; r = T.e * y + T.f; c0, c1, r0, r1 = int(c.min()) - 3, int(c.max()) + 4, int(r.min()) - 3, int(r.max()) + 4; A = d.read(1, window=Window(c0, r0, c1 - c0, r1 - r0), boundless=True, fill_value=0)
            mx = (c - c0 - .5).astype('f4'); my = (r - r0 - .5).astype('f4'); k = max(1, cell / 9.3)
            for i, v in enumerate(WC):
                m = (A == v).astype('f4')
                if m.any(): out[i] += cv2.remap(cv2.GaussianBlur(m, (0, 0), .5 * k) if k > 1.1 else m, mx, my, cv2.INTER_LINEAR)
    return out
