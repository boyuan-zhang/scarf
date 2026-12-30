# Step-by-step pictures: how each stitch is made. Real yarn and two needles, seen from the knitter's side.
#   python steps.py sketch <name> <n> out.png        quick flat drawing, to check what passes in front of what
#   <blender python> steps.py render <name> <n> out.webp [draft]
# Lengths here are millimetres: x to the right, y up, z towards the knitter.
import sys, math, numpy as np
A, B, RHO, RN = 11.0, 7.7, 2.15, 2.7            # stitch width, row height, yarn radius, needle radius
H, D, RW = 1.05 * B, 1.0 * RHO, RN + RHO * 1.02
CREAM, GREY, CORAL, PALE = '#f1e8d8', '#7d93a8', '#e07a5f', '#b3c6d6'      # PALE: the strand that lies over a slipped stitch
def V(*p): return np.array(p, float)
class Needle:
    """a straight needle through point p with slope (dy/dx, dz/dx); tip and end given as x"""
    def __init__(s, p, sy, sz, tip, end, r=RN, blunt=False): s.p = V(*p); s.sy, s.sz, s.tip, s.end, s.r, s.blunt = sy, sz, tip, end, r, blunt
    def at(s, x): return V(x, s.p[1] + s.sy * (x - s.p[0]), s.p[2] + s.sz * (x - s.p[0]))
    def front(s, x, dy=0., k=1.0): q = s.at(x); return V(x, q[1] + dy, q[2] + (s.r + RHO) * k)
    def back(s, x, dy=0., k=1.0): q = s.at(x); return V(x, q[1] + dy, q[2] - (s.r + RHO) * k)
    def over(s, x, dz=0.): q = s.at(x); return V(x, q[1] + s.r + RHO, q[2] + dz)
    def under(s, x, dz=0.): q = s.at(x); return V(x, q[1] - s.r - RHO, q[2] + dz)

def smooth(P, step=.45):
    """a round curve through the points (centripetal Catmull-Rom), evenly sampled"""
    P = np.array([p for i, p in enumerate(P) if i == 0 or np.linalg.norm(np.array(p) - np.array(P[i - 1])) > 1e-6], float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]; t0 = 0.; t1 = t0 + np.linalg.norm(p1 - p0) ** .5; t2 = t1 + np.linalg.norm(p2 - p1) ** .5; t3 = t2 + np.linalg.norm(p3 - p2) ** .5; n = max(3, int(np.linalg.norm(p2 - p1) / step)); t = np.linspace(t1, t2, n, endpoint=False)[:, None]
        a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3; b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2; b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3; out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    out.append(P[-2][None]); C = np.concatenate(out)
    for _ in range(3): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); q = np.linspace(0, d[-1], max(4, int(d[-1] / step))); return np.stack([np.interp(q, d, C[:, k]) for k in range(3)], 1)

class Cloth:
    """fabric hanging from needles. side = +1: knit side (V), -1: purl side (bumps).
    cols: list of (x, needle, live) from left to right; live = number of the row that sits on the needle"""
    def __init__(s, cols, side, rows, drop=10.2, skew=0.):
        s.x = np.array([c[0] for c in cols], float); s.need = [c[1] for c in cols]; s.live = np.array([c[2] for c in cols]); s.side = side; s.n = len(cols); s.rows = rows; s.parts = []; dr = np.array([c[3] if len(c) > 3 else drop for c in cols]); s.top = np.array([n.at(x)[1] - d for x, n, d in zip(s.x, s.need, dr)]); s.z = np.array([n.at(x)[2] for x, n in zip(s.x, s.need)]) * .92
    def _i(s, F, cc): i = np.arange(s.n) + .5; lo, hi = F[0] + (cc - .5) * (F[1] - F[0]), F[-1] + (cc - s.n + .5) * (F[-1] - F[-2]); return np.where(cc < .5, lo, np.where(cc > s.n - .5, hi, np.interp(cc, i, F)))
    def yc(s, r):
        t = s.top - (s.live - s.live.min()) * B; f = t.copy()
        for _ in range(3): q = np.pad(f, 1, mode='reflect', reflect_type='odd'); f = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        k = np.clip((s.live - r) / 3.2, 0, 1); k = k * k * (3 - 2 * k); return t * (1 - k) + f * k - (s.live.min() - r) * B
    def types(s, r, c): return s.side
    def loop(s, r, c, m=26):
        """an ordinary stitch of the fabric: row r, column c"""
        t = np.arange(m + 1) / m * 2 * np.pi; lx = t / (2 * np.pi) - .5 + .285 * np.sin(2 * t); cc = c + .5 + lx; y = s._i(s.yc(r), cc) - (H if s.side > 0 else 1.2 * H) * np.cos(t); z = s._i(s.z, cc) - s.side * D * np.cos(2 * t); return np.stack([s._i(s.x, cc), y, z], 1)
    def ends(s, r, c):
        q = s.loop(r, c); return q[:4], q[-4:]
    def on_needle(s, r, c, nd=None, lean=0.):
        """the live stitch: up behind the needle on the left, over it, down in front on the right"""
        nd = nd or s.need[c]; a, b = s.ends(r, c); x, yc, z, k = s.x[c], s.yc(r)[c], s.z[c], s.side; q = lambda dx: nd.at(x + dx)
        L = [(x - .085 * A, yc - .60 * H, z + .05 * D * k), (x - .20 * A, yc - .02 * H, z + (.85 if k > 0 else -.9) * D), tuple(q(-.24 * A) + V(0, -1.12 * RW, (-.40 if k > 0 else -.75) * RW)), tuple(q(-.19 * A) + V(0, -.10 * RW, -1.0 * RW)), tuple(q(-.06 * A) + V(0, .80 * RW, -.60 * RW)), tuple(q(.05 * A) + V(0, 1.0 * RW, .10 * RW)), tuple(q(.16 * A) + V(0, .52 * RW, .88 * RW)), tuple(q(.23 * A) + V(0, -.55 * RW, 1.0 * RW)), (x + .225 * A, yc + .12 * H, z + (1.15 if k > 0 else .15) * D), (x + .085 * A, yc - .60 * H, z + (.10 if k > 0 else -.35) * D)]
        return np.vstack([a, np.array(L), b])
    def build(s, skip=(), colour=None):
        """all strands: list of (points, colour). skip: (r, c) made elsewhere. colour: {(r, c): '#...'}"""
        colour = colour or {}; out = []
        for r in range(s.live.max() - s.rows, s.live.max() + 1):
            run, last = [], None
            def flush():
                if run: out.append((smooth(np.vstack(run)), last))
                run.clear()
            for c in range(s.n):
                if r > s.live[c] or (r, c) in skip: flush(); last = None; continue
                col = colour.get((r, c), CREAM)
                if col != last: flush(); last = col
                run.append(s.on_needle(r, c) if r == s.live[c] else s.loop(r, c))
            flush()
        return out
    def end_left(s, r, c): return s.loop(r, c)[0]        # where the yarn leaves stitch (r, c) on its left
    def end_right(s, r, c): return s.loop(r, c)[-1]

STEPS = {}
def step(name, n):
    def f(g): STEPS[(name, n)] = g; return g
    return f
FRAME = dict(cx=-1., cy=-8.5, w=71.)            # middle and width of the picture

# ---------------------------------------------------------------- knit
X0 = -2.5
def left_needle(tip=11., dy=0., dz=0., sy=.29): return Needle((X0, dy, dz), sy, .0, tip, -80)
def cloth(L, R_, worked=False, side=1, drop0=11.2, gl=0., gr=0., x0=X0, more=()):
    """columns left of the active stitch hang on L, right of it on R_; gl, gr: extra room beside the active stitch"""
    cols = [(x - gl, L, 5) for x in (-47.5, -36.5, -25.5, -14.5)] + [(x0, R_ if worked else L, 6 if worked else 5, drop0)] + [(x + gr, R_, 6) for x in (10., 21., 32., 43.)]; return Cloth(cols, side, 6)
def tail_up(p, *q): return [p + V(.9, -.25, .3), p, p + V(-1.6, 1.2, -1.2)] + [V(*w) for w in q]

