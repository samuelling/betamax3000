"""What you hear that is neither a gun nor a voice: feet, brass, glass, doors, falling walls, weather, birds, the tape machine. Cut out of free recordings (Freesound, all CC0) and put together again.
The numbers are rows of the mirror the recordings come from; reels.json says who made each of them and what it is called on Freesound.
  python3 tools/reels.py fetch <folder>       gets the recordings
  python3 tools/reels.py <folder> [name …]    writes sounds/<name>.mp3 (and, with OUT=folder, wav files to look at)"""
import sys, os, json, glob, time, functools, numpy as np, soundfile as sf
from scipy.signal import stft, istft, lfilter, resample_poly, butter, sosfilt, sosfiltfilt
from fractions import Fraction
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(HERE, 'tools')); LIB = sys.argv[1] if len(sys.argv) > 1 else '.'
from guns import SR, cut, undb, db, sat, save, sub, ir, wash, R, mono_low
MIRROR = 'https://datasets-server.huggingface.co/rows?dataset=MoamenElSayed%2Ffreesound-commercial-50k&config=default&split=train&offset={}&length=1'

# ------------------------------------------------------------------ scissors and glue
@functools.lru_cache(None)
def clip(n):
    x, sr = sf.read(glob.glob(f'{LIB}/{n}.*[!n]')[0], always_2d=True); assert sr == SR; return x.mean(1)
def edge(x, i=.0008, o=.02):
    x = x.copy(); a = max(1, int(i * SR)); b = max(1, min(len(x) // 2, int(o * SR))); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2; return x
def c(n, a=0., b=None, speed=1., i=.0008, o=.02, hp=0, lp=0, gate=0):
    """from a to b seconds of one recording, at full level. speed under one: slower and lower. gate: take that many decibels of its hiss away"""
    x = clip(n); x = gated(n, gate) if gate else x; x = x[max(0, int(a * SR)):None if b is None else int(b * SR)].copy()
    if speed != 1: r = Fraction(1 / speed).limit_denominator(97); x = resample_poly(x, r.numerator, r.denominator)
    if hp: x = cut(x, 'highpass', hp)
    if lp: x = cut(x, 'lowpass', lp)
    x = edge(x, i, o); return x / (np.abs(x).max() + 1e-9)
@functools.lru_cache(None)
def gated(n, amt):
    """what is there all the time in a recording is the room and the tape: turned down wherever nothing else is going on"""
    x = clip(n); f, t, X = stft(x, SR, nperseg=1024, noverlap=768); A = np.abs(X); k = max(8, int(A.shape[1] * .12)); q = np.argsort(A.sum(0))[:k]; N = np.median(A[:, q], 1)[:, None] * 1.6; g = np.clip((A / (N + 1e-12) - 1) / 3, 0, 1); g = np.maximum(g, undb(-amt)); g = np.apply_along_axis(lambda v: np.convolve(v, np.ones(3) / 3, 'same'), 0, g); y = istft(X * g, SR, nperseg=1024, noverlap=768)[1]; return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]
def spots(n, gap=.2, rel=-20, a=0., b=1e9):
    """where in a recording something happens: [from, to, how loud], loudest first"""
    x = np.abs(clip(n)); w = 192; m = x[:len(x) // w * w].reshape(-1, w).max(1); d = db(m); th = max(d.max() + rel, np.percentile(d, 10) + 9); o = []; i = 0
    while i < len(d):
        if d[i] > th:
            j = l = i
            while j < len(d) and (j - l) * .004 < gap: l = j if d[j] > th else l; j += 1
            o.append((i * .004, (l + 1) * .004, d[i:l + 1].max(), d[max(0, i - 25):max(1, i - 2)].mean())); i = j
        else: i += 1
    return sorted([s for s in o if a <= s[0] < b], key=lambda s: s[3] - s[2])
def takes(n, k, L=.4, gap=.2, pre=.003, rel=-16, a=0., b=1e9, **o):
    """the k cleanest events of a recording, each L seconds long"""
    s = sorted(spots(n, gap, rel, a, b)[:max(k * 2, 6)], key=lambda s: -s[2])[:k]; return [c(n, q[0] - pre, q[0] - pre + L, **o) for q in sorted(s)]
def put(n, *parts):
    """[sound, at (s), dB] laid over each other in n seconds"""
    x = np.zeros(int(n * SR))
    for y, t, g in parts: a = int(t * SR); m = min(len(y), len(x) - a); x[a:a + m] += y[:m] * undb(g)
    return x
def tilt(x, lo=0, hi=0, f=700): b = sosfilt(butter(1, f, 'lowpass', fs=SR, output='sos'), x); return b * undb(lo) + (x - b) * undb(hi)
def bell(x, f, g, q=1.): A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); return lfilter(np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]) / (1 + al / A), [1, -2 * np.cos(w) / (1 + al / A), (1 - al / A) / (1 + al / A)], x)
def fall(x, *pts): return x * undb(np.interp(np.arange(len(x)) / SR, [p[0] for p in pts], [p[1] for p in pts]))
def tight(x, f=240, *pts):
    """let go of the lows early: a round that lands is a slap, not a rumble"""
    lo = sosfiltfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x); return x - lo + fall(lo, *(pts or ((0, 0), (.045, 0), (.12, -14), (.24, -34))))
def sharp(x, k=.45, pre=.0008):
    """begin where it hits, not where somebody's arm starts to move"""
    i = int(np.argmax(np.abs(x) > k * np.abs(x[:int(.12 * SR)]).max())); return edge(x[max(0, i - int(pre * SR)):], pre, .002)
def thud(L, f0, f1, tau=.02, d=.09, g=0): n = int(L * SR); return edge(sub(n, f0, f1, tau, d, .22, 24)[:, 0], .0005, .02) * undb(g)
def k_loud(x, w):
    y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169619810638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x)); C = np.concatenate([[0], np.cumsum(np.concatenate([y, np.zeros(int(.4 * SR))]) ** 2)]); m = int(w * SR); return -.691 + 10 * np.log10((C[m:] - C[:-m]).max() / m + 1e-12)
def at(x, lufs, top=-1., hp=35, fo=.02, w=.05):
    """as loud as it should feel over its loudest twentieth of a second; what sticks out above the ceiling is leaned on, not cut off"""
    x = edge(cut(x, 'highpass', hp), .0004, fo); x = x / np.abs(x).max(); d = 1.
    for _ in range(24):
        y = np.tanh(x * d) / np.tanh(d) if d > 1.02 else x; y = y / np.abs(y).max() * undb(top); q = k_loud(y, w)
        if q >= lufs: break
        d *= 1.18
    return y * undb(min(0, lufs - k_loud(y, w)))
def two(a, b, f=170):
    """two takes, one for each ear, that share their lows"""
    n = max(len(a), len(b)); s = np.zeros((n, 2)); s[:len(a), 0] = a; s[:len(b), 1] = b; return mono_low(s, f)
def grain(xs, L, w=.16, seed=1, spread=.25):
    """a sound that goes on: short pieces of the same thing laid over one another, end joined to beginning"""
    r = R(seed); n = int(L * SR); y = np.zeros(n); m = int(w * SR); win = np.hanning(m); h = m // 4
    for a in range(0, n, h):
        x = xs[r.randint(len(xs))]; i = r.randint(0, max(1, len(x) - m)); p = x[i:i + m]; p = np.pad(p, (0, m - len(p))) * win; e = np.sqrt((p ** 2).mean()) + 1e-6; p = p / e * undb(r.uniform(-spread * 10, spread * 6)); k = (a + np.arange(m)) % n; y[k] += p
    return y / np.abs(y).max()
