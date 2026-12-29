# Turns finished renders into small web pictures: one room per scene, and for every stitch the light on white wool, how much wool
# covers each pixel, and which row of the scarf it is.   python pack.py <folder with npz> [scene ...]
import sys, os, json, glob, numpy as np
from PIL import Image
src = sys.argv[1]; only = sys.argv[2:]; here = os.path.dirname(os.path.abspath(__file__)); dst = here + '/../photos'; os.makedirs(dst, exist_ok=True); TOP = 1.35
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def u8(x): return (srgb(x) * 255 + .5).astype(np.uint8)
def shift(a, i, j): return np.roll(np.roll(a, i, 0), j, 1)
def calm(a):   # drop specks: each place takes the number most of its neighbours have
    n = np.stack([shift(a, i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); c = np.zeros(n.shape, np.int8)
    for q in range(9): c += (n == n[q])
    return np.take_along_axis(n, c.argmax(0)[None], 0)[0]
def spread(v, have, steps):   # fill outwards so nothing dark leaks in at the edges
    v = v.copy(); have = have.copy()
    for _ in range(steps):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
            h2 = np.roll(have, s, ax); k = h2 & ~have; v[k] = np.roll(v, s, ax)[k]; have = have | k
    return v
rf = dst + '/rows.json'; rows = json.load(open(rf)) if os.path.exists(rf) else {}
for f in sorted(glob.glob(src + '/*.npz')):
    name = os.path.basename(f)[:-4]
    if '_' in name: continue
    scene, pat = name.split('-')
    if only and scene not in only: continue
    if os.path.exists(f'{dst}/{name}.webp') and os.path.getmtime(f'{dst}/{name}.webp') > os.path.getmtime(f): continue
    z = np.load(f)
    if 'room' in z:
        r = np.where(z['room'] < .8, z['room'], .8 + .2 * (1 - np.exp(-(z['room'] - .8) / .2))); Image.fromarray(u8(r)).save(f'{dst}/{scene}.jpg', quality=84, optimize=True, progressive=True)
    w = z['wool']; a = w[..., 3].clip(0, 1); L = w[..., :3] / np.maximum(a, 1e-3)[..., None] / .8; L = spread(L, a > .5, 10) if True else L; L = np.where((a > .5)[..., None], w[..., :3] / np.maximum(a, 1e-3)[..., None] / .8, L)
    far = a <= 0; m = L[a > .5].mean(0); near = spread(np.ones_like(a), a > .02, 10) * 0 + 1; L = np.where((spread((a > .02).astype(float), a > .02, 10) < .5)[..., None], m, L); top = u8(L / TOP); bottom = np.repeat((a * 255 + .5).astype(np.uint8)[..., None], 3, 2); Image.fromarray(np.concatenate([top, bottom])).save(f'{dst}/{name}.webp', quality=74, method=6)
    ids = np.rint(z['id'][..., 0]).astype(int); R = int(ids[ids < 1000].max()); clean = calm(calm(np.where(ids > 0, ids, 0))); clean = np.where((clean == 0) & (ids > 0), ids, clean); clean = spread(clean, clean > 0, 12); clean = np.where(spread((a > .02).astype(int), a > .02, 2) > 0, clean, 0); code = np.where(clean >= 1000, clean - 1000 + 1000, clean); im = np.zeros(ids.shape + (3,), np.uint8); im[..., 0] = (code & 31) * 8 + 4; im[..., 1] = (code >> 5) * 8 + 4; im[code == 0] = 0; Image.fromarray(im).save(f'{dst}/{name}-r.webp', lossless=True, quality=100, method=6)
    rows.setdefault(scene, {})[pat] = R; json.dump(rows, open(rf, 'w')); print(name, R, 'rows', os.path.getsize(f'{dst}/{name}.webp') // 1024, 'KB +', os.path.getsize(f'{dst}/{name}-r.webp') // 1024, 'KB', flush=True)
