# fabric tiles, needle, loops and the turning ball -> small web pictures.   python pack_hands.py <folder with npz>
import sys, os, json, glob, numpy as np
from PIL import Image
src = os.path.expanduser(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__)); dst = here + '/../photos/'; W3 = np.array([.3, .59, .11], np.float32)
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def u8(x): return (srgb(x) * 255 + .5).astype(np.uint8)
def spread(v, have, steps):
    v, have = v.copy(), have.copy()
    for _ in range(steps):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): h2 = np.roll(have, s, ax); k = h2 & ~have; v[k] = np.roll(v, s, ax)[k]; have = have | k
    return v
def lum(w): a = w[..., 3].clip(0, 1); L = (w[..., :3] @ W3) / np.maximum(a, 1e-3) / .8; sure = a > .4; return np.where(sure, L, spread(np.where(sure, L, 0), sure, 12)), a
size = lambda f: os.path.getsize(dst + f) // 1024
J = json.load(open(src + '/flat.json')); out = {}
for p, j in J.items():
    z = np.load(f'{src}/flat-{p}.npz'); L, a = lum(z['wool'].astype(np.float32)); g = .74 / np.median(L[a > .95]); L = L * g; first = j['first']; many = np.where(z['ids'] > 0, z['ids'].astype(int) - first + 8, 0); N = len(many); best = np.zeros(a.shape, int); cnt = np.zeros_like(best); sec = np.zeros_like(best); c2 = np.zeros_like(best)
    for v in np.unique(many[many > 0]):
        n = (many == v).sum(0); up = n > cnt; mid = ~up & (n > c2); sec = np.where(up, best, np.where(mid, v, sec)); c2 = np.where(up, cnt, np.where(mid, n, c2)); best = np.where(up, v, best); cnt = np.where(up, n, cnt)
    best = spread(best, best > 0, 12); step = np.where((c2 > 0) & (sec > 0), np.rint(c2 / np.maximum(cnt + c2, 1) * 6), 0).astype(int); im = np.zeros(a.shape + (3,), np.uint8); im[..., 0] = best; im[..., 1] = np.where(step > 0, sec, best); im[..., 2] = step
    Image.fromarray(np.concatenate([u8(L / 1.35), (a * 255 + .5).astype(np.uint8)]), 'L').convert('RGB').save(f'{dst}flat-{p}.webp', quality=74, method=6); Image.fromarray(im).save(f'{dst}flat-{p}-r.webp', lossless=True, quality=100, method=6); h, w = a.shape; out[p] = dict(cut=j['cut'], rows=j['rows'], step=j['step'], size=[w, h]); print(p, (w, h), size(f'flat-{p}.webp'), '+', size(f'flat-{p}-r.webp'), 'KB')
json.dump(out, open(dst + 'flat.json', 'w'), separators=(',', ':'))
n = np.load(src + '/needle.npz')['w'].astype(np.float32); a = n[..., 3:4].clip(0, 1); c = n[..., :3] / np.maximum(a, 1e-3) * 1.12; Image.fromarray(np.concatenate([u8(c), (a * 255 + .5).astype(np.uint8)], 2), 'RGBA').save(dst + 'needle.webp', quality=84, method=6); print('needle', n.shape, size('needle.webp'), 'KB')
z = np.load(src + '/loops.npz'); L, a = lum(z['loops'].astype(np.float32)); b, s = z['bare'].astype(np.float32), z['shade'].astype(np.float32); sh = np.where(b[..., 3] > .5, (s[..., :3] @ W3) / np.maximum(b[..., :3] @ W3, 1e-3), 1).clip(0, 1); L *= .78 / np.median(L[a > .95]); Image.fromarray(np.concatenate([u8(L / 1.35), (a * 255 + .5).astype(np.uint8), (sh * 255 + .5).astype(np.uint8)]), 'L').convert('RGB').save(dst + 'loops.webp', quality=84, method=6); print('loops', a.shape, size('loops.webp'), 'KB')
F = sorted(glob.glob(src + '/ball-*.npz')); Ls = []; As = []
for f in F: L, a = lum(np.load(f)['w'].astype(np.float32)); Ls.append(L); As.append(a)
k = .72 / np.median(np.concatenate([l[a > .95] for l, a in zip(Ls, As)])); h, w = As[0].shape; sheet = np.zeros((h * 6, w * 5), np.uint8)
for i, L in enumerate(Ls): sheet[(i // 5) * h:(i // 5 + 1) * h, (i % 5) * w:(i % 5 + 1) * w] = u8(L * k / 1.35)
al = np.mean(As, 0); Image.fromarray(sheet, 'L').convert('RGB').save(dst + 'ball.webp', quality=70, method=6); Image.fromarray((al * 255 + .5).astype(np.uint8), 'L').convert('RGB').save(dst + 'ball-a.webp', quality=88, method=6); print('ball', len(F), sheet.shape, size('ball.webp'), '+', size('ball-a.webp'), 'KB')
