"""The small sounds of a house and its garden, cut out of free recordings (Freesound, all CC0) like everything in reels.py: bread and butter, glass and lids, a kettle coming to the boil, a cup,
a trowel, a post-hole digger, nails, the insects of an evening in the hill country. And the places one is in for minutes: woods, rain, water along a hull, the hold of a transport, each ear with a minute of its own.
Everything here keeps the loudness the game was tuned to (LEVEL: LUFS over the loudest twentieth of a second, for what goes on and on over four tenths).
  python3 tools/house.py <folder> [name …]    the folder is that of reels.py (python3 tools/reels.py fetch <folder>)"""
import sys, numpy as np; import reels as Q
from reels import SR, c, put, at, fall, two, edge, looped, at_loop, ring_loop, mix, cut, thud, tilt, save, ir, wash
LEVEL = dict(bag=-20.0, tick_s=-22.8, bread_down=-18.0, bread_up=-19.8, bread_shut=-18.0, lid_twist=-20.6, lid_off=-16.3, lid_down=-18.3, knife_up=-19.9, knife_down=-20.3, knife_board=-19.7, dip_pb=-17.2, dip_jelly=-15.6, spread=-19.5, cut=-23.0, bite=-16.7, chew=-18.9, sip=-14.7,
             cup_up=-21.9, cup_down=-17.5, knob=-23.6, scoop=-22.6, grounds=-22.6, kettle_loop=-16.5, whistle_loop=-12.5, pour_loop=-18.0, drip_loop=-25.0, pot=-18.7, leaf=-18.5, dig=-18.6, pat=-15.7, soil=-17.3, rock_drop=-15.3, rock_hit=-12.1, digger=-15.7, digger_out=-16.7, tamp=-14.8,
             post_in=-14.2, hammer=-15.2, spike_bent=-16.7, spike_out=-22.6, stone_rub=-15.7, stone=-15.8, page=-15.7, twig=-16.7, valve=-16.0, crawl=-14.6, cicada_loop=-19.3, windmill_loop=-21.8, shower_loop=-19.7, wheat_loop=-16.0, film_loop=-20.4, bulb_pop=-17.8, glass_big=-10.1, shelf_fall=-12.6,
             school_bell=-10.4, water_burst=-12.7, tube_out=-24.1, woods_loop=-18.4, rain_loop=-15.9, bow_loop=-17.0, quay_loop=-18.2, phone_ring=-11.8, static=-19.3, bus_horn=-10.4, putt_loop=-14.9, nuke=-12.0, bulb_turn=-23.9, bulb_out=-29.5, whoosh=-13.2, prone_dn=-14.4, stick=-26.7, det=-22.1, chute=-16.8, arm_click=-20.5, dock=-11.6, hold_loop=-16.1, well_loop=-20.1, front_loop=-15.9, tower_loop=-13.4)