def grey_top(c, path, r=5, k=4, cut=None):
    """the old stitch: grey-blue where it can be seen, cream where it lies behind or under its neighbours"""
    n = cut or (1 if c.side > 0 else len(c.ends(r, k)[0])); P = smooth(path); a, b = np.array(path[n]), np.array(path[-n - 1]); i, j = np.argmin(np.linalg.norm(P - a, axis=1)), len(P) - 1 - np.argmin(np.linalg.norm(P[::-1] - b, axis=1)); return [(P[:i + 2], CREAM), (P[i:j + 1], GREY), (P[j - 1:], CREAM)]
def lying(c, r=5, k=4, col=GREY, m=None):
    """an old stitch that has left the needle: coloured, with its ends in cream"""
    m = m or (1 if c.side > 0 else 5); q = c.loop(r, k); return [(smooth(q[:m + 1]), CREAM), (smooth(q[m:-m]), col), (smooth(q[-m - 1:]), CREAM)]

@step('knit', 1)
def knit1():
    L = left_needle(9.5); R_ = Needle((10, -3.5, 11.5), -.46, .62, 1.0, 90); c = cloth(L, R_); Y = c.build(skip={(5, 4)}) + grey_top(c, list(c.on_needle(5, 4))); e = c.end_left(6, 5)
    Y.append((smooth(tail_up(e, (2.2, -12, -6), (3.2, -3, -8.5), (6.5, 7, -8), (12, 18, -6), (19, 32, -4))), CORAL)); return dict(note=(-4.5, -6), needles=[L, R_], yarns=Y, arrow=[(.6, .2), (-.8, -6.4), (-5, -7.6), (-10, .8), (-14.5, 9.0)])

def crossed():
    L = left_needle(12.5, sy=.33); R_ = Needle((-1, -5.4, -3.6), -.54, .80, -21.5, 90); return L, R_, cloth(L, R_, drop0=12.2, gl=5.0, gr=2.2)
def round_both(L, R_, c):
    """the old stitch with both needles in it: in front of the left needle, behind the right one where that comes in"""
    a, b = c.ends(5, 4); y = c.yc(5)[4]
    return [*a, V(X0 - .9, y - .6 * H, 0), V(-6.0, y + .1 * H, .8), V(-8.8, L.at(-8.8)[1] - 4.8, -3.4), V(-9.8, L.at(-9.8)[1], -5.0), V(-9.1, L.at(-9.1)[1] + 5.0, -3.8), V(-5.4, 6.2, -.6), V(-.5, 7.9, 2.6), V(4.4, 6.9, 4.7), L.front(7.2, -.6), V(7.6, -3.4, 2.4), R_.back(7.0, .6), V(4.4, -13.2, -1.6), V(X0 + .9, y - .6 * H, 0), *b]
@step('knit', 2)
def knit2():
    L, R_, c = crossed(); Y = c.build(skip={(5, 4)}) + grey_top(c, round_both(L, R_, c)); e = c.end_left(6, 5)
    Y.append((smooth(tail_up(e, (3.4, -16, -9), (4.0, -5, -11), (7, 6, -10), (12.5, 18, -7), (19, 32, -4))), CORAL)); return dict(note=(-18.5, 5), needles=[L, R_], yarns=Y, arrow=[(2.5, -9.5), (-6, -7.5), (-13.5, -3), (-15.6, 3), (-13.5, 9), (-6, 12.8), (4, 13.5)])

@step('knit', 3)
def knit3():
    s = knit2(); L, R_ = s['needles']; c = crossed()[2]; e = c.end_left(6, 5); w = -14.3
    p = tail_up(e, (-1.5, -13.5, -10), (-8.0, -6.0, -11.0), (-11.5, -3.2, -9.5)) + [R_.at(w + 1.2) + V(0, -3.6, 4.0), R_.front(w, .4), R_.at(w - .6) + V(0, 4.4, 2.6), R_.at(w - .2) + V(0, 4.7, -2.4), R_.at(w + 2.0) + V(0, 1.6, -5.0), V(-6, 5.0, -15.5), V(3, 10, -13), V(12, 19, -9), V(20, 32, -5)]
    s['yarns'][-1] = (smooth(p), CORAL); s['note'] = (-14, 4); s['arrow'] = [(-20, 8), (-13, .5), (-4.5, -7.5), (2, -9), (9, -6)]; return s

@step('knit', 4)
def knit4():
    L = left_needle(13.0); R_ = Needle((X0, 5.8, 12.0), -.42, .16, -15.0, 90); c = cloth(L, R_, gl=3.0, gr=3.0, drop0=12.0); Y = c.build(skip={(5, 4)}); a, b = c.ends(5, 4); y = c.yc(5)[4]
    loop = [*a, V(X0 - 1.6, y - .6 * H, 0), V(-7.8, y + .0 * H, -.4), V(-11.0, L.at(-11)[1] - 4.8, -3.6), L.back(-11.7), L.over(-10.4, -2.2), L.over(-7.4, 1.4), V(-3.2, L.at(-3.2)[1] + 4.0, 3.9), L.front(.8, .4), V(2.7, L.at(2.7)[1] - 5.4, 4.6), V(2.2, y + .22 * H, 2.4), V(X0 + 1.5, y - .6 * H, .3), *b]
    Y += grey_top(c, loop); e = c.end_left(6, 5); q = lambda x: R_.at(x)
    p = [e + V(.9, -.25, .3), e, V(3.4, -18.0, -6.5), V(.2, -14.4, -6.0), V(-1.6, -10.6, -2.4), V(-1.5, -7.0, 4.4), V(.8, -2.2, 9.6), q(3.4) + V(0, -3.9, 4.6), q(3.8) + V(0, .4, RW), q(2.3) + V(0, 4.3, 2.4), q(.2) + V(0, 4.7, -1.4), q(-2.2) + V(0, .8, -RW), V(-4.6, -1.6, 6.6), V(-6.9, -6.6, 4.4), V(-7.2, -9.8, -1.4), V(-4.6, -12.0, -6.4), V(1.5, -7, -9.8), V(7.0, 5, -9), V(12.5, 18, -6.5), V(19, 32, -4)]
    Y.append((smooth(p), CORAL)); return dict(note=(2.4, 9), needles=[L, R_], yarns=Y, arrow=[(-10.9, 6.3), (-5.3, 15.2), (4.0, 17.8), (13.2, 13.4), (15.7, 3.3)])

@step('knit', 5)
def knit5():
    L = Needle((-14.5, -4.8, 0), .29, .0, -5.6, -80); R_ = Needle((X0, 2.0, 5.5), -.30, .30, -13.0, 90); c = cloth(L, R_, True, drop0=10.6); Y = c.build(skip={(5, 4)}, colour={(6, 4): CORAL}) + lying(c); e = c.end_left(6, 4)
    Y.append((smooth(tail_up(e, (-10.2, -9, -6.0), (-11.0, 0, -8.5), (-10.5, 11, -8), (-8, 21, -6), (-4, 32, -4))), CORAL)); return dict(note=(-2.5, -3), needles=[L, R_], yarns=Y, arrow=None)

# ---------------------------------------------------------------- purl: the same needles, seen from the bumpy side; the yarn is in front
@step('purl', 1)
def purl1():
    L = left_needle(9.5); R_ = Needle((10, -5.2, 6.4), -.44, .10, -.2, 90); c = cloth(L, R_, side=-1, gr=1.6); Y = c.build(skip={(5, 4)}); Y += grey_top(c, list(c.on_needle(5, 4))); e = c.end_left(6, 5)
    p = [e + V(.9, -.25, -.3), e, e + V(-1.0, .9, 1.6), V(6.0, -15, 10), V(7.8, -6, 14.8), V(8.8, 4, 15), V(10.6, 17, 11), V(13.5, 32, 7)]
    Y.append((smooth(p), CORAL)); return dict(note=(-3.5, -5), needles=[L, R_], yarns=Y, arrow=[(-.6, -.8), (-1.6, -5.4), (-5.0, -6.0), (-9.8, .5), (-14.5, 8.0)])

def purl_crossed():
    L = left_needle(12.0, sy=.33); R_ = Needle((X0, .6, 5.7), -.48, -.16, -21., 90); return L, R_, cloth(L, R_, side=-1, drop0=11.6, gl=4.0, gr=2.0)
