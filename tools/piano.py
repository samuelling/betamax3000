"""The start screen and the loading: the game's one tune on a grand piano, slowly. Somber first, then the way it would sound if somebody had won, then alone again.

The instrument is the Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0), a Yamaha C5 recorded string by string. The recordings are not in here. To fetch them:
  mkdir -p /tmp/pno/raw && cd /tmp/pno && for v in velocity3 velocity5 velocity7 velocity9 velocity11 velocity13 pedals release; do npm pack @audio-samples/piano-$v --silent; done
  for f in *.tgz; do mkdir -p raw/$(basename $f .tgz); tar -xzf $f -C raw/$(basename $f .tgz); done
usage: python3 tools/piano.py [folder with the recordings]   -> public/a/x/piano.mp3"""
import sys, os, re, glob, subprocess, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, resample_poly, butter, sosfilt
RAW = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pno/raw'; OUT = sys.argv[2] if len(sys.argv) > 2 else 'public/a/x/piano.mp3'; SR = 48000; rs = np.random.default_rng(1977)
NOTE = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); LAYERS = (3, 5, 7, 9, 11, 13)
def midi(s): m = re.fullmatch(r'([A-G])([#b]*)(-?\d)', s); return NOTE[m[1]]+m[2].count('#')-m[2].count('b')+12*(int(m[3])+1)

