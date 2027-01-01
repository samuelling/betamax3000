"""The Sunday, cut together: sunday.py <where the shots are> look|sound|make     (after shoot.mjs october shoot, shoot.mjs sunday shoot)
It begins and ends in October; between them is what was on the tape before. All of June runs backwards.    -> public/a/f/sunday.mp4 (the picture), sunday.mp3 (the sound)"""
import sys, os, subprocess, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vhs as V, mix as M, piano as P; from vhs import FPS, ss
IN, DO = sys.argv[1:3]; OUT = 'public/a/f'; os.makedirs(OUT, exist_ok=True)
# what, where it is, first and last frame of it (backwards if the first is the later one), how it comes in, and how badly the tape runs there
EDIT = [('war', 'october/war', 8, 83, None, .85), ('aisle', 'sunday/aisle', 131, 4, ('under', 20), .14), ('ember', 'sunday/ember', 92, 9, ('jump', 0), .07), ('far', 'sunday/r_walk', 96, 0, ('jump', 0), .07), ('close', 'sunday/r_close', 94, 1, ('jump', 0), .07), ('wave', 'sunday/r_wave', 157, 0, ('jump', 0), .06), ('sand', 'october/sand', 0, 84, ('under', 18), .10)]; HOLD = 20     # the last picture stands still
AT = {}; LEN = 0
for n, d, a, b, c, t in EDIT: LEN -= c[1] if c else 0; AT[n] = LEN; LEN += abs(b-a)+1
END = LEN; LEN += HOLD; sec = lambda n, f=0: (AT[n]+f)/FPS
def frames(step=1):
    last = None
    for f in range(0, LEN, step):
        if f >= END and last is not None and step == 1: y = V.tape(last, 900+(f % 3), .35*max(0, 1-(f-END)/9.), {}); yield f, y; continue
        o = [(n, d, a, b, c, t) for n, d, a, b, c, t in EDIT if AT[n] <= min(f, END-1) < AT[n]+abs(b-a)+1]; P_ = []
        for n, d, a, b, c, t in o: k = min(f, END-1)-AT[n]; im = V.load(f'{IN}/{d}/{a+(k if b > a else -k):04d}.jpg'); im = V.closer(im, *ZOOM[n], k/abs(b-a)) if n in ZOOM else im; last = im; tr = t+(.75*(1-ss(0, 26, k)) if c and c[0] == 'under' else 0); y = V.tape(im, f, tr, LOOK.get(n, {})); P_.append((n, c, k, y))
        y = P_[-1][3]; n, c, k = P_[-1][:3]
        if len(P_) > 1: y = V.under(P_[0][3], y, (k+.5)/c[1], f)
        elif c and c[0] == 'jump': y = V.jump(y, k, f)
        yield f, y
