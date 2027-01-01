"""The Rounds, cut together: rounds.py <where the shots are> look|sound|make     (after shoot.mjs rounds shoot)
Captain Doane at five past one, an hour before anybody came up through the coal chute. This tape runs the right way round, until Nell has seen enough.   -> public/a/f/rounds.mp4, rounds.mp3, rounds.json"""
import sys, os, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vhs as V, mix as M, piano as P; from vhs import FPS, ss
IN, DO = sys.argv[1:3]; OUT = 'public/a/f'; os.makedirs(OUT, exist_ok=True)
# what, first and last frame of it
EDIT = [('wide', 4, 165), ('board', 3, 397), ('front', 4, 157), ('watch', 3, 71), ('yard', 3, 146), ('mayo', 8, 158), ('gym', 8, 151), ('below', 10, 314), ('pair', 6, 252), ('chute', 8, 208)]
AT = {}; RUN = 0
for n, a, b in EDIT: AT[n] = RUN; RUN += b-a+1
HOLD = int(6.95*FPS); REW = int(2.6*FPS); LEN = RUN+HOLD+REW; sec = lambda n, t=0.: AT[n]/FPS+t                  # the last picture stands still, then all of it goes back
ZOOM = {'mayo': (.5, .5, 1.0, 1.05), 'chute': (.5, .42, 1.0, 1.10), 'front': (.45, .5, 1.0, 1.05)}
LOOK = {'wide': dict(contrast=.30, sat=1.06, warm=.9), 'board': dict(contrast=.30, sat=1.06, warm=.9), 'front': dict(contrast=.34, sat=1.05, warm=1.2), 'watch': dict(contrast=.34, sat=1.05, warm=1.2), 'yard': dict(contrast=.30, sat=.92, warm=.4, gain=1.10), 'mayo': dict(contrast=.32, sat=.98, warm=.6, gain=1.08), 'gym': dict(contrast=.34, sat=.88, warm=.5, gain=.98), 'below': dict(contrast=.36, sat=1.06, warm=1.2), 'pair': dict(contrast=.34, sat=1.04, warm=1.1), 'chute': dict(contrast=.34, sat=.78, warm=.2, gain=.94)}
def raw(f):
    """frame f of the whole, before it was tape"""
    f = min(max(f, 0), RUN-1); n, a, b = [(n, a, b) for n, a, b in EDIT if AT[n] <= f][-1]; k = f-AT[n]; im = V.load(f'{IN}/rounds/{n}/{a+k:04d}.jpg'); return n, k, V.closer(im, *ZOOM[n], k/(b-a)) if n in ZOOM else im
def frames(step=1):
    last = None
    for f in range(0, LEN, step):
        if f < RUN:
            n, k, im = raw(f); last = (n, im); y = V.tape(im, f, .07+(.5*max(0, 1-f/16.) if f < 16 else 0), LOOK.get(n, {})); yield f, V.jump(y, k, f) if k < 5 and f > 5 else y
        elif f < RUN+HOLD:                                                        # a picture that is held trembles a little, and has a bar across it
            n, im = last if last else raw(RUN-1)[::2]; q = f-RUN; y = V.tape(im, 700+(f % 2), .30*max(0, 1-q/10.)+.05+(.22*ss(HOLD-20, HOLD, q)), LOOK.get(n, {})); yield f, y
        else: u = (f-RUN-HOLD)/REW; n, k, im = raw(int((RUN-1)*(1-ss(-.12, 1, u)))); yield f, V.tape(im, f, .95, LOOK.get(n, {}))*(1-ss(.90, 1., u))
