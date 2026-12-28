"""The Sunday in June (src/lv/june.js), as it sounds when it runs backwards: a wave on sand, and the air over a beach at a quarter to seven (gulls, a cloth in the wind, bulbs touching).
usage: june.py      -> sounds/wash_rew.mp3, sounds/june_air.mp3"""
import numpy as np, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; rs = np.random.default_rng(21)
bp = lambda x, a, b, n=2: sosfilt(butter(n, [a, b], 'band', fs=SR, output='sos'), x)
lp = lambda x, a, n=2: sosfilt(butter(n, a, 'low', fs=SR, output='sos'), x)
hp = lambda x, a, n=2: sosfilt(butter(n, a, 'high', fs=SR, output='sos'), x)
T = lambda s: np.arange(int(s*SR))/SR
def save(name, x, rms):
    x = x-x.mean(); e = np.sqrt((x**2).mean()); x = np.tanh(x*rms/max(e, 1e-9)); f = int(.02*SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '80k', f'sounds/{name}.mp3'], input=x.astype(np.float32).tobytes(), check=True)
# ---- one wave, forwards: it breaks a little, runs up with a hiss that gets higher as it gets thinner, stands, and the sand drinks it (a fizz of bubbles)
t = T(6.2); n = rs.normal(0, 1, len(t)); up = np.clip(t/1.9, 0, 1)
body = lp(hp(n, 90), 700)*np.exp(-((t-.35)/.42)**2)*1.5+bp(n, 300, 1800)*np.sin(np.pi*np.clip(t/2.6, 0, 1))**.8*.9
hiss = sum(bp(n, a, b)*g for a, b, g in [(1500, 4200, np.exp(-((t-1.3)/.75)**2)*.75), (3200, 9000, np.exp(-((t-1.9)/1.05)**2)*.55)])
fz = np.zeros(len(t)); k = rs.random(5200)**.55*6.0
for q in k:
    i = int(q*SR); m = int(rs.uniform(.0006, .0030)*SR)
    if i+m*4 < len(fz) and q > 1.0: a = rs.uniform(.1, 1)**2*np.exp(-max(0, q-2.2)/1.7); w = np.arange(m*4)/SR; fz[i:i+m*4] += a*np.sin(2*np.pi*rs.uniform(2600, 9000)*w)*np.exp(-w/(m/SR))
back = bp(n, 700, 2600)*np.exp(-((t-3.7)/1.2)**2)*.22
w = body*.9+hiss+fz*.55+back; w *= np.clip(t/.15, 0, 1)*np.clip((6.2-t)/.8, 0, 1); save('wash_rew', w[::-1], .13)
# ---- the air: 23 seconds, made forwards and turned round
L = 23.0; t = T(L); x = np.zeros(len(t)+SR*3)
def put(at, y, g): i = int(at*SR); x[i:i+len(y)] += y*g
def kyow(f, d, r=1.):                                                          # one cry: up, over the top, down, with a crack in it
    s = T(d); u = s/d; p = f*(1+.34*np.sin(np.pi*np.clip(u*1.25, 0, 1))-.30*u); ph = 2*np.pi*np.cumsum(p*(1+.012*np.sin(2*np.pi*31*s)*r))/SR; y = sum(a*np.sin(ph*h+h*.7) for h, a in [(1, .5), (2, 1), (3, .72), (4, .36), (5, .22), (6, .10)]); y += .16*bp(rs.normal(0, 1, len(s)), 1500, 5000)*r
    return y*np.sin(np.pi*np.clip(u, 0, 1))**.55*np.clip(1.15-u, 0, 1)
def gull(at, f, g, n=5, d=.30):
    q = at
    for i in range(n): dd = d*(1.25 if i == 0 else 1-.05*i); put(q, kyow(f*(1+.05*(i == 0)-.012*i), dd), g*(1-.09*i)); q += dd*rs.uniform(1.12, 1.35)
gull(2.2, 690, .050); gull(9.6, 760, .030, 4, .26); gull(10.3, 640, .034, 6, .24); gull(16.4, 720, .060, 3, .36); gull(19.8, 800, .020, 5, .22)
ir = rs.normal(0, 1, int(1.6*SR))*np.exp(-np.arange(int(1.6*SR))/SR/.34); ir = bp(ir, 300, 4200); ir /= np.sqrt((ir**2).sum()); x = x+.42*fftconvolve(x, ir)[:len(x)]; x = lp(x, 4200)
for at in [1.0, 4.6, 5.1, 8.3, 12.2, 12.9, 15.5, 20.9]:                           # muslin
    d = rs.uniform(.5, .9); s = T(d); y = lp(hp(rs.normal(0, 1, len(s)), 60), 520)*(np.maximum(0, np.sin(2*np.pi*rs.uniform(5, 8)*s+rs.random()*6))**3)*np.sin(np.pi*s/d); put(at, y, .16)
for at in np.sort(rs.uniform(.5, L-1, 13)):                                        # two bulbs on a wire
    s = T(.5); f = rs.uniform(3300, 5200); y = sum(np.sin(2*np.pi*f*h*s)*np.exp(-s*q) for h, q in [(1, 16), (1.51, 24), (2.27, 38)]); put(at, y*np.clip(s/.0008, 0, 1), rs.uniform(.002, .007))
x = x[:len(t)]+lp(rs.normal(0, 1, len(t)), 380)*.010*(1+.5*np.sin(2*np.pi*t/7.7)); save('june_air', x[::-1], .030)