def ring_loop(n, a, L, x=1.2, **o):
    """L seconds of a recording whose end runs back into its beginning"""
    m = int(x * SR); y = c(n, a, a + L + x, i=.0001, o=.0001, **o); t = np.linspace(0, np.pi / 2, m); h = y[int(L * SR):int(L * SR) + m]; z = y[:int(L * SR)].copy(); z[:len(h)] = z[:len(h)] * np.sin(t)[:len(h)] + h * np.cos(t)[:len(h)]; return z
def sweep(x, L, *pts):
    """L seconds of it, played at a speed that changes on the way: pts [(s, how fast)]"""
    t = np.arange(int(L * SR)) / SR; v = np.interp(t, [p[0] for p in pts], [p[1] for p in pts]); return edge(np.interp(np.cumsum(v), np.arange(len(x)), x, right=0.), .003, .004)
def looped(y, pad=.06):
    """the game leaves out the first and last .06 s of a loop, where an mp3 is not to be trusted: give it that much more at both ends"""
    p = int(pad * SR); return np.concatenate([y[-p:], y, y[:p]])
def room(x, L=.5, rt=(.4, .32, .26, .15), wet=-12, seed=3): h = ir(int(L * SR), rt, seed, [(.006, -3, .5), (.011, -5, .2), (.017, -6, .8), (.026, -9, .5)], .006); y = wash(np.stack([x, x], 1), h)[:len(x) + int(L * SR)].mean(1); o = np.zeros(len(y)); o[:len(x)] = x; return o + y / np.abs(y).max() * undb(wet)

# ------------------------------------------------------------------ feet. A boot is a weight coming down, the ground giving way under it, and a little of what you carry
KIT = lambda: [c(20896, t, t + .30, hp=900, gate=14, o=.12) for t in (.5, 1.35, 2.62, 3.9, 5.2, 6.45, 7.7, 8.8, 9.6)]
CLOTH = lambda i, L=.34: c((16817, 32881, 21223, 1176, 42564, 18980, 18848, 44872)[i % 8], .02, .02 + L, hp=250, o=.14)
SHORT = ((0, 0), (.05, 0), (.13, -7), (.30, -22))
def step_sand(i):
    a = fall(c(1834, (2.612, 1.500, 4.890, 7.030, 7.725, 10.015)[i], (2.612, 1.500, 4.890, 7.030, 7.725, 10.015)[i] + .36, gate=10, o=.12), (0, 0), (.10, 0), (.20, -5), (.36, -18)); b = takes(29696, 8, .34, .1, hp=800, o=.12)[i]; return at(put(.40, (tilt(a, 2, 1, 500), 0, 0), (b, .010, -6)), -17.5, fo=.1)
def step_grass(i):
    a = c(17121, (4.965, 10.535, 9.0, 3.80, 2.735, 5.565)[i], (4.965, 10.535, 9.0, 3.80, 2.735, 5.565)[i] + .30, hp=120, o=.12); b = fall(c(1834, (7.030, 10.015, 2.612, 4.890, 1.500, 7.725)[i], (7.030, 10.015, 2.612, 4.890, 1.500, 7.725)[i] + .3, lp=900, gate=10), *SHORT); d = takes(44102, 8, .32, .1, hp=900, o=.12)[i]; return at(put(.40, (a, .004, -1), (b, 0, 0), (d, .012, -6)), -17.5, fo=.1)
def step_gravel(i):
    n = (22950, 39278, 1639, 34247, 42119, 34915)[i]; a = c(n, .015, .36, o=.12); b = c((43097, 15247, 26356, 43227, 34386, 46921)[i], .02, .36, .95, o=.12); return at(put(.40, (a, 0, 0), (b, .006, -2), (fall(c(1834, (7.030, 10.015, 2.612, 4.890, 1.500, 7.725)[i], (7.030, 10.015, 2.612, 4.890, 1.500, 7.725)[i] + .3, lp=700, gate=10), *SHORT), 0, -4)), -17.5, fo=.1)
def step_hard(i):
    """a boot on asphalt: the heel comes down with a man's weight on it, then the sole, and a little grit. It is a dull sound; the click of a heel belongs to a dancer"""
    q = (.695, 7.265, 3.715, 7.795, 8.305, 10.445)[i]; w = (8.262, 9.455, 10.236, 11.012, 6.362, 7.128)[i]; e = (7.030, 10.015, 2.612, 4.890, 1.500, 7.725)[i]
    a = fall(c(2703, q, q + .30, gate=10, lp=6500, i=.0025), *SHORT); b = fall(c(12234, w, w + .26, hp=70, gate=12, lp=6000, i=.0025), *SHORT); g = fall(c(1834, e, e + .32, gate=10, lp=1500, i=.002), (0, 0), (.09, 0), (.18, -7), (.32, -20)); return at(tilt(put(.36, (a, 0, -2), (b, .003, -2), (g, 0, 0)), 1.5, -1, 650), -17.5, fo=.12)
def step_wood(i):
    a = fall(takes(25731, 8, .36, .12)[i], (0, 0), (.08, 0), (.18, -6), (.36, -16)); b = takes(19654, 24, .24, .1, a=100)[i * 3]; return at(put(.40, (a, 0, 0), (b, .001, -1), (c(34862, .5 + .16 * i, .75 + .16 * i, hp=300, gate=14, o=.1), .03, -17)), -17, fo=.1)
def step_metal(i):
    t = (.275, 1.535, 2.462, 3.885, 1.535, 3.885)[i]; a = fall(c(3886, t, t + .42, (1, 1, 1, 1, .92, .94)[i], o=.2), (0, 0), (.06, 0), (.16, -6), (.42, -22)); b = fall(c(2703, (.695, 7.265, 3.715, 7.795, 8.305, 10.445)[i], (.695, 7.265, 3.715, 7.795, 8.305, 10.445)[i] + .2, hp=500, gate=10), *SHORT); return at(put(.46, (a, 0, 0), (b, 0, -5)), -17, fo=.14)
def step_water(i):
    a = c(*((31755, 12.15, 12.62), (31755, 16.80, 17.3), (22310, 3.37, 3.85), (22310, 10.97, 11.5), (31755, 5.13, 5.65))[i], hp=160, o=.15); b = c(20080, *((.33, .85), (2.56, 3.1), (5.27, 5.8), (6.0, 6.5), (.6, 1.1))[i], gate=12, hp=250, o=.2); d = c(42826, .93 + .2 * i, 1.35 + .2 * i, o=.15); return at(put(.60, (a, 0, 0), (b, .01, -2), (d, 0, -4)), -16, fo=.15)
def gear(i): return at(put(.40, (CLOTH(i), 0, 0), (KIT()[i + 1], .015, -5), (takes(33556, 8, .32, .15, hp=300, o=.12)[i], .01, -6)), -23, hp=180, fo=.12)
def cloth(i):
    """what moves with every single step: sleeves, trousers, a strap. No metal in it: a buckle that clicks once is a buckle, one that clicks at every step is a toy"""
    return at(put(.40, (c((16817, 32881, 21223, 1176, 42564, 18980, 18848, 44872)[i % 8], .02, .40, hp=150, lp=2600, i=.040, o=.22), 0, 0), (takes(33556, 8, .34, .15, hp=110, lp=1300, i=.030, o=.18)[i], .01, -4)), -25, hp=100, fo=.18)
def landing(i):
    b = (c(30406, .366, .74, .9, o=.15), c(36938, .03, .42, .9, o=.15), c(4939, 2.297, 2.65, o=.15))[i]; return at(put(.55, (b, 0, 0), (takes(27534, 4, .3, lp=400, o=.12)[i], 0, -2), (KIT()[i + 2], .018, -9), (CLOTH(i + 2), .03, -8), (KIT()[i + 5], .10, -14), (takes(33556, 6, .4, .15, hp=300, o=.2)[i], .01, -8)), -13.5, fo=.15)

