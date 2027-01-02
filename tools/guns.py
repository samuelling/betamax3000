"""Every shot and blast in the game, built from recordings of real guns.
The recordings: The Free Firearm Sound Library (CC0), https://github.com/buddingmonkey/FreeFirearmsSFXLibrary, 192 kHz, several microphones around each gun.
A gun a metre away is two thousandths of a second of pressure and then almost nothing: played back as it is, it is a tick. What a shooter feels is the ear and the chest being
overrun by it, so each shot is taken apart into the crack, the bang, the punch, the breath of gas and the bolt, each part is held up for as long as it is felt, and they are put together again.
  python3 tools/guns.py "<library>/Master Tracks" [name …]      writes sounds/<name>_<n>.mp3 (and, with OUT=folder, wav files to look at)"""
import sys, os, glob, subprocess, functools, numpy as np, soundfile as sf
from fractions import Fraction
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, fftconvolve
LIB = sys.argv[1] if len(sys.argv) > 1 else '.'; SR = 48000; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.environ.get('OUT', '')
db = lambda v: 20 * np.log10(np.maximum(np.asarray(v, float), 1e-9)); undb = lambda v: 10 ** (np.asarray(v, float) / 20)
MIC = {  # folder, letter, and which recordings stand where
    'ar': ('AR-15', 'D', dict(mid=(23, 24), far=(25, 26), back=(27, 29), side=(28, 30), near=(31, 32))), 'tikka': ('Tikka', 'W', dict(mid=(22, 24), far=(23, 25), back=(26, 28), near=(27, 29))),
    'mosin': ('Mosin Nagant', 'M', dict(near=(19, 21), back=(20, 22), far=(23, 25), mid=(24, 26))), 'ak': ('AK-47', 'C', dict(far=(17, 18, 20, 23), near=(25, 27, 28), mid=(31, 32, 37), back=(39, 42), side=(45, 48))),
    'sks': ('SKS', 'U', dict(near=(12, 14), back=(13, 15), far=(16, 18))), 'colt': ('1911', 'A', dict(mid=(33, 34), back=(35, 36), side=(37, 38), far=(39, 40), near=(41, 42))),
    'ppq': ('Walther PPQ', 'X', dict(mid=(30, 32), far=(31, 33), back=(38, 40), near=(39, 41))), 'savage': ('Savage 10 .300 Blackout', 'T', dict(mid=(16, 18), far=(17, 19), back=(24, 26), near=(25, 27)))}
_c = {}
def raw(gun, i):
    k = (gun, i)
    if k not in _c: f, l, _ = MIC[gun]; x, sr = sf.read(f'{LIB}/{f}/{l}_{i}.wav', dtype='float32', always_2d=True); assert sr == 192000; _c[k] = x
    return _c[k]
@functools.lru_cache(400)
def shots(gun, mic, pre=.0015, dur=3., speed=1.):
    """every shot a microphone caught, 48 kHz stereo, starting just before its first edge; speed under one plays it slower and lower, with the detail 192 kHz leaves room for"""
    o = []
    for i in MIC[gun][2][mic]:
        x = raw(gun, i); m = np.abs(x).max(1); p = m.max(); on = []
        for j in np.where(m > p * .35)[0]:
            if not on or j - on[-1] > 192000 * .35: on.append(int(j))
        for n, j in enumerate(on):
            w = m[max(0, j - 3840):j + 1]; k = np.where(w > m[j:j + 1920].max() * .05)[0]; a = max(0, j - 3840 + (int(k[0]) if len(k) else 0) - int(192000 * pre * speed)); b = min(len(x), a + int(192000 * dur * speed))
            if n + 1 < len(on): b = min(b, on[n + 1] - 9600)
            if b - a < 192000 * min(dur, .25) * speed: continue
            r = Fraction(1 / (4 * speed)).limit_denominator(64); s = resample_poly(x[a:b], r.numerator, r.denominator, axis=0).astype(np.float64); o.append(s / np.abs(s).max())
    return o
def cut(x, kind, f, n=2): return sosfilt(butter(n, f, kind, fs=SR, output='sos'), x, axis=0)
def fit(x, n): y = np.zeros((n, 2)); m = min(n, len(x)); y[:m] = x[:m]; return y
def follow(x, a=.0006, g=.12, t0=72):
    """how loud it is, listened to through a window that widens as the shot goes on"""
    m = (x ** 2).mean(1); C = np.concatenate([[0], np.cumsum(m)]); n = len(m); i = np.arange(n); w = np.maximum(int(a * SR), (g * np.maximum(0, i - t0)).astype(int)); lo = np.maximum(0, i - w); hi = np.minimum(n, i + w + 1); return np.sqrt((C[hi] - C[lo]) / (hi - lo) + 1e-16)
def mold(x, pts, up=46, a=.0006, g=.12, t0=72):
    """hold a sound to a course of [milliseconds, decibels]; up is the most it may be lifted"""
    e = follow(x, a, g, t0); t = (np.arange(len(x)) - t0) / SR * 1000; T = undb(np.interp(t, [p[0] for p in pts], [p[1] for p in pts])); k = np.minimum(T / e, undb(up)); k[:t0] *= np.linspace(0, 1, t0) ** 2; return x * k[:, None]
def sub(n, f0, f1, tau, dur, h=.18, t0=72):
    """the push in the chest: a tone that falls from f0 to f1 and is gone after dur seconds"""
    t = np.maximum(0, np.arange(n) - t0) / SR; f = f1 + (f0 - f1) * np.exp(-t / tau); p = 2 * np.pi * np.cumsum(f) / SR; e = np.minimum(1, t / .0022) * np.exp(-np.power(t / dur, 1.5) * 3.2); y = (np.sin(p) + h * np.sin(2 * p) + h * .4 * np.sin(3 * p)) * e; return np.repeat(y[:, None], 2, 1)
F3 = np.array([31, 45, 63, 90, 125, 180, 250, 355, 500, 710, 1000, 1400, 2000, 2800, 4000, 5600, 8000, 11000, 16000], float)
def bands(x, a=0, b=.2):
    """energy in each third-ish of an octave, in decibels, over the stretch a..b seconds"""
    y = x[int(a * SR):int(b * SR)].mean(1) if x.ndim > 1 else x[int(a * SR):int(b * SR)]; n = 1 << int(np.ceil(np.log2(max(len(y), 16384)))); P = np.abs(np.fft.rfft(y, n)) ** 2; f = np.fft.rfftfreq(n, 1 / SR); return np.array([10 * np.log10(P[(f >= c / 2 ** .25) & (f < c * 2 ** .25)].sum() + 1e-12) for c in F3])