def round_both_purl(L, R_, c):
    a, b = c.ends(5, 4); y = c.yc(5)[4]
    return [*a, V(X0 - .9, y - .6 * H, -.8), V(-4.8, y + .1 * H, -2.4), V(-7.2, L.at(-7.2)[1] - 3.8, -4.2), L.back(-7.8), V(-7.4, L.at(-7.4)[1] + 5.4, -3.2), V(-5.6, 6.6, 2.6), R_.at(-3.4) + V(0, 4.9, 1.0), R_.at(-1.4) + V(0, 3.0, 4.2), R_.front(.2, -.6), V(1.0, -5.6, 9.2), V(.6, -10.2, 3.6), V(X0 + 1.0, y - .6 * H, -.6), *b]
@step('purl', 2)
def purl2():
    L, R_, c = purl_crossed(); Y = c.build(skip={(5, 4)}); Y += grey_top(c, round_both_purl(L, R_, c)); e = c.end_left(6, 5)
    p = [e + V(.9, -.25, -.3), e, e + V(-1.0, .9, 1.6), V(5.4, -15, 10), V(6.6, -6, 14.0), V(7.6, 4, 14.5), V(9.6, 17, 11), V(12.5, 32, 7)]
    Y.append((smooth(p), CORAL)); return dict(note=(-15, 7.5), needles=[L, R_], yarns=Y, arrow=[(6.0, 10.5), (-2, 13), (-10.5, 12.5), (-14, 7.5), (-15.5, .5), (-19.5, 4.5), (-23, 13)])

@step('purl', 3)
def purl3():
    L, R_, c = purl_crossed(); Y = purl2()['yarns'][:-1]; e = c.end_left(6, 5); q = lambda x: R_.at(x)
    p = [e + V(.9, -.25, -.3), e, e + V(-1.6, .6, 1.8), V(1.6, -14.2, 10.5), V(-3.2, -7.2, 14.6), q(-7.6) + V(0, -4.0, 6.0), q(-9.6) + V(0, .6, RW), q(-10.8) + V(0, 4.3, 2.4), q(-12.0) + V(0, 4.4, -2.2), q(-13.4) + V(0, .2, -RW), q(-14.8) + V(0, -4.4, -1.6), q(-16.2) + V(0, -3.8, 3.2), q(-17.8) + V(0, .8, RW), V(-21.5, 14.5, 11.5), V(-26, 23, 9), V(-30, 33, 7)]
    Y.append((smooth(p), CORAL)); return dict(note=(-11, 8), needles=[L, R_], yarns=Y, arrow=[(-21, 12), (-14, 7), (-6, -4), (0, -6.5), (5, -2), (6.5, 6)])

@step('purl', 4)
def purl4():
    L = left_needle(11.5); R_ = Needle((X0, 7.6, -11.5), -.40, .10, -15.0, 90); c = cloth(L, R_, side=-1, gl=2.6, gr=2.0, drop0=11.8); Y = c.build(skip={(5, 4)}); a, b = c.ends(5, 4); y = c.yc(5)[4]
    loop = [*a, V(X0 - 1.4, y - .6 * H, -.8), V(-7.4, y + .0 * H, -2.8), V(-10.8, L.at(-10.8)[1] - 4.6, -4.6), L.back(-11.4), L.over(-10.2, -2.2), L.over(-7.6, 1.2), V(-4.2, L.at(-4.2)[1] + 3.6, 3.9), L.front(-1.2, .2), V(.4, L.at(.4)[1] - 5.6, 4.0), V(.4, y + .15 * H, .4), V(X0 + 1.2, y - .6 * H, -.6), *b]
    Y += grey_top(c, loop); e = c.end_left(6, 5); q = lambda x: R_.at(x)
    p = [e + V(.9, -.25, -.3), e, V(3.6, -15.6, 6.4), V(-.6, -11.6, 9.0), V(-3.8, -9.0, 6.6), V(-4.6, -6.8, .4), V(-3.0, -3.0, -5.6), q(1.4) + V(0, -4.4, 4.8), q(3.0) + V(0, .2, RW), q(1.8) + V(0, 4.3, 2.2), q(-.2) + V(0, 4.7, -1.8), q(-2.4) + V(0, .8, -RW), V(-5.0, -1.0, -11.5), V(-7.4, -5.8, -4.6), V(-7.8, -8.8, 1.4), V(-9.0, -9.6, 7.6), V(-13.5, -6.0, 10.4), V(-19, 2, 11), V(-24, 14, 9), V(-29, 32, 6)]
    Y.append((smooth(p), CORAL)); return dict(note=(2.0, 11), needles=[L, R_], yarns=Y, arrow=[(-6.7, 7.2), (-3.1, 15.2), (4.7, 17.5), (12.5, 14.0), (15.7, 5.1)])

@step('purl', 5)
def purl5():
    L = Needle((-14.5, -4.8, 0), .29, .0, -6.0, -80); R_ = Needle((X0, 3.0, 2.0), -.30, .06, -13.0, 90); c = cloth(L, R_, True, side=-1, drop0=10.6); Y = c.build(skip={(5, 4)}, colour={(6, 4): CORAL}); Y += lying(c); e = c.end_left(6, 4)
    p = [e + V(.9, -.25, -.3), e, e + V(-1.6, .8, 1.0), V(-13, -8, 7.5), V(-17.5, 1, 10), V(-22, 14, 9), V(-27, 32, 6)]
    Y.append((smooth(p), CORAL)); return dict(note=(-2.5, -7.5), needles=[L, R_], yarns=Y, arrow=None)

# ---------------------------------------------------------------- fabric whose columns may move: twists, leaning stitches, ribs
class Free:
    """X[r, c], Y[r, c], Z[r, c]: middle of every stitch; S[r, c]: +1 knit, -1 purl; W: width of the columns"""
    def __init__(s, X, Y, Z, S, W=A): s.X, s.Y, s.Z, s.S, s.W = np.array(X, float), np.array(Y, float), np.array(Z, float), np.array(S, float), W; s.R, s.n = s.X.shape
    def _mid(s, F, r, c): r = np.clip(r, 0, s.R - 1.001); i = r.astype(int); f = r - i; return F[i, c] * (1 - f) + F[i + 1, c] * f
    def loop(s, r, c, m=26, t0=0., t1=1., amp=.285):
        t = np.linspace(t0, t1, int(m * (t1 - t0)) + 1) * 2 * np.pi; lx = t / (2 * np.pi) - .5 + amp * np.sin(2 * t); ly = -np.cos(t); cc = c + .5 + lx; cl = np.clip(np.floor(cc - .5).astype(int), 0, s.n - 1); cr = np.clip(cl + 1, 0, s.n - 1); fr = np.clip((cc - .5 - cl - .28) / .44, 0, 1); fr = fr * fr * (3 - 2 * fr); fr = np.where(cl == cr, 0, fr); tall = np.where(s.S[r, c] > 0, 1., 1.2) if np.isscalar(c) else 1.; rr = r + ly * H * tall / B
        x = (s._mid(s.X, rr, cl) + (cc - .5 - cl) * s.W) * (1 - fr) + (s._mid(s.X, rr, cr) + (cc - .5 - cr) * s.W) * fr; y = s._mid(s.Y, rr, cl) * (1 - fr) + s._mid(s.Y, rr, cr) * fr
        k = [-(s.S[r, max(c - 1, 0)] + s.S[r, c]) / 2, s.S[r, c], -s.S[min(r + 1, s.R - 1), c], s.S[r, c], -(s.S[r, c] + s.S[r, min(c + 1, s.n - 1)]) / 2]; q = np.minimum((t / (np.pi / 2)).astype(int), 3); tau = t - q * np.pi / 2; e = (1 - np.cos(2 * tau)) / 2; k = np.array(k); z = D * (k[q] * (1 - e) + k[q + 1] * e) + s._mid(s.Z, rr, cl) * (1 - fr) + s._mid(s.Z, rr, cr) * fr; return np.stack([x, y, z], 1)
    def on_needle(s, r, c, nd, xn=None, k=None):
        """a live stitch carried by needle nd at x = xn"""
        xn = s.X[r, c] if xn is None else xn; k = s.S[r, c] if k is None else k; q = s.loop(r, c); a, b = q[:4], q[-4:]; x, y, z = s.X[r, c], s.Y[r, c], s.Z[r, c]; n = lambda dx: nd.at(xn + dx); m = .45 * (n(0)[1] - RW - y); gx = (xn - x) / max(1., n(0)[1] - y)
        L = [(x - .085 * A, y - .60 * H, z + .05 * D * k), (x - .20 * A + gx * .1 * H, y - .02 * H, z + (.85 if k > 0 else -.9) * D), tuple(n(-.24 * A) + V(0, -1.12 * RW, (-.40 if k > 0 else -.75) * RW)), tuple(n(-.19 * A) + V(0, -.10 * RW, -1.0 * RW)), tuple(n(-.06 * A) + V(0, .80 * RW, -.60 * RW)), tuple(n(.05 * A) + V(0, 1.0 * RW, .10 * RW)), tuple(n(.16 * A) + V(0, .52 * RW, .88 * RW)), tuple(n(.23 * A) + V(0, -.55 * RW, 1.0 * RW)), (x + .225 * A + gx * .1 * H, y + .12 * H, z + (1.15 if k > 0 else .15) * D), (x + .085 * A, y - .60 * H, z + (.10 if k > 0 else -.35) * D)]
        return np.vstack([a, np.array(L), b])
