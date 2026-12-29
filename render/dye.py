# Puts colours on a rendered picture, the same way the page does. python dye.py <npz> <room npz> out.png '#hex,#hex' [stripe style]
import sys, numpy as np
from PIL import Image
f, room, out, cols = sys.argv[1:5]; style = sys.argv[5] if len(sys.argv) > 5 else 'even'; stripe = int(sys.argv[6]) if len(sys.argv) > 6 else 20
z = np.load(f); rm = np.load(room)['room'] if room != '-' else z['room']; w = z['wool']; ids = np.rint(z['id'][..., 0]).astype(int); al = w[..., 3:4].clip(0, 1); C = [np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2 for c in cols.split(',')]
R = int(ids[ids < 1000].max()) if (ids < 1000).any() else 1
def row(r):
    n = len(C)
    if n == 1: return C[0]
    if style == 'even': return C[(r - 1) // stripe % n]
    if style == 'thin': q = (r - 1) % (stripe + 6 * (n - 1)); return C[0] if q < stripe else C[1 + (q - stripe) // 6]
    if style == 'ends': e = min(r - 1, R - r); return C[1 + (e // stripe) % (n - 1)] if e < stripe * 3 and (e // stripe) % 2 == 0 else C[0]
    return C[min(n - 1, (r - 1) * n // R)]
lut = np.zeros((1100, 3)); lut[1:R + 1] = [row(r) for r in range(1, R + 1)]; lut[1000:1003] = [C[i % len(C)] for i in range(3)]
def calm(a):   # drop specks: each place takes the number most of its neighbours have
    n = np.stack([np.roll(np.roll(a, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)]); c = (n[:, None] == n[None]).sum(0); return np.take_along_axis(n, c.argmax(0)[None], 0)[0]
ids0 = ids; ids = np.where(ids > 0, calm(np.where(ids > 0, ids, 0)), 0); ids = np.where((ids == 0) & (ids0 > 0), ids0, ids)
h = ids > 0; I = ids.copy()   # spread the numbers outwards under the loose fibres
for _ in range(14):
    m = I == 0
    if not m.any(): break
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): q = np.roll(I, s, ax); k = (I == 0) & (q > 0); I[k] = q[k]
col = lut[I]; light = w[..., :3] / .8; lum = (C[0] @ np.array([.3, .59, .11])); o = rm * (1 - al) + light * col + light * .010
o = np.clip(o, 0, None); o = np.where(o < .6, o, .6 + .4 * (1 - np.exp(-(o - .6) / .4))); s = np.where(o <= .0031308, 12.92 * o, 1.055 * np.maximum(o, 1e-6) ** (1 / 2.4) - .055); Image.fromarray((s.clip(0, 1) * 255).astype('uint8')).save(out, quality=93); print(out, 'rows seen', R, 'light max', round(float(np.percentile(light[al[..., 0] > .9], 99.5)), 2))