def voice(x, curve, amt=.8, lim=9, b=.2):
    """bend its colour toward a drawn curve, without any ringing ahead of the shot"""
    c = np.array(curve, float); h = bands(x, 0, b); d = (c - c.mean()) - (h - h.mean()); d = np.clip(d - np.median(d), -lim, lim) * amt; N = 4096; f = np.fft.rfftfreq(N, 1 / SR); g = np.interp(np.log(np.maximum(f, 20)), np.log(F3), d); L = np.log(undb(g)); full = np.concatenate([L, L[-2:0:-1]]); q = np.fft.ifft(full).real; w = np.zeros(N); w[0] = 1; w[1:N // 2] = 2; w[N // 2] = 1; ir = np.fft.ifft(np.exp(np.fft.fft(q * w))).real[:2048]; ir[1024:] *= np.linspace(1, 0, 1024); return np.stack([fftconvolve(x[:, k], ir)[:len(x)] for k in (0, 1)], 1)
def lift(c, tilt=1., mid=3.):
    """the same curve with more of what says gun: a little more top, and the honk round a thousand hertz"""
    f = np.log2(F3 / 1000); return np.array(c, float) + tilt * f + mid * np.exp(-(f / 1.1) ** 2)
def sat(x, d): return np.tanh(x * d) / np.tanh(d)
def mono_low(x, f=140): m = x.mean(1, keepdims=True); lo = sosfiltfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), np.repeat(m, 2, 1), axis=0); return lo + x - sosfiltfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x, axis=0)
def done(x, peak=-.4, fade=.02, hp=30):
    x = cut(x, 'highpass', hp); n = int(fade * SR); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 2; x[:24] *= np.linspace(0, 1, 24)[:, None]; return x / np.abs(x).max() * undb(peak)
def save(name, x, ch=2, br='192k'):
    if OUT: os.makedirs(OUT, exist_ok=True); sf.write(f'{OUT}/{name}.wav', x if ch == 2 else x.mean(1), SR, subtype='PCM_16')
    if OUT and not os.environ.get('MP3'): return
    y = x if ch == 2 else x.mean(1, keepdims=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libmp3lame', *(['-q:a', br[1:]] if br[0] == 'v' else ['-b:a', br]), f'{HERE}/sounds/{name}.mp3'], input=y.astype(np.float32).tobytes(), check=True)
R = np.random.RandomState
pickup = lambda l, i: l[i % len(l)]

# ------------------------------------------------------------------ the layers
def E(pts, k): return [(a * k, b) for a, b in pts]
CRACK = [(0, 0), (1.5, 0), (5, -5), (12, -12), (25, -20), (45, -32), (80, -55)]; BANG = [(0, -3), (3, 0), (12, -1), (30, -6), (60, -13), (110, -23), (180, -37), (260, -60)]
PUNCH = [(0, -8), (4, 0), (28, -1), (60, -7), (110, -16), (180, -30), (250, -52)]; GAS = [(0, -60), (4, -10), (20, -8), (60, -15), (120, -25), (200, -40), (300, -60)]
def layer(L, i, n, lo, hi, pts, a=.0006, g=.045):
    x = fit(pickup(L, i), n); x = cut(x, 'highpass', lo) if lo else x; x = cut(x, 'lowpass', hi) if hi else x; return mold(x, pts, a=a, g=g)
def fall(x, pts, t0=72):
    """after everything has been crushed together: let it go again, so that in a burst there is a gap for the next one to arrive in"""
    t = (np.arange(len(x)) - t0) / SR * 1000; return x * undb(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))[:, None]