def strands(items):
    """items: list of (points, colour) in knitting order; neighbours of one colour become one strand"""
    out = []; run, last = [], None
    for P, col in items + [(None, None)]:
        if P is None or col != last:
            if run: out.append((smooth(np.vstack(run)), last))
            run = []
        if P is not None: run.append(np.asarray(P, float)); last = col
    return out
def plain(n, R, side=1, x0=0., y0=0., w=A):
    c, r = np.meshgrid(np.arange(n), np.arange(R)); return Free(x0 + (c - (n - 1) / 2) * w, y0 + (r - (R - 1) / 2) * B, np.zeros((R, n)), np.full((R, n), side), w)

@step('vee', 1)
def vee():
    f = plain(9, 10, +1, -1., -8.5); Y = []
    for r in range(10): Y += strands([(f.loop(r, c), CORAL if (r, c) == (5, 4) else CREAM) for c in range(9)])
    return dict(needles=[], yarns=Y, arrow=None, note=(-1, -5))
@step('bump', 1)
def bump():
    f = plain(9, 10, -1, -1., -8.5); Y = []
    for r in range(10):
        it = []
        for c in range(9):
            if (r, c) == (4, 4): it += [(f.loop(r, c, 80, 0, .35), CREAM), (f.loop(r, c, 80, .35, .65), CORAL), (f.loop(r, c, 80, .65, 1), CREAM)]
            else: it.append((f.loop(r, c), CREAM))
        Y += strands(it)
    return dict(needles=[], yarns=Y, arrow=None, note=(-1, -6))

# ---------------------------------------------------------------- cable: three wait in front, the next three go behind them to the right
CW, CX = 9.3, lambda c: (c - 4.5) * 9.3
CS = np.array([-1, -1, 1, 1, 1, 1, 1, 1, -1, -1.])
CF = dict(cx=0., cy=-13., w=94.)
LIVE, CR = 8, 10
AFTER = [0, 1, 5, 6, 7, 2, 3, 4, 8, 9]                 # left to right once the ropes have changed places
def last(*v): return np.concatenate([np.zeros(CR - len(v)), v])       # values for the topmost rows, nothing further down
def cable_base():
    X = np.tile(CX(np.arange(10)), (CR, 1)); Y = np.tile((np.arange(CR)[:, None] - LIVE) * B, (1, 10)).astype(float); Z = np.zeros((CR, 10)) + np.where(CS > 0, 1.6, -1.0); return X, Y, Z
def coloured(P, left=False, right=False, m=5, back=4.5):
    """one stitch in grey-blue; its yarn to the neighbour on that side is cream and runs behind"""
    P = np.array(P, float); out = []; a = 0
    if left: q = P[:m + 1].copy(); q[:, 2] -= back * np.linspace(1, 0, m + 1); out.append((q, CREAM)); a = m
    out.append((P[a:(len(P) - m if right else len(P))], GREY))
    if right: q = P[-m - 1:].copy(); q[:, 2] -= back * np.linspace(0, 1, m + 1); out.append((q, CREAM))
    return out
def part(f, order): return Free(f.X[:, order], f.Y[:, order], f.Z[:, order], f.S[:, order], f.W)
@step('cable', 1)
def cable1():
    L = Needle((0, 1.0, 0), .10, 0., 5.0, -90); R_ = Needle((30, 2.0, 3.0), -.12, .05, 22.0, 90); N = Needle((14, -5.5, 17.0), .04, .02, 33.0, -4.0); N.both = True; X, Y, Z = cable_base()
    for c in range(10): Y[:, c] += (L.at(X[LIVE, c])[1] if c < 5 else N.at(X[LIVE, c])[1] if c < 8 else R_.at(X[LIVE, c])[1] - B) - 10.6
    for c in (5, 6, 7): Z[:, c] += last(.5, 2.0, 4.5, 8.0, 8.0)
    f = Free(X, Y, Z, np.tile(CS, (CR, 1)), CW); T = []
    for r in range(0, LIVE): T += strands([(f.loop(r, c), CREAM) for c in range(10)])
    T += strands([(f.on_needle(LIVE, c, L), CREAM) for c in range(5)] + coloured(f.on_needle(LIVE, 5, N), left=True, m=3) + [(f.on_needle(LIVE, 6, N), GREY)] + coloured(f.on_needle(LIVE, 7, N), right=True, m=3) + [(f.loop(LIVE, c), CREAM) for c in (8, 9)]); T += strands([(f.on_needle(LIVE + 1, c, R_), CREAM) for c in (8, 9)])
    e = f.loop(LIVE + 1, 8)[0]; T.append((smooth([e + V(.9, -.2, .3), e, V(23, -12, -8), V(20, 0, -10), V(21, 12, -9), V(26, 26, -7), V(31, 38, -5)]), CORAL)); return dict(needles=[L, R_, N], yarns=T, frame=CF, note=(14, -6), arrow=[(22, 5.5), (12, 8.5), (2.5, 6.5), (-3.0, -2), (-7.5, -1), (-10, 9)])
@step('cable', 2)
def cable2():
    L = Needle((-40, -3.0, 0), .10, 0., -25.5, -90); R_ = Needle((0, 6.0, -3.5), -.10, .06, -17.5, 90); N = Needle((10, -7.5, 17.0), .05, .02, 29.5, -8.5); N.both = True; X, Y, Z = cable_base()
    for c in (2, 3, 4): X[:, c] += last(1.0, 4.0, 9.5, 16.0); Z[:, c] += last(-.5, -2, -4.5, -5.0)
    for c in (5, 6, 7): X[:, c] += last(-.5, -2.0, -4.0, -4.0); Z[:, c] += last(.5, 2.0, 4.5, 8.0, 8.0)
    for c in (8, 9): X[:, c] += last(-.5, -1.5, -3.0, -4.0)
    for c in range(10): Y[:, c] += (L.at(X[LIVE, c])[1] if c < 2 else N.at(X[LIVE, c])[1] if 5 <= c < 8 else R_.at(X[LIVE + 1, c])[1] - B) - 10.6
    f = Free(X, Y, Z, np.tile(CS, (CR, 1)), CW); g = part(f, [0, 1, 2, 3, 4, 8, 9]); T = []
    for r in range(0, LIVE): T += strands([(f.loop(r, c), CREAM) for c in range(10)])
    T += strands([(f.on_needle(LIVE, c, L), CREAM) for c in (0, 1)] + [(f.loop(LIVE, c), CREAM) for c in (2, 3, 4)]); T += strands(coloured(f.on_needle(LIVE, 5, N), left=True, m=3) + [(f.on_needle(LIVE, 6, N), GREY)] + coloured(f.on_needle(LIVE, 7, N), right=True, m=3) + [(f.loop(LIVE, c), CREAM) for c in (8, 9)]); T += strands([(g.on_needle(LIVE + 1, c, R_), CREAM) for c in (5, 6)])
    new = np.vstack([g.on_needle(LIVE + 1, c, R_) for c in (2, 3, 4)]); tail = np.array([V(-10, 38, -5), V(-13, 26, -7), V(-16, 13, -9), V(-17, 0, -10), V(-14.5, -12, -8)]); T.append((smooth(np.vstack([tail, new])), CORAL)); return dict(needles=[L, R_, N], yarns=T, frame=CF, note=(9, 11), arrow=[(-14.6, 11.7), (-7.5, 19.1), (5.6, 21.5), (16.9, 16.8), (20.3, 1.9)])
