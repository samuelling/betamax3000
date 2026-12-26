"""Quick pictures of what is being made: shoot(path, [(V, F, colour)…], [(target, azimuth, elevation, distance)…])"""
import bpy, math, numpy as np
from mathutils import Vector
Z = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
def mesh(name, V, F, col=(.6, .6, .6), smooth=True, rough=.75, colors=None):
    F = np.asarray(F); me = bpy.data.meshes.new(name); V = Z(np.asarray(V, float)); n, m = F.shape if F.ndim == 2 else (len(F), 0)
    tri = F if m == 3 else None
    if m == 4 and (F[:, 2] == F[:, 3]).all(): F = F[:, :3]; m = 3
    if m == 4 and (F[:, 2] == F[:, 3]).any(): me.from_pydata(V.tolist(), [], [tuple(dict.fromkeys(f)) for f in F.tolist()])
    else:
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(n * m); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * m, m, dtype=np.int32)); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); mt = bpy.data.materials.new(name); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if colors is not None:
        a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[colors, np.ones(len(colors))].astype(np.float32).ravel()); nd = mt.node_tree.nodes.new('ShaderNodeAttribute'); nd.attribute_name = 'c'; mt.node_tree.links.new(nd.outputs['Color'], b.inputs['Base Color'])
    me.materials.append(mt); return o
def shoot(path, things, views, res=520, samples=12, lens=60, ratio=1.4, reset=True, cols=None):
    from PIL import Image
    if reset: bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, t in enumerate(things): mesh('t%d' % i, *t[:2], *(t[2:3] or [(.6, .6, .6)]), **(t[3] if len(t) > 3 else {}))
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 3; sc.render.resolution_x = res; sc.render.resolution_y = int(res * ratio); sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .66, .85, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .55
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.0; l.angle = .04; s = bpy.data.objects.new('sun', l); sc.collection.objects.link(s); s.rotation_euler = (math.radians(48), 0, math.radians(-42)); c = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', c); sc.collection.objects.link(co); sc.camera = co; co.data.lens = lens; ims = []
    for i, (t, az, el, d) in enumerate(views):
        a, e = math.radians(az), math.radians(el); t = Vector((t[0], -t[2], t[1])); co.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'/tmp/_h{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(f'/tmp/_h{i}.png').convert('RGB'))
    n = cols or len(ims); w, h = ims[0].size; sh = Image.new('RGB', (w * n, h * ((len(ims) + n - 1) // n))); [sh.paste(im, ((i % n) * w, (i // n) * h)) for i, im in enumerate(ims)]; sh.save(path, quality=90)
