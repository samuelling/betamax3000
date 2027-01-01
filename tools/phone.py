"""The pictures for phones: smaller, and in the form a phone's graphics chip reads directly (ASTC). They take a fifth of the memory, need no
unpacking, and come with their small copies ready-made. Everything goes into a few bundles, public/a/m/*.bin, with a table of contents, index.json:
name: [bundle, first byte, width, height, copies, block, layers].
usage: tools/phone.py            (pip install astc-encoder-py; about ten minutes)
       tools/phone.py sky arms   (only the bundles whose names begin so; the others stay as they are)
       tools/phone.py =plants_b  (that picture alone, written over its old self where it lies)"""
import json, os, re, sys, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image
from astc_encoder import ASTCConfig, ASTCContext, ASTCImage, ASTCSwizzle, ASTCProfile, ASTCType, ASTCConfigFlags
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'a'); OUT = os.path.join(R, 'm'); EXH = int(os.environ.get('EFFORT', 98))
srgb = lambda k: bool(re.search(r'_b$|A$', k)) and not k.startswith('fx')
def path(f): return os.path.join(R, f if f.startswith('x/') or f.startswith('m_/') else 't/'+f)
def read(f, mode='RGBA'): return np.array(Image.open(path(f)).convert(mode))
TO = np.array([(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4) for v in np.arange(256)/255], np.float32)
def back(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x*12.92, 1.055*x**(1/2.4)-.055)
def copies(a, w, h, s):
    """the picture at w x h and every half of it down to one pixel; colours are averaged as light, not as numbers"""
    f = a.astype(np.float32)/255
    if s: f[..., :3] = TO[a[..., :3]]
    o = []; n = int(np.log2(max(w, h)))+1
    for i in range(n):
        W, H = max(1, w >> i), max(1, h >> i); f = f if f.shape[1::-1] == (W, H) else cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA); g = f.copy()
        if s: g[..., :3] = back(g[..., :3])
        o.append(np.round(np.clip(g, 0, 1)*255).astype(np.uint8))
    return o
def pack(a, b, s, n):
    c = ASTCConfig(ASTCProfile.LDR_SRGB if s else ASTCProfile.LDR, b, b, 1, EXH, ASTCConfigFlags(0))
    if n: c.cw_b_weight = .8
    h, w = a.shape[:2]; return ASTCContext(c, 1).compress(ASTCImage(ASTCType.U8, w, h, 1, a.tobytes()), ASTCSwizzle.from_str('RGBA'))
def one(job):
    """a picture, or a stack of them, into bytes: small copy after small copy, the layers of each one behind the other"""
    k, src, size, b = job; L = src() if callable(src) else layers(src); h, w = L[0].shape[:2]; q = min(1, size/(w if len(L) > 1 else max(w, h))); w, h = round(w*q), round(h*q); s = srgb(k); M = [copies(a, w, h, s) for a in L]; d = b''.join(pack(m[i], b, s, bool(re.search(r'_n$|N$', k))) for i in range(len(M[0])) for m in M); return k, w, h, len(M[0]), b, len(L), d
def layers(s):
    if s[0] == 'one': return [read(s[1])]
    if s[0] == 'ground':                                             # colour with the height behind it; slope and roughness with the wetness behind them
        a, n, g = read(s[1]), read(s[2]), read(s[3]); x = a if s[4] == 'A' else n; x[..., 3] = g[..., 0 if s[4] == 'A' else 1]; W = x.shape[1]; return [x[i:i+W] for i in range(0, x.shape[0], W)]
    if s[0] == 'fx': return [read(f'fx_{n}_{s[1]}.jpg') for n in ('fireball', 'burst', 'dirt', 'splash', 'puff', 'flame', 'plume')]+[np.array(Image.open(os.path.join(R, '..', '..', 'tools', 'fx', 'sheet.png')).convert('RGBA')) if s[1] == 'a' else np.full((1536, 1536, 4), 190, np.uint8)]