def room(x, wet=-20, L=.28, seed=3): h = ir(int(L * SR), (.22, .20, .15, .08), seed, [(.004, -4, .5), (.009, -7, .3), (.015, -9, .6)], .004); n = len(x) + int(L * SR * .6); p = np.zeros(n); p[:len(x)] = x; y = wash(np.stack([p, p], 1), h)[:n].mean(1); return p + y / (np.abs(y).max() + 1e-9) * Q.undb(wet)     # a kitchen: wood, plaster, one window
def ears(f, L, *pos, low=150): return lambda: two(*[f(L, *p) for p in pos], low)                                                                                                            # the same place twice, at two different minutes
# ------------------------------------------------------------------ bread, jars, a knife
def bag(i): a, b = ((6.60, 7.04), (9.95, 10.84), (10.94, 11.62))[i]; return c(10292, a, b, hp=260, gate=12, i=.01, o=.12)
def tick_s(): return room(put(.20, (c(5546, .15, .30, 1.25, hp=160, o=.06), 0, 0), (c(1878, .02, .14, 1.1, hp=900, o=.06), .002, -9)), -24)
def bread_down(): return room(c(15149, 7.955, 8.16, .9, hp=70, lp=3000, gate=10, o=.08), -26)
def bread_up(): return c(15149, 9.80, 9.945, .8, hp=240, lp=5200, gate=12, i=.02, o=.1)
def bread_shut(): return room(put(.26, (c(15149, 7.955, 8.14, .78, hp=60, lp=2200, gate=10, o=.08), 0, 0), (c(8151, 1.04, 1.20, .9, lp=1800, gate=10, o=.08), .006, -6)), -26)
def lid_twist(): return room(c(20078, 19.00, 19.34, hp=220, gate=12, i=.02, o=.08), -26)
def lid_off(): return room(c(20078, 22.03, 22.42, hp=180, gate=12, o=.16), -22)
def lid_down(): return room(put(.40, (c(16755, 21.49, 21.80, hp=120, gate=12, o=.12), 0, 0), (c(5546, .44, .62, 1.3, hp=200, o=.1), .004, -12)), -22)
def knife_up(): return room(c(10329, .10, .44, 1.0, hp=420, o=.2), -24)
def knife_down(): return room(put(.44, (c(1878, .02, .40, hp=260, o=.2), 0, 0), (c(5546, .15, .28, hp=120, o=.06), .002, -8)), -22)
def knife_board(): return room(put(.30, (c(4771, 4.805, 4.99, hp=110, gate=10, o=.1), 0, 0), (c(1878, .02, .16, .92, hp=1400, o=.08), .003, -14)), -22)
def dip_pb(): return put(.72, (c(3031, .05, .34, .72, hp=110, lp=2800, i=.02, o=.1), 0, 0), (c(2831, .11, .50, .8, hp=110, lp=3000, i=.03, o=.14), .18, -3), (c(1878, .02, .2, .9, hp=1800, o=.1), .50, -18))
def dip_jelly(): return put(.72, (c(6236, .03, .42, .9, hp=150, lp=7000, i=.02, o=.1), 0, 0), (c(742, .05, .42, .95, hp=150, lp=7000, i=.03, o=.12), .20, -4), (c(1878, .02, .2, .9, hp=1800, o=.1), .50, -18))
def spread(i): a = (11.20, 12.66, 13.58)[i]; return c(15149, a, a + .27, .86, hp=170, lp=4200, gate=12, i=.03, o=.08)
def cut_(i): a = (5.10, 5.62)[i]; return c(21827, a, a + .36, 1.06, hp=200, gate=12, i=.02, o=.08)
def bite(i): return put(.36, (c(14842, .355, .64, (1., .93, 1.08)[i], hp=120, lp=5200, gate=12, i=.004, o=.08), 0, 0), (c(3543, 1.98, 2.20, (1., 1.1, .92)[i], hp=120, lp=3800, gate=10, o=.08), .05, -8))
def chew(i): a = ((1.38, 3.86), (4.70, 1.10))[i]; x = c(3543, a[1], a[1] + .30, .96, hp=110, lp=2600, gate=12, i=.04, o=.1); return put(.95, (c(14842, 1.50, 1.74, .95, hp=110, lp=2600, gate=12, i=.03, o=.1), .04, -2), (x, .34, 0), (c(3543, 5.49, 5.70, 1., hp=110, lp=2400, gate=12, i=.03, o=.08), .68, -2))
def sip(): return put(1.45, (c(9248, .52, 1.06, hp=160, lp=7000, gate=10, i=.03, o=.12), 0, 0), (c(43306, 2.14, 2.42, hp=130, gate=14, o=.1), .64, -8), (c(43306, 3.0, 3.42, hp=300, gate=14, i=.05, o=.2), .98, -15))
# ------------------------------------------------------------------ coffee
def cup_up(): return room(c(893, 3.315, 3.62, hp=200, lp=7000, gate=12, o=.16), -24)
def cup_down(): return room(put(.42, (c(527, 15.275, 15.58, hp=80, gate=12, o=.14), 0, 0), (c(893, .695, .93, .92, hp=500, gate=12, o=.14), .004, -11)), -22)
def knob(): return room(put(.34, (c(9084, 1.02, 1.22, hp=140, gate=12, o=.08), 0, 0), (c(9084, 3.835, 4.04, 1.1, hp=200, gate=12, o=.08), .14, -5)), -24)
def scoop(): return put(.50, (c(6346, 14.90, 15.34, .92, hp=300, lp=7500, gate=8, i=.05, o=.16), 0, 0), (c(1878, .02, .2, .8, hp=700, o=.1), .03, -13))
def grounds(): return c(6346, 24.22, 24.62, .84, hp=420, lp=5200, i=.03, o=.2)
def kettle_loop(): return ring_loop(3726, 13.6, 6.2, 1.1, hp=120)
def whistle_loop(): return ring_loop(47539, 20., 5.2, 1., hp=500)
def pour_loop(): return ring_loop(3697, .72, 2.8, .5, hp=130)
def drip_loop(): return ring_loop(1796, 29.0, 9., .5, hp=170, gate=8)
# ------------------------------------------------------------------ the garden
def pot(): return put(.42, (c(34213, 4.735, 5.06, hp=130, o=.14), 0, 0), (c(34213, 3.69, 3.9, .9, hp=160, o=.1), .05, -7))
def leaf(): return c(1395, .12, .48, hp=420, gate=10, i=.02, o=.14)
def dig(i): a = (2.50, 6.97, 27.50)[i]; return put(.50, (c(18509, a, a + .47, 1.16, hp=140, gate=12, i=.006, o=.14), 0, 0), (c(22830, .03, .2, 1.5, lp=900, o=.1), .0, -9))
def pat(i): return put(.42, (c(22830, .035, .34, (1.25, 1.12)[i], lp=2600, o=.16), 0, 0), (c(25535, (34.26, 18.33)[i], (34.52, 18.52)[i], lp=3600, hp=200, gate=12, i=.004, o=.14), .004, -9))
def soil(): return c(18509, 22.62, 23.34, .96, hp=110, gate=12, i=.02, o=.3)
def rock_drop(): return put(.66, (c(22830, .035, .46, .92, o=.2), 0, 0), (c(26018, .036, .34, .8, hp=70, o=.12), .002, -7), (c(41841, 5.02, 5.5, .84, hp=110, o=.2), .09, -11))
def rock_hit(): return put(1.1, (c(31475, .0, 1.1, .86, hp=170, o=.6), 0, 0), (c(26018, .036, .34, .7, hp=60, o=.12), .0, -1))
def digger(i): a = (3.305, 5.705)[i]; return put(.80, (c(39715, a, a + .66, .94, hp=60, gate=12, o=.3), 0, 0), (thud(.3, 92, 46, .02, .09), 0, -5), (c(18509, (8.82, 19.84)[i], (9.3, 20.3)[i], 1.05, hp=300, gate=12, i=.01, o=.2), .01, -13))
def digger_out(): return c(16531, 18.34, 18.90, .95, hp=150, gate=12, i=.03, o=.2)
def tamp(i): a = (11.865, 9.375, 7.605)[i]; return put(.50, (c(22830, .035, .44, (.72, .78, .68)[i], o=.2), 0, 0), (c(39715, a, a + .3, .8, hp=70, gate=12, o=.2), 0, -6), (thud(.3, 78, 42, .02, .10), 0, -4))
def post_in(): return put(.80, (c(22830, .035, .46, .58, o=.24), 0, 0), (c(38107, 3.455, 3.72, .62, hp=60, o=.16), .0, -4), (thud(.45, 84, 40, .03, .15), 0, -3), (c(18509, 15.12, 15.5, .9, hp=200, gate=12, o=.2), .03, -14))
def hammer(i): a = (2.815, 5.185, 9.595)[i]; return put(.62, (c(45390, a, a + .58, .97, hp=110, gate=10, o=.3), 0, 0), (c(38107, (15.605, 18.775, 21.375)[i], (15.8, 18.97, 21.57)[i], .8, hp=70, lp=1800, o=.1), .0, -7))
def spike_bent(): return put(.66, (c(11726, 3.875, 4.29, hp=300, gate=10, o=.2), 0, 0), (c(38107, 3.975, 4.16, .9, lp=1500, o=.1), .004, -9))
def spike_out(): return put(.72, (c(5926, .28, .71, .9, hp=420, gate=6, i=.04, o=.12), .05, 0), (c(12477, .30, .80, 1.1, hp=500, gate=6, i=.05, o=.14), .14, -6))
def stone_rub(i): a = ((14.35, 14.78), (14.88, 15.26))[i]; return put(.48, (c(12360, *a, .80, hp=90, o=.14), 0, 0), (c(271, .06, .44, .9, hp=90, gate=8, i=.02, o=.16), .0, -9))
def stone(i): a = (1.885, 10.025, 14.885, 8.335)[i]; return put(.60, (c(34046, a, a + .30, (.62, .68, .58, .64)[i], hp=70, o=.14), 0, 0), (thud(.22, 124, 58, .012, .05), 0, -7), (c(271, .05, .30, .8, hp=80, gate=8, i=.02, o=.12), .03, -19))                          # fieldstone on fieldstone
def page(i): return (c(415, .26, 1.06, hp=140, gate=10, i=.02, o=.16), c(3414, 29.74, 30.42, hp=140, gate=10, i=.02, o=.16))[i]
# ------------------------------------------------------------------ out there
def twig(i): x = ((16551, 4.195, 4.60), (20652, .262, .47), (4676, .0, .20))[i]; return put(.55, (c(*x, hp=90, gate=8, o=.16), 0, 0), (c(3766, .14, .50, hp=300, gate=8, i=.01, o=.16), .01, -13))
def valve(i): a = (3.98, 5.21)[i]; return c(10035, a, a + .86, .72, hp=170, i=.02, o=.16)
def crawl(i):
    """a man and what he carries, over grass and earth on his elbows"""
    a = ((29.53, .90), (28.94, 1.52), (27.22, 2.44))[i]; return put(.66, (c(16218, a[0], a[0] + .46, .88, hp=80, gate=10, i=.03, o=.2), .02, 0), (c(15201, a[1], a[1] + .42, hp=90, lp=3600, gate=10, i=.04, o=.16), .0, -2), (c(10575, .5 + .4 * i, .96 + .4 * i, hp=300, gate=10, i=.04, o=.16), .08, -9))