def piece(gun, i, t, dur, speed=1., hp=150, gate=0):
    """a few hundredths of a second of a gun being worked by hand, from t seconds into a recording"""
    x = raw(gun, i)[int(t * 192000):int((t + dur * speed) * 192000)]; r = Fraction(1 / (4 * speed)).limit_denominator(64); y = resample_poly(x, r.numerator, r.denominator, axis=0).astype(float); y = cut(y, 'highpass', hp); k = int(.012 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; y[:12] *= np.linspace(0, 1, 12)[:, None]; return y / np.abs(y).max()
def lay(x, y, t, g): a = int(t * SR); m = min(len(y), len(x) - a); x[a:a + m] += y[:m] * undb(g); return x
def air(x, pts):
    """far sound loses its top on the way: pts [(ms, corner in Hz)]"""
    t = np.arange(len(x)) / SR * 1000; c = np.interp(t, [p[0] for p in pts], np.log([p[1] for p in pts])); F = np.log(np.array([250., 500, 1000, 2000, 4000, 8000, 16000])); y = np.zeros_like(x)
    for f in F: w = np.clip(1 - np.abs(c - f) / np.log(2), 0, 1); y += (cut(x, 'lowpass', float(np.exp(f))) if f < 9.6 else x) * w[:, None]
    return y
FAR = lambda s=1., d=2.8: shots('tikka', 'far', speed=s, dur=d) + shots('mosin', 'far', speed=s, dur=d) + shots('ar', 'far', speed=s, dur=d) + shots('sks', 'far', speed=s, dur=d)
ROLL = [(0, -80), (18, -34), (60, -20), (110, -14), (170, -13), (320, -18), (600, -25), (1000, -34), (1600, -47), (2300, -66), (2600, -80)]
def roll(i, n, k=1., speed=1., low=.9, bright=1.):
    """the shot coming back off open ground and the trees round it"""
    L = FAR(speed); e = E(ROLL, k); m = lambda j: mold(cut(fit(pickup(L, j), n), 'highpass', 70), e, up=62, a=.035, g=.10); x = m(i * 2) + .7 * np.roll(m(i * 2 + 3), 480, 0)[:, ::-1]; b = FAR(.4); y = mold(cut(cut(fit(pickup(b, i), n), 'highpass', 42), 'lowpass', 380), e, up=66, a=.05, g=.12)
    return air(x, [(0, 9000 * bright), (150, 5200 * bright), (500, 2600 * bright), (1200, 1200 * bright), (2600, 600)]) + low * y

# ------------------------------------------------------------------ the guns in your own hands
CLACK = lambda i: piece('ar', 13, .315 if i % 2 else 1.17, .11, hp=500)
def m7(i):
    """6.8 mm, a short barrel, eleven and a half rounds a second"""
    n = int(.42 * SR); s = R(100 + i).uniform(.985, 1.015); x = layer(shots('ar', 'side', speed=s) + shots('ar', 'near', speed=s), i, n, 1100, 0, CRACK) * .65 + layer(shots('tikka', 'back', speed=s) + shots('mosin', 'back', speed=s) + shots('ak', 'back', speed=s), i * 3 + 1, n, 190, 5200, E(BANG, 1.08)) * .78
    x = sat(x, 2.0) * .75 + layer(shots('mosin', 'near', speed=.55 * s) + shots('tikka', 'near', speed=.55 * s), i, n, 55, 260, PUNCH, .004) * .85 + sub(n, 150, 47, .020, .135) * .66 + layer(shots('ar', 'back', speed=s) + shots('ar', 'mid', speed=s), i + 1, n, 2400, 0, GAS, .002) * .52
    x = voice(sat(x, 1.5), lift([-14, -7, -3, 0, 0, -1, -3, -5, -6, -7, -7, -7, -6, -6, -8, -10, -13, -17, -24], 1., 3.6)); x = fall(sat(x / np.abs(x).max(), 2.4), [(0, 0), (14, 0), (37, -4), (59, -9), (86, -15), (140, -18)]); x = lay(x, CLACK(i), .034, -15); x = lay(x, piece('ar', 7, .372, .10, hp=700), .066, -18); return done(mono_low(x))
def m18(i):
    """9 mm: all snap, and the slide coming back at you"""
    n = int(.36 * SR); s = R(200 + i).uniform(.98, 1.02); k = .72; x = layer(shots('ppq', 'near', speed=s) + shots('colt', 'side', speed=s), i, n, 1000, 0, E(CRACK, 1.05)) + layer(shots('ppq', 'back', speed=s) + shots('colt', 'back', speed=s) + shots('colt', 'near', speed=s), i * 2, n, 210, 6000, E(BANG, k))
    x = sat(x, 1.9) * .8 + layer(shots('colt', 'near', speed=.62 * s) + shots('ppq', 'near', speed=.6 * s), i, n, 75, 320, E(PUNCH, .66), .003) * .7 + sub(n, 185, 68, .014, .085) * .62 + layer(shots('ppq', 'mid', speed=s), i, n, 2600, 0, E(GAS, .8), .002) * .42
    x = voice(sat(x, 1.4), lift([-26, -18, -11, -5, -1, 0, -1, -3, -4, -4, -4, -4, -4, -5, -6, -9, -12, -16, -23], .9, 3.)); x = fall(sat(x / np.abs(x).max(), 2.2), [(0, 0), (9, 0), (26, -5), (48, -12), (80, -18)]); x = lay(x, piece('ppq', 9, 1.235, .10, hp=600), .026, -13); x = lay(x, piece('ppq', 17, 1.165, .10, hp=600), .056, -15); return done(mono_low(x, 160))
def m338(i):
    """one round of .338 and nothing else for a second and a half"""
    n = int(.95 * SR); s = R(300 + i).uniform(.98, 1.02); k = 1.75; x = layer(shots('tikka', 'near', speed=.9 * s) + shots('ar', 'side', speed=.86 * s), i, n, 850, 0, E(CRACK, 1.5)) * .9 + layer(shots('tikka', 'back', speed=.8 * s) + shots('mosin', 'back', speed=.8 * s), i, n, 150, 4600, E(BANG, k))
    x = sat(x, 2.4) * .8 + layer(shots('mosin', 'near', speed=.4 * s) + shots('tikka', 'near', speed=.4 * s), i, n, 42, 220, E(PUNCH, k), .005) * 1.0 + sub(n, 128, 37, .034, .27) * .95 + layer(shots('tikka', 'mid', speed=.8 * s), i, n, 1800, 0, E(GAS, 1.9), .003) * .62
    x = voice(sat(x, 1.6), lift([-6, -1, 0, 0, -1, -2, -4, -5, -6, -7, -8, -8, -7, -8, -10, -12, -15, -19, -26], .8, 3.4), b=.35); return done(mono_low(fall(sat(x / np.abs(x).max(), 2.5), [(0, 0), (40, 0), (120, -4), (220, -9), (420, -14)])), hp=26)
def m107(i):
    """fifty calibre with a brake that throws half of it back in your face"""
    n = int(1.15 * SR); s = R(400 + i).uniform(.98, 1.02); k = 2.0; x = layer(shots('tikka', 'near', speed=.72 * s) + shots('mosin', 'near', speed=.72 * s), i, n, 700, 0, E(CRACK, 2.0)) * .95 + layer(shots('mosin', 'back', speed=.6 * s) + shots('tikka', 'back', speed=.6 * s), i, n, 120, 4200, E(BANG, k))
    x = sat(x, 3.0) * .85 + layer(shots('mosin', 'near', speed=.3 * s) + shots('tikka', 'near', speed=.3 * s), i, n, 34, 190, E(PUNCH, 2.1), .006) * 1.1 + sub(n, 112, 30, .045, .36) * 1.05 + layer(shots('mosin', 'mid', speed=.55 * s), i, n, 1400, 0, E(GAS, 2.4), .004) * .72
    x = voice(sat(x, 1.8), lift([-3, 0, 0, -1, -2, -3, -5, -6, -7, -8, -8, -8, -8, -9, -11, -13, -16, -20, -27], .7, 3.4), b=.4); x = fall(sat(x / np.abs(x).max(), 2.7), [(0, 0), (55, 0), (160, -4), (290, -9), (520, -14)]); x = lay(x, piece('sks', 4, 1.735, .2, .7, 400), .085, -22); return done(mono_low(x), hp=24)
def fifty(i):
    """the gun on the post: nine a second, and forty kilos of steel going back and forth"""
    n = int(.52 * SR); s = R(500 + i).uniform(.985, 1.015); x = layer(shots('tikka', 'near', speed=.8 * s) + shots('ak', 'near', speed=.72 * s), i, n, 800, 0, E(CRACK, 1.3)) * .85 + layer(shots('mosin', 'back', speed=.66 * s) + shots('tikka', 'back', speed=.66 * s) + shots('ak', 'back', speed=.62 * s), i, n, 140, 4400, E(BANG, 1.12))
    x = sat(x, 2.4) * .8 + layer(shots('mosin', 'near', speed=.4 * s) + shots('tikka', 'near', speed=.4 * s), i, n, 45, 220, E(PUNCH, 1.15), .005) * 1.0 + sub(n, 118, 41, .026, .165) * .95 + layer(shots('ak', 'mid', speed=.7 * s), i, n, 1800, 0, GAS, .003) * .5
    x = voice(sat(x, 1.6), lift([-9, -3, 0, 0, -1, -2, -4, -5, -6, -7, -7, -7, -7, -8, -10, -12, -15, -19, -26], .8, 3.2)); x = fall(sat(x / np.abs(x).max(), 2.5), [(0, 0), (24, 0), (58, -4), (92, -11), (130, -16)]); x = lay(x, piece('sks', 2, .785, .13, .72, 260), .040, -11); x = lay(x, piece('sks', 4, 1.74, .13, .66, 260), .078, -13); return done(mono_low(x), hp=28)
def fiftyfar(i): """the same gun, with somebody else behind it"""; n = int(1.5 * SR); return done(cut(fit(fifty(i + 6), n), 'highpass', 44) * .9 + roll(520 + i, n, .85, .8) * .42, fade=.3, hp=36)
def m32(i):
    """forty millimetres out of a short fat tube: more a cork than a crack"""
    n = int(.55 * SR); s = R(600 + i).uniform(.97, 1.03); t = np.maximum(0, np.arange(n) - 72) / SR; f = 128 + 150 * np.exp(-t / .030); tube = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / .003) * np.exp(-t / .055); tube = np.repeat((tube + .3 * np.sin(2 * np.pi * np.cumsum(f * 2.02) / SR) * np.exp(-t / .03))[:, None], 2, 1)
    x = layer(shots('colt', 'near', speed=.38 * s) + shots('ppq', 'near', speed=.36 * s), i, n, 95, 900, [(0, -5), (6, 0), (36, -4), (85, -14), (150, -30), (240, -60)], .004) * .9 + tube * .85 + layer(shots('colt', 'side', speed=.7 * s), i, n, 1200, 0, E(CRACK, 1.3)) * .30 + sub(n, 120, 52, .03, .15) * .7 + layer(shots('colt', 'mid', speed=.6 * s), i, n, 900, 5000, E(GAS, 1.5), .003) * .22
    x = voice(sat(x, 1.4), [-14, -7, -3, -1, 0, 0, 0, -3, -6, -9, -11, -12, -12, -13, -15, -18, -22, -26, -32]); return done(mono_low(sat(x / np.abs(x).max(), 1.6)))
