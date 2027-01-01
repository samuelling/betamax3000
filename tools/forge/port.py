"""Everything that stands about on the wharves of Galveston, made with hard.py. usage: port.py [name …] -> work/port/<name>.hard (then: node tools/forge/wrap.mjs port)"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); from hard import *
OUT = os.path.join(HERE, '../../work/port'); os.makedirs(OUT, exist_ok=True); rs = np.random.default_rng(1900); L_ = math.hypot
def gusset(t, mat, p, d, w, h, th=.03, up=(0, 1, 0)):
    """a plate that holds the end of a brace; d: along the brace"""
    with t.at(frame(V(*p), V(*d), up), R('y', PI/2)): t.slab(mat, [(-.1, -h), (w*.7, -h*.5), (w, 0), (w*.7, h*.5), (-.1, h)], th, m=T(0, 0, -th/2))
def flange(t, mat, x, y, z, w, d, n=5, th=.05, e=.10, bolts=True):
    """where two lengths of a leg are bolted together"""
    for s in (-1, 1): t.box(mat, x-w/2-e, x+w/2+e, y+(.002 if s > 0 else -th-.002), y+(th+.002 if s > 0 else -.002), z-d/2-e, z+d/2+e, ed=.008, sub=9)
    if bolts:
        for s in (-1, 1): t.bolts('P_steel', (x-w/2, y+th, z+s*(d/2+e*.5)), (x+w/2, y+th, z+s*(d/2+e*.5)), n, (0, 1, 0), r=.03, h=.03); t.bolts('P_steel', (x+s*(w/2+e*.5), y+th, z-d/2), (x+s*(w/2+e*.5), y+th, z+d/2), n, (0, 1, 0), r=.03, h=.03)
def truck(t, x, z, sx):
    """what a leg stands on: a beam on a pin, two smaller ones, four trucks of two wheels, motors, a buffer, what sweeps the rail"""
    A = 'P_a'
    with t.at(T(x, 0, z)):
        t.box(A, -.78, .78, 1.72, 1.98, -.72, .72, ed=.02); [t.slab(A, [(-1.95, 1.22), (-1.75, 1.10), (1.75, 1.10), (1.95, 1.22), (1.95, 1.34), (.75, 1.74), (-.75, 1.74), (-1.95, 1.34)], .045, m=T(0, 0, s*.33-.022)) for s in (-1, 1)]; t.box(A, -1.9, 1.9, 1.11, 1.15, -.33, .33, ed=0, sub=9); t.box(A, -1.6, 1.6, 1.36, 1.40, -.33, .33, ed=0, sub=9); t.rod('P_steel', (0, 1.52, -.46), (0, 1.52, .46), .15, 16); [t.rod('P_steel', (0, 1.52, s*.40), (0, 1.52, s*.47), .24, 16) for s in (-1, 1)]
        for e in (-1, 1):
            a = e*1.42; t.rod('P_steel', (a, 1.20, -.44), (a, 1.20, .44), .095, 12); [t.slab(A, [(-1.05, .44), (-.95, .34), (.95, .34), (1.05, .44), (1.05, .72), (.45, .90), (.26, 1.32), (-.26, 1.32), (-.45, .90), (-1.05, .72)], .035, m=T(a, 0, s*.235-.017)) for s in (-1, 1)]; t.box(A, a-1.0, a+1.0, .74, .78, -.22, .22, ed=0, sub=9)
            for w in (-.62, .62):
                t.lathe('P_rail', [(.05, -.12), (.47, -.12), (.47, -.082), (.405, -.072), (.405, .072), (.47, .082), (.47, .12), (.05, .12)], 26, T(a+w, .405, 0)@R('x', PI/2)); [t.lathe('P_a', [(0, -.02), (.17, -.02), (.17, .05), (.10, .07), (0, .07)], 14, T(a+w, .405, s*.255)@R('x', s*PI/2)) for s in (-1, 1)]; [t.bolts('P_steel', (a+w-.11, .405+q, s*.305), (a+w+.11, .405+q, s*.305), 2, (0, 0, s), r=.022, h=.02) for s in (-1, 1) for q in (-.11, .11)]
            m = a+e*.62; t.box('P_dark', m-.17, m+.17, .22, .66, .26, .52, ed=.02); t.lathe('P_yel', [(0, 0), (.16, 0), (.175, .02), (.175, .40), (.15, .43), (.15, .52), (.06, .54), (0, .54)], 18, T(m, .48, .52)@R('x', PI/2)); [t.box('P_yel', m-.19, m+.19, .48+q*.05-.005, .48+q*.05+.005, .58, .88, ed=0) for q in (-2, -1, 1, 2)]; t.box('P_dark', m-.09, m+.09, .62, .74, .62, .80, ed=.01); t.pipe('P_cable', [(m, .74, .70), (m-e*.05, .95, .62), (m-e*.5, 1.30, .46), (m-e*.9, 1.6, .42)], .016, 6)
        for e in (-1, 1):
            b = e*2.62; t.box(A, b-.05, b+.05, .30, .98, -.34, .34, ed=.012); t.box(A, *sorted((b, b-e*.35)), .42, .70, -.20, .20, ed=.012); t.lathe('P_dark', [(0, 0), (.20, 0), (.20, .05), (.15, .06), (.15, .12)], 16, T(b+e*.05, .66, 0)@R('z', -e*PI/2)); t.lathe('P_rub', [(.13, .12), (.155, .15), (.15, .30), (.10, .36), (0, .37)], 16, T(b+e*.05, .66, 0)@R('z', -e*PI/2)); t.box('P_haz', *sorted((b+e*.052, b+e*.060)), .32, .50, -.34, .34, ed=0, sub=9); t.box('P_steel', *sorted((b-e*.02, b+e*.02)), .035, .32, -.055, .055, ed=.004)
        t.rod('P_dark', (sx*-.55, 2.0, .80), (sx*-.55, 2.16, .80), .06, 12); t.rod('P_amber', (sx*-.55, 2.16, .80), (sx*-.55, 2.32, .80), .055, 12); t.box('P_wht', -.28, .28, 1.42, 1.66, .362, .372, ed=0)
def crane():
    t = Thing(); A, G, S_ = 'P_a', 'P_grate', 'P_steel'; W, zw, zl, H, top = 8.5, -8.5, 8.5, 27., 47.
    for e in (-1, 1):
        x = e*W
        for z in (zw, zl):
            truck(t, x, z, e); t.box(A, x-.62, x+.62, 1.98, H, z-.70, z+.70, ed=.035, sub=2.7); t.box('P_haz', x-.628, x+.628, 2.05, 3.05, z-.708, z+.708, ed=.035, skip='yY')
            for y in (7.3, 12.9, 18.4, 23.6): flange(t, A, x, y, z, 1.24, 1.40, bolts=y < 14)
            for y in np.arange(4.4, H-2, 2.75): 
                for f in (-1, 1): t.box(A, x+f*.62-.006*f, x+f*.645, y-.04, y+.04, z-.62, z+.62, ed=0, sub=9)
            o = -1 if z < 0 else 1; t.box(A, x-.30, x+.30, 3.35, 4.95, z+o*.70, z+o*.725, ed=.006); t.box('P_dark', x-.26, x+.26, 3.40, 4.90, z+o*.724, z+o*.730, ed=0); t.box(A, x-.25, x+.25, 3.41, 4.89, z+o*.726, z+o*.738, ed=.004); t.rod(S_, (x+.17, 4.1, z+o*.738), (x+.17, 4.1, z+o*.80), .015, 6); t.c(S_, x+.13, 4.1, z+o*.80, .12, .022, .022, ed=.004); [t.rod(S_, (x-.25, y, z+o*.745), (x-.25, y+.12, z+o*.745), .018, 6) for y in (3.6, 4.55)]
        # the frames: across the track at ten metres and at the top, a round brace in between
        t.box(A, x-.48, x+.48, 9.6, 11.0, zw+.7, zl-.7, ed=.03); t.box(A, x-.5, x+.5, H-1.6, H, zw-.75, zl+.75, ed=.03); a, b = V(x, 11.05, zw+1.0), V(x, H-1.9, zl-1.0); d = norm(b-a); t.rod(A, a+d*.35, b-d*.35, .27, 20, cap=False); gusset(t, A, a-d*.15, d, 1.1, .55); gusset(t, A, b+d*.15, -d, 1.1, .55)
        # the mast
        for z0, w in ((zw, .80), (zl, .50)): a, b = V(x, H, z0), V(e*1.7, top-.3, zw+2); t.beam(A, a, b, w, w*1.1, up=(0, 0, 1), ed=.03, sub=5); d = norm(b-a); [t.beam(A, a+d*s, a+d*(s+.06), w+.18, w*1.1+.18, up=(0, 0, 1), ed=.01) for s in (.2, 9.6, 18.4) if s < L_(*(b-a)[:2])]
        t.rod(A, (x-e*3.1, 36.2, zw+.75), (x-e*3.9, 36.2, zl-7.6), .16, 12, cap=False)
        # the girders, seventy-four metres of them, with what one walks on beside each
        g = e*2.7; t.box(A, g-.42, g+.42, H+.02, H+1.9, zw-42, zl+15, ed=.03, sub=3.1); [t.box(A, g+f*.42-.004*f, g+f*.47, H+.1, H+1.82, z-.012, z+.012, ed=0, sub=9) for z in np.arange(zw-40.5, zl+14, 3.1) for f in (-1, 1)]; t.box('P_rail', g-.05, g+.05, H+1.9, H+2.02, zw-41.5, zl+14.5, ed=.008, sub=9); u = e*3.62; t.box(G, u-.42, u+.42, H+1.86, H+1.90, zw-42, zl+15, ed=0, sub=12)
        for f in (-.43, .43): t.chan(S_, (u+f, H+1.82, zw-42), (u+f, H+1.82, zl+15), .12, .045*(1 if f < 0 else -1) if False else .045, .008)
        for z in np.arange(zw-41.5, zl+15, 3.1): t.beam(S_, (g+e*.42, H+1.35, z), (u+e*.40, H+1.80, z), .05, ed=0); t.beam(S_, (g+e*.42, H+1.80, z), (u+e*.42, H+1.80, z), .05, ed=0)
        for a, b in (((zw-42, zl-1.2), (zl+1.2, zl+15)) if e > 0 else ((zw-42, zl+15),)): t.rail(S_, [(e*4.03, H+1.90, a), (e*4.03, H+1.90, b)], step=3.1, n=6, r=.022)
        for z, n_ in ((zw-38, .13), (zw-20, .12), (zl+14, .13)):
            a, b = V(e*1.7, top, zw+2), V(g, H+2.15, z); d = b-a; l = np.linalg.norm(d); [t.beam(A, a+d*s/3+norm(d)*.25, a+d*(s+1)/3-norm(d)*.25, .07, .34, ed=.006, sub=6) for s in range(3)]; [(t.slab(A, [(-.35, -.22), (.35, -.22), (.45, 0), (.35, .22), (-.35, .22), (-.45, 0)], .04, m=frame(a+d*s/3, norm(d))@R('y', PI/2)@T(0, 0, .05)), t.slab(A, [(-.35, -.22), (.35, -.22), (.45, 0), (.35, .22), (-.35, .22), (-.45, 0)], .04, m=frame(a+d*s/3, norm(d))@R('y', PI/2)@T(0, 0, -.09)), t.rod(S_, a+d*s/3-V(.16, 0, 0), a+d*s/3+V(.16, 0, 0), .07, 10)) for s in (1, 2)]; t.box(A, g-.10, g+.10, H+1.9, H+2.5, z-.35, z+.35, ed=.02); t.rod(S_, (g-.22, H+2.2, z), (g+.22, H+2.2, z), .09, 12)
        for z in np.arange(zw-36, zl+12, 9.3): t.rod('P_dark', (g+e*.43, H+1.0, z), (g+e*.50, H+1.0, z), .09, 10); t.rod('P_cold', (g+e*.50, H+1.0, z), (g+e*.56, H+1.0, z), .07, 10)
    for z in (zw, zl):
        o = -1 if z < 0 else 1; t.box(A, -W+.62, W-.62, 9.6, 11.0, z-.48, z+.48, ed=.03, sub=2.2); t.box(A, -W+.62, W-.62, H-1.5, H, z-.5, z+.5, ed=.03, sub=2.2); [t.box(A, x-.012, x+.012, 9.7, 10.9, z-.52, z+.52, ed=0, sub=9) for x in np.arange(-7, 7.1, 1.75)]
        t.box(G, -W+.7, W-.7, 11.20, 11.24, z-.55, z+.55, ed=0, sub=6); [t.box(S_, x-.03, x+.03, 11.0, 11.2, z-.5, z+.5, ed=0) for x in np.arange(-7.5, 7.6, 2.5)]; t.rail(S_, [(-W+.7, 11.24, z-.55), (W-.7, 11.24, z-.55)], step=2.1, n=6); t.rail(S_, [(-W+.7, 11.24, z+.55), (W-.7, 11.24, z+.55)], step=2.1, n=6)
        for x in (-5.2, -1.8, 1.8, 5.2): t.flood((x, 9.18, z+o*.15), (0, -1, .28*-o), 1.15); t.box(S_, x-.05, x+.05, 9.40, 9.6, z+o*.15-.05, z+o*.15+.05, ed=0)
        t.box('P_dark', -5.1, 5.1, 9.78, 10.86, z+o*.50, z+o*.56, ed=.01, sub=9)
    for e in (-1, 1): a, b = V(e*(W-.8), 11.3, zl), V(e*.9, H-1.7, zl); d = norm(b-a); t.rod(A, a+d*.3, b-d*.3, .24, 18, cap=False); gusset(t, A, a-d*.2, d, .95, .5, up=(0, 0, 1)); gusset(t, A, b+d*.2, -d, .95, .5, up=(0, 0, 1))
    t.box(A, -2.3, 2.3, top-.55, top+.45, zw+1.35, zw+2.65, ed=.04); t.box(G, -2.9, 2.9, top+.52, top+.56, zw+.9, zw+3.1, ed=0); t.rail(S_, [(-2.9, top+.56, zw+.9), (2.9, top+.56, zw+.9), (2.9, top+.56, zw+3.1), (-2.9, top+.56, zw+3.1), (-2.9, top+.56, zw+.9)], step=2, n=6)
    for x in (-1.3, -.8, .8, 1.3): t.lathe('P_rail', [(.10, -.07), (.58, -.07), (.58, -.04), (.50, 0), (.58, .04), (.58, .07), (.10, .07)], 22, T(x, top+1.05, zw+2)@R('z', PI/2)); t.box(A, x-.12, x-.10, top+.45, top+1.25, zw+1.8, zw+2.2, ed=0); t.box(A, x+.10, x+.12, top+.45, top+1.25, zw+1.8, zw+2.2, ed=0)
    for z in np.arange(zw-41, zl+14.5, 4.65): t.box(A, -2.28, 2.28, H+1.25, H+1.75, z-.16, z+.16, ed=.012)
    for z in np.arange(zw-41, zl+10, 9.3): t.beam(A, (-2.25, H+1.5, z+.2), (2.25, H+1.5, z+4.4), .12, ed=0); t.beam(A, (2.25, H+1.5, z+4.85), (-2.25, H+1.5, z+9.1), .12, ed=0)
    for z, s in ((zw-41.6, -1), (zl+14.7, 1)):
        for x in (-3.3, 3.3): t.flood((x, H-.15, z), (0, -1, s*.25), 1.2)
    for z in (zw-27, zw-13, zl+4): [t.flood((x, H-.12, z), (0, -1, 0), 1.2) for x in (-3.3, 3.3)]
    # the house with the winches in it
    x0, x1, y0, y1, z0, z1 = -3.25, 3.25, H+2.1, H+6.3, zl+3, zl+13; t.box('P_wht', x0, x1, y0, y1, z0, z1, ed=.03, sub=2); [t.box('P_wht', *q, y0+.1, y1-.1, z-.035, z+.035, ed=0, sub=9) for z in np.arange(z0+.25, z1, .42) for q in ((x0-.035, x0), (x1, x1+.035))]; [t.box('P_wht', x-.035, x+.035, y0+.1, y1-.1, *q, ed=0, sub=9) for x in np.arange(x0+.2, x1, .42) for q in ((z0-.035, z0), (z1, z1+.035))]; t.box('P_dark', x0-.25, x1+.25, y1, y1+.14, z0-.25, z1+.25, ed=.02); t.box('P_dark', -1.2, 1.2, y1+.14, y1+.8, z0+2, z0+4, ed=.03); [t.lathe('P_steel', [(.30, 0), (.30, .45), (.46, .50), (.46, .70), (.1, .85), (0, .85)], 14, T(x, y1+.14, z0+7)) for x in (-1.5, 0, 1.5)]
    for s in (-1, 1): 
        for j, z in enumerate((z0+2.2, z0+5, z0+7.8)): t.box('P_dark', *sorted((s*(x1+.04), s*(x1+.07))), y0+1.3, y0+2.5, z-.7, z+.7, ed=0); [t.box('P_steel', *sorted((s*(x1+.05), s*(x1+.13))), y, y+.02, z-.7, z+.7, ed=0) for y in np.arange(y0+1.36, y0+2.5, .12)]
    t.box('P_a', -.5, .5, y0, y0+2.05, z0-.07, z0-.04, ed=.005); t.box(G, x0-.9, x1+.9, y0-.06, y0-.02, z0-1.1, z1+1.0, ed=0, sub=6); t.rail(S_, [(x0-.88, y0-.02, z0-1.08), (x0-.88, y0-.02, z1+.98), (x1+.88, y0-.02, z1+.98), (x1+.88, y0-.02, z0-1.08)], step=2.2, n=6)
    # the trolley, the cab under it, the ropes and what hangs on them
    z = zw-7; t.box('P_dark', -3.0, 3.0, H+.05, H+.75, z-2.4, z-2.0, ed=.02); t.box('P_dark', -3.0, 3.0, H+.05, H+.75, z+2.0, z+2.4, ed=.02); [t.box('P_dark', *sorted((s*2.9, s*2.5)), H-.25, H+.95, z-2.6, z+2.6, ed=.02) for s in (-1, 1)]; [t.lathe('P_rail', [(.05, -.06), (.42, -.06), (.36, 0), (.42, .06), (.05, .06)], 18, T(s*1.25, H+.6, z+f*.95)@R('z', PI/2)) for s in (-1, 1) for f in (-1, 1)]
    with t.at(T(2.2, H-2.95, z-1.2)):
        t.box('P_wht', -1.05, 1.05, 2.05, 2.25, -1.2, 1.9, ed=.02); t.box('P_wht', -1.05, 1.05, -.08, .02, -1.2, 1.9, ed=.02); [t.box('P_wht', x-.045, x+.045, 0, 2.1, zz-.045, zz+.045, ed=.006) for x in (-1.0, 1.0) for zz in (-1.15, .35, 1.85)]; t.box('P_wht', -1.03, 1.03, 0, 2.05, .9, 1.88, ed=.01); [t.box('P_glass', *sorted((s*1.0, s*1.01)), .1, 2.0, -1.12, .32, ed=0) for s in (-1, 1)]; t.box('P_glass', -.97, .97, .1, 2.0, -1.165, -1.155, ed=0); t.box('P_win', -.7, .7, 1.95, 2.0, -.6, .8, ed=0); t.box('P_dark', -.28, .28, .45, .55, -.1, .45, ed=.02); t.box('P_dark', -.27, .27, .55, 1.25, .40, .50, ed=.03); [t.box('P_dark', s*.48-.12, s*.48+.12, .55, .72, -.35, .35, ed=.02) for s in (-1, 1)]; [t.beam('P_dark', (s*.9, 2.2, zz), (s*.9-.2*s, 3.2, zz), .10, ed=0) for s in (-1, 1) for zz in (-.9, 1.6)]
    for s in (-1, 1): [t.rod('P_cable', (s*1.25, H+.5, z+f*.95), (s*2.5, 14.05, z+f*.62), .022, 6, cap=False) for f in (-1, 1)]; [t.rod('P_cable', (s*1.0, H+.5, z+f*.95), (s*2.2, 14.05, z+f*.62), .022, 6, cap=False) for f in (-1, 1)]
    spreader(t, T(0, 13.05, z)); 
    # the cable that feeds all this: loops along a rail, and the big reel on the landward frame
    fx = -4.55; t.ibeam(S_, (fx, H+2.9, zw-41), (fx, H+2.9, zl+2), .16, .10, .012, .008); [t.beam(S_, (-4.03, H+2.95, q), (fx, H+2.95, q), .05, ed=0) for q in np.arange(zw-40, zl+2, 6.2)]; n = 17; Z = np.concatenate([np.linspace(zw-40.5, zw-9, 6), np.linspace(zw-6.5, zl+1.5, n-5)])
    for i, q in enumerate(Z): t.box('P_dark', fx-.07, fx+.07, H+2.66, H+2.84, q-.14, q+.14, ed=0)
    for i in range(len(Z)-1): d = Z[i+1]-Z[i]; [t.sag('P_cable', (fx+o, H+2.66, Z[i]), (fx+o, H+2.66, Z[i+1]), .028, max(.35, 2.4-.28*d), 10, 5) for o in (-.05, .05)]
    with t.at(T(-4.6, 13.15, zl+1.05)):
        for s in (-.16, .16): t.ring('P_yel', (0, 0, s), (0, 0, 1), 1.82, .035, 30, 6); t.ring('P_yel', (0, 0, s), (0, 0, 1), .55, .03, 16, 6); [t.beam('P_yel', (math.cos(a)*.5, math.sin(a)*.5, s), (math.cos(a)*1.82, math.sin(a)*1.82, s), .03, .05, up=(0, 0, 1), ed=0) for a in np.arange(0, TAU, TAU/14)]
        t.lathe('P_cable', [(.6, -.13), (1.35, -.13), (1.35, .13), (.6, .13)], 30, R('x', PI/2)); t.rod('P_dark', (0, 0, -.5), (0, 0, .4), .17, 14); t.box('P_a', -.35, .35, -1.9, .3, -.55, -.35, ed=.02); t.box('P_yel', -.25, .25, -.2, .3, -.95, -.5, ed=.03); t.pipe('P_cable', [(1.36, .2, 0), (1.40, -1, 0), (1.42, -3.5, .05), (1.44, -8, .1), (1.45, -12.3, .15)], .035, 6)
    # a stair, back and forth up the landward leg
    sx = W+1.75; n = 9; r = H/n
    for i in range(n): 
        u = i & 1; a, b = zl+(1.55 if u else -1.55), zl+(-1.55 if u else 1.55); x = sx+(.42 if u else -.42); y = i*r; t.stairs(S_, G, (x, y+.02, a), (x, y+r, b), .74, (1, 1)); zz = b+(.55 if b > zl else -.55); t.deck(S_, G, sx-.85, sx+.85, zz-.55, zz+.55, y+r, .10); s = 1 if b > zl else -1
        t.rail(S_, [(sx-.85, y+r, zz+s*.55), (sx+.85, y+r, zz+s*.55)], step=1.7, n=6)
    for a in (-1, 1): [(t.beam(S_, (sx+a*.90, 0, zl+b*2.68), (sx+a*.90, H+.2, zl+b*2.68), .10, ed=.006, sub=6), t.box(S_, sx+a*.9-.15, sx+a*.9+.15, 0, .03, zl+b*2.68-.15, zl+b*2.68+.15, ed=.005)) for b in (-1, 1)]
    for y in np.arange(r, H, r*2): [t.beam(S_, (W+.62, y-.1, zl+b*.5), (sx-.85, y-.1, zl+b*.5), .10, ed=0) for b in (-1, 1)]
    for y in (5.5, 14.5, 23): t.rod('P_dark', (W+.64, y, zl-.3), (W+.72, y, zl-.3), .09, 10); t.rod('P_cold', (W+.72, y, zl-.3), (W+.79, y, zl-.3), .07, 10)
    for q, z_ in ((0, zl+.74), (.14, zl+.74)): t.pipe('P_galv', [(-W+.2+q, 2.1, z_), (-W+.2+q, H-.4, z_)], .035, 6); 
    t.box('P_galv', -W-.66, -W-.62, 2.1, H, zw+.2, zw+.5, ed=0, sub=9); t.box('P_wht', W-.45, W+.45, 2.9 if False else 5.3, 6.4, zl+.705, zl+.715, ed=0)
    for p in ((0, top+.75, zw+2), (0, H+2.2, zw-41.8), (0, H+6.9, zl+12.6)): t.rod('P_dark', p, V(*p)+V(0, .35, 0), .04, 8); t.rod('P_redl', V(*p)+V(0, .35, 0), V(*p)+V(0, .62, 0), .10, 12)
    return t
def spreader(t, m, box=False):
    """what takes hold of a container from above"""
    with t.at(m):
        t.box('P_yel', -2.6, 2.6, 0, .42, -.55, -.35, ed=.02); t.box('P_yel', -2.6, 2.6, 0, .42, .35, .55, ed=.02); [t.box('P_yel', *sorted((s*2.2, s*5.95)), .06, .36, -.20, .20, ed=.02) for s in (-1, 1)]; [t.box('P_yel', *sorted((s*5.88, s*6.10)), 0, .40, -1.22, 1.22, ed=.02) for s in (-1, 1)]; [t.box('P_haz', *sorted((s*6.10, s*6.108)), .02, .38, -1.2, 1.2, ed=0) for s in (-1, 1)]; t.box('P_yel', -1.3, 1.3, .1, .5, -.35, .35, ed=.02); t.box('P_dark', -.9, .9, .5, .85, -.5, .5, ed=.03); [t.lathe('P_rail', [(.05, -.05), (.34, -.05), (.28, 0), (.34, .05), (.05, .05)], 18, T(s*2.35, .98, f*.62)@R('x', PI/2)) for s in (-1, 1) for f in (-1, 1)]; [t.box('P_dark', s*2.35-.14, s*2.35+.14, .40, 1.05, f*.62-.09, f*.62-.07, ed=0) for s in (-1, 1) for f in (-1, 1)]; [t.box('P_dark', s*2.35-.14, s*2.35+.14, .40, 1.05, f*.62+.07, f*.62+.09, ed=0) for s in (-1, 1) for f in (-1, 1)]
        for s in (-1, 1):
            for f in (-1, 1): t.box('P_dark', s*5.99-.09, s*5.99+.09, -.05, .02, f*1.13-.08, f*1.13+.08, ed=.006); t.slab('P_dark', [(-.10, 0), (.10, 0), (.22, -.42), (-.22, -.42)], .03, m=T(s*5.99, .2, f*1.25)@R('x', -f*.12)); t.rod('P_steel', (s*5.4, .45, f*.5), (s*5.4, .45, f*1.1), .035, 8)
def crane_lo():
    """the same for its shadow, and from afar"""
    t = Thing(); A = 'P_a'; W, zw, zl, H, top = 8.5, -8.5, 8.5, 27., 47.; b = dict(ed=0, sub=99)
    for e in (-1, 1):
        x = e*W; [(t.box(A, x-.62, x+.62, 1.9, H, z-.7, z+.7, **b), t.box(A, x-2.6, x+2.6, .5, 1.5, z-.3, z+.3, **b)) for z in (zw, zl)]; t.box(A, x-.48, x+.48, 9.6, 11, zw, zl, **b); t.box(A, x-.5, x+.5, H-1.6, H, zw-.7, zl+.7, **b); t.beam(A, (x, 11, zw+.5), (x, H-1.6, zl-.5), .5, **b); t.beam(A, (x, H, zw), (e*1.7, top, zw+2), .8, **b); t.beam(A, (x, H, zl), (e*1.7, top, zw+2), .5, **b); t.box(A, e*2.7-.42, e*2.7+.42, H, H+1.9, zw-42, zl+15, **b); t.box('P_steel', *sorted((e*3.2, e*4.04)), H+1.84, H+1.9, zw-42, zl+15, **b); [t.beam('P_steel', (e*1.7, top, zw+2), (e*2.7, H+2, z), .2, **b) for z in (zw-38, zw-20, zl+14)]
    for z in (zw, zl): t.box(A, -W, W, 9.6, 11, z-.5, z+.5, **b); t.box(A, -W, W, H-1.5, H, z-.5, z+.5, **b)
    for e in (-1, 1): t.beam(A, (e*W, 11, zl), (0, H-1.5, zl), .45, **b)
    t.box(A, -2.3, 2.3, top-.5, top+.5, zw+1.4, zw+2.6, **b); [t.box(A, -2.3, 2.3, H+1.2, H+1.7, z-.16, z+.16, **b) for z in np.arange(zw-41, zl+14, 9.3)]; t.box('P_wht', -3.25, 3.25, H+2, H+6.3, zl+3, zl+13, **b); z = zw-7; t.box('P_dark', -3, 3, H, H+.8, z-2.4, z+2.4, **b); t.box('P_wht', 1.15, 3.25, H-3, H-.7, z-2.4, z+.7, **b); t.box('P_yel', -6.1, 6.1, 13, 13.5, z-.6, z+.6, **b)
    for i in range(9): u = i & 1; y = i*3.; t.beam('P_steel', (W+1.75, y, zl+(1.6 if u else -1.6)), (W+1.75, y+3, zl+(-1.6 if u else 1.6)), .9, .12, up=(1, 0, 0) if False else (0, 1, 0), **b)
    return t
ALL = {}
def asset(f): ALL[f.__name__.rstrip('_')] = f; return f
@asset
def sts(): crane().save(f'{OUT}/sts.hard', lods=(1, .30), dist=(70,), ao=3.5, floor=0, err=.05, more=(crane_lo(),))
if __name__ == '__main__' and 'port2' not in sys.modules:
    for n in sys.argv[1:] or ALL: ALL[n]()
