# The openwork stitch (yarn over, two together, on every row) cannot be drawn by eye: its columns zigzag because each strand pulls.
# So the yarn is laid out loosely with every crossing right, then left to settle: fixed length, stiffness, and no strand enters another.
#   python cell.py   -> cell.json, one repeat of one row (two stitches), in yarn radii; the next row is the same one turned round.
import numpy as np, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def spline(P, n, shift):
    """closed up to a shift: resample evenly to n points"""
    Q = np.vstack([P[-3:-1] - shift, P, P[1:3] + shift]); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1) ** .5)]); out = []
    for i in range(2, 2 + len(P) - 1):
        u = np.linspace(t[i], t[i + 1], 30, endpoint=False)[:, None]; p0, p1, p2, p3 = Q[i - 1:i + 3]; t0, t1, t2, t3 = t[i - 1:i + 3]; a1 = (t1 - u) / (t1 - t0) * p0 + (u - t0) / (t1 - t0) * p1; a2 = (t2 - u) / (t2 - t1) * p1 + (u - t1) / (t2 - t1) * p2; a3 = (t3 - u) / (t3 - t2) * p2 + (u - t2) / (t3 - t2) * p3; b1 = (t2 - u) / (t2 - t0) * a1 + (u - t0) / (t2 - t0) * a2; b2 = (t3 - u) / (t3 - t1) * a2 + (u - t1) / (t3 - t1) * a3; out.append((t2 - u) / (t2 - t1) * b1 + (u - t1) / (t2 - t1) * b2)
    C = np.vstack(out + [P[-1:]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); q = np.linspace(0, d[-1], n, endpoint=False); return np.stack([np.interp(q, d, C[:, k]) for k in range(3)], 1), d[-1]
# one row seen from the front, worked right to left: left foot of the last stitch, over the needle, two together
W0, B0 = 15., 8.4
A0 = np.array([(W0 - 1.3, 2.9, 3.2), (W0 - 1.3, .2, .3), (W0 - 2.6, -.5, -2.8), (W0 - 5.2, 1.5, -2.6), (W0 - 8.2, 4.8, -1.2), (4.6, 7.4, -.9), (3.1, 9.6, -.9), (0, 11.4, -1.0), (-2.9, 9.8, -1.1), (-2.9, 7.2, -1.8), (-1.0, 4.0, -3.0), (.9, .9, -3.6), (1.6, -.8, -2.4), (1.3, .2, .3), (1.3, 2.9, 3.2), (2.0, 5.8, 1.9), (2.8, 8.6, 1.4), (0, 11.1, 1.4), (-2.8, 8.6, 1.4), (-2.0, 5.8, 1.9), (-1.3, 2.9, 3.2)])
def settle(W, B, L, N=84, steps=5200, D=1.86, seed=0):
    s0 = np.array([-W0, 0, 0]); P, L0 = spline(A0, N, s0); x0 = 0.; V = np.zeros_like(P); idx = np.arange(N)
    for it in range(steps):
        p = min(1., it / (steps * .62)); p = p * p * (3 - 2 * p); w, b, ln = W0 + (W - W0) * p, B0 + (B - B0) * p, L0 + (L - L0) * p; sh = np.array([-w, 0, 0]); seg = ln / N
        if it: P[:, 0] *= w / wo
        wo = w; nx = np.vstack([P[1:], P[:1] + sh]); pv = np.vstack([P[-1:] - sh, P[:-1]]); d1 = nx - P; l1 = np.linalg.norm(d1, axis=1, keepdims=True); d0 = P - pv; l0 = np.linalg.norm(d0, axis=1, keepdims=True); F = 9. * ((l1 - seg) * d1 / l1 - (l0 - seg) * d0 / l0)
        n2 = np.vstack([P[2:], P[:2] + sh]); p2 = np.vstack([P[-2:] - sh, P[:-2]]); F -= 2.2 * (p2 - 4 * pv + 6 * P - 4 * nx + n2)
        turned = P * [-1, 1, -1] + [x0, 0, 0]; im = [(P + [k * w, 2 * j * b, 0], k == 0 and j == 0) for k in (-1, 0, 1) for j in (-1, 0, 1)] + [(turned + [k * w, (2 * j + 1) * b, 0], None) for k in (-1, 0, 1) for j in (-2, -1, 0, 1)]
        gx = 0.
        for Q, me in im:
            v = P[:, None] - Q[None]; d = np.sqrt((v ** 2).sum(2)) + 1e-9; hit = d < D
            if me: hit &= np.abs((idx[:, None] - idx[None] + N // 2) % N - N // 2) * seg > 2.6
            elif me is False and hit.any(): hit &= True
            if hit.any():
                f = np.where(hit, 7. * (D - d) / d, 0)[..., None] * v; F += f.sum(1)
                if me is None: gx -= f[..., 0].sum()
        V = .82 * V + .035 * F; sp = np.linalg.norm(V, axis=1, keepdims=True); V *= np.minimum(1, .09 / (sp + 1e-9)); P = P + V; x0 += np.clip(gx * .0006, -.02, .02); P[:, 2] -= P[:, 2].mean() * 0
    return P, x0, w, b, np.linalg.norm(np.vstack([P[1:], P[:1] + sh]) - P, axis=1).sum()
def closest(P, x0, w, b):
    N = len(P); t = P * [-1, 1, -1] + [x0, 0, 0]; return min(np.sqrt(((P[:, None] - (t + [k * w, (2 * j + 1) * b, 0])[None]) ** 2).sum(2)).min() for k in (-1, 0, 1) for j in (-2, -1, 0, 1))
if __name__ == '__main__':
    W, B, L = [float(v) for v in (sys.argv[1:4] or (8.9, 3.5, 30.5))]; P, x0, w, b, ln = settle(W, B, L); print('length', round(ln, 2), 'x0', round(float(x0), 2), 'closest', round(float(closest(P, x0, w, b)), 2), 'size', P.min(0).round(1), P.max(0).round(1)); json.dump(dict(W=W, B=B, x0=float(x0), p=P.round(3).tolist()), open(HERE + '/cell.json', 'w'), separators=(',', ':'))
