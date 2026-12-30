# Real yarn for every stitch: each row is one strand that loops through the row below, spun from plies, with loose fibres.
# Units: metres. Fabric coordinates: x across, y along the length, z out of the right side.
import numpy as np, json, os

TAU = 2 * np.pi
def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# pattern tables: k(r, c, n) = 1 knit, 0 purl on the right side, 2 yarn over (same rules as the page; r starts at 1)
K = dict(
    garter=lambda r, c, n: r % 2, stock=lambda r, c, n: 1 + 0 * r,
    rib1=lambda r, c, n: (c % 2 == 0) * 1, rib2=lambda r, c, n: (c % 4 < 2) * 1, rib3=lambda r, c, n: (c % 6 < 3) * 1,
    cable=lambda r, c, n: np.where((c < 3) | (c >= n - 3), r % 2, ((c - 3) % 8 > 1) * 1),
    brioche=lambda r, c, n: (c % 2 == 0) * 1,
    check=lambda r, c, n: (((c % 8) < 4) == (((r - 1) % 8) < 4)) * 1,
    twill=lambda r, c, n: ((((c - ((r - 1) % 8) // 2) % 4) + 4) % 4 < 2) * 1,
    seed=lambda r, c, n: (r + c) % 2, moss2=lambda r, c, n: ((c % 4 < 2) == ((r - 1) % 4 < 2)) * 1)

# how each fabric relaxes: stitches and rows per 10 cm (medium yarn), loop height in rows, depth, width share of purl columns, rib depth
FAB = dict(
    garter=dict(sts=21, rows=42, H=1.42, D=1.25), stock=dict(sts=22, rows=28, H=1.02, D=1.0),
    rib1=dict(sts=26, rows=29, H=1.02, D=1.0, pw=.62, rz=1.15), rib2=dict(sts=26, rows=29, H=1.02, D=1.0, pw=.72, rz=1.2), rib3=dict(sts=25, rows=29, H=1.02, D=1.0, pw=.8, rz=1.2),
    cable=dict(sts=27, rows=30, H=1.02, D=1.0, pw=.80, rz=.9), brioche=dict(sts=19, rows=22, H=1.02, D=1.05, pw=.5, rz=1.75),
    check=dict(sts=22, rows=31, H=1.08, D=1.05, rz=.42), twill=dict(sts=25, rows=29, H=1.02, D=1.0, rz=.75), seed=dict(sts=21, rows=36, H=1.22, D=1.15),
    moss2=dict(sts=22, rows=32, H=1.12, D=1.1, rz=.34), mesh=dict(sts=15.5, rows=20))

def fabric(pat, n, R, sts=None, rows=None, m=20, seed=5, r0=1, wob=1.0):
    """yarn centre lines in fabric space -> dict(x, y, z [R, n*m+1], row, rho). Rows are r0 .. r0+R-1."""
    if pat == 'mesh': return openwork(n, R, .1 / (sts or FAB[pat]['sts']), .1 / (rows or FAB[pat]['rows']), seed, r0, wob)
    f = FAB[pat]; a = .1 / (sts or f['sts']); b = .1 / (rows or f['rows']); g = np.random.default_rng(seed); rho = f.get('rho', .262) * .1 / 22 * (22 / (sts or f['sts'])) ** .35
    if pat == 'brioche': rho *= 1.22
    H, D = f['H'] * b, f['D'] * rho; r = np.arange(R + 2)[:, None] + r0; c = np.arange(n)[None, :]
    k = K[pat](r, c, n); k = np.broadcast_to(k, (R + 2, n)); s = np.where(k == 0, -1., 1.)
    # columns: width and depth (ribs pull their purl columns narrow and back)
    knitcol = s[:R + 2].astype(float); rz = f.get('rz', 0) * rho; yy_n = R + 2
    if pat in ('rib1', 'rib2', 'rib3', 'cable', 'brioche'):
        w = np.where(K[pat](np.array([[2]]), c, n)[0] > 0, 1., f['pw']); w = w / w.mean() * a; wid = w; edge = np.concatenate([[0], np.cumsum(w)]); X0 = (edge[:-1] + edge[1:]) / 2
        if pat == 'cable': isk = np.where((c[0] < 3) | (c[0] >= n - 3), .35, np.where((c[0] - 3) % 8 > 1, 1., -1.))
        else: isk = np.where(K[pat](np.array([[2]]), c, n)[0] > 0, 1., -1.)
        if pat == 'rib2': isk = isk * np.where(c[0] % 4 < 2, 1, 1.)
        Z0 = np.tile(isk * rz * .5, (yy_n, 1))
        if pat in ('rib3',): Z0 = Z0 + np.where(c[0] % 3 == 1, .22 * rho * isk, 0)
    else:
        wid = np.full(n, a); X0 = (np.arange(n) + .5) * a; Z0 = knitcol * rz * .5
        if rz:  # let the relief swell gently inside each block
            q = np.pad(Z0, 1, mode='edge'); Z0 = (q[1:-1, 1:-1] * 2 + q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 6
    XC = np.tile(X0, (yy_n, 1))
    if pat == 'cable':
        rr = np.arange(yy_n) + r0
        for q in range(3, n - 3, 8):
            cs = np.arange(q + 2, q + 8)
            if cs[-1] >= n: break
            mid = X0[cs].mean(); half = X0[cs] - mid; wk = wid[cs[0]]; ph = (rr - 4.6) / 8; turn = np.floor(ph); fr = ph - turn; sw = turn + .75 * sm(0, .70, fr) + .25 * np.clip(fr / .70, 0, 1); ang = np.pi * sw
            for j, col in enumerate(cs):   # two ropes of three stitches; the one on the right always passes in front, to the left
                side = -1 if j < 3 else 1; i3 = j % 3 - 1; over = np.sin(ang) * side; pinch = 1 - .20 * np.abs(np.sin(ang))
                XC[:, col] = mid + np.cos(ang) * side * wk * 1.42 * (1 - .06 * np.abs(np.sin(ang))) + i3 * wk * .93 * pinch
                Z0[:, col] = rz * .35 + rho * (1.0 - .75 * i3 * i3) + over * rho * 1.9
    hand = wob * (.05 * g.standard_normal((R, n)))   # a hand-knitter's unevenness
    t = np.arange(m) / m * TAU; q = np.minimum((t / (np.pi / 2)).astype(int), 3); tau = t - q * np.pi / 2; e = (1 - np.cos(2 * tau)) / 2
    sl = np.concatenate([s[:, :1], s], 1); sr = np.concatenate([s, s[:, -1:]], 1); S = s[:R]
    key = np.stack([-(sl[:R, :-1] + S) / 2, S, -s[1:R + 1], S, -(S + sr[:R, 1:]) / 2], 2) * D
    z = key[:, :, q] * (1 - e) + key[:, :, q + 1] * e
    A = f.get('A', .30); lx = t / TAU - .5 + A * np.sin(2 * t) / 1.0 * np.where(np.abs(t - np.pi) < np.pi / 2, 1.0, .92)
    ly = -np.cos(t); low = np.where(np.cos(t) > 0, 1., 0.)
    Hs = H * (1 + hand[:, :, None]); y = ly * Hs
    lx = np.broadcast_to(lx, (R, n, m)).copy()
    row = np.arange(R)[:, None, None]; yy = row + y / b                     # continuous row coordinate
    cc = np.arange(n)[None, :, None] + lx + .5                              # continuous column coordinate (centre = +.5)
    # take the position from the nearest columns, blended, so crossing columns carry their loops with them
    cl = np.clip(np.floor(cc - .5).astype(int), 0, n - 1); cr = np.clip(cl + 1, 0, n - 1); fr = sm(.28, .72, cc - .5 - cl); fr = np.where(cr == cl, 0, fr); fr = np.where(cc < .5, 0, fr)
    yi = np.clip(yy, 0, yy_n - 1.001); y0 = yi.astype(int); yf = yi - y0
    def at(F, col): return F[y0, col] * (1 - yf) + F[y0 + 1, col] * yf
    x = (at(XC, cl) + (cc - .5 - cl) * wid[cl]) * (1 - fr) + (at(XC, cr) + (cc - .5 - cr) * wid[cr]) * fr
    z = z + at(Z0, cl) * (1 - fr) + at(Z0, cr) * fr
    ph = g.uniform(0, 6.28, 6); yb = yy * b; xw = x * 1000; yw = yb * 1000
    yb = yb + wob * (.10 * b * np.sin(xw / 19 + ph[0] + yw / 47) + .07 * b * np.sin(xw / 8.3 + ph[1] - yw / 23)); x = x + wob * (.07 * a * np.sin(yw / 16 + ph[2]) + .05 * a * np.sin(yw / 6.1 + xw / 31 + ph[3]) + .035 * a * g.standard_normal((R, n))[:, :, None])
    x, y, z = [v.reshape(R, n * m) for v in (x, yb, z)]
    # turn at the edges: the yarn climbs to the next row, once on each side
    k2 = 7; th = np.linspace(0, np.pi, k2 + 2)[1:-1]; W = X0[-1] + wid[-1] / 2; ex, ey, ez = [], [], []
    for i in range(R):
        right = i % 2 == 0; X1 = W if right else 0.; sgn = 1 if right else -1; ya = y[i, -1 if right else 0]; yb2 = y[i + 1, -1 if right else 0] if i + 1 < R else ya + b
        ex.append(X1 + sgn * np.sin(th) * rho * 1.25); ey.append(ya + (yb2 - ya) * (1 - np.cos(th)) / 2); ez.append(z[i, -1 if right else 0] * (1 - th / np.pi) + (z[min(i + 1, R - 1), -1 if right else 0]) * th / np.pi)
    out = dict(x=x, y=y, z=z, row=np.arange(R) + r0, rho=rho, W=W, L=R * b, a=a, b=b, turn=(np.array(ex), np.array(ey), np.array(ez)), n=n, R=R, m=m)
    if pat == 'brioche':   # the tucked strand behind every knit column fills the valleys
        t2 = np.arange(n * m) / m * TAU; col = np.arange(n * m) / m; x2 = np.interp(col, np.concatenate([[0], np.arange(n) + .5, [n]]), np.concatenate([[0], X0, [W]])); up = np.cos(col * np.pi)
        y2 = np.arange(R)[:, None] * b + up * H * .62 + .5 * b; z2 = np.broadcast_to(-rho * .95 + up * rho * .25, y2.shape); out['tuck'] = (np.broadcast_to(x2, y2.shape), y2, z2)
    return out

def openwork(n, R, a, b, seed, r0, wob):
    """yarn over, two together, on every row, one plain stitch at each edge. The repeat was relaxed in cell.py; front rows are
    worked right to left, and a back row is the same row turned round, which is why the two sides look alike."""
    c = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cell.json'))); u = np.array(c['p']); W, B = c['W'], c['B']; g = np.random.default_rng(seed); m = (n - 2) // 2; rho = 2 * a / W; width = n * a; cy = u[:, 1].mean()
    foot = int(np.argmin(np.where(np.arange(len(u)) > len(u) * .45, u[:, 1], 99))); loop = u[foot - 5:]; first = u[:14]       # the two-together alone, from behind to its left leg; the left foot of the stitch before
    S = np.array([2 * a / W, b / B, rho]); xs = (2 * np.arange(m) + 2) * a; xl, xr = .66 * a, width - .66 * a; q = [loop * S + [xr, 0, 0]]
    for j in range(m - 1, -1, -1):
        p = u * S; gap = (xr if j == m - 1 else xs[j + 1]) - xs[j]; k = np.clip((u[:, 0] - 3.2) / (W - 1.3 - 3.2), 0, 1) * np.where(np.arange(len(u)) < foot, 1, 0); p[:, 0] += k * (gap - 2 * a); q.append(p + [xs[j], 0, 0])
    q += [first * S + [xs[0] - 2 * a, 0, 0], loop * S + [xl, 0, 0], first[:11] * S + [xl - 2 * a, 0, 0]]; C = np.vstack(q); C[:, 1] -= cy * b / B; keep = np.concatenate([[True], np.linalg.norm(np.diff(C, axis=0), axis=1) > 1e-7]); C = C[keep]
    for _ in range(2): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); P = int(d[-1] / (rho * .62)); s = np.linspace(0, d[-1], P); C = np.stack([np.interp(s, d, C[:, i]) for i in range(3)], 1); rows, ph = [], g.uniform(0, 6.28, 6)
    def lay(i, turned):
        p = C * [-1, 1, -1] + [width, 0, 0] if turned else C.copy(); p[:, 1] += i * b; X, Yw = p[:, 0] * 1000, p[:, 1] * 1000
        p[:, 1] += wob * b * (.12 * np.sin(X / 21 + ph[0] + Yw / 47) + .08 * np.sin(X / 9.1 + ph[1] - Yw / 25)); p[:, 0] += wob * a * (.10 * np.sin(Yw / 17 + ph[2]) + .07 * np.sin(Yw / 6.7 + X / 31 + ph[3])); return p
    for i in range(R):
        p, z = lay(i, (i + r0) % 2 == 0), lay(i + 1, (i + 1 + r0) % 2 == 0); e, f = p[-1], z[0]; side = -1 if (i + r0) % 2 else 1; t = np.linspace(0, 1, 9)[1:-1, None]; arc = e * (1 - t) + f * t; arc[:, 0] += side * np.sin(np.pi * t[:, 0]) * rho * 1.3; rows.append(np.vstack([p, arc]))
    return dict(path=np.array(rows), row=np.arange(R) + r0, rho=rho, W=width, L=R * b, a=a, b=b, n=n, R=R)

def strands(fab):
    """rows (and tucks) joined with their edge turns -> list of (pts [S, P, 3], row [S])"""
    if 'path' in fab: return [(fab['path'], fab['row'])]
    ex, ey, ez = fab['turn']; R = fab['R']; body = np.stack([fab['x'], fab['y'], fab['z']], 2); arc = np.stack([ex, ey, ez], 2); rows = []
    for i in range(R):
        right = i % 2 == 0; rows.append(np.concatenate([body[i], arc[i]]) if right else np.concatenate([arc[i][::-1], body[i]]))
    res = [(np.array(rows), fab['row'])]
    if 'tuck' in fab: res.append((np.stack(fab['tuck'], 2), fab['row']))
    return res

def spin(P, rho, plies=4, pitch=.0074, seed=1, N=None):
    """twist plies round the centre lines. P [S, K, 3] world space, N guide normals"""
    T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-12
    if N is None: N = np.broadcast_to(np.array([0, 0, 1.]), P.shape)
    n1 = N - (N * T).sum(2, keepdims=True) * T; n1 /= np.linalg.norm(n1, axis=2, keepdims=True) + 1e-9; n2 = np.cross(T, n1)
    d = np.linalg.norm(np.diff(P, axis=1), axis=2); L = np.concatenate([np.zeros((len(P), 1)), np.cumsum(d, 1)], 1); g = np.random.default_rng(seed); p0 = g.uniform(0, TAU, (len(P), 1)); out = []
    for q in range(plies):
        a = L / pitch * TAU + p0 + q * TAU / plies; out.append(P + rho * .56 * (np.cos(a)[..., None] * n1 + np.sin(a)[..., None] * n2))
    return np.concatenate(out), np.full((len(P) * plies, P.shape[1]), rho * .50), T, n1, n2

def fuzz(P, T, n1, n2, rho, per=9, seed=2, length=(.0016, .0052), keep=None):
    """loose fibres standing off the yarn -> pts [F, 5, 3], index of the strand they belong to"""
    g = np.random.default_rng(seed); S, Kk, _ = P.shape; F = S * Kk * per // 20; si = g.integers(0, S, F); ki = g.integers(1, Kk - 1, F)
    if keep is not None:
        ok = keep[si, ki]; si, ki = si[ok], ki[ok]; F = len(si)
    a = g.uniform(0, TAU, F)[:, None]; o = np.cos(a) * n1[si, ki] + np.sin(a) * n2[si, ki]; t = T[si, ki] * np.where(g.random(F) < .5, -1, 1)[:, None]; side = np.cross(o, t)
    L = g.uniform(*length, F)[:, None]; lift = g.uniform(.15, .85, F)[:, None] ** 1.4; curl = g.normal(0, .55, (F, 1)); p = P[si, ki] + o * rho * .9; pts = [p]
    d = t + o * lift + side * curl * .3
    for i in range(4):
        d = d / np.linalg.norm(d, axis=1, keepdims=True); p = p + d * L / 4; pts.append(p); d = d + side * curl * .28 - o * .12 * lift + g.normal(0, .16, (F, 3))
    return np.stack(pts, 1), si
