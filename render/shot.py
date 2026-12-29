# One product picture. env/bin/python shot.py <fold|rail|gift|neck> <pattern> <draft|mid|final> [room]
import sys, math, time, os
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lib as L, yarn as Y
from lib import *
WHICH, PAT, MODE = sys.argv[1:4]; ROOM = 'room' in sys.argv[4:]; t0 = time.time(); W = .195
RX, RY, SPP = dict(draft=(432, 540, 40), mid=(864, 1080, 96), final=(1440, 1800, 128))[MODE]; sc = L.start(RX, RY, SPP); PER = dict(draft=.35, mid=1., final=1.)[MODE]
OUT = f'{OUTDIR}/{WHICH}-{PAT}' + ('' if MODE == 'final' else '_' + MODE); wool = Wool(); FIRST, BALL = 0, 1000
if os.environ.get('BORDER'): b_ = [float(v) for v in os.environ['BORDER'].split(',')]; sc.render.use_border = True; sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = b_; OUT += '_crop'

def fold_spine(F, layers, h, z0, seed=2, swell=.0026):
    """back and forth in layers; soft fold ends that bulge. Returns points (x, z), layer number"""
    g = np.random.default_rng(seed); X, Z, K = [], [], []; sh = g.normal(0, .0018, layers + 1); r = h / 2
    def lift(x, k): e = np.minimum(np.abs(x), np.abs(F - x)); return z0 + k * h + swell * (k / layers) * np.exp(-(e / .032) ** 1.3)
    for k in range(layers):
        d = 1 if k % 2 == 0 else -1; a, b = (0 + sh[k], F + sh[k + 1]) if d > 0 else (F + sh[k], 0 + sh[k + 1]); q = np.linspace(0, 1, 60)[(1 if k else 0):]; x = a + (b - a) * q; X += list(x); Z += list(lift(x, k)); K += [k] * len(q)
        if k < layers - 1:
            z1, z2 = lift(b, k), lift(b, k + 1); an = np.linspace(0, np.pi, 22)[1:-1]; X += list(b + d * r * 1.55 * np.sin(an) ** .9); Z += list(z1 + (z2 - z1) * (1 - np.cos(an)) / 2); K += list(k + an / np.pi)
    return np.array(X), np.array(Z), np.array(K)

def stack(F, layers, h, z0, rot, centre, W=W, seed=2):
    X, Z, K = fold_spine(F, layers, h, z0, seed); I = 44; y = np.linspace(-W / 2, W / 2, I) * (1 if layers % 2 == 0 else -1); P = np.zeros((len(X), I, 3)); x = X - F / 2; g = np.random.default_rng(seed); tw = g.normal(0, .010, layers + 2); of = g.normal(0, .0016, layers + 2); kk = np.arange(layers + 2)
    for i, yy in enumerate(y):
        t = np.interp(K, kk, tw); P[:, i, 0] = x - yy * t; P[:, i, 1] = yy + x * t + np.interp(K, kk, of); edge = np.abs(yy) / (W / 2)
        P[:, i, 2] = Z + (.0011 + .0009 * K / layers) * wave(x * 1000 / 34, np.full_like(x, yy * 1000 / 34), 5, 3, 1.) - .0020 * (K / layers) * sm(.55, 1, edge) * 1.0
    c, s = math.cos(rot), math.sin(rot); Q = P.copy(); Q[..., 0] = P[..., 0] * c - P[..., 1] * s + centre[0]; Q[..., 1] = P[..., 0] * s + P[..., 1] * c + centre[1]; return Q