# who says what: [the recording, when, who, what is written below]. The seconds are those of the film
VO = [('captain_doane_again', .45, 'Nell', 'Captain Doane again. This is eight hours before the dome.'), ('the_tower_goes', 4.45, 'Alden', 'The tower goes to Weeks. Forty people, and up there by nine.'), ('and_if_the', 9.70, 'Alden', 'And if the South is up there before us, somebody takes it down again. With the guns.'), ('with_our_people', 16.25, 'Doane', 'With our people in it.'), ('you_do_not', 18.65, 'Weeks', 'You do not have to write that yourself, Captain.'), ('somebody_writes_it', 21.25, 'Doane', 'Somebody writes it.'),
      ('he_has_asked', sec('front', .40), 'Brooks', 'He has asked me four times if it is four o\'clock yet.'), ('it_is_five', sec('front', 4.38), 'Doane', 'It is five past one.'), ('here_give_it', sec('watch', .12), 'Doane', 'Here. Give it back at four.'), ('yes_sir', sec('yard', -.06), 'Eldredge', 'Yes, sir.'),
      ('come_on_sweetheart', sec('yard', 1.35), 'Mayo', 'Come on, sweetheart. Four more hours.'), ('there_that_is', sec('mayo', .35), 'Mayo', 'There. That is her. Ten minutes.'), ('nobody_even_gets', sec('mayo', 3.75), 'Mayo', 'Nobody even gets up for it any more.'), ('he_did_this', sec('gym', 1.55), 'Nell', 'He did this every night.'),
      ('weeks_has_put', sec('below', 1.05), 'Caleb', 'Weeks has put me down for the tower.'), ('has_he', sec('below', 3.90), 'Doane', 'Has he.'), ('what_have_you', sec('below', 5.90), 'Caleb', 'What have you got?'), ('the_guns', sec('below', 7.85), 'Doane', 'The guns.'), ('that_is_good', sec('below', 10.0), 'Caleb', 'That is good. That is a long way back.'),
      ('i_feel_a', sec('pair', .75), 'Doane', 'I feel a draft in here.'), ('it_is_the', sec('pair', 3.05), 'Caleb', 'It is the stairs. They go to the boiler room. Weeks has been down.'), ('and', sec('pair', 7.10), 'Doane', 'And?'), ('nothing_down_there', sec('pair', 8.30), 'Caleb', 'Nothing down there but a coal chute.'),
      ('nobody_fits_down', sec('chute', .95), 'Doane', 'Nobody fits down a coal chute.'), ('he_never_went', sec('chute', 5.15), 'Nell', 'He never went down those stairs.'), ('nineteen_hours_before', RUN/FPS+.95, 'Nell', 'Nineteen hours before that, nobody had shot anybody. Come and see who did.')]