def at4(i):
    """a rocket motor that burns out before it has left the tube, half of it going the other way"""
    n = int(2.3 * SR); s = R(700 + i).uniform(.98, 1.02); jet = [(0, -40), (8, -6), (40, -4), (130, -8), (300, -17), (600, -30), (1100, -48), (1700, -72)]; x = layer(shots('tikka', 'near', speed=.6 * s), i, n, 600, 0, E(CRACK, 2.6)) * .9 + layer(shots('mosin', 'back', speed=.42 * s) + shots('tikka', 'back', speed=.42 * s), i, n, 90, 4000, E(BANG, 2.6))
    r = R(710 + i); w = cut(cut(r.randn(n, 2), 'highpass', 260), 'lowpass', 7000); w = air(mold(w, jet, a=.01, g=.05), [(0, 9000), (200, 6000), (700, 2200), (1700, 700)]); x = sat(x, 2.6) * .85 + layer(shots('mosin', 'near', speed=.24 * s), i, n, 32, 180, E(PUNCH, 2.6), .008) * 1.05 + sub(n, 104, 28, .055, .44) * 1.0 + w * .75
    x = voice(sat(x, 1.7), lift([-4, 0, 0, -1, -2, -3, -5, -6, -6, -7, -7, -7, -7, -8, -9, -11, -14, -18, -25], 0, 2.), b=.5); return done(mono_low(sat(x / np.abs(x).max(), 2.6) + roll(700 + i, n, 1.1) * .55), hp=24, fade=.3)

