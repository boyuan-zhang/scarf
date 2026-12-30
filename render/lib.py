import math, sys
import numpy as np, bpy
from mathutils import Vector
import os; HERE = os.path.dirname(os.path.abspath(__file__)); OUTDIR = os.environ.get('SCARF_OUT', '/tmp/scarf/r3d/out'); os.makedirs(OUTDIR, exist_ok=True); sys.path.insert(0, HERE); import yarn as Y
sm = Y.sm; TAU = 2 * np.pi; sc = None

def start(rx, ry, spp):
    global sc, LOOKS
    LOOKS = 12 if spp > 60 else 4
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for d in pr.devices: d.use = True
    c = sc.cycles; c.device = 'GPU'; sc.render.use_persistent_data = True; c.samples = spp; c.use_denoising = True; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = 7; c.diffuse_bounces = 5; c.adaptive_threshold = .008; c.use_adaptive_sampling = True
    sc.cycles_curves.shape = 'THICK'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = rx, ry, 100; return sc

def link(o): sc.collection.objects.link(o); return o
def mesh(name, v, f, uv=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], [tuple(map(int, q)) for q in f]); me.update()
    if uv is not None:
        l = me.uv_layers.new(name='UV'); idx = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return link(bpy.data.objects.new(name, me))
def grid(name, P, m, uv=False, smooth=True):
    J, I, _ = P.shape; f = [(j * I + i, j * I + i + 1, (j + 1) * I + i + 1, (j + 1) * I + i) for j in range(J - 1) for i in range(I - 1)]; q = None
    if uv: q = np.stack(np.meshgrid(np.linspace(0, 1, J), np.linspace(0, 1, I), indexing='ij')[::-1], 2).reshape(-1, 2)
    o = mesh(name, P.reshape(-1, 3), f, q, smooth); o.data.materials.append(m); return o

def mat(name, color=(.8, .8, .8), rough=.7, spec=.3, sheen=0, metal=0, sss=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; i = b.inputs; i['Base Color'].default_value = (*color, 1); i['Roughness'].default_value = rough; i['Specular IOR Level'].default_value = spec; i['Metallic'].default_value = metal
    if sheen: i['Sheen Weight'].default_value = sheen; i['Sheen Roughness'].default_value = .5
    if sss: i['Subsurface Weight'].default_value = sss; i['Subsurface Radius'].default_value = (.004, .003, .002); i['Subsurface Scale'].default_value = 1
    return m
def nodes(m): t = m.node_tree; return t.nodes, t.links, t.nodes['Principled BSDF']
def noise(n, l, scale, detail=6, dist=0, stretch=None, rough=.55):
    c = n.new('ShaderNodeTexCoord'); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Distortion'].default_value = dist; t.inputs['Roughness'].default_value = rough
    if stretch: mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; l.new(c.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], t.inputs['Vector'])
    else: l.new(c.outputs['Object'], t.inputs['Vector'])
    return t
def ramp(n, l, src, stops):
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]: q = e.new(p); q.color = (*c, 1)
    l.new(src, r.inputs['Fac']); return r
def bump(n, l, b, h, strength, dist, prev=None):
    u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value = strength; u.inputs['Distance'].default_value = dist; l.new(h, u.inputs['Height'])
    if prev: l.new(prev.outputs['Normal'], u.inputs['Normal'])
    l.new(u.outputs['Normal'], b.inputs['Normal']); return u
def plaster(name, a, b_, rough=.9, scale=3.2, relief=.0016, fine=.0003):
    """limewash or stone: slow clouds of tone, trowel relief, a fine grain"""
    m = mat(name, a, rough, .2); n, l, b = nodes(m); t = noise(n, l, scale, 9, .9); r = ramp(n, l, t.outputs['Fac'], [(.3, b_), (.52, tuple((x + y) / 2 for x, y in zip(a, b_))), (.72, a)]); l.new(r.outputs['Color'], b.inputs['Base Color'])
    t2 = noise(n, l, scale * 5, 7, .6); u = bump(n, l, b, t2.outputs['Fac'], .5, relief); t3 = noise(n, l, 900, 3); bump(n, l, b, t3.outputs['Fac'], .35, fine, u); return m
