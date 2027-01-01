"""The Rounds, cut together: rounds.py <where the shots are> look|sound|make     (after shoot.mjs rounds shoot)
Captain Doane at five past one, an hour before anybody came up through the coal chute. This tape runs the right way round, until Nell has seen enough.   -> public/a/f/rounds.mp4, rounds.mp3, rounds.json"""
import sys, os, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vhs as V, mix as M, piano as P; from vhs import FPS, ss
IN, DO = sys.argv[1:3]; OUT = 'public/a/f'; os.makedirs(OUT, exist_ok=True)
# its name, where it was taken, first and last frame of it. One thread, and nothing beside it: he puts his own name next to the guns, he goes past all the cots, and his son tells him what is down those stairs. (Sam, January 1: "more coherent and concise". It had been 92 seconds, with the sentries, a watch and the generator.)
# the two faces are for as long as it takes to see what somebody does not say (clips.py). The last two are one picture, an hour apart
EDIT = [('board', 'board', 190, 357), ('doane', 'r_doane', 20, 65), ('again', 'board', 352, 397), ('gym', 'gym', 8, 151), ('below', 'below', 10, 82), ('pair', 'pair', 6, 142), ('caleb', 'r_caleb', 20, 91), ('chute', 'chute', 134, 209), ('later', 'later', 2, 107)]
AT = {}; RUN = 0
for n, _, a, b in EDIT: AT[n] = RUN; RUN += b-a+1
HOLD = int(.45*FPS); REW = int(5.9*FPS); LEN = RUN+HOLD+REW; sec = lambda n, t=0.: AT[n]/FPS+t                  # it stops, and then all of it goes back while she says where to
ZOOM = {}
LOOK = {'board': dict(contrast=.30, sat=1.06, warm=.9), 'gym': dict(contrast=.32, sat=.90, warm=.5, gain=1.34), 'below': dict(contrast=.36, sat=1.06, warm=1.2), 'pair': dict(contrast=.34, sat=1.04, warm=1.1), 'chute': dict(contrast=.30, sat=.86, warm=.1, gain=1.7), 'later': dict(contrast=.30, sat=.86, warm=.1, gain=1.7), 'r_doane': dict(contrast=.24, sat=.90, warm=1.0, gain=1.12), 'r_caleb': dict(contrast=.26, sat=.80, warm=.2, gain=1.04)}
def cloth(im):
    """their jackets are grey and blue, not green"""
    h, s, v = cv2.split(cv2.cvtColor((im*255).astype(np.uint8), cv2.COLOR_RGB2HSV)); m = cv2.GaussianBlur(((h > 14) & (h < 60) & (s < 150)).astype(np.float32), (0, 0), 7); m[:int(.50*len(m))] *= np.linspace(0, 1, int(.50*len(m)))[:, None]**3; g = (im@np.array([.30, .59, .11], np.float32))[..., None]*np.array([.93, 1.0, 1.10], np.float32); return im+(g-im)*(.72*m)[..., None]
def raw(f):
    """frame f of the whole, before it was tape"""
    f = min(max(f, 0), RUN-1); q, n, a, b = [e for e in EDIT if AT[e[0]] <= f][-1]; k = f-AT[q]; im = V.load(f'{IN}/rounds/{n}/{a+k:04d}.jpg'); im = cloth(im) if n == 'r_doane' else im; return n, k, V.closer(im, *ZOOM[n], k/(b-a)) if n in ZOOM else im
def frames(step=1):
    last = None
    for f in range(0, LEN, step):
        if f < RUN:
            n, k, im = raw(f); last = (n, im); y = V.tape(im, f, .07+(.5*max(0, 1-f/16.) if f < 16 else 0), LOOK.get(n, {})); yield f, V.jump(y, k, f) if k < 5 and f > 5 else y
        elif f < RUN+HOLD:                                                        # a picture that is held trembles a little, and has a bar across it
            n, im = last if last else raw(RUN-1)[::2]; q = f-RUN; y = V.tape(im, 700+(f % 2), .30*max(0, 1-q/10.)+.05+(.22*ss(HOLD-20, HOLD, q)), LOOK.get(n, {})); yield f, y
        else: u = (f-RUN-HOLD)/REW; n, k, im = raw(int((RUN-1)*(1-u))); yield f, V.tape(im, f, .58, LOOK.get(n, {}))*(1-ss(.94, 1., u))
