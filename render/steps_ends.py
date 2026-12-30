# The beginning and the end of a scarf: slip knot, simple cast-on, binding off. Same yarn, needles and light as steps.py.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from steps import *; import steps as S0
ZB = -31.4                                       # height of a strand lying on the paper
def flat(*q): return [V(x, y, ZB + z) for x, y, z in q]
RING = [(-14, -19.5, .0), (-1, -15.0, .0), (11.5, -10.5, 4.4), (17.5, 1.0, 4.4), (11.0, 13.5, 1.0), (-2.0, 17.0, .0), (-14.0, 9.5, .0), (-15.5, -4.0, 1.4), (-6.5, -14.2, 4.6)]
@step('knot', 1)
def knot1():
    p = flat((-40, -30, 0), (-28, -24, 0), *RING[:2], (11.5, -10.5, .6), (17.5, 1.0, .4), *RING[4:], (6, -20.5, 4.0), (18, -25, .6), (36, -26, 0), (75, -21, 0)); return dict(needles=[], yarns=[(smooth(p), CORAL)], frame=dict(cx=0, cy=-3.5, w=82.), note=None, arrow=[(15, -21, ZB), (9, -12, ZB), (4, -2, ZB), (1, 9, ZB), (-1, 21, ZB)])
@step('knot', 2)
def knot2():
    p = flat((-40, -30, 0), (-28, -24, 0), *RING, (4.0, -18.8, 4.2), (11.0, -17.0, 1.4), (12.4, -11.0, -.2), (8.0, -3.0, 1.6), (1.5, 7.0, 4.2), (-3.5, 17.0, 5.0), (-5.0, 27.0, 3.0), (1.5, 32.5, 1.6), (7.0, 26.5, 3.0), (6.8, 15.5, 5.2), (10.5, 5.5, 3.6), (16.0, -1.0, .2), (24.0, -8.0, 0), (38, -14, 0), (75, -16, 0)); return dict(needles=[], yarns=[(smooth(p), CORAL)], frame=dict(cx=0, cy=0., w=84.), note=None, arrow=None)
@step('knot', 3)
def knot3():
    N = Needle((0, 7.0, 0), -.10, .0, -27.0, 90); y = N.at(0)[1]
    # tail, once round both legs, over the tail, behind that band and up: the loop; and down again behind the band to the ball
    p = [V(-19, -52, 1), V(-15, -36, 1.2), V(-11.0, -23, 1.8), V(-6.0, -13.4, 4.4), V(0, -9.8, 6.2), V(5.4, -7.4, 5.0), V(7.8, -5.6, .4), V(4.4, -4.8, -4.8), V(-1.6, -5.4, -5.8), V(-7.0, -7.4, -3.4), V(-10.2, -11.2, 2.4), V(-8.2, -15.6, 7.4), V(-3.4, -18.4, 6.6), V(.2, -17.2, 2.4), V(-.4, -13.4, .4), V(-1.5, -8.6, -.2), V(-2.8, -2.0, -2.0), V(-3.6, y, -RW), V(-.8, y + RW, -.6), V(2.6, y + 3.4, 3.6), V(3.6, y - 1.0, RW), V(3.4, -2.8, 2.0), V(3.2, -8.8, .4), V(4.6, -15.6, -1.2), V(9.5, -24, -2), V(20, -34, -2), V(44, -40, -2), V(80, -42, -2)]
    return dict(needles=[N], yarns=[(smooth(p), CORAL)], frame=dict(cx=0, cy=-9., w=76.), note=None, arrow=None)

# ---------------------------------------------------------------- casting on: one twisted loop after another
def eloop(N, x, loose=1.):
    """a half hitch on the needle, from its right foot to its left foot. The strand that comes from the needle crosses in
    front of the leaving end: that is what locks the loop. The other way round it only lies on the needle and falls off."""
    y = N.at(x)[1]; f = y - 9.4 * loose; k = loose; return [V(x + 4.6 * k, f - .4, .6), V(x + .6 * k, f - 1.6, 2.9), V(x - 3.2 * k, f - .2, 2.2), V(x - 4.4 * k, f + 2.6, -1.2), V(x - 3.7 * k, y - .4, -RW * (.6 + .4 * k)), V(x - .9 * k, y + RW * (.7 + .3 * k), -.4), V(x + 2.7 * k, y + 2.6, RW * .75), V(x + 3.4 * k, y - 1.6, RW * (.6 + .4 * k)), V(x + 3.0 * k, f + 3.2, 3.0), V(x + 1.6 * k, f + .6, -.8), V(x - 1.0 * k, f - 1.2, -2.8), V(x - 4.6 * k, f - .9, -1.2)]