# ------------------------------------------------------------------ the tank's own two. Here real ones are laid over the rest: howitzers the army has filmed (FREE=<folder of reels.py>; 9809, 14331, 30449, 45016 in reels.json)
FREE = os.environ.get('FREE', '')
def real(n, a, b, speed=1., hp=40): x, sr = sf.read(f'{FREE}/{n}.flac', always_2d=True); r = Fraction(1 / speed).limit_denominator(64); y = resample_poly(x[int(a * sr):int(b * sr)].mean(1), r.numerator, r.denominator); y = cut(np.stack([y, y], 1), 'highpass', hp); k = int(.03 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; y[:24] *= np.linspace(0, 1, 24)[:, None]; return y / np.abs(y).max()
def heavy(i):
    """a hundred and twenty millimetres, heard from on top of it: the ground goes first, and the air comes back afterwards"""
    n = int(2.6 * SR); s = R(2000 + i).uniform(.97, 1.03); x = layer(shots('tikka', 'near', speed=.58 * s) + shots('mosin', 'near', speed=.58 * s), i, n, 620, 0, E(CRACK, 2.5)) * .95 + layer(shots('mosin', 'back', speed=.40 * s) + shots('tikka', 'back', speed=.40 * s), i, n, 95, 4200, E(BANG, 2.7))
    w = np.zeros((n, 2)); lay(w, real((30449, 14331, 45016)[i % 3], 0, .135, (.86, .92, .84)[i % 3] * s, 120), .0015, -2); lay(w, real(9809, .0, .95, (.80, .88, .74)[i % 3] * s, 34), .0015, 0); x = sat(x + mold(w, E(BANG, 3.4), up=14, a=.002, g=.06) * .9, 3.0) * .85
    x = x + layer(shots('mosin', 'near', speed=.19 * s) + shots('tikka', 'near', speed=.19 * s), i, n, 27, 165, E(PUNCH, 3.1), .008) * 1.15 + sub(n, 98, 25, .060, .62, .22) * 1.1 + layer(shots('mosin', 'mid', speed=.38 * s), i, n, 1000, 0, E(GAS, 3.4), .005) * .72
    x = voice(sat(x, 1.9), lift([-1, 1, 0, -1, -2, -3, -4, -5, -6, -7, -7, -7, -8, -9, -11, -14, -17, -21, -28], .5, 3.), b=.5); x = fall(sat(x / np.abs(x).max(), 2.7), [(0, 0), (75, 0), (230, -4), (430, -9), (800, -15)]); x = lay(x, piece('sks', 4, 1.735, .30, .42, 180), .16, -17); return done(mono_low(x, 120) + roll(2000 + i, n, 1.1, .7) * .34, fade=.35, hp=24)
def coax(i):
    """and the belt beside it, through a hand's breadth of steel"""
    n = int(.46 * SR); s = R(2100 + i).uniform(.985, 1.015) * .9; x = sat(layer(shots('mosin', 'near', speed=s) + shots('ak', 'near', speed=s), i, n, 850, 0, E(CRACK, 1.05)) * .85 + layer(shots('tikka', 'back', speed=s) + shots('ak', 'back', speed=s) + shots('mosin', 'back', speed=s), i, n, 150, 5000, BANG), 2.3) * .85 + layer(shots('mosin', 'near', speed=.5 * s), i, n, 60, 260, PUNCH, .004) * .85 + sub(n, 138, 50, .02, .13) * .6
    x = voice(sat(x, 1.5), lift([-16, -8, -3, 0, 0, -1, -2, -4, -5, -6, -6, -6, -7, -8, -10, -13, -16, -20, -27], .6, 3.)); x = fall(sat(x / np.abs(x).max(), 2.2), [(0, 0), (18, 0), (46, -5), (78, -11), (120, -17)]); x = lay(x, CLACK(i), .030, -11); x = lay(x, piece('sks', 2, .785, .12, .8, 300), .052, -14); return done(mono_low(x), hp=34)

# ------------------------------------------------------------------ everybody else's
def other(i, side, dist):
    """a rifle somebody else is firing. side 0 the Cape's, 1 Texas's: a lighter, sharper gun. dist 0 close, 1 across the street, 2 across the field"""
    n = int((1.05, 1.5, 2.2)[dist] * SR); q = 800 + side * 100 + dist * 30 + i; s = R(q).uniform(.97, 1.03) * (1.06 if side else .94); g = (('ar', 'savage', 'ar') if side else ('tikka', 'mosin', 'ak'))[i % 3]; hi, lo = (('ar', 'ar') if side else ('mosin', 'tikka'))
    if dist == 0: x = sat(layer(shots('ar', 'near', speed=s) + shots(hi, 'near', speed=s), i, n, 1000, 0, CRACK) * .95 + layer(shots(g, 'back', speed=s), i, n, 170, 5600, E(BANG, .95)), 2.2) * .85 + layer(shots(lo, 'near', speed=.62 * s), i, n, 75, 300, E(PUNCH, .8), .004) * .55 + layer(shots(g, 'mid', speed=s), i, n, 2200, 0, GAS, .002) * .2; x = voice(sat(x, 1.5), [-26, -17, -10, -5, -2, -1, -1, -2, -3, -4, -4, -4, -4, -5, -7, -10, -13, -17, -24] if side else [-22, -13, -6, -2, 0, 0, -1, -3, -4, -5, -5, -5, -5, -6, -8, -11, -14, -18, -25]); x = sat(x / np.abs(x).max(), 1.7) + roll(q, n, .75) * .30
    elif dist == 1: x = sat(layer(shots(g, 'mid', speed=s), i, n, 700, 7000, E(CRACK, 1.5)) * .8 + layer(shots(g, 'mid', speed=.93 * s), i, n, 150, 3600, E(BANG, 1.15)), 1.9) * .85 + layer(shots(lo, 'mid', speed=.6 * s), i, n, 70, 280, PUNCH, .005) * .55; x = voice(sat(x, 1.3), [-26, -17, -10, -5, -2, 0, 0, -1, -2, -4, -5, -6, -8, -10, -13, -17, -22, -28, -36]); x = sat(x / np.abs(x).max(), 1.5) + roll(q, n, .9) * .62
    else: x = sat(layer(shots(g, 'far', speed=.92 * s), i, n, 130, 2400, E([(0, -8), (4, 0), (20, -2), (50, -8), (100, -17), (180, -30), (300, -55)], 1.25), .002), 1.5) + layer(shots(lo, 'far', speed=.5 * s), i, n, 60, 230, E(PUNCH, 1.3), .006) * .6; x = voice(x, [-24, -15, -8, -4, -1, 0, 0, -1, -2, -4, -7, -10, -14, -19, -25, -32, -40, -48, -56]); x = sat(x / np.abs(x).max(), 1.3) + roll(q, n, 1.15, bright=.6) * 1.05
    return done(x, fade=.25, hp=45)
def mg(i):
    """a belt-fed gun, from the wrong end"""
    n = int(.95 * SR); q = 1000 + i; s = R(q).uniform(.98, 1.02) * .86; x = sat(layer(shots('mosin', 'near', speed=s) + shots('ak', 'near', speed=s), i, n, 850, 0, E(CRACK, 1.15)) * .95 + layer(shots('tikka', 'back', speed=s) + shots('ak', 'back', speed=s) + shots('mosin', 'back', speed=s), i, n, 150, 5000, E(BANG, 1.0)), 2.4) * .85 + layer(shots('mosin', 'near', speed=.5 * s), i, n, 60, 260, E(PUNCH, .95), .004) * .8 + sub(n, 135, 52, .02, .12) * .45
    x = voice(sat(x, 1.6), [-18, -9, -3, 0, 0, 0, -2, -4, -5, -6, -6, -6, -6, -7, -9, -12, -15, -19, -26]); x = sat(x / np.abs(x).max(), 1.9); x = lay(x, CLACK(i), .036, -17) + roll(q, n, .7) * .26; return done(x, fade=.25, hp=40)
def cannon(i):
    """thirty millimetres on the turret of a carrier"""
    n = int(1.9 * SR); q = 1100 + i; s = R(q).uniform(.97, 1.03); x = sat(layer(shots('tikka', 'near', speed=.6 * s), i, n, 600, 0, E(CRACK, 2.2)) + layer(shots('mosin', 'back', speed=.44 * s) + shots('tikka', 'back', speed=.44 * s), i, n, 110, 4200, E(BANG, 1.6)), 2.8) * .85 + layer(shots('mosin', 'near', speed=.28 * s), i, n, 36, 200, E(PUNCH, 1.8), .006) + sub(n, 108, 36, .036, .24) * .95
    x = voice(sat(x, 1.8), [-6, -1, 0, -1, -2, -3, -4, -5, -6, -7, -7, -7, -8, -9, -11, -13, -16, -20, -27], b=.35); x = sat(x / np.abs(x).max(), 2.1); x = lay(x, piece('sks', 4, 1.735, .24, .55, 220), .07, -14) + roll(q, n, 1.0, .6) * .5; return done(x, fade=.3, hp=26)

def m338far(i):
    """the other marksman, somewhere over there"""
    n = int(2.9 * SR); s = R(1150 + i).uniform(.97, 1.03); x = sat(layer(shots('tikka', 'mid', speed=.85 * s), i, n, 500, 5200, E(CRACK, 2.)) * .7 + layer(shots('tikka', 'far', speed=.72 * s) + shots('mosin', 'far', speed=.72 * s), i, n, 110, 2800, E(BANG, 1.7), .002), 1.8) + layer(shots('mosin', 'far', speed=.4 * s), i, n, 42, 210, E(PUNCH, 1.8), .006) * .8
    x = voice(x, [-14, -6, -2, 0, 0, 0, -1, -2, -4, -6, -8, -11, -14, -18, -23, -29, -36, -44, -52], b=.35); return done(sat(x / np.abs(x).max(), 1.4) + roll(1150 + i, n, 1.3, .8, bright=.7) * 1.1, fade=.4, hp=34)
def rpg(i):
    """somebody else's launcher: the bang, and the motor pulling away"""
    n = int(2.2 * SR); r = R(1160 + i); t = np.arange(n) / SR; b = at4(i + 5); w = cut(cut(r.randn(n, 2), 'highpass', 420), 'lowpass', 6000); w = air(mold(w, [(0, -60), (60, -26), (160, -9), (420, -12), (900, -22), (1500, -38), (2200, -64)], a=.02, g=.05), [(0, 5000), (300, 6500), (900, 2600), (2200, 900)]); x = cut(fit(b, n), 'highpass', 60) * .85 + w * (.75 + .25 * np.sin(2 * np.pi * 34 * t))[:, None] * .8 + roll(1160 + i, n, .9) * .35; return done(sat(x / np.abs(x).max(), 1.6), fade=.3, hp=45)
def flak(i):
    """a shell opening up in the air, with nothing round it to hold the sound"""
    n = int(2.2 * SR); s = R(1170 + i).uniform(.92, 1.08); x = sat(layer(shots('tikka', 'far', speed=.34 * s) + shots('mosin', 'mid', speed=.34 * s), i, n, 80, 2600, E(BANG, 2.6), .003), 2.4) + layer(shots('mosin', 'near', speed=.2 * s), i, n, 38, 170, E(PUNCH, 2.6), .008) * .9; x = voice(x, [-9, -3, 0, 0, -1, -2, -3, -4, -6, -8, -10, -12, -15, -18, -22, -27, -33, -40, -48], b=.4); return done(sat(x / np.abs(x).max(), 1.9) + roll(1170 + i, n, 1.0, .7, bright=.6) * .8, fade=.35, hp=34)
def mortar(i):
    """a round leaving its tube a street away: a cough with a hole in the middle of it"""
    n = int(2.0 * SR); s = R(1180 + i).uniform(.95, 1.05); t = np.maximum(0, np.arange(n) - 72) / SR; f = 92 + 70 * np.exp(-t / .04); tube = np.repeat((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / .004) * np.exp(-t / .085))[:, None], 2, 1); x = layer(shots('colt', 'mid', speed=.3 * s) + shots('ppq', 'mid', speed=.3 * s), i, n, 80, 1500, E(BANG, 2.2), .004) + tube * .9 + layer(shots('mosin', 'mid', speed=.3 * s), i, n, 45, 190, E(PUNCH, 1.6), .006) * .7; x = voice(sat(x, 1.6), [-14, -6, -2, 0, 0, -1, -2, -4, -7, -10, -13, -16, -19, -22, -26, -31, -37, -44, -52], b=.35); return done(sat(x / np.abs(x).max(), 1.5) + roll(1180 + i, n, .95, .8, bright=.7) * .6, fade=.3, hp=36)