def wood(name, a, b_, along=(1, 14, 14), scale=9, rough=.42):
    m = mat(name, a, rough, .35); n, l, b = nodes(m); t = noise(n, l, scale, 7, 1.1, along); f = noise(n, l, scale * 9, 3, 0, (along[0] * .5, along[1], along[2])); r = ramp(n, l, t.outputs['Fac'], [(.32, b_), (.68, a)]); x = n.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs['Fac'].default_value = .35
    g = ramp(n, l, f.outputs['Fac'], [(.35, (.72, .68, .62)), (.6, (1, 1, 1))]); l.new(r.outputs['Color'], x.inputs['Color1']); l.new(g.outputs['Color'], x.inputs['Color2']); l.new(x.outputs['Color'], b.inputs['Base Color']); bump(n, l, b, f.outputs['Fac'], .25, .0002); return m
def weave(name, color, pitch=.0011, rough=.95, vary=.12):
    """plain-woven linen"""
    m = mat(name, color, rough, .15, sheen=.2); n, l, b = nodes(m); c = n.new('ShaderNodeTexCoord'); hs = []
    for ax in 'XY':
        w = n.new('ShaderNodeTexWave'); w.bands_direction = ax; w.inputs['Scale'].default_value = TAU / (20 * pitch) / 1.0; w.inputs['Distortion'].default_value = 1.6; w.inputs['Detail'].default_value = 2; w.inputs['Detail Scale'].default_value = .5; l.new(c.outputs['UV'], w.inputs['Vector']); hs.append(w.outputs['Fac'])
    a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; l.new(hs[0], a.inputs[0]); l.new(hs[1], a.inputs[1]); bump(n, l, b, a.outputs[0], .6, .0005); s = noise(n, l, 60, 5, 0, (1, 9, 9)); r = ramp(n, l, s.outputs['Fac'], [(.3, tuple(x * (1 - vary) for x in color)), (.7, tuple(min(1, x * (1 + vary * .6)) for x in color))]); l.new(r.outputs['Color'], b.inputs['Base Color']); return m

SCANS = os.path.expanduser('~/Library/Caches/scarf/ph/')
def scan(name, size, gain=1., tint=(1, 1, 1), grey=0., rot=0., bump_=1., rough=None, coords='Object', shift=(0, 0)):
    """a material scanned from the real thing (Poly Haven, CC0). size: metres one tile covers"""
    m = mat(name, (.8, .8, .8), .7, .3); n, l, b = nodes(m); c = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size, 1 / size, 1 / size); mp.inputs['Rotation'].default_value = rot if isinstance(rot, tuple) else (0, 0, rot); mp.inputs['Location'].default_value = (*shift, 0); l.new(c.outputs[coords], mp.inputs['Vector'])
    def tex(k, raw):
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{SCANS}{name}_{k}.jpg', check_existing=True); t.interpolation = 'Cubic'; l.new(mp.outputs['Vector'], t.inputs['Vector'])
        if raw: t.image.colorspace_settings.name = 'Non-Color'
        return t
    d = tex('Diffuse', False); h = n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = 1 - grey; h.inputs['Value'].default_value = gain; l.new(d.outputs['Color'], h.inputs['Color']); x = n.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs['Fac'].default_value = 1; x.inputs['Color2'].default_value = (*tint, 1); l.new(h.outputs['Color'], x.inputs['Color1']); l.new(x.outputs['Color'], b.inputs['Base Color'])
    q = tex('nor_gl', True); nm = n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump_; l.new(q.outputs['Color'], nm.inputs['Color']); l.new(nm.outputs['Normal'], b.inputs['Normal'])
    if rough is None: r = tex('Rough', True); l.new(r.outputs['Color'], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough
    return m
def room(name, strength, turn=0., sat=.30, tint=(1, 1, 1)):
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; e = n.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{SCANS}{name}.hdr'); c = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, turn); l.new(c.outputs['Generated'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], e.inputs['Vector']); h = n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; l.new(e.outputs['Color'], h.inputs['Color']); x = n.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs['Fac'].default_value = 1; x.inputs['Color2'].default_value = (*tint, 1); l.new(h.outputs['Color'], x.inputs['Color1']); l.new(x.outputs['Color'], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = strength

def aim(o, loc, target): o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def area(loc, target, size, power, color=(1, 1, 1), size_y=None):
    li = bpy.data.lights.new('L', 'AREA'); li.energy = power; li.color = color; li.size = size
    if size_y: li.shape = 'RECTANGLE'; li.size_y = size_y
    return aim(link(bpy.data.objects.new('L', li)), loc, target)
def sun(direction, strength, angle, color=(1, .93, .82)):
    li = bpy.data.lights.new('S', 'SUN'); li.energy = strength; li.angle = math.radians(angle); li.color = color; o = link(bpy.data.objects.new('S', li)); o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler(); return o
def world(color, strength):
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*color, 1); b.inputs[1].default_value = strength
def camera(loc, target, lens, fstop=None, focus=None, shift=(0, 0)):
    c = bpy.data.cameras.new('C'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 30; c.shift_x, c.shift_y = shift; c.clip_start = .01
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus) - Vector(loc)).length
    o = aim(link(bpy.data.objects.new('C', c)), loc, target); sc.camera = o; return o