def scrape_sand(): return looped(at_loop(grain([c(1834, 2.66, 3.0, gate=8, hp=180), c(1834, 7.76, 8.2, gate=8, hp=180), c(1834, 9.12, 9.45, gate=8, hp=180), c(41452, .15, 1.0), c(48419, .22, 1.1), c(34780, 40, 42, hp=500), c(5191, .1, 1.2)], 2.4, .20, 3, .2), -15.5))
def scrape_hard(): return looped(at_loop(grain([c(5191, .08, 1.2, hp=150), c(37360, .14, .82, hp=150), c(42733, .09, 1.0, hp=150), c(41838, .16, 1.25), c(10851, .2, 1.85), c(33691, .22, 1.0, hp=200)], 2.4, .22, 4, .15), -15.5))
def slide_in(i): return at(put(.72, (c(36938, (.035, .97)[i], (.24, 1.2)[i]), .02, -2), (c(30406, *((21.075, 21.48), (3.955, 4.3))[i], o=.15), .03, -4), (c((5191, 42733)[i], .05, .75, o=.4), .04, -2), (CLOTH(i, .5), .0, -3), (KIT()[i + 1], .05, -9), (KIT()[i + 4], .22, -13)), -13.5, fo=.3)
def slide_up(i): return at(put(.50, (CLOTH(i + 2, .42), 0, 0), (c(33556, *((23.72, 24.15), (16.77, 17.2))[i], o=.15), .02, -5), (KIT()[i + 3], .06, -8), (c(5191, .7, 1.1, o=.2), .0, -10)), -17, hp=90, fo=.15)

# ------------------------------------------------------------------ rounds arriving
DUST = lambda i: c((3685, 36666, 6381, 4234)[i % 4], (.22, .2, .1, .2)[i % 4], (.95, .95, .9, .9)[i % 4], hp=1200, o=.4)
def impact_sand(i):
    a = fall(c(1834, (2.612, 1.500, 4.890, 10.015)[i], (2.612, 1.500, 4.890, 10.015)[i] + .3, 1.25, gate=10), (0, 0), (.03, 0), (.10, -14), (.30, -30)); b = tight(sharp(c(10749, (17.165, 8.495, 24.495, 18.555)[i], (17.165, 8.495, 24.495, 18.555)[i] + .25, .85, o=.1))); g = c(49582, .02, .5, (.62, .55, .7, .6)[i], lp=9000, o=.3)
    s = fall(c(*((9085, .43, 1.1), (22548, .27, .95), (34780, 40.0, 40.7), (34780, 14.0, 14.7))[i], hp=900, o=.4), (0, 0), (.6, -14)); return at(put(.62, (a, 0, 0), (b, 0, -2), (g, .004, -8), (s, .03, -13)), -13, fo=.2)
def impact_rock(i): a = c((41773, 26018)[i % 2], (.008, .036)[i % 2], .32, (1, 1, .88, .9)[i], o=.12); return at(put(.95, (tight(sharp(a)), 0, 0), (c(1185, 4.0, 4.25, 1.2 + .1 * i, hp=1500, o=.1), 0, -11), (DUST(i), .035, -13)), -12.5, fo=.3)
def impact_plaster(i): a = c((26018, 13992)[i % 2], (.036, .055)[i % 2], .30, (1.15, 1.1, 1.0, 1.25)[i], o=.1); k = c((21660, 48408)[i % 2], 0, .4, .9 + .1 * i, lp=2600, o=.2); return at(put(1.0, (tight(sharp(a)), 0, 0), (tight(sharp(k)), .001, -4), (DUST(i + 2), .03, -11), (DUST(i), .10, -17)), -13, hp=105, fo=.35)
def impact_wood(i): a = c(13992, .055, .42, (1, .87, 1.13, .95)[i], o=.12); k = (c(39366, .055, .30, 1), c(1019, .14, .42, 1), c(21660, 0, .35, 1.1), c(382, .10, .42, 1.1))[i]; return at(put(.62, (tight(sharp(a), 200, (0, 0), (.07, 0), (.2, -16)), 0, 0), (edge(sharp(k), .0006, .12), .001, -4)), -12.5, hp=125, fo=.2)
def impact_metal(i): a = c((42663, 5617)[i % 2], (.036, .016)[i % 2], .6, (1, 1, .84, 1.16, .92)[i], o=.2); p = (c(37087, .016, .45, 1.0, o=.2), c(1185, .0, .33, 1.1, o=.1), c(37087, .016, .45, .72, o=.2), c(1185, 2.0, 2.3, 1.3, o=.1), c(1185, 4.0, 4.26, .9, o=.1))[i]; z = [(c(1673, .035, .75, 1.05, o=.3), .008, -8)] if i in (2, 3) else []; return at(put(.85, (sharp(a), 0, 0), (sharp(p), 0, -4), *z), -12, fo=.25)
def impact_flesh(i): a = c((111, 11570, 38822, 16066)[i], (.008, .036, .085, .045)[i], .5, o=.15); q = c((23661, 11540, 23661, 11540)[i], .015, .2, (.8, .7, 1.1, 1)[i], o=.05); return at(put(.36, (tight(tilt(sharp(a), -1, 5, 500), 200, (0, 0), (.06, 0), (.16, -18)), 0, 0), (q, .004, -8), (c(29813, 26.5, 26.62, 1, hp=900, o=.06), .001, -15)), -14, hp=95, fo=.12)
def impact_glass(i): return at(put(1.3, (sharp(c((36205, 43787, 31713)[i], (.015, .085, .055)[i], (.95, 1.5, 1.25)[i], o=.4), .3), 0, 0)), -13, fo=.4, hp=120)
def glass(i):
    a = (c(358, .262, 1.62, o=.5), c(17451, .095, 2.2, o=.7), c(36152, 7.035, 8.5, o=.5), c(27557, .295, 1.6, o=.5))[i]; b = (c(29372, .015, .9, o=.3), c(36152, .135, 1.1, o=.3), c(27557, 3.715, 4.7, o=.3), c(29372, .015, .9, .9, o=.3))[i]; return at(put(2.1, (a, 0, 0), (b, .03, -5), (c(38362, 11.2, 12.6, hp=1500, gate=14, o=.5), .5, -20)), -11.5, fo=.6, hp=70)

# ------------------------------------------------------------------ brass, by what it falls on
def brass(i): a = (c(33514, .145, .60, o=.2), c(1846, .175, .75, o=.25), c(17519, .285, .8, o=.2), c(33470, .395, 1.15, o=.3), c(48539, .205, .7, o=.2), c(47359, .115, .6, o=.2))[i]; return at(put(.75, (a, 0, 0), (c(33470, .135, .24, hp=1500), .11 + .02 * i, -9)), -17, hp=700, fo=.2)
def brass_soft(i): a = c((33514, 17519, 48539)[i], (.145, .285, .205)[i], (.24, .38, .30)[i], .9, lp=5200, o=.05); s = takes(29696, 8, .16, .1, hp=700, o=.1)[i]; return at(put(.22, (a, 0, 0), (s, 0, -3)), -25, hp=400, fo=.08)
# ------------------------------------------------------------------ doors, walls, whole houses
def door_kick(i):
    a = (c(44897, 1.295, 2.05, o=.2), c(10125, .625, 1.2, o=.2), c(2782, 1.135, 1.65, o=.2))[i]; b = (c(1019, .14, .9, o=.3), c(382, .10, .9, o=.3), c(2696, 7.89, 8.4, gate=12, o=.3))[i]; d = (c(16170, .215, .6, o=.1), c(6309, .08, .55, o=.1), c(12311, .09, .76, o=.2))[i]
    return at(put(1.3, (sharp(a), 0, 0), (c(36938, .035, .24, .9), 0, -3), (sharp(b), .006, -4), (d, .11, -6), (DUST(i), .2, -18)), -10.5, fo=.35, hp=30)
