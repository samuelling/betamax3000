"""What one hears inside Osprey Six. usage: python3 tools/six.py -> sounds/heli_*.mp3"""
import subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; rs = np.random.default_rng(1641); T = lambda d: np.arange(int(d*SR))/SR
F = lambda x, f, k, n=2: sosfilt(butter(n, f, k, fs=SR, output='sos'), x)
def save(n, x, peak=.8, q=5):
    x = x/np.abs(x).max()*peak; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-q:a', str(q), f'sounds/{n}.mp3'], stdin=subprocess.PIPE); p.communicate((x*32767).astype('<i2').tobytes()); print(n, round(len(x)/SR, 2), 's, rms', round(float(np.sqrt((x*x).mean())), 3))
def room(x, d=.16, wet=.3):
    n = int(d*SR); ir = np.zeros(n); ir[0] = 1; q = F(rs.normal(0, 1, n), 4200, 'low')*np.exp(-np.arange(n)/SR/(d*.22)); q[:int(.003*SR)] = 0; return fftconvolve(x, ir+q/np.sqrt((q*q).sum())*wet)
# the tone in a helicopter whose rotor is too slow: two reeds, on and off, out of a small loudspeaker behind the pilots. It goes round without a seam: two and a half beats a second, four of them, and whole waves
t = T(1.6); on = F(np.tile(((t*2.5) % 1 < .62)*1., 3), 70, 'low'); L = len(t); tt = np.arange(3*L)/SR; a = np.sign(np.sin(2*np.pi*760*tt))*.6+np.sign(np.sin(2*np.pi*1015*tt))*.4; y = room(F(a*on, [480, 3400], 'band'))[L:2*L]; save('heli_alarm', y)
