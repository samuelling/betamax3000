"""The lines added for the later battle, spoken by Kokoro (Apache-2.0, runs offline) and roughed up for the field: radio for the net, projected and
clipped for shouting. usage: voices.py <dir with kokoro-v1.0.fp16.onnx and voices-v1.0.bin>   -> sounds/vo_*.mp3, sounds/sh_*.mp3"""
import sys, re, subprocess, numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from kokoro_onnx import Kokoro
D = sys.argv[1]; K = Kokoro(f'{D}/kokoro-v1.0.fp16.onnx', f'{D}/voices-v1.0.bin'); SR = 44100; rs = np.random.default_rng(3)
bp = lambda x, a, b, n=3: sosfilt(butter(n, [a, b], 'band', fs=SR, output='sos'), x); hp = lambda x, f, n=2: sosfilt(butter(n, f, 'high', fs=SR, output='sos'), x); lp = lambda x, f, n=2: sosfilt(butter(n, f, 'low', fs=SR, output='sos'), x)
key = lambda t: '_'.join([w for w in (re.sub(r'[^a-z]', '', w) for w in t.lower().split(' ')) if w][:3])
def say(text, voice, speed, up=1.0):
    x, sr = K.create(text, voice=voice, speed=speed/up, lang='en-us'); x = np.asarray(x, np.float64); n = int(len(x)*SR/sr/up); x = np.interp(np.linspace(0, len(x)-1, n), np.arange(len(x)), x); e = np.convolve(np.abs(x), np.ones(882)/882, 'same'); i = np.nonzero(e > e.max()*.03)[0]; return x[max(0, i[0]-3000):i[-1]+2600]
def comp(x, th=.12, ratio=5):
    e = np.sqrt(np.convolve(x*x, np.ones(441)/441, 'same')+1e-9); g = np.where(e > th, (th+(e-th)/ratio)/e, 1.0); return x*g
def echo(x, wet=.16):                                                     # open air: a few early slaps off the dune and the house, then nothing
    n = int(.42*SR); ir = np.zeros(n); ir[0] = 1
    for t, g in ((.021, .30), (.047, .22), (.093, .16), (.171, .10), (.29, .06)): ir[int(t*SR)] += g*wet/.16
    ir[1:] += rs.normal(0, 1, n-1)*np.exp(-np.arange(1, n)/SR*14)*.006*wet/.16; return fftconvolve(x, ir)
def shout(x, dist=0):
    x = x/np.abs(x).max(); x = hp(x, 170); x = x+1.1*bp(x, 1300, 3800, 2)+.35*hp(x, 4200); x = comp(x/np.abs(x).max(), .10, 7); x = np.tanh(x/np.abs(x).max()*2.6); x = echo(x, .20+.2*dist); return lp(x, 9500-4000*dist)
def radio(x):
    x = x/np.abs(x).max(); x = comp(bp(x, 380, 3100, 4), .08, 8); x = np.tanh(x/np.abs(x).max()*3.4); n = len(x)+int(.10*SR); h = bp(rs.normal(0, 1, n), 500, 3000)*.020; y = np.zeros(n); y[int(.05*SR):int(.05*SR)+len(x)] = x; y = bp(y, 420, 2950, 3)+h; f = int(.012*SR); y[:f] *= np.linspace(0, 1, f); c = int(.055*SR); y[-c:] = bp(rs.normal(0, 1, c), 700, 2800)*.35*np.linspace(1, 0, c); return y
def save(name, x, rms=.17):
    x = x*(rms/np.sqrt(np.mean(x*x)+1e-9)); a = np.abs(x); x = np.where(a < .6, x, np.sign(x)*(.6+.37*np.tanh((a-.6)/.37))); f = int(.02*SR); x[-f:] *= np.linspace(1, 0, f); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-q:a', '5', f'sounds/{name}.mp3'], stdin=subprocess.PIPE); p.communicate((np.clip(x, -1, 1)*32767).astype('<i2').tobytes()); print(f'{name:34s} {len(x)/SR:5.2f} s')
RADIO = ['Drones inbound, low off the water. Shoot them down.', 'Mayflower, armor on the shore road. Hit it from upstairs.', 'Guns are sixty seconds out. Stay in that house.', "Bird's on the road. Load up, load up.", "Door gun, you're cleared hot. Light up those boats.", "Coming around. Last one's running for open water.", 'Mortars are yours. Mark a target.', 'Shot, over. Rounds on the way.', "Drone's up. You have the stick.", 'Gunship on station. Call your run.', 'Copy your mark. Coming in hot.']
DOANE = ['Somebody get on that fifty! Rake the waterline!', 'Beach is wired! Let them bunch up, then blow it!', 'Stay off the open asphalt! Use the cars!', "We can't hold the lot! Into the white house, now!", 'Take the windows! Nobody gets through that door!', "They're inside! Kitchen side! Clear them out!", "That's our ride! Go, go, go!", "That's the last of them. Let's go home.", 'Good hits! Keep it going!', "Ha! That's how you do it!", 'AT-fours are upstairs, by the window!', 'This is it. Make every round count.', "Back door! They're at the back door!"]
SAID = {'AT-fours are upstairs, by the window!': 'A T fours are upstairs, by the window!'}
for t in RADIO: save('vo_'+key(t), radio(say(SAID.get(t, t), 'am_michael', 1.12)), .16)
for t in DOANE: save('vo_'+key(t), shout(say(SAID.get(t, t), 'am_fenrir', 1.16, 1.045)), .19)
# short calls, two men a side
for side, vs, lines in (('c', (('am_eric', 1.05), ('am_puck', 1.0)), ['Contact front!', 'Reloading!', 'Grenade! Get down!', 'Man down!', "They're moving up!", 'Keep firing!', 'Changing mags!', 'Watch the left!', 'Get off my beach!', 'Drones! Overhead!', 'I am hit!']), ('t', (('am_onyx', 1.06), ('am_adam', 1.06)), ['Move up, move up!', 'Push that dune!', 'Frag out!', 'Man down!', 'Blow that door!', "Cover me, I'm moving!", 'Go on, get up there!', "They're in the house!", 'Reloading!', 'Fall back to the boats!', 'Clear that room!'])):
    for i, t in enumerate(lines): v, up = vs[i % 2]; save(f'sh_{side}_{key(t)}', shout(say(t, v, 1.12, up), .30), .17)
