"""The sound of the opening, from the game's own sounds: sound.py <work dir>  ->  film.wav      (the picture's timing is film.py's)"""
import sys, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
OUT = sys.argv[1]; SR = 48000; SND = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../sounds/'); FPS = 24; F0 = 108; SN = 7; rnd = np.random.RandomState(3)
ORDER = ['beach', 'ship', 'church', 'barn', 'port', 'bomb', 'boston', 'school', 'ash', 'home']; N = {k: len(os.listdir(f'{OUT}/clips/{k}')) for k in ORDER}; END = F0+SN+sum(N.values())+SN; L = int(END/FPS*SR); room = np.zeros((L, 2)); tv = np.zeros((L, 2)); db = lambda v: 10**(v/20)
def load(n, rate=1., rev=False, cut=None, fade=.02):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{SND}{n}.mp3', '-f', 'f32le', '-ac', '2', '-ar', str(int(SR/rate)), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
    if cut: a = a[:int(cut*SR)].copy(); k = int(.25*SR); a[-k:] *= np.linspace(1, 0, k)[:, None]
    if rev: a = a[::-1]*(np.linspace(0, 1, len(a))**1.5)[:, None]          # it swells, and is gone
    k = int(fade*SR); a = a.copy(); a[:k] *= np.linspace(0, 1, k)[:, None] if rev else 1; a[-k:] *= np.linspace(1, 0, k)[:, None]; return a
def put(b, a, t, v=0., end=False):
    """end: it is over at t (something that runs backwards and folds up)"""
    i = int(t*SR)-(len(a) if end else 0); j = max(0, -i); i = max(0, i); a = a[j:j+max(0, L-i)]; b[i:i+len(a)] += a*db(v)
band = lambda a, lo, hi, n=2: sosfilt(butter(n, [lo, hi], 'band', fs=SR, output='sos'), a, axis=0)
# ---- the room: a tape goes in, the machine takes it, the set comes on
put(room, load('gear_2', .9), .02, -17); put(room, load('clack', .8), .70, -13); put(room, load('slide_in_0', .85), 1.02, -9); put(room, load('tape_in'), 1.22, -3); t = np.arange(int(1.2*SR))/SR; on = 57/FPS
thump = np.sin(2*np.pi*(38*t+9*(1-np.exp(-t*9))))*np.exp(-t*8)*.55+np.sign(np.sin(2*np.pi*60*t))*np.exp(-t*5.5)*.035; crack = rnd.normal(0, 1, len(t))*np.exp(-t*70)*.12; put(room, np.stack([thump+crack]*2, 1), on, 0); put(room, load('switch_big'), on-.05, -11)
# ---- what comes out of the set
T = np.arange(L)/SR; a0 = F0/FPS; hiss = band(rnd.normal(0, 1, L), 700, 6500)*.16; sn = np.interp(T, [on+.05, on+.25, a0, a0+SN/FPS, a0+SN/FPS+.08, (END-SN)/FPS-.02, (END-SN)/FPS+.02, END/FPS], [0, .55, .8, 1, .10, .10, 1, 1]); tv += (hiss*sn)[:, None]
hs = a0+(SN+sum(N[k] for k in ORDER[:-1]))/FPS; sp = np.interp(T, [a0, a0+.35, hs+.45, hs+1.25], [.2, 1, 1, 0]); ph = np.cumsum(2*np.pi*(150+250*sp+5*np.sin(2*np.pi*5.3*T)))/SR; whirr = (np.sin(ph)+.6*np.sin(2.01*ph)+.35*np.sin(3.98*ph)+.8*band(rnd.normal(0, 1, L), 900, 3800))*(1+.35*np.sin(2*np.pi*11.5*T*np.maximum(.2, sp)))*.026*(sp > .02)*np.sqrt(sp)*(T >= a0); room += whirr[:, None]
j = SN
for k in ORDER:
    s = a0+j/FPS; e = lambda f: s+f/FPS; put(tv, load('static'), s-.02, -14)
    if k == 'beach': put(tv, load('explosion_big_0', 1.15, True, 2.4), e(41), 0, True); put(tv, load('explosion_big_2', 1.0, True, 2.2), e(30), -3, True); put(tv, load('shot_far_1', 1., True), e(17), -4)
    if k == 'ship': put(tv, load('groan_1', 1.1, True), e(43), 1, True); put(tv, load('scrape_hard', .8, True), e(36), -2, True); put(tv, load('thunder_0', 1.2, True, 2.4), e(44), -5, True)
    if k == 'church': put(tv, load('collapse_1', 1.1, True, 2.6), e(33), -2, True); put(tv, load('bell'), e(32), -5)
    if k == 'barn': put(tv, load('explosion_big_1', 1., True, 2.4), e(39), 1, True); put(tv, load('collapse_0', 1.2, True, 2.0), e(38), -4, True)
    if k == 'port': put(tv, load('explosion_big_3', .9, True, 2.6), e(41), 2, True); put(tv, load('flak_1', 1., True), e(12), -7); put(tv, load('chute', 1., True), e(26), -5, True)
    if k == 'bomb': put(tv, load('nuke', 1.1, True, 3.0), e(36), 8, True); put(tv, load('chickadee'), e(37), -7)
    if k == 'boston': put(tv, load('collapse_1', .72, True, 3.2), e(43), 3, True); put(tv, load('explosion_big_2', .8, True, 2.4), e(45), -2, True); put(tv, load('collapse_0', .9, True, 2.0), e(28), -4, True)
    if k == 'school': put(tv, load('explosion_big_0', 1., True, 2.4), e(36), 1, True); put(tv, load('fire_loop', 1., False, 1.3), e(0), -7)
    if k == 'ash': put(tv, load('fire_loop', 1., False, 2.0), e(0), -3); put(tv, load('loon'), e(4), -5)
    if k == 'home': put(tv, load('mu_home', 1., False, 2.9), e(1), -5); put(tv, load('surf_loop', 1., False, 2.7), e(0), -12); put(room, load('tape_stop'), e(16), -9)
    j += N[k]
tv = band(tv, 190, 5200); tv = np.tanh(tv*1.5)/1.5; k = int(.22*SR); ir = rnd.normal(0, 1, (k, 2))*np.exp(-np.arange(k)/SR*26)[:, None]*.012; ir[0] = 1; tv = np.stack([fftconvolve(tv[:, c], ir[:, c])[:L] for c in (0, 1)], 1); room = np.stack([fftconvolve(room[:, c], ir[:, c])[:L] for c in (0, 1)], 1)
a = room*.95+tv*.62; a = np.tanh(a*1.05); a *= .84/np.abs(a).max(); a[-600:] *= np.linspace(1, 0, 600)[:, None]; wavfile.write(OUT+'/film.wav', SR, (a*32767).astype(np.int16)); print('film.wav', L/SR, 's', 'rms', [round(20*np.log10(np.sqrt((a[int(x*SR):int((x+1)*SR)]**2).mean())+1e-9), 1) for x in range(int(L/SR))])