def cicadas(L, a): return ring_loop(3883, a, L, 3., hp=300)
def windmill_loop(): return ring_loop(23690, .06, 7.0, 1.4, hp=90, gate=8)
def shower(L, a): return ring_loop(6501, a, L, 1.2, hp=150)
def grain_(L, a): return tilt(ring_loop(6346, a, L, .8, speed=.62, hp=110), 2, -3, 1600)
def film_loop(): return ring_loop(11893, 24., 7., 1.2, hp=130)
def bulb_pop(i): return put(1.3, (c(16148, 1.435, 2.25, (1., 1.08)[i], hp=180, o=.3), 0, 0), (c(83, .0, .3, (1.1, 1.0)[i], hp=700, o=.2), .002, -7))
def glass_big(): return put(3.6, (c(358, .262, 2.2, .88, hp=70, o=.6), 0, 0), (c(3055, .012, 1.6, .9, hp=120, o=.6), .03, -2), (c(174, .0, 1.7, .9, hp=90, o=.6), .10, -4), (c(3055, .40, 1.7, 1.05, hp=400, o=.6), .62, -9), (c(83, .0, .8, .9, hp=500, o=.4), 1.05, -12), (c(3055, .42, 1.5, 1.2, hp=900, o=.6), 1.7, -18))
def shelf_fall(i):
    """a steel shelf lets go, and a yard of books after it"""
    r = np.random.default_rng(40 + i); B = [(11577, .535, 1.15), (18008, .585, 1.3), (27341, .795, 1.25)]; L = [(thud(.5, 80, 36, .03, .16), .02, 0), (c(13726, .5, 2.4, .8, hp=90, i=.05, o=.8), .0, -12), (c(795, 0, 1.2, .9, hp=80, o=.8), .05, -7)]; t = .12
    for k in range(13):
        if t > 2.9: break
        b = B[r.integers(3)]; L.append((c(*b, r.uniform(.84, 1.12), hp=60, o=.3), t, -1 - 9 * r.random() - k * .5)); t += r.exponential(.10) + .03 + .004 * k * k
    return put(3.1, *L)
