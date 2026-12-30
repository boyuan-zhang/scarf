# After the last row: a fringe, and hiding the yarn ends. Same yarn and light as steps.py.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from steps_ends import *; import steps as S0
RT = 1.62                                                       # one strand of a tassel is a little thinner than the knitting yarn
def turned(P): return np.asarray(P, float) * [-1, -1, 1]        # half a turn in the plane: the bound-off edge comes to the bottom
def edge(xs, top=-3.6):
    """the finished end of a scarf, edge down"""
    L = Needle((0, top, 0), .0, .0, -200, 200); c, Y, _ = bindbase(L, L, ((), (), xs), top); return [(turned(P), col) for P, col in Y]
def bundle(path, col, spread=1.02, k=4, seed=3, drift=1.6):
    """k strands side by side along one path; towards their free ends they wander apart"""
    P = smooth(path, .6); N = frame(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; M = np.cross(T, N); g = np.random.default_rng(seed); s = np.linspace(0, 1, len(P)); loose = np.clip(np.abs(s - .5) * 2 - .55, 0, 1) / .45; out = []
    for i in range(k):
        a = i * 2 * np.pi / k + .6; r = RT * spread * (1.42 if k == 4 else 1.2); w = g.normal(0, 1, 4); Q = P + r * (np.cos(a) * N + np.sin(a) * M); Q[:, 0] += loose ** 1.5 * drift * (w[0] + .6 * np.sin(s * 23 + w[1])); Q[:, 2] += loose ** 1.5 * drift * .5 * w[2]; cut = max(1, int(abs(w[3]) * 3)); out.append((smooth(Q[cut:-cut:3], .5), col, RT))
    return out
def tied(x, col, seed, low=-66):
    """pulled tight"""
    q = [V(x - 5.5, low, 1.5), V(x - 4.2, -34, 3), V(x - 2.6, -18, 5.6), V(x - 2.0, -9.6, 6.4), V(x - 1.8, -4.4, .6), V(x - 1.8, 1.2, -5.6), V(x - 1.6, 6.8, -3.6), V(x - 2.0, 9.4, 1.2), V(x - 3.6, 6.4, 5.8), V(x - 5.2, .6, 6.6), V(x - 4.4, -5.2, 3.6), V(x, -8.0, 1.6)]; return bundle(q + [V(2 * x - p[0], p[1], p[2]) for p in q[-2::-1]], col, seed=seed, spread=.86)
FF = dict(cx=0., cy=-13.5, w=92.); XE = tuple(np.arange(-55, 56, 11.))
@step('fringe', 1)
def fringe1():
    q = [V(-7, -66, -6), V(-5.5, -34, -6), V(-3.6, -12, -7), V(-3.0, 1, -7.4), V(-2.6, 7.6, -4.6), V(-2.4, 10.4, .6), V(-4.6, 8.4, 6.4), V(-9.0, -1, 8.4), V(-11.4, -12, 9.4), V(-8.0, -21.6, 10.0), V(0, -25.0, 10.2)]
    return dict(needles=[], yarns=edge(XE) + tied(-28, CREAM, 5) + bundle(q + [p * [-1, 1, 1] for p in q[-2::-1]], CORAL, seed=2), frame=FF, note=None, arrow=[(0, -9, 12), (4.5, -14, 14), (9.5, -23, 14), (12, -37, 10)])
@step('fringe', 2)
def fringe2():
    q = [V(-8, -66, 4), V(-6.4, -40, 8), V(-4.2, -26, 11.6), V(-3.2, -17.5, 10.0), V(-2.8, -11.0, 2.0), V(-2.6, -3.0, -6.0), V(-2.6, 5.0, -6.6), V(-2.4, 10.4, .2), V(-4.8, 8.2, 6.2), V(-8.6, -1, 7.8), V(-9.8, -11, 7.0), V(-6.8, -18.6, 5.2), V(0, -21.6, 4.6)]
    return dict(needles=[], yarns=edge(XE) + tied(-28, CREAM, 5) + bundle(q + [p * [-1, 1, 1] for p in q[-2::-1]], CORAL, seed=2), frame=FF, note=None, arrow=[(10.5, -27, 10), (11.5, -35, 8), (12.0, -45, 6)])
@step('fringe', 3)
def fringe3(): return dict(needles=[], yarns=edge(XE) + tied(-28, CREAM, 5) + tied(0, CORAL, 2) + tied(28, CREAM, 7), frame=FF, note=None, arrow=None)

# ---------------------------------------------------------------- hiding the end of the yarn on the back
class Back:
    """the back of plain knitting with its left edge in view: rows of little bars, and where they sit"""
    def __init__(s, n=9, R=14, x0=-20., y0=-52.): s.f = Free(np.tile(x0 + A * np.arange(n), (R, 1)), np.tile((y0 + B * np.arange(R))[:, None], (1, n)), np.zeros((R, n)), -np.ones((R, n))); s.R, s.n, s.x0, s.y0 = R, n, x0, y0
    def cloth(s):
        T = []
        for r in range(s.R):
            p = np.vstack([s.f.loop(r, c) for c in range(s.n)]); e = p[0]; up = r % 2 == 0; q = np.array([e + V(-2.4, 1.2, .2), e + V(-3.4, 3.6, .4), e + V(-2.6, 6.2, .2)]) if up else np.array([e + V(-2.2, -1.0, .2)]); T.append((smooth(np.vstack([q[::-1], p])), CREAM))
        return T
    def under(s, r, c, side=0.):
        """points that slip below the bars of row r at column c and come up again between two rows"""
        x, y = s.x0 + A * c + side, s.y0 + B * r; return [V(x + .3, y - 1.5, 3.7), V(x, y + 1.1, 1.0), V(x - .1, y + 3.3, -.8), V(x, y + 5.3, 1.2)]
FW = dict(cx=-1., cy=-9., w=74.)
def darning(eye, tip):
    """a blunt steel needle with a long eye; eye and tip are the two ends"""
    def make(L_):
        steel = L_.mat('steel', (.80, .81, .83), .24, .5, metal=1.); eye_, tip_ = np.array(eye, float), np.array(tip, float); d = tip_ - eye_; ln = np.linalg.norm(d); d /= ln; side = np.cross(d, [0, 0, 1.]); side /= np.linalg.norm(side); t = np.linspace(0, 1, 60); a = np.linspace(0, 2 * np.pi, 41)
        L_.tube(np.array([eye_ + d * (8.2 + (ln - 8.2) * u) for u in t]) * .001, np.array([1.12 * min(1, .34 + (1 - u) * 5.5) for u in t]) * .001, steel, 24)
        L_.tube(np.array([eye_ + d * (4.4 - 4.6 * np.cos(q)) + side * 1.75 * np.sin(q) for q in a]) * .001, np.full(41, .00058), steel, 14)
    return make
@step('weave', 1)
def weave1():
    b = Back(); up = [q for r in range(3, 6) for q in b.under(r, .5)]; eye, tip = (-14.4, -1.5, 5.2), (-13.0, 19.5, 1.6)
    p = [V(-17, -38.2, -4), V(-26.5, -38.4, -2.6), V(-30.8, -36.4, .8), V(-28.0, -33.6, 4.2), V(-21.0, -32.0, 4.6), *up, V(-14.6, -4.6, 3.6), V(-14.4, 1.0, 3.4), V(-14.2, 3.6, 6.2), V(-13.0, 1.6, 8.6), V(-11.2, -4.6, 7.0), V(-9.6, -11.6, 5.4), V(-9.4, -17.6, 4.8)]
    return dict(needles=[], more=darning(eye, tip), yarns=b.cloth() + [(smooth(p), CORAL)], frame=FW, note=None, arrow=[(-22, -6, 4), (-22.6, 2, 4), (-21.4, 10, 4), (-18.6, 17, 4)])
@step('weave', 2)
def weave2():
    b = Back(); up = [q for r in range(3, 8) for q in b.under(r, .5)]; dn = [q for r in (7, 6) for q in b.under(r, 1.5)[::-1]]
    p = [V(-17, -38.2, -4), V(-26.5, -38.4, -2.6), V(-30.8, -36.4, .8), V(-28.0, -33.6, 4.2), V(-21.0, -32.0, 4.6), *up, V(-13.4, 10.6, 4.4), V(-9.4, 13.8, 4.8), V(-5.2, 11.4, 4.4), *dn, V(-3.4, -8.6, 4.4)]
    return dict(needles=[], yarns=b.cloth() + [(smooth(p), CORAL)], frame=FW, note=None, arrow=None)

if __name__ == '__main__' and sys.argv[1] == 'sketch':
    from PIL import Image
    names = sys.argv[2].split(','); L = [(n, i) for n in names for i in range(1, 9) if (n, i) in STEPS]; T = []
    for k in L: sketch(STEPS[k](), '/tmp/_s4.png'); T.append(Image.open('/tmp/_s4.png').copy())
    w, h = T[0].size; o = Image.new('RGB', (3 * (w + 8), ((len(T) + 2) // 3) * (h + 8)), (90, 90, 90)); [o.paste(t, ((i % 3) * (w + 8), (i // 3) * (h + 8))) for i, t in enumerate(T)]; o.save(sys.argv[3]); print(L)
if __name__ == '__main__' and sys.argv[1] == 'render':
    import time; t0 = time.time(); name, n, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]; render(STEPS[(name, n)](), out, 'draft' in sys.argv[5:]); print('DONE', name, n, round(time.time() - t0, 1), 's')