# ------------------------------------------------------------------ blasts: a rifle shot played four to seven times slower has the shape of one
def blast(i, big):
    """big 0: a grenade, a hard slap and a thump. big 1: a car, a wall, a shell: the slap, the ground coming up, and a long roll"""
    n = int((3.0, 4.8)[big] * SR); q = 1200 + big * 50 + i; s = R(q).uniform(.94, 1.06); k = (1.35, 1.8)[big]; v = (.27, .165)[big] * s
    slap = layer(shots('tikka', 'near', speed=.55 * s) + shots('mosin', 'near', speed=.5 * s) + shots('ar', 'side', speed=.45 * s), i, n, 650, 0, E([(0, 0), (3, 0), (9, -5), (22, -11), (50, -20), (110, -34), (200, -56)], k)); body = layer(shots('mosin', 'back', speed=v * 1.25) + shots('tikka', 'back', speed=v * 1.25) + shots('ak', 'back', speed=v * 1.2), i, n, 95, 3400, E([(0, -8), (6, 0), (40, -1), (100, -7), (210, -15), (380, -25), (700, -40), (1200, -64)], k), .003)
    low = layer(shots('mosin', 'near', speed=v * .72) + shots('tikka', 'near', speed=v * .72), i, n, 28, 170, E([(0, -10), (12, 0), (90, -1), (190, -7), (360, -17), (620, -31), (1000, -54)], k), .01); push = sub(n, (96, 78)[big], (31, 24)[big], (.05, .09)[big], (.42, .85)[big], .25)
    r = R(q + 7); grit = np.zeros((n, 2)); m = int((150, 420)[big]); at = 72 + (r.gamma(1.6, (.10, .20)[big], m) * SR).astype(int); g = r.lognormal(-1.1, .8, m)
    for a, h in zip(at, g):
        L = int(r.uniform(.0015, .012) * SR)
        if a + L < n: p = r.uniform(.15, .85); w = r.randn(L) * np.exp(-np.arange(L) / (L * .28)); grit[a:a + L] += w[:, None] * h * np.array([1 - p, p])
    grit = cut(cut(grit, 'highpass', 900), 'lowpass', 7500); grit /= np.abs(grit).max(); L = FAR(.22, 6.) if big else FAR(.36, 6.); e = E(ROLL, (1.0, 1.75)[big]); rl = mold(cut(cut(fit(pickup(L, i), n), 'highpass', 34), 'lowpass', 2600), e, up=66, a=.05, g=.12) + .8 * np.roll(mold(cut(cut(fit(pickup(L, i + 3), n), 'highpass', 34), 'lowpass', 2200), e, up=66, a=.05, g=.12), 900, 0)[:, ::-1]
    x = sat(slap * 1.35 + body * 1.1, 3.2) * .85 + low * 1.15 + push * 1.1; x = voice(sat(x, 1.8), lift([-3, 0, 0, -1, -2, -3, -4, -5, -6, -7, -7, -8, -8, -9, -11, -13, -16, -21, -28], -1.1, 1.8) if not big else lift([0, 1, 0, -1, -2, -3, -4, -5, -6, -7, -8, -9, -10, -11, -13, -16, -19, -24, -31], -1.1, 1.6), b=(.45, .7)[big])
    x = sat(x / np.abs(x).max(), 2.7) + air(rl, [(0, 7000), (300, 3200), (1200, 1000), (4600, 380)]) * (.9, 1.5)[big] + grit * (.09, .12)[big]; return done(mono_low(x, 120), fade=.5, hp=22)