# who says what: [the recording, when, who, what is written below]. The seconds are those of the film
VO = [('captain_doane_was', .35, 'Nell', 'Captain Doane was a chemistry teacher. Tonight he writes his own name next to the guns.'), ('you_do_not', 6.15, 'Weeks', 'You do not have to write that yourself, Captain.'), ('somebody_writes_it', sec('again', -.05), 'Doane', 'Somebody writes it.'), ('then_he_did', sec('gym', .65), 'Nell', 'Then he did his rounds. Every cot. Every night.'), ('he_always_kept', sec('below', .45), 'Nell', 'He always kept his son for last.'),
      ('i_feel_a', sec('pair', .10), 'Doane', 'I feel a draft in here.'), ('its_the_stairs', sec('pair', 2.05), 'Caleb', 'It is the stairs. There is an old coal hatch down there.'), ('thats_been_nailed', sec('caleb', -.05), 'Doane', 'That has been nailed shut since before you were born.'), ('thirteen_men_came', sec('later', -1.80), 'Nell', 'An hour later, thirteen men came in through it.'),
      ('nineteen_hours_before', RUN/FPS+.35, 'Nell', 'Nineteen hours before that, nobody had shot anybody. Come and see who did.')]
AKA = {'Weeks': 'Sgt. Weeks', 'Doane': 'Capt. Doane', 'Caleb': 'Caleb Doane'}
LONG = {k: len(M.snd('vo_'+k))/M.SR for k, *_ in VO}
def sound():
    T = LEN/FPS; m = M.Track(T+.5); end = RUN/FPS; r = np.random.default_rng(11); loop = lambda k, t: np.concatenate([M.snd(k)]*(int(t/(len(M.snd(k))/M.SR))+2))[:int(t*M.SR)]
    def scene(a, b): return sec(a), sec(b) if b else end
    def bed(k, a, b, g, lo=None, hi=None, fi=.12, fo=.12): g += 6; x = loop(k, b-a); x = M.eq(x, lo, hi) if lo or hi else x; m.put(M.fade(x, fi, fo), a, g)
    def one(k, t, g, p=0., wet=.3, s=1., a=0., b=None, hi=5000): x = M.fade(M.cut(M.snd(k), a, b), .004, .05); m.put(M.room(M.pan(x, p), s, wet, hi), t, g)
    # ---------------------------------------------------------------- the chemistry room, upstairs: tubes that hum, a window that does not shut, the generator down in the yard
    a, b = scene('board', 'gym'); bed('hum_loop', a, b, -27, 90, 4500); bed('wind_loop', a, b, -30, 120, 1400); bed('gen_loop', a, b, -27, None, 420); hit = .04
    for i in range(34):                                                                # chalk: two strokes to a letter, and a little longer where the letter is round
        one(f'chalk_{i % 4}', hit, -13+r.uniform(-3, 2), .25, .30, .8); hit += r.uniform(.17, .34)
        if hit > 4.85: break
    one('cloth_2', 5.6, -17, -.3, .3, .8); one('cloth_0', sec('doane', .5), -21, .1, .3, .8); one('breath_out', sec('doane', 1.0), -24, .1, .3, .7); one('creak_1', sec('again', .9), -25, -.2, .4, .8)
    # ---------------------------------------------------------------- the gymnasium, sixty people and one who is awake
    a, b = scene('gym', 'below'); bed('wind_loop', a, b, -33, 120, 1200); z = M.Track(b-a+2)
    for i in range(20): k = ('breath_in', 'breath_out', 'snore_0', 'breath_out', 'snore_1', 'breath_in', 'snore_2')[i % 7]; z.put(M.pan(M.fade(M.snd(k), .1, .15), r.uniform(-.9, .9)), r.uniform(0, b-a-.6), r.uniform(-25, -15)-(6 if 'snore' in k else 0))
    z.put(M.pan(M.snd('cot_creak'), -.5), 3.9, -18)
    for i in range(9): z.put(M.pan(M.snd(f'step_hard_{(i*2) % 6}'), .5-i*.05), .25+i*.74, -19+i*.7)
    m.put(M.fade(M.room(M.eq(z.x, 90, 5200), 2.3, .55, 3800)[:int((b-a+.1)*M.SR)], .1, .15), a, 4)
    # ---------------------------------------------------------------- the top of the stairs. It pulls from below
    a, b = scene('below', 'chute'); x = M.eq(loop('wind_loop', b-a), 170, 620); u = np.linspace(0, 1, len(x))[:, None]; m.put(M.fade(M.room(x*(.5+.9*u), 1.9, .5, 1800), .2, .1), a, -13); d = M.eq(loop('drip_loop', b-a), 300, 3600); m.put(M.fade(M.room(d, 2.1, .7, 3000), .2, .1), a, -19); bed('hum_loop', a, b, -42, 60, 400)
    one('cloth_4', sec('pair', .05), -19, .3, .4, 1.6); one('cloth_2', sec('pair', 2.2), -19, -.3, .4, 1.6); one('breath_out', sec('caleb', .9), -23, -.2, .4, 1.6); one('wind_gust', sec('caleb', .2), -22, 0, .5, 1.9, 0, 3.2, 1500)
    # ---------------------------------------------------------------- and the chute itself
    a, b = scene('chute', None); [one(f'step_hard_{(i*5) % 6}', sec('later', .15)+i*.19+r.uniform(-.05, .05), -25+min(i, 14)*.85+r.uniform(-2, 1.5), r.uniform(-.3, .3), .42, 1.1, hi=3600) for i in range(21)]; [one(f'cloth_{i % 5}', sec('later', .3)+i*.52, -21+i*.9, r.uniform(-.3, .3), .35, 1.1) for i in range(8)]; bed('wind_loop', a, b, -18, 100, 3000, .12, .02); one('wind_gust', a+.6, -17, .1, .4, 1.6, 0, 5.5, 3000); d = M.eq(loop('drip_loop', b-a), 200, 6000); m.put(M.fade(M.room(M.pan(d, -.4), 1.6, .5, 4200), .1, .02), a, -14)
    for n, *_ in EDIT[1:]: m.put(M.fade(M.cut(M.snd('static'), 0, .16), .004, .06), sec(n)-.03, -25)
    m.x = M.wow(M.eq(m.x, 45, 11000), .0005)
    # the piano, a chord where something has been understood
    for t, n, v, l, g_ in ((.12, 'C2 G2 Eb3', 4.4, 6.0, -11), (sec('doane', .15), 'Ab1 Eb2 C3', 4.4, 6.0, -12), (sec('gym', .1), 'Ab2 Eb3 C4 G4', 4.8, 7.0, -9), (sec('below', .3), 'F2 C3 Ab3 Eb4', 4.4, 6.0, -12), (sec('caleb', .0), 'G2 D3 Bb3', 4.2, 6.0, -12), (sec('later', .02), 'Eb1 Eb2 Bb2 Gb3', 5.4, 5.0, -8), (end+.05, 'C1 C2 G2 Eb3', 7.0, 5.4, -7)): m.put(M.room(M.eq(P.chord(n, v, l), 50, 6500), 2.2, .34, 4200), t, g_)
    # who speaks, and where
    place = lambda t: 'room' if t < sec('gym') else 'stairs' if t < sec('chute') else 'chute'; side = {'Weeks': .34, 'Caleb': -.22, 'Doane': .12}
    def even(x, L=-25.):
        """recorded on different days and at different distances: two thirds of the way to the same loudness"""
        y = M.eq(x, 300, 4000); e = np.array([(y[i:i+4800]**2).mean() for i in range(0, max(1, len(y)-4800), 2400)]); return x*M.db((L-10*np.log10(np.percentile(e, 75)+1e-9))*.72)
    for k, t, w, s in VO:
        x = even(M.snd('vo_'+k)); q = place(t)
        if w == 'Nell': m.put(M.fade(x, .01, .06), t, .5); continue
        x = M.pan(M.fade(M.eq(x, 75), .01, .06), side.get(w, 0)); x = {'room': lambda: M.room(x, .65, .17, 4800), 'stairs': lambda: M.room(x, 1.5, .24, 3600), 'chute': lambda: M.room(M.eq(x, 110, 2400), 1.9, .5, 2200)*.64}[q](); m.put(x, t, 0)
    # she stops it; and then she has seen enough
    m.put(M.snd('tape_stop'), end-.03, -5); h = M.fade(loop('hiss_loop', HOLD/FPS), .1, .05); m.put(h, end, -27); go = end+HOLD/FPS; m.put(M.snd('tape_go'), go-.12, -3); L = REW/FPS
    w = m.x[:int(end*M.SR)]; q = M.speed(M.rev(w), len(w)/M.SR/(L-.1)/3.2)[:int((L-.05)*M.SR)]; q = M.eq(q, 250, 7000); m.put(M.fade(q*M.db(-31-M.rms(q)), .05, .12), go, 0); m.put(M.fade(M.speed(loop('film_loop', 8), 2.4)[:int((L-.05)*M.SR)], .05, .08), go, -23); m.put(M.fade(M.cut(M.free(2843), .5, .5+L), .08, .10), go, -9) if os.path.isdir(M.FREE) else None; m.put(M.snd('tape_stop'), T-.24, -6)
    x = m.x[:int(T*M.SR)]; x = x+np.random.default_rng(2).normal(0, 1, x.shape)*M.db(-68); x[-int(.12*M.SR):] *= np.linspace(1, 0, int(.12*M.SR))[:, None]; return M.master(x, -18.5)
