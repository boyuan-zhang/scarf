# What the knitting screen is made of besides the fabric: a ball of yarn turning once round, and a bamboo needle with loops on it.
#   python hands.py ball|needle <folder>
import sys, os, math, time
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lib as L, yarn as Y
from lib import *
WHAT, OUTP = sys.argv[1:3]; os.makedirs(OUTP, exist_ok=True)
def turn(axis, a):
    k = norm(np.array(axis, float)); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def ortho(w, x, y): c = bpy.data.cameras.new('C'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = w; o = link(bpy.data.objects.new('C', c)); o.location = (x, y, 1); sc_().camera = o; return o
def sc_(): return bpy.context.scene
def light(): sun(Vector((.62, -.70, -.62)), 2.7, 7, (1, 1, 1)); L.world((1, 1, 1), .72)
if WHAT == 'ball':
    N, PXS, R, rho = 30, 336, .036, .00150; g = np.random.default_rng(3); P0 = []
    for b in range(62):
        n = norm(g.normal(0, 1, 3)); u = norm(np.cross(n, [.13, .21, .97])); v = np.cross(n, u); w = g.integers(6, 10); d0 = g.normal(0, .15); up = .915 + .0014 * b
        for k in range(w):
            d = np.clip(d0 + (k - w / 2) * rho * 2.0 / R + g.normal(0, .006), -.9, .9); th = np.linspace(0, TAU, int(TAU * R / .0010)); dd = d + .010 * np.sin(th * 2 + g.uniform(0, 6)); rr = np.sqrt(1 - dd * dd); P0.append((R * (up + g.normal(0, .002) + .004 * np.sin(th * 3 + g.uniform(0, 6))))[:, None] * (dd[:, None] * n + rr[:, None] * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v)))
    P0 = np.array(P0); t0 = time.time()
    for i in range(N):
        out = f'{OUTP}/ball-{i:02d}.npz'
        if os.path.exists(out): continue
        L.start(PXS, PXS, 96); wool = Wool(); wool.DOWN = 3000; P = P0 @ turn((1, .30, .12), i / N * TAU).T; q = P; key = np.round(q[..., :2] / (rho * 1.6)).astype(int) + 400; flat = key[..., 0] * 1000 + key[..., 1]; top = np.full(1000 * 1000, -9.); np.maximum.at(top, flat.ravel(), q[..., 2].ravel()); see = (q[..., 2] > -.12 * R) & (q[..., 2] > top[flat] - rho * 2.6)
        wool.yarn(P, rho, 1, N=norm(P), per=1.1, keep=see, seed=3); ortho(2 * R * 1.09, 0, 0); light(); s = sc_().render; s.image_settings.file_format = 'OPEN_EXR'; im = shoot(f'{OUTP}/b.exr', True); np.savez_compressed(out, w=im.astype(np.float16)); print('DONE ball', i, round(time.time() - t0), 's', flush=True)
else:
    A, r, rho = .0100, .0088, .00262; LOOPS = 12
    def loops():
        P = []
        for k in range(LOOPS + 2):
            x = (k - .5) * A; p = np.array([(x - .16 * A, -.0220, -.0006), (x - .22 * A, -.0150, -.0040), (x - .25 * A, -.0040, -(r + rho) * .96), (x - .16 * A, .0062, -(r + rho) * .62), (x - .02 * A, r + rho * .92, .0004), (x + .13 * A, .0068, (r + rho) * .60), (x + .22 * A, -.0034, (r + rho) * .97), (x + .22 * A, -.0140, .0062), (x + .15 * A, -.0220, .0030)]); P.append(p)
        return resample(np.array(P), .0008)
    def rod(m, x0, x1, knob=None):
        q = np.concatenate([np.linspace(x0, x1 - .034, 200), x1 - .034 * np.linspace(1, 0, 60)[1:]]); rad = r * np.clip((x1 - q) / .034, .04, 1) ** .60; o = [tube(np.stack([q, 0 * q, 0 * q], 1), rad, m, 48)]
        if knob: a = np.linspace(0, np.pi, 40); o.append(tube(np.stack([x0 - .002 - .0155 * np.cos(a), 0 * a, 0 * a], 1), .0155 * np.maximum(np.sin(a), .02), m, 48))
        return o
    def bamboo(): return L.scan('oak_veneer_01', .42, 1.85, (1., .925, .78), .10, rot=(0, 0, math.radians(90)), bump_=.3, rough=.36)
    H = .044; PXA = 36
    # the bare needle, knob to tip
    W = .60; L.start(int(W / A * PXA), int(H / A * PXA), 128); rod(bamboo(), .0175, W - .004, True); ortho(W, W / 2, -.002); light(); np.savez_compressed(f'{OUTP}/needle.npz', w=shoot(f'{OUTP}/n.exr', True).astype(np.float16))
    # twelve loops, and the shade they throw on the needle
    W = LOOPS * A; res = {}
    for name in ('bare', 'shade', 'loops'):
        L.start(LOOPS * PXA, int(H / A * PXA), 128); m = mat('rod', (.7, .7, .7), .5); R_ = rod(m, -.06, W + .12); wool = Wool(); wool.DOWN = 1500; ortho(W, W / 2, -.002); light()
        if name != 'bare': wool.yarn(loops(), rho, 1, per=1.1, seed=4)
        for o, _ in wool.objs: o.visible_camera = name == 'loops'
        if name == 'loops':
            for o in R_: o.is_holdout = True
        res[name] = shoot(f'{OUTP}/n.exr', True).astype(np.float16)
    np.savez_compressed(f'{OUTP}/loops.npz', **res); print('DONE needle')