def door_open(i): return at(put(1.55, (c(2782, 5.165, 5.5, hp=120), 0, -9 + 2 * i), (c(30350, (2.27, 4.78)[i], (3.70, 5.49)[i], o=.25), .10, 0)), -16.5, fo=.2)
def debris(i): return at(put(2.1, ((c(5184, .015, 2.1, o=.8), c(5184, 4.015, 6.1, o=.8), c(41841, 25.02, 26.7, o=.6), c(17054, 0, 1.7, .9, o=.5))[i], 0, 0), ((c(17054, .6, 1.6, .8), c(41841, 5.0, 6.9, o=.8), c(5184, 8.3, 10.2, o=.8), c(5184, 1.2, 2.9, o=.8))[i], .16, -5), (DUST(i), .3, -10), (c(4234, .14, 1.3, .7, o=.5), .5, -8)), -16.5, fo=.6)
def collapse(i):
    """the frame goes with a crack, the walls come down on each other, and what is left runs out over the floor"""
    k = ((4455, 5.14), (42228, .09), (4455, 18.45))[i]; crack = c(k[0], k[1], k[1] + (1.5, 2.9, 1.5)[i], gate=8, o=.6); fall1 = c(41522, *((8.0, 11.4), (16.3, 20.6), (8.6, 11.9))[i], i=.12, o=.9, gate=6); swell = c(4455, *((8.0, 10.4), (21.4, 23.9), (8.4, 10.4))[i], i=.35, o=.5, gate=8)
    low = cut(c(41522, 8.0, 10.6, .42, i=.1, o=2.2), 'lowpass', 190); bricks = c(17054, 0, 2.0, (.8, .72, .9)[i], o=.6); glass_ = c(28493, 2.4 + i, 5.2 + i, gate=14, hp=900, i=.2, o=1.4); settle = c(5184, *((4.0, 6.9), (8.0, 10.6), (0, 2.8))[i], .85, o=1.2); last = c(41841, *((5, 8.6), (10.1, 13.6), (.02, 3.2))[i], o=1.6)
    return at(put(7.2, (sharp(crack, .3), 0, -1), (fall1, .22, 0), (swell, .9, -3), (low, .25, 3), (bricks, .75, -4), (bricks, 1.6, -9), (glass_, .5, -15), (settle, 1.9, -8), (last, 3.4, -11)), -8.5, fo=1.6, hp=24, w=.4)
def creak(i):
    """a house that has begun to lean"""
    a = (c(43103, .08, 2.8, .72, o=.6), c(23623, .09, 1.28, .55, o=.4), c(9082, .3, 2.45, .8, o=.4))[i]; b = (c(9082, .9, 2.4, .7, o=.4), c(43103, .6, 2.6, .8, o=.5), c(22654, .5, 2.0, .6, o=.3))[i]; return at(put(2.9, (a, 0, 0), (b, .5, -3), (c(46546, (4.2, 6.0, 8.0)[i], (6.0, 7.8, 9.8)[i], gate=16, i=.15, o=.7), .1, -7), (c(49994, .148, .30, .8), .4 + .5 * i, -1), (c(44826, .045, .2, .6), 1.5 - .3 * i, -2), (c(5895, .128, .26, .7), 1.9 - .5 * i, -3)), -15, fo=.7, w=.4)
def groan(i):
    """thousands of tons leaning on the last plate that holds"""
    a = c((24786, 48951, 24786)[i], .02, (2.05, 2.4, 2.05)[i], (.62, .60, .48)[i], i=.12, o=1.2); b = c((48951, 24786, 48951)[i], .02, (2.4, 2.05, 2.4)[i], (.50, .66, .72)[i], i=.3, o=1.2); d = c(28975, (15.4, 7.0, 36.7)[i], (19.0, 9.2, 38.8)[i], (.7, .5, .55)[i], gate=14, hp=150, i=.2, o=1.6); return at(put(5.0, (tilt(a, 0, 4, 300), 0, 0), (tilt(b, 0, 4, 300), .9, -2), (d, .3, -12), (c(31409, .11, 2.8, .7, o=1.2), 1.4 + .4 * i, -13)), -12, fo=1.4, hp=30, w=.4)

# ------------------------------------------------------------------ water
def splash(i): return at(put(.9, ((c(31755, 12.15, 12.75, o=.2), c(31755, 5.13, 5.95, o=.3), c(1709, 28.0, 28.5, .8, o=.2), c(31755, 16.8, 17.4, .85, o=.2))[i], 0, 0), (c(42826, .93 + .3 * i, 1.6 + .3 * i, o=.3), .01, -4), (c(1709, (29.0, 30.0, 27.0, 26.0)[i], (29.6, 30.5, 27.5, 26.5)[i], hp=600), .16, -10)), -14.5, fo=.3)
def splash_big(i): return at(put(3.4, (c(42826, .92, 2.2, (.42, .36)[i], o=1.), 0, 0), (c(20080, (.3, 5.2)[i], (1.4, 6.9)[i], .6, gate=12, i=.01, o=.8), .05, -2), (c(49589, (55.2, 60.4)[i], (57.4, 62.5)[i], .8, i=.2, o=1.4), .2, -3), (c(31755, 20, 23, .9, i=.4, o=1.2), .7, -9)), -9.5, fo=1.2, hp=28, w=.4)

# ------------------------------------------------------------------ people
def hurt(i): return at(put(.50, ((c(6125, .045, .35, o=.08), c(18543, 2.63, 2.90, gate=12, o=.08), c(18543, 3.20, 3.50, gate=12, o=.12), c(18543, 5.515, 5.75, gate=12, o=.08), c(28521, 1.02, 1.50, gate=10, i=.004, o=.15))[i], 0, 0)), -12.5, hp=90, fo=.05)
def death(i): return at(put(1.0, (c(35400, *((104.43, 105.05), (52.24, 52.63), (53.62, 54.40), (30.21, 30.84), (28.61, 29.3), (4.20, 4.85))[i], (.84, .88, .82, .85, .80, .83)[i], o=.15), 0, 0), (CLOTH(i), .05, -10)), -14.5, hp=90, fo=.2)
def drop(i):
    """a man and everything he carries, all at once"""
    b = (c(14689, 6.415, 7.2, gate=10, o=.3), c(26372, 1.415, 2.4, gate=8, o=.4), c(15251, 13.625, 14.1, o=.2), c(4386, 2.635, 3.2, gate=10, o=.2))[i]; return at(put(1.05, (sharp(b, .3), 0, 0), (c(30406, 3.955, 4.3, .85, o=.2), .0, -3), (c(33556, 1.815, 2.35, o=.2), .015, -5), (c(27617, .005, .6, o=.2), .06, -9), (KIT()[i + 2], .12, -9), (KIT()[i + 4], .3, -13), (CLOTH(i), .2, -9)), -14, fo=.3)
def breath_in(): return at(c(16296, 17.10, 17.80, gate=12, i=.03, o=.12), -16, hp=200, fo=.1)
def breath_out(): return at(c(16296, 18.79, 19.72, gate=12, i=.02, o=.3), -15.5, hp=160, fo=.25)

