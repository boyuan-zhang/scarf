# The scarf worn: once round the neck of a tailor's dress form, both ends in front. Run by shot.py.
# Lengths in metres; the top of the neck is z = 0, the viewer stands at -y.

# ---------------------------------------------------------------- the dress form
#            height   half width  front  back   squareness
FORM = np.array([(.000, .0545, .0550, .0555, 2.0), (-.030, .0545, .0555, .0565, 2.0), (-.056, .0575, .0585, .0620, 2.0), (-.073, .0660, .0635, .0690, 2.05), (-.085, .0900, .0680, .0760, 2.1), (-.097, .1200, .0735, .0830, 2.15), (-.111, .1500, .0810, .0900, 2.2), (-.129, .1730, .0890, .0960, 2.3), (-.151, .1855, .0970, .1000, 2.35), (-.180, .1870, .1050, .1020, 2.4), (-.220, .1800, .1140, .1020, 2.4), (-.265, .1745, .1210, .1000, 2.4), (-.315, .1720, .1240, .0970, 2.4), (-.375, .1660, .1200, .0920, 2.4), (-.445, .1550, .1110, .0860, 2.35), (-.525, .1440, .1030, .0800, 2.3), (-.640, .1400, .1000, .0780, 2.3)])
def spline(t, Q, x):
    """natural cubic spline through Q at t"""
    t, Q = np.asarray(t, float), np.asarray(Q, float); n = len(t); h = np.diff(t); A = np.eye(n); B = np.zeros_like(Q)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; B[i] = 6 * ((Q[i + 1] - Q[i]) / h[i] - (Q[i] - Q[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, B); j = np.clip(np.searchsorted(t, x) - 1, 0, n - 2); d = (x - t[j])[:, None]; e = (t[j + 1] - x)[:, None]; hh = h[j][:, None]
    return (M[j] * e ** 3 + M[j + 1] * d ** 3) / (6 * hh) + (Q[j] / hh - M[j] * hh / 6) * e + (Q[j + 1] / hh - M[j + 1] * hh / 6) * d
_t = np.concatenate([[0], np.cumsum(np.hypot(np.diff(FORM[:, 0]), np.diff(FORM[:, 1])))]); _x = np.linspace(0, _t[-1], 700); PRO = spline(_t, FORM, _x); PRO = PRO[np.argsort(-PRO[:, 0], kind='stable')]; _zz = PRO[::-1, 0] + np.arange(len(PRO)) * 1e-9
def section(z): return [np.interp(z, _zz, PRO[::-1, k]) for k in range(1, 5)]
def mound(x, z): return .0125 * (np.exp(-(((x - .072) / .052) ** 2 + ((z + .285) / .062) ** 2)) + np.exp(-(((x + .072) / .052) ** 2 + ((z + .285) / .062) ** 2)))
def inside(p):
    """below 0 inside the form, above 0 outside; close to a distance near the skin"""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; a, bf, bb, n = section(z); b = np.where(y < 0, bf + mound(x, z), bb); r = (np.abs(x / a) ** n + np.abs(y / b) ** n) ** (1 / n); return (r - 1) * np.sqrt(x * x + y * y + 1e-9) / np.maximum(r, 1e-6)
def skin(p, e=.0006):
    """distance to the form and the way out"""
    f = inside(p); g = np.stack([(inside(p + e * np.eye(3)[k]) - inside(p - e * np.eye(3)[k])) / (2 * e) for k in range(3)], -1); m = np.linalg.norm(g, axis=-1); m = np.maximum(m, .35); return f / m, g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9)
def front(x, z): a, bf, bb, n = section(np.asarray(z, float)); return -(bf + mound(x, z)) * (1 - np.clip(np.abs(x / a), 0, .98) ** n) ** (1 / n)

# ---------------------------------------------------------------- where the scarf goes: middle line, across direction, how tightly it is gathered, folds
def F(x, z, off): return (x, float(front(x, z)) - off, z)
WAY = [  # position, across (outer or lower edge -> edge next to the neck), gather, folds, fold phase
    (F(-.090, -.330, .015), (1, 0, 0), .42, 1.5, .00), (F(-.088, -.275, .017), (1, 0, .02), .58, 1.5, .10), (F(-.084, -.218, .021), (1, 0, .06), .84, 1.55, .20), (F(-.077, -.160, .029), (.95, .02, .25), 1.15, 1.7, .10),
    ((-.0745, -.066, -.102), (.80, .16, .56), 1.50, 2.0, .00), ((-.0830, -.022, -.0640), (.62, .06, .78), 1.66, 2.3, .0), ((-.0790, .030, -.0510), (.42, -.18, .88), 1.70, 2.5, 0), ((-.0450, .0740, -.0470), (.22, -.36, .90), 1.70, 2.5, 0), ((0, .0880, -.0460), (0, -.40, .91), 1.70, 2.5, 0),
    ((.0450, .0740, -.0470), (-.22, -.36, .90), 1.70, 2.5, 0), ((.0790, .030, -.0520), (-.42, -.18, .88), 1.70, 2.5, 0), ((.0860, -.020, -.0680), (-.48, .12, .86), 1.66, 2.5, 0), ((.0750, -.066, -.0940), (-.36, .36, .86), 1.60, 2.5, 0), ((.0430, -.1000, -.1200), (-.18, .46, .87), 1.52, 2.5, .1),
    ((0, -.1140, -.1310), (0, .48, .87), 1.48, 2.5, .2), ((-.0480, -.1060, -.1210), (.18, .46, .87), 1.52, 2.5, .1), ((-.0900, -.0720, -.0940), (.36, .34, .86), 1.60, 2.5, 0), ((-.1160, -.0200, -.0720), (.50, .10, .86), 1.66, 2.5, 0),
    ((-.1090, .0400, -.0620), (.42, -.18, .88), 1.70, 2.5, 0), ((-.0600, .1010, -.0560), (.20, -.36, .90), 1.70, 2.5, 0), ((0, .1190, -.0550), (0, -.40, .91), 1.70, 2.5, 0), ((.0620, .1010, -.0560), (-.20, -.36, .90), 1.70, 2.5, 0),
    ((.1110, .0400, -.0610), (-.46, -.14, .87), 1.68, 2.5, 0), ((.1215, -.0220, -.0720), (-.66, .06, .75), 1.62, 2.3, 0), ((.1130, -.0780, -.1060), (-.82, .16, .54), 1.45, 2.0, .0), ((.0990, -.1180, -.1560), (-.96, .05, .25), 1.10, 1.7, -.10),
    (F(.091, -.210, .024), (-1, 0, .06), .84, 1.55, -.20), (F(.088, -.258, .019), (-1, 0, .02), .66, 1.5, -.10), (F(.087, -.305, .017), (-1, 0, 0), .52, 1.5, .0), (F(.090, -.350, .016), (-1, 0, 0), .44, 1.5, .05)]
def drape(J=230, I=31):
    C = np.array([w[0] for w in WAY]); A = np.array([np.array(w[1]) / np.linalg.norm(w[1]) for w in WAY]); Q = np.array([w[2:] for w in WAY], float); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); x = np.linspace(0, t[-1], 1500); c = spline(t, C, x); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); x = np.interp(np.linspace(0, l[-1], J), l, x)
    c, a = spline(t, C, x), spline(t, A, x); q = np.stack([np.interp(x, t, Q[:, k]) for k in range(3)], 1); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = a - T * (a * T).sum(1)[:, None]; a /= np.linalg.norm(a, axis=1)[:, None]; N = np.cross(a, T); s = np.linspace(0, 1, 12 * (I - 1) + 1); P = np.zeros((J, I, 3)); d = W / (len(s) - 1)
    for j in range(J):
        psi = q[j, 0] * np.cos(TAU * q[j, 1] * s + q[j, 2]); u, v = [np.concatenate([[0], np.cumsum((f(psi)[1:] + f(psi)[:-1]) / 2 * d)]) for f in (np.cos, np.sin)]; u -= (u[0] + u[-1]) / 2; v -= (v.max() + v.min()) / 2; P[j] = c[j] + (u[:, None] * a[j] + v[:, None] * N[j])[::12]
    return P, l[-1]