def story():
    r = lambda v: round(v, 2); a, b = RUN/FPS, (RUN+HOLD)/FPS; c0 = 3600+5*60+8.; q = sec('later'); c1 = 2*3600+9*60-q
    return dict(len=r(LEN/FPS), state=[[0, '▶ PLAY'], [r(a), '❚❚ PAUSE'], [r(b), '◀◀ REW']], date=[[0, 'OCT 27 2026', c0, 1], [r(q), 'OCT 27 2026', r(c1+q), 1], [r(a), 'OCT 27 2026', r(c1+a), 0], [r(b), 'OCT 27 2026', r(c1+a), r(-(c1+a-c0)/(LEN/FPS-b))]], says=[[r(t), AKA.get(w, w), s, r(LONG[k]+.45)] for k, t, w, s in VO])
if __name__ == '__main__':
    print('seconds', {k: round(v/FPS, 2) for k, v in AT.items()}, 'stands', round(RUN/FPS, 2), 'back', round((RUN+HOLD)/FPS, 2), 'all', round(LEN/FPS, 2))
    e = [(k, round(t, 2), round(t+LONG[k], 2)) for k, t, *_ in VO]; [print('  over one another:', p, q) for p, q in zip(e, e[1:]) if p[2] > q[1]+.05]
    import json; json.dump(story(), open(OUT+'/rounds.json', 'w'), ensure_ascii=False)
    if DO in ('sound', 'make'): s = sound(); print('loud', round(M.loud(s), 1), 'peak', round(20*np.log10(abs(s).max()), 1)); M.save(s, OUT+'/rounds.mp3', 112); cv2.imwrite(IN+'/rounds_wave.png', np.flipud(np.clip((lambda S: (S-S.min())/(S.max()-S.min())*255)(np.log10(np.abs(np.array([np.fft.rfft(s[i:i+2048].mean(1)*np.hanning(2048))[:400] for i in range(0, len(s)-2048, 2048)]))+1e-4)).T, 0, 255)).astype(np.uint8))
    if DO == 'look': L = [cv2.resize(y, (480, 270), interpolation=cv2.INTER_AREA) for f, y in frames(int(os.environ.get('STEP', 48)))]; c = 6; r = -(-len(L)//c); S = np.zeros((270*r, 480*c, 3), np.float32); [S.__setitem__((slice((i//c)*270, (i//c+1)*270), slice((i % c)*480, (i % c+1)*480)), x) for i, x in enumerate(L)]; cv2.imwrite(IN+'/rounds_cut.jpg', (S[..., ::-1]*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86]); print(S.shape)
    if DO == 'make':
        e = V.encoder(OUT+'/rounds_.mp4', int(os.environ.get('CRF', 25)))
        for f, y in frames(): e.stdin.write((y*255+.5).clip(0, 255).astype(np.uint8).tobytes())
        e.stdin.close(); assert e.wait() == 0; os.replace(OUT+'/rounds_.mp4', OUT+'/rounds.mp4'); print(os.path.getsize(OUT+'/rounds.mp4')/1e6, 'MB')