# ------------------------------------------------------------------ hands, cloth and straps
def swing(i): return at(put(.5, (c(30895, .055, .385, (.92, 1.08)[i], o=.06), 0, 0), (c(26575, *((.21, .45), (1.905, 2.12))[i], .8, o=.06), .03, -5), (c(6086, .05, .6, 1.2), 0, -8), (CLOTH(i), .02, -7), (KIT()[i + 3], .05, -11)), -17, hp=60, fo=.15)
def thump(i): return at(put(.42, (c((31073, 18662)[i], (.036, .026)[i], .4), 0, 0), (c(30406, *((.366, .7), (3.955, 4.25))[i], .9), 0, -1), (c(19789, .05, .2, .8), 0, -9), (c(27617, .005, .4), .004, -8), (CLOTH(i), .02, -11)), -11.5, fo=.12)
def throw(i): return at(put(.5, (c(6086, .10, .75, 1.25, o=.1), 0, 0), (c(26575, 10.735, 10.93, .7, o=.05), .07, -7), (CLOTH(i + 4), .01, -5)), -19, hp=70, fo=.12)
def vault(i): return at(put(.70, (c((14083, 30125)[i], .038, .22), 0, -4), (c(36938, .97, 1.2, 1.1, o=.1), .0, -4), (CLOTH(i), .02, -4), (c(33556, *((1.815, 2.3), (16.77, 17.4))[i], o=.2), .05, -5), (KIT()[i + 2], .09, -8), (KIT()[i + 5], .33, -10), (takes(25731, 8, .3, .12)[i], .36, -6)), -14.5, fo=.2)
def pickup(i): return at(put(.62, (c(24202, *((2.045, 2.35), (10.115, 10.4))[i], gate=10, o=.1), 0, -2), (c(33556, *((23.72, 24.3), (1.815, 2.3))[i], o=.2), .02, 0), (c(17305, 9.535, 9.75, o=.08), .14, -5), (CLOTH(i + 1), .06, -7)), -17, hp=80, fo=.2)
def raise_(i): return at(put(.30, (CLOTH(i + 3, .24), 0, 0), (KIT()[i], .015, -8), (c(17305, *((12.635, 12.85), (9.535, 9.7), (16.285, 16.5))[i], 1.1, o=.08), .05, -13)), -24, hp=250, fo=.1)
def switch(): return at(put(.55, (c(26042, .695, 1.24, o=.1), 0, -1), (CLOTH(2, .4), .0, -5), (c(17305, 9.535, 9.75), .20, -3)), -17.5, hp=90, fo=.12)
def switch_big(): return at(put(.68, (c(33556, 1.815, 2.3, .85, o=.2), 0, 0), (c(17305, 16.285, 16.55, .8), .22, -4), (CLOTH(5, .5), .03, -6), (KIT()[4], .1, -10)), -14, hp=50, fo=.15)
def tube_up(): return at(put(.72, (c(33556, 16.765, 17.5, .9, o=.2), 0, 0), (c(3474, 2.345, 2.6, .7), .20, -4), (CLOTH(1, .5), .04, -6), (c(36938, .97, 1.2), .34, -7)), -14.5, fo=.15)
def tube_drop(): return at(put(1.15, (c(36433, .205, .62, .55, hp=250), 0, -5), (c(28975, 1.0, 1.7, .9, gate=12, hp=500, i=.03, o=.2), .05, -10), (c(45029, .0, .6, .9, o=.3), .42, 0), (c(1185, 2.0, 2.3, .6), .42, -5)), -13, fo=.3)
def pin(): return at(put(.34, (c(6896, .155, .40, o=.06), 0, 0), (c(49424, .355, .56, 1.1), .075, -3), (c(45385, .035, .30, 1.6, hp=2500), .08, -13)), -15, hp=400, fo=.1)
def bounce(i): return at(put(.34, (c(37087, .016, .30, (.86, .94, .80)[i], o=.12), 0, 0), (c(1185, (0, 2., 4.)[i], (.25, 2.25, 4.25)[i], .9), 0, -3), (c(36938, .035, .2, 1.3), 0, -6)), -14, hp=120, fo=.12)
def lever(): return at(put(.55, (c(49424, .355, .5), 0, -2), (c(45385, .035, .55, 1.35, o=.3), .008, -4), (c(33514, .145, .4, .9), .30, -9)), -14.5, hp=500, fo=.2)
def clack(): return at(put(.32, (c(1892, 4.595, 4.95, gate=14, o=.08), 0, 0), (c(34140, 18.235, 18.4, .8), 0, -4)), -15, hp=150, fo=.06)
def bipod(): return at(put(.40, (c(36433, .205, .55, 1.1), 0, -2), (c(17305, 12.635, 12.9), .16, 0), (c(1185, 0, .2, 1.3), .16, -9)), -16, hp=120, fo=.1)
def drum_open(): return at(put(.42, (c(14604, .495, .85), 0, 0), (c(1185, 4., 4.26, .8), .0, -8)), -15.5, hp=90, fo=.1)
def drum_close(): return at(put(.40, (sharp(c(36433, .205, .62, .8)), 0, 0), (c(1185, 2., 2.32, .8), .03, -5), (c(36938, 1.915, 2.1, 1.2), .03, -8)), -14, hp=70, fo=.1)
def drum_click(): return at(c(37780, .047, .19, .85, o=.05), -20, hp=200, fo=.04)
def shell_in(i): return at(put(.30, (c(3474, 2.347, 2.6, .9), .01, 0), ((c(3474, .955, 1.1), c(14604, .925, 1.05))[i], 0, -7), (c(30100, .045, .16), .012, -8)), -16.5, hp=70, fo=.06)
def slap(): return at(put(.28, (c(19789, .048, .2, .85), 0, -3), (c(33225, .003, .12), .0, 0), (c(36938, .035, .2, 1.2), 0, -5)), -14.5, fo=.06)
def zoom(): return at(c(45132, .018, .16, o=.05), -24, hp=250, fo=.04)
def drone_break(): return at(put(1.1, (c(22290, 0, .36, 1.1), 0, -2), (c(1599, .055, .3), .01, -3), (c(45895, 12.355, 13.1, 1.2, gate=12, o=.3), .02, 0), (c(37750, .0, .8, 1.1), .25, -9)), -13, hp=150, fo=.3)

# ------------------------------------------------------------------ gas and fire
STEAM = lambda a, L, *pts: fall(c(36080, a, a + L, i=.004, o=.3), *pts)
def hiss(): return at(put(2.4, (STEAM(.1, 2.3, (0, -3), (.05, 0), (.4, -5), (1.2, -14), (2.3, -34)), 0, 0)), -14, hp=300, fo=.4, w=.1)
def smoke_pop(): return at(put(3.2, (c(22290, 0, .3, .55), 0, -1), (c(24859, .135, .5, 1.3), 0, -3), (STEAM(.1, 2.4, (0, -20), (.08, -6), (.35, -2), (1.3, -7), (2.4, -32)), .02, 0), (c(36080, .0, 2.4, .6, lp=1500, i=.2, o=1.2), .05, -22)), -14, hp=60, fo=.8)
def propane(): return at(put(3.0, (own('explosion_small_1', 2.6), 0, 0), (c(45029, 0, 1.0, .8, o=.5), .0, -5), (c(16165, 28.5, 30.7, .8, gate=8, i=.02, o=1.), .06, -3), (c(45895, 14.98, 16.6, gate=12, o=.6), .35, -13)), -9, hp=26, fo=.8)
def fire_loop(): return looped(at_loop(mix(ring_loop(8910, .3, 9., 1.5, hp=70), (ring_loop(7045, 39.0, 9., 1.5, hp=140), -3)), -24))

# ------------------------------------------------------------------ engines and rotors
def heli_loop(): return looped(at_loop(mix(ring_loop(48093, 6., 9., 1.5), (ring_loop(41210, .1, min(9., len(clip(41210)) / SR - 1.2), 1.) if len(clip(41210)) / SR > 10.3 else np.resize(ring_loop(41210, .05, len(clip(41210)) / SR - .8, .6), int(9 * SR)), -7)), -15))
def props_loop(): return looped(at_loop(mix(ring_loop(40589, 8., 8., 1.5), (ring_loop(44734, 20., 8., 1.5), -4)), -15))
def apc_loop(): return looped(at_loop(mix(ring_loop(26995, 8., 8., 1.5), (ring_loop(41506, .2, min(8., len(clip(41506)) / SR - 1.4), 1.) if len(clip(41506)) / SR > 9.5 else np.resize(ring_loop(41506, .1, len(clip(41506)) / SR - 1.1, .9), int(8 * SR)), -2)), -15))
def drone_loop(): return looped(at_loop(tilt(ring_loop(2466, 6., 6., 1.), 5, 0, 900), -17))
def whine(): return looped(at_loop(tilt(ring_loop(5817, 1.4, 4., 1., hp=180), 5, 0, 1200), -17))
def clock_loop(): return looped(at_loop(ring_loop(26409, .04, 2., .03, hp=80, gate=14), -27))