def school_bell(): return c(14760, 5.48, 9.26, hp=260, i=.01, o=.5)
def water_burst(): return put(3.5, (fall(c(7174, 22.20, 24.3, .55, hp=45, i=.02, o=1.4), (0, 0), (1.4, -3), (3.4, -20)), 0, 0), (fall(c(49515, 104.2, 107.6, hp=50, i=.05, o=1.5), (0, 0), (1.5, -5), (3.3, -22)), .04, -5), (thud(.6, 70, 34, .04, .2), 0, -3))
def tube_out(): return put(1.5, (c(13783, .525, .80, hp=300, o=.1), 0, 0), (c(13783, 1.115, 1.5, hp=300, o=.2), .34, -4), (fall(c(4603, 1.22, 2.3, 1.02, hp=90, i=.02, o=.5), (0, -8), (1., -26)), .30, -10))
# ------------------------------------------------------------------ and the last ones that had been worked out instead of recorded
def phone_ring(): return put(3.9, (c(1922, .842, 4.60, hp=240, gate=8, o=.6), 0, 0))   # a wall telephone with two bells in it
def bulb_turn(i): a, b = ((13.99, 14.21), (15.26, 15.50), (19.00, 19.22))[i]; return c(44936, a, b, hp=300, gate=10, i=.01, o=.08)
def bulb_out(): return put(1.0, (c(44936, 24.25, 24.47, hp=300, gate=10, i=.01, o=.06), 0, 0), (c(44936, 24.86, 24.98, hp=300, gate=10, i=.008, o=.05), .25, -2), (c(16148, .02, .22, 1.2, hp=900, gate=10, i=.02, o=.12), .46, -16))
def whoosh():                                                   # a cello bow and a length of hose, drawn through the air, turned round: it comes up, and stops where it gets to
    a = put(1.15, (c(3173, .50, 1.20, .68, hp=50, i=.04, o=.4), .20, 0), (c(4577, .0, .34, .30, hp=150, i=.02, o=.6), .20, -1), (c(4577, .0, .30, .52, hp=260, i=.02, o=.3), .24, -5)); k = int(.20 * SR); a = a[k:][::-1]; a = np.concatenate([np.zeros(k), a]) * np.linspace(0, 1, len(a) + k) ** .6; n = int(.05 * SR); q = int(np.argmax(np.abs(a))) + n; a = np.concatenate([np.zeros(max(0, int(.95 * SR) - q)), a[:q]])[-int(.95 * SR):]; a[-n:] *= np.linspace(1, 0, n); t = np.linspace(0, 1, len(a)); p = np.clip((t - .30) / .60, 0, 1); return np.stack([a * np.cos(p * np.pi / 2 * .8 + .08), a * np.sin(p * np.pi / 2 * .8 + .22)], 1)
