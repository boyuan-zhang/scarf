# A flat swatch of one or more stitch patterns, to judge the yarn. env/bin/python swatch.py out.png samples pat pat ...
import sys, math, time
import numpy as np, bpy
from mathutils import Vector
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import yarn as Y
out, spp, pats = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for d in pr.devices: d.use = True
sc.cycles.device = 'GPU'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
print('shapes', [e.identifier for e in sc.cycles_curves.bl_rna.properties['shape'].enum_items]); sc.cycles_curves.shape = 'THICK'

def wool(name, col, sheen=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = .1
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .5; return m
def curves(name, P, rad, mat):
    S, Kk, _ = P.shape; h = bpy.data.hair_curves.new(name); h.add_curves([Kk] * S); h.points.foreach_set('position', P.astype(np.float32).ravel())
    r = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); r.data.foreach_set('value', np.broadcast_to(rad, (S, Kk)).astype(np.float32).ravel()); h.materials.append(mat)
    try: h.set_types(type='CATMULL_ROM')
    except Exception as e: print('types', e)
    o = bpy.data.objects.new(name, h); sc.collection.objects.link(o); return o
mt = wool('w', (.80, .78, .74)); cols = 4 if len(pats) > 4 else len(pats); size = .062
for i, p in enumerate(pats):
    f = Y.FAB[p]; n = int(round(size * f['sts'] / .1)); n = {'cable': 22}.get(p, n); n += n % 2; R = int(round(size * f['rows'] / .1)); fab = Y.fabric(p, n, R); ox = (i % cols) * (size + .008); oy = -(i // cols) * (size + .010)
    for j, (P, row) in enumerate(Y.strands(fab)):
        P = P + np.array([ox + (size - fab['W']) / 2, oy, .004]); Q, rad, T, n1, n2 = Y.spin(P, fab['rho']); curves(p + str(j), Q, rad, mt); F, si = Y.fuzz(P, T, n1, n2, fab['rho'], per=260, length=(.0009, .0034)); curves(p + 'f' + str(j), F, np.linspace(.000017, .000008, 5)[None, :], mt)
rowsn = (len(pats) + cols - 1) // cols; WW = cols * (size + .008) - .008; HH = rowsn * (size + .010) - .010; cx, cy = WW / 2, size - HH / 2
me = bpy.data.meshes.new('g'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); sc.collection.objects.link(g); gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12, .1, .09, 1); me.materials.append(gm)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(WW, HH) * 1.03; co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); co.location = (cx, cy, 1); sc.camera = co
l = bpy.data.lights.new('l', 'AREA'); l.size = .25; l.energy = 5.5; l.color = (1, .95, .88); lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo); lo.location = (cx - .55, cy + .35, .5); lo.rotation_euler = (Vector((cx, cy, 0)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.85, .9, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .45
px = 1500; sc.render.resolution_x = px if WW >= HH else int(px * WW / HH); sc.render.resolution_y = int(px * HH / WW) if WW >= HH else px; sc.render.filepath = out; print('built', round(time.time() - t0, 1)); bpy.ops.render.render(write_still=True); print('done', round(time.time() - t0, 1))
