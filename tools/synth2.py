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
def nuke(d=16): t = T(d); return np.tanh(lp(noise(t), 70, 3) * 12 * np.interp(t, [0, .1, 1.5, 6, d], [0, 1, .8, .5, 0]) + lp(noise(t), 300) * 2.2 * np.interp(t, [0, .05, .8, 5, d], [0, 1, .5, .2, 0]))
save('nuke', nuke(), nuke())
# ---- the state park, and home
def over(x, d=1.7, wet=.5, f=2600):                                          # the same sound come back off the far shore
    n = int(d * SR); ir = lp(rng.standard_normal(n), f) * np.exp(-np.arange(n) / SR * 3.4 / d * 1.6); ir[:int(.04 * SR)] *= .2; ir /= np.sqrt((ir ** 2).sum()); y = np.convolve(x, ir) if len(x) < 4000 else np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n)); o = np.zeros(len(x) + n); o[:len(x)] = x; o[:len(y)] += y[:len(o)] * wet; e = int(.42 * SR); o[e:e + len(x)] += lp(x, 1700)[:len(o) - e] * .16; return o
def tone(f, a, h=(1, .22, .06)): p = 2 * np.pi * np.cumsum(f) / SR; return sum(k * np.sin(p * (i + 1)) for i, k in enumerate(h)) * a
def loon():
    t = T(5.2); k = lambda x, y: np.interp(t, x, y)
    f = k([0, .12, .62, .74, 1.75, 1.95, 2.25], [640, 712, 730, 1080, 1120, 905, 860]); a = k([0, .10, .55, .68, .8, 1.7, 2.3, 2.5], [0, .5, .55, .35, 1, .9, .35, 0]); w = tone(f * (1 + .004 * np.sin(t * 34)), a)
    u = t - 3.0; g = 1120 + 190 * np.sin(2 * np.pi * 7.4 * u); b = np.interp(u, [0, .06, .9, 1.15], [0, .55, .5, 0]) * (u > 0); w += tone(g, b * (.75 + .25 * np.sin(2 * np.pi * 7.4 * u)))
    return over(w, 2.2, .55)
save('loon', loon(), loon(), .7)
def chickadee(): t = T(1.25); f = np.interp(t, [0, .36, .44, .9, 1.25], [4080, 4000, 3520, 3470, 3460]); a = np.interp(t, [0, .03, .30, .38, .44, .47, .62, .66, .70, .98, 1.06], [0, 1, .85, 0, 0, .9, .8, .25, .85, .7, 0]); return over(tone(f, a, (1, .04)), .7, .22, 6000)
save('chickadee', chickadee(), g=.5)
def crows(d=6.0):
    n = int(d * SR); o = np.zeros(n + 9 * SR)
    for i in range(46):
        l = rng.uniform(.20, .36); m = int(l * SR); t = np.arange(m) / SR; f0 = rng.uniform(430, 640); f = f0 * np.interp(t / l, [0, .2, 1], [.86, 1.06, .8]); p = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(p * k + k) / k ** .45 for k in range(1, 9)); x = np.tanh(x * 1.6 + rng.standard_normal(m) * .8); x = bp(x, 700, 3400) * np.interp(t / l, [0, .08, .7, 1], [0, 1, .8, 0]) * rng.uniform(.12, .6); g = rng.gamma(2.0, .8); at = int(g * SR); o[at:at + m] += x * (g < d - .5)
    for i in range(70):
        m = int(.07 * SR); t = np.arange(m) / SR; g = rng.gamma(1.6, .55); at = int(min(g, d) * SR); o[at:at + m] += (g < d - .5) * bp(rng.standard_normal(m), 180, 1500) * np.sin(np.pi * t / t[-1]) ** 2 * rng.uniform(.3, 1.3)
    o = o[:n + SR]; return over(o * np.interp(np.arange(len(o)) / SR, [0, .05, d - 1.4, d + 1], [0, 1, .5, 0]), 1.1, .3)
save('crows', crows(), crows(), .8)
def crackle(d=7):
    n = int(d * SR); o = lp(rng.standard_normal(n), 210, 2) * .55 * (1 + .5 * lp(rng.standard_normal(n), 2.5) * 40)
    for i in range(120): m = int(rng.uniform(.002, .02) * SR); at = int(rng.uniform(0, d - .05) * SR); o[at:at + m] += bp(rng.standard_normal(m + 60), 900, 7000)[60:] * np.exp(-np.arange(m) / m * 4) * rng.gamma(1.1, .8)
    return loop(o)
save('fire_loop', crackle(), crackle(), .6)
def ring():
    t = T(3.4); o = np.zeros_like(t)
    for i in range(46):
        at = i / 23.0; u = t - at; f = (1318, 1567)[i & 1]; o += np.where(u > 0, sum(k * np.sin(2 * np.pi * f * r * np.maximum(u, 0) + r) * np.exp(-np.maximum(u, 0) * dk) for r, k, dk in ((1, 1, 5), (2.41, .5, 9), (3.9, .35, 14), (5.3, .2, 22))), 0) * .4
    return over(bp(o, 500, 9000), .5, .25, 5000)
save('phone_ring', ring(), g=.7)
def tock(): t = T(1.0); u = np.maximum(t - .5, 0); return (bp(noise(t), 1500, 5200) * np.exp(-t * 190) + .75 * bp(noise(t), 1100, 4000) * np.exp(-u * 190) * (t > .5)) * 1.6 + .12 * np.sin(2 * np.pi * 610 * t) * np.exp(-t * 60)
save('clock_loop', tock(), g=.35)
def pickup(): t = T(.5); return bp(noise(t), 500, 4200) * np.exp(-t * 70) + .7 * bp(noise(t), 300, 2400) * np.exp(-np.maximum(t - .16, 0) * 60) * (t > .16)
save('phone_up', pickup(), g=.6)
def door(): t = T(1.5); f = 210 + 90 * np.sin(t * 5.1) + 40 * lp(noise(t), 9) * 14; p = np.cumsum(f) / SR; x = bp((p % 1 < .06) * 1.0 + .05 * noise(t), 500, 3200) * np.interp(t, [0, .10, .16, .5, .95, 1.1], [0, 0, .32, .20, .10, 0]); x += bp(noise(t), 900, 4500) * np.exp(-t * 85) * .8 + bp(noise(t), 1600, 5200) * np.exp(-np.maximum(t - .07, 0) * 110) * (t > .07) * .6; x += lp(noise(t), 240, 2) * np.exp(-np.maximum(t - .98, 0) * 20) * (t > .98) * 1.6; return x
save('door_open', door(), g=.55)
