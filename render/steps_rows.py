# Every stitch halfway through a row, seen by the one who knits it: finished stitches of this row on the right needle, the
# next one in blue on the left needle. On even rows the back of the work faces her, as in her hands.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from steps_finish import *; import steps as S0
# what the front looks like: 1 knit, 0 purl; c counted from the right edge (same rules as PAT in page.html)
RULE = dict(
    garter=lambda r, c: r % 2, stock=lambda r, c: 1, rib1=lambda r, c: c % 2 == 0, rib2=lambda r, c: c % 4 < 2, rib3=lambda r, c: c % 6 < 3,
    seed=lambda r, c: (r + c) % 2, moss2=lambda r, c: (c % 4 < 2) == ((r - 1) % 4 < 2), check=lambda r, c: (c % 8 < 4) == ((r - 1) % 8 < 4),
    twill=lambda r, c: (c + ((r - 1) % 8) // 2) % 4 < 2, cable=lambda r, c: r % 2 if c < 3 else (c - 3) % 8 > 1)
FR = dict(cx=0., cy=-21.5, w=101.)
def halfway(pat, q, n=13, pitch=9.7, base=0, want=None, rows=10, side=None, gap=2.2, open_=0., split=None):
    """row q of a stitch under way. want: what the next stitch is (1 knit, 0 purl). side: where the yarn is ('back' or 'front')"""
    k = RULE[pat]; big = 240; face = lambda r, j: int(bool(k(r + big, base + (n - 1 - j if q % 2 else j)))) ^ (0 if q % 2 else 1)     # rows below the first repeat go on in the same way
    now = [face(q, j) for j in range(n)]; mid = (n + 1) // 2
    if split is not None: b = split
    else: b = min((abs(j - mid) + (0 if want is None or now[j - 1] == want else 3), j) for j in range(3, n - 2) if now[j - 1] != now[j] or len(set(now)) == 1)[1]
    x = (np.arange(n) - (n - 1) / 2) * pitch; x = x - x[b - 1:b + 1].mean() * .55; xs = [v - gap - open_ if j < b else v + gap + open_ for j, v in enumerate(x)]
    L = Needle((xs[b - 1], -.6, 0), .13, 0., xs[b - 1] + 7.6, -120); R_ = Needle((xs[b], 3.6, 3.6), -.15, .05, xs[b] - 8.6, 120); lo = rows; cols = [(v, L, lo, 10.6) if j < b else (v, R_, lo + 1, 10.4) for j, v in enumerate(xs)]; c = Cloth(cols, 1, rows)
    T = np.array([[1 if face(q - (lo + 1 - r), j) else -1 for j in range(n)] for r in range(lo + 3)], float); steady = np.array([len(set(T[max(0, lo - 5):lo, j])) == 1 for j in range(n)]); mixed = len(set(map(tuple, T[lo - 3:lo]))) == 1 and len(set(T[lo])) > 1
    Y = np.array([c.yc(r) for r in range(lo + 3)]); Z = np.tile(c.z, (lo + 3, 1)) + T * (1.25 if mixed else .35); fade = np.clip((lo - np.arange(lo + 3)) / 4., 0, 1)[:, None]; fade = fade * fade * (3 - 2 * fade); f = Free(np.array(xs) * (1 - fade) + x * fade, Y, Z, T, pitch); P = []      # the gap between the needles closes further down
    # draw every row; the next stitch is blue and waits on the left needle
    for r in range(lo + 2):
        run = []
        for j in range(n):
            if r > c.live[j]: P += strands(run); run = []; continue
            if (r, j) == (lo, b - 1): P += strands(run); run = []; continue
            run.append((f.on_needle(r, j, c.need[j]) if r == c.live[j] else f.loop(r, j), CORAL if r == lo + 1 else CREAM))
        P += strands(run)
    path = f.on_needle(lo, b - 1, L); m = 1 if T[lo, b - 1] > 0 else 5; P += [(smooth(path[:m + 2]), CREAM), (smooth(path[m:-m]), GREY), (smooth(path[-m - 2:]), CREAM)]
    e = f.loop(lo + 1, b)[0]; side = side or ('back' if now[b - 1] else 'front'); g = xs[b] - 6.4
    if side == 'back': tail = [e + V(.9, -.25, 0), e, V(g - .4, e[1] + 4.6, -4.8), V(g - .6, -4.6, -8.2), V(g + 1.2, 5.5, -9.4), V(g + 5.4, 16, -8.6), V(g + 12, 28, -6.5), V(g + 20, 42, -5)]
    else: tail = [e + V(.9, -.25, 0), e, V(g + .4, e[1] + 3.2, 4.6), V(g + .8, -7.0, 10.4), V(g + 2.2, 1.0, 13.8), V(g + 4.6, 11, 14.2), V(g + 9.0, 24, 11), V(g + 14.5, 42, 7)]
    P.append((smooth(tail), CORAL)); return dict(needles=[L, R_], yarns=P, frame=FR, note=None, arrow=None, b=b, x=xs)
def rowpic(pat, n, q, **kw):
    @step('row_' + pat, n)
    def f(): return halfway(pat, q, **kw)
for a in (('garter', 1, 9), ('stock', 1, 9), ('stock', 2, 10), ('rib1', 1, 9), ('rib2', 1, 9), ('rib3', 1, 9), ('seed', 1, 9), ('moss2', 1, 11), ('moss2', 2, 12), ('check', 1, 13), ('check', 2, 15), ('twill', 1, 11), ('twill', 2, 12), ('cable', 1, 5), ('cable', 2, 6)): rowpic(*a, **(dict(want=1) if a[:2] == ('cable', 1) else dict(want=0) if a[0] not in ('garter', 'stock') else {}))
# taking the yarn from the back to the front and home again, between the tips
def moving(want, side, arrow=None): s = halfway('rib2', 9, want=want, side=side, open_=2.6); s['arrow'] = arrow and arrow(s['x'][s['b']] - 6.4); return s
@step('move', 1)
def move1(): return moving(0, 'back', lambda g: [(g + 3.4, 9, -8), (g - 1.6, 1.5, -4), (g - 2.2, -6.5, 6), (g + 3.0, -11.5, 14), (g + 9.5, -7.5, 16)])
@step('move', 2)
def move2(): return moving(0, 'front')
@step('move', 3)
def move3(): return moving(1, 'front', lambda g: [(g + 6.4, 10, 14), (g + 3.0, -1.5, 13), (g - 1.6, -5.6, 6), (g - 5.0, -.5, -4), (g - 4.6, 10.5, -9)])
@step('move', 4)
def move4(): return moving(1, 'back')

if __name__ == '__main__' and sys.argv[1] == 'sketch':
    from PIL import Image
    names = sys.argv[2].split(','); L = [(n, i) for n in names for i in range(1, 9) if (n, i) in STEPS]; T = []
    for k in L: sketch(STEPS[k](), '/tmp/_s5.png', 520); T.append(Image.open('/tmp/_s5.png').copy())
    w, h = T[0].size; C = int(sys.argv[4]) if len(sys.argv) > 4 else 4; o = Image.new('RGB', (C * (w + 8), ((len(T) + C - 1) // C) * (h + 8)), (90, 90, 90)); [o.paste(t, ((i % C) * (w + 8), (i // C) * (h + 8))) for i, t in enumerate(T)]; o.save(sys.argv[3]); print(L)
if __name__ == '__main__' and sys.argv[1] == 'render':
    import time; t0 = time.time(); name, n, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]; render(STEPS[(name, n)](), out, 'draft' in sys.argv[5:]); print('DONE', name, n, round(time.time() - t0, 1), 's')