# ---- the instrument: every third key was recorded, six strengths of it; the others are a semitone up or down from there
_c = {}
def rec(layer, m):
    if (layer, m) in _c: return _c[layer, m]
    k = min(range(21, 109, 3), key=lambda k: abs(k-m)); nm = ('C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B')[k % 12]+str(k//12-1)
    x, sr = sf.read(glob.glob(f'{RAW}/*velocity{layer}-*/package/audio/{nm}v{layer}.ogg')[0], dtype='float32'); assert sr == SR
    e = np.abs(x).max(1); on = max(0, int(np.argmax(e > e.max()*.04))-int(.003*SR)); x = x[on:]; x[:48] *= np.linspace(0, 1, 48)[:, None]
    if k != m: r = 2**((m-k)/12); n = int(len(x)/r); t = np.arange(n)*r; i = t.astype(int).clip(0, len(x)-2); f = (t-i)[:, None].astype('float32'); x = x[i]*(1-f)+x[i+1]*f
    L = 20*np.log10(np.sqrt((x[:int(.6*SR)]**2).mean())+1e-9); _c[layer, m] = (x, L); return _c[layer, m]
def tone(m, dyn, dur):
    """a key pressed with strength dyn (3 pp .. 13 ff), let go after dur seconds: then the damper comes down, on thick strings more slowly"""
    n = min(LAYERS, key=lambda l: abs(l-dyn)); x, L = rec(n, m); a = max(3, 2*int((dyn-3)//2)+3); a = min(a, 11); La, Lb = rec(a, m)[1], rec(a+2, m)[1]; g = 10**((La+(Lb-La)*(dyn-a)/2-L)/20); tau = np.interp(m, (24, 48, 72, 92), (.26, .16, .10, .16)); N = min(len(x), int((dur+tau*7)*SR)); y = x[:N]*g; k = int(dur*SR)
    if k < N: y = y.copy(); y[k:] *= np.exp(-np.arange(N-k)/SR/tau)[:, None].astype('float32')
    e = min(N, int(.02*SR)); y = y.copy(); y[-e:] *= np.linspace(1, 0, e)[:, None]; return y

# ---- the piece. A bar has four beats. (beat, notes, strength[, beats]) ; t: the tune, u: under it, b: the left hand, p: where the pedal is changed
BAR = []
def bar(p=(0,), **v): BAR.append((p, v))
# the bell at the bottom of the keyboard
bar(b=[(0, 'C1 C2', 8.6), (2, 'G2 C3', 4.8), (3, 'Eb3', 4.6)])
bar(b=[(0, 'C1 C2', 7.4), (2, 'G2 D3', 4.6), (3, 'Eb3', 4.4)])
bar(b=[(0, 'Ab1 Ab2', 7.0), (2, 'Eb3', 4.4), (3, 'C3', 4.2)], t=[(3, 'G4', 5.8, 1)])
bar(b=[(0, 'G1 G2', 6.6), (1.5, 'D3', 4.0)], t=[(0, 'F4', 5.8, 1.5), (1.5, 'Eb4', 5.4, .9), (2.5, 'D4', 5.0, 1.5)])
# the tune by itself, low, and under it a bass that goes down step by step
bar(t=[(0, 'G3', 7.0, 1.5), (1.5, 'Bb3', 7.0, 1), (2.5, 'C4', 7.4, 1.5)], b=[(0, 'C2', 5.2), (1, 'G2', 3.4), (2, 'Eb3', 3.3), (3, 'G2', 3.2)])
bar(p=(0, 2), t=[(0, 'Eb4', 8.2, 2), (2, 'D4', 7.2, 2)], b=[(0, 'Bb1', 5.0), (1, 'G2', 3.4), (2, 'D3', 3.4), (3, 'G2', 3.2)])
bar(t=[(1, 'C4', 7.0, 1.5), (2.5, 'Bb3', 6.6, 1.5)], b=[(0, 'Ab1', 5.2), (1, 'Eb2', 3.6), (2, 'C3', 3.4), (3, 'Eb2', 3.2)])
bar(p=(0, 2), t=[(0, 'C4', 7.0, 2), (2, 'G3', 6.4, 2)], b=[(0, 'G1', 5.0), (1, 'Eb2', 3.5), (2, 'Bb2', 3.3), (3, 'Eb3', 3.2)])
bar(t=[(0, 'Ab3', 7.0, 1.5), (1.5, 'C4', 7.2, 1), (2.5, 'D4', 7.6, 1.5)], b=[(0, 'F1', 5.4), (1, 'C2', 3.7), (2, 'Ab2', 3.5), (3, 'C3', 3.4)])
bar(t=[(0, 'Eb4', 8.2, 2), (2, 'G4', 8.8, 2)], b=[(0, 'F1', 5.2), (1, 'C2', 3.8), (2, 'Ab2', 3.8), (3, 'Eb3', 3.8)])
bar(t=[(0, 'F4', 8.4, 2), (2, 'Eb4', 7.4, 2)], b=[(0, 'G1', 5.6), (1, 'D2', 3.8), (2, 'B2', 3.6), (3, 'F3', 3.4)])
bar(t=[(0, 'D4', 6.8, 4)], b=[(0, 'G1', 5.0), (1, 'D2', 3.5), (2, 'B2', 3.2)], u=[(2.5, 'G3', 3.6), (3, 'B3', 3.8), (3.5, 'D4', 4.0)])
# it finds somebody to walk with
bar(t=[(1, 'Bb3 G3', 7.6, 1.5), (2.5, 'D4 Bb3', 8.0, 1.5)], b=[(0, 'Eb2', 5.6), (.5, 'Bb2', 3.8), (1, 'Eb3', 3.6), (1.5, 'Bb2', 3.5), (2, 'G2', 3.8), (2.5, 'Bb2', 3.5), (3, 'Eb3', 3.6), (3.5, 'Bb2', 3.5)])
bar(t=[(0, 'Eb4 G3', 8.6, 2), (2, 'C4 Ab3', 7.8, 2)], b=[(0, 'Ab1', 5.8), (.5, 'Eb2', 4.0), (1, 'Ab2', 3.8), (1.5, 'C3', 3.8), (2, 'Eb3', 4.0), (2.5, 'C3', 3.6), (3, 'Ab2', 3.6), (3.5, 'Eb2', 3.5)])
bar(t=[(0, 'F4 Ab3', 9.0, 1.5), (1.5, 'Eb4', 8.2, 1), (2.5, 'C4', 7.8, 1.5)], b=[(0, 'D2', 5.8), (.5, 'Ab2', 4.0), (1, 'C3', 3.8), (1.5, 'F3', 4.0), (2, 'C3', 3.7), (2.5, 'Ab2', 3.7), (3, 'F2', 3.8), (3.5, 'Ab2', 3.6)])
bar(t=[(0, 'D4 B3', 8.2, 4)], b=[(0, 'G1', 5.8), (.5, 'D2', 4.0), (1, 'G2', 3.8), (1.5, 'B2', 3.8), (2, 'F3', 4.0), (2.5, 'D3', 3.6), (3, 'B2', 3.6), (3.5, 'G2', 3.5)])
bar(t=[(0, 'C4 Ab3', 8.0, 1.5), (1.5, 'Ab3', 7.0, 1), (2.5, 'C4', 7.6, 1.5)], b=[(0, 'F1', 5.6), (.5, 'C2', 3.9), (1, 'F2', 3.8), (1.5, 'Ab2', 3.7), (2, 'C3', 3.8), (2.5, 'Ab2', 3.6), (3, 'F2', 3.6), (3.5, 'C2', 3.5)])
bar(t=[(0, 'Ab3 F3', 7.6, 2), (2, 'C4 Ab3', 8.0, 2)], b=[(0, 'Db2', 5.8), (.5, 'Ab2', 4.0), (1, 'Db3', 3.8), (1.5, 'F3', 3.8), (2, 'Db3', 3.8), (2.5, 'Ab2', 3.6), (3, 'F2', 3.7), (3.5, 'Ab2', 3.6)])
bar(t=[(0, 'G3 Eb3', 7.2, 2), (2, 'Eb3 C3', 6.6, 2)], b=[(0, 'G1', 5.4), (.5, 'G2', 3.7), (1, 'C3', 3.5), (2, 'G2', 3.4), (3, 'C2', 3.6)])
bar(t=[(2, 'B3', 6.6, 1), (3, 'D4', 7.6, .5), (3.5, 'F4', 8.6, .5)], b=[(0, 'G1 G2', 6.4), (1, 'D3', 4.8), (1.5, 'F3', 5.2), (2, 'G1 G2', 7.4), (3, 'A1 A2', 8.2), (3.5, 'B1 B2', 9.0)], p=(0, 2, 3, 3.5))
# everybody
bar(t=[(0, 'G4 Eb4 C4 G3', 10.8, 1.5), (1.5, 'Bb4 G4 Eb4 Bb3', 10.6, 1), (2.5, 'C5 G4 Eb4 C4', 11.0, 1.5)], b=[(0, 'C1 C2', 10.8), (1, 'G2 C3', 8.0), (2, 'G1 G2', 9.2), (3, 'C3 Eb3', 8.0)])
bar(p=(0, 2), t=[(0, 'Eb5 C5 G4 Eb4', 11.8, 2), (2, 'D5 Bb4 G4 D4', 11.0, 2)], b=[(0, 'C1 C2', 10.6), (1, 'G2 Eb3', 8.2), (2, 'G1 G2', 10.0), (3, 'D3 G3', 8.0)])
bar(t=[(1, 'C5 Ab4 Eb4 C4', 10.8, 1.5), (2.5, 'Bb4 G4 Eb4 Bb3', 10.4, 1.5)], b=[(0, 'Ab1 Ab2', 10.6), (1, 'Eb3 Ab3', 7.8), (2, 'Eb2', 8.4), (3, 'C3 Ab3', 7.8)])
bar(p=(0, 2), t=[(0, 'C5 G4 Eb4 C4', 10.8, 2), (2, 'G4 Eb4 Bb3 G3', 10.0, 2)], b=[(0, 'G1 G2', 10.2), (1, 'Eb3 Bb3', 7.6), (2, 'Eb1 Eb2', 9.8), (3, 'Bb2 Eb3', 7.6)])
bar(t=[(0, 'Ab4 F4 C4 Ab3', 10.8, 1.5), (1.5, 'C5 Ab4 F4 C4', 11.0, 1), (2.5, 'D5 Ab4 F4 D4', 11.6, 1.5)], b=[(0, 'F1 F2', 10.8), (1, 'C3 F3', 8.0), (2, 'C2', 8.8), (3, 'Ab2 F3', 8.2)])
bar(p=(0, 2), t=[(0, 'Eb5 Bb4 G4 Eb4', 12.2, 2), (2, 'G5 Eb5 Bb4 G4', 13.0, 2)], b=[(0, 'Eb1 Eb2', 11.4), (1, 'Bb2 G3', 8.6), (2, 'G1 G2', 11.0), (3, 'Bb2 Eb3', 8.8)])
bar(t=[(0, 'F5 Eb5 Bb4 F4', 12.4, 2), (2, 'Eb5 Bb4 F4 Eb4', 11.4, 2)], b=[(0, 'Bb1 Bb2', 11.2), (1, 'F3 Bb3', 8.4), (2, 'F1 F2', 10.0), (3, 'Bb2 F3', 8.2)])
bar(t=[(0, 'D5 Bb4 F4 D4', 11.6, 4)], b=[(0, 'Bb1 Bb2', 10.8), (1, 'F3 Bb3', 8.2), (2, 'Bb1', 8.6), (2.5, 'C2', 8.6), (3, 'D2', 9.0), (3.5, 'F2', 9.2)], p=(0, 2))
# and they go, one after the other
bar(t=[(1, 'Bb4 G4 Eb4 Bb3', 11.0, 1.5), (2.5, 'D5 Bb4 G4 D4', 11.4, 1.5)], b=[(0, 'Eb1 Eb2', 11.4), (1, 'Bb2 Eb3', 8.4), (2, 'Bb1', 8.6), (3, 'G2 Eb3', 8.0)])
bar(t=[(0, 'Eb5 C5 Ab4 Eb4', 11.6, 2), (2, 'C5 Ab4 Eb4 C4', 10.4, 2)], b=[(0, 'Ab1 Ab2', 10.8), (1, 'Eb3 Ab3', 8.0), (2, 'Eb2', 8.0), (3, 'C3 Ab3', 7.4)])
bar(t=[(0, 'F5 C5 Ab4 F4', 11.2, 1.5), (1.5, 'Eb5 C5 Eb4', 10.0, 1), (2.5, 'C5 Ab4 C4', 9.0, 1.5)], b=[(0, 'D1 D2', 10.2), (1, 'Ab2 F3', 7.4), (2, 'D2', 7.4), (3, 'Ab2 C3', 6.6)])
bar(t=[(0, 'D5 B4 G4 D4', 9.0, 4)], b=[(0, 'G1 G2', 9.0), (1, 'D3 F3', 6.4), (2, 'G1', 6.6)], u=[(3, 'D5', 5.2)])
bar(t=[(0, 'C5', 6.6, 1.5), (1.5, 'Ab4', 5.8, 1), (2.5, 'C5', 6.0, 1.5)], b=[(0, 'F1 F2', 6.0), (1, 'C3', 3.8), (2, 'Ab3', 3.8), (3, 'C3', 3.5)])
bar(t=[(0, 'Ab4', 6.0, 2), (2, 'C5', 6.2, 2)], b=[(0, 'Db2', 5.4), (1, 'Ab2', 3.7), (2, 'F3', 3.7), (3, 'Ab2', 3.4)])
bar(t=[(0, 'G4', 5.8, 2), (2, 'Eb4', 5.0, 2)], b=[(0, 'G1', 5.2), (1, 'Eb2', 3.4), (2, 'C3', 3.3), (3, 'G2', 3.1)])
bar(p=(0, 1), t=[(1, 'C4 G3', 4.6, 3)], b=[(0, 'G1 D2', 4.2), (1, 'C1 C2', 4.8), (2, 'G2', 3.2), (3, 'D3', 3.0)])
bar(t=[(1, 'G5', 3.6, 3)], b=[], p=())
bar(b=[], p=())

# ---- time: how long a quarter is, bar by bar, and where somebody would breathe
Q = 60/53.
PACE = [1.04, 1.02, 1.02, 1.08] + [1.02, 1, 1, 1.02, .99, .98, 1.02, 1.12] + [.99, .97, .97, 1.02, .98, .99, 1.04, 1.02] + [.97, .96, .95, .96, .94, .95, .98, 1.06] + [.98, .98, 1.02, 1.20, 1.04, 1.05, 1.12, 1.22, 1.15, .9]
assert len(PACE) == len(BAR), (len(PACE), len(BAR))
T0 = [0.]
for i, k in enumerate(PACE): T0.append(T0[-1]+4*Q*k)
def when(b, x):                                                          # the bars run into each other: the pace changes gently inside a bar
    k0 = (PACE[b-1]+PACE[b])/2 if b else PACE[0]; k1 = (PACE[b]+PACE[b+1])/2 if b+1 < len(PACE) else PACE[b]; u = x/4; s = 2*PACE[b]-(k0+k1)/2; f = lambda u: k0*u+(s-k0)*u*u+(k0+k1-2*s)*u**3/3+((s-k0)*0)*u; return T0[b]+4*Q*PACE[b]*f(u)/f(1)
LEAD = .12; N = int((LEAD+T0[-1]+3)*SR); mix = np.zeros((N, 2), 'float32'); feet = sorted(when(b, x) for b, (p, _) in enumerate(BAR) for x in p); count = 0
def put(y, t, g=1.): i = int((LEAD+t)*SR); y = y[:N-i]; mix[i:i+len(y)] += y*g
for b, (p, v) in enumerate(BAR):
    for part, L in v.items():
        for ev in L:
            x, names, dyn = ev[:3]; t = when(b, x); ms = [midi(s) for s in names.split()]; top = max(ms); f = [c for c in feet if c > t+.05]; end = (f[0] if f else 1e9)+.10; fing = when(b, min(4, x+(ev[3] if len(ev) > 3 else .9)))+(.06 if part == 't' else 0)
            for j, m in enumerate(ms):
                if part == 't': d = dyn if m == top else dyn-(1.7 if dyn > 9 else 1.4); late = (0 if m == top else .012+.007*j)+(.0 if dyn > 9 else rs.normal(0, .006))      # the tune comes out on top, and a breath ahead of what goes with it
                elif part == 'b': d = dyn-(.5 if len(ms) > 1 and m == top and x == 0 else 0); late = .014+rs.normal(0, .006)-.018*(len(ms) > 1 and m == min(ms) and dyn > 5)
                else: d = dyn; late = rs.normal(0, .006)
                put(tone(m, float(np.clip(d+rs.normal(0, .18), 3, 13)), max(end, fing)-t), t+late+.02); count += 1
# the foot, and the felt coming back to the strings: very quiet, but it is what tells a room from a machine
ped = lambda k: sf.read(glob.glob(f'{RAW}/*pedals*/package/audio/pedal{k}.ogg')[0], dtype='float32')[0]; D, U = [ped('D1'), ped('D2')], [ped('U1'), ped('U2')]
for i, c in enumerate(feet): put(U[i % 2], c+.02, .10); put(D[i % 2], c+.16, .13)

def loud(x):                                                               # how loud it is, the way broadcasters measure it (ITU-R BS.1770, with both gates)
    from scipy.signal import lfilter
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0); n = int(.4*SR); h = n//4; c = np.concatenate([[0], np.cumsum((y**2).sum(1))]); e = (c[n::h]-c[:-n:h][:len(c[n::h])])/n; L = lambda e: -.691+10*np.log10(e.mean()+1e-12); e = e[-.691+10*np.log10(e+1e-12) > -70]; e = e[-.691+10*np.log10(e) > L(e)-10]; return L(e)
# ---- the room: light, wood and a high ceiling
def room(rt=2.1, pre=.021, seed=4):
    r = np.random.default_rng(seed); n = int(rt*1.5*SR); t = np.arange(n)/SR; o = np.zeros((n, 2)); bands = ((60, 250, 1.15), (250, 900, 1.05), (900, 2800, .86), (2800, 6500, .52), (6500, 12000, .28))
    for c in (0, 1):
        for lo, hi, k in bands: o[:, c] += sosfilt(butter(2, (lo, hi), 'band', fs=SR, output='sos'), r.normal(0, 1, n))*10**(-3*t/(rt*k))*(1 if lo < 900 else .8)
        o[:, c] *= np.clip(t/.035, 0, 1)**.7
        for k in range(9): i = int((.009+.0075*k+r.uniform(0, .006))*SR); o[i, c] += r.choice((-1, 1))*7*.82**k
    o = np.concatenate([np.zeros((int(pre*SR), 2)), o]); return o/np.sqrt((o**2).sum(0).mean())
ir = room(); wet = np.stack([fftconvolve(mix[:, c], ir[:, c])[:N] for c in (0, 1)], 1); w = wet.mean(1, keepdims=True); wet = w+(wet-w)*1.2
x = mix+wet*.20
sh = sosfilt(butter(1, 5200, 'high', fs=SR, output='sos'), x, 0); x = x-.38*sh; x = sosfilt(butter(2, 27, 'high', fs=SR, output='sos'), x, 0); m = x.mean(1, keepdims=True); x = m+(x-m)*.92      # a little felt on the hammers
open_ = 10**((-18.5-loud(x))/20); x *= open_; a = np.abs(x); x = np.sign(x)*np.where(a < .62, a, .62+.33*np.tanh((a-.62)/.33)); e = int(3.2*SR); x[-e:] *= (np.cos(np.linspace(0, np.pi, e))*.5+.5)[:, None]; os.makedirs(os.path.dirname(OUT), exist_ok=True)
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-ar', '44100', '-c:a', 'libmp3lame', '-q:a', '4', '-metadata', 'title=Betamax3000', OUT], stdin=subprocess.PIPE); p.communicate(x.astype('<f4').tobytes())
r = lambda a: 20*np.log10(np.sqrt((a**2).mean())+1e-9); print(f'{N/SR:.1f} s, {count} notes, {os.path.getsize(OUT)/1e6:.2f} MB'); print('loudness by bar:', ' '.join(f'{r(x[int((LEAD+T0[b])*SR):int((LEAD+T0[b+1])*SR)]):.0f}' for b in range(len(BAR))))
if len(sys.argv) > 3: sf.write(sys.argv[3], x.astype('float32'), SR)