P0, LEN = drape(); print('length', round(LEN, 3), 'clear of the form by', round(float(skin(P0)[0].min()) * 1000, 1), 'mm')

# ---------------------------------------------------------------- let it settle: a small cloth solver. Later layers lie outside earlier ones
def settle(P, steps=60, dt=.010, h=.0080, clear=.0052, inner=5, grav=1.6, bend=.035, hold=.045, talk=False):
    J, I, _ = P.shape; X = P.astype(np.float64).copy(); V = np.zeros_like(X); Ls = np.linalg.norm(np.diff(X[:, I // 2], axis=0), axis=1).mean(); Lu = W / (I - 1); rs = .45 * np.linalg.norm(np.diff(X, axis=0), axis=2) + .55 * Ls; free = np.ones((J, I, 1)); back = X[..., 1] > .040; free[back] = 0; jj = np.repeat(np.arange(J), I); ii = np.tile(np.arange(I), J)
    def pull(a, b, rest, k):
        d = X[b] - X[a]; l = np.linalg.norm(d, axis=-1, keepdims=True) + 1e-12; wa, wb = free[a], free[b]; c = d * (l - rest) / l * k / np.maximum(wa + wb, 1); X[a] += c * wa; X[b] -= c * wb
    pairs = None
    for st in range(steps):
        V[..., 2] -= grav * dt; V *= .965 * free; old = X.copy(); X += V * dt
        if st % 4 == 0:   # which places of a later layer lie over an earlier one, and which folds touch
            q = X.reshape(-1, 3).astype(np.float32); G = skin(X)[1].reshape(-1, 3).astype(np.float32); dep = (q * G).sum(1)[:, None] - G @ q.T; n2 = (q * q).sum(1); D2 = n2[:, None] + n2[None] - 2 * (q @ q.T); lat = D2 - dep * dep; dj = jj[:, None] - jj[None]; b1, a1 = np.nonzero((dj > 16) & (lat < .0085 ** 2) & (dep < h) & (dep > -.045)); b2, a2 = np.nonzero((dj >= 0) & (dj <= 16) & (D2 < (h * .95) ** 2) & (np.maximum(np.abs(dj) * Ls / Lu, np.abs(ii[:, None] - ii[None])) > 3.5) & (jj[:, None] * I + ii[:, None] > jj[None] * I + ii[None]))
        for k in range(inner):
            for p in (0, 1): pull(np.s_[p:J - 1:2], np.s_[p + 1:J:2], rs[p::2, :, None], .9); pull(np.s_[:, p:I - 1:2], np.s_[:, p + 1:I:2], Lu, .9)
            dg = math.hypot(Ls, Lu)
            for p in (0, 1): pull(np.s_[p:J - 1:2, :-1], np.s_[p + 1:J:2, 1:], dg, .12); pull(np.s_[p:J - 1:2, 1:], np.s_[p + 1:J:2, :-1], dg, .12)
            for p in (0, 1, 2, 3): pull(np.s_[:, p:I - 2:4], np.s_[:, p + 2:I:4], 2 * Lu, bend); pull(np.s_[p:J - 2:4], np.s_[p + 2:J:4], 2 * Ls, bend)
            if k % 2 == 1:
                Y_ = X.reshape(-1, 3); c = np.zeros_like(Y_); m = np.zeros(len(Y_)); fr = free.reshape(-1)
                for b, a, own in ((b1, a1, False), (b2, a2, True)):
                    d = Y_[b] - Y_[a]
                    if own: l = np.linalg.norm(d, axis=1) + 1e-9; g = d / l[:, None]; e = h * .95 - l
                    else: g = G[b]; e = h - (d * g).sum(1)
                    k_ = e > 0; g, e, bb, aa = g[k_], e[k_], b[k_], a[k_]; np.add.at(c, bb, g * (e * .5)[:, None]); np.add.at(c, aa, -g * (e * .5)[:, None]); np.add.at(m, bb, 1); np.add.at(m, aa, 1)
                X += (c / np.maximum(m, 1)[:, None] * 1.3 * fr[:, None]).reshape(J, I, 3)
                f, g = skin(X); w = np.clip(clear - f, 0, None)[..., None]; X += w * g * free; touch = w > 0
        V = (X - old) / dt; V *= np.where(touch, .55, 1); sp = np.linalg.norm(V, axis=2, keepdims=True); V *= np.minimum(1, .5 / np.maximum(sp, 1e-6))
        X += (P - X) * hold * free
        if talk and st % 20 == 0: print(st, 'speed', round(float(sp.mean()), 3), 'overlaps', int((dep[b1, a1] < h * .5).sum()), 'pairs', len(b1), len(b2), flush=True)
    for _ in range(3): X[1:-1, 1:-1] = X[1:-1, 1:-1] * .6 + .1 * (X[:-2, 1:-1] + X[2:, 1:-1] + X[1:-1, :-2] + X[1:-1, 2:]); X[1:-1, [0, -1]] = X[1:-1, [0, -1]] * .6 + .2 * (X[:-2, [0, -1]] + X[2:, [0, -1]])
    return X
def finer(P, J2, I2):
    def along(Q, n): t = np.arange(len(Q), dtype=float); return spline(t, Q.reshape(len(Q), -1), np.linspace(0, len(Q) - 1, n)).reshape((n,) + Q.shape[1:])
    return along(along(P, J2).transpose(1, 0, 2), I2).transpose(1, 0, 2)
import hashlib
_key = OUTDIR + '/neck-' + hashlib.md5(repr((WAY, FORM.tolist(), W, settle.__defaults__, settle.__code__.co_code)).encode()).hexdigest()[:10] + '.npy'   # the settled cloth is the same for every stitch pattern
if os.path.exists(_key): P1 = np.load(_key)
else: P1 = settle(P0, talk='talk' in sys.argv); np.save(_key[:-4] + f'-{os.getpid()}.npy', P1); os.replace(_key[:-4] + f'-{os.getpid()}.npy', _key)
S = Surf(finer(P1, 900, 91))
print('settled', round(time.time() - t0, 1), 's, clear of the form by', round(float(skin(P1)[0].min()) * 1000, 1), 'mm; ends at', np.round([P1[0, :, 2].mean(), P1[-1, :, 2].mean()], 3), 'length', round(float(S.L), 3))

# ---------------------------------------------------------------- the room: linen form, oak cap, limewashed wall
wall = grid('wall', np.stack(np.meshgrid([-3., 3.], [.215], [-3., 3.], indexing='ij'), -1).reshape(2, 2, 3), scan('painted_plaster_wall', 1.35, 1.38, (1.03, 1.0, .955), .75, rot=(math.radians(90), 0, 0), bump_=.9))
def on_form(q, z, out=0.):
    a, bf, bb, n = section(np.asarray(z, float)); q, z = np.broadcast_arrays(np.asarray(q, float), np.asarray(z, float)); cs, sn = np.cos(q), np.sin(q); x = a * np.sign(cs) * np.abs(cs) ** (2 / n); b = np.where(sn < 0, bf, bb); y = b * np.sign(sn) * np.abs(sn) ** (2 / n); y = y * np.where(sn < 0, 1 + mound(x, z) / bf, 1); r = np.sqrt(x * x + y * y); return np.stack([x * (1 + out / r), y * (1 + out / r), z], -1)
q_ = np.linspace(0, TAU, 181); z_ = PRO[::3, 0]; GZ, GQ = np.meshgrid(z_, q_, indexing='ij'); V_ = on_form(GQ, GZ); J_, I_ = GZ.shape; arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V_[:, 135], axis=0), axis=1))]); UV_ = np.stack([GQ * .135, np.repeat(arc[:, None], I_, 1)], 2)
linen = scan('rough_linen', .27, .92, (1., .90, .755), 1., bump_=1.2, coords='UV'); body = mesh('form', V_.reshape(-1, 3), [(j * I_ + i, j * I_ + i + 1, (j + 1) * I_ + i + 1, (j + 1) * I_ + i) for j in range(J_ - 1) for i in range(I_ - 1)], UV_.reshape(-1, 2)); body.data.materials.append(linen)
seam = mat('seam', (.47, .39, .295), .95, .1)
for q0, q1, z0 in ((-90, -90, -.004), (-52, -62, -.120), (-128, -118, -.120)): zs = np.linspace(z0, -.63, 160); tube(on_form(np.radians(q0 + (q1 - q0) * np.clip(-zs / .35, 0, 1)), zs, -.00030), [.00070] * len(zs), seam, 8)
def turned(profile, m, sides=96):
    p = np.array(profile, float); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); p = np.stack([np.interp(np.linspace(0, t[-1], 90), t, p[:, k]) for k in (0, 1)], 1); a = np.linspace(0, TAU, sides + 1); G = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:], sides + 1, 1)], 2); return grid('turned', G, m)
