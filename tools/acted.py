"""The acted voices. tools/script_*.txt say who speaks, with which voice and how every line is meant; this turns them into prompts (one per take, for ElevenLabs' eleven_v4),
cuts the finished takes into lines (where they are finds tools/listen.py) and gives each its place: a radio, a room, a phone, a shout across a dune.
usage: acted.py prompts <out.json>                 every take as {take, voice, prompt}
       acted.py cut <dir with status *.json and the takes' mp3> [take or key …]     -> sounds/vo_*.mp3, sh_*.mp3 (what is there; the newest take of a line wins)
A status file is what the run of a flow answers: media[] with the prompt and the take's id, which is the name of its mp3."""
import sys, re, json, os, glob, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; rs = np.random.default_rng(3)
def script():
    who = None; out = []; take = None
    for f in sorted(glob.glob('tools/script_*.txt')):
        for n, l in enumerate(open(f, encoding='utf8'), 1):
            l = l.rstrip('\n')
            if not l.strip() or l.startswith('#'): continue
            if l.startswith('@'): a = [q.strip() for q in l[1:].split('|')]; who = dict(name=a[0], voice=a[1].split(' ')[0], fx=a[2]); take = None
            elif l.startswith('='): take = dict(take=l[1:].strip(), **who, lines=[]); out.append(take)
            else:
                m = re.match(r'([a-z_]+): (.+)$', l); assert m and take, (f, n, l[:60]); take['lines'].append((m[1] if m[1].startswith('sh_') else 'vo_'+m[1], m[2]))
    return out
plain = lambda t: re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', ' ', t)).strip()
prompt = lambda t: '\n\n'.join(l for _, l in t['lines'])
# ---------------------------------------------------------------- cutting
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
H = int(.005*SR)
def env(x): n = len(x)//H; return np.sqrt((x[:n*H].reshape(n, H)**2).mean(1)+1e-12)
def level(x):                                                                 # how loud the speaking is, the pauses left out
    e = env(x); e = np.convolve(e, np.ones(8)/8, 'same'); return float(np.sqrt((e[e > e.max()*.12]**2).mean()))