# ------------------------------------------------------------------ weather and birds
def at_loop(y, lufs, top=-1.5): q = k_loud(np.concatenate([y, y]), .4); y = y * undb(lufs - q); m = np.abs(y).max(); return np.tanh(y * 1.4) / 1.4 if m > undb(top) else y
def mix(x, *o):
    for y, g in o: x = x + y[:len(x)] * undb(g) * np.sqrt((x ** 2).mean() / ((y ** 2).mean() + 1e-12))
    return x
def surf_loop(): L = 24.; a = mix(ring_loop(49515, 100., L, 3.), (ring_loop(36871, 40., L, 3., hp=250), -5)); b = mix(ring_loop(49515, 111., L, 3.), (ring_loop(36871, 55., L, 3., hp=250), -5)); s = two(a, b, 140); return np.stack([looped(at_loop(s[:, k], -17.5)) for k in (0, 1)], 1)
def wind_loop():
    """wind with room in it: over the savanna (the weight of it), through long grass (its edge); each ear gets another minute of the same day"""
    L = 16.; f = lambda p, q: mix(ring_loop(1881, p, L, 3., hp=46), (ring_loop(21577, q, L, 3., hp=90), 1)); s = two(f(20., 2.), f(62., 26.), 130); return np.stack([looped(at_loop(s[:, k], -20)) for k in (0, 1)], 1)
def lcac_loop(): L = 10.; whine = cut(ring_loop(27441, 9., L, 2., hp=1300), 'lowpass', 5200); return looped(at_loop(mix(np.resize(ring_loop(35593, 1., L, 1.5, speed=.82), int(L * SR)), (ring_loop(44734, 30.2, L, 2., speed=.8), -3), (ring_loop(11893, 24., L, 1.5, hp=260), -6), (whine, -13)), -14))
def heart(): x = c(28645, 4.885, 5.47, hp=28, o=.16); x = x / np.abs(x).max(); return at(np.tanh(cut(x, 'highpass', 34) * 2.6) / np.tanh(2.6), -12, top=-3, hp=30, fo=.12)
def phone_up(): return at(c(17639, .15, 1.05, hp=70, o=.35), -13, fo=.3)
def phone_down(): return at(c(17639, 1.388, 2.35, hp=70, o=.4), -12, fo=.35)
def bow_loop(): return looped(at_loop(ring_loop(49589, 38., 12., 2., hp=60), -17))
def quay_loop(): return looped(at_loop(ring_loop(25281, 18., 12., 2., hp=90, gate=6), -17))
def woods_loop(): L = 14.; return looped(at_loop(mix(ring_loop(48821, 1., L, 2., hp=110), (ring_loop(27008, 3., L, 2., hp=160), -3)), -18))
def rain_loop(): return looped(at_loop(ring_loop(20383, 9.8, 11., 2., hp=120), -15.5))
def thunder(i): return at(c((44107, 45175)[i], (1.17, 23.72)[i], (8.85, 31.4)[i], i=.002, o=3.), -9, hp=24, fo=2.5, w=.4)
def crows(): return at(put(8.3, (c(47353, .80, 1.95, hp=380, gate=16, o=.2), 0, 0), (c(47353, 6.38, 8.0, hp=380, gate=16, o=.2), 2.3, -3), (c(47353, 11.0, 12.8, hp=380, gate=16, o=.2), 4.9, 0), (c(47353, 14.62, 15.9, hp=380, gate=16, o=.2), 6.8, -7)), -11.5, hp=300, fo=.3, w=.4)
def far_(x, L, wet, lp=2600, seed=7): h = ir(int(3. * SR), (.9, 3.0, 2.0, .5), seed, [(.31, -10, .3), (.8, -14, .8), (1.5, -19, .1)], .05); x = put(L, (cut(x, 'lowpass', lp), 0, 0)); y = wash(np.stack([x, x], 1), h)[:len(x)].mean(1); return x / np.abs(x).max() + y / np.abs(y).max() * wet
def train():
    """a freight, a long way off at night: two long, one short, one long, as they blow it at every road out there"""
    b = c(36241, 1.02, 3.75, hp=230, gate=10, i=.05, o=.35); k = c(36241, 1.02, 2.1, hp=230, gate=10, i=.05, o=.3); r = c(36241, 9., 24.5, hp=60, lp=900, i=3., o=5.); return at(far_(put(16.1, (b, .2, 0), (b, 3.9, -1), (k, 7.5, -1), (b, 9.2, 0), (r, .6, -13)), 16.1, .5, 1900), -14, hp=90, fo=2., w=.4)
def coyote(i): return at(far_((put(8.6, (c(14836, .70, 2.6, hp=420, gate=10, i=.02, o=.5), .1, 0), (c(17818, .62, 2.3, hp=420, gate=10, i=.02, o=.4), 2.6, -8), (c(14836, 4.42, 5.6, hp=420, gate=10, i=.02, o=.4), 4.9, -3)), put(8.6, (c(10703, 13., 20., hp=520, gate=12, i=.4, o=2.), .1, 0)))[i], 8.6, .4, 2400, 11 + i), -13, hp=300, fo=1.4, w=.4)
def snort():
    """a deer that has had enough of you"""
    return at(put(.82, (c(7274, 1.93, 2.42, 1.28, hp=260, gate=12, i=.006, o=.22), 0, 0), (c(7274, .42, .86, 1.5, hp=500, gate=12, o=.2), .012, -6)), -13, hp=200, fo=.25)
def chickadee(): return at(c(10409, .82, 2.36, hp=2200, gate=12, i=.01, o=.1), -8, hp=1800, fo=.1, w=.1)
def loon():
    """common loons, Cape Breton: one calls, another answers from down the lake"""
    f = lambda a, b, **o: cut(cut(c(22907, a, b, gate=30, i=.05, o=.3, **o), 'highpass', 470), 'lowpass', 2600); x = put(8.2, (f(107.9, 110.6), .1, 0), (f(124.9, 127.6), 3.5, -9), (f(28.0, 28.75), 6.5, -13)); h = ir(int(3. * SR), (.6, 3.2, 2.2, .6), 5, [(.42, -9, .3), (.95, -13, .8), (1.6, -18, .1)], .05); y = wash(np.stack([x, x], 1), h)[:len(x)].mean(1); return at(x / np.abs(x).max() + y / np.abs(y).max() * .42, -9.5, hp=420, fo=.8, w=.4)