def castrow(N, xs):
    p = []
    for x in xs: p += eloop(N, x)
    return p
def tail_down(x, y): return [V(x + 5, y - 30, -3), V(x + 4.5, y - 16, -2.4), V(x + 5.2, y - 3, -1.4)]
@step('cast', 1)
def cast1():
    N = Needle((0, 6, 0), -.12, .0, -9.0, 90); xs = (34.5, 23.5, 12.5, 1.5); q = castrow(N, xs); f = q[-1]
    p = [*q[-2:], V(-9.5, f[1] - 1.8, .8), V(-18.5, f[1] - 1.0, 1.4), V(-28.0, f[1] + 3.0, 1.6), V(-34.5, 6.5, .8), V(-30.0, 15.5, 0), V(-20.5, 15.0, -.6), V(-16.6, 6.0, -1.4), V(-20.0, -3.0, -3.0), V(-26.0, -9.0, -3.6), V(-31.5, -19, -3), V(-36, -34, -3), V(-40, -60, -3)]
    return dict(needles=[N], yarns=[(smooth(tail_down(34.5, N.at(34.5)[1] - 9.4) + q), CREAM), (smooth(p), CORAL)], frame=dict(cx=-1., cy=-4., w=86.), note=None, arrow=[(-20, 19), (-14, 23), (-6, 22), (0, 17)])
@step('cast', 2)
def cast2():
    N = Needle((0, 6, 0), -.12, .0, -24.0, 90); xs = (34.5, 23.5, 12.5, 1.5); q = castrow(N, xs); e = eloop(N, -11.5, 1.42); p = [*q[-2:], *e, V(-24, -13.0, -.6), V(-31, -22, -2), V(-37, -38, -3), V(-41, -60, -3)]
    return dict(needles=[N], yarns=[(smooth(tail_down(34.5, N.at(34.5)[1] - 9.4) + q), CREAM), (smooth(p), CORAL)], frame=dict(cx=-1., cy=-4., w=86.), note=None, arrow=[(-24, -15), (-30, -24), (-35, -35)])
@step('cast', 3)
def cast3():
    N = Needle((0, 6, 0), -.10, .0, -39.0, 90); xs = (47, 36, 25, 14, 3, -8, -19); q = castrow(N, xs); e = eloop(N, -30); p = [*q[-2:], *e, V(-38, -9, -1), V(-43, -20, -2), V(-47, -36, -3), V(-49, -60, -3)]
    return dict(needles=[N], yarns=[(smooth(tail_down(47, N.at(47)[1] - 9.4) + q), CREAM), (smooth(p), CORAL)], frame=dict(cx=-1., cy=-3., w=100.), note=None, arrow=None)

# ---------------------------------------------------------------- binding off
def bound(c, r, k, stands=False):
    """a finished stitch laid over its left neighbour: the next link of the edge chain. stands: that neighbour is still on
    the needle, so the link has to pass in front of both its legs and behind it"""
    a, b = c.ends(r, k); f = np.array([5.0, 9.6, 8.6, 4.6]) if stands else np.array([1.0, 4.6, 5.2, 3.6]); g = 1. if stands else 0.; x, y = c.x[k], c.yc(r)[k] + .80 * H; z = c.z[k]; dx = c.x[k] - c.x[k - 1] if k else A
    return np.vstack([a, np.array([V(x - .9, y - 1.5 * H, z + .2), V(x - 2.9, y - .55 * H, z - .8), V(x - 4.2, y + 1.6, z - 3.4 - g), V(x - dx * .62, y + 3.2, z - 4.0 - g), V(x - dx - 1.6, y + 2.6, z - 2.2), V(x - dx - 3.2, y + 1.2, z + f[0]), V(x - dx * .84, y + 1.5, z + f[1]), V(x - 4.6, y + .2, z + f[2]), V(x + .4, y - 1.9, z + f[3]), V(x + 2.0, y - .80 * H, z + 1.6), V(x + .9, y - 1.5 * H, z + .2)]), b])
def bindcloth(L, R_, xs, top):
    """columns on the left needle, then those that have just been knitted, then the finished edge"""
    off = Needle((0, top, 0), .0, .0, -200, 200); return Cloth([(x, L, 5) for x in xs[0]] + [(x, R_, 6) for x in xs[1]] + [(x, off, 6, 9.6) for x in xs[2]], 1, 6)
def bindbase(L, R_, xs, top, own=(), blue=None):
    c = bindcloth(L, R_, xs, top); n0, n1 = len(xs[0]), len(xs[1]); tail = [(6, k) for k in range(n0 + n1, c.n)]; Y = c.build(skip=set(tail) | set(own)); 
    for r, k in tail: Y.append((smooth(bound(c, r, k, k == n0 + n1)), GREY if k == blue else CREAM))
    return c, Y, n0