def rule(k, f):
    m = max(Image.open(path(f)).size)
    if re.match(r'man_|face_', k): return 1024, 5
    if k == 'camo': return 512, 5
    if re.match(r'glove|sleeve|at4|plants|pines|m7|holo|w_', k): return 1024, 6
    if re.match(r'tile_|shingle|roof|clap|brick|shell', k) and m > 512: return 1024, 8
    if k == 'lcac_ao': return 1024, 8
    return 512, 6 if m > 512 else 8
def jobs():
    L = json.load(open(R+'/textures.json')); o = {}; lv = open(os.path.join(R, '..', '..', 'src', 'levels.js')).read(); add = lambda g, k, s, z, b: o.setdefault(g, []).append((k, s, z, b))
    for k, f in L.items():
        if k not in ('ground_a', 'ground_n', 'ground_h', 'gi') and not k.startswith('fx_'): add('base', k, ('one', f), *rule(k, f))
    for k, f in (('pines_b', 'x/pines_b.webp'), ('pines_n', 'x/pines_n.jpg')): add('pines', k, ('one', f), 1024, 6)
    for f in sorted(os.listdir(R+'/x')):
        m = re.match(r'(.+)_([bn])\.(webp|jpg)$', f)
        if m and not re.match(r'pines|w_|ld_|g2|gp_', f): add('t_'+m[1], f'tile_{m[1]}_{m[2]}', ('one', 'x/'+f), 1024, 8)
        if m and f.startswith('w_'): add('arms', m[1]+'_'+m[2], ('one', 'x/'+f), 1024, 6)
        m = re.match(r'sky_(\w+)\.jpg$', f)
        if m: add('sky_'+m[1], 'sky_'+m[1], ('one', 'x/'+f), 4096, 5)
    add('sky', 'sky', ('one', 'sky.jpg'), 4096, 5); g = lambda c: L.get('ground_'+c, f'ground_{c}.jpg')
    for s in 'AN': add('ground', 'ground'+s, ('ground', g('a'), g('n'), g('h'), s), 1024, 6); [add(q, q+s, ('ground', f'x/{q}_a.webp', f'x/{q}_n.webp', f'x/{q}_h.webp', s), 1024, 6) for q in ('g2', 'gp')]
    for s in 'la': add('fx', 'fx'+s.upper()+'_', ('fx', s), 768, 5)
    return o
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); ix = OUT+'/index.json'; T = json.load(open(ix)) if os.path.exists(ix) else {}; J = jobs(); want = [a for a in sys.argv[1:] if a[0] != '=']; single = [a[1:] for a in sys.argv[1:] if a[0] == '=']
    if single:
        with Pool(int(os.environ.get('P', 2))) as pool:
            for k, w, h, m, b, l, d in pool.imap(one, [j for js in J.values() for j in js if j[0] in single], 1):
                g, at, *was = T[k]; assert was == [w, h, m, b, l], (k, was, [w, h, m, b, l]); fd = open(f'{OUT}/{g}.bin', 'r+b'); fd.seek(at); fd.write(d); fd.close(); print(k, 'in', g, len(d)//1024, 'KB', flush=True)
        if not want: sys.exit()
    with Pool(int(os.environ.get('P', 2))) as pool:
        for g, js in J.items():
            if want and not any(g.startswith(w) for w in want): continue
            for k in [k for k, v in T.items() if re.fullmatch(re.escape(g)+r'(\d+)?', v[0])]: del T[k]
            for f in os.listdir(OUT):
                if re.fullmatch(re.escape(g)+r'(\d+)?\.bin', f): os.unlink(os.path.join(OUT, f))
            buf, n, tot = bytearray(), 0, 0; nm = lambda: f'{g}{n}' if g == 'base' or n else g
            for k, w, h, m, b, l, d in pool.imap(one, js, 1):
                if len(buf) > 5e6: open(f'{OUT}/{nm()}.bin', 'wb').write(buf); tot += len(buf); n += 1; buf = bytearray()
                T[k] = [nm(), len(buf), w, h, m, b, l]; buf += d
            open(f'{OUT}/{nm()}.bin', 'wb').write(buf); tot += len(buf); print(g, len(js), 'pictures', f'{tot/1e6:.1f} MB', flush=True); json.dump(T, open(ix, 'w'), separators=(',', ':'))
