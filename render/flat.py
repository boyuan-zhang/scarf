# The fabric of every stitch lying flat, in white wool, cut so that the page can lay it end to end: left edge, repeat, right edge.
#   python flat.py <folder> [stitch ...]   -> <folder>/flat-<stitch>.npz and flat.json
import sys, os, math, time, json
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lib as L, yarn as Y
from lib import *
OUTP = sys.argv[1]; pats = sys.argv[2:] or list(Y.FAB); PX = 36; ROWS = 16         # pixels a stitch, rows in the tile
#            left edge, repeat, right edge (stitches)
CUT = dict(garter=(3, 8, 3), stock=(3, 8, 3), rib1=(4, 8, 4), rib2=(4, 8, 4), rib3=(6, 6, 6), cable=(3, 8, 5), brioche=(4, 8, 4), check=(8, 8, 8), twill=(4, 8, 4), seed=(4, 8, 5), moss2=(4, 8, 4), mesh=(3, 8, 3))
def render(p):
    t0 = time.time(); el, m, er = CUT[p]; n = el + m + er; f = Y.FAB[p]; rows = ROWS // 2 if p == 'brioche' else ROWS; extra = 8; R = rows + 2 * extra; a, b = .1 / f['sts'], .1 / f['rows']; fab = Y.fabric(p, n, R, seed=4, wob=0.); W = fab['W']; sx = n * a / W
    w, h = int(round((n + 2) * PX)), int(round(rows * b / a * PX)); sc = L.start(w, h, 128); wool = Wool(); wool.DOWN = 1500; y0 = extra * b
    for k, (P, row) in enumerate(Y.strands(fab)):
        q = P * np.array([sx, 1, 1]) - np.array([0, y0, 0]); q[..., 2] += .004; wool.yarn(q, fab['rho'], row, N=np.broadcast_to(np.array([0, 0, 1.]), q.shape), per=1.1, seed=5 + k)
    c = bpy.data.cameras.new('C'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = (n + 2) * a; o = link(bpy.data.objects.new('C', c)); o.location = (n * a / 2, rows * b / 2, 1); sc.camera = o; d = Vector((.72, -.62, -.70)); sun(d, 2.7, 6, (1, 1, 1)); L.world((1, 1, 1), .78)
    L.LOOKS = 8; res = L.pictures(wool, f'{OUTP}/fl', False); np.savez_compressed(f'{OUTP}/flat-{p}.npz', wool=res['wool'].astype(np.float16), ids=res['ids']); print('DONE', p, n, 'st', rows, 'rows', (w, h), round(time.time() - t0, 1), 's', flush=True); return dict(cut=[el, m, er], rows=ROWS, step=2 if p == 'brioche' else 1, first=extra + 1, size=[w, h])
if __name__ == '__main__':
    os.makedirs(OUTP, exist_ok=True); jf = OUTP + '/flat.json'; J = json.load(open(jf)) if os.path.exists(jf) else {}
    for p in pats: J[p] = render(p); json.dump(J, open(jf, 'w'))
