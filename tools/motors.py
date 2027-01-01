"""Every motor in the game, out of recordings of real ones (Freesound, all CC0; reels.json says who made them). What used to be worked out from sines is a real engine now.
A recording of somebody playing with the throttle is laid out flat first: the note of the engine is followed through it, and the sound is run faster or slower until that note stands still. Pieces that turn
at much the same speed are then joined at the same stroke of the same cylinder, and the end of the last runs into the beginning of the first. The game bends such a loop up and down and fades from one to the next.
  python3 tools/motors.py <folder> [name …]      writes sounds/<name>.mp3   (the folder is the one tools/reels.py fetches into; OUT=folder: wav files to look at)"""
import sys, os, numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # (at the end: six.py is a name somebody else has as well)
import reels as Q
from reels import SR, cut, undb, db, save, c, clip, put, at, fall, tilt, bell, edge, looped, at_loop, mix, ring_loop, k_loud, sharp, gated, two, grain, room, spots, takes, R
from scipy.signal import resample_poly, butter, sosfiltfilt
from scipy.ndimage import median_filter

# ------------------------------------------------------------------ the note of an engine
def note(x, lo, hi, H=8, hop=.01, win=.16, stiff=60.):
    """[seconds, hertz] of the strokes: where the comb of its overtones fits best, followed from one moment to the next"""
    h = int(hop * SR); w = int(win * SR); N = 1 << 16; W = np.hanning(w); n = max(1, (len(x) - w) // h + 1); F = np.geomspace(lo, hi, 220); k = F[:, None] * np.arange(1, H + 1) * N / SR; i = k.astype(int); u = k - i; g = .86 ** np.arange(H); S = np.zeros((n, len(F)))
    for j in range(n):
        A = np.log(np.abs(np.fft.rfft(x[j * h:j * h + w] * W, N)[:int(hi * (H + 1) * N / SR) + 8]) + 1e-5); A = A - median_filter(A, 1 + 2 * int(lo * .5 * N / SR)); S[j] = ((A[i] * (1 - u) + A[i + 1] * u) * g).sum(1)
    d = np.abs(np.log(F)[:, None] - np.log(F)[None]); P = stiff * d + np.where(d > .05, 4., 0); B = np.zeros_like(S, int); v = S[0]
    for j in range(1, n): q = v[None] - P; B[j] = q.argmax(1); v = S[j] + q.max(1)
    o = np.zeros(n, int); o[-1] = v.argmax()
    for j in range(n - 1, 0, -1): o[j - 1] = B[j, o[j]]
    f = np.convolve(np.pad(F[o], 4, 'edge'), np.hanning(11)[1:-1] / np.hanning(11).sum(), 'valid'); return np.arange(n) * hop + win / 2, f
def flat(x, t, f, to):
    """the same sound with its note held at one place, and where in it each stroke falls (the phase, in strokes, at every sample)"""
    s = np.arange(len(x)) / SR; g = np.interp(s, t, f); ph = np.concatenate([[0], np.cumsum(g)[:-1]]) / SR; n = int(ph[-1] / to * SR); want = np.arange(n) / SR * to; at_ = np.interp(want, ph, np.arange(len(x)).astype(float)); up = resample_poly(x, 4, 1); return np.interp(at_ * 4, np.arange(len(up)), up)
def even(x, w=.25, most=9.):
    """somebody who turns away from it, or steps closer: as loud all along"""
    e = np.sqrt(np.convolve(x ** 2, np.ones(int(w * SR)) / int(w * SR), 'same')) + 1e-5; m = np.median(e); return x * np.clip(m / e, undb(-most), undb(most))
def join(parts, f, per, L, x=.22, seed=1):
    """pieces of one engine at one speed, one after the other until L seconds are full, and round again. per: strokes until the same cylinder fires again. Every seam lies where the two agree best"""
    r = R(seed); m = int(x * SR); cyc = SR * per / f; N = int(round(round(L * SR / cyc) * cyc)); y = np.array(parts[0][:min(len(parts[0]), N)], float); j = 1; last = 0
    def seam(a, b):
        """a's end and b's beginning laid over one another where they agree"""
        z = a[-m:]; best = (-9, 0)
        for s in range(0, min(int(cyc * 1.02), len(b) - m - 1), 8): q = b[s:s + m]; v = (z * q).sum() / np.sqrt((z ** 2).sum() * (q ** 2).sum() + 1e-9); best = max(best, (v, s))
        v, s = best; t = np.linspace(0, 1, m); p, q = np.cos(t * np.pi / 2) ** 2, np.sin(t * np.pi / 2) ** 2; k = 1 / np.sqrt(p * p + q * q + 2 * max(0, v) * p * q); return np.concatenate([a[:-m], (z * p + b[s:s + m] * q) * k, b[s + m:]])
    while len(y) < N + m + int(cyc * 1.1):
        k = j % len(parts) if len(parts) > 1 else 0; b = parts[k]; o = r.randint(0, max(1, int(len(b) * .35))) if j >= len(parts) or len(parts) == 1 else 0; y = seam(y, b[o:]); j += 1
    # round again: what would have come next is laid over the beginning. The length is a whole number of turns, so the strokes meet
    tail = y[N:N + m]; y = y[:N].copy(); v = (y[:m] * tail).sum() / np.sqrt((y[:m] ** 2).sum() * (tail ** 2).sum() + 1e-9); t = np.linspace(0, 1, m); p, q = np.cos(t * np.pi / 2) ** 2, np.sin(t * np.pi / 2) ** 2; y[:m] = (tail * p + y[:m] * q) / np.sqrt(p * p + q * q + 2 * max(0, v) * p * q); return y
def piece(n, a, b, lo, hi, to, **o):
    """from a to b seconds of a recording, flat"""
    gate = o.pop('gate', 0); hp = o.pop('hp', 30); x = gated(n, gate) if gate else clip(n); x = cut(x[int(a * SR):int(b * SR)], 'highpass', hp); t, f = note(x, lo, hi, **o); y = flat(x, t, f, to); return even(y / np.abs(y).max())

def near(n, a, b, lo, hi, to, tol=.18, least=.5, up=None, **o):
    """every stretch of a recording in which the engine turns at about that speed, flat. up: 1 only while it is pulling, -1 only while it is being let go"""
    gate = o.pop('gate', 0); hp = o.pop('hp', 30); x = gated(n, gate) if gate else clip(n); x = cut(x[int(a * SR):int(b * SR)], 'highpass', hp); t, f = note(x, lo, hi, **o); ok = np.abs(np.log(f / to)) < tol
    if up: g = np.gradient(np.log(f), t); g = np.convolve(g, np.ones(15) / 15, 'same'); ok &= g * up > -.02
    out = []; i = 0
    while i < len(ok):
        if not ok[i]: i += 1; continue
        j = i
        while j < len(ok) and ok[j]: j += 1
        if (j - i) * .01 >= least: p, q = max(0, int((t[i] - .03) * SR)), int((t[j - 1] + .03) * SR); y = flat(x[p:q], t[i:j] - p / SR, f[i:j], to); out.append(even(y / np.abs(y).max()))
        i = j + 1
    return sorted(out, key=lambda y: -len(y))
def sown(xs, f, per, L, g=.16, seed=1):
    """a steady engine out of a short stretch of one: pieces a few strokes long, taken from it in no order, each laid on the one before where they agree. Nothing comes round again that could be recognised"""
    r = R(seed); st = SR / f; cyc = st * per; N = int(round(round(L * SR / cyc) * cyc)); k = max(2, int(round(g * SR / cyc))); hop = k * cyc / 2; m = int(round(hop)) * 2; h = m // 2; w = np.sin(np.linspace(0, np.pi, m, endpoint=False) + np.pi / m / 2) ** 2; n = int(round(N / hop)); hop = N / n; y = np.zeros(N); first = prev = None; W = np.array([max(1, len(x) - m - int(st)) for x in xs], float); W /= W.sum(); lim = int(st * .5)
    for j in range(n):
        x = xs[r.choice(len(xs), p=W)]; q = int(r.randint(0, max(1, int((len(x) - m - 2 * lim) / st)))) * st + lim; i0 = int(q); best = (-9, i0)
        ref = prev if prev is not None else None
        for s in range(-lim, lim, 4):
            i = i0 + s
            if i < 0 or i + m > len(x): continue
            if ref is None: best = (1, i0); break
            z = x[i:i + h]; v = (z * ref).sum() / np.sqrt((z ** 2).sum() * (ref ** 2).sum() + 1e-9)
            if j == n - 1: z2 = x[i + h:i + m]; v += (z2 * first).sum() / np.sqrt((z2 ** 2).sum() * (first ** 2).sum() + 1e-9)
            best = max(best, (v, i))
        i = best[1]; o = x[i:i + m]; a = int(round(j * hop)); y[(a + np.arange(m)) % N] += o * w; prev = o[h:]; first = o[:h] if first is None else first
    return even(y / np.abs(y).max(), .5, 4)
def bulk(y, lufs, top=-1.5, w=.4):
    """a loop as loud as it should be; what sticks out is leaned on"""
    y = y / np.abs(y).max(); return at_loop(y, lufs, top)
def soft(x, f, g, q=.8): return bell(x, f, g, q)
# ------------------------------------------------------------------ the cars he can take. Three loops each: idling, going along, pulling. What speed each of them turns at is in src/drive/note.js
def car_idle(): return looped(bulk(tilt(sown([piece(48324, 4, 13.5, 24, 60, 42.)], 42., 6, 5., .5), 0, 3, 700), -17))                   # a flat six, 840 a minute
def car_run(): return looped(bulk(tilt(sown([piece(2847, .1, 8.1, 50, 70, 60.)], 60., 4, 5., .5), 2, 3, 420), -17))                      # 1800
def car_high(): return looped(bulk(tilt(sown([piece(47305, 2.2, 5.3, 60, 90, 75.)], 75., 4, 4., .4), 2, -2, 500), -17))                   # somebody's rally car, 4500
def big_idle(): return looped(bulk(sown([piece(43651, 18, 30, 45, 65, 55.)], 55., 8, 5., .6), -17))                                         # a Caprice, 825
def big_run(): return looped(bulk(tilt(sown([piece(43651, 61.8, 65.6, 80, 110, 96.)], 96., 8, 4., .5), 0, 3, 700), -17))                  # 1440
def big_high(): return looped(bulk(tilt(sown([piece(25779, 14, 17.3, 22, 33, 28., H=16, win=.26, stiff=200.)], 28., 1, 5., .5), 0, 3, 700), -17))   # eight cylinders in the dunes, 3360
def car_start(): return at(fall(c(10086, .075, 1.75, hp=45, o=.5), (0, 0), (.75, 0), (1.05, -5), (1.65, -26)), -14, top=-1.5, fo=.3, w=.3)
def big_start(): return at(fall(c(39547, .035, 1.75, hp=40, gate=6, o=.5), (0, 0), (.85, 0), (1.15, -5), (1.7, -26)), -14, top=-1.5, fo=.3, w=.3)
def car_door():
    """the handle, and then the door"""
    return at(put(.95, (c(24220, 1.60, 1.80, hp=90, o=.08), 0, -11), (c(24220, 6.335, 6.86, hp=32, gate=8, o=.3), .30, 0)), -13, top=-1.2, hp=32, fo=.25)
def car_horn(): return at(c(2955, .005, .80, hp=180, o=.25), -12, top=-2, hp=150, fo=.2, w=.3)
def car_alarm(): h = c(12208, 2.545, 2.90, hp=260, gate=12, o=.05); return at(put(2.6, *[(h, t, 0) for t in (0, .65, 1.30, 1.95)]), -12, top=-2, hp=200, fo=.1, w=.3)
def car_skid():
    """rubber that has let go: a handbrake turn in a Volvo, and the same man again"""
    a = c(38196, 7.98, 9.46, hp=420, gate=6, i=.001, o=.001); b = c(28622, 8.15, 9.12, hp=420, gate=6, i=.001, o=.001); d = c(38196, 8.25, 9.44, .97, hp=420, gate=6, i=.001, o=.001); return looped(bulk(join([even(a), even(b), even(d)], 1000., 1, 3., .28), -16))
def car_roll():
    """what the road says through the floor, and the hiss of the tread"""
    a = ring_loop(11679, 6., 5., 1.5, hp=48); b = grain([c(18779, .03, 1.27, hp=500, lp=6000)], 5., .4, 3, .06); return looped(bulk(mix(tilt(a, 0, 4, 300), (b, -7)), -17))
def car_grit():
    """the same on sand, shells and gravel"""
    a = ring_loop(32946, .3, 3.9, .9, hp=90); b = ring_loop(37254, 20., 3.9, .9, hp=60); return looped(bulk(mix(a, (b, -5)), -17))

# ------------------------------------------------------------------ the tank
def tank_idle(): return looped(bulk(mix(ring_loop(35413, 6., 5.3, 1.6, speed=.90, hp=32), (ring_loop(41506, 2., 5.3, 1.6, speed=.84, hp=36), -3)), -16))
def tank_run():
    """a real one, with somebody's foot on it"""
    a = sown([piece(3559, 28.6, 35.0, 95, 116, 105.)], 105., 6, 5.2, .6); b = ring_loop(35413, 20., 5.2, 1.6, hp=34); return looped(bulk(tilt(mix(a, (b[:len(a)], -6)), 2, 1, 160), -15))
def tank_track():
    """links over the sprocket: a Sherman going by, and a tractor's chain taken up again and again, faster than it ever was"""
    a = ring_loop(26995, 27., 5.6, 1.6, hp=330, gate=5); k = [c(48736, .05, .40, v, hp=300, i=.004, o=.12) for v in (1.0, .93, 1.07, .97)]; n = 32; y = np.zeros(len(a) + SR)
    for j in range(n): q = k[(j * 7) % 4]; t = int(j * len(a) / n); y[t:t + len(q)] += q * undb((-2, -7, -4, -9)[j % 4])
    y[:SR] += y[len(a):]; return looped(bulk(mix(a, (y[:len(a)], -2)), -17))
def tank_turret(): a = sown([piece(19904, .03, 1.0, 60, 140, 100.)], 100., 2, 3.2, .25); b = ring_loop(12914, 4.2, 3.2, .9, hp=160); return looped(bulk(mix(a, (b[:len(a)], -6)), -17))
def tank_hatch(): return at(put(.95, (c(49152, 17.77, 17.95, hp=90, gate=10, o=.1), 0, -10), (c(3951, .13, .90, .84, hp=36, o=.45), .20, 0)), -12.5, top=-1.2, hp=34, fo=.3)
def tank_thud(): return at(put(1.0, (c(795, .0, .9, .9, hp=30, o=.6), 0, 0), (c(1185, 4.0, 4.3, .5), .004, -6), (c(36938, .03, .26, .7), 0, -3)), -12, top=-1.2, hp=28, fo=.4)
def tank_crush(i): a = (c(48996, 5.75, 7.2, hp=45, o=.5), c(41522, 8.05, 9.6, hp=45, gate=8, o=.5), c(41522, 16.35, 17.9, hp=45, gate=8, o=.5))[i]; return at(put(1.7, (sharp(a, .3), 0, 0), (c(28493, 2.4 + i, 3.7 + i, gate=14, hp=900, o=.5), .10, -11), (c(48996, 6.2, 7.3, .8 + .1 * i, hp=300, o=.5), .25, -8), (c(28975, (15.4, 7.0, 36.7)[i], (16.6, 8.2, 37.9)[i], .8, gate=12, hp=200, o=.5), .35, -12)), -11, top=-1, hp=36, fo=.5, w=.2)
def tank_load():
    """the loader: the breech falls open, a shell comes out of the rack and goes home, the block shuts behind it, and up"""
    return at(put(4.3, (c(49152, 32.43, 32.85, hp=60, gate=8, o=.2), .02, -3), (c(3474, 2.33, 2.7, .6, hp=60), .05, -6), (c(49152, 26.95, 27.35, hp=90, gate=10, o=.2), .95, -6), (c(36433, .2, .62, .7, hp=90, o=.2), 1.05, -8), (c(45385, .036, .6, .62, o=.3), 1.62, -13), (c(13864, .28, 1.0, .8, hp=150, gate=10, o=.2), 1.70, -8), (c(49152, 20.34, 20.9, hp=60, gate=8, o=.3), 2.34, 0), (c(3951, .13, .7, .9, hp=45, o=.4), 2.98, -1), (c(1185, 0, .33, .6), 2.99, -8), (c(28607, 1.60, 1.95, o=.2), 3.78, -9)), -15, top=-1.5, hp=45, fo=.4, w=.2)

# ------------------------------------------------------------------ the last bus: a school bus in Ontario, its motor from the driver's seat, its door
def bus_idle(): return looped(bulk(mix(ring_loop(23169, 3., 5.5, 1.6, hp=34), (ring_loop(26440, 6., 5.5, 1.6, hp=90, lp=3200), -5)), -16))
def bus_run(): return looped(bulk(mix(sown([piece(41506, 2, 15, 60, 110, 82.)], 82., 6, 5., .5), (ring_loop(44134, 2.5, 5.1, 1.5, hp=36), 3)), -15))
def bus_roll(): return looped(bulk(mix(ring_loop(9142, 34., 6., 1.6, hp=70), (ring_loop(11679, 24., 6., 1.6, hp=60), -3)), -17))
def bus_rattle(): return looped(bulk(mix(ring_loop(44134, 10., 6., 1.6, hp=900), (ring_loop(9142, 12., 6., 1.6, hp=1100), -5)), -18))
def bus_brake(): return at(c(26824, .0, 1.15, hp=90, o=.6), -15, top=-1.5, fo=.5, w=.2)
def bus_lever(): return at(put(1.05, (c(16363, 8.84, 9.45, hp=50, o=.25), 0, 0), (c(16363, 10.35, 10.75, hp=60, o=.2), .58, -4)), -14, top=-1.5, hp=45, fo=.25)
def bus_off():
    """the key: it turns over four times more and stands"""
    return at(fall(c(13634, 16.02, 17.9, .82, hp=34, o=.5), (0, -2), (.35, 0), (1.3, 0), (2.1, -14)), -15, top=-1.5, hp=34, fo=.5, w=.3)[:int(2.2 * SR)]
def bus_bonk(): return at(put(.9, (c(45001, 38.33, 39.2, 1.05, hp=60, o=.5), 0, -3), (c(41522, 8.05, 8.8, hp=60, gate=8, o=.4), 0, 0), (c(36938, .03, .26, .8), 0, -5)), -12, top=-1.2, hp=45, fo=.35)
def bus_groan():
    """ten tons of sheet steel being leaned on by the air"""
    return at(put(2.6, (c(28975, 15.4, 17.9, .62, gate=14, hp=90, i=.05, o=1.), 0, 0), (c(24786, .02, 2.0, .7, i=.1, o=1.), .1, -2), (c(1044, .05, 1.6, .7, hp=120, i=.05, o=.6), .35, -5), (c(44134, 12.3, 13.6, hp=500, i=.02, o=.7), .05, -8)), -12, top=-1.2, hp=40, fo=.8, w=.4)
def bus_clocks():
    """a wall full of clocks, no two of them right"""
    L = 12.; t = lambda n, a, k: np.resize(edge(c(n, a, a + L * k + .5, k, hp=250, gate=8, i=.002, o=.02), .002, .02), int(L * SR)); xs = [t(6434, .2, .7), t(8005, 4., 1.), t(10586, 3., 1.06), t(13584, 2., .94), t(22902, 3., 1.), t(1492, .1, .55), t(14452, .05, .3), t(1220, .1, .3)]; y = sum(x / np.sqrt((x ** 2).mean()) * undb(g) for x, g in zip(xs, (0, -2, -3, 0, -4, -3, -2, -5))); y = np.roll(y, int(.4 * SR)); return looped(at_loop(y / np.abs(y).max(), -22))
def bus_tick():
    """the relay of the red lights: on, off"""
    L = .77; y = np.zeros(int(L * SR)); k = c(38813, .400, .470, hp=200, gate=10, o=.03); q = c(38813, 2.272, 2.345, hp=200, gate=10, o=.03); y[:len(k)] += k; i = int(.385 * SR); y[i:i + len(q)] += q * .8; return looped(at_loop(y / np.abs(y).max() * .7, -24))

# ------------------------------------------------------------------ the generator under the school: four hundred kilowatts, somebody's emergency set
def gen_loop(): return looped(bulk(ring_loop(18254, 10., 6., 1.8, hp=40), -16))
def gen_catch(): return at(fall(c(18254, .13, 4.75, hp=40, o=.02), (0, 3), (1.5, 2), (3.4, 0), (4.6, -1)), -13, top=-1.5, hp=38, fo=.25, w=.4)
def gen_cough(): a = c(18254, .13, 2.55, hp=40, o=.5); b = c(18254, .13, 2.2, .94, hp=40, o=.6); return at(put(4.4, (a, 0, 0), (b, 2.15, -1)), -16, top=-1.5, hp=38, fo=.5, w=.4)
def gen_stop(): return at(fall(put(3.2, (c(18254, 56.5, 58.4, hp=40, i=.02, o=.9), 0, -3), (c(13634, 15.9, 17.9, .72, hp=40, i=.05, o=.6), .25, 0)), (0, 0), (1.6, 0), (3.1, -16)), -14, top=-1.5, hp=38, fo=.6, w=.4)
def hum_loop(): return looped(at_loop(ring_loop(7096, 20., 14., 2., hp=45, lp=3000), -24))

MAKE = dict(car_idle=0, car_run=0, car_high=0, big_idle=0, big_run=0, big_high=0, car_start=0, big_start=0, car_door=0, car_horn=0, car_alarm=0, car_skid=0, car_roll=0, car_grit=0, tank_idle=0, tank_run=0, tank_track=0, tank_turret=0, tank_hatch=0, tank_thud=0, tank_crush=3, tank_load=0, bus_idle=0, bus_run=0, bus_roll=0, bus_rattle=0, bus_brake=0, bus_lever=0, bus_off=0, bus_bonk=0, bus_groan=0, bus_clocks=0, bus_tick=0, gen_loop=0, gen_catch=0, gen_cough=0, gen_stop=0, hum_loop=0)
LOOPS = ('_idle', '_run', '_high', '_skid', '_roll', '_grit', '_track', '_turret', '_rattle', '_clocks', '_tick', '_loop')
if __name__ == '__main__':
    for k in sys.argv[2:] or MAKE:
        for i in range(max(1, MAKE[k])): x = globals()[k](i) if MAKE[k] else globals()[k](); save(f'{k}_{i}' if MAKE[k] else k, np.stack([x, x], 1), 1, 'v3' if k.endswith(LOOPS) else 'v4')
        print(f'{k:12s}{len(x) / SR:.2f} s', flush=True)