ZOOM = {'far': (.475, .50, 1.0, 1.15), 'wave': (.50, .66, 1.0, 1.10), 'ember': (.5, .55, 1.0, 1.06)}                        # somebody turns the ring on the lens: toward where, from how near to how near
LOOK = {'war': dict(contrast=.34, sat=1.0, warm=.7), 'sand': dict(contrast=.30, sat=.94, warm=.5), 'aisle': dict(sat=1.12), 'ember': dict(sat=1.12, warm=1.2), 'far': dict(contrast=.24, sat=1.02, warm=.5), 'close': dict(contrast=.22, sat=1.0, warm=.4), 'wave': dict(contrast=.26, sat=1.08, warm=.6)}
def sound():
    T = LEN/FPS; june = (sec('aisle')+.45, sec('sand')+.30); r = np.random.default_rng(6); m = M.Track(T+.6)
    # the war, wound back: what was loud comes in before it happens; the deck is working hard
    w = M.Track(4.2); w.put(M.fade(M.speed(M.rev(M.snd('battle_loop')), 1.7), .05, .05), 0, -3); w.put(M.fade(M.rev(M.cut(M.snd('explosion_big_1'), 0, 2.6)), .1, .004), .25, -4); w.put(M.fade(M.rev(M.cut(M.snd('explosion_big_2'), 0, 1.7)), .1, .004), 1.05, -5); w.put(M.fade(M.speed(M.rev(M.cut(M.snd('lcac_loop'), 1, 9)), 1.5), .2, .2), 0, -13)
    for t, k in ((.5, 'shot_mid_1'), (.63, 'shot_mid_1'), (.76, 'shot_mid_3'), (1.9, 'shot_near_2'), (2.02, 'shot_near_2')): w.put(M.rev(M.cut(M.snd(k), 0, .5)), t, -7)
    m.put(M.fade(M.eq(M.cut(w.x, 0, june[0]+.15), 90, 6500), .02, .30), 0, 2); d = M.fade(M.cut(M.free(2843), .5, 5.2), .12, .6); m.put(M.cut(d, 0, june[0]+.5), 0, 3); m.put(M.fade(M.snd('static'), .02, .12), sec('aisle')+.18, -6); m.put(M.fade(M.cut(M.snd('hiss_loop'), 0, .9), .15, .5), sec('aisle')+.05, -16)
    # June, through the little microphone on her camera
    j = M.Track(T); L = june[1]-june[0]; sea = M.rev(M.free(8682)); sea = M.eq(sea, 120, 5200); j.put(M.fade(M.cut(sea, 3, 3+L), .6, .15), june[0], -17); near = M.rev(M.cut(M.free(45722), 1, 31)); j.put(M.fade(M.cut(near, 2, 2+L), .8, .15), june[0], -11)
    g = M.eq(M.free(12851), 650, 7000); e = np.array([(g[i:i+9600]**2).mean() for i in range(0, len(g)-9600, 4800)]); k = [int(q) for q in np.argsort(-e)[:400]]; calls = []
    for q in k:
        if all(abs(q-c) > 45 for c in calls) and 10 < q < len(e)-25: calls.append(q)
        if len(calls) == 6: break
    for c, (t, p, v) in zip(calls, ((3.9, -.6, -9), (7.2, .7, -14), (10.4, .2, -11), (13.6, -.8, -8), (15.4, .5, -15), (19.0, -.3, -16))): x = g[max(0, c*4800-9600):c*4800+62400]; j.put(M.room(M.pan(M.fade(M.rev(x), .25, .25), p), 1.1, .35), t, v-M.rms(x)-22)
    cl = M.eq(M.free(43307), 90, 3400); ce = np.array([(cl[i:i+4800]**2).mean() for i in range(0, len(cl)-4800, 4800)]); ck = [int(q) for q in np.argsort(-ce)[:60]]
    for t, v, q in ((3.3, -30, 2), (4.5, -33, 9), (5.6, -31, 17), (6.9, -34, 25), (8.9, -37, 33)): x = cl[max(0, ck[q]*4800-7200):ck[q]*4800+24000]; j.put(M.level(M.fade(M.rev(x), .12, .2), v), t)              # muslin
    for i in range(9): s = np.arange(int(.5*M.SR))/M.SR; f = r.uniform(3300, 5200); y = sum(np.sin(2*np.pi*f*h*s)*np.exp(-s*q) for h, q in ((1, 16), (1.51, 24), (2.27, 38))); j.put(M.pan(np.stack([y, y], 1)[::-1]*r.uniform(.003, .008), r.uniform(-.7, .7)), june[0]+.6+i*.62+r.uniform(-.2, .2))                                     # two bulbs on a wire
    t0 = sec('wave'); b = M.cut(M.free(45722), 0, 32); be = np.array([(b[i:i+4800]**2).mean() for i in range(0, len(b)-4800, 480)]); top = int(np.argmax(be))*480; W_ = M.fade(M.rev(b[max(0, top-int(.55*M.SR)):top+int(5.2*M.SR)]), .9, .22); crest = len(W_)/M.SR-.55; j.put(W_, t0+1.35-crest, -1.5); W2 = M.fade(M.rev(M.free(7961)[int(1*M.SR):int(7*M.SR)]), .5, .4); j.put(W2, t0-.3, -12)           # the one that writes it
    j.x = M.camcorder(j.x); j.auto([(0, -60), (june[0]-.02, -60), (june[0]+.25, 0), (t0+4.7, 0), (t0+5.3, -2), (june[1]-.15, -2), (june[1]+.05, -60), (T, -60)]); m.put(j.x, 0, 1.5)
    # and October again: wind, something that burns, the sea a long way out
    o = M.Track(T); a = sec('sand')+.25; o.put(M.fade(M.cut(M.snd('wind_loop'), 0, 5.0), .25, .4), a, -13); o.put(M.fade(M.cut(M.snd('fire_loop'), 0, 5.0), .3, .4), a, -27); o.put(M.fade(M.eq(M.cut(M.snd('surf_loop'), 2, 7), None, 1500), .3, .4), a, -24); o.put(M.room(M.eq(M.snd('explosion_big_3'), None, 420), 2.2, .5, 900), a+1.25, -17); o.put(M.snd('crows') if os.path.exists('sounds/crows.mp3') else np.zeros((9, 2)), a+1.9, -22); m.put(o.x, 0, 0); m.put(M.snd('static'), sec('sand')+.15, -9); m.put(M.fade(M.cut(M.snd('hiss_loop'), 0, .8), .1, .5), sec('sand')+.05, -18)
    # a piano that somebody plays on the other side of the tape: every note grows, and stops where it was struck
    hit = [(june[0]+.55, 'Eb2 Bb2 G3', 5.0, -9.5), (sec('ember'), 'Ab2 Eb3 C4 G4', 5.2, -10.5), (sec('far')+.05, 'F2 C3 Ab3 Eb4', 5.4, -9.5), (sec('wave')+.05, 'G2 D3 Bb3 F4', 5.4, -10), (sec('wave', 84), 'Eb2 Bb2 G3 Eb4 Bb4', 7.2, -6.5), (sec('close')+.05, 'Ab2 Eb3 C4 G4', 5.8, -9)]; hit.sort(key=lambda h: h[0])
    for i, (t, n, v, g_) in enumerate(hit): l = min(4.3, (t-(hit[i-1][0] if i else 1.0))*1.25); x = P.chord(n, v, l+.4); x = M.peak(M.room(M.eq(x[:int(l*M.SR)], 70, 5600), 1.8, .5, 4200), 90, -4.5, .8); x = M.fade(M.rev(x[:int(l*M.SR)]), l*.45, .012); m.put(x, t-len(x)/M.SR, g_)
    m.put(M.room(P.chord('C1 C2 G2', 8.5, 5.5), 2.4, .35, 3000), sec('sand')+.62, -7)
    # she sits at the deck
    def say(k, t, a=0, b=None, g=0.): x = M.cut(M.snd(k), a, b); m.put(M.fade(x, .012, .06), t, g)
    say('vo_wait_that_is', VO['wait']); say('vo_june_the_wedding', VO['june']); say('vo_there_is_ray', VO['ray'], 0, 1.32); say('vo_there_is_ray', VO['tape'], 1.45)
    m.put(M.snd('tape_stop'), END/FPS-.03, -5); x = m.x[:int(T*M.SR)]; x = x+np.random.default_rng(2).normal(0, 1, x.shape)*M.db(-66); x[-int(.25*M.SR):] *= np.linspace(1, 0, int(.25*M.SR))[:, None]; return M.master(x, -18.5)