AKA = {'Alden': 'Col. Alden', 'Weeks': 'Sgt. Weeks', 'Doane': 'Capt. Doane', 'Eldredge': 'Pvt. Eldredge', 'Caleb': 'Caleb Doane'}
LONG = {k: len(M.snd('vo_'+k))/M.SR for k, *_ in VO}
def sound():
    T = LEN/FPS; m = M.Track(T+.5); end = RUN/FPS; r = np.random.default_rng(11); dead = sec('yard', 5.0); loop = lambda k, t: np.concatenate([M.snd(k)]*(int(t/(len(M.snd(k))/M.SR))+2))[:int(t*M.SR)]
    def scene(a, b): return sec(a), sec(b) if b else end
    def bed(k, a, b, g, lo=None, hi=None, fi=.12, fo=.12): g += 6; x = loop(k, b-a); x = M.eq(x, lo, hi) if lo or hi else x; m.put(M.fade(x, fi, fo), a, g)
    def one(k, t, g, p=0., wet=.3, s=1., a=0., b=None, hi=5000): x = M.fade(M.cut(M.snd(k), a, b), .004, .05); m.put(M.room(M.pan(x, p), s, wet, hi), t, g)
    # ---------------------------------------------------------------- the chemistry room, upstairs: tubes that hum, a window that does not shut, the generator down in the yard
    a, b = scene('wide', 'front'); bed('hum_loop', a, b, -27, 90, 4500); bed('wind_loop', a, b, -30, 120, 1400); bed('gen_loop', a, b, -27, None, 420)
    t0 = sec('board', 4.2)-3/FPS; hit = t0
    for i in range(34):                                                                # chalk: two strokes to a letter, and a little longer where the letter is round
        one(f'chalk_{i % 4}', hit, -13+r.uniform(-3, 2), .25, .30, .8); hit += r.uniform(.17, .34)
        if hit > t0+8.5: break
    one('cloth_2', 3.6, -17, -.3, .3, .8); one('step_hard_2', sec('board', 13.4), -22, .2, .4, .8); one('step_hard_4', sec('board', 14.1), -21, .1, .4, .8); one('creak_1', sec('board', 15.1), -24, -.2, .4, .8)
    # ---------------------------------------------------------------- the front hall: a big dark room, two boys, a lantern
    a, b = scene('front', 'yard'); bed('wind_loop', a, b, -33, 150, 1100); bed('gen_loop', a, b, -32, None, 300); bed('hum_loop', a, b, -41, 200, 3000); bed('clock_loop', a+.3, b, -24, 400, None, .3, .1)
    one('radio', sec('front', 2.9), -24, -.5, .5, 1.3, 0, .6); one('cloth_0', sec('front', 5.3), -16, .1, .4, 1.3); one('cloth_3', sec('watch', .10), -11, .1, .3, 1.3); one('cloth_5', sec('watch', .95), -13, .1, .3, 1.3); one('step_metal_3', sec('watch', 1.62), -23, 0, .3, 1.3, 0, .18)
    # ---------------------------------------------------------------- the yard. She coughs, and then every window goes
    a, b = scene('yard', 'mayo'); bed('wind_loop', a, b, -19, 90, 5000); g = M.Track(dead-a+1.2); x = loop('gen_loop', dead-a+.05); g.put(M.fade(x, .1, .02), 0, 0)
    for q in (.9, 2.5, 3.5, 4.1, 4.55): i = int(q*M.SR); w = int(.20*M.SR); g.x[i:i+w] *= (1-.75*np.hanning(w))[:, None]                                       # she misses a beat
    for q, v in ((2.45, -7), (3.45, -5), (4.5, -4)): g.put(M.cut(M.snd('gen_cough'), 0, 1.0), q, v)
    g.put(M.snd('gen_stop')[:int(1.9*M.SR)], dead-a-.05, 0); m.put(M.room(M.eq(M.fade(g.x, .05, .25), 70, 3600), .9, .22, 2600), a, -8); one('crows', sec('yard', 5.9), -60) if os.path.exists('sounds/crows.mp3') else None
    # ---------------------------------------------------------------- beside her: iron that gets cold
    a, b = scene('mayo', 'gym'); bed('wind_loop', a, b, -22, 100, 4200)
    for q in (.9, 1.7, 2.2, 3.4, 4.1, 5.0, 5.3): one(f'step_metal_{int(q*10) % 6}', sec('mayo', q), -31+r.uniform(-3, 3), r.uniform(-.3, .5), .15, .4, 0, .07, 7000)
    one('cloth_1', sec('mayo', 2.9), -16, .3, .15, .4); one('breath_out', sec('mayo', 5.75), -18, .2, .12, .4); one('gen_cough', sec('mayo', 6.25), -21, .2, .2, .5, 0, .35)
    # ---------------------------------------------------------------- the gymnasium, sixty people and one who is awake
    a, b = scene('gym', 'below'); bed('wind_loop', a, b, -33, 120, 1200); z = M.Track(b-a+2)
    for i in range(20): k = ('breath_in', 'breath_out', 'snore_0', 'breath_out', 'snore_1', 'breath_in', 'snore_2')[i % 7]; z.put(M.pan(M.fade(M.snd(k), .1, .15), r.uniform(-.9, .9)), r.uniform(0, b-a-.6), r.uniform(-25, -15)-(6 if 'snore' in k else 0))
    z.put(M.pan(M.snd('cot_creak'), -.5), 3.9, -18)
    for i in range(9): z.put(M.pan(M.snd(f'step_hard_{(i*2) % 6}'), .5-i*.05), .25+i*.74, -19+i*.7)
    m.put(M.fade(M.room(M.eq(z.x, 90, 5200), 2.3, .55, 3800)[:int((b-a+.1)*M.SR)], .1, .15), a, 4)
    # ---------------------------------------------------------------- the top of the stairs. It pulls from below
    a, b = scene('below', 'chute'); x = M.eq(loop('wind_loop', b-a), 170, 620); u = np.linspace(0, 1, len(x))[:, None]; m.put(M.fade(M.room(x*(.5+.9*u), 1.9, .5, 1800), .2, .1), a, -13); d = M.eq(loop('drip_loop', b-a), 300, 3600); m.put(M.fade(M.room(d, 2.1, .7, 3000), .2, .1), a, -19); bed('hum_loop', a, b, -42, 60, 400)
    one('cloth_4', sec('below', 5.3), -19, -.3, .4, 1.6); one('cloth_2', sec('below', 8.9), -19, .3, .4, 1.6); one('breath_out', sec('below', 6.9), -23, .2, .4, 1.6); one('cloth_0', sec('pair', 6.3), -18, .2, .35, 1.5); one('wind_gust', sec('pair', .1), -26, 0, .5, 1.9, 0, 3.2, 1500)
    # ---------------------------------------------------------------- and the chute itself
    a, b = scene('chute', None); bed('wind_loop', a, b, -18, 100, 3000, .12, .02); one('wind_gust', a+.6, -17, .1, .4, 1.6, 0, 5.5, 3000); d = M.eq(loop('drip_loop', b-a), 200, 6000); m.put(M.fade(M.room(M.pan(d, -.4), 1.6, .5, 4200), .1, .02), a, -14)
    for n, *_ in EDIT[1:]: m.put(M.fade(M.cut(M.snd('static'), 0, .16), .004, .06), sec(n)-.03, -25)
    m.x = M.wow(M.eq(m.x, 45, 11000), .0005)
    # the piano, a chord where something has been understood
    for t, n, v, l, g_ in ((.15, 'C2 G2 Eb3', 4.4, 6.0, -11), (sec('board', 8.9), 'Ab1 Eb2 C3', 4.4, 6.5, -12), (sec('watch', .1), 'F2 C3 Ab3', 4.2, 5.5, -12), (sec('gym', .1), 'Ab2 Eb3 C4 G4', 4.8, 7.0, -8.5), (sec('below', 7.6), 'F2 C3 Ab3 Eb4', 4.4, 6.5, -12), (sec('pair', 7.0), 'G2 D3 Bb3', 4.2, 6.0, -13), (sec('chute', 3.4), 'Eb2 Bb2 G3 D4', 4.6, 5.0, -9.5), (end+.25, 'C1 C2 G2 Eb3', 7.0, 6.6, -6.5)): m.put(M.room(M.eq(P.chord(n, v, l), 50, 6500), 2.2, .34, 4200), t, g_)
    # who speaks, and where
    place = lambda t: 'room' if t < sec('front') else 'hall' if t < sec('yard', .5) else 'yard' if t < sec('mayo') else 'near' if t < sec('gym') else 'gym' if t < sec('below') else 'stairs' if t < sec('chute') else 'chute'; side = {'Alden': -.28, 'Weeks': .34, 'Brooks': -.2, 'Eldredge': -.25, 'Caleb': -.22, 'Mayo': .1, 'Doane': .12}
    def even(x, L=-25.):
        """recorded on different days and at different distances: two thirds of the way to the same loudness"""
        y = M.eq(x, 300, 4000); e = np.array([(y[i:i+4800]**2).mean() for i in range(0, max(1, len(y)-4800), 2400)]); return x*M.db((L-10*np.log10(np.percentile(e, 75)+1e-9))*.72)
    for k, t, w, s in VO:
        x = even(M.snd('vo_'+k)); q = place(t)
        if w == 'Nell': m.put(M.fade(x, .01, .06), t, .5); continue
        x = M.pan(M.fade(M.eq(x, 75), .01, .06), side.get(w, 0)); x = {'room': lambda: M.room(x, .65, .17, 4800), 'hall': lambda: M.room(x, 1.35, .24, 4200), 'yard': lambda: M.room(M.eq(x, 140, 4200), .9, .26, 2600)*.78, 'near': lambda: M.room(x, .35, .09, 5200), 'stairs': lambda: M.room(x, 1.5, .24, 3600), 'chute': lambda: M.room(M.eq(x, 110, 2400), 1.9, .5, 2200)*.64}[q](); m.put(x, t, 0)
    # she stops it; and then she has seen enough
    m.put(M.snd('tape_stop'), end-.03, -5); h = M.fade(loop('hiss_loop', HOLD/FPS), .1, .05); m.put(h, end, -27); go = end+HOLD/FPS; m.put(M.snd('tape_go'), go-.12, -3); L = REW/FPS
    w = m.x[:int(end*M.SR)]; q = M.speed(M.rev(w), len(w)/M.SR/(L-.1)/3.2)[:int((L-.05)*M.SR)]; q = M.eq(q, 250, 7000); m.put(M.fade(q*M.db(-17-M.rms(q)), .05, .12), go, 0); m.put(M.fade(M.speed(loop('film_loop', 8), 2.4)[:int((L-.05)*M.SR)], .05, .08), go, -12); m.put(M.fade(M.cut(M.free(2843), .5, .5+L), .08, .10), go, 0) if os.path.isdir(M.FREE) else None; m.put(M.snd('tape_stop'), T-.24, -6)
    x = m.x[:int(T*M.SR)]; x = x+np.random.default_rng(2).normal(0, 1, x.shape)*M.db(-68); x[-int(.12*M.SR):] *= np.linspace(1, 0, int(.12*M.SR))[:, None]; return M.master(x, -18.5)
def story():
    r = lambda v: round(v, 2); a, b = RUN/FPS, (RUN+HOLD)/FPS; c0 = 3600+5*60+8.
    return dict(len=r(LEN/FPS), state=[[0, '▶ PLAY'], [r(a), '❚❚ PAUSE'], [r(b), '◀◀ REW']], date=[[0, 'OCT 27 2026', c0, 1], [r(a), 'OCT 27 2026', r(c0+a), 0], [r(b), 'OCT 27 2026', r(c0+a), -36]], says=[[r(t), AKA.get(w, w), s, r(LONG[k]+.45)] for k, t, w, s in VO])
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