# ------------------------------------------------------------------ switches, plugs, goggles
def nv_on(): return at(put(1.0, (c(28607, .19, .36, 1.5, hp=700, o=.05), 0, 0), (fall(c(2339, .30, 1.42, 1.9, hp=900, i=.05, o=.25), (0, -14), (.2, 0), (.35, -6), (.60, -26)), .06, -13)), -24, hp=600, fo=.3)
def nv_off(): return at(put(.50, (c(28607, 1.60, 1.75, 1.5, hp=700, o=.05), 0, 0), (fall(c(2339, .30, .95, 1.6, hp=900, i=.01, o=.2)[::-1], (0, 0), (.3, -18)), .02, -6)), -24, hp=600, fo=.2)
def plug_out(): return at(put(1.08, (c(38603, .05, .36, hp=90, o=.1), 0, 0), (c(38603, .36, .70, hp=120, o=.15), .10, -6), (c(5617, .016, .3, .5, hp=100, o=.2), .30, -13), (c(33556, 1.815, 2.3, hp=200, o=.2), .34, -14)), -15, hp=80, fo=.4)
def cot_creak(): return at(c(22374, 24.72, 26.0, hp=110, gate=12, i=.03, o=.4), -21, hp=100, fo=.35, w=.3)
def snore(i): a = (10.66, 29.95, 58.95)[i]; return at(put(2.71, (c(18551, a, a + 1.9, hp=70, gate=14, i=.12, o=.5), .05, 0)), -19, hp=65, fo=.5, w=.4)
# ------------------------------------------------------------------ a house: wood, stone, a kettle, a can
def rail_down(): return at(put(.82, (c(29579, *((6.37, 6.80)), hp=60, o=.15), 0, 0), (c(48408, .0, .28, .8, hp=60, o=.1), .004, -5), (c(29579, 8.21, 8.5, .9, hp=90, o=.15), .17, -9)), -14, hp=55, fo=.3)
def stone_set(): return at(put(.72, (c(271, .05, .45, .9, hp=60, o=.2), 0, -11), (c(1185, 2., 2.2, .42, lp=2400, o=.1), .05, -14), (c(26018, .036, .34, .55, hp=45, o=.12), .05, 0), (c(41841, 5.02, 5.5, .9, hp=90, o=.2), .06, -5)), -14, hp=42, fo=.3)
def kettle_down(): return at(put(.77, (c(12247, 2.24, 2.75, 1.15, hp=110, lp=7000, o=.2), 0, 0), (c(25084, 0, .2, .8, hp=200), .01, -12)), -18, hp=100, fo=.3)
def kettle_up(): return at(put(.62, (c(22457, 2.42, 2.64, .8, hp=160, gate=10, o=.1), 0, 0), (c(12247, 3.04, 3.45, 1.3, hp=260, o=.25), .05, -11)), -20, hp=140, fo=.25)
def can_up(): return at(put(.92, (c(12247, 13.73, 14.15, 1.1, hp=120, o=.2), 0, 0), (c(12247, 14.2, 14.58, hp=150, o=.25), .34, -5)), -17, hp=110, fo=.3)
# ------------------------------------------------------------------ the wind that comes home
def gale():
    """a blast heard the other way round: it swells out of nothing, all of it arrives at once, and then there is only a gale with breaking wood in it that dies away"""
    a = fall(c(16067, 8.15, 11.95, hp=28, i=.01, o=.5)[::-1], (0, -34), (1.6, -17), (2.9, -5), (3.7, 0)); b = fall(c(6151, .2, 3.4, hp=28, i=.01, o=.8)[::-1], (0, -26), (2., -9), (3.2, 0)); w = fall(c(10480, 30.3, 36.7, hp=30, i=.6, o=1.2), (0, -22), (2.4, -7), (3.5, 0), (4.3, -5), (5.2, -15), (6.4, -34)); t = fall(c(39329, 112.6, 118.8, hp=350, i=.4, o=1.2), (0, -16), (3.2, 0), (4.4, -3), (6.2, -20)); k = [takes(39366, 2, .5, o=.2)[0], takes(13992, 2, .5, o=.2)[0], takes(382, 2, .5, o=.2)[0]]
    return at(put(6.6, (a, 0, -1), (b, .55, -4), (w, .1, -2), (t, .1, -9), (fall(c(8261, 12, 15.5, i=.8, o=.9), (0, -10), (2.2, 0), (3.5, -12)), 1.3, -13), (k[0], 2.9, -12), (k[1], 3.35, -9), (k[2], 3.72, -8), (k[0], 4.2, -15)), -10.5, top=-1., hp=30, fo=1.1, w=.4)
# ------------------------------------------------------------------ gates of steel
def stern_run():
    """her stern gate: the motor takes up the slack, and forty tons of it begin to come down"""
    a = np.concatenate([c(12914, 3.3, 9.2, .72, hp=50, i=.25, o=.4), np.zeros(SR)]); b = c(13726, .5, 4.9, .55, hp=45, i=.5, o=1.2); k = c(28975, 15.4, 19.0, .5, gate=14, hp=80, i=.3, o=1.6); return at(put(10.8, (c(28607, .19, .45, .6), 0, -6), (a, .3, 0), (c(12914, 6., 9.4, .72, hp=50, i=.5, o=1.2), 6.2, -2), (b, .8, -10), (b, 5.2, -11), (k, 2.0, -7), (k, 6.3, -11)), -14, top=-1.5, hp=45, fo=1.2, w=.4)
def stern_home(): return at(put(5.2, (c(22744, .24, 1.5, .55, hp=32, o=.9), 0, 0), (c(795, 0, 1.6, .7, hp=32, o=1.), .01, -2), (room(c(3951, .13, 1.1, .6, hp=40, o=.6), 2.4, (1.9, 1.5, 1.0, .4), -5), .02, -5), (c(28975, 7.0, 9.2, .5, gate=14, hp=90, i=.2, o=1.4), .6, -12)), -10, top=-1, hp=30, fo=1.6, w=.4)
def ramp_run(): a = c(12914, 3.3, 9.6, .86, hp=60, i=.3, o=1.); b = c(19925, 2., 7.6, .85, hp=80, gate=6, i=.5, o=1.2); return at(put(8.0, (c(28607, 1.6, 1.9, .7), 0, -6), (a, .15, 0), (b, .3, -6), (c(3951, .13, 1.0, .7, hp=45, o=.5), 6.9, -1)), -15, top=-1.5, hp=45, fo=.7, w=.4)

# ------------------------------------------------------------------ bells and horns
def bell_():
    """a church bell close by: one stroke, and it takes its time"""
    x = c(43630, 15.36, 19.0, i=.001, o=.6); t = c(43630, 16.9, 19.0, i=.5, o=.9); y = put(6.6, (x, 0, 0), (t, 2.9, -1), (t, 4.2, -3)); return at(fall(y, (0, 0), (.9, -2), (2.4, -7), (4.4, -15), (6.6, -34)), -10.5, hp=45, fo=1., w=.4)
def klaxon(): return at(put(2.4, (c(34339, .0, 2.2, o=.6), 0, 0)), -11.5, hp=120, fo=.5, w=.4)
def helmet(): return at(put(.62, (c(45385, .036, .6, 1.12, o=.3), 0, 0), (c(37087, .016, .45, 1.5, o=.2), 0, -5), (c(1185, 4.0, 4.2, 1.8), 0, -8)), -10.5, hp=500, fo=.25)