def crossing(X, Z, rows, dx=3 * CW, lift=4.6, draw=8.0):
    """cols 5-7 go left in front, cols 2-4 go right behind; rows: how far along the crossing each row is"""
    k = np.asarray(rows, float); e = k * k * (3 - 2 * k); h = np.sin(np.pi * k)
    for c in (2, 3, 4): X[:, c] += dx * e - (c - 3) * 1.1 * h; Z[:, c] -= lift * h * .9
    for c in (5, 6, 7): X[:, c] -= dx * e + (c - 6) * 1.1 * h; Z[:, c] += lift * h
    for c in (0, 1): X[:, c] += draw * h              # the fabric draws in where the ropes cross
    for c in (8, 9): X[:, c] -= draw * h
@step('cable', 3)
def cable3():
    L = Needle((-42, -2.0, 0), .12, 0., -31.5, -90); R_ = Needle((0, 4.0, 4.0), -.05, .02, -29.0, 90); X, Y, Z = cable_base(); crossing(X, Z, last(.04, .16, .38, .68, .97), draw=5.0); Z[LIVE + 1] = np.where(CS > 0, 3.0, 0.)
    for c in (0, 1): X[LIVE:, c] = CX(c) - 1.5; X[LIVE - 1, c] = CX(c) + 1.5
    for c in range(10): Y[:, c] += (L.at(X[LIVE, c])[1] if c < 2 else R_.at(X[LIVE + 1, c])[1] - B) - 10.8
    f = Free(X, Y, Z, np.tile(CS, (CR, 1)), CW); g = part(f, AFTER); T = []
    three = lambda r: [(f.loop(r, 5), GREY), (f.loop(r, 6), GREY)] + (coloured(f.loop(r, 7), right=True, m=5, back=8.0) if r == LIVE else [(f.loop(r, 7), GREY)])
    for r in range(0, LIVE): T += strands([(f.loop(r, c), CREAM) for c in range(5)] + (three(r) if r >= LIVE - 2 else [(f.loop(r, c), CREAM) for c in (5, 6, 7)]) + [(f.loop(r, c), CREAM) for c in (8, 9)])
    T += strands([(f.on_needle(LIVE, c, L), CREAM) for c in (0, 1)] + [(f.loop(LIVE, c), CREAM) for c in (2, 3, 4)] + three(LIVE) + [(f.loop(LIVE, c), CREAM) for c in (8, 9)]); T += strands([(g.on_needle(LIVE + 1, c, R_), CREAM) for c in (5, 6, 7, 8, 9)])
    new = np.vstack([g.on_needle(LIVE + 1, c, R_) for c in (2, 3, 4)]); T.append((smooth(np.vstack([np.array([V(-25.5, 38, -5), V(-28, 26, -7), V(-30.5, 13, -9), V(-30.5, 1, -9), V(-29.0, -8, -7)]), new])), CORAL)); return dict(needles=[L, R_], yarns=T, frame=CF, note=(-10, -8), arrow=None)
@step('cable', 4)
def cable4():
    R = 16; rows = np.clip((np.arange(R) - 5.0) / 5.4, 0, 1); X = np.tile(CX(np.arange(10)), (R, 1)); Y = np.tile((np.arange(R)[:, None] - 7.5) * B - 13., (1, 10)).astype(float); Z = np.zeros((R, 10)) + np.where(CS > 0, 1.6, -1.2); crossing(X, Z, rows, lift=5.2, draw=7.0)
    f = Free(X, Y, Z, np.tile(CS, (R, 1)), CW); g = part(f, AFTER); T = []; blue = lambda c: GREY if c in (5, 6, 7) else CREAM
    for r in range(R):
        q, order = (f, list(range(10))) if rows[r] < .5 else (g, AFTER); it = []
        for i, c in enumerate(order):
            P = q.loop(r, i); it += coloured(P, left=c == 5 and .15 < rows[r] < .5, m=5, back=8.0) if c in (5, 6, 7) else [(P, CREAM)]
        T += strands(it)
    return dict(needles=[], yarns=T, frame=CF, note=(0, -13), arrow=[(15.5, -44), (14, -28), (0, -13), (-13.5, 1), (-15.5, 16)])

# ---------------------------------------------------------------- two together, yarn over, slipped with the yarn, brioche
def free_from(c, S, width=A):
    """the same hanging fabric, but every column may be knit or purl"""
    R = c.live.max() + 2; return Free(np.tile(c.x, (R, 1)), np.array([c.yc(r) for r in range(R)]), np.tile(c.z, (R, 1)), np.tile(np.array(S, float), (R, 1)), width)
def hang(c, f, skip=(), colour=None, low=0):
    """all rows of fabric c drawn through f"""
    colour = colour or {}; T = []
    for r in range(low, c.live.max() + 1):
        run = []
        for k in range(c.n):
            if r > c.live[k] or (r, k) in skip: T += strands(run); run = []; continue
            run.append((f.on_needle(r, k, c.need[k]) if r == c.live[k] else f.loop(r, k), colour.get((r, k), CREAM)))
        T += strands(run)
    return T

@step('k2tog', 1)
def k2tog1():
    L = Needle((-3, 0, 0), .33, 0., 12.5, -90); R_ = Needle((-1, -5.4, -3.6), -.54, .80, -25.0, 90); cols = [(x, L, 5) for x in (-59, -48, -37, -26)] + [(-14.5, L, 5, 12.0), (-3.0, L, 5, 12.2)] + [(x, R_, 6) for x in (12.2, 23.2, 34.2, 45.2)]; c = Cloth(cols, 1, 6); Y = c.build(skip={(5, 4), (5, 5)})
    a, b = c.ends(5, 5); y = c.yc(5)[5]; x1, x2 = -3.0, -14.5
    one = [*a, V(x1 - .9, y - .6 * H, -.6), V(-6.6, y + .1 * H, -3.0), V(-9.2, L.at(-9.2)[1] - 4.8, -5.6), V(-10.4, L.at(-10.4)[1], -6.4), V(-9.4, L.at(-9.4)[1] + 5.2, -5.0), V(-5.4, 6.8, -1.6), V(-.2, 8.6, 2.2), V(4.8, 7.4, 4.7), L.front(7.6, -.6), V(8.0, -3.4, 2.4), R_.back(7.4, .6), V(4.6, -13.2, -1.8), V(x1 + .9, y - .6 * H, 0), *b]
    a, b = c.ends(5, 4); y = c.yc(5)[4]
    two = [*a, V(x2 - .9, y - .6 * H, 0), V(-17.0, y + .1 * H, -.4), V(-18.6, L.at(-18.6)[1] - 4.8, -3.8), V(-19.0, L.at(-19)[1], -5.2), V(-17.8, L.at(-17.8)[1] + 5.0, -3.6), V(-13.6, 3.6, .4), V(-8.4, 5.6, 3.6), V(-3.2, 5.0, 5.4), L.front(-.4, -.8, 1.05), V(.6, -4.4, 3.4), R_.back(-.2, -.2, .92), V(-5.0, -12.2, -.6), V(-10.0, -15.4, .8), V(x2 + .9, y - .6 * H, 0), *b]
    Y += grey_top(c, one, 5, 5) + grey_top(c, two, 5, 4); e = c.end_left(6, 6)
    Y.append((smooth(tail_up(e, (4.4, -17, -9), (5.0, -5, -11), (8, 6, -10), (13.5, 18, -7), (20, 32, -4))), CORAL)); return dict(needles=[L, R_], yarns=Y, frame=dict(cx=-4., cy=-9., w=76.), note=(-22, 5.5), arrow=[(3.5, -10.5), (-7, -9), (-17, -3.5), (-20.2, 3.5), (-17.5, 10), (-8, 13.5), (4, 14)])