def static():                                                   # snow on a screen is nothing but noise, in step with the mains: that one needs no microphone
    r = np.random.default_rng(11); t = np.arange(int(.62 * SR)) / SR; f = lambda: cut(cut(r.standard_normal(len(t)), 'highpass', 420), 'lowpass', 10500) * (.7 + .3 * np.sign(np.sin(2 * np.pi * 60 * t))) * np.clip((.62 - t) / .18, 0, 1); a, b, m = f(), f(), f(); return np.stack([a + m, b + m], 1)
def prone_dn(): return put(.75, (c(7000, .735, 1.20, .92, hp=40, o=.2), 0, 0), (c(37726, 46.74, 47.1, 1.15, hp=300, gate=10, i=.01, o=.2), .03, -12), (c(23632, 1.0, 1.25, 1.1, hp=700, gate=10, i=.01, o=.12), .07, -20), (thud(.3, 92, 46, .02, .07), .0, -6))
def stick(): return put(.60, (c(44936, 1.408, 1.50, 1.3, hp=900, gate=10, o=.05), 0, 0), (c(5546, .15, .24, 1.6, hp=1200, gate=8, o=.05), .012, -4), (c(5924, 15.18, 15.25, 1.3, hp=900, gate=10, o=.05), .17, -12))
def det(): return c(36121, .7945, .86, 1.0, hp=400, gate=8, i=.0004, o=.03)
def chute():                                                    # thirty square metres of cloth, all at once
    f = lambda a, b, s, n=37726: np.tanh(c(n, a, b, s, hp=70, gate=8, i=.03, o=.4) * 5) * .8; w = lambda a: f(a, a + 1.3, .7, 31143); l = put(1.6, (thud(.5, 96, 38, .03, .16), .06, -3), (f(31.16, 32.30, .8), .0, 0), (f(62.74, 63.36, .7), .25, -3), (fall(w(.3), (0, 0), (1.5, -14)), .12, -3)); r = put(1.6, (thud(.5, 96, 38, .03, .16), .06, -3), (f(62.74, 63.36, .72), .0, 0), (f(31.16, 32.30, .86), .14, -1), (fall(w(1.2), (0, 0), (1.5, -14)), .16, -3)); g = np.interp(np.arange(len(l)) / SR, [0, .10, .22, .5, 1.5], [.25, 1, .9, .5, .10]); return np.stack([l * g, r * g], 1)
