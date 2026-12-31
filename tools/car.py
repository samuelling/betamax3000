"""The sounds of the cars he can drive (src/drive), all of them worked out here: four cylinders idling and pulling, tyres on the road, tyres that let go, the starter, a door, the horn. The bigger ones turn slower (cab.js).
usage: python3 tools/car.py [name …]"""
import sys, numpy as np
from tank import *
def four(rpm, T, bite, air, tick, seed):
    r = np.random.default_rng(seed); cyc = 120/rpm; N = round(T/cyc); n = int(N*cyc*SR); y = np.zeros(n); k = np.zeros(n); amp = 1+.10*r.normal(size=4); t = T_(.06); f0 = 62+rpm*.012
    for c in range(N):
        for i in range(4): at = (c+i/4)*cyc*SR+r.normal(0, 10); a = amp[i]*(1+.07*r.normal()); add(y, at, a*(np.sin(TAU*f0*t)*np.exp(-t*(46+rpm*.010))+.55*np.sin(TAU*f0*2.1*t+.5)*np.exp(-t*80))); m = int(.007*SR); add(k, at, a*r.normal(0, 1, m)*np.exp(-np.arange(m)/SR*700))
    ex = norm(circ(y, lambda f: res(92, 1.2, 1.)(f)+res(176, 1.8, .8)(f)+res(330, 2.2, .45*bite)(f)+res(610, 2.4, .25*bite)(f)+.12*lp(1100)(f))); kn = norm(circ(k, lambda f: res(1900, 1.5, .8)(f)+res(3600, 2., .5)(f))); e = circ(np.abs(y), lp(rpm/60*2*1.3)); e = .35+.65*e/e.max(); a = circ(r.normal(0, 1, n), bp(180, 1500)); a = a/a.std()*.20*e; tt = np.arange(n)/SR; q = lambda f: round(f*n/SR)*SR/n; o = rpm/60; g = sum(w*np.sin(TAU*q(o*h)*tt+h) for h, w in ((2, .5), (4, .35), (6, .2), (8, .12), (11, .05)))
    return ex+tick*kn+air*a+bite*.10*g
def car_idle(): x = four(820, 4.4, .5, .7, .16, 5); n = len(x); t = np.arange(n)/n; loop('car_idle', np.tanh(circ(x, lp(2600))*(1+.06*np.sin(TAU*3*t))*1.1), peak=.75)
def car_run(): x = four(2700, 4.0, 1.5, 1.5, .07, 6); loop('car_run', np.tanh(circ(x, lp(3400))*1.5), peak=.8)
def car_roll(): n = int(5*SR); a = circ(noise(n), lambda f: bp(60, 420)(f)+.35*bp(700, 1500, 3)(f)); w = circ(noise(n), bp(300, 3000, 1)); e = circ(noise(n), lp(1.2)); loop('car_roll', a/a.std()+.30*w/w.std()*(1+.3*e/e.std()*.5), peak=.6)
def car_skid():
    n = int(3.2*SR); t = np.arange(n)/SR; dr = circ(noise(n), lp(5)); dr = dr/dr.std(); q = lambda f: round(f*n/SR)*SR/n; x = 0
    for f, g in ((640, 1.), (905, .8), (1130, .55), (1510, .4), (1890, .25)): ph = TAU*q(f)*t+3.4*np.cumsum(dr-dr.mean())/SR*TAU*3; x = x+g*(np.sin(ph)+.35*np.sin(2*ph))*(1+.35*circ(noise(n), lp(28))/.03*.1)
    h = circ(noise(n), bp(700, 3800)); loop('car_skid', np.tanh(x*.5+h/h.std()*.42), peak=.6)
def car_start():
    n = int(1.35*SR); y = np.zeros(n); t = T_(.62); wh = sum(a*np.sin(TAU*f*t) for f, a in ((236, 1.), (472, .6), (944, .35), (1410, .2)))*(1+.5*np.sin(TAU*9.5*t))*np.minimum(1, t*40)*np.minimum(1, (.62-t)*30); put(y, .02, wh*.34+.10*noise(len(t))*(1+.5*np.sin(TAU*9.5*t))); k = four(1500, 1.2, 1.2, 1.2, .2, 7); k = k[:int(.72*SR)]; put(y, .55, k*np.interp(np.arange(len(k))/SR, [0, .08, .3, .72], [0, 1., .7, 0])*1.1); save('car_start', np.tanh(y*1.2), peak=.75)
def car_door():
    n = int(.62*SR); y = np.zeros(n); m = int(.05*SR); put(y, .01, .30*ring([2100, 3300, 1450], [.012, .009, .02], [1, .7, .6], .10)); t = T_(.42); put(y, .13, np.sin(TAU*np.cumsum(72+60*np.exp(-t*40))/SR)*np.exp(-t*17)*1.3+.35*ring([210, 340, 575], [.05, .04, .03], [1, .8, .5], .42)); put(y, .13, .8*noise(m)*np.exp(-np.arange(m)/SR*190)); put(y, .17, .25*ring([1700, 2600], [.012, .01], [1, .7], .1)); save('car_door', np.tanh(circ(y, lp(5200))*1.2), peak=.85)
def car_horn(): n = int(.62*SR); t = np.arange(n)/SR; x = sum(g*np.sign(np.sin(TAU*f*t))*.5+g*np.sin(TAU*f*t) for f, g in ((415, 1.), (523, .9))); x = circ(x, lambda f: bp(350, 3600)(f)); save('car_horn', x*np.minimum(1, t*90)*np.minimum(1, (.62-t)*22), peak=.7)
for n in sys.argv[1:] or ['car_idle', 'car_run', 'car_roll', 'car_skid', 'car_start', 'car_door', 'car_horn']: globals()[n]()