@step('k2tog', 2)
def k2tog2():
    L = Needle((-24, -5.5, 0), .29, 0., -14.5, -90); R_ = Needle((-5, 2.0, 5.5), -.26, .22, -16.0, 90); xs = np.array([-46., -35, -24, -13.2, -2.4, 10, 21, 32, 43]); X = np.tile(xs, (8, 1)); Y = np.zeros((8, 9)); Z = np.zeros((8, 9)); S = np.ones((8, 9))
    top = np.array([L.at(x)[1] if i < 3 else R_.at(x)[1] - B for i, x in enumerate(xs)]) - 10.6; top[3] = top[4] = R_.at(-5)[1] - B - 10.6; f_ = np.pad(top, 1, mode='edge'); f_ = (f_[:-2] + 2 * f_[1:-1] + f_[2:]) / 4
    for r in range(8): k = min(1, max(0, (5 - r) / 3)); Y[r] = top * (1 - k) + f_ * k + (r - 5) * B; Z[r] = np.where(xs > -20, R_.sz * (xs + 5) * .9 + 3.5, 0)
    # the left one of the two leans over the right one and lies on top of it; the new stitch comes out in front of both
    X[5, 3:5] = [-11.4, -3.0]; X[6, 3:5] = [-5.4, -4.4]; X[7] = X[6]; Z[6, 3] += 3.4; Z[5, 3] += 3.0; Z[4, 3] += .8; Z[5, 4] -= 1.6; Z[6, 4] -= 2.0; f = Free(X, Y, Z, S); Z2 = Z.copy(); Z2[6, 4] = Z[6, 3] + 1.2; f2 = Free(X, Y, Z2, S); T = []
    for r in range(0, 5): T += strands([(f.loop(r, c), CREAM) for c in range(9)])
    T += strands([(f.on_needle(5, c, L), CREAM) for c in (0, 1, 2)]); q = lambda c: [(f.loop(5, c)[:2], CREAM), (f.loop(5, c)[1:-1], GREY), (f.loop(5, c)[-2:], CREAM)]
    for c in (3, 4): T += [(smooth(P), col) for P, col in q(c)]
    T += strands([(f.loop(5, c), CREAM) for c in range(5, 9)]); T += strands([(f.on_needle(6, c, R_), CREAM) for c in range(5, 9)]); new = f2.on_needle(6, 4, R_, -4.6); e = new[0]
    T.append((smooth(np.vstack([np.array([V(-9, 32, -4), V(-13, 21, -6), V(-15.5, 11, -8), V(-15.5, 1, -8.5), V(-13.5, -8, -6)]), new])), CORAL)); return dict(needles=[L, R_], yarns=T, frame=dict(cx=-4., cy=-9., w=76.), note=(-6, -8), arrow=None)

def yo_fabric(gap, R_, L, live_left=5):
    xs = np.array([-50., -39, -28, -17, -6, 5, 16, 27, 38, 49]); X = np.tile(xs, (8, 1)); spread_ = np.array([0, .0, .05, .15, .35, .7, 1., 1.]); X[:, :5] -= gap / 2 * spread_[:, None]; X[:, 5:] += gap / 2 * spread_[:, None]; return X
@step('yo', 1)
def yo1():
    L = Needle((-8, -2.0, -1.5), .29, 0., .5, -90); R_ = Needle((12, 1.0, 9.5), -.34, .22, -6.5, 90); cols = [(x, L, 5) for x in (-52, -41, -30, -19, -8)] + [(x, R_, 6) for x in (13.5, 24.5, 35.5, 46.5)]; c = Cloth(cols, 1, 6); Y = c.build(); e = c.end_left(6, 5); q = lambda x: R_.at(x)
    p = [e + V(.9, -.25, .3), e, V(6.6, -15.5, -3.0), V(5.2, -10.5, 5.5), q(5.0) + V(0, -5.4, 4.4), q(4.6) + V(0, -.4, RW * 1.02), q(3.4) + V(0, 4.0, 3.0), q(2.0) + V(0, 5.0, -.6), q(1.2) + V(0, 3.6, -4.2), V(1.6, 6.0, -5.0), V(4.5, 12, -6.5), V(9.5, 21, -6), V(15, 32, -4)]
    Y.append((smooth(p), CORAL)); return dict(needles=[L, R_], yarns=Y, note=(4.6, 3), arrow=[(-8.0, 9.5), (-14.5, 5.5), (-15.5, -3.5), (-9.5, -8.5), (-4, -3)])
@step('yo', 2)
def yo2():
    L = Needle((-24, -5.5, 0), .29, 0., -13.8, -90); R_ = Needle((0, 3.0, 4.5), -.22, .10, -17.0, 90); xs = np.array([-49., -38, -27, -4.0, 7.0, 23.5, 34.5, 45.5]); n = len(xs); X = np.tile(xs, (8, 1)); fan = np.array([0, 0, .1, .3, .6, .85, 1., 1.])[:, None]; X[:, :3] += (1 - fan) * 6; X[:, 3] += -6.6 * fan[:, 0] - 1.0 * (1 - fan[:, 0]); X[:, 4] += 7.2 * fan[:, 0]; X[:, 5:] -= (1 - fan) * 3
    top = np.array([L.at(x)[1] if i < 3 else R_.at(x)[1] - B for i, x in enumerate(xs)]) - 10.6; f_ = np.pad(top, 1, mode='edge'); f_ = (f_[:-2] + 2 * f_[1:-1] + f_[2:]) / 4; Y = np.array([top * (1 - min(1, max(0, (5 - r) / 3))) + f_ * min(1, max(0, (5 - r) / 3)) + (r - 5) * B for r in range(8)]); Z = np.tile(np.where(xs > -15, 3.5, 0), (8, 1)); f = Free(X, Y, Z, np.ones((8, n))); T = []
    for r in range(0, 5): T += strands([(f.loop(r, c), CREAM) for c in range(n)])
    T += strands([(f.on_needle(5, c, L), CREAM) for c in (0, 1, 2)]); l3 = f.loop(5, 3); T += [(smooth(l3[:2]), CREAM), (smooth(l3[1:-1]), GREY), (smooth(np.vstack([l3[-2:], f.loop(5, 4)])), CREAM)]; T += strands([(f.loop(5, c), CREAM) for c in range(5, n)]); T += strands([(f.on_needle(6, c, R_), CREAM) for c in range(4, n)])
    new = f.on_needle(6, 3, R_); e = f.loop(6, 4)[0]; q = lambda x: R_.at(x); m = 2.6
    yo = [V(-3.6, -16.4, -2.6), V(-2.0, -10.0, -4.6), q(-.2) + V(0, -3.6, -4.8), q(.6) + V(0, .6, -RW), q(1.7) + V(0, 4.4, -2.0), q(2.8) + V(0, 4.8, 1.2), q(4.0) + V(0, 1.6, 4.6), q(5.0) + V(0, -3.8, 4.4), V(6.9, -10.2, 3.6), V(7.6, -16.0, -.4)]
    T.append((smooth(np.vstack([np.array([V(-13, 32, -4), V(-16, 21, -6), V(-18, 11, -8), V(-17.5, 1, -8.5), V(-15.5, -8, -6)]), new, yo, [e, e + V(.9, -.2, .3)]])), CORAL)); return dict(needles=[L, R_], yarns=T, note=(2.6, -9), arrow=None)

RIB = lambda n, k: [1 if (i - k) % 2 else -1 for i in range(n)]       # column k is a purl column
@step('slip', 1)
def slip1():
    L, R_, c = purl_crossed(); f = free_from(c, RIB(c.n, 4)); Y = hang(c, f, skip={(5, 4)}); Y += grey_top(c, round_both_purl(L, R_, c)); e = f.loop(6, 5)[0]
    p = [e + V(.9, -.25, .3), e, V(4.6, -15.5, 1.0), V(5.2, -11.0, 9.5), V(6.6, -4, 14.5), V(8.4, 6, 14.5), V(11, 18, 11), V(14, 32, 7)]
    Y.append((smooth(p), CORAL)); return dict(needles=[L, R_], yarns=Y, note=(-12, 7), arrow=[(-3.5, 11.5), (3.0, 11.0), (9.5, 8.0), (16, 4.5)])