def story():
    """what the game has to know about it (src/cutscene.js): how long it is, what the machine writes over it and when, and who says what"""
    a, b = sec('aisle')+.40, sec('sand')+.34; c0 = 24125.; c1 = c0-4*a; c2 = c1-(b-a); r = lambda v: round(v, 2)
    return dict(len=r(LEN/FPS), state=[[0, '◀◀ REW'], [r(a), '◀ PLAY'], [r(b), '▶ PLAY'], [r(END/FPS), '❚❚ PAUSE']], date=[[0, 'OCT 31 2026', c0, -4], [r(a), 'JUN 21 2026', r(c1), -1], [r(b), 'OCT 31 2026', r(c2), 1], [r(END/FPS), 'OCT 31 2026', r(c2+END/FPS-b), 0]],
        says=[[r(VO['wait']), 'Nell', 'Wait. That is not the war.', 2.9], [r(VO['june']), 'Nell', 'June. The wedding was on the Saturday. This is the Sunday.', 4.0], [r(VO['ray']), 'Nell', 'There is Ray.', 1.8], [r(VO['tape']), 'Nell', 'I needed a tape in October. His was in the camera.', 4.9]])
VO = dict(wait=sec('aisle')+1.15, june=sec('ember')-.35, ray=sec('far')+1.5, tape=sec('wave')+.55)
if __name__ == '__main__':
    print('seconds', {k: round(v/FPS, 2) for k, v in AT.items()}, 'end', round(END/FPS, 2), 'all', round(LEN/FPS, 2), 'says', {k: round(v, 2) for k, v in VO.items()})
    import json; json.dump(story(), open(OUT+'/sunday.json', 'w'), ensure_ascii=False)
    if DO in ('sound', 'make'): s = sound(); print('loud', round(M.loud(s), 1), 'peak', round(20*np.log10(abs(s).max()), 1)); M.save(s, OUT+'/sunday.mp3', 112); cv2.imwrite(IN+'/sunday_wave.png', np.flipud(np.clip((lambda S: (S-S.min())/(S.max()-S.min())*255)(np.log10(np.abs(np.array([np.fft.rfft(s[i:i+2048].mean(1)*np.hanning(2048))[:400] for i in range(0, len(s)-2048, 1024)]))+1e-4)).T, 0, 255)).astype(np.uint8))
    if DO == 'look': L = [cv2.resize(y, (480, 270), interpolation=cv2.INTER_AREA) for f, y in frames(int(os.environ.get('STEP', 12)))]; c = 6; r = -(-len(L)//c); S = np.zeros((270*r, 480*c, 3), np.float32); [S.__setitem__((slice((i//c)*270, (i//c+1)*270), slice((i % c)*480, (i % c+1)*480)), x) for i, x in enumerate(L)]; cv2.imwrite(IN+'/sunday_cut.jpg', (S[..., ::-1]*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86]); print(S.shape)
    if DO == 'make':
        e = V.encoder(OUT+'/sunday_.mp4', int(os.environ.get('CRF', 23)))
        for f, y in frames(): e.stdin.write((y*255+.5).clip(0, 255).astype(np.uint8).tobytes())
        e.stdin.close(); assert e.wait() == 0; os.replace(OUT+'/sunday_.mp4', OUT+'/sunday.mp4'); print(os.path.getsize(OUT+'/sunday.mp4')/1e6, 'MB')