def battle():
    """the war further off, going on without you: twenty-four seconds of it, and the end runs into the beginning"""
    L = 24.; n = int(L * SR); y = np.zeros((n, 2)); r = R(77); A = [other(i, 0, 2) for i in range(6)]; B = [other(i, 1, 2) for i in range(6)]; M = [cut(mg(i), 'lowpass', 1500) * .8 + .5 * np.pad(other(i, 0, 2), ((0, 0), (0, 0)))[:len(mg(i))] for i in range(3)]; X = [cut(blast(i, 1), 'lowpass', 700) for i in range(4)]
    def add(x, t, g, pan, hz):
        x = cut(x, 'lowpass', hz); m = x.mean(1, keepdims=True); z = (m * np.array([np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)]) * 1.3 + x * .35) * undb(g); k = (int(t * SR) + np.arange(len(z))) % n; np.add.at(y, k, z)
    t = 0.
    while t < L:
        u = r.uniform(); pan = r.uniform(.05, .95); g = r.uniform(-21, -7); hz = float(np.clip(3400 * undb(g + 7) * r.uniform(.8, 1.4), 520, 4200)); s = A if r.uniform() < .5 else B
        if u < .50: k = r.randint(2, 6); d = r.uniform(.095, .112); [add(s[r.randint(6)], t + i * d + r.uniform(0, .006), g, pan, hz) for i in range(k)]
        elif u < .74: k = r.randint(6, 14); d = r.uniform(.078, .092); [add(M[r.randint(3)], t + i * d, g - 1, pan, hz) for i in range(k)]
        else: k = r.randint(1, 4); [add(s[r.randint(6)], t + i * r.uniform(.3, .7), g + 1, pan, hz) for i in range(k)]
        t += r.exponential(1.15) + .08
    for t in np.arange(1.6, L, 4.8) + r.uniform(-1.3, 1.3, 5): add(X[r.randint(4)], t, r.uniform(-11, -4), r.uniform(.15, .85), r.uniform(300, 700))
    p = int(.06 * SR); y = cut(np.concatenate([y[-SR:], y, y[:SR]]), 'highpass', 34)[SR - p:SR + n + p]; return np.tanh(y / np.abs(y).max() * 1.5) / np.tanh(1.5) * undb(-6)

# ------------------------------------------------------------------ rounds going past your head
def snap(i):
    """faster than sound: the air closing behind it. Some of them are followed by the sound of the bullet itself"""
    n = int(.5 * SR); r = R(1300 + i); t = np.arange(n) / SR; x = np.zeros((n, 2)); a = 72
    for k, (dt, g) in enumerate(((0, 1.), (r.uniform(.0021, .0042), -.62), (r.uniform(.006, .011), .34), (r.uniform(.014, .024), -.2))):
        L = int(r.uniform(.00028, .00042) * SR * (1 + k * .5)); b = a + int(dt * SR); w = np.linspace(1, -1, L) * g; p = .5 + (r.uniform(-.25, .25) if k else 0); x[b:b + L] += w[:, None] * np.array([1 - p, p]) * 2
    c = layer(shots('ar', 'side', speed=1.25), i, n, 1500, 0, [(0, -4), (1, 0), (4, -7), (10, -15), (24, -25), (50, -38), (90, -60)]); x = sat(x * 1.6 + c * .9 + layer(shots('ar', 'near', speed=.9), i, n, 380, 2600, [(0, -9), (3, -5), (12, -10), (28, -20), (60, -36), (100, -60)]) * .8, 2.2)
    if i % 2: f = r.uniform(2600, 3600) * (.5 + .5 / (1 + np.exp((t - .055) / .022))); w = cut(r.randn(n, 2), 'highpass', 900); m = np.sin(2 * np.pi * np.cumsum(f + 90 * np.sin(2 * np.pi * 71 * t)) / SR); h = np.exp(-((t - .035) / .055) ** 2 * (t < .035)) * np.exp(-np.maximum(0, t - .035) / .075); x += (m[:, None] * .5 + w * .30) * (h * .16)[:, None]
    return done(x, hp=160)

# ------------------------------------------------------------------ where you are when you fire: laid under your own shots, and cut short by the next one
def ir(n, rt, seed, early=(), dense=0., tilt=1.):
    """the echo of a place. rt: seconds to die away at 125 Hz, 500 Hz, 2 kHz, 8 kHz. early: (seconds, dB, left-to-right 0..1)"""
    r = R(seed); y = np.zeros((n, 2)); t = np.arange(n) / SR
    for (lo, hi), T_ in zip(((60, 250), (250, 1000), (1000, 4000), (4000, 14000)), rt): w = cut(cut(r.randn(n, 2), 'highpass', lo), 'lowpass', hi); y += w / w.std() * (np.exp(-6.9 * t / T_) * tilt ** (np.log2(lo / 60) / 2))[:, None]
    y *= np.minimum(1, np.maximum(0, t - dense) / .02)[:, None] * .055
    for d, g, p in early: a = int(d * SR); L = int((.0006 + d * .035) * SR); w = r.randn(L, 1) * np.hanning(L)[:, None]; w /= np.sqrt((w ** 2).sum()); w = cut(w, 'lowpass', max(1400., 9000 * np.exp(-d * 5))); y[a:a + L] += w[:n - a] * undb(g) * np.array([np.cos(p * np.pi / 2), np.sin(p * np.pi / 2)])
    return y
def wash(x, h): return np.stack([fftconvolve(x[:, k], h[:, k]) for k in (0, 1)], 1)
def place(kind, i):
    q = 1400 + i; r = R(q); core = layer(shots('tikka', 'back') + shots('mosin', 'back') + shots('ar', 'back'), i, int(.2 * SR), 90, 7000, E(BANG, .9)) + layer(shots('mosin', 'near', speed=.55), i, int(.2 * SR), 55, 260, PUNCH, .004)
    if kind == 'field': n = int(2.4 * SR); return done(roll(q, n, 1.05, low=1.15), -1, .3, 34)
    if kind == 'lake': n = int(3.4 * SR); a = roll(q, n, .8); e = roll(q + 3, n, .75, bright=.42); b = np.zeros((n, 2)); b[int(.72 * SR):] = e[:n - int(.72 * SR)]; c = np.zeros((n, 2)); c[int(1.55 * SR):] = e[:n - int(1.55 * SR), ::-1]; return done(a + .55 * b + .24 * c, -1, .4, 34)
    if kind == 'town': n = int(2.1 * SR); e = [(d * r.uniform(.94, 1.06), g, p) for d, g, p in ((.038, -5, .9), (.052, -6, .1), (.081, -7, .8), (.118, -8, .2), (.163, -9, .6), (.214, -10, .95), (.283, -12, .05), (.366, -14, .7), (.471, -17, .3), (.610, -20, .5))]; h = ir(n, (1.7, 1.5, 1.05, .5), q, e, .06); x = wash(core, h)[:n]; return done(x / np.abs(x).max() + .5 * roll(q, n, .8), -1, .3, 36)
    if kind == 'room': n = int(.85 * SR); e = [(d * r.uniform(.92, 1.08), g, p) for d, g, p in ((.0041, -1, .8), (.0063, -2, .2), (.0088, -2, .6), (.0121, -3, .9), (.0157, -4, .1), (.0208, -5, .7), (.0266, -6, .3), (.0345, -8, .5))]; h = ir(n, (.62, .50, .40, .24), q, e, .004, 1.15); x = wash(core, h)[:n]; return done(sat(x / np.abs(x).max(), 1.8), -1, .1, 48)
    if kind == 'steel':
        n = int(2.6 * SR); e = [(d * r.uniform(.94, 1.06), g, p) for d, g, p in ((.009, -2, .8), (.016, -3, .2), (.027, -4, .6), (.041, -5, .9), (.062, -6, .1), (.094, -8, .7), (.139, -9, .3), (.2, -11, .5))]; h = ir(n, (2.4, 2.3, 1.7, .7), q, e, .01, 1.1); t = np.arange(n) / SR; ring = np.zeros((n, 2))
        for _ in range(46): f = 180 * 2 ** r.uniform(0, 4.1); p = r.uniform(); ring += (np.sin(2 * np.pi * f * t + r.uniform(0, 6.28)) * np.exp(-t * r.uniform(2.2, 6.) * (f / 600) ** .45) * r.uniform(.3, 1))[:, None] * np.array([1 - p, p])
        x = wash(core, h + ring * .010)[:n]; return done(x, -1, .3, 40)