# ------------------------------------------------------------------ the machine the tape is in: a Panasonic, and somebody's old recorder rewinding the children's films
def tape_in(): return at(put(3.0, (c(44282, 17.43, 17.72, gate=14), 0, -5), (c(13864, .28, 1.2, o=.2), .16, -6), (c(11893, .54, 2.78, gate=8, o=.2), .62, 0), (c(24859, .135, .5, 1.1), .62, -9), (c(24859, .135, .5), 2.48, -8)), -14, fo=.2)
def tape_go(): return at(put(.85, (c(9034, .085, .82, gate=8, o=.2), 0, 0), (c(6813, .835, 1.12), 0, -4), (c(24859, .135, .5, 1.2), .0, -5), (c(11893, 1.38, 2.0, 1.2, gate=8, i=.05, o=.2), .16, -5)), -9.5, fo=.2)
def tape_stop(): return at(put(.72, (c(11893, 71.43, 72.05, gate=8, o=.15), 0, 0), (c(6813, 3.475, 3.7), .0, -3), (c(24859, .135, .5), .03, -6)), -10.5, fo=.2)
def rush_loop(): L = 9.; a = ring_loop(11893, 24., L, 1.5, hp=180); b = ring_loop(9034, 20., L, 1.5, hp=180); r = R(5); n = cut(cut(r.randn(int(L * SR)), 'highpass', 700), 'lowpass', 6500); return looped(at_loop(mix(a, (b, -2), (n, -4)), -13))
# ------------------------------------------------------------------ what comes down, and what tells you something
def incoming(i):
    """the last second and a half of a shell: air being torn, nearer and lower, and it stops where it lands"""
    a = c(30473, *((3.20, 4.655), (12.15, 13.605), (3.20, 4.655))[i], (1, .95, 1.08)[i], gate=9, i=.2, o=.004, hp=140); w = sweep(c(24873, (1.0, 5.9, 8.7)[i], (3.4, 8.3, 11.1)[i], gate=14, hp=900), 1.5, (0, 1.22), (.9, 1.02), (1.5, .60)); r = R(40 + i); n = sweep(cut(cut(r.randn(int(3.6 * SR)), 'highpass', 500), 'lowpass', 3800), 1.5, (0, 1.6), (1.5, .55)); x = np.zeros(int(1.5 * SR)); b = a[-len(x):]; x[-len(b):] = b
    return at(fall(mix(x, (w, -9), (n, -6)), (0, -34), (.5, -24), (1.0, -11), (1.44, 0), (1.5, -3)), -11, hp=110, fo=.004)
def hit_tick(): return at(fall(put(.07, (sharp(c(48305, .004, .06, 1.12, o=.02), .8), 0, 0), (sharp(c(13468, .045, .09, 1., o=.02), .8), 0, -2), (sharp(c(18662, .02, .09, .9, o=.03), .6), 0, -5)), (0, 0), (.012, 0), (.035, -12), (.07, -30)), -13, hp=180, fo=.02)
def kill():
    """you feel it before you see it: a short blow, a crack in it, and a little glass"""
    return at(put(.34, (sharp(c(36938, .03, .26, .8, o=.1), .5), 0, -2), (sharp(c(45135, .001, .16, .88, o=.05), .6), 0, 3), (sharp(c(24859, .12, .45, 1.25, o=.15), .5), 0, -4), (sharp(c(48305, .004, .06), .8), 0, 0), (fall(sharp(c(45385, .03, .36, .9, o=.2), .6), (0, 0), (.3, -18)), .004, -14)), -10, hp=45, fo=.12)
def ui_tick(): return at(put(.09, (c(36722, .035, .11, .9, o=.04), 0, 0), (c(37780, .047, .11, 1.1, o=.04), 0, -8)), -18, hp=300, fo=.03)
def notice():
    """one of them has come loose: the tape slips round him, catches, and he is in your time"""
    v = ring_loop(9034, 20., 3., .5, hp=160); z = sweep(v, .46, (0, .5), (.30, 1.3), (.46, 3.4)); return at(put(.95, (fall(z, (0, -14), (.4, 0), (.46, 0)), 0, 0), (c(9034, .085, .55, 1.25, gate=8, o=.25), .44, 2), (c(37087, .016, .45, .62, o=.3), .45, -7), (c(24859, .135, .5, 1.1), .44, -4)), -11, hp=70, fo=.2)
def reward():
    """somebody on the radio has something for you"""
    t = np.arange(int(.52 * SR)) / SR; f = lambda hz, a, b: np.where((t >= a) & (t < b), np.sin(2 * np.pi * hz * t) + .3 * np.sin(4 * np.pi * hz * t), 0) * np.minimum(1, np.minimum(np.maximum(0, t - a), np.maximum(0, b - t)) / .006); tone = cut(cut(sat(f(784, .10, .20) + f(1175, .22, .40), 2.), 'highpass', 420), 'lowpass', 3000); n = cut(cut(R(9).randn(int(.62 * SR)), 'highpass', 600), 'lowpass', 3400); n = fall(n / np.abs(n).max(), (0, 0), (.05, -10), (.42, -14), (.45, -3), (.52, -8), (.60, -40)); return at(put(.70, (c(15104, 7.255, 7.33), 0, 0), (tone / np.abs(tone).max(), 0, -3), (n, .01, -5), (c(15104, .525, .60), .47, -3)), -11.5, hp=280, fo=.08)
def own(n, L): import subprocess; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/sounds/{n}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).astype(float)[:int(L * SR)]; return edge(x / np.abs(x).max(), .0005, .4)

MAKE = {**{k: (globals()[k], n, 1) for k, n in dict(step_sand=6, step_grass=6, step_hard=6, step_wood=6, step_metal=6, step_water=5, gear=6, cloth=6, landing=3, step_gravel=6, scrape_sand=0, scrape_hard=0, slide_in=2, slide_up=2, bounce=3, impact_sand=4, impact_rock=4, impact_plaster=4, impact_wood=4, impact_metal=5, impact_flesh=4, impact_glass=3, glass=4, brass=6, brass_soft=3, door_kick=3, door_open=2, debris=4, collapse=3, creak=3, groan=3, splash=4, splash_big=2, hurt=5, death=6, drop=4, breath_in=0, breath_out=0, throw=2, vault=2, pickup=2, switch=0, switch_big=0, tube_up=0, tube_drop=0, pin=0, lever=0, clack=0, bipod=0, drum_open=0, drum_close=0, drum_click=0, shell_in=2, slap=0, zoom=0, drone_break=0, hiss=0, smoke_pop=0, propane=0, rain_loop=0, bow_loop=0, lcac_loop=0, heart=0, phone_up=0, phone_down=0, quay_loop=0, woods_loop=0, fire_loop=0, thunder=2, crows=0, chickadee=0, loon=0, klaxon=0, helmet=0, tape_in=0, tape_go=0, tape_stop=0, rush_loop=0, incoming=3, hit_tick=0, kill=0, ui_tick=0, notice=0, reward=0, heli_loop=0, props_loop=0, apc_loop=0, drone_loop=0, whine=0, clock_loop=0, train=0, coyote=2, snort=0, nv_on=0, nv_off=0, plug_out=0, cot_creak=0, snore=3, rail_down=0, stone_set=0, kettle_down=0, kettle_up=0, can_up=0, stern_run=0, stern_home=0, ramp_run=0, gale=0).items()},
    'surf_loop': (surf_loop, 0, 2, '128k'), 'wind_loop': (wind_loop, 0, 2, '112k'), 'bell': (bell_, 0, 1), 'melee': (swing, 2, 1), 'melee_hit': (thump, 2, 1), 'raise': (raise_, 3, 1)}
def fetch(to):
    import urllib.request as U; os.makedirs(to, exist_ok=True)
    for n in json.load(open(f'{HERE}/tools/reels.json')):
        if glob.glob(f'{to}/{n}.flac'): continue
        for wait in (3, 10, 30, 60, 120):
            try: a = json.load(U.urlopen(MIRROR.format(n)))['rows'][0]['row']['audio']; open(f'{to}/{n}.flac', 'wb').write(U.urlopen((a[0] if isinstance(a, list) else a)['src']).read()); print(n, flush=True); break
            except U.HTTPError as e: print(n, e, flush=True); time.sleep(wait)   # they ask for patience after a few dozen
if __name__ == '__main__' and LIB == 'fetch': fetch(sys.argv[2])
elif __name__ == '__main__':
    for k in sys.argv[2:] or MAKE:
        f, n, ch = MAKE[k][:3]
        for i in range(max(1, n)): x = f(i) if n else f(); x = np.stack([x, x], 1) if x.ndim == 1 else x; save(f'{k}_{i}' if n else k, x, ch, MAKE[k][3] if len(MAKE[k]) > 3 else 'v3' if k.endswith('_loop') else 'v4')
        print(f'{k:16s}{max(1, n)} x {len(x) / SR:.2f} s', flush=True)
