"""What one hears in All OK: the inside of a transport with four engines, and its ramp going down. usage: python3 tools/jump.py -> sounds/hold_loop.mp3 ramp_run.mp3"""
import subprocess, numpy as np
from scipy.signal import butter, sosfilt
SR = 44100; rs = np.random.default_rng(1291); T = lambda d: np.arange(int(d*SR))/SR
F = lambda x, f, k, n=2: sosfilt(butter(n, f, k, fs=SR, output='sos'), x)
C = lambda x, f, k, n=2: F(np.tile(x, 3), f, k, n)[len(x):2*len(x)]                       # the same on something that goes round
one = lambda x: x/(np.abs(x).max()+1e-9)
def save(n, x, peak=.8, q=4):
    x = x/np.abs(x).max()*peak; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-q:a', str(q), f'sounds/{n}.mp3'], stdin=subprocess.PIPE); p.communicate((x*32767).astype('<i2').tobytes()); print(n, round(len(x)/SR, 2), 's, rms', round(float(np.sqrt((x*x).mean())), 3))
def modes(t, fs, ds, gs): return sum(g*np.sin(2*np.pi*f*t+rs.uniform(0, 6))*np.exp(-t/d) for f, d, g in zip(fs, ds, gs))
# ---- four propellers of four blades each, never quite in step, so the whole floor swells and lets go; the skin hums along, air goes past, and something small is loose somewhere
D = 9.0; L = int(D*SR); t = np.arange(L)/SR; y = np.zeros(L); r = lambda f, k: one(C(rs.normal(0, 1, L), f, k)); sw = lambda h, p: .5+.5*np.sin(2*np.pi*h*t/D+p)
for k, (f, a, p) in enumerate([(612, 1.0, 0), (613, .92, 1.1), (615, .85, 2.3), (610, .95, 4.0)]):              # turns to a loop: whole numbers, so that it goes round without a seam
    ph = 2*np.pi*f/D*t+p; y += a*(np.sin(ph)*.50+np.sin(2*ph+.4)*.34+np.sin(3*ph+1.7)*.17+np.sin(4*ph+.2)*.10+np.sin(6*ph)*.045+np.sin(9*ph+.9)*.022)*(1+.10*np.sin(2*np.pi*(k+2)*t/D+p))
y = np.tanh(y*.55)*.62; y += r(62, 'low')*.42*(.8+.2*sw(3, 1))+r([90, 420], 'band')*.30+r([420, 1500], 'band')*.10*(.75+.25*sw(4, .4))+r([1800, 5200], 'band')*.042*(.7+.3*sw(2, 2))+.018*np.sin(2*np.pi*round(1187*D)/D*t)*(.6+.4*sw(5, 0))
for i in range(46):                                                            # a buckle against a tube
    a = rs.uniform(0, D); q = T(.09); m = modes(q, [2410*rs.uniform(.96, 1.05), 3650, 5230, 7100], [.018, .012, .009, .006], [1, .6, .4, .2])*rs.uniform(.01, .05); j = (int(a*SR)+np.arange(len(q))) % L; y[j] += m
y = C(y, 30, 'high'); save('hold_loop', np.concatenate([y, y[:int(.12*SR)]]), .78)
# ---- the ramp: a pump takes hold of it, a lock lets go, and then the night comes in
D = 8.0; t = T(D); y = np.zeros(len(t)); run = np.clip((t-.35)/.5, 0, 1)*np.clip((7.05-t)/.25, 0, 1); f = 92+146*np.clip((t-.35)/.9, 0, 1)-18*np.clip((t-1.4)/5.5, 0, 1)+2.2*np.sin(2*np.pi*.8*t); ph = 2*np.pi*np.cumsum(f)/SR
y += run*(np.sin(ph)*.20+np.sin(2*ph+.3)*.26+np.sin(3*ph)*.14+np.sin(5*ph+1)*.10+np.sin(8*ph)*.05)*(1+.22*np.sin(2*np.pi*13.5*t))*.42+run*F(rs.normal(0, 1, len(t)), [1400, 5200], 'band')*.05
for a, v, f0 in [(.12, 1, 148), (.30, .5, 233), (7.06, 1.1, 96), (7.13, .6, 171)]:
    q = T(.7); i = int(a*SR); m = modes(q, [f0, f0*1.63, f0*2.41, f0*3.77, f0*5.9, f0*9.3], [.16, .12, .09, .06, .04, .02], [1, .7, .55, .35, .22, .12])*v*.5; m[:int(.004*SR)] += rs.normal(0, .4, int(.004*SR))*v; n = min(len(q), len(y)-i); y[i:i+n] += m[:n]
wind = np.clip((t-.9)/5.6, 0, 1)**1.5; g = .8+.2*np.sin(2*np.pi*.7*t+1)*np.sin(2*np.pi*.31*t); y += wind*g*(F(rs.normal(0, 1, len(t)), [110, 900], 'band')*.34+F(rs.normal(0, 1, len(t)), [700, 3600], 'band')*.16*wind)
y *= np.minimum(1, (D-t)/.7); save('ramp_run', y, .82)