# ------------------------------------------------------------------ the gun in the hands
def hand(parts, dur, hp=70, drive=1.5, low=0.):
    """moves cut out of the handling recordings: [gun, recording, from (s), how long, lands at (s), dB, speed]. The microphone was close and so are you"""
    n = int(dur * SR); x = np.zeros((n, 2))
    for g, i, t, d, a, v, s in parts: x = lay(x, piece(g, i, t, d, s, hp), a, v)
    if low: x += sub(n, 170, 85, .012, .055, t0=int((parts[0][4]) * SR) + 48) * low
    return done(sat(x / np.abs(x).max(), drive), -1, .02, hp * .7)
HANDS = {
    'mag_in': lambda: hand([('ar', 4, 1.262, .17, 0, 0, 1.), ('ar', 4, .952, .10, .004, -12, .9)], .20, low=.38), 'mag_out': lambda: hand([('ar', 3, 1.452, .10, 0, 0, 1.), ('ar', 3, 1.600, .14, .10, -2, 1.)], .26, low=.12), 'bolt': lambda: hand([('ar', 13, 1.195, .17, 0, 0, .95)], .20, low=.42),
    'mag_in_p': lambda: hand([('ppq', 4, .915, .14, 0, 0, 1.)], .17, low=.24), 'mag_out_p': lambda: hand([('ppq', 3, .812, .26, 0, 0, 1.)], .28), 'bolt_p': lambda: hand([('ppq', 17, 1.15, .13, 0, 0, .98)], .16, low=.28), 'dry': lambda: hand([('ar', 21, .338, .10, 0, 0, 1.)], .12), 'dry_p': lambda: hand([('ppq', 27, 1.535, .12, 0, 0, 1.)], .14),
    'bolt_up': lambda: hand([('tikka', 6, 4.335, .12, 0, 0, .95)], .15, low=.12), 'bolt_back': lambda: hand([('tikka', 9, .315, .21, 0, 0, 1.)], .24, low=.18), 'bolt_fwd': lambda: hand([('tikka', 12, 2.455, .15, 0, 0, 1.)], .18, low=.15), 'bolt_dn': lambda: hand([('tikka', 16, 1.165, .12, 0, 0, .95)], .15, low=.25),
    'bolt_back_h': lambda: hand([('sks', 3, .50, .15, 0, 0, .72)], .24, low=.35), 'bolt_fwd_h': lambda: hand([('sks', 4, 1.735, .15, 0, 0, .70)], .24, low=.6), 'gun_rack': lambda: hand([('sks', 5, 1.09, .13, 0, -3, .62), ('sks', 5, 1.29, .15, .27, 0, .62)], .54, low=.0), 'mag_in_h': lambda: hand([('ar', 4, 1.262, .17, 0, 0, .74), ('ar', 4, .952, .10, .004, -9, .7)], .26, low=.6), 'mag_out_h': lambda: hand([('ar', 3, 1.452, .10, 0, 0, .76), ('ar', 3, 1.600, .14, .12, -2, .76)], .33, low=.2)}

MAKE = {'shot_player': (m7, 6, 2), 'shot_pistol': (m18, 5, 2), 'shot_338': (m338, 3, 2), 'shot_107': (m107, 3, 2), 'shot_50p': (fifty, 6, 2), 'shot_50': (fiftyfar, 4, 1), 'shot_40': (m32, 3, 2), 'rocket': (at4, 2, 2), 'shot_mg': (mg, 4, 1), 'tank_shot': (heavy, 3, 2), 'tank_mg': (coax, 5, 2), 'autocannon': (cannon, 3, 2), 'shot_far_338': (m338far, 0, 1), 'rpg': (rpg, 2, 1), 'flak': (flak, 3, 1), 'mortar': (mortar, 0, 1), 'explosion_small': (lambda i: blast(i, 0), 4, 2), 'explosion_big': (lambda i: blast(i, 1), 4, 2), 'whiz': (snap, 8, 1), 'battle_loop': (battle, 0, 2),
    **{f'shot_{d}{s}': ((lambda k, j: lambda i: other(i, k, j))(k, j), 5, 1) for j, d in enumerate(('near', 'mid', 'far')) for k, s in enumerate(('', 'x'))}, **{f'tail_{k}': ((lambda k: lambda i: place(k, i))(k), 3 if k in ('field', 'town') else 2, 2) for k in ('field', 'town', 'room', 'steel', 'lake')}, **{k: (f, 0, 1) for k, f in HANDS.items()}}
def caught():
    """a round comes home: the shot runs backwards into the muzzle, and the bolt shuts on it"""
    g = m7(1); k = int(.030 * SR); n = int(.30 * SR); x = np.zeros((n, 2)); rise = cut(g[72:72 + k], 'highpass', 240)[::-1]; x[:k] = rise / np.abs(rise).max() * (np.linspace(0, 1, k) ** 1.6)[:, None] * .8
    b = hand([('ar', 13, 1.195, .17, 0, 0, .95), ('ar', 4, 1.262, .10, .012, -7, 1.12)], .24, low=.5); x[k:k + len(b)] += b[:n - k]; body = cut(cut(g[72:72 + int(.10 * SR)], 'lowpass', 420), 'highpass', 70); x[k:k + len(body)] += body / np.abs(body).max() * .55 * np.exp(-np.arange(len(body)) / SR / .022)[:, None]
    return done(sat(x / np.abs(x).max(), 1.5), -1, .04, 60)
MAKE['catch'] = (caught, 0, 1)
if __name__ == '__main__':
    for k in sys.argv[2:] or MAKE:
        f, c, ch = MAKE[k]
        for i in range(max(1, c)): x = f(i) if c or f.__code__.co_argcount else f(); save(f'{k}_{i}' if c else k, x, ch, 'v5' if k == 'battle_loop' else '224k' if c and ch == 2 and len(x) < SR * 1.3 else '160k' if ch == 2 else '96k')
        print(f'{k:18s}{max(1, c)} x {len(x) / SR:.2f} s', flush=True)
