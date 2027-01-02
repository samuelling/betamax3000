# The rooms everything is heard in: real ones, caught with a clap, a burst balloon or a sweep, freed of what the clap itself sounded like. A kitchen (every house in the game), a church hall
# (gymnasium, corridors, the customs hall), an underground garage (holds, hangars, everything of steel and concrete), a lane between walls (a street in town), the inside of a parked car.
# usage: python3 tools/rooms.py <folder of raw recordings>
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); import numpy as np, subprocess, soundfile as sf, tempfile
from scipy.signal import butter, sosfiltfilt
SRC = sys.argv[1]; SR = 48000; OUT = os.environ.get('OUT')
def raw(n): x, sr = sf.read(f'{SRC}/{n}.flac', always_2d=True); assert sr == SR; return x[:, 0]
def smooth(m, f, w=1 / 3):                                       # a spectrum with everything narrower than a third of an octave taken out of it
    l = np.log2(np.maximum(f, 20)); q = np.linspace(np.log2(20), np.log2(SR / 2), 400); v = np.array([np.sqrt((m[(l > a - w / 2) & (l < a + w / 2)] ** 2).mean()) if ((l > a - w / 2) & (l < a + w / 2)).any() else np.nan for a in q]); ok = ~np.isnan(v); return np.interp(l, q[ok], v[ok])
def room(n, L, flat=True, lo=110, hi=13500):
    """from just after the sound itself to where it is lost in the noise; flat: what the clap or the balloon had more of than a true impulse is taken back out"""
    x = raw(n); p = int(np.argmax(np.abs(x[:SR * 6 if len(x) > SR * 6 else len(x)]))); y = x[max(0, p - 48):p + int(L * SR)].copy(); N = 1 << int(np.ceil(np.log2(len(y) * 2))); f = np.fft.rfftfreq(N, 1 / SR)
    if flat:
        d = y[:int(.0045 * SR)].copy(); d *= np.concatenate([np.ones(len(d) // 2), np.cos(np.linspace(0, np.pi / 2, len(d) - len(d) // 2)) ** 2]); D = smooth(np.abs(np.fft.rfft(d, N)), f); r = D[(f > 500) & (f < 4000)].mean(); g = np.clip(r / (D + 1e-12), 10 ** (-14 / 20), 10 ** (14 / 20)); y = np.fft.irfft(np.fft.rfft(y, N) * g, N)[:len(y)]
    y = sosfiltfilt(butter(2, (lo, hi), 'band', fs=SR, output='sos'), np.concatenate([y, np.zeros(SR // 10)]))[:len(y)]
    k = 48 + int(.0022 * SR); y[:k] *= np.linspace(0, 1, k) ** 4     # what comes straight is there already
    w = int(.02 * SR); e = np.array([(y[i:i + w] ** 2).mean() for i in range(0, len(y) - w, w)]); q = 10 * np.log10(e + 1e-16); fl = np.percentile(q[-max(5, len(q) // 8):], 50); s = np.where(q > fl + 7)[0]; end = min(len(y), (s[-1] + 1) * w + 1) if len(s) else len(y); m = min(end, int(.25 * SR)); y = y[:end]; y[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
    return y
def even(y, top=2600, lo=190, w=.55):
    """what is left of the microphone and the clap in the sum of it: as much of every pitch as a room gives back, and a little less at both ends"""
    N = 1 << int(np.ceil(np.log2(len(y) * 2))); f = np.fft.rfftfreq(N, 1 / SR); M = smooth(np.abs(np.fft.rfft(y, N)), f, w); o = np.log2(np.maximum(f, 20)); t = np.where(f < lo, -6.5 * (np.log2(lo) - o), 0) - np.where(f > top, 3.6 * (o - np.log2(top)), 0) - .8 * np.clip(o - np.log2(500), 0, 9)
    g = 10 ** (t / 20) / (M + 1e-12); k = (f > 300) & (f < 6000); g = np.clip(g / np.median(g[k]), 10 ** (-16 / 20), 10 ** (16 / 20)); return np.fft.irfft(np.fft.rfft(y, N) * g, N)[:len(y)]
def other(y, seed):                                              # the same room for the other ear, where there was only one microphone: a scatter of small echoes, each of them too short to hear
    R = np.random.default_rng(seed); n = int(.018 * SR); v = np.zeros(n); v[0] = .35
    for i in range(0, n, 34): v[min(n - 1, i + R.integers(0, 34))] += (1 if R.random() < .5 else -1) * np.exp(-i / n * 3.2)
    v /= np.sqrt((v ** 2).sum()); return np.convolve(y, v)[:len(y)]
def pair(l, r):
    l, r = even(l), even(r); n = max(len(l), len(r)); z = np.zeros((n, 2)); z[:len(l), 0] = l / np.sqrt((l ** 2).sum()); z[:len(r), 1] = r / np.sqrt((r ** 2).sum()); return z
def lane():
    y = room(28004, 1.5); return pair(other(y, 3), other(y, 8))
def cabin():
    y = room(28933, .16, True, 70, 11000); return pair(other(y, 1), other(y, 2))
MAKE = { 'room_small': lambda: pair(room(4569, .95), room(47669, .95)), 'room_hall': lambda: pair(room(21357, 1.9), room(46251, 1.9)), 'room_steel': lambda: pair(room(5584, 2.5, False, 60), other(room(18687, 2.5, False, 60), 5)), 'room_town': lane, 'room_car': cabin }
if __name__ == '__main__':
    for k, f in MAKE.items():
        if sys.argv[2:] and k not in sys.argv[2:]: continue
        z = f(); z *= .89 / np.abs(z).max(); t = f'{OUT}/{k}.wav' if OUT else tempfile.mktemp('.wav'); sf.write(t, z, SR, subtype='FLOAT')
        if not OUT: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', t, '-b:a', '160k', f'{HERE}/../sounds/{k}.mp3'], check=True); os.remove(t)
        a = [np.abs(np.fft.rfft(z[:, 0])) ** 2, np.fft.rfftfreq(len(z), 1 / SR)]; b = [10 * np.log10(a[0][(a[1] >= u) & (a[1] < 2 * u)].sum() + 1e-9) for u in (125, 250, 500, 1000, 2000, 4000, 8000)]; print(f'{k:11} {len(z) / SR:.2f} s  ears {np.corrcoef(z[:, 0], z[:, 1])[0, 1]:.2f}  energy per octave from 125: ' + ' '.join(f'{v - max(b):.0f}' for v in b))
