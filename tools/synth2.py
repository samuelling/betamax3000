"""Sounds for the later tapes, made from nothing: python3 tools/synth2.py [name ...]  -> sounds/*.mp3"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; rng = np.random.default_rng(7); W = set(sys.argv[1:]); T = lambda d: np.arange(int(SR * d)) / SR
def bp(x, a, b, n=2): return sosfilt(butter(n, [a, b], 'band', fs=SR, output='sos'), x)
def lp(x, f, n=2): return sosfilt(butter(n, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, n=2): return sosfilt(butter(n, f, 'high', fs=SR, output='sos'), x)
def noise(t): return rng.standard_normal(len(t))
def save(n, l, r=None, g=.85, br='96k'):
    if W and n not in W: return
    x = np.stack([l, l if r is None else r], 1); x = x / np.abs(x).max() * g; f = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-b:a', br, f'sounds/{n}.mp3'], stdin=subprocess.PIPE); f.communicate(x.astype(np.float32).tobytes()); print(n, round(len(l) / SR, 2))
def loop(x, f=.5):                                                          # fold the tail over the head so the ends meet
    n = int(f * SR); a = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(a) + x[-n:] * np.sqrt(1 - a); return y
# a cast bell about a metre and a half across: hum, prime, minor third, fifth, octave and the clank of the clapper
def bell():
    t = T(5.5); x = np.zeros_like(t)
    for r, a, d in ((.5, .55, .42), (1, .8, .62), (1.183, .75, .8), (1.506, .35, 1.1), (2, 1, 1.0), (2.514, .32, 1.8), (2.662, .28, 2.0), (3.011, .3, 2.4), (4.166, .2, 3.6), (5.433, .14, 5), (6.796, .1, 7)):
        for k, dt in ((1, 0), (.7, .9)): x += k * a * np.sin(2 * np.pi * (232 * r + dt * r * .5) * t + rng.uniform(0, 6)) * np.exp(-t * d)
    x += bp(noise(t), 1800, 6000) * np.exp(-t * 60) * 1.4; return x * np.minimum(1, t / .002)
save('bell', bell(), np.roll(bell(), 120))
# timber and masonry coming down: cracks, then a long roar with pieces landing in it
def fall(d=4.2, lo=60):
    t = T(d); r = lp(noise(t), 420) * np.interp(t, [0, .25, 1.1, d], [0, .5, 1, 0]) * 2.2 + lp(noise(t), 90, 3) * np.interp(t, [0, .3, 1.2, d], [0, .6, 1, 0]) * 4
    for _ in range(90):
        s = rng.beta(1.6, 2.4) * d * .9; i = int(s * SR); n = int(rng.uniform(.03, .16) * SR); e = np.exp(-np.arange(n) / SR * rng.uniform(25, 90)); f = rng.uniform(180, 2400); k = bp(rng.standard_normal(n + 400), f, f * rng.uniform(1.6, 3))[400:] * e * rng.uniform(.4, 2.2); r[i:i + n] += k[:len(r) - i][:n]
    return np.tanh(r * .8)
save('collapse', fall(), fall())
def wind(d=9):
    t = T(d); a = .55 + .45 * np.sin(2 * np.pi * t / d * 2 + 1) * np.sin(2 * np.pi * t / d * 3); return loop(bp(noise(t), 160, 900) * a + bp(noise(t), 500, 2200) * a ** 2 * .4)
save('wind_loop', wind(), wind(), .5)
def rain(d=8): t = T(d); x = hp(noise(t), 900) * .5 + bp(noise(t), 2500, 9000) * .5; return loop(x * (.9 + .1 * np.sin(2 * np.pi * t / d * 3)))
save('rain_loop', rain(), rain(), .5)
def thunder(d=6.5): t = T(d); x = lp(noise(t), 160, 3) * 5 * np.interp(t, [0, .08, .5, 1.4, 2.2, d], [0, 1, .6, .9, .4, 0]) * (1 + .5 * np.sin(t * 9 + np.sin(t * 3))); return np.tanh(x + bp(noise(t), 200, 1500) * np.exp(-t * 6) * 1.5)
save('thunder', thunder(), thunder())
# steel under strain
def groan(d=4.5):
    t = T(d); x = np.zeros_like(t)
    for f, a in ((62, 1), (93, .7), (141, .6), (233, .4), (377, .25)): w = np.cumsum(f * (1 + .06 * np.sin(2 * np.pi * .35 * t + rng.uniform(0, 6)) + .03 * lp(noise(t), 6) * 20)) / SR; x += a * np.tanh(3 * np.sin(2 * np.pi * w)) * np.interp(t, [0, .8, 2.6, d], [0, 1, .7, 0])
    return fftconvolve(lp(x, 900), np.exp(-T(1.2) * 4) * rng.standard_normal(int(SR * 1.2)))[:len(t)]
save('groan', groan(), groan())
def klaxon(d=2.4): t = T(d); x = np.sign(np.sin(2 * np.pi * np.cumsum(np.where((t % .8) < .4, 440, 330)) / SR)) * .5; return lp(bp(x, 250, 3000), 2600) * np.minimum(1, (d - t) * 20)
save('klaxon', loop(klaxon(), .05), g=.5)
# four big propellers from inside the hold
def props(d=6):
    t = T(d); x = np.zeros_like(t)
    for f0 in (67.2, 67.9, 68.5, 69.0):
        for h, a in ((1, 1), (2, .6), (3, .35), (4, .2), (6, .1)): x += a * np.sin(2 * np.pi * f0 * h * t + rng.uniform(0, 6))
    return loop(x * .3 + lp(noise(t), 500) * 1.2 + bp(noise(t), 700, 3000) * .15)
save('props_loop', props(), props(), .6)
def rush(d=6): t = T(d); return loop(bp(noise(t), 250, 4000) * (1 + .3 * lp(noise(t), 8) * 12) + lp(noise(t), 200) * 1.5)
save('rush_loop', rush(), rush(), .6)
def flak(): t = T(1.9); return np.tanh(lp(noise(t), 700) * np.exp(-t * 7) * 6 + bp(noise(t), 900, 5000) * np.exp(-t * 34) * 3 + lp(noise(t), 120, 3) * np.exp(-t * 2.6) * 5)
save('flak', flak(), flak())
def chute(): t = T(1.5); x = bp(noise(t), 300, 2600) * np.interp(t, [0, .1, .32, .36, .6, 1.5], [0, .5, 1, 1.8, .3, 0]); x += lp(noise(t), 160, 3) * np.exp(-np.maximum(t - .34, 0) * 9) * (t > .33) * 7; return x
save('chute', chute(), chute())
def click(): t = T(.5); return bp(noise(t), 2000, 7000) * np.exp(-t * 160) + .6 * bp(noise(t), 1200, 4200) * np.exp(-np.maximum(t - .11, 0) * 120) * (t > .11) + .3 * np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 60)
save('arm_click', click(), g=.7)
def owl(): t = T(3.0); x = np.zeros_like(t); 
def nuke(d=16): t = T(d); return np.tanh(lp(noise(t), 70, 3) * 12 * np.interp(t, [0, .1, 1.5, 6, d], [0, 1, .8, .5, 0]) + lp(noise(t), 300) * 2.2 * np.interp(t, [0, .05, .8, 5, d], [0, 1, .5, .2, 0]))
save('nuke', nuke(), nuke())
