# the towers of a town, for whoever is too far away to have its squares: python3 tall.py ne 62   -> a/c/ne/tall.json: [e, s, half width, half length, angle, height, seed] …
import sys, json; from vec import *; OUT = '/home/claude/betamax3000/public/a/c'; fr, H = sys.argv[1], float(sys.argv[2]); BX = {'ne': (-47000, -46000, -28000, -32000), 'gx': (-14000, -14000, 14000, 14000)}[fr]; O = []
for r in pull(fr, 'building', *BX, 'height, num_floors, is_underground, class', f'AND (height > {H} OR num_floors > {H / 3.3:.0f})'):
    if r['is_underground'] or r['class'] in ('bridge', 'roof'): continue
    h = r['height'] or r['num_floors'] * 3.3
    for p in polys(r['g']):
        c = p.centroid; B = boxes(p.simplify(.25)) if p.area > 90 else []
        for i, (e, s, w, l, th) in enumerate(B[:2]):
            if w > l: w, l, th = l, w, th + math.pi / 2
            if i and w * l < 300: continue
            O.append([round(e, 1), round(s, 1), round(w / 2, 1), round(l / 2, 1), round(th % math.pi, 3), round(h, 1), (int(abs(c.x) * 7.3) * 31 + int(abs(c.y) * 5.1) * 17) % 251 + 1])
O.sort(key=lambda q: -q[5]); json.dump(O, open(f'{OUT}/{fr}/tall.json', 'w'), separators=(',', ':')); print(len(O), 'towers; the highest', [q[5] for q in O[:12]])
