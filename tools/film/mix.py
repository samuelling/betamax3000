"""Sound for the films: fetch a sound, turn it round, put it somewhere, and bring the whole to a level. Everything is 48 kHz stereo, as float arrays [n, 2]."""
import numpy as np, subprocess, glob, os
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
SR = 48000; FREE = os.environ.get('FREE', '/tmp/fs/c')
def read(p): b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
def snd(k): return read(f'sounds/{k}.mp3')
def free(n): return read([f for f in glob.glob(f'{FREE}/{n}.*') if not f.endswith('json')][0])                       # a recording in the public domain, by its number (README, Sounds)
db = lambda g: 10**(g/20.); rms = lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9)
def eq(x, lo=None, hi=None, n=2):
    if lo: x = sosfilt(butter(n, lo, 'high', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(n, hi, 'low', fs=SR, output='sos'), x, axis=0)
    return x
def peak(x, f, g, q=1.):
    """a little more or less round one frequency"""
    from scipy.signal import lfilter; A = 10**(g/40); w = 2*np.pi*f/SR; al = np.sin(w)/(2*q); b = [1+al*A, -2*np.cos(w), 1-al*A]; a = [1+al/A, -2*np.cos(w), 1-al/A]; return lfilter(np.array(b)/a[0], np.array(a)/a[0], x, axis=0)
def cut(x, a, b=None): return x[int(a*SR):None if b is None else int(b*SR)].copy()
def fade(x, a=.02, b=.02): n, m = max(1, int(a*SR)), max(1, int(b*SR)); n = min(n, len(x)); m = min(m, len(x)); x = x.copy(); x[:n] *= np.linspace(0, 1, n)[:, None]**1.5; x[-m:] *= np.linspace(1, 0, m)[:, None]**1.5; return x
rev = lambda x: x[::-1].copy()
def speed(x, k): n = int(len(x)/k); t = np.arange(n)*k; i = t.astype(int).clip(0, len(x)-2); f = (t-i)[:, None]; return x[i]*(1-f)+x[i+1]*f
def pan(x, p): m = x.mean(1); a = (p+1)*np.pi/4; return np.stack([m*np.cos(a), m*np.sin(a)], 1)*np.sqrt(2)
def level(x, L): return x*db(L-rms(x))                                       # to so many dB, on the average
def wow(x, d=.0009, seed=3):
    """a tape does not run evenly: slowly up and down, and a quick tremble on top"""
    r = np.random.default_rng(seed); n = len(x); t = np.arange(n)/SR; p = np.cumsum(1+d*np.sin(2*np.pi*.53*t+r.random()*6)+d*.5*np.sin(2*np.pi*1.37*t)+d*.35*np.sin(2*np.pi*8.3*t)); p = p*(n-2)/p[-1]; i = p.astype(int).clip(0, n-2); f = (p-i)[:, None]; return x[i]*(1-f)+x[i+1]*f
def camcorder(x): x = eq(x, 150, 7200); x = peak(x, 2600, 3, .8); e = np.sqrt(sosfiltfilt(butter(1, 5, 'low', fs=SR, output='sos'), (x**2).mean(1)).clip(1e-9)); return wow(x*((e/.05+1)**-.45)[:, None])         # its little microphone, and the level it sets by itself
def room(x, s=.7, wet=.2, hi=5000, seed=5): r = np.random.default_rng(seed); n = int(s*2.2*SR); t = np.arange(n)/SR; ir = r.normal(0, 1, (n, 2))*np.exp(-t/(s/3.))[:, None]; ir = eq(ir, 180, hi); ir /= np.sqrt((ir**2).sum(0)); w = np.stack([fftconvolve(x[:, c], ir[:, c]) for c in (0, 1)], 1); o = np.zeros_like(w); o[:len(x)] = x; return o+w*wet
class Track:
    def __init__(s, sec): s.x = np.zeros((int(sec*SR), 2)); s.n = len(s.x)
    def put(s, x, t, g=0.):
        """x, from second t on, g dB louder"""
        i = int(round(t*SR)); a = max(0, -i); b = min(len(x), s.n-i)
        if b > a: s.x[i+a:i+b] += x[a:b]*db(g)
        return s
    def auto(s, K): t = np.arange(s.n)/SR; s.x *= db(np.interp(t, [k[0] for k in K], [k[1] for k in K]))[:, None]; return s          # louder and quieter as it goes: [second, dB]
def loud(x):
    """how loud it is to an ear (ITU-R BS.1770)"""
    from scipy.signal import lfilter; y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0); n, h = int(.4*SR), int(.1*SR); P = np.array([(y[i:i+n]**2).mean(0).sum() for i in range(0, len(y)-n, h)])+1e-12; L = -.691+10*np.log10(P); P = P[L > -70]; g = -.691+10*np.log10(P.mean())-10; P = P[-.691+10*np.log10(P) > g]; return -.691+10*np.log10(P.mean())
def master(x, L=-19., top=-1.5):
    """to that loudness, and nothing over the top"""
    x = x*db(L-loud(x)); c = db(top); p = np.abs(x).max(1); w = int(.004*SR); from scipy.ndimage import maximum_filter1d, uniform_filter1d; g = np.minimum(1, c/np.maximum(maximum_filter1d(p, 2*w+1), 1e-9)); g = uniform_filter1d(g, 2*w+1); return np.clip(x*g[:, None], -c, c)
def save(x, path, kb=128): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', f'{kb}k', path], input=x.astype(np.float32).tobytes(), check=True)