@step('slip', 2)
def slip2():
    L = Needle((-14.5, -4.8, 0), .29, .0, -5.6, -80); R_ = Needle((X0, 2.6, 5.0), -.30, .14, -14.0, 90); cols = [(x, L, 5) for x in (-49.5, -38.5, -27.5, -16.5)] + [(-2.5, R_, 5, 13.6)] + [(x, R_, 6) for x in (10., 21., 32., 43.)]; c = Cloth(cols, 1, 6); f = free_from(c, RIB(9, 4)); Y = hang(c, f, skip={(5, 4)}); Y += grey_top(c, list(f.on_needle(5, 4, R_)), cut=4); e = f.loop(6, 5)[0]; q = lambda x: R_.at(x)
    p = [e + V(.9, -.25, .3), e, V(5.0, -16.0, 3.0), V(4.2, -11.0, 8.5), q(2.6) + V(0, -5.6, 8.4), q(-.4) + V(0, -.4, 9.6), q(-4.0) + V(0, 4.4, 6.4), q(-7.2) + V(0, 5.6, 0), q(-9.2) + V(0, 2.6, -5.0), V(-10.4, -3.0, -5.0), V(-11.2, 2.0, -10), V(-10.5, 12, -9), V(-8, 22, -7), V(-4, 33, -5)]
    Y.append((smooth(p), CORAL)); return dict(needles=[L, R_], yarns=Y, note=(-2, 4), arrow=None)

@step('brk', 1)
def brk1():
    L, R_, c = crossed(); f = free_from(c, RIB(c.n, 5)); Y = hang(c, f, skip={(5, 4)}); Y += grey_top(c, round_both(L, R_, c)); y = c.yc(5)[4]
    over = [V(-15.0, -15.5, -4.0), V(-14.0, -10.5, -5.0), V(-14.0, L.at(-14)[1], -5.4), V(-13.0, L.at(-13)[1] + 5.0, -3.4), V(-9.4, 4.6, 1.2), V(-4.0, 5.2, 5.2), V(1.2, 2.6, 6.2), V(4.0, -3.0, 5.2), R_.back(4.0, .4, .9), V(4.4, -13.0, -4.6), V(6.0, -17.0, -5.0)]
    Y.append((smooth(over), PALE)); e = f.loop(6, 5)[0] + V(1.6, 1.0, -4.0); Y.append((smooth(tail_up(e, (5.4, -14, -10), (6.0, -4, -12), (8, 6, -10), (13, 18, -7), (19, 32, -4))), CORAL)); return dict(needles=[L, R_], yarns=Y, note=(-18.5, 5), arrow=[(3.5, -10), (-6, -7.5), (-13.5, -3), (-15.6, 3), (-13.5, 9), (-6, 12.8), (4, 13.5)])
@step('brk', 2)
def brk2():
    L = Needle((-14.5, -4.8, 0), .29, .0, -5.6, -80); R_ = Needle((X0, 2.6, 5.5), -.30, .30, -13.5, 90); c = cloth(L, R_, True, drop0=11.0); f = free_from(c, RIB(c.n, 5)); Y = hang(c, f, skip={(5, 4), (6, 4)}); Y += lying(c); y = c.yc(5)[4]; h = y + B * .92
    Y.append((smooth([V(-11.5, h - 9.0, -4.5), V(-10.2, h - 2.6, -2.6), V(-8.4, h + 3.0, -1.6), V(-5.6, h + 6.2, -2.6), V(-2.5, h + 7.0, -4.4), V(.6, h + 6.2, -2.6), V(3.4, h + 3.0, -1.6), V(5.2, h - 2.6, -2.6), V(6.5, h - 9.0, -4.5)]), PALE)); new = c.on_needle(6, 4); e = new[0]; Y.append((smooth(np.vstack([np.array([V(-4, 32, -4), V(-8, 21, -6), V(-10.5, 11, -8), V(-11, 0, -8.5), V(-10.2, -9, -6)]), new])), CORAL)); return dict(needles=[L, R_], yarns=Y, note=(-2.5, -5), arrow=None)

# ---------------------------------------------------------------- a flat drawing, for checking
def use(s): FRAME.update(s.get('frame') or dict(cx=-1., cy=-8.5, w=71.))
def view(p, f=520.): p = np.asarray(p, float); k = f / (f - p[..., 2]); return np.stack([(p[..., 0] - FRAME['cx']) * k, (p[..., 1] - FRAME['cy']) * k], -1), k
def frac(p):
    q, _ = view(np.array([p[0], p[1], p[2] if len(p) > 2 else 0.])); w = FRAME['w']; return [round(float(q[0] / w + .5), 4), round(float(.5 - q[1] / (w * 900 / 1080)), 4)]
def sketch(s, out, W_=760):
    use(s)
    from PIL import Image, ImageDraw
    S = 2; im = Image.new('RGB', (W_ * S, int(W_ * S * 900 / 1080)), (250, 248, 244)); d = ImageDraw.Draw(im); w = FRAME['w']; sc = W_ * S / w; items = []
    def add(P, r, col):
        q, k = view(P); q = np.stack([(q[:, 0] + w / 2) * sc, im.height / 2 - q[:, 1] * sc], 1)
        for i in range(len(P) - 1): items.append(((P[i, 2] + P[i + 1, 2]) / 2 + (r.mean() if hasattr(r, 'mean') else r) * .0, q[max(0, i - 1)], q[min(len(P) - 1, i + 2)], q[i], q[i + 1], (r[i] if hasattr(r, '__len__') else r) * k[i] * sc, col))
    for n in s['needles']:
        x = np.linspace(n.end, n.tip, 260); P = np.array([n.at(v) for v in x]); dl = (np.minimum(np.abs(x - n.tip), np.abs(x - n.end)) if getattr(n, 'both', False) else np.abs(x - n.tip)) * math.sqrt(1 + n.sy ** 2 + n.sz ** 2); r = n.r * np.clip(dl / 11, .10, 1) ** .62 if not n.blunt else np.full(len(x), n.r); keep = (x > -60) & (x < 60); add(P[keep], r[keep], '#d8b27e')
    for P, col, *rho in s['yarns']: add(P, rho[0] if rho else RHO, col)
    items.sort(key=lambda t: t[0])
    for z, a0, b0, a, b, r, col in items:
        u = b0 - a0; L = np.linalg.norm(u) + 1e-6; v = np.array([-u[1], u[0]]) / L * r; d.polygon([tuple(a + v), tuple(b + v), tuple(b - v), tuple(a - v)], fill=col); d.line([tuple(a + v), tuple(b + v)], fill='#3a332c', width=2 * S); d.line([tuple(a - v), tuple(b - v)], fill='#3a332c', width=2 * S)
    if s.get('arrow'):
        p = [frac(q) for q in s['arrow']]; q = [(x * im.width, y * im.height) for x, y in p]; d.line(q, fill='#2a62d6', width=3 * S); d.ellipse([q[-1][0] - 7 * S, q[-1][1] - 7 * S, q[-1][0] + 7 * S, q[-1][1] + 7 * S], fill='#2a62d6')
    im.resize((W_, int(W_ * 900 / 1080)), 3).save(out)

