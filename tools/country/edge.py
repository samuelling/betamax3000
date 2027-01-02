import sys, json; from view import *
def edges(fr, e, s, deg, box, tape, step=20):
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); d = json.load(open(f'/tmp/betamax/hg_{tape}.json')); d = d if 'h' in d else d['r']; g = np.array(d['h']); x0, x1, z0, z1 = box; L = [(x, z0) for x in np.arange(x0, x1 + 1, step)] + [(x1, z) for z in np.arange(z0, z1 + 1, step)] + [(x, z1) for x in np.arange(x1, x0 - 1, -step)] + [(x0, z) for z in np.arange(z1, z0 - 1, -step)]; L = np.array(L); E = e + L[:, 0] * ca + L[:, 1] * sa; S = s + L[:, 1] * ca - L[:, 0] * sa
    i0, i1, j0, j1 = int(E.min() // T), int(E.max() // T) + 1, int(S.min() // T), int(S.max() // T) + 1; R = mosaic(fr, i0, i1, j0, j1, ('H',)); r = map_coordinates(R['H'], [(S - j0 * T) / 8 - .5, (E - i0 * T) / 8 - .5], order=1, mode='nearest'); h = map_coordinates(g, [(L[:, 1] + 440) / 8, (L[:, 0] + 320) / 8], order=1, mode='nearest'); up = np.median(h - r); n = [len(np.arange(x0, x1 + 1, step)), len(np.arange(z0, z1 + 1, step))]; k = 0
    print('up %.2f   spread %.2f' % (up, np.abs(h - r - up).mean())); 
    for nm, m in (('north', n[0]), ('east', n[1]), ('south (from east)', n[0]), ('west (from south)', n[1])): print(nm, ' '.join('%.1f/%.1f' % (r[i] + up, h[i]) for i in range(k, k + m))); k += m
    return up
if __name__ == '__main__': edges(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), list(map(float, sys.argv[5].split(','))), sys.argv[6])
