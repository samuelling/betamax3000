"""The uniform's cutting pattern: which panels it is sewn from, laid flat side by side in one square. The seams are those of a real one: under the arm,
round the armhole, down the sides, round the waist, inside the leg.        -> pattern.npz: uv per corner of suit2's faces, panel per face, k: metres the square is wide"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import bpy, look; from cloth import *
def panels(V, F, w):
    """0 front, 1 back, 2/3 sleeves, 4/5 trouser legs; and for the tubes, where round the limb a face lies (0: outside, +-pi: where it is sewn)"""
    c = V[F].mean(1); A = {n: (m, t) for n, m, t, d, l in along(V, w)}; f = lambda x: x[F].mean(1); p = np.where(c[:, 2] > np.interp(c[:, 1], [.95, 1.1, 1.3, 1.42, 1.50, 1.6], [.0, .005, -.005, -.02, -.035, -.03]), 0, 1); a = np.zeros(len(F)); y = c[:, 1] < .985
    for i, s in enumerate('LR'):
        x = 1 if s == 'L' else -1; h, k, e = [PIV[ix[j + s]] for j in ('th', 'sh', 'ft')]; q = y & (c[:, 0] * x >= 0); p[q] = 4 + i; r = c - np.where((c[:, 1:2] > k[1]), h + (k - h) * ((c[:, 1:2] - h[1]) / (k[1] - h[1])), k + (e - k) * ((c[:, 1:2] - k[1]) / (e[1] - k[1]))); a[q] = np.arctan2(-r[q, 2], r[q, 0] * x)
        m, t = A['arm' + s]; q = f(m) > .62; p[q] = 2 + i; u, l, h = [PIV[ix[j + s]] for j in ('ua', 'fa', 'hd')]; d1, d2 = nz(l - u), nz(h - l); k = ((c - l) @ nz(d1 + d2) > 0)[:, None]; d = np.where(k, d2, d1); r = c - l; r = r - (r * d).sum(1, keepdims=True) * d; up = nz(np.array([0, 1., 0]) - d * d[:, 1:2]); sd = np.cross(d, up); a[q] = np.arctan2((r * sd).sum(1)[q], (r * up).sum(1)[q])
    return p, a
def unwrap(V, F, p, a, hand=.42):
    """hand: a square piece that wide is laid in with them, for the gloves"""
    n0 = len(F); V = np.r_[V, np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]]) * hand + [3, 0, 0]]; F = np.r_[F, [[len(V) - 4, len(V) - 3, len(V) - 2, len(V) - 1]]]; p = np.r_[p, 6]; a = np.r_[a, 0]
    bpy.ops.wm.read_factory_settings(use_empty=True); o = look.mesh('s', V, F); me = o.data; bpy.context.view_layer.objects.active = o; o.select_set(True); E = {}
    for i, f in enumerate(F.tolist()):
        for j in range(4): k = tuple(sorted((f[j], f[(j + 1) % 4]))); E.setdefault(k, []).append(i)
    sm = []
    for e in me.edges: l = E[tuple(sorted(e.vertices))]; sm.append(len(l) == 2 and (p[l[0]] != p[l[1]] or (p[l[0]] > 1 and a[l[0]] * a[l[1]] < 0 and abs(a[l[0]] - a[l[1]]) > np.pi)))
    me.edges.foreach_set('use_seam', [bool(x) for x in sm]); me.uv_layers.new(name='u'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', iterations=60, margin=.004); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', margin_method='FRACTION', margin=.005, shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT'); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['u'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 4, 2).astype(float); q = uv[n0]; return uv[:n0], np.r_[q.min(0), q.max(0) - q.min(0)]
def finer(V, F, uv, n):
    """the same halving of every face as cc() does, for what belongs to corners"""
    bpy.ops.wm.read_factory_settings(use_empty=True); o = look.mesh('s', V, F); me = o.data; l = me.uv_layers.new(name='u'); l.data.foreach_set('uv', uv.reshape(-1).astype(np.float32)); bpy.context.view_layer.objects.active = o; m = o.modifiers.new('s', 'SUBSURF'); m.levels = n; m.uv_smooth = 'NONE'; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); q = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', q); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['u'].data.foreach_get('uv', u); return np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1).astype(float), q.reshape(-1, 4), u.reshape(-1, 4, 2).astype(float)
if __name__ == '__main__':
    V, F, w = tights(); print('base', len(V), len(F)); p, a = panels(V, F, w); uv, hand = unwrap(V, F, p, a); print('gloves', hand.round(4), 'panels', np.bincount(p), 'uv', uv.min(), uv.max())
    V2, F2, u2 = finer(V, F, uv, 2); V3, F3, u3 = finer(V2, F2, u2, 1); z = np.load(W + '/suit2.npz'); print('same faces', F3.shape, z['F'].shape, (F3 == z['F']).all()); R = np.load(W + '/rest.npz')['P']
    ar = lambda P, F: .5 * np.linalg.norm(np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]]), axis=1); A = ar(R, F3); d1, d2 = u3[:, 2] - u3[:, 0], u3[:, 3] - u3[:, 1]; Au = .5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]); k = np.sqrt(A.sum() / Au.sum()); r = np.sqrt(A / np.maximum(Au, 1e-12)) / k; print('cloth', round(A.sum(), 2), 'm2; the square is', round(k, 3), 'm wide;', 'stretch', np.percentile(r, [2, 25, 50, 75, 98]).round(2), 'mm a pixel at 2048:', round(k / 2.048, 3))
    n = len(F3) // len(F); np.savez(W + '/pattern.npz', uv=u3, panel=np.repeat(p, n), k=k, hand=hand)
    import cv2; im = np.full((1024, 1024, 3), 40, np.uint8); C = [(90, 90, 200), (200, 120, 60), (80, 180, 80), (60, 180, 200), (180, 80, 180), (180, 180, 80)]
    for f, q in zip(u2, np.repeat(p, 16)): cv2.fillPoly(im, [np.round(f * 1024 * 16).astype(int)], C[q], cv2.LINE_AA, 4)
    for f in u2[::1]: cv2.polylines(im, [np.round(f * 1024 * 16).astype(int)], True, (30, 30, 30), 1, cv2.LINE_AA, 4)
    cv2.imwrite('/tmp/pt/pattern.jpg', im[::-1])
