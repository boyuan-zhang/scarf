# Turns finished renders into small web pictures.   python pack.py <folder with npz> [scene ...]
#   <scene>.jpg          the room, once per scene
#   <scene>-<stitch>.webp      light on white wool (top half) and how much wool covers each pixel (bottom half)
#   <scene>-<stitch>-r.webp    which row a pixel belongs to; where two rows share a pixel, the second row and the share
import sys, os, json, glob, numpy as np
from PIL import Image
src = os.path.expanduser(sys.argv[1]); only = sys.argv[2:]; here = os.path.dirname(os.path.abspath(__file__)); dst = here + '/../photos'; os.makedirs(dst, exist_ok=True); TOP = 1.35
GAIN = dict(fold=1.20, rail=1.12, gift=1.22, neck=1.14); BALANCE = dict(fold=(.965, 1., 1.055), rail=(.985, 1., 1.02), gift=(.975, 1., 1.04), neck=(.985, 1., 1.02))   # printed a little lighter and less yellow
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def u8(x): return (srgb(x) * 255 + .5).astype(np.uint8)
def spread(v, have, steps):
    v = v.copy(); have = have.copy()
    for _ in range(steps):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): h2 = np.roll(have, s, ax); k = h2 & ~have; v[k] = np.roll(v, s, ax)[k]; have = have | k
    return v
rf = dst + '/rows.json'; rows = json.load(open(rf)) if os.path.exists(rf) else {}
for f in sorted(glob.glob(src + '/*-*.npz')):
    name = os.path.basename(f)[:-4]
    if '_' in name or '.part' in name: continue
    scene, pat = name.split('-'); scene, pat = (pat, None) if scene == 'room' else (scene, pat)
    if only and scene not in only: continue
    g = GAIN[scene] * np.array(BALANCE[scene], np.float32); new = scene + '2'; name = f'{new}-{pat}'; out = f'{dst}/{new}.jpg' if pat is None else f'{dst}/{name}.webp'   # second edition, next to the first until all of it is there
    if os.path.exists(out) and os.path.getmtime(out) > max(os.path.getmtime(f), os.path.getmtime(__file__)): continue
    z = np.load(f)
    if pat is None: r = z['room'].astype(np.float32) * g; r = np.where(r < .72, r, .72 + .28 * (1 - np.exp(-(r - .72) / .28))); Image.fromarray(u8(r)).save(out, quality=84, optimize=True, progressive=True); print(scene, 'room', os.path.getsize(out) // 1024, 'KB', flush=True); continue
    w = z['wool'].astype(np.float32); a = w[..., 3].clip(0, 1); L = w[..., :3] / np.maximum(a, 1e-3)[..., None] / .8 * g; sure = a > .4; L = spread(L, sure, 14) * (~sure)[..., None] + L * sure[..., None]; near = spread((a > .02).astype(np.uint8), a > .02, 14) > 0; L = np.where(near[..., None], L, L[sure].mean(0)); Image.fromarray(np.concatenate([u8(L / TOP), np.repeat((a * 255 + .5).astype(np.uint8)[..., None], 3, 2)])).save(out, quality=72, method=6)
    many = z['ids'].astype(np.int32); N = len(many); R = int(many[many < 1000].max()); srt = np.sort(np.where(many == 0, 5000, many), 0); best = np.zeros(srt.shape[1:], np.int32); cnt = np.zeros_like(best); sec = np.zeros_like(best); c2 = np.zeros_like(best); run = np.ones_like(best)
    def close(v, run, best, cnt, sec, c2): v = np.where(v == 5000, 0, v); run = np.where(v == 0, 0, run); up = run > cnt; s2 = np.where(up, best, np.where(run > c2, v, sec)); k2 = np.where(up, cnt, np.where(run > c2, run, c2)); return np.where(up, v, best), np.where(up, run, cnt), s2, k2
    for q in range(1, N): same = srt[q] == srt[q - 1]; b2 = close(srt[q - 1], np.where(same, 0, run), best, cnt, sec, c2); best, cnt, sec, c2 = b2; run = np.where(same, run + 1, 1)
    best, cnt, sec, c2 = close(srt[-1], run, best, cnt, sec, c2); have = best > 0; best = spread(best, have, 14); share = np.where((c2 > 0) & (sec > 0), c2 / np.maximum(cnt + c2, 1), 0); step = np.rint(share * 6).astype(int)   # 0 .. 3 sixths belong to the second row
    d = sec - best; step = np.where((np.abs(d) > 120) | (step == 0), 0, step); d = np.where(step > 0, d, 0); best = np.where(near, best, 0); im = np.zeros(a.shape + (3,), np.uint8); im[..., 0] = (best & 31) << 3 | 4; im[..., 1] = (best >> 5) << 3 | 4; im[..., 2] = np.where(near, (d + 128) & 255, 128); step = np.where(near, step, 0); im[..., 0] = (best & 31) << 3 | step; im[best == 0] = (0, 0, 128)
    Image.fromarray(im).save(f'{dst}/{name}-r.webp', lossless=True, quality=100, method=5); s = rows.setdefault(new, {}); s[pat] = R; s['size'] = [a.shape[1], a.shape[0]]; json.dump(rows, open(rf, 'w')); print(name, R, 'rows', os.path.getsize(out) // 1024, 'KB +', os.path.getsize(f'{dst}/{name}-r.webp') // 1024, 'KB', flush=True)