def trim(x, floor, lead=.035, tail=.14):
    e = np.convolve(env(x), np.ones(3)/3, 'same'); th = max(floor*2.6, e.max()*.018); i = np.nonzero(e > th)[0]
    if not len(i): return x
    a, b = max(0, i[0]*H-int(lead*SR)), min(len(x), (i[-1]+1)*H+int(tail*SR)); x = x[a:b].copy(); f = int(.012*SR); x[:f] *= np.linspace(0, 1, f); f = min(len(x)//3, int(.06*SR)); x[-f:] *= np.linspace(1, 0, f)**1.4; return x
def tighten(x, floor, most=.62):                                              # a pause stays a pause, but nobody waits for the next word
    e = np.convolve(env(x), np.ones(5)/5, 'same'); q = e < max(floor*2.4, e.max()*.022); out = []; i = 0; last = 0; n = len(q)
    while i < n:
        if not q[i]: i += 1; continue
        j = i
        while j < n and q[j]: j += 1
        if (j-i)*H/SR > most and i > 0 and j < n:
            keep = int(most/2*SR); a, b = i*H+keep, j*H-keep; f = int(.02*SR); y = x[last:a].copy(); z = x[b-f:b]; y[-f:] = y[-f:]*np.linspace(1, 0, f)+z*np.linspace(0, 1, f); out.append(y); last = b
        i = j
    out.append(x[last:]); return np.concatenate(out)
def cut(t, m, d):
    """the lines of a take: (key, sound, how loud beside the rest of the take). Where they are says <id>.spans.json (tools/listen.py)"""
    x = load(f'{d}/{m["generation_id"]}.mp3'); e = np.sort(env(x)); floor = float(e[int(len(e)*.04)]); S = json.load(open(f'{d}/{m["generation_id"]}.spans.json')); assert len(S) == len(t['lines']), t['take']
    out = [(k, tighten(trim(x[int(a*SR):int(b*SR)], floor), floor)) for (k, _), (a, b) in zip(t['lines'], S)]; med = np.median([level(y) for _, y in out]); return [(k, y, level(y)/med) for k, y in out]
# ---------------------------------------------------------------- places
bp = lambda x, a, b, n=3: sosfilt(butter(n, [a, b], 'band', fs=SR, output='sos'), x); hp = lambda x, f, n=2: sosfilt(butter(n, f, 'high', fs=SR, output='sos'), x); lp = lambda x, f, n=2: sosfilt(butter(n, f, 'low', fs=SR, output='sos'), x); one = lambda x: x/(np.abs(x).max()+1e-9)
def comp(x, th=.12, ratio=4., fast=.004, slow=.09):                           # leans on the loud words, lets go slowly
    e = np.sqrt(np.convolve(x*x, np.ones(int(.006*SR))/int(.006*SR), 'same')+1e-9); n = max(1, int(.002*SR)); q = e[::n]; g = np.empty_like(q); v = 0; a, r = np.exp(-.002/fast), np.exp(-.002/slow)
    for i, s in enumerate(q): v = a*v+(1-a)*s if s > v else r*v+(1-r)*s; g[i] = 1 if v < th else (th+(v-th)/ratio)/v
    return x*np.interp(np.arange(len(x)), np.arange(len(g))*n, g)
def echo(x, wet=.16):
    n = int(.42*SR); ir = np.zeros(n); ir[0] = 1
    for t, g in ((.021, .30), (.047, .22), (.093, .16), (.171, .10), (.29, .06)): ir[int(t*SR)] += g*wet/.16
    ir[1:] += rs.normal(0, 1, n-1)*np.exp(-np.arange(1, n)/SR*14)*.006*wet/.16; return fftconvolve(x, ir)
def near(x, r): return echo(one(comp(bp(one(x), 80, 11000, 1), .16, 2.6)), r)
def radio(x):                                                                 # a field radio that still lets you hear how somebody says it
    x = one(comp(bp(one(x), 340, 3300, 4), .11, 5)); x = np.tanh(x*2.1)/np.tanh(2.1); n = len(x)+int(.10*SR); h = bp(rs.normal(0, 1, n), 500, 3000)*.016; y = np.zeros(n); y[int(.05*SR):int(.05*SR)+len(x)] = x; y = bp(y, 380, 3150, 3)+h; f = int(.012*SR); y[:f] *= np.linspace(0, 1, f); c = int(.055*SR); y[-c:] = bp(rs.normal(0, 1, c), 700, 2800)*.30*np.linspace(1, 0, c); return y
def shout(x, d): x = hp(one(x), 150); x = x+.55*bp(x, 1500, 4200, 2)+.2*hp(x, 5000); x = one(comp(one(x), .14, 4)); x = np.tanh(x*1.5); return lp(echo(x, .2+.2*d), 10500-4000*d)
def camcorder(x): x = one(comp(bp(one(x), 210, 5200, 2), .12, 5)); x = np.tanh(x*1.5); return one(x)+bp(rs.normal(0, 1, len(x)), 600, 7000)*.010
def news(x): x = one(comp(bp(one(x), 190, 4600, 2), .14, 4)); x = one(np.tanh(x*1.6)); return x+.012*np.sin(2*np.pi*120*np.arange(len(x))/SR)+bp(rs.normal(0, 1, len(x)), 300, 5000)*.008
def phone(x): x = one(comp(bp(one(x), 330, 3300, 4), .12, 5)); return one(np.tanh(x*1.8))+bp(rs.normal(0, 1, len(x)), 400, 3000)*.012
def wireless(x): return echo(one(comp(bp(one(x), 80, 8000, 1), .12, 4)), .03)          # clean: the aerial comes on top while it plays
def asleep(x): return echo(one(comp(lp(hp(one(x), 90), 2600), .14, 3)), .04)
def door(x):                                                                  # somebody shouting behind a steel door: the low of it comes through, and the door rings
    y = one(comp(one(x), .12, 4)); y = lp(hp(y, 140), 950, 3)+.34*bp(y, 380, 760, 2)+.05*bp(y, 1200, 2600, 2); return echo(one(np.tanh(one(y)*1.5)), .26)
def place(x, fx):
    n, a = (fx.split(' ')+['0'])[:2]; a = float(a)
    return {'near': lambda: (near(x, a), .185), 'radio': lambda: (radio(x), .178), 'far': lambda: (bp(radio(x), 520, 3400, 2), .15), 'shout': lambda: (shout(x, a), .205), 'call': lambda: (shout(x, a), .188), 'camcorder': lambda: (camcorder(x), .175), 'news': lambda: (news(x), .134), 'phone': lambda: (phone(x), .185), 'wireless': lambda: (wireless(x), .172), 'asleep': lambda: (asleep(x), .19), 'door': lambda: (door(x), .20)}[n]()
def save(name, x, rms):
    x = x*(rms/(level(x)+1e-9)); a = np.abs(x); x = np.where(a < .6, x, np.sign(x)*(.6+.37*np.tanh((a-.6)/.37))); f = int(.02*SR); x[-f:] *= np.linspace(1, 0, f); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', *(['-ar', '24000', '-b:a', '40k'] if re.match(r'sh_[ct][a-e]_', name) else ['-q:a', '5']), f'sounds/{name}.mp3'], stdin=subprocess.PIPE); p.communicate((np.clip(x, -1, 1)*32767).astype('<i2').tobytes())
if __name__ == '__main__':
    T = script(); cmd = sys.argv[1]
    if cmd == 'prompts':
        json.dump([dict(take=t['take'], voice=t['voice'], prompt=prompt(t)) for t in T], open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print(len(T), 'takes', sum(len(t['lines']) for t in T), 'lines', sum(len(prompt(t)) for t in T), 'characters')
    else:
        d = sys.argv[2]; want = sys.argv[3:]; M = [m for f in sorted((q for q in glob.glob(f'{d}/*.json') if not q.endswith('.spans.json')), key=os.path.getmtime) for m in json.load(open(f)).get('media', [])]; n = 0; where = {}
        for m in M:                                                           # a retake of a few lines is a take of its own: any prompt made of lines of the script
            ps = m['prompt'].split('\n\n'); look = {}
            for t in T:
                for k, l in t['lines']: look.setdefault((l, m['voice']['voice_id'] == t['voice']), (k, t))
            L = [look.get((p.strip(), True)) for p in ps]                      # a line that has been written anew since is left out: its new take is another one
            if not any(L) or not os.path.exists(f'{d}/{m["generation_id"]}.mp3'): print('not in the script:', m['generation_id'], ps[0][:40]); continue
            for q, (k, y, g) in zip(L, cut(dict(take=next(q for q in L if q)[1]['take'], lines=[(q and q[0], p.strip()) for q, p in zip(L, ps)]), m, d)):
                if q: where[k] = (y, g, q[1], m['generation_id'])
        log = {}
        for k, (y, g, t, gid) in where.items():
            if want and k not in want and t['take'] not in want: continue
            z, r = place(y, t['fx']); save(k, z, r*float(np.clip(g**.45, .62, 1.35))); n += 1; log[k] = dict(take=t['take'], id=gid, len=round(len(z)/SR, 2), loud=round(g, 2))
        json.dump({**(json.load(open(f'{d}/cut.log')) if os.path.exists(f'{d}/cut.log') else {}), **log}, open(f'{d}/cut.log', 'w'), indent=0); print(n, 'lines cut')