def arm_click(): return put(.42, (c(28607, .196, .30, 1.15, hp=260, o=.05), 0, -3), (c(28607, 1.612, 1.76, 1.05, hp=220, o=.08), .115, 0), (c(23632, 1.0, 1.1, 1.2, hp=900, gate=10, o=.06), .05, -18))
def dock(i): a, s, d, e = ((.055, .86, 6.9, .50), (3.085, .80, 0, .20), (.055, .72, 0, .20), (3.085, .94, 6.9, 1.9))[i]; return put(2.05, (fall(c(9390, a, a + 1.6, s, hp=38, o=.9), (0, 0), (.5, -3), (1.9, -18)), 0, 0), (fall(c(1044 if d == 0 else 6917, e, e + 1.1, .62, hp=90, gate=8, i=.03, o=.6), (0, -4), (1.4, -16)), .10, -9), (thud(.7, 84, 32, .03, .26), 0, 1))
def nuke():
    """the town goes: the blow, a sky that tears from one end to the other, a factory coming down, and the wind that runs back in"""
    L = 16.; f = lambda x, d=1.6: np.tanh(x * d); o = []
    for e in (0, 1):
        p = [(f(c(27402, 0, 2.6, (.34, .31)[e], hp=22, o=1.5), 2.), .0, 0), (fall(f(c(25250, 3.05, 12.6, (.72, .66)[e], hp=40, i=.004, o=3.), 2.2), (0, 0), (4, -5), (12, -20)), .02, -2), (fall(f(c(25912, 10.02, 12.6, (.42, .38)[e], hp=30, i=.01, o=2.), 1.8), (0, 0), (5, -12)), .10 + .07 * e, -3),
             (fall(f(c((5431, 7955)[e], (4.15, 1.10)[e], (20.4, 13.2)[e], .84, hp=36, i=.02, o=4.), 2.4), (0, -3), (3, 0), (9, -5), (16, -18)), .5 + .2 * e, -5), (fall(c(3496, 2.0, 9.5, (.50, .46)[e], hp=60, lp=2400, i=1.6, o=5.), (0, -6), (3.5, 0), (9, -9), (15, -26)), .8, -7), (thud(6., 52, 23, .5, 3.2), 0, 0), (thud(1.4, 95, 30, .07, .5), 0, 1)]
        o.append(put(L, *p))
    z = np.stack(o, 1); z = np.tanh(z * .75); z[-int(2.5 * SR):] *= np.linspace(1, 0, int(2.5 * SR))[:, None] ** 1.5; return z