def arcp(cx, cz, r, a0, a1, n=10): t = np.radians(np.linspace(a0, a1, n)); return [(cx + r * math.cos(k), cz + r * math.sin(k)) for k in t]
oak = scan('oak_veneer_01', .5, 1.5, (1., .94, .82), .12, rot=(math.radians(90), 0, 0), bump_=.3, rough=.38)
turned([(.0535, -.001), (.0572, -.0005)] + arcp(.0560, .0035, .0040, -80, 80) + [(.0525, .0085)] + arcp(.0490, .0110, .0032, -60, 88) + [(.0300, .0152), (.0150, .0166), (.0088, .0185), (.0074, .0225), (.0082, .0262)] + arcp(0, .0385, .0148, -56, 90, 16), oak)

cam = camera((.13, -1.78, -.150), (.004, 0, -.2225), 90, 7, (0, -.135, -.16)); fab, R = knit(wool, PAT, S, W, cam, per=PER)
def off(p, r):
    f, g = skin(p[None]); f = float(f[0]); return p + g[0] * (1.4 * r - f) if f < 1.4 * r else p
for y0, rid, sd in ((S.L + .001, R, 5), (-.001, 1, 6)):
    pe, ne = S.at(np.full(60, y0), np.linspace(0, 1, 60)); p2 = S.at(np.full(60, y0 + (-.012 if rid == R else .012)), np.linspace(0, 1, 60))[0]; o_ = pe - p2; o_ = o_ / np.linalg.norm(o_, axis=1)[:, None] * .6 + np.array([0, 0, -.4]); tassels(wool, pe, o_, ne, rid, fab['rho'], .062, gravity=(0, 0, -1), stiff=.78, seed=sd, per=PER, keepout=off)
label(S, S.L - .032, .19, turn=math.pi)   # the stitches run towards the neck here, so turn the words upright
d = Vector((.80, .74, -.60)); sun(d, 2.5, 1.8, (1, .945, .865)); window(d, (-.075, .0, -.235), 1.5, (.275, .335), (2, 2), .042, spin=-.20); room('lythwood_room', .54, math.radians(60), .22, (.95, .98, 1.04))