def window(direction, centre, dist=1.7, pane=(.30, .36), n=(2, 3), bar=.03, reach=2.6, spin=0, dark=None):
    """a window between the sun and the table, so the light falls in panes"""
    d = Vector(direction).normalized(); o = Vector(centre) - d * dist; q = d.to_track_quat('-Z', 'Y'); X, Yv = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); c, s = math.cos(spin), math.sin(spin); X, Yv = X * c + Yv * s, Yv * c - X * s
    dark = dark or mat('frame', (.03, .03, .03), 1); w, h = n[0] * pane[0] + (n[0] - 1) * bar, n[1] * pane[1] + (n[1] - 1) * bar; rects = [(-reach, -w / 2, -reach, reach), (w / 2, reach, -reach, reach), (-w / 2, w / 2, h / 2, reach), (-w / 2, w / 2, -reach, -h / 2)]
    for i in range(1, n[0]): x = -w / 2 + i * pane[0] + (i - .5) * bar; rects.append((x - bar / 2, x + bar / 2, -h / 2, h / 2))
    for i in range(1, n[1]): y = -h / 2 + i * pane[1] + (i - .5) * bar; rects.append((-w / 2, w / 2, y - bar / 2, y + bar / 2))
    for a, b, e, f in rects:
        ob = mesh('win', [o + X * a + Yv * e, o + X * b + Yv * e, o + X * b + Yv * f, o + X * a + Yv * f], [(0, 1, 2, 3)], smooth=False); ob.data.materials.append(dark); ob.visible_camera = False; ob.visible_diffuse = False; ob.visible_glossy = False

def tube(pts, radii, m, sides=16, name='tube'):
    pts = np.asarray(pts, float); n = len(pts); t = np.gradient(pts, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; up = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0]); v = []; nr = np.cross(t[0], up); nr /= np.linalg.norm(nr)
    for i in range(n):
        nr = nr - t[i] * nr.dot(t[i]); nr /= np.linalg.norm(nr) + 1e-9; b = np.cross(t[i], nr); a = TAU * np.arange(sides) / sides; v.append(pts[i] + radii[i] * (np.cos(a)[:, None] * nr + np.sin(a)[:, None] * b))
    f = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(n - 1) for k in range(sides)]; f += [tuple(range(sides))[::-1], tuple((n - 1) * sides + k for k in range(sides))]
    o = mesh(name, np.concatenate(v), f); o.data.materials.append(m); return o
def box(size, loc, m, bevel=.0012, rot=(0, 0, 0)):
    x, y, z = [s / 2 for s in size]; o = mesh('box', [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], smooth=False); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m); b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; return o
