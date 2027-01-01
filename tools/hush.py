"""A shot through a silencer: what is left of it is the push of the gas, a cough, and the bolt.
Put together from two free recordings (CC0, freesound.org: 26329 in the set is "Silenced Gunshot 3" by morganpurkis, 24002 "Pistol - perfect shot with silencer" by PITCHEDsenses, 2470 "Silenced shotgun gunshot" by
UnderlinedDesigns).   python3 tools/hush.py <folder with 26329.* 24002.* 2470.*>      writes sounds/shot_hush_<n>.mp3 and sounds/shot_hushp_<n>.mp3"""
import sys, os, glob, subprocess, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
from fractions import Fraction
SR = 48000; SRC = sys.argv[1]; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n): f = [x for x in glob.glob(f'{SRC}/{n}.*') if not x.endswith('.json')][0]; return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
def onset(y): a = np.abs(y); i = int(np.argmax(a > a.max() * .12)); return y[max(0, i - 60):]
def flt(y, kind, f, n=2): return sosfilt(butter(n, f, kind, fs=SR, output='sos'), y)
def pitch(y, k): r = Fraction(1 / k).limit_denominator(60); return resample_poly(y, r.numerator, r.denominator)
def fit(y, n): o = np.zeros(n); m = min(n, len(y)); o[:m] = y[:m]; return o
def fade(y, a, b): n = len(y); t = np.arange(n) / SR; e = np.ones(n); e[t > a] = np.exp(-(t[t > a] - a) / b); return y * e
A, B, C = (onset(load(n)) for n in (26329, 24002, 2470)); A, B, C = (x / np.abs(x).max() for x in (A, B, C)); rng = np.random.default_rng(7)
def air(n, f, tau): y = flt(rng.standard_normal(n), 'band', f); t = np.arange(n) / SR; return y / np.abs(y).max() * np.minimum(1, t / .004) * np.exp(-t / tau)
def make(p, body, top, tail, n):
    y = .95 * fit(flt(pitch(A, p), 'highpass', 90), n) + top * fit(fade(flt(pitch(B, p), 'band', [260, 7200]), .085, .050), n) + body * fit(fade(flt(pitch(C, p), 'lowpass', 210), .050, .045), n) + .34 * air(n, [700, 5200], .030) + tail * air(n, [180, 1500], .20)
    return y
def save(name, y, peak):
    y = flt(y, 'highpass', 38); y = np.tanh(y * 1.5 / np.abs(y).max()); k = int(.03 * SR); y[-k:] *= np.linspace(1, 0, k) ** 2; y *= peak / np.abs(y).max(); side = np.roll(y, 11) * .96
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', f'{HERE}/sounds/{name}.mp3'], input=np.stack([y, side], 1).astype(np.float32).tobytes(), check=True)
for i, p in enumerate((.90, .94, .87)): save(f'shot_hush_{i}', make(p, .85, .62, .050, int(.62 * SR)), .92)
for i, p in enumerate((1.16, 1.22, 1.11)): save(f'shot_hushp_{i}', make(p, .45, .70, .030, int(.42 * SR)), .80)
print('done')
