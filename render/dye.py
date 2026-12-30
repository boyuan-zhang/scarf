# Puts colours on a rendered picture, the same way the page does, only finer.   python dye.py <npz> <room npz or -> out.jpg '#hex,#hex' [stripe style] [rows]
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tone import GAIN, BALANCE
f, room, out, cols = sys.argv[1:5]; style = sys.argv[5] if len(sys.argv) > 5 else 'even'; stripe = int(sys.argv[6]) if len(sys.argv) > 6 else 20
z = np.load(f); rm = (np.load(room)['room'] if room != '-' else z['room']).astype(np.float32); w = z['wool'].astype(np.float32); al = w[..., 3:4].clip(0, 1); sc = os.path.basename(f).split('-')[0]; g_ = GAIN[sc] * np.array(BALANCE[sc], np.float32); rm = rm * g_; ids = z['ids'].astype(int); C = [np.where((v := np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])) <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4) for c in cols.split(',')]; n = len(C)
R = int(ids[ids < 1000].max()) if (ids < 1000).any() else 1
def row(r):
    if n == 1: return 0
    if style == 'even': return (r - 1) // stripe % n
    if style == 'thin': q = (r - 1) % (stripe + 6 * (2 * n - 3)); j = (q - stripe) // 6; return 0 if q < stripe or j % 2 else 1 + j // 2
    if style == 'ends': e = min(r - 1, R - r); return 1 + (e // stripe) % (n - 1) if e < stripe * 3 and (e // stripe) % 2 == 0 else 0
    return min(n - 1, (r - 1) * n // R)
lut = np.zeros((1100, 3)); have = np.zeros(1100)
for r in range(1, R + 1): lut[r] = C[row(r)]; have[r] = 1
for i in range(3): lut[1000 + i] = C[i % n]; have[1000 + i] = 1
num = lut[ids].sum(0); den = have[ids].sum(0)[..., None]     # mean colour of everything seen through the pixel
for _ in range(16):                                          # loose fibres past the edge take the colour next to them
    m = den[..., 0] == 0
    if not m.any(): break
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): q, d = np.roll(num, s, ax), np.roll(den, s, ax); k = (den[..., 0] == 0) & (d[..., 0] > 0); num[k] = q[k]; den[k] = d[k]
col = num / np.maximum(den, 1); light = w[..., :3] / .8 * g_; lum = light @ np.array([.3, .59, .11]); light = (light * .38 + lum[..., None] * .62) * 1.155; mean = C[0] @ np.array([.3, .59, .11]); o = rm * (1 - al) + light * (col + .013 * (1 - mean)); o = np.clip(o, 0, None); o = np.where(o < .72, o, .72 + .28 * (1 - np.exp(-(o - .72) / .28)))
g = np.random.default_rng(1).normal(0, .0065, o.shape[:2])[..., None]; s = np.where(o <= .0031308, 12.92 * o, 1.055 * np.maximum(o, 1e-6) ** (1 / 2.4) - .055) + g; Image.fromarray((s.clip(0, 1) * 255 + .5).astype('uint8')).save(out, quality=94); print(out, 'rows', R, 'light max', round(float(np.percentile(lum[al[..., 0] > .9], 99.5)), 2))