def wave(x, y, seed, octaves=3, scale=1.):
    r = np.random.default_rng(seed); out = 0; amp = 1
    for o in range(octaves):
        for _ in range(3): a = r.uniform(0, TAU); f = scale * 1.7 ** o * r.uniform(.7, 1.3); out = out + amp * np.sin((np.cos(a) * x + np.sin(a) * y) * f + r.uniform(0, TAU))
        amp *= .5
    return out / 5

# ---------------------------------------------------------------- wool
def norm(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def resample(P, step):
    """even, smooth points along each path [S, K, 3] -> [S, M, 3]"""
    P = np.asarray(P, float); S, K, _ = P.shape; d = np.linalg.norm(np.diff(P, axis=1), axis=2); L = np.concatenate([np.zeros((S, 1)), np.cumsum(d, 1)], 1); M = max(4, int(round(L[:, -1].mean() / step)) + 1); out = np.zeros((S, M, 3)); T = np.gradient(P, axis=1) / np.maximum(np.gradient(L, axis=1), 1e-9)[..., None]
    for i in range(S):
        q = np.linspace(0, L[i, -1], M); k = np.clip(np.searchsorted(L[i], q, side='right') - 1, 0, K - 2); h = np.maximum(L[i, k + 1] - L[i, k], 1e-9); t = ((q - L[i, k]) / h)[:, None]; h = h[:, None]
        out[i] = (2 * t ** 3 - 3 * t ** 2 + 1) * P[i, k] + (t ** 3 - 2 * t ** 2 + t) * h * T[i, k] + (3 * t ** 2 - 2 * t ** 3) * P[i, k + 1] + (t ** 3 - t ** 2) * h * T[i, k + 1]
    return out
class Wool:
    """every woollen curve, with the number of the row (or ball) it belongs to.
    A yarn is four twisted plies (solid, darker), wrapped in a coat of single fibres that follow the twist, with loose down standing off it."""
    COAT, DOWN = 7000, 6500        # fibres per metre of visible yarn
    def __init__(s):
        s.objs = []; s.n = 0; s.hairs = 0
        def fibre(name, lo, hi, rough, spec, sheen):
            m = mat(name, (.8, .8, .8), rough, spec, sheen=sheen); n, l, b = nodes(m); h = n.new('ShaderNodeHairInfo'); r = ramp(n, l, h.outputs['Random'], [(0, (lo,) * 3), (1, (hi,) * 3)]); t = noise(n, l, 260, 4); r2 = ramp(n, l, t.outputs['Fac'], [(.30, (.86,) * 3), (.70, (1.04,) * 3)]); x = n.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs['Fac'].default_value = 1; l.new(r.outputs['Color'], x.inputs['Color1']); l.new(r2.outputs['Color'], x.inputs['Color2']); l.new(x.outputs['Color'], b.inputs['Base Color']); return m
        s.core = fibre('core', .46, .60, 1, 0, 0); s.coat = fibre('coat', .60, .96, .62, .22, .25); s.down = fibre('down', .70, .97, .55, .25, .3); s.m = s.core
        f = bpy.data.materials.new('id'); f.use_nodes = True; nt = f.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rid'; e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs['Fac'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs[0]); s.f = f
    def curves(s, P, rad, rid, m, fuzz=False):
        S, K, _ = P.shape
        if not S: return
        h = bpy.data.hair_curves.new('w'); h.add_curves([K] * S); h.points.foreach_set('position', P.astype(np.float32).ravel()); r = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); r.data.foreach_set('value', np.broadcast_to(rad, (S, K)).astype(np.float32).ravel())
        a = h.attributes.new('rid', 'FLOAT', 'CURVE'); a.data.foreach_set('value', np.broadcast_to(rid, S).astype(np.float32)); h.materials.append(m); h.set_types(type='CATMULL_ROM'); o = link(bpy.data.objects.new('w', h)); s.objs.append((o, fuzz)); s.n += S * K; s.hairs += S if fuzz else 0; return o
    def yarn(s, P, rho, rid, N=None, per=1., keep=None, seed=1, plies=4, pitch=.0072):
        g = np.random.default_rng(seed); S, K, _ = P.shape; rid = np.broadcast_to(np.asarray(rid, float), S); T = norm(np.gradient(P, axis=1)); N = np.broadcast_to(np.array([0, 0, 1.]), P.shape) if N is None else N; n1 = norm(N - (N * T).sum(2, keepdims=True) * T); n2 = np.cross(T, n1)
        d = np.linalg.norm(np.diff(P, axis=1), axis=2); L = np.concatenate([np.zeros((S, 1)), np.cumsum(d, 1)], 1)
        # spun by hand and wheel: thicker and thinner stretches, a twist that is never quite even
        ph = g.uniform(0, TAU, (S, 6)); w = L * 1000; thick = 1 + .065 * np.sin(w / 11 + ph[:, :1]) + .045 * np.sin(w / 4.3 + ph[:, 1:2]); turn = L / pitch * TAU + .55 * np.sin(w / 19 + ph[:, 2:3]) + .3 * np.sin(w / 6.7 + ph[:, 3:4]) + g.uniform(0, TAU, (S, 1)); C, O = [], []
        for q in range(plies):
            a = turn + q * TAU / plies; o = np.cos(a)[..., None] * n1 + np.sin(a)[..., None] * n2; C.append(P + (rho * thick)[..., None] * .52 * o); O.append(o)
        C, O = np.stack(C, 1), np.stack(O, 1); rp = rho * .50 * thick; s.curves(C.reshape(-1, K, 3), np.repeat(rp[:, None], plies, 1).reshape(-1, K) * .95, np.repeat(rid, plies), s.core)
        if not per: return
        seg = np.concatenate([d, d[:, -1:]], 1) * (1. if keep is None else keep); tot = seg.sum()
        if tot <= 0: return
        cum = np.cumsum(seg.ravel())
        def pick(n): i = np.searchsorted(cum, g.uniform(0, cum[-1], n)); i = np.minimum(i, S * K - 1); return i // K, i % K
        TC = norm(np.gradient(C, axis=2)); M1 = norm(O - (O * TC).sum(3, keepdims=True) * TC); M2 = np.cross(TC, M1); mean = d.mean()
        def along(A, si, qi, kf): kf = np.clip(kf, 0, K - 1.001); k = kf.astype(int); f = (kf - k)[..., None]; return A[si, qi, k] * (1 - f) + A[si, qi, k + 1] * f
        # the coat: fibres that lie along the plies
        n = int(tot * s.COAT * per); si, ki = pick(n); qi = g.integers(0, plies, n); J = 6; span = g.uniform(.0035, .0100, n) / mean; u = np.linspace(-.5, .5, J)[:, None]; kf = ki + g.random(n) + u * span; S2, Q2 = np.broadcast_to(si, kf.shape), np.broadcast_to(qi, kf.shape)
        fi = g.uniform(-1.9, 1.9, n) + u * 2 * g.normal(0, .42, n); lift = .985 + .06 * g.random(n) + (2 * u) ** 2 * g.uniform(0, .20, n) ** 1.5; r = along(np.repeat(rp[:, None, :, None], plies, 1), S2, Q2, kf)[..., 0]; p = along(C, S2, Q2, kf) + (r * lift)[..., None] * (np.cos(fi)[..., None] * along(M1, S2, Q2, kf) + np.sin(fi)[..., None] * along(M2, S2, Q2, kf)); taper = np.array([.55, .9, 1, 1, .9, .5])[:, None]
        s.curves(p.transpose(1, 0, 2), (g.uniform(.000026, .000044, n) * taper).T, rid[si], s.coat, True)
        # the down: loose, curly, finer
        n = int(tot * s.DOWN * per); si, ki = pick(n); ki = np.clip(ki, 1, K - 2); qi = g.integers(0, plies, n); a = g.uniform(-1.7, 1.7, n)[:, None]; o = np.cos(a) * M1[si, qi, ki] + np.sin(a) * M2[si, qi, ki]; t = TC[si, qi, ki] * np.where(g.random(n) < .5, -1, 1)[:, None]; b = np.cross(o, t); Ln = np.minimum(g.lognormal(-5.85, .52, n), .0110)[:, None]; up = g.random(n)[:, None] ** 1.25 * 1.35; curl = g.normal(0, .5, (n, 1)); p = C[si, qi, ki] + o * rp[si, ki][:, None] * .9; pts = [p]; dr = t + o * up + b * curl * .3
        for i in range(6): dr = norm(dr); p = p + dr * Ln / 6; pts.append(p); dr = dr + b * curl * .34 - o * .10 * up + g.normal(0, .17, (n, 3))
        s.curves(np.stack(pts, 1), np.linspace(1, .45, 7)[None] * g.uniform(.000017, .000028, (n, 1)), rid[si], s.down, True)

