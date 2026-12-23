# Fetches Poly Haven textures (CC0) for the later tapes. python3 tools/tex.py tile <id> [<id> ...]  ->  public/a/x/<id>_b.webp, _n.webp (normal x, y, roughness)
#                                                        python3 tools/tex.py ground <name> <id or -N for layer N of the beach stack> ...  ->  <name>_a, _n, _h (one tall strip each)
import sys, os, json, subprocess, concurrent.futures as cf, numpy as np, cv2
OUT = 'public/a/x/'; os.makedirs(OUT, exist_ok=True); os.makedirs('work/tx', exist_ok=True)
def get(u, f):
    if not os.path.exists(f): subprocess.check_call(['curl', '-sS', '--fail', '--retry', '3', '-m', '120', '-o', f, u])
def fetch(k, res='1k'):
    get(f'https://api.polyhaven.com/files/{k}', f'work/tx/{k}.json'); d = json.load(open(f'work/tx/{k}.json')); o = {}
    for n, w in (('b', ('Diffuse', 'diffuse', 'col', 'coll1', 'col1', 'col_1', 'col_01', 'col_02', 'col_03', 'coll_01')), ('n', ('nor_gl',)), ('arm', ('arm',)), ('r', ('Rough',)), ('ao', ('AO',)), ('h', ('Displacement',))):
        m = next((d[x] for x in w if x in d), None)
        if m: f = f'work/tx/{k}_{n}_{res}.jpg'; get(m[res]['jpg']['url'], f); o[n] = cv2.imread(f)
    return o
def rn(o, S):                                                             # -> normal.x, normal.y, roughness ; ao
    f = lambda i: cv2.resize(i, (S, S), interpolation=cv2.INTER_AREA); n = f(o['n']); arm = f(o['arm']) if 'arm' in o else None; r = arm[..., 1] if arm is not None else f(o['r'])[..., 1]; ao = arm[..., 2] if arm is not None else f(o['ao'])[..., 1] if 'ao' in o else np.full((S, S), 255, np.uint8); return np.dstack([r, n[..., 1], n[..., 2]]), ao
def tile(k, S=1024):
    if ':' in k: k, S = k.split(':'); S = int(S)
    o = fetch(k); n, _ = rn(o, S); cv2.imwrite(OUT + k + '_b.webp', cv2.resize(o['b'], (S, S), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 80]); cv2.imwrite(OUT + k + '_n.webp', n, [cv2.IMWRITE_WEBP_QUALITY, 82]); return k, os.path.getsize(OUT + k + '_b.webp') // 1024, os.path.getsize(OUT + k + '_n.webp') // 1024
if sys.argv[1] == 'tile':
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(tile, sys.argv[2:]): print(*r)
else:
    S = 1024; A, N, H = [], [], []; base = {q: cv2.imread(f'public/a/t/ground_{q}.jpg') for q in 'anh'}
    for k in sys.argv[3:]:
        if k[0] == '-': i = int(k[1:]); A.append(base['a'][i * S:(i + 1) * S]); N.append(base['n'][i * S:(i + 1) * S]); H.append(base['h'][i * S:(i + 1) * S]); continue
        o = fetch(k); n, ao = rn(o, S); h = cv2.resize(o['h'], (S, S), interpolation=cv2.INTER_AREA)[..., 1] if 'h' in o else np.full((S, S), 128, np.uint8); lo, hi = np.percentile(h, 1), np.percentile(h, 99); h = np.clip((h.astype(np.float32) - lo) / max(hi - lo, 1) * 255, 0, 255).astype(np.uint8); A.append(cv2.resize(o['b'], (S, S), interpolation=cv2.INTER_AREA)); N.append(n); H.append(np.dstack([ao, ao, h]))
    for q, l in (('a', A), ('n', N), ('h', H)): f = f'{OUT}{sys.argv[2]}_{q}.webp'; cv2.imwrite(f, np.vstack(l), [cv2.IMWRITE_WEBP_QUALITY, 80 if q != 'h' else 70]); print(f, os.path.getsize(f) // 1024, 'KB', len(l), 'layers')
