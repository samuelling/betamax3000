"""Finds the lines in the acted takes by listening to them, and checks the cut lines the same way.
Needs the Parakeet model for sherpa-onnx (sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8, Apache-2.0 / CC-BY-4.0).
usage: listen.py <model dir> takes <dir with status *.json and the takes' mp3>   -> <id>.spans.json: [start, end] of every line of the prompt
       listen.py <model dir> check <dir> [take name part or key …]              says which cut lines are not what the script says"""
import sys, glob, json, os, re, subprocess, numpy as np, sherpa_onnx
SR = 16000
def ear(d):
    g = lambda n: glob.glob(f'{d}/{n}*.onnx')[0]; return sherpa_onnx.OfflineRecognizer.from_transducer(encoder=g('encoder'), decoder=g('decoder'), joiner=g('joiner'), tokens=f'{d}/tokens.txt', num_threads=2, model_type='nemo_transducer')
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True).stdout, np.float32)
def listen(R, a, at=0., pad=.3):
    """[word, start of its first piece, start of its last piece]"""
    a = a/(np.abs(a).max()+1e-6)*.7; s = R.create_stream(); s.accept_waveform(SR, np.concatenate([np.zeros(int(pad*SR), np.float32), a.astype(np.float32), np.zeros(SR//2, np.float32)])); R.decode_stream(s); out = []
    for t, k in zip(s.result.tokens, s.result.timestamps):
        if t[:1] in ' ▁' or not out: out.append([t.strip(' ▁'), at+k-pad, at+k-pad])
        else: out[-1][0] += t; out[-1][2] = at+k-pad
    return out
ONE = dict(zip('0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 30 40 50 60 70 80 90'.split(), 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety'.split()))
def number(w):
    if w in ONE: return ONE[w].split()
    n = int(w)
    if n < 100: return [ONE[str(n//10*10)], ONE[str(n % 10)]]
    if n < 1000: return [ONE[str(n//100)], 'hundred']+([] if n % 100 == 0 else ['and']+number(str(n % 100)))
    return number(str(n//100))+(['hundred'] if n % 100 == 0 else ['oh', ONE[str(n % 100)]] if n % 100 < 10 else number(str(n % 100)))
SAID = {'/ˈdoʊn/': 'doane', '/teɪˈʃɛrə/': 'teixeira', '/ˈkɔfs/': 'coughs', 'ok': 'okay'}; SAME = {'doan': 'doane', 'don': 'doane', "don't": 'doane', 'done': 'doane', 'doan.': 'doane'}
def words(t):
    t = re.sub(r'\[[^\]]*\]', ' ', t)
    for a, b in SAID.items(): t = t.replace(a, b)
    return [w for q in re.sub(r"[^a-z0-9' ]", ' ', t.lower().replace('’', "'")).split() for w in (number(q) if q.isdigit() else [q])]
def like(a, b):
    if a == b or SAME.get(a) == b or SAME.get(b) == a: return 0.
    a, b = a.replace("'", ''), b.replace("'", ''); p = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j]+1, q[-1]+1, p[j-1]+(x != y)))
        p = q
    return min(1., 1.25*p[-1]/max(1, len(a), len(b)))
def pair(A, B):
    """which word of A was heard as which word of B (−1: not at all), and how far apart they are in all"""
    n, m = len(A), len(B); C = np.zeros((n+1, m+1)); C[:, 0] = np.arange(n+1)*.9; C[0] = np.arange(m+1)*.9
    for i in range(1, n+1):
        for j in range(1, m+1): C[i, j] = min(C[i-1, j]+.9, C[i, j-1]+.9, C[i-1, j-1]+1.5*like(A[i-1], B[j-1]))
    i, j, to = n, m, [-1]*n
    while i and j:
        if abs(C[i, j]-(C[i-1, j-1]+1.5*like(A[i-1], B[j-1]))) < 1e-9: to[i-1] = j-1; i -= 1; j -= 1
        elif abs(C[i, j]-(C[i-1, j]+.9)) < 1e-9: i -= 1
        else: j -= 1
    return to, C[n, m]
def pauses(x):
    h = 80; n = len(x)//h; e = np.sqrt((x[:n*h].reshape(n, h)**2).mean(1)); e = np.convolve(e, np.ones(4)/4, 'same'); floor = np.sort(e)[int(n*.04)]; loc = np.array([e[max(0, i-240):i+240].max() for i in range(n)]); q = e < np.maximum(floor*3, loc*.03); out = []; i = 0
    while i < n:
        if not q[i]: i += 1; continue
        j = i
        while j < n and q[j]: j += 1
        out.append((i*h/SR, j*h/SR)); i = j
    return [p for p in out if p[1]-p[0] >= .07]
def spans(R, x, lines):
    Q = pauses(x); T = len(x)/SR; L = [words(l) for l in lines]; best = None
    for lo, hi in ((8, 26), (4, 13), (13, 34), (2.2, 7)):                       # in pieces, cut in a pause; what one piece makes hard to hear another makes easy
        W = []; a = 0.
        while a < T-.05: c = [p for p in Q if a+lo < (p[0]+p[1])/2 < a+hi]; b = T if T-a < hi+1 or not c else (lambda p: (p[0]+p[1])/2)(max(c, key=lambda p: p[1]-p[0]+(p[0]-a)*.01)); W += listen(R, x[int(a*SR):int(b*SR)], a); a = b
        H = [(v, w[1], w[2]) for w in W for v in words(w[0])]; to, cost = pair([w for l in L for w in l], [h[0] for h in H])
        if best is None or cost < best[1]-.01: best = (to, cost, H, W)
        if best[1] < 1.6: break
    to, cost, H, W = best; k = 0; first, last = [], []
    for l in L: t = [j for j in to[k:k+len(l)] if j >= 0]; first.append(H[t[0]][1] if t else None); last.append(H[t[-1]][2] if t else None); k += len(l)
    cut = [0.]
    for i in range(len(L)-1):                                                 # a line ends at the first real pause after its last word: a sigh before the next word belongs to the next line
        a = last[i] if last[i] is not None else cut[-1]+.05; b = next((f for f in first[i+1:] if f is not None), T)+.12; c = [p for p in Q if p[1] > a+.06 and p[0] < b]
        p = (next((p for p in c[::-1] if p[1]-p[0] >= .12 and p[0] > cut[-1]+.4), None) if last[i] is None else next((p for p in c if p[1]-p[0] >= .16), None)) or (max(c, key=lambda p: p[1]-p[0]) if c else (max(a, b-.2),)*2); cut.append((p[0]+min(p[1]-.02, p[0]+.3))/2 if p[1]-p[0] > .1 else (p[0]+p[1])/2)
    cut.append(T); return [[cut[i], cut[i+1]] for i in range(len(L))], cost, [w[0] for w in W]
if __name__ == '__main__':
    R = ear(sys.argv[1]); D = sys.argv[3]; ST = [f for f in sorted(glob.glob(f'{D}/*.json')) if not f.endswith('.spans.json')]
    if sys.argv[2] == 'takes':
        for f in ST:
            for m in json.load(open(f)).get('media', []):
                g = m['generation_id']; o = f'{D}/{g}.spans.json'
                if (os.path.exists(o) and '--again' not in sys.argv) or not os.path.exists(f'{D}/{g}.mp3'): continue
                P = m['prompt'].split('\n\n'); sp, c, w = spans(R, load(f'{D}/{g}.mp3'), P); json.dump(sp, open(o, 'w')); print(g, len(P), 'lines', len(w), 'words, off by', round(c, 1), P[0][:40])
    else:
        sys.path.insert(0, 'tools'); import acted
        L = json.load(open(f'{D}/cut.log')); T = {k: (l, t) for t in acted.script() for k, l in t['lines']}; want = sys.argv[4:]; n = bad = 0
        for k, v in L.items():
            if want and not any(w == k or w in v['take'] for w in want): continue
            s = words(T[k][0]); h = listen(R, load(f'sounds/{k}.mp3')); h = [q for w in h for q in words(w[0])]; e = pair(s, h)[1]/max(1, len(s)); n += 1
            if e > .16: bad += 1; print(f'{k:32s} {v["take"][:26]:26s} {e:4.2f} | {" ".join(s)} | {" ".join(h)[:110]}')
        print(n, 'lines heard,', bad, 'to look at')