if __name__ == '__main__' and sys.argv[1] == 'sketch':
    from PIL import Image
    names = sys.argv[2].split(','); L = [(n, i) for n in names for i in range(1, 9) if (n, i) in STEPS]; T = []
    for k in L: sketch(STEPS[k](), '/tmp/_s.png'); T.append(Image.open('/tmp/_s.png').copy())
    cols = min(3, len(T)); w, h = T[0].size; o = Image.new('RGB', (cols * (w + 8), ((len(T) + cols - 1) // cols) * (h + 8)), (90, 90, 90)); [o.paste(t, ((i % cols) * (w + 8), (i // cols) * (h + 8))) for i, t in enumerate(T)]; o.save(sys.argv[3]); print(L)

# ---------------------------------------------------------------- the real picture
def lin(h): v = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def frame(P):
    """a normal that never flips, carried along the strand"""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; n = np.cross(T[0], [.31, .12, .94]); n /= np.linalg.norm(n); N = [n]
    for i in range(1, len(P)): n = n - T[i] * n.dot(T[i]); n = n / (np.linalg.norm(n) + 1e-12); N.append(n)
    return np.array(N)
def render(s, out, draft=False, spp=160):
    use(s)
    import bpy, lib as L_
    from lib import nodes, mat, noise, ramp, norm
    W_, H_ = (540, 450) if draft else (1080, 900); sc = L_.start(W_, H_, 40 if draft else spp); L_.LOOKS = 1
    class Dyed(L_.Wool):
        COAT, DOWN = (12000, 5000) if draft else (60000, 26000)
        def __init__(q, colour):
            super().__init__(); c = lin(colour); soft = {q.core: (.66, .74), q.coat: (.82, .98), q.down: (.86, 1.)}
            for m in (q.core, q.coat, q.down):
                for n in m.node_tree.nodes:
                    if n.type == 'VALTORGB' and any(l.from_node.type == 'HAIR_INFO' for k in n.inputs for l in k.links):
                        for e, v in zip(n.color_ramp.elements, soft[m]): e.color = (*np.clip(c * v * 1.10, 0, 1), 1)
        def yarn(q, P, rho, rid, N, seed=1, plies=6, pitch=.019):
            """thick soft yarn: more and flatter plies than the thin one, and a denser coat"""
            g = np.random.default_rng(seed); S, K, _ = P.shape; T = norm(np.gradient(P, axis=1)); n1 = norm(N - (N * T).sum(2, keepdims=True) * T); n2 = np.cross(T, n1); d = np.linalg.norm(np.diff(P, axis=1), axis=2); Ln = np.concatenate([np.zeros((S, 1)), np.cumsum(d, 1)], 1); w = Ln * 1000; ph = g.uniform(0, 6.28, (S, 4)); thick = 1 + .03 * np.sin(w / 13 + ph[:, :1]) + .02 * np.sin(w / 5 + ph[:, 1:2]); turn = Ln / pitch * 2 * np.pi + .25 * np.sin(w / 17 + ph[:, 2:3]) + ph[:, 3:4]; C, O = [], []
            for k in range(plies): a = turn + k * 2 * np.pi / plies; o = np.cos(a)[..., None] * n1 + np.sin(a)[..., None] * n2; C.append(P + (rho * thick)[..., None] * .60 * o); O.append(o)
            C, O = np.stack(C, 1), np.stack(O, 1); rp = rho * .42 * thick; q.curves(C.reshape(-1, K, 3), np.repeat(rp[:, None], plies, 1).reshape(-1, K) * .96, 1, q.core); q.curves(P, rho * .62 * thick, 1, q.core)
            seg = np.concatenate([d, d[:, -1:]], 1); tot = seg.sum(); cum = np.cumsum(seg.ravel()); mean = d.mean(); TC = norm(np.gradient(C, axis=2)); M1 = norm(O - (O * TC).sum(3, keepdims=True) * TC); M2 = np.cross(TC, M1)
            def pick(n): i = np.minimum(np.searchsorted(cum, g.uniform(0, cum[-1], n)), S * K - 1); return i // K, i % K
            def along(A_, si, qi, kf): kf = np.clip(kf, 0, K - 1.001); k = kf.astype(int); f = (kf - k)[..., None]; return A_[si, qi, k] * (1 - f) + A_[si, qi, k + 1] * f
            n = int(tot * q.COAT); si, ki = pick(n); qi = g.integers(0, plies, n); u = np.linspace(-.5, .5, 6)[:, None]; kf = ki + g.random(n) + u * g.uniform(.0035, .0085, n) / mean; S2, Q2 = np.broadcast_to(si, kf.shape), np.broadcast_to(qi, kf.shape); fi = g.uniform(-1.8, 1.8, n) + u * 2 * g.normal(0, .62, n) + (2 * u) ** 2 * g.normal(0, .35, n); lift = .985 + .07 * g.random(n) + (2 * u) ** 2 * g.uniform(0, .26, n) ** 1.4; r = along(np.repeat(rp[:, None, :, None], plies, 1), S2, Q2, kf)[..., 0]
            p = along(C, S2, Q2, kf) + (r * lift)[..., None] * (np.cos(fi)[..., None] * along(M1, S2, Q2, kf) + np.sin(fi)[..., None] * along(M2, S2, Q2, kf)); q.curves(p.transpose(1, 0, 2), (g.uniform(.000017, .000031, n) * (1.5 if draft else 1) * np.array([.55, .9, 1, 1, .9, .5])[:, None]).T, 1, q.coat, True)
            n = int(tot * q.DOWN); si, ki = pick(n); ki = np.clip(ki, 1, K - 2); qi = g.integers(0, plies, n); a = g.uniform(-1.7, 1.7, n)[:, None]; o = np.cos(a) * M1[si, qi, ki] + np.sin(a) * M2[si, qi, ki]; t = TC[si, qi, ki] * np.where(g.random(n) < .5, -1, 1)[:, None]; b = np.cross(o, t); Lf = np.minimum(g.lognormal(-6.10, .45, n), .0062)[:, None]; up = g.random(n)[:, None] ** 1.3 * 1.2; curl = g.normal(0, 1.0, (n, 1)); p = C[si, qi, ki] + o * rp[si, ki][:, None] * .9; pts = [p]; dr = t + o * up + b * curl * .3
            for i in range(6): dr = norm(dr); p = p + dr * Lf / 6; pts.append(p); dr = dr + b * curl * .34 - o * .10 * up + g.normal(0, .17, (n, 3))
            q.curves(np.stack(pts, 1), np.linspace(1, .45, 7)[None] * g.uniform(.000012, .000021, (n, 1)) * (1.5 if draft else 1), 1, q.down, True)
    wools = {}
    for i, (P, col, *rho) in enumerate(s['yarns']):
        if len(P) < 4: continue
        w = wools.setdefault(col, Dyed(col)); p = P * .001; w.yarn(p[None], (rho[0] if rho else RHO) * .001, 1, frame(P)[None], seed=20 + i)
    bam = L_.scan('oak_veneer_01', .30, 1.75, (1., .92, .76), .12, rot=(0, 0, math.radians(90)), bump_=.25, rough=.36)
    for n in s['needles']:
        x = np.concatenate([np.linspace(max(-62, min(62, n.end)), n.tip, 70)[:-1], n.tip + np.linspace(1, 0, 40) * 14 * np.sign(n.end - n.tip)]); x = np.concatenate([x, n.end + np.linspace(0, 1, 40) * 14 * np.sign(n.tip - n.end)]) if getattr(n, 'both', False) else x; x = np.unique(np.round(x, 4)); x = x if n.end < n.tip else x[::-1]; x = x[np.abs(x) < 63]; P = np.array([n.at(v) for v in x]) * .001; dl = (np.minimum(np.abs(x - n.tip), np.abs(x - n.end)) if getattr(n, 'both', False) else np.abs(x - n.tip)) * math.sqrt(1 + n.sy ** 2 + n.sz ** 2); r = n.r * (np.full(len(x), 1.) if n.blunt else np.clip(np.where(dl < 1.0, .24 * np.sqrt(np.clip(dl, 0, 1) * (2 - np.clip(dl, 0, 1))), .24 + .76 * np.clip((dl - 1.0) / 11.5, 0, 1) ** .75), .02, 1)) * .001; L_.tube(P, r, bam, 40)
    if s.get('more'): s['more'](L_)
    bg = mat('paper', (.735, .715, .685), .9, .1); g = L_.mesh('bg', [(-2, -2, -.034), (2, -2, -.034), (2, 2, -.034), (-2, 2, -.034)], [(0, 1, 2, 3)]); g.data.materials.append(bg)
    c = bpy.data.cameras.new('C'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 30; w = FRAME['w']; c.lens = 30 * 520 / (w * H_ / W_); c.clip_start = .01; o = L_.link(bpy.data.objects.new('C', c)); o.location = (FRAME['cx'] * .001, FRAME['cy'] * .001, .520); sc.camera = o
    L_.area((-.30, .30, .42), (0, -.01, 0), .18, 4.4, (1, .97, .92)); L_.area((.34, .05, .40), (0, -.01, 0), .30, 1.1, (.96, .98, 1)); L_.world((.96, .98, 1), .72)
    f = sc.render.image_settings; f.file_format = 'PNG'; f.color_mode = 'RGB'; f.color_depth = '16'; sc.render.filepath = out.rsplit('.', 1)[0] + '.png'; bpy.ops.render.render(write_still=True)

if __name__ == '__main__' and sys.argv[1] == 'render':
    import os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); t0 = time.time(); name, n, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]; render(STEPS[(name, n)](), out, 'draft' in sys.argv[5:]); print('DONE', name, n, round(time.time() - t0, 1), 's')