def yarn_back(c, k, *q): e = c.end_left(6, k); return (smooth(tail_up(e, *q)), CORAL)
@step('bind', 1)
def bind1():
    L = Needle((-14.5, -4.8, 0), .27, .0, -11.0, -80); R_ = Needle((0, 4.2, 4.0), .15, .16, -18.5, 90); c, Y, n0 = bindbase(L, R_, ((-49, -38, -27), (-9.5, 2.5), (14.5, 25.5, 36.5)), -3.6, own={(6, 3), (6, 4)})
    Y += [(smooth(c.on_needle(6, 3)), CORAL), (smooth(c.on_needle(6, 4)), GREY), yarn_back(c, 3, (-17, -9, -6), (-18, 0, -8.5), (-17, 11, -8), (-14, 22, -6), (-9, 34, -4))]
    return dict(needles=[L, R_], yarns=Y, frame=dict(cx=-3., cy=-8., w=74.), note=None, arrow=[(4.5, 11.5), (0, 17.0), (-8, 17.5), (-15.5, 12.5), (-20, 4)])
@step('bind', 2)
def bind2():
    L = Needle((-14.5, 9.0, 10.4), .20, .02, 4.0, -80); R_ = Needle((0, 2.6, 2.0), .15, .12, -21.0, 90); c, Y, n0 = bindbase(L, R_, ((-49, -38, -27), (-9.0, 3.5), (15.5, 26.5, 37.5)), -5.0, own={(6, 3), (6, 4)}); a, b = c.ends(6, 4); x, y = c.x[4], c.yc(6)[4]
    lift = np.vstack([a, np.array([V(x - .9, y - .6 * H, 1.2), V(x - 3.0, y + .1 * H, -2.2), V(-3.2, .4, -6.6), V(-9.0, 7.0, -4.6), V(-11.2, L.at(-11.2)[1] + 1.0, 2.6), V(-9.2, L.at(-9.2)[1] + 5.0, 8.0), V(-5.4, L.at(-5.4)[1] + 3.6, L.at(0)[2] + 3.6), V(-3.2, L.at(-3.2)[1] - 2.6, L.at(0)[2] + 4.4), V(.4, .6, 10.6), V(x + .6, -5.6, 7.2), V(x + 1.6, y + .1 * H, 3.6), V(x + .9, y - .6 * H, 1.6)]), b])
    Y += [(smooth(c.on_needle(6, 3)), CORAL), (smooth(lift), GREY), yarn_back(c, 3, (-17, -10, -7), (-18, -1, -10), (-17, 11, -10), (-14, 22, -8), (-9, 34, -6))]
    return dict(needles=[L, R_], yarns=Y, frame=dict(cx=-3., cy=-8., w=74.), note=None, arrow=[(-7, 13.5), (-14, 14.5), (-22, 10.5), (-27.5, 2)])
@step('bind', 3)
def bind3():
    L = Needle((-14.5, -4.8, 0), .27, .0, -12.5, -80); R_ = Needle((0, 4.2, 4.0), .15, .16, -18.5, 90); c, Y, n0 = bindbase(L, R_, ((-50, -39, -28), (-9.0,), (2.6, 13.6, 24.6, 35.6)), -3.6, own={(6, 3)}, blue=4)
    Y += [(smooth(c.on_needle(6, 3)), CORAL), yarn_back(c, 3, (-17, -9, -6), (-18, 0, -8.5), (-17, 11, -8), (-14, 22, -6), (-9, 34, -4))]; return dict(needles=[L, R_], yarns=Y, frame=dict(cx=-3., cy=-8., w=74.), note=None, arrow=None)

if __name__ == '__main__' and sys.argv[1] == 'sketch':
    from PIL import Image
    names = sys.argv[2].split(','); L = [(n, i) for n in names for i in range(1, 9) if (n, i) in STEPS]; T = []
    for k in L: sketch(STEPS[k](), '/tmp/_s3.png'); T.append(Image.open('/tmp/_s3.png').copy())
    w, h = T[0].size; o = Image.new('RGB', (3 * (w + 8), ((len(T) + 2) // 3) * (h + 8)), (90, 90, 90)); [o.paste(t, ((i % 3) * (w + 8), (i // 3) * (h + 8))) for i, t in enumerate(T)]; o.save(sys.argv[3]); print(L)
if __name__ == '__main__' and sys.argv[1] == 'render':
    import time; t0 = time.time(); name, n, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]; render(STEPS[(name, n)](), out, 'draft' in sys.argv[5:]); print('DONE', name, n, round(time.time() - t0, 1), 's')