def bus_horn():                                                 # two notes, of a bigger car than the one they were recorded on, twice: once short
    h = lambda a, b, s: put(b - a + .1, (c(12208, a, b, s, hp=150, gate=6, i=.006, o=.05), 0, 0), (c(12208, a, b, s * 1.26, hp=180, gate=6, i=.006, o=.05), 0, -3)); return np.tanh(put(1.02, (h(.02, .22, .70), 0, 0), (h(1.47, 1.90, .70), .30, 0)) * 1.4)
def putt_loop(): return tilt(mix(ring_loop(10704, 3., 9., 1., speed=.82, hp=42), (ring_loop(30665, 2., 9., 1., hp=60), -6)), 2, 0, 220)
def props(L):                                                   # four propellers, each a hair faster than the next: what the walls of a transport hum with
    t = np.arange(int(L * SR)) / SR; z = np.zeros((len(t), 2)); r = np.random.default_rng(4)
    for p in range(4):
        for h in range(1, 9): f = round((68 + .125 * p) * h * L) / L; w = np.sin(2 * np.pi * f * t + r.random() * 6.3) * (1 + .18 * np.sin(2 * np.pi * round(L * (.5 + p * .25)) / L * t + p)) * h ** -1.25; z[:, 0] += w * (1 - p * .16); z[:, 1] += w * (.52 + p * .16)
    return z / np.abs(z).max()