class Surf:
    """the middle surface of the scarf: P[j, i], j along the length at distances s, i across"""
    def __init__(q, P, s=None):
        q.P = P = np.asarray(P, float); d = np.linalg.norm(np.diff(P[:, P.shape[1] // 2], axis=0), axis=1); q.s = np.concatenate([[0], np.cumsum(d)]) if s is None else s; dj = np.gradient(P, axis=0); di = np.gradient(P, axis=1); N = np.cross(di, dj); q.N = N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-12); q.L = q.s[-1]
    def at(q, y, u):
        J, I, _ = q.P.shape; yj = np.interp(y, q.s, np.arange(J)); yj = np.where(y > q.L, J - 1 + (y - q.L) / (q.s[-1] - q.s[-2]), np.where(y < 0, y / (q.s[1] - q.s[0]), yj)); j = np.clip(yj.astype(int), 0, J - 2); a = (yj - j)[..., None]; ui = u * (I - 1); i = np.clip(ui.astype(int), 0, I - 2); b = (ui - i)[..., None]
        def lerp(G): return (G[j, i] * (1 - b) + G[j, i + 1] * b) * (1 - a) + (G[j + 1, i] * (1 - b) + G[j + 1, i + 1] * b) * a
        N = lerp(q.N); return lerp(q.P), N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9)

def stitches(pat, W):
    """how many stitches make this width, respecting the repeat"""
    n = int(round(W * Y.FAB[pat]['sts'] / .1)); near = dict(rib1=2, rib2=4, rib3=6, cable=8, brioche=2, check=8, twill=4, moss2=4, mesh=2).get(pat, 1); n = max(near, int(round(n / near)) * near); return n + (1 - n % 2 if pat == 'seed' else 0)

def knit(wool, pat, surf, W, cam, per=70, seed=5, flip=False):
    """knit the whole scarf on the surface. Returns rows, and which places the camera sees"""
    n = stitches(pat, W); f = Y.FAB[pat]; R = int(round(surf.L / (.1 / f['rows']))); fab = Y.fabric(pat, n, R, seed=seed); ky = surf.L / fab['L']; cp = np.array(cam.location)
    # what the camera can see, from the smooth surface
    J = max(80, int(surf.L / .006)); I = 15; yy, uu = np.meshgrid(np.linspace(0, surf.L, J), np.linspace(.01, .99, I), indexing='ij'); pr = []
    for z in (.0026, -.0026): p, nn = surf.at(yy, uu); pr.append(p + nn * z)
    tmp = grid('tmp', np.concatenate([surf.P + surf.N * .0022]), wool.m); tmp2 = grid('tmp2', surf.P - surf.N * .0022, wool.m); hide = [o for o in sc.objects if o not in (tmp, tmp2)]; was = [o.hide_viewport for o in hide]
    for o in hide: o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); see = np.zeros((J, I), bool)
    for p in pr:
        for a in range(J):
            for b in range(I):
                if see[a, b]: continue
                d = cp - p[a, b]; L = np.linalg.norm(d); d = d / L; see[a, b] = not sc.ray_cast(dg, Vector(p[a, b] + d * .0012), Vector(d), distance=L)[0]
    for o, w in zip(hide, was): o.hide_viewport = w
    for o in (tmp, tmp2): bpy.data.objects.remove(o)
    g = see.copy()
    for _ in range(1): g[1:] |= g[:-1].copy(); g[:-1] |= g[1:].copy(); g[:, 1:] |= g[:, :-1].copy(); g[:, :-1] |= g[:, 1:].copy()
    for k, (P, row) in enumerate(Y.strands(fab)):
        x, y, z = P[..., 0] / fab['W'], P[..., 1] * ky, P[..., 2]
        if flip: x = 1 - x
        p, nn = surf.at(y, x); q = p + nn * z[..., None]; keep = g[np.clip((y / surf.L * (J - 1)).round().astype(int), 0, J - 1), np.clip((x * (I - 1)).round().astype(int), 0, I - 1)]; wool.yarn(q, fab['rho'], row, N=nn, per=per, keep=keep, seed=11 + k)
    return fab, R

def tassels(wool, edge, out, up, rid, rho, length=.075, seed=3, floor=None, gravity=None, every=.0082, per=60, stiff=.72, keepout=None):
    """fringe: bundles of four folded strands, each drawn through the edge with a knot. edge [K,3] points along the edge"""
    g = np.random.default_rng(seed); d = np.linalg.norm(np.diff(edge, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(d)]); n = int(s[-1] // every); paths = []; knots = []
    for i in range(n):
        a = (i + .5) * s[-1] / n; j = min(np.searchsorted(s, a) - 1, len(edge) - 2); j = max(j, 0); f = (a - s[j]) / d[j]; p0 = edge[j] * (1 - f) + edge[j + 1] * f; o = out[j] * (1 - f) + out[j + 1] * f; o = o / np.linalg.norm(o); u = up[j] * (1 - f) + up[j + 1] * f; ac = (edge[j + 1] - edge[j]) / d[j]; lean = g.normal(0, .10); sway = g.normal(0, .5); kn = p0 + o * .0052
        for q in range(6):
            off = (q % 3 - 1) * .0021; lay = (q // 3 - .5) * .0026; pts = [p0 - o * .0030 + ac * off * 1.5 + u * (lay * 1.5), p0 + o * .0012 + ac * off * 1.3 + u * lay * 1.7, kn + ac * off * .55 + u * lay * .8]; p = pts[-1].copy(); dr = o + ac * (lean + off * 60 + g.normal(0, .07)) + u * lay * 25; L = length * g.uniform(.9, 1.06); N = 13; cur = g.normal(0, .035)
            for k in range(N):
                dr = dr / np.linalg.norm(dr); p = p + dr * L / N
                if gravity is not None: dr = dr + np.array(gravity) * (1 - stiff)
                dr = dr + ac * (cur + .02 * sway * np.cos(k * .7)) + g.normal(0, .018, 3)
                if floor is not None:
                    fl = floor(p) + rho * (1.05 + 1.6 * ((q * 7 + i * 3) % 5) / 5)
                    if p[2] < fl: p[2] = fl; dr[2] = max(dr[2], 0) * .2
                if keepout is not None: p = keepout(p, rho)
                pts.append(p.copy())
            paths.append(pts)
        th = np.linspace(0, TAU * 1.15, 16); knots.append(kn + np.outer(np.cos(th), ac) * .0036 + np.outer(np.sin(th), u) * .0034 + np.outer(th / TAU - .5, o) * .0022)
    wool.yarn(resample(np.array(paths), .0008), rho * .95, rid, per=per, seed=seed + 7); wool.yarn(resample(np.array(knots), .0007), rho * .90, rid, per=per, seed=seed + 9)

def ball(wool, c, R, rid, rho=.00118, seed=3, spin=0., per=1., tail=None, cam=None):
    """a hand-wound ball: many narrow bands, each laid across the last"""
    g = np.random.default_rng(seed); P, c = [], np.array(c, float); bands = 58
    for b in range(bands):
        N = norm(g.normal(0, 1, 3)); U = norm(np.cross(N, [.13, .21, .97])); V = np.cross(N, U); w = g.integers(5, 9); d0 = g.normal(0, .16); lift = .925 + .0013 * b
        for k in range(w):
            d = np.clip(d0 + (k - w / 2) * rho * 2.02 / R + g.normal(0, .006), -.9, .9); th = np.linspace(0, TAU, int(TAU * R / .0009)); sway = .010 * np.sin(th * 2 + g.uniform(0, 6)) + .006 * np.sin(th * 5 + g.uniform(0, 6)); dd = d + sway; rr = np.sqrt(1 - dd * dd); P.append((R * (lift + g.normal(0, .0022) + .004 * np.sin(th * 3 + g.uniform(0, 6))))[:, None] * (dd[:, None] * N + rr[:, None] * (np.cos(th)[:, None] * U + np.sin(th)[:, None] * V)))
    P = np.array(P); far = np.linalg.norm(P, axis=2) / R; P = P + c; view = None
    if cam is not None:
        e = norm(np.array(cam.location) - c); q = P - c; front = (q @ e) > -.12 * R; grid_ = {}; cell = rho * 1.6; keys = np.round(np.stack([q @ norm(np.cross(e, [0, 0, 1.])), q @ norm(np.cross(e, np.cross(e, [0, 0, 1.])))], 2) / cell).astype(int); depth = q @ e; flat = (keys[..., 0] + 500) * 1000 + keys[..., 1] + 500; top = np.full(1000 * 1001 + 1000, -9.); np.maximum.at(top, flat.ravel(), depth.ravel()); view = front & (depth > top[flat] - rho * 2.6)
    wool.yarn(P, rho, rid, N=norm(P - c), per=per, keep=view, seed=seed); n = 40; v, f = [], []
    for i in range(n + 1):
        for j in range(2 * n): a, q = math.pi * i / n, math.pi * j / n; v.append((c[0] + R * .90 * math.sin(a) * math.cos(q), c[1] + R * .90 * math.sin(a) * math.sin(q), c[2] + R * .90 * math.cos(a)))
    for i in range(n):
        for j in range(2 * n): f.append((i * 2 * n + j, (i + 1) * 2 * n + j, (i + 1) * 2 * n + (j + 1) % (2 * n), i * 2 * n + (j + 1) % (2 * n)))
    core = mesh('core', v, f); core.data.materials.append(mat('inside', (.35, .35, .35), 1, 0)); at = core.data.attributes.new('rid', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.full(len(v), rid, np.float32)); wool.objs.append((core, False))
    if tail is not None: wool.yarn(resample(np.array([tail]), .0008), rho, rid, per=per, seed=seed + 1)

# ---------------------------------------------------------------- pictures
def grab(name):
    im = bpy.data.images.load(name); w, h = im.size; a = np.zeros(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1]
def shoot(path, transparent):
    r = sc.render; r.film_transparent = transparent; f = r.image_settings; f.file_format = 'OPEN_EXR'; f.color_mode = 'RGBA'; f.color_depth = '32'; r.filepath = path; bpy.ops.render.render(write_still=True); return grab(path)
LOOKS = 12
def pictures(wool, out, room=True):
    ws = [o for o, _ in wool.objs]; others = [o for o in sc.objects if o.type in ('MESH', 'FONT', 'CURVE') and o not in ws]; res = {}
    if room:
        for o in ws: o.visible_camera = False
        res['room'] = shoot(out + '_room.exr', False)[..., :3]
        for o in ws: o.visible_camera = True
    for o in others: o.is_holdout = True
    res['wool'] = shoot(out + '_wool.exr', True)
    for o, fz in wool.objs:
        if fz: o.hide_render = True
        else: o.data.materials.clear(); o.data.materials.append(wool.f)
    sc.render.use_motion_blur = False; c = sc.cycles; c.use_denoising = False; c.samples = 1; c.use_adaptive_sampling = False; c.pixel_filter_type = 'BOX'; c.filter_width = .01; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0; d = sc.camera.data.dof.use_dof; sc.camera.data.dof.use_dof = False
    for o in sc.objects:
        if o.type == 'LIGHT': o.hide_render = True
    res['id'] = shoot(out + '_id.exr', True)[..., 0].round().astype(np.uint16); sc.camera.data.dof.use_dof = d
    # which rows share a pixel: several looks through slightly different points of the pixel and of the lens
    c.filter_width = 1.15; many = []
    for q in range(LOOKS): c.seed = 11 + q; many.append(shoot(out + '_id.exr', True)[..., 0].round().astype(np.uint16))
    res['ids'] = np.array(many); return res
