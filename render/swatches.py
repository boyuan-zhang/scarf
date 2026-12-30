# Close views of every stitch, front and back, to hold the real knitting against.   python swatches.py <folder for the pictures> [stitch ...]
import sys, os, math, time
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lib as L, yarn as Y
from lib import *
from PIL import Image
OUTP = sys.argv[1]; pats = sys.argv[2:] or list(Y.FAB); OAT = np.array([.80, .70, .56]) ** 1.15
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
for p in pats:
    for side in ('front', 'back'):
        t0 = time.time(); sc = L.start(720, 720, 96); wool = Wool(); wool.DOWN = 2300; S_ = .058; near = dict(rib1=2, rib2=4, rib3=6, cable=8, brioche=2, check=8, twill=4, moss2=4, mesh=2).get(p, 1); f = Y.FAB[p]; n = max(near * 2, int(math.ceil(.078 * f['sts'] / .1 / near)) * near); n += (1 - n % 2 if p == 'seed' else 0) + (8 if p == 'cable' else 0); R = int(.084 * f['rows'] / .1); fab = Y.fabric(p, n, R, seed=4); W, H = fab['W'], fab['L']
        for k, (P, row) in enumerate(Y.strands(fab)):
            q = P - np.array([W / 2, H / 2, 0]); q[..., 2] += .0022 * np.sin(q[..., 0] * 60 + 1) * np.sin(q[..., 1] * 45)
            if side == 'back': q = q * np.array([-1, 1, -1])
            q[..., 2] += .004; wool.yarn(q, fab['rho'], 1, N=np.broadcast_to(np.array([0, 0, 1.]), q.shape), per=1.15, seed=5 + k)
        g0 = mesh('floor', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)]); g0.data.materials.append(mat('floor', (.45, .39, .31), 1, 0)); c = bpy.data.cameras.new('C'); c.type = 'ORTHO'; c.ortho_scale = S_; o = link(bpy.data.objects.new('C', c)); o.location = (0, 0, 1); sc.camera = o
        d = Vector((.80, -.55, -.62)); sun(d, 2.9, 5, (1, .955, .89)); room('lythwood_room', .72, math.radians(150), .22, (.97, .99, 1.02)); sc.render.film_transparent = False; pic = shoot(f'{OUTDIR}/sw.exr', False)[..., :3]; lum = pic @ np.array([.3, .59, .11]); o_ = (pic * .35 + lum[..., None] * .65) * 1.34 * OAT; o_ = np.where(o_ < .72, o_, .72 + .28 * (1 - np.exp(-(o_ - .72) / .28))); Image.fromarray((srgb(o_) * 255 + .5).astype(np.uint8)).save(f'{OUTP}/swatch-{p}-{side}.webp', quality=70, method=6); print(p, side, n, R, round(time.time() - t0, 1), 's', os.path.getsize(f'{OUTP}/swatch-{p}-{side}.webp') // 1024, 'KB', flush=True)