def hold_loop(): L = 12.; a = two(ring_loop(13284, 3., L, 2., hp=45), ring_loop(13284, 52., L, 2., hp=45), 130); b = two(ring_loop(27008, 1., L, 2., hp=300), ring_loop(27008, 14., L, 2., hp=300), 150); return props(L) * .55 + a * .62 + b * .05
def well_loop(): L = 13.; a = two(ring_loop(3048, 5., L, 2., hp=35), ring_loop(3048, 40., L, 2., hp=35), 120); b = two(ring_loop(12327, 10., L, 2., hp=60), ring_loop(12327, 70., L, 2., hp=60), 130); return a * .8 + b * .7
def front_loop(): L = 16.; a = two(ring_loop(8866, 44., L, 3., hp=35), ring_loop(8866, 27., L, 3., hp=35), 110); b = two(ring_loop(13379, 15., L, 3., speed=.8, hp=35), ring_loop(13379, 0., L, 3., speed=.8, hp=35), 110); z = a * .8 + b * .6; z = z / np.sqrt((z ** 2).mean()); return np.tanh(z * .8)                     # a real one would be just as uneven, but not so quiet in between
def tower_loop(): L = 12.; a = two(ring_loop(13088, 9., L, 2., speed=.8, hp=45), ring_loop(13088, 15., L, 2., speed=.8, hp=45), 140); b = two(ring_loop(40829, 20.9, 4., .6, speed=.5, hp=60), ring_loop(40829, 28.6, 4., .6, speed=.5, hp=60), 140); k = int(np.ceil(len(a) / len(b))); return a * .85 + np.tile(b, (k, 1))[:len(a)] * .34
# ------------------------------------------------------------------ where one is for minutes: a minute for each ear
def woods(L, a, b, d): return mix(ring_loop(29918, a, L, 2.5, hp=90), (ring_loop(27008, b, L, 2., hp=160), -4), (ring_loop(48821, d, L, 2., hp=300), -7))                    # wind in a pine, in leaves, in a wood further off
def rain(L, a, b): return mix(ring_loop(10564, a, L, 2., hp=110), (ring_loop(19417, b, L, 1.6, hp=140), -3))                                                                   # on steel, and in the open behind it
def bow(L, a): return tilt(ring_loop(7869, a, L, 2., speed=.86, hp=55), 3, 0, 260)
def quay(L, a, b): return mix(ring_loop(10944, a, L, 2., hp=90), (ring_loop(15050, b, L, 2., hp=90), -3))                                                                         # small waves, and the same against stone
LOOPS = {'cicada_loop': ears(cicadas, 16., (100.,), (62.,)), 'shower_loop': ears(shower, 7., (1.,), (12.,)), 'wheat_loop': ears(grain_, 6., (29.9,), (32.4,)), 'woods_loop': ears(woods, 18., (3., 1., .4), (46., 9., 4.)), 'rain_loop': ears(rain, 13., (18., .6), (70., 7.)), 'bow_loop': ears(bow, 14., (3.,), (41.,), low=190), 'quay_loop': ears(quay, 15., (2., 12.), (66., 36.), low=170),
         **{k: globals()[k] for k in ('kettle_loop', 'whistle_loop', 'pour_loop', 'drip_loop', 'windmill_loop', 'film_loop', 'hold_loop', 'well_loop', 'front_loop', 'tower_loop', 'putt_loop')}}
ONES = {**{k: 0 for k in 'tick_s bread_down bread_up bread_shut lid_twist lid_off lid_down knife_up knife_down knife_board dip_pb dip_jelly sip cup_up cup_down knob scoop grounds pot leaf soil rock_drop rock_hit digger_out post_in spike_bent spike_out glass_big school_bell water_burst tube_out nuke static bus_horn phone_ring bulb_out whoosh prone_dn stick det chute arm_click'.split()}, **dict(bag=3, spread=3, cut=2, bite=3, chew=2, dig=3, pat=2, digger=2, tamp=3, hammer=3, stone_rub=2, stone=4, page=2, twig=3, valve=2, crawl=3, bulb_pop=2, shelf_fall=3, bulb_turn=3, dock=4)}
def at2(x, lufs):                                               # the same for two ears: they keep their distance from each other
    x = np.stack([edge(cut(x[:, e], 'highpass', 45), .0008, .05) for e in (0, 1)], 1); g = Q.undb(lufs - Q.k_loud(x.mean(1), .05)); return np.tanh(x * g / .9) * .9
def make(k):
    """-> [(name, sound)]"""
    if k in LOOPS: x = LOOPS[k](); return [(k, looped(at_loop(x, LEVEL[k])) if x.ndim == 1 else np.stack([looped(at_loop(x[:, e], LEVEL[k])) for e in (0, 1)], 1))]
    f = cut_ if k == 'cut' else globals()[k]; n = ONES[k]; l = [f(i) if n else f() for i in range(max(1, n))]; return [(f'{k}_{i}' if n else k, at2(x, LEVEL[k]) if x.ndim == 2 else at(x, LEVEL[k], hp=45, fo=.05)) for i, x in enumerate(l)]
if __name__ == '__main__':
    for k in sys.argv[2:] or [*ONES, *LOOPS]:
        for n, x in make(k): st = x.ndim == 2; save(n, x if st else np.stack([x, x], 1), 2 if st else 1, '128k' if st else 'v3' if k.endswith('_loop') else 'v4'); print(f'{n:16s}{len(x) / SR:.2f} s', flush=True)