def label(surf, y, u, w=.034, h=.0135, up=.0054, words='手织', turn=0.):
    """a small woven label sewn on: follows the surface"""
    from PIL import Image, ImageDraw, ImageFont
    px = 26; im = Image.new('RGB', (int(w * 1000 * px), int(h * 1000 * px)), (243, 238, 228)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc', int(im.height * .52), index=1); b = d.textbbox((0, 0), words, font=f); d.text(((im.width - b[2] - b[0]) / 2, (im.height - b[3] - b[1]) / 2), words, font=f, fill=(58, 46, 40)); a = np.asarray(im, float); yy, xx = np.mgrid[0:im.height, 0:im.width]; a *= (.955 + .045 * np.sin(yy * TAU / 6.5))[..., None] * (.985 + .015 * np.sin(xx * TAU / 6.5))[..., None]; pth = OUTDIR + '/label.png'; Image.fromarray(a.clip(0, 255).astype('uint8')).save(pth)
    m = mat('label', (.9, .88, .84), .85, .2); n, l, bs = nodes(m); t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(pth); l.new(t.outputs['Color'], bs.inputs['Base Color']); a_, b_ = 14, 8; A = np.linspace(-.5, .5, a_); B = np.linspace(-.5, .5, b_); BB, AA = np.meshgrid(B, A, indexing='ij'); ww = np.linalg.norm(surf.P[0, -1] - surf.P[0, 0]); p, nn = surf.at(np.full((1, 1), y), np.full((1, 1), u)); c = p[0, 0]; nrm = nn[0, 0]; ax = surf.at(np.full((1, 1), y), np.full((1, 1), u + .02))[0][0, 0] - c; ax /= np.linalg.norm(ax); ay = np.cross(nrm, ax); cs, sn = math.cos(turn), math.sin(turn); ex, ey = ax * cs + ay * sn, ay * cs - ax * sn
    P = c + AA[..., None] * w * ex + BB[..., None] * h * ey + nrm * (up - .0011 * (np.abs(AA[..., None]) * 2) ** 6 + .0004 * np.sin(AA[..., None] * 7)); o = grid('label', P, m, uv=True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0006; th = mat('thread', (.45, .36, .3), 1)
    for sx in (-1, 1):
        for q in (-.3, 0, .3): e = c + ex * sx * w * .465 + ey * q * h + nrm * (up - .0002); tube([e - ex * .0013, e + nrm * .0003, e + ex * .0013], [.00022] * 3, th, 8)
    return o

def needle(a, b, r, m, cap):
    a, b = np.array(a, float), np.array(b, float); q = np.linspace(0, 1, 60); Ln = np.linalg.norm(b - a); d = (b - a) / Ln; tip = .022 / Ln; rad = np.where(q > 1 - tip, r * np.clip((1 - q) / tip, .05, 1) ** .7, r); tube(a + (b - a) * q[:, None], rad, m, 24); prof = np.linspace(0, 1, 16); tube([a - d * (.0055 - .011 * p) for p in prof], [r * 2.15 * max(.12, math.sqrt(max(0, 1 - (2 * p - 1) ** 2))) for p in prof], cap, 24)

if WHICH == 'fold':
    g0 = mesh('table', [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)]); g0.data.materials.append(scan('white_oak_veneer', .74, 1.95, (1., 1., .965), .34, rot=math.radians(82), bump_=.9, shift=(.13, .31)))
    cam = camera((.27, -.86, .74), (-.004, .034, .010), 67, 8, (.0, -.03, .045)); rot = math.radians(-24); P = stack(.265, 5, .0094, .0052, rot, (-.012, -.018)); S = Surf(P); fab, R = knit(wool, PAT, S, W, cam, per=PER)
    pe, ne = S.at(np.full(60, S.L + .001), np.linspace(.0, 1, 60)); out = np.tile(P[-1].mean(0) - P[-3].mean(0), (60, 1)); out[:, 2] = 0; out /= np.linalg.norm(out, axis=1)[:, None]; tassels(wool, pe, out, ne, R, fab['rho'], .062, floor=lambda p: 0., gravity=(0, 0, -1), stiff=.62, per=PER)
    pe, ne = S.at(np.full(60, -.001), np.linspace(0, 1, 60)); o2 = np.tile(P[0].mean(0) - P[2].mean(0), (60, 1)); o2[:, 2] = 0; o2 /= np.linalg.norm(o2, axis=1)[:, None]; tassels(wool, pe, o2, ne, 1, fab['rho'], .045, floor=lambda p: 0., gravity=(0, 0, -.2), seed=8, per=PER)
    ball(wool, (-.052, .190, .044), .044, BALL, seed=3, per=PER, cam=cam, tail=[(-.030, .150, .012), (-.012, .128, .0016), (.030, .118, .0014), (.082, .134, .0013), (.112, .170, .0013), (.150, .178, .0013), (.205, .150, .0013)]); ball(wool, (.044, .214, .037), .037, BALL + 1, seed=4, per=PER, cam=cam); ball(wool, (-.138, .168, .032), .032, BALL + 2, seed=5, per=PER, cam=cam)
    bam = scan('oak_veneer_01', .5, 1.5, (1., .93, .80), .1, rot=(0, math.radians(90), 0), bump_=.3, rough=.38); needle((.196, .066, .0036), (.092, .286, .0036), .0026, bam, bam); needle((.214, .100, .0036), (.078, .246, .0080), .0026, bam, bam)
    label(S, S.L - .026, .17, turn=math.pi); d = Vector((.86, -.32, -.62)); sun(d, 3.3, 2.4, (1, .945, .865)); window(d, (.0, .04, 0), 1.5, (.23, .34), (2, 2), .028, spin=.10); room('lythwood_room', .80, math.radians(150), .22, (.95, .98, 1.04))

if WHICH == 'rail':
    wall = grid('wall', np.stack(np.meshgrid([-3., 3.], [.092], [-3., 3.], indexing='ij'), -1).reshape(2, 2, 3), scan('painted_plaster_wall', 1.35, 1.38, (1.03, 1.0, .955), .75, rot=(math.radians(90), 0, 0), bump_=.9))
    oak = scan('oak_veneer_01', .6, 1.55, (1., .94, .82), .12, rot=(0, 0, math.radians(90)), bump_=.4, rough=.42); rr = .0155; tube([(-1.3, 0, 0), (1.3, 0, 0)], [rr, rr], oak, 48); br = mat('brass', (.66, .47, .23), .30, metal=1)
    for x in (-.236, .236): tube([(x, .092, 0), (x, .012, 0)], [.0048] * 2, br, 24); tube([(x, .092, 0), (x, .0865, 0)], [.0175, .0165], br, 48); tube([(x - .0055, 0, 0), (x + .0055, 0, 0)], [rr + .0022] * 2, br, 48)
    r0 = rr + .0030; Lb, Lf = .455, .535; pts = [(r0, z, z + Lb, -1.) for z in np.linspace(-Lb, 0, 110)] + [(r0 * math.cos(a), r0 * math.sin(a), Lb + r0 * a, 0.) for a in np.linspace(0, math.pi, 26)[1:]] + [(-r0, z, 0, 1.) for z in np.linspace(0, -Lf, 130)[1:]]; pts = np.array(pts); NU = 60; u = np.linspace(-1, 1, NU); P = np.zeros((len(pts), NU, 3)); dn = np.clip(-pts[:, 1], 0, 2); side = pts[:, 3]; fr = side >= .5; bk = side <= -.5; a = sm(-.005, .40, dn)
    for i, uu in enumerate(u):
        f1 = .0195 * np.sin(uu * 3.9 + .5 + dn * 1.5) + .0080 * np.sin(uu * 8.8 + 2.1 - dn * 3.2) * sm(.05, .5, dn); f2 = .0120 * np.sin(uu * 4.4 + 2.6 - dn * 1.1) + .0050 * np.sin(uu * 9.6 + .3 + dn * 2.4)
        gather = 1 - .115 * a; P[:, i, 0] = -uu * W / 2 * gather + np.where(fr, .034 * a, 0) - np.where(bk, .052 * sm(-.01, .30, dn), 0) + .0045 * np.sin(dn * 7.5 + 1) * a * np.where(bk, -1, 1)
        P[:, i, 1] = pts[:, 0] + np.where(fr, a * (-.012 - f1), 0) + np.where(bk, a * (.016 + f2 * .8), 0); P[:, i, 2] = pts[:, 1] - np.where(fr, .007 * uu * a, -.006 * uu * a) - .0022 * uu * uu * (dn < .01)
    P[..., 1] = np.minimum(P[..., 1], .092 - .0042); S = Surf(P); cam = camera((.10, -1.72, -.225), (-.010, .0, -.283), 71, 8, (0, -.02, -.2)); fab, R = knit(wool, PAT, S, W, cam, per=PER)
    for y0, rid, sd, ex in ((S.L + .001, R, 5, .0), (-.001, 1, 6, .012)): pe, ne = S.at(np.full(60, y0), np.linspace(0, 1, 60)); tassels(wool, pe, np.tile([0, 0, -1.], (60, 1)), ne, rid, fab['rho'], .066, gravity=(0, 0, -1), stiff=.80, seed=sd, per=PER, keepout=lambda p, r: np.array([p[0], min(p[1], .092 - 1.3 * r), p[2]]))
    label(S, S.L - .030, .175, turn=math.pi); d = Vector((.80, .74, -.60)); sun(d, 2.5, 2.2, (1, .945, .865)); window(d, (.02, .05, -.27), 1.6, (.25, .42), (2, 2), .03, spin=-.12); room('lythwood_room', .56, math.radians(60), .22, (.95, .98, 1.04))

if WHICH == 'gift':
    tb = scan('rough_linen', .30, 1.12, (1., .95, .87), 1., rot=.5, bump_=1.); g0 = mesh('table', [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)]); g0.data.materials.append(tb); rot = math.radians(-13); c, s_ = math.cos(rot), math.sin(rot); BW, BD, BH, th = .322, .244, .066, .0024; tz = lambda x, y, z=0: (x * c - y * s_, x * s_ + y * c, z)
    card = mat('card', (.70, .66, .59), .82, .2); n, l, b = nodes(card); f_ = noise(n, l, 900, 4); bump(n, l, b, f_.outputs['Fac'], .25, .0002)
    for sz, x, y, z in ((( BW, BD, th), 0, 0, th / 2), ((BW, th, BH), 0, -BD / 2, BH / 2), ((BW, th, BH), 0, BD / 2, BH / 2), ((th, BD, BH), -BW / 2, 0, BH / 2), ((th, BD, BH), BW / 2, 0, BH / 2)): box(sz, tz(x, y, z), card, .0007, (0, 0, rot))
    lid = [((BW + .008, BD + .008, th), 0, 0, 0)]; q = math.radians(-24)
    for sz, x, y, z in (((BW + .008, BD + .008, th), 0, 0, 0), ((BW + .008, th, .034), 0, -BD / 2 - .004, -.017), ((BW + .008, th, .034), 0, BD / 2 + .004, -.017), ((th, BD + .008, .034), -BW / 2 - .004, 0, -.017), ((th, BD + .008, .034), BW / 2 + .004, 0, -.017)):
        r2 = math.radians(-31); cc, ss = math.cos(r2), math.sin(r2); X, Yy = x * cc - y * ss, x * ss + y * cc; box(sz, (-.115 + X, .315 + Yy, .0355 + z), card, .0007, (0, 0, r2))
    # tissue: a big crumpled sheet that lines the box and spills over the rim
    tis = mat('tissue', (.80, .785, .75), .75, .25, sss=.35); nx, ny = 240, 200; gx, gy = np.linspace(-1, 1, nx), np.linspace(-1, 1, ny); GX, GY = np.meshgrid(gx, gy, indexing='ij')
    def crease(x, y, seed, k):
        g = np.random.default_rng(seed); out = np.zeros_like(x)
        for i in range(k): an = g.uniform(0, TAU); ph = g.uniform(-1.2, 1.2); fq = g.uniform(2.5, 7); v = (np.cos(an) * x + np.sin(an) * y) * fq + ph; out += (np.abs((v % 2) - 1) - .5) * g.uniform(.4, 1) / fq
        return out
    cr = crease(GX, GY, 4, 16); cr2 = crease(GX, GY, 9, 16); ex, ey = np.abs(GX), np.abs(GY); hx, hy = BW / 2 - .004, BD / 2 - .004
    def prof(t, half, spill): inn = np.minimum(t / .66, 1) * half; up = sm(.63, .79, t); ov = sm(.79, 1, t); return inn + ov * spill + .001, up * (BH + .010) - ov ** 1.6 * spill * .52
    xx, zx = prof(ex, hx, .060); yy, zy = prof(ey, hy, .052); m_ = np.maximum(ex, ey); z = np.maximum(zx, zy) + .0035; xo, yo = np.sign(GX) * xx + .010 * cr2 * sm(.7, 1, m_), np.sign(GY) * yy + .010 * cr * sm(.7, 1, m_); inside = (np.abs(xo) < hx - .002) & (np.abs(yo) < hy - .002); z = np.where(inside, np.maximum(z, .0042), z); hit = (np.abs(xo) > hx - .001) | (np.abs(yo) > hy - .001); z = np.where(hit & (np.abs(xo) < BW / 2 + .004) & (np.abs(yo) < BD / 2 + .004), np.maximum(z, BH + .0015), z); 
    for _ in range(5): q_ = np.pad(z, 1, mode='edge'); z = np.where(m_ > .60, np.maximum((q_[:-2, 1:-1] + q_[2:, 1:-1] + q_[1:-1, :-2] + q_[1:-1, 2:]) / 4, np.where(hit & (np.abs(xo) < BW / 2 + .003) & (np.abs(yo) < BD / 2 + .003), BH + .0012, -1)), z)
    z = z + (.007 + .017 * sm(.6, .95, m_)) * (cr - cr.min()) * .8; z = np.maximum(z, .001); grid('tissue', np.stack([xo * c - yo * s_, xo * s_ + yo * c, z], 2), tis)
    cam = camera((.20, -.70, .86), (-.004, .034, .035), 66, 9, (0, -.02, .08)); P = stack(.262, 5, .0100, .019, rot, (0, -.001)); S = Surf(P); fab, R = knit(wool, PAT, S, W, cam, per=PER); pe, ne = S.at(np.full(60, S.L + .001), np.linspace(0, 1, 60)); out = np.tile(P[-1].mean(0) - P[-3].mean(0), (60, 1)); out[:, 2] = 0; out /= np.linalg.norm(out, axis=1)[:, None]
    rim = lambda p: (.074 if abs(p[0] * c + p[1] * s_) > BW / 2 - .010 else .058); tassels(wool, pe, out, ne, R, fab['rho'], .050, floor=lambda p: .052, gravity=(0, 0, -.5), stiff=.80, per=PER)
    # paper sleeve
    pap = mat('sleeve', (.86, .83, .765), .7, .25); top = P[-60:, :, 2].max() + .0046; sw = .058; ys = np.linspace(-1, 1, 41); hh = W / 2 + .0045; rows = []
    for e in ys: a_ = abs(e); yv = np.sign(e) * min(a_ * 1.36, 1) * hh; zv = top + .0012 - .0010 * a_ ** 4 if a_ * 1.36 < .97 else top + .0004 - (a_ * 1.36 - .97) * .10; rows.append([tz(-.030 + dx * sw, yv, zv) for dx in np.linspace(-.5, .5, 9)])
    sl = grid('sleeve', np.array(rows), pap, uv=True); so = sl.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0005
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (580, 2650), (232, 226, 212)); dr = ImageDraw.Draw(im); ft = ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc', 150, index=1)
    for i, chh in enumerate('手织'): bb = dr.textbbox((0, 0), chh, font=ft); dr.text((290 - (bb[0] + bb[2]) / 2, 1180 + i * 175 - bb[1]), chh, font=ft, fill=(66, 54, 46))
    im.save(OUTDIR + '/sleeve.png'); n, l, b = nodes(pap); t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(OUTDIR + '/sleeve.png'); l.new(t.outputs['Color'], b.inputs['Base Color'])
    d = Vector((.84, -.40, -.66)); sun(d, 2.7, 2.4, (1, .945, .865)); window(d, (.0, .05, .03), 1.5, (.24, .36), (2, 2), .028, spin=.12); room('lythwood_room', .66, math.radians(150), .22, (.95, .98, 1.04))

if WHICH == 'neck': exec(open(HERE + '/neck.py').read())

print('built', round(time.time() - t0, 1), 'rows', R, 'points', wool.n, 'fibres', wool.hairs, flush=True)
res = pictures(wool, OUT, ROOM); half = lambda k, v: v if v.dtype == np.uint16 else v.astype(np.float16)
if ROOM: np.savez_compressed(f'{OUTDIR}/room-{WHICH}{"" if MODE == "final" else "_" + MODE}.npz', room=half('room', res.pop('room')))
np.savez_compressed(OUT + '.part.npz', **{k: half(k, v) for k, v in res.items()}); os.replace(OUT + '.part.npz', OUT + '.npz'); print('RESULT', WHICH, PAT, MODE, round(time.time() - t0, 1), 's')
for k in ('_room.exr', '_wool.exr', '_id.exr'):
    if os.path.exists(OUT + k): os.remove(OUT + k)
