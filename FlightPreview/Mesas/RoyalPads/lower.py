# The royal landing deck at the palace's rear. Same place, height, outline, pad centres and doors as before.
from kit import *
Z0, ZP = 22.91, 23.355                # deck floor, pad and path level (the film walks on this one)
PADS = ((-24., 56.), (24., 56.)); RP = 20.87
UP, YY, XX = (0, 0, 1), (0, 1, 0), (1, 0, 0)
OUT = [(77., -6.), (91., 8.), (91., 82.), (77., 96.), (-77., 96.), (-91., 82.), (-91., 8.), (-77., -6.)]
on_pad = lambda x, y, r=20.3: np.minimum(np.hypot(x + 24, y - 56), np.hypot(x - 24, y - 56)) < r
PATH = (-27.4, 27.4, 65.7, 69.9)
SPUR = [(sg * 21.2 - .95, sg * 21.2 + .95, 51.1, 65.7) for sg in (-1, 1)]
def on_path(x, y, m=0.): r = (x > PATH[0] - m) & (x < PATH[1] + m) & (y > PATH[2] - m) & (y < PATH[3] + m); return r | np.any([(x > a - m) & (x < b + m) & (y > c - m) & (y < d + m) for a, b, c, d in SPUR], 0)
def half_width(y): return np.where(y > 82, 91 - (y - 82), np.where(y < 8, 91 - (8 - y), 91.))

def rows(s, x0, x1, y0, y1, z, mat, wid=(1.1, 1.9), lens=(1.7, 3.4), th=.34, jit=.004, drop=None, tilt=True, tone=None, c=.018, chip=.05, along="x", clip=None):
    """paving laid in rows"""
    ys = s.cuts(y0, y1, *wid); C, H = [], []
    for a, b in zip(ys, ys[1:]):
        lo, hi = (x0, x1) if clip is None else clip((a + b) / 2, x0, x1); x = s.cuts(lo, hi, *lens)
        for e, f in zip(x, x[1:]): C.append(((e + f) / 2, (a + b) / 2)); H.append(((f - e) / 2 - .005, (b - a) / 2 - .005))
    C, H = np.array(C), np.array(H)
    if along == "y": C, H = C[:, ::-1], H[:, ::-1]
    if drop is not None: k = ~drop(C[:, 0], C[:, 1]); C, H = C[k], H[k]
    n = len(C); Z = np.c_[s.rg.normal(0, .0012, (n, 2)), np.ones(n)] if tilt else UP
    return s.blocks(np.c_[C, z - th / 2 + s.rg.uniform(-jit, jit, n)], np.c_[H, np.full(n, th / 2)], mat, X=XX, Z=Z, c=c, chip=chip, big=.08, tone=tone)
def grate(s, x0, x1, y, w, z, M, along="x"):
    """steel bars over a drain"""
    k = int((x1 - x0) / .075); q = x0 + (np.arange(k) + .5) * (x1 - x0) / k; C = np.c_[q, np.full(k, y), np.full(k, z - .03)]; H = np.tile([.017, w / 2 - .03, .03], (k, 1))
    if along == "y": C = C[:, [1, 0, 2]]; H = H[:, [1, 0, 2]]
    s.blocks(C, H, M["steel"], c=.004, chip=0); L = s.cuts(x0, x1, 2.2, 2.6)
    for sg in (-1, 1):
        C = np.c_[(L[1:] + L[:-1]) / 2, np.full(len(L) - 1, y + sg * (w / 2 - .02)), np.full(len(L) - 1, z - .035)]; H = np.c_[(L[1:] - L[:-1]) / 2 - .004, np.full(len(L) - 1, .022), np.full(len(L) - 1, .035)]
        if along == "y": C = C[:, [1, 0, 2]]; H = H[:, [1, 0, 2]]
        s.blocks(C, H, M["steel"], c=.004, chip=0)

def paving(col, root, M):
    s = Stone("Lower deck | paving", col, 11); sl = Stone("Lower deck | drains and joints", col, 12)
    inset = lambda y, a, b: (max(a, -(float(half_width(y)) - 1.72)), min(b, float(half_width(y)) - 1.72))
    gone = lambda x, y: on_pad(x, y, 20.2) | ((abs(x) > 52) & (abs(x) < 86) & (y < 17)) | ((abs(x) < 12.2) & (y > 62.4) & (y < 73.2)) | ((y < 9.4) & (abs(x) < 53))
    for a, b, wid, lens in ((9.2, 31.0, (1.35, 2.1), (2.2, 4.0)), (31.36, 87.2, (1.15, 1.85), (1.8, 3.5)), (87.56, 94.3, (1.3, 1.7), (2.0, 3.6))): rows(s, -91, 91, a, b, Z0, M["floor"], wid=wid, lens=lens, drop=gone, clip=inset)
    rows(s, -91, 91, -4., 9.2, Z0, M["floor"], drop=lambda x, y: abs(x) < 85., clip=inset)
    k = [(p[0] * .982, p[1] if p[1] < 9 else p[1] - 1.6) for p in OUT]; sl.prism(k, (0, 0, Z0 - .216), XX, YY, .4, M["joint"])
    for y in (31.18, 87.38):
        w = float(half_width(y)) - 1.72; sl.box((-w, y - .17, Z0 - .1), (w, y + .17, Z0 - .012), M["dark"], chip=0); grate(sl, -w, -2.75 if y < 60 else 0., y, .34, Z0 + .002, M); grate(sl, 2.75 if y < 60 else 0., w, y, .34, Z0 + .002, M)
    s.done(root); sl.done(root)

def pads(col, root, M):
    s = Stone("Lower deck | landing pads", col, 21); m = Stone("Lower deck | landing rings of worn steel", col, 22); la = Stone("Lower deck | pad lamps", col, 23)
    for cx, cy in PADS:
        off = None
        ring(s, cx, cy, 20.42, 20.87, Z0 - .2, Z0 + .148, M["path"], 66, .01, chip=.09); ring(s, cx, cy, 19.97, 20.42, Z0 - .2, Z0 + .297, M["path"], 62, .03, chip=.09)
        ring(s, cx, cy, 17.72, 19.97, Z0 - .2, ZP, M["path"], 58, .02, skip=off); ring(s, cx, cy, 17.38, 17.72, Z0 - .2, ZP - .05, M["dark"], 60, skip=off, tone=.5)
        s.lathe((cx, cy, ZP), [(-.4, 17.40), (-.015, 17.37), (-.015, 1.14)], M["joint"], 120); s.lathe((cx, cy, ZP), [(-.015, 20.0), (-.015, 17.74), (-.4, 17.71)], M["joint"], 120)
        ring(m, cx, cy, 17.42, 17.69, ZP - .05, ZP, M["steel"], 1240, gap=.030, c=.003, chip=0, jit=0, skip=off)
        for r in (17.40, 17.71): ring(m, cx, cy, r - .012, r + .012, ZP - .05, ZP + .002, M["steel"], 90, gap=.003, c=.003, chip=0, jit=0, skip=off)
        ring(s, cx, cy, 15.05, 17.38, Z0, ZP, M["landing"], 46, .05, skip=off); ring(s, cx, cy, 12.35, 15.05, Z0, ZP, M["landing"], 38, .0, skip=off); ring(s, cx, cy, 9.42, 12.35, Z0, ZP, M["landing"], 30, .07, skip=off)
        ring(m, cx, cy, 8.55, 9.40, Z0, ZP + .005, M["steel"], 36, .0, gap=.006, c=.010, chip=0, jit=.001)
        for q in (8.545, 9.405): m.lathe((cx, cy, ZP), [(-.06, q + .055), (.006, q + .055), (.010, q + .048), (.010, q - .048), (.006, q - .055), (-.06, q - .055)], M["bronze"], 160, tone=.5)
        a = np.arange(36) * 2 * pi / 36
        for r in (8.70, 9.25):
            for da in (.025, -.025): P = np.c_[cx + r * np.cos(a + da), cy + r * np.sin(a + da), np.full(36, ZP + .006)]; m.blocks(P, np.tile([.028, .028, .007], (36, 1)), M["steel"], X=np.c_[np.cos(a), np.sin(a), a * 0], c=.006, chip=0)
        b = a + pi / 36; m.blocks(np.c_[cx + 8.975 * np.cos(b), cy + 8.975 * np.sin(b), np.full(36, ZP + .008)], np.tile([.20, .012, .006], (36, 1)), M["steel"], X=np.c_[np.cos(b), np.sin(b), b * 0], c=.004, chip=0)
        ring(s, cx, cy, 6.55, 8.53, Z0, ZP, M["landing"], 24, .1, skip=off); ring(s, cx, cy, 4.55, 6.55, Z0, ZP, M["landing"], 18, .0, skip=off)
        for q, mt in ((0, "path"), (1, "gray")): ring(s, cx, cy, 2.55, 4.55, Z0, ZP, M[mt], 0, spans=None, skip=None) if False else [ring(s, cx, cy, 2.55, 4.55, Z0, ZP, M[mt], 1, spans=[(2 * i + q) * pi / 8, (2 * i + q + .5) * pi / 8, (2 * i + q + 1) * pi / 8]) for i in range(8)]
        ring(s, cx, cy, 1.15, 2.55, Z0, ZP, M["landing"], 10, .2)
        # cast cover over the middle drain
        m.lathe((cx, cy, ZP), [(-.3, 1.13), (.004, 1.13), (.012, 1.11), (.012, .98), (.004, .97), (-.05, .96), (-.05, .1)], M["bronze"], 64, tone=.4); ring(m, cx, cy, .42, .96, ZP - .05, ZP + .006, M["bronze"], 40, gap=.035, c=.006, chip=0, jit=0); m.lathe((cx, cy, ZP), [(-.05, .41), (.008, .41), (.014, .39), (.014, .16), (.030, .14), (.030, 0.02)], M["bronze"], 40, tone=.6)
        # small lamps let into the kerb, and rings to tie the ships down
        for i in range(12):
            t = (i + .5) * pi / 6; x, y = cx + 18.85 * cos(t), cy + 18.85 * sin(t)
            if on_path(x, y, .3) or (abs(x) < 12 and 62 < y < 73.5): continue
            la.lathe((x, y, ZP), [(-.02, .115), (.010, .115), (.014, .105), (.014, .080), (.006, .076)], M["bronze"], 28, tone=.5); la.lathe((x, y, ZP), [(-.01, .076), (.008, .074), (.012, .05), (.013, .01)], M["lamp"], 20)
        for i in range(8):
            t = (i + .5) * pi / 4 + .12; x, y = cx + 13.7 * cos(t), cy + 13.7 * sin(t)
            if on_path(x, y, .3): continue
            m.lathe((x, y, ZP), [(-.02, .20), (.008, .20), (.012, .19), (.012, .165), (-.03, .150), (-.04, .02)], M["steel"], 32, tone=.4); torus(m, (x, y, ZP + .012), .095, .017, M["steel"], tilt=(.10 * cos(t * 3), .10 * sin(t * 3)))
    # the raised floor between the two pads
    drop = lambda x, y: on_pad(x, y, 18.9)
    rows(s, -12.6, 12.6, 62.6, 73.0, ZP - .007, M["landing"], wid=(1.4, 1.7), lens=(1.6, 2.6), th=.6, drop=drop, jit=.002)
    s.box((-12.4, 62.7, Z0 - .2), (12.4, 72.9, ZP - .020), M["joint"], chip=0)
    for k, h in ((0, .297), (1, .148)):
        for sg, y, w in ((1, 73.0, 12.2), (-1, 62.6, 4.35)):
            a = y + sg * .43 * k; b = a + sg * .43; x = s.cuts(-w - (0 if sg < 0 else .5 * k), w + (0 if sg < 0 else .5 * k), 1.7, 2.6); n = len(x) - 1; s.blocks(np.c_[(x[1:] + x[:-1]) / 2, np.full(n, (a + b) / 2), np.full(n, Z0 + h / 2 - .1)], np.c_[(x[1:] - x[:-1]) / 2 - .004, np.full(n, .212), np.full(n, h / 2 + .1)], M["path"], c=.022, chip=.10, big=.07)
    s.done(root); m.done(root); la.done(root)

def torus(s, c, R, r, mat, n=28, k=10, tilt=(0, 0)):
    a = np.arange(n) * 2 * pi / n; b = np.arange(k) * 2 * pi / k; A, B = np.meshgrid(a, b, indexing="ij"); x = (R + r * np.cos(B)) * np.cos(A); y = (R + r * np.cos(B)) * np.sin(A); z = r * np.sin(B) + r + x * tilt[0] + y * tilt[1]
    q = np.arange(n * k).reshape(n, k); F = np.stack([q, np.roll(q, -1, 0), np.roll(np.roll(q, -1, 0), -1, 1), np.roll(q, -1, 1)], -1).reshape(-1, 4); s.raw(np.stack([c[0] + x, c[1] + y, c[2] + z], -1).reshape(-1, 3), F.ravel(), np.full(len(F), 4), mat, .5, 0., True)

def strip(s, x0, x1, y0, y1, z, M, along="x", core=1.9, skip=None):
    z = z - .004
    """a path: large slabs in the middle, two side rows, a thin bronze line and a dark green edge"""
    if along == "y": a0, a1, b0, b1 = y0, y1, x0, x1
    else: a0, a1, b0, b1 = x0, x1, y0, y1
    mid, w = (b0 + b1) / 2, (b1 - b0) / 2; e = w - .27; g = e - .065; co = core / 2; bands = [(-co, co, "path", (1.5, 2.5), .012)] if co < g - .2 else [(-g, g, "path", (1.1, 1.9), .012)]
    if co < g - .2: bands += [(-g, -co, "path", (1.0, 2.1), .012), (co, g, "path", (1.0, 2.1), .012)]
    bands += [(-e, -g, "bronze", (2.4, 3.2), .013), (g, e, "bronze", (2.4, 3.2), .013), (-w, -e, "green", (1.6, 2.6), .012), (e, w, "green", (1.6, 2.6), .012)]
    for p, q, mt, ln, up in bands:
        x = s.cuts(a0, a1, *ln); n = len(x) - 1; C = np.c_[(x[1:] + x[:-1]) / 2, np.full(n, mid + (p + q) / 2), np.full(n, z + up - .17) + s.rg.uniform(-.002, .002, n)]; H = np.c_[(x[1:] - x[:-1]) / 2 - .004, np.full(n, (q - p) / 2 - (.004 if mt != "bronze" else 0)), np.full(n, .17)]
        if along == "y": C = C[:, [1, 0, 2]]; H = H[:, [1, 0, 2]]
        if skip is not None: k = ~skip(C[:, 0], C[:, 1]); C, H = C[k], H[k]
        s.blocks(C, H, M[mt], c=.014 if mt != "bronze" else .006, chip=.05 if mt == "path" else 0, big=.06)
def path(col, root, M):
    s = Stone("Lower deck | path between the ships", col, 31); la = Stone("Lower deck | path lamps", col, 32)
    strip(s, *PATH, ZP, M)
    # from the foot of the stairs: a wide slab to step down on, then a narrower way that crosses the steel ring and joins the path
    for (a, b, c, d), sg in zip(SPUR, (-1, 1)): a2, b2 = (a, b + .75) if sg < 0 else (a - .75, b); strip(s, a2, b2, c, c + 2.8, ZP + .006, M, along="y", core=1.5); strip(s, a, b, c + 2.8, d, ZP + .005, M, along="y"); [s.box((a2, y - .14, ZP - .3), (b2, y + .14, ZP + .0135), M["green"], c=.014, chip=0) for y in (c, c + 2.8)]
    for x in (PATH[0], PATH[1]): s.box((min(x, x - np.sign(x) * -.28), PATH[2], ZP - .3), (max(x, x + np.sign(x) * .28), PATH[3], ZP + .012), M["green"], c=.014, chip=0)
    strip(s, -2.7, 2.7, 11.3, 61.74, Z0 + .014, M, along="y", core=2.6)
    slot = lambda x, y, z, ax: (la.blocks([(x, y, z)], [(.16, .045, .012) if ax else (.045, .16, .012)], M["bronze"], c=.004, chip=0), la.blocks([(x, y, z + .006)], [(.13, .022, .010) if ax else (.022, .13, .010)], M["lamp"], c=.003, chip=0))
    for x in np.arange(-26, 26.1, 4.): [slot(x, y, ZP + .012, True) for y in (PATH[2] + .135, PATH[3] - .135)]
    for y in np.arange(15., 60., 6.): [slot(x, y, Z0 + .024, False) for x in (-2.565, 2.565)]
    s.done(root); la.done(root)

def edges(col, root, M, OUT=OUT, name="Lower deck", shift=(0, 0, 0), core=None, start=8.2, middle=(0, 45), bay=6.9):
    s = Stone(name + " | edge, cornice and low wall", col, 41); la = Stone(name + " | low wall lamps", col, 42); t = tan(pi / 8); first = 1 if start == 8.2 else 0
    corn = soft([(-2.2, 22.91), (-.06, 22.91), (0, 22.82), (0, 22.40), (-.10, 22.30), (-.42, 22.22), (-.62, 21.86), (-1.05, 21.62), (-1.05, 21.42), (-2.2, 21.42)], .07); band = soft([(-2.2, 19.72), (-.92, 19.72), (-.80, 19.62), (-.80, 19.36), (-.92, 19.26), (-2.2, 19.26)], .06); arch = soft([(-2.2, 19.26), (-1.0, 19.26), (-1.0, 18.62), (-1.14, 18.56), (-1.14, 17.96), (-1.28, 17.90), (-1.28, 17.30), (-2.2, 17.30)], .035)
    wall = [soft([(-1.86, 22.91), (-.72, 22.91), (-.72, 23.16), (-.86, 23.24), (-1.72, 23.24), (-1.86, 23.16)], .03), soft([(-1.70, 23.24), (-.88, 23.24), (-.88, 23.70), (-1.70, 23.70)], .02), soft([(-1.90, 23.70), (-.68, 23.70), (-.66, 23.78), (-.68, 23.92), (-.98, 24.05), (-1.60, 24.05), (-1.90, 23.92), (-1.92, 23.78)], .05)]
    core = core or [(p[0] * .979, p[1] - 1.9 if p[1] > 9 else p[1]) for p in OUT]; s.prism(core, (0, 0, 19.9), XX, YY, 5.1, M["gray"], c=.05, tone=.3)
    for i in range(len(OUT) - 1):
        a, b = A3(*OUT[i], 0), A3(*OUT[i + 1], 0); d = unit(b - a); n = A3(d[1], -d[0], 0); n = n if n @ (a + b - 2 * A3(*middle, 0)) > 0 else -n; m0, m1 = (0 if i == 0 else t), (0 if i == len(OUT) - 2 else t); L = np.linalg.norm(b - a)
        s.course(a, b, n, corn, M["sandstone"], (2.0, 3.2), m0=m0, m1=m1, jit=.010); s.course(a, b, n, band, M["green"], (2.4, 3.4), m0=m0, m1=m1, jit=.003); s.course(a, b, n, arch, M["sandstone"], (2.6, 4.2), m0=m0, m1=m1, jit=.008)
        # frieze: carved ripple panels between plain blocks
        inner = L - 2 * 1.2 * t; k = max(1, int(round(inner / bay))); w = inner / k
        for q in range(k):
            c = a + d * (1.2 * t + (q + .5) * w); s.relief(c - n * 1.42 + A3(0, 0, 20.57), d, UP, n, w - 1.45, 1.66, ripples(.62, .30), M["sandstone"], res=.07, depth=.16, tone=.35 + .3 * s.rg.random())
        for q in range(k + 1):
            c = a + d * (1.2 * t + q * w); s.blocks([c - n * 1.65 + A3(0, 0, 20.57), c - n * 1.25 + A3(0, 0, 20.57)], [(.74, .55, .845), (.46, .42, .72)], M["sandstone"], X=d, c=.035, chip=.12); s.blocks([c - n * .92 + A3(0, 0, 20.57)], [(.12, .12, .52)], M["gold"], X=d, c=.03, chip=0)
        if first and i in (0, len(OUT) - 2): continue
        # low wall
        a2, b2 = a.copy(), b.copy()
        s0 = start if i == first else 0.; s1 = start if i == len(OUT) - 2 - first else 0.; a2 = a + d * s0; b2 = b - d * s1; Lw = np.linalg.norm(b2 - a2)
        for pr, ln, mt in zip(wall, ((2.0, 3.0), (1.5, 2.6), (1.9, 2.9)), ("sandstone", "gray", "sandstone")): s.course(a2, b2, n, pr, M[mt], ln, m0=0 if s0 else t, m1=0 if s1 else t, jit=.008, c=.02)
        k = max(1, int(round(Lw / 9.0))); ts = [Lw * (q + (0 if k > 2 else .5)) / k for q in range(k + 1 if k > 2 else 1)]
        for u in ts:
            if u < .5 and not s0: continue
            cor = u > Lw - .5 and not s1; c = a2 + d * u - n * 1.29 * (1.0 if not cor else 1.0); nn, dd = (n, d) if not cor else (unit(n + A3(*(lambda e: (e[1], -e[0]))(unit(A3(*OUT[(i + 2) % len(OUT)], 0) - b)[:2]), 0)), None); dd = d if dd is None and not cor else (A3(-nn[1], nn[0], 0) if cor else d)
            if cor and i + 2 >= len(OUT): continue
            if cor: c = b - nn * 1.29 / cos(pi / 8)
            c = c * A3(1, 1, 0); s.blocks([c + A3(0, 0, 23.06), c + A3(0, 0, 23.72), c + A3(0, 0, 24.34), c + A3(0, 0, 24.55)], [(.86, .84, .17), (.72, .70, .50), (.84, .82, .10), (.60, .58, .12)], M["sandstone"], X=dd, c=.035, chip=.10)
            q = c - nn * .705 + A3(0, 0, 23.72); la.blocks([q], [(.17, .03, .27)], M["bronze"], X=dd, c=.012, chip=0); la.blocks([q - nn * .016], [(.095, .024, .19)], M["lamp"], X=dd, c=.008, chip=0); la.blocks([q - nn * .035 + A3(0, 0, .0), q - nn * .035 + A3(0, 0, .10), q - nn * .035 - A3(0, 0, .10)], [(.10, .008, .008)] * 3, M["bronze"], X=dd, c=.002, chip=0)
        # stone spouts that carry the water off the deck
        for q in range(max(1, int(Lw / 18.))): c = a2 + d * (Lw * (q + .5) / max(1, int(Lw / 18.))) ; s.blocks([c * A3(1, 1, 0) + n * .30 + A3(0, 0, 22.02), c * A3(1, 1, 0) + n * .30 + A3(0, 0, 22.25) + d * .20, c * A3(1, 1, 0) + n * .30 + A3(0, 0, 22.25) - d * .20], [(.27, .95, .09), (.07, .95, .15), (.07, .95, .15)], M["gray"], X=d, c=.02, chip=.15)
    for q in (s, la): q.V = [v + A3(*shift) for v in q.V]
    s.done(root); la.done(root)

def under(col, root, M):
    s = Stone("Lower deck | piers and brackets below", col, 51); st = (2.3, 3.4)
    def pier(o, d, w, top, foot, reach, side=9.):
        """o = point on the deck axis where the pier's front stands at the top, d = outwards"""
        o, d = A3(*o, 0), unit(A3(*d, 0)); x = A3(-d[1], d[0], 0); ba = (foot - top) / 13.6; v = unit(A3(0, 0, 1) - d * ba)
        s.ashlar(o + d * (foot - top), x, v, d, (-w, w), (0, 13.7), M["sandstone"], course=(1.7, 1.2, 1.55), lens=st, depth=1.0, jit=.02, c=.05, chip=.12)
        for sg in (-1, 1): s.ashlar(o + x * sg * w - d * side, d, UP, x * sg, (0, side), (0, 13.7), M["sandstone"], course=(1.7, 1.2, 1.55), lens=st, depth=.6, jit=.02, c=.05, chip=.10, span=lambda m: (0, side + (foot - top) * (1 - m / 13.7) - .06))
        s.blocks([o - d * (side + 20) / 2 * 1. + A3(0, 0, 8.7)], [(w - .3, (side + 20) / 2 - .3, 8.7)], M["gray"], X=x, chip=0)
        # stepped brackets, outwards and to both sides
        lv = [(13.6, .7), (14.55, 2.2), (15.5, 4.1), (16.4, 6.3), (17.3, reach)]
        for (z0, r0), (z1, r1) in zip(lv, lv[1:]):
            s.prism(soft([(-6, z0), (r1 - .30, z0), (r1, z0 + .34), (r1, z1), (-6, z1)], .22, 4), o, d, UP, (w - .35) * 2, M["sandstone"], c=.06)
            for sg in (-1, 1): q = r1 * .62; s.prism(soft([(-2, z0), (w - .6 + q - .25, z0), (w - .6 + q, z0 + .34), (w - .6 + q, z1), (-2, z1)], .22, 4), o + d * (r0 * .5 - 2.2), x * sg, UP, 4.2, M["sandstone"], c=.06)
    for X in (11., 30.25, 54., 73.5): [pier((sg * X, 84.6), (0, 1), 2.9, 0., 3.6, 9.6) for sg in (-1, 1)]
    for Y in (22., 45., 67.): [pier((sg * 79.6, Y), (sg, 0), 2.6, 0., 3.4, 9.6, side=5.) for sg in (-1, 1)]
    for sg in (-1, 1): pier((sg * 77.2, 80.2), (sg, 1), 2.4, 0., 3.2, 9.5, side=2.)
    s.done(root)

def frame(s, O, u, n, w0, w1, h0, h1, d0, d1, mat, course=(1.5, 1.1), c=.04, chip=.08, seed=5, lint=(1.6, 2.6)):
    """one step of a portal: opening half width w0 and height h0, outside w1 and h1, from depth d0 to d1 along n. O = middle of the threshold"""
    O, u, n = A3(*O), unit(u), unit(n); r = np.random.default_rng(seed); z = 0.; C, H = [], []; k = 0
    while h0 - z > 1e-3:
        h = course[k % len(course)] * r.uniform(.92, 1.08); k += 1; h = h0 - z if h0 - z < 1.4 * h else h
        for sg in (-1, 1): C.append(O + u * sg * (w0 + w1) / 2 + n * (d0 + d1) / 2 + A3(0, 0, z + h / 2)); H.append(((w1 - w0) / 2 - .003, (d1 - d0) / 2, h / 2 - .004))
        z += h
    x = s.cuts(-w1, w1, *lint)
    for a, b in zip(x, x[1:]): C.append(O + u * (a + b) / 2 + n * (d0 + d1) / 2 + A3(0, 0, (h0 + h1) / 2)); H.append(((b - a) / 2 - .004, (d1 - d0) / 2, (h1 - h0) / 2 - .003))
    s.blocks(C, H, mat, X=u, c=c, chip=chip)
def leaf(s, O, u, n, w, h, M, cols, rws, wicket=None):
    """a bronze door leaf with sunk panels and studs. O = lower corner"""
    O, u, n = A3(*O), unit(u), unit(n); s.blocks([O + u * w / 2 + A3(0, 0, h / 2) - n * .06], [(w / 2, .06, h / 2)], M["bronze"], X=u, c=.01, chip=0, tone=.35); a, b = w / cols, h / rws
    for i in range(cols + 1): s.blocks([O + u * np.clip(i * a, .09, w - .09) + A3(0, 0, h / 2) + n * .035], [(.09, .04, h / 2 - .01)], M["bronze"], X=u, c=.014, chip=0, tone=.55)
    for j in range(rws + 1): s.blocks([O + u * w / 2 + A3(0, 0, np.clip(j * b, .10, h - .10)) + n * .035], [(w / 2 - .01, .043, .10)], M["bronze"], X=u, c=.014, chip=0, tone=.6)
    for i in range(cols):
        for j in range(rws): s.blocks([O + u * (i + .5) * a + A3(0, 0, (j + .5) * b) + n * .012], [(a / 2 - .24, .03, b / 2 - .25)], M["bronze"], X=u, c=.028, chip=0)
    P = [O + u * np.clip(i * a, .09, w - .09) + A3(0, 0, np.clip(j * b, .10, h - .10)) + n * .085 for i in range(cols + 1) for j in range(rws + 1)]; s.blocks(P, [(.045, .022, .045)] * len(P), M["gold"], X=u, c=.018, chip=0)
    if wicket: x, ww, hh = wicket; s.blocks([O + u * x + A3(0, 0, hh / 2 + .02) + n * .06], [(ww / 2, .05, hh / 2)], M["bronze"], X=u, c=.02, chip=0, tone=.9); frame(s, O + u * x, u, n, ww / 2, ww / 2 + .11, hh + .04, hh + .15, 0., .13, M["gold"], course=(hh,), c=.012, chip=0); s.lathe(O + u * (x + ww * .32) + A3(0, 0, 1.05) + n * .12, [(-.02, .05), (.02, .05), (.03, .03)], M["gold"], 16)

def rear_wall(col, root, M):
    s = Stone("Lower deck | palace wall", col, 61); r = Stone("Lower deck | columned walk", col, 62); d = Stone("Lower deck | portal and doors", col, 63); e = Stone("Lower deck | wall bronze and lamps", col, 64)
    CX = (15.2, 22.6, 30.0, 37.4, 44.8); BAY = (18.9, 26.3, 33.7, 41.1, 48.5)
    # ---- columned walk
    for sg in (-1, 1):
        for y, z in ((10.35, .15), (9.95, .30)): x = r.cuts(10.6, 52.3, 2.2, 3.4); n = len(x) - 1; r.blocks(np.c_[sg * (x[1:] + x[:-1]) / 2, np.full(n, y - .8), np.full(n, Z0 + z / 2 - .1)], np.c_[(x[1:] - x[:-1]) / 2 - .004, np.full(n, .8), np.full(n, z / 2 + .1)], M["sandstone"], c=.025, chip=.10, big=.08)
        rows(r, 10.6 if sg > 0 else -52.3, 52.3 if sg > 0 else -10.6, 2.2, 8.8, Z0 + .30, M["path"], wid=(1.2, 1.6), lens=(1.6, 2.6))
        for X in CX + (51.4,):
            x = sg * X; hw = 1.0; r.blocks([(x, 8.0, 23.21 + .24), (x, 8.0, 23.69 + .15)], [(1.34, 1.34, .24), (1.18, 1.18, .15)], M["gray"], c=.05, chip=.18); z = 23.99
            while z < 31.6 - .1:
                h = r.rg.uniform(1.15, 1.6); h = 31.6 - z if 31.6 - z < 1.9 else h; k = 1.02 - .20 * (z + h / 2 - 24) / 7.6; r.blocks([(x, 8.0, z + h / 2)], [(k, k, h / 2 - .003)], M["sandstone"], c=.11, chip=.10, big=.20); z += h
            r.blocks([(x, 8.0, 31.6 + .17), (x, 8.0, 31.94 + .20), (x, 8.0, 32.34 + .24)], [(1.02, 1.02, .17), (1.38, 1.14, .20), (1.80, 1.22, .24)], M["sandstone"], c=.05, chip=.12); r.blocks([(x, 9.0 + .02, 28.2)], [(.10, .05, 1.9)], M["green"], c=.02, chip=0)
        a, b = (sg * 10.5, 0, 0), (sg * 52.3, 0, 0); f = lambda pr, mt, ln, **k: r.course(a, b, YY, pr, M[mt], ln, **k)
        f(soft([(6.8, 32.82), (9.1, 32.82), (9.1, 33.62), (9.22, 33.68), (9.22, 34.34), (6.8, 34.34)], .03), "sandstone", (3.4, 4.0), jit=.008); f(soft([(6.8, 34.34), (9.34, 34.34), (9.42, 34.44), (9.34, 34.60), (6.8, 34.60)], .04), "green", (2.6, 3.6), jit=.003); f([(6.8, 34.6), (9.0, 34.6), (9.0, 35.9), (6.8, 35.9)], "gray", (3., 4.)); f(soft([(1.8, 35.9), (9.25, 35.9), (9.75, 36.18), (10.35, 36.30), (10.45, 36.42), (10.45, 36.78), (10.35, 36.86), (1.8, 36.86)], .05), "sandstone", (2.2, 3.3), jit=.010)
        for c, w in ((13.0, 4.6),) + tuple((x, 7.0) for x in BAY[:4]) + ((48.3, 6.6),): r.relief((sg * c, 9.0, 35.25), XX, UP, YY, w - .5, 1.16, ripples(.45, .26), M["sandstone"], res=.06, depth=.10)
        r.box((min(sg * 10.6, sg * 52.3), 2.0, 34.9), (max(sg * 10.6, sg * 52.3), 7.0, 35.9), M["gray"], tone=.35, chip=0)
        for X in CX: r.box((sg * X - .55, 2.2, 33.9), (sg * X + .55, 7.0, 34.95), M["sandstone"], c=.05)
        # ---- wall behind the walk, with deep niches
        holes = [(x - 2.05, x + 2.05, 0.45, 8.6) for x in BAY]; U = (10.5, 52.3); s.ashlar((0, 2.4, 23.21), (sg, 0, 0), UP, YY, U, (0, 11.8), M["sandstone"], holes=holes, course=(1.25, .8, 1.4), lens=(1.5, 2.8), depth=.6)
        for i, x in enumerate(BAY):
            o = (sg * x, 0, 23.66); frame(s, o, XX, YY, 1.68, 2.35, 7.8, 8.5, .5, 1.9, M["gray"], seed=70 + i); s.box((sg * x - 2.3, .05, 23.3), (sg * x + 2.3, 2.38, 23.66), M["sandstone"], c=.03); s.box((sg * x - 1.75, .1, 23.6), (sg * x + 1.75, .5, 31.6), M["green"], chip=0, tone=.5)
            s.relief((sg * x, .5, 28.4), XX, UP, YY, 2.7, 5.2, sun_dunes(2.7, 5.2, 5), M["green"], res=.035, depth=.13); frame(s, o, XX, YY, 2.05, 2.42, 8.15, 8.55, 2.35, 2.55, M["sandstone"], c=.03, seed=90 + i)
            e.lathe((sg * x, 1.35, 23.66), [(0, .34), (.05, .34), (.08, .25), (.30, .17), (.52, .24), (.60, .40), (.66, .43), (.68, .40), (.62, .34)], M["bronze"], 40, tone=.4); e.lathe((sg * x, 1.35, 23.66), [(.60, .345), (.64, .30), (.66, .15), (.665, .02)], M["lamp"], 28)
        # ---- upper wall: heavy battered fins with deep dark slots between them, one carved band, one great cornice
        zb, zt = 36.86, 57.1; bat = .15; vf = unit((0, -bat, 1)); hl = (zt - zb)
        for X in CX + (51.4,):
            hw = 2.25 if X < 51 else 1.0; s.ashlar((sg * X, 6.3, zb), XX, vf, YY, (-hw, hw), (0, hl * 1.011), M["sandstone"], course=(1.75, 1.2, 1.5), lens=(1.6, 2.9), depth=.7, c=.05, chip=.12, narrow=lambda m: .012 * m)
            for q in (-1, 1): s.ashlar((sg * X + q * hw, 0, zb), YY, unit((-q * .012, 0, 1)), (q, 0, 0), (0, 6), (0, hl), M["sandstone"], course=(1.75, 1.2, 1.5), lens=(1.8, 3.0), depth=.5, c=.045, chip=.08, span=lambda m: (.2, 6.3 - bat * m - .05))
            s.prism(soft([(.2, zt - .02), (3.35, zt - .02), (3.2, zt + .05), (.2, zt + .05)], .01), (sg * X, 0, 0), YY, UP, hw * 1.9, M["gray"], c=.005)
        s.ashlar((0, .75, zb), (sg, 0, 0), UP, YY, (10., 52.3), (0, hl), M["green"], holes=[(x - .55, x + .55, 5.0, 16.6) for x in BAY], course=(2.1, 1.6), lens=(1.4, 2.2), depth=.5, c=.02, chip=.03, jit=.006)
        for x in BAY:
            w = 1.6 if x < 48 else 1.15; e.box((sg * x - .6, .12, zb + 4.9), (sg * x + .6, .2, zb + 16.7), M["window"], chip=0)
            for z in np.arange(zb + 5.6, zb + 16.5, .92): e.box((sg * x - .6, .34, z - .10), (sg * x + .6, .56, z + .10), M["bronze"], c=.02, chip=0)
            for q in (-.57, .57): e.box((sg * x + q - .07, .3, zb + 4.9), (sg * x + q + .07, .88, zb + 16.7), M["bronze"], c=.02, chip=0)
            for k, (z0, z1, y1) in enumerate(((0, 1.5, 4.6), (1.5, 2.8, 3.3), (2.8, 3.9, 2.1))): s.box((sg * x - w, .3, zb + z0), (sg * x + w, y1, zb + z1), M["sandstone"], c=.05, chip=.15)
            for z0, z1, y1 in ((17.4, 18.5, 1.7), (18.5, 19.4, 2.35), (19.4, 20.3, 2.95)): s.box((sg * x - w, .3, zb + z0), (sg * x + w, y1, zb + z1), M["sandstone"], c=.05, chip=.10)
        a, b = (sg * 9.6, 0, 0), (sg * 52.3, 0, 0); s.course(a, b, YY, soft([(.3, 57.1), (3.75, 57.1), (3.85, 57.25), (3.75, 57.5), (.3, 57.5)], .05), M["green"], (2.4, 3.4), jit=.004); s.course(a, b, YY, [(.3, 57.5), (3.3, 57.5), (3.3, 59.3), (.3, 59.3)], M["gray"], (3., 4.))
        L = r.cuts(10.0, 52.3, 5.2, 6.4)
        for x0, x1 in zip(L, L[1:]): s.relief((sg * (x0 + x1) / 2, 3.3, 58.4), XX, UP, YY, x1 - x0 - .5, 1.7, ripples(.66, .32), M["sandstone"], res=.07, depth=.20, tone=.3 + .4 * s.rg.random())
        for x in L: s.box((sg * x - .28, 2.8, 57.5), (sg * x + .28, 3.62, 59.3), M["sandstone"], c=.05)
        t_ = np.linspace(0, 1, 9); cav = [(.3, 59.3), (3.35, 59.3), (3.35, 59.55)] + [(3.35 + 2.1 * (1 - cos(q * pi / 2)), 59.55 + 1.75 * sin(q * pi / 2)) for q in t_[1:]] + [(5.55, 61.35), (5.55, 62.35), (5.35, 62.75), (.3, 62.75)]; s.course(a, b, YY, cav, M["sandstone"], (2.4, 3.8), jit=.015, c=.04)
        banner(sg * 9.28, 11.0, 39.6, 1.75, 11.4, col, root, M, 7 + sg); e.box((sg * 9.28 - 1.05, 10.92, 39.6), (sg * 9.28 + 1.05, 11.04, 39.72), M["bronze"], c=.03, chip=0)
        for q in (-.85, .85): e.box((sg * 9.28 + q - .05, 9.6, 39.58), (sg * 9.28 + q + .05, 11.1, 39.74), M["bronze"], c=.02, chip=0)
    # ---- portal: one battered block that rises above the cornice, a doorway that steps back five times, a carved panel over it
    W = (8.0, 7.45, 6.95, 6.5, 6.08); Hh = (16.4, 15.3, 14.3, 13.3, 12.4); Y = (11.2, 9.2, 7.1, 5.0, 2.9, .8); o = (0, 0, Z0); bt = .0734; vt = unit((0, -bt, 1)); HT = 42.0
    d.ashlar((0, 11.2, Z0), XX, vt, YY, (-10.5, 10.5), (0, HT), M["sandstone"], holes=[(-8.0, 8.0, 0, 16.4), (-6.3, 6.3, 21.4, 35.4)], course=(1.7, 1.15, 1.5), lens=(1.6, 3.0), depth=.9, c=.05, chip=.10, narrow=lambda m: .028 * m)
    for sg in (-1, 1): d.ashlar((sg * 10.5, 0, Z0), YY, unit((-sg * .028, 0, 1)), (sg, 0, 0), (0, 1), (0, HT), M["sandstone"], course=(1.7, 1.15, 1.5), lens=(1.8, 3.0), depth=.6, c=.05, chip=.09, span=lambda m: (.3, 11.2 - bt * m - .06))
    for k, mt in ((1, "sandstone"), (2, "green"), (3, "sandstone"), (4, "gray")): frame(d, o, XX, YY, W[k], W[k - 1] + .42, Hh[k], Hh[k - 1] + .42, Y[k + 1], Y[k], M[mt], seed=10 + k, course=(1.7, 1.2), c=.05)
    z = Z0 + 21.4; frame(d, (0, 0, z + .5), XX, YY, 5.75, 6.7, 12.9, 13.9, 7.7, 8.65, M["gray"], seed=21, c=.05); d.box((-6.7, 7.5, z - .3), (6.7, 9.35, z + .5), M["sandstone"], c=.06); d.box((-6.2, 6.9, z), (6.2, 7.6, z + 14), M["green"], chip=0, tone=.5); d.relief((0, 7.6, z + 6.9), XX, UP, YY, 11.4, 12.7, sun_dunes(11.4, 12.7), M["green"], res=.045, depth=.42)
    d.box((-9.2, .3, 41.2), (9.2, 6.9, 65.6), M["gray"], chip=0, tone=.4); d.box((-9.2, .3, 60.), (9.2, 7.4, 65.9), M["gray"], chip=0, tone=.4)
    y1 = 11.2 - bt * HT; x1 = 10.5 - .028 * HT; top = [(-1.2, 64.7), (.0, 64.7), (.05, 64.95)] + [(.05 + 1.35 * (1 - cos(q * pi / 2)), 64.95 + 1.3 * sin(q * pi / 2)) for q in np.linspace(.12, 1, 7)] + [(1.5, 66.35), (1.5, 67.3), (1.3, 67.6), (-1.2, 67.6)]
    d.course((-x1, y1, 0), (x1, y1, 0), YY, top, M["sandstone"], (2.2, 3.4), m0=1., m1=1., c=.04)
    for sg in (-1, 1): d.course((sg * x1, 0, 0), (sg * x1, y1, 0), (sg, 0, 0), top, M["sandstone"], (2.2, 3.4), m1=1., c=.04)
    d.box((-x1 + .2, .2, 66.3), (x1 - .2, y1 - .2, 67.4), M["gray"], chip=0, tone=.4)
    leaf(d, (-6.0, .92, Z0), XX, YY, 5.97, 12.3, M, 3, 6); leaf(d, (.03, .92, Z0), XX, YY, 5.97, 12.3, M, 3, 6, wicket=(2.98, 1.16, 2.2))
    for sg in (-1, 1): e.box((sg * 9.28 - .16, 11.0, 25.2), (sg * 9.28 + .16, 11.24, 27.4), M["bronze"], c=.03, chip=0); e.box((sg * 9.28 - .085, 11.2, 25.32), (sg * 9.28 + .085, 11.27, 27.28), M["lamp"], c=.01, chip=0); torus(d, (sg * .75, 1.05, Z0 + 3.4), .20, .028, M["gold"])
    d.box((-7.9, 1.0, Z0 - .2), (7.9, 11.6, Z0 + .012), M["path"], c=.02, chip=0, tone=.6)
    [x.done(root) for x in (s, r, d, e)]

def banner(x, y, top, w, h, col, root, M, seed, name="Lower deck"):
    rg = np.random.default_rng(seed); a, b = 60, 150; u = np.linspace(-1, 1, a); v = np.linspace(0, 1, b); U, V = np.meshgrid(u, v); p = rg.uniform(0, 6, 4); f = .10 * (V ** .6) * (np.sin(U * 5.2 + p[0] + .8 * V) + .5 * np.sin(U * 9.1 + p[1] - 1.4 * V)) + .035 * np.sin(V * 9 + p[2]) * V; tip = .06 * (1 - abs(U)) * (V > .97)
    P = np.stack([x + U * w / 2 * (1 - .05 * V) + .03 * np.sin(V * 7 + p[3]), y + f, top - V * h - tip * h * .5], -1); edge = np.maximum(sst(abs(U), .80, .84) * (1 - sst(abs(U), .90, .94)), sst(V, .925, .935) * (1 - sst(V, .955, .965))); dia = abs(U) * w / 2 / .85 + abs(V - .30) * h / 1.9; edge = np.maximum(edge, sst(dia, .78, .80) * (1 - sst(dia, .98, 1.0))); edge = np.maximum(edge, 1 - sst(dia, .34, .37))
    s = Stone(f"{name} | banner {'left' if x > 0 else 'right'} ", col, seed); q = np.arange(a * b).reshape(b, a); F = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); s.raw(P.reshape(-1, 3), F.ravel(), np.full(len(F), 4), M["banner"], edge.ravel(), 0., True); return s.done(root)

def towers(col, root, M):
    s = Stone("Lower deck | corner towers", col, 71); e = Stone("Lower deck | tower bronze and doors", col, 72); H = 70.6; bt = .020; v = unit((0, -bt, 1)); co = (1.8, 1.25, 1.6); yf = 17.4
    for sg in (-1, 1):
        cx = 69. * sg; r0, r1 = 20.5, 62.5; holes = [(-5.0, 5.0, 0, 13.2), (-7.0, 7.0, r0, r1)]
        s.ashlar((cx, yf, Z0), XX, v, YY, (-16.6, 16.6), (0, H), M["sandstone"], holes=holes, course=co, lens=(1.8, 3.6), depth=.9, c=.05, chip=.09, narrow=lambda z: .016 * z)
        for q in (-1, 1):
            s.ashlar((cx + q * 16.6, 0, Z0), YY, unit((-q * .016, 0, 1)), (q, 0, 0), (0, 1), (0, H), M["sandstone"], course=co, lens=(2.0, 3.8), depth=.6, c=.05, chip=.07, span=lambda m: (-15.6, yf - bt * m - .06)); s.ashlar((cx + q * 16.85, 0, Z0), YY, UP, (q, 0, 0), (-15.6, yf + .75), (0, 3.0), M["gray"], course=(1.6, 1.4), lens=(2.2, 3.8), depth=.6, c=.06, chip=.12)
        s.ashlar((cx, yf + .8, Z0), XX, UP, YY, (-17.1, 17.1), (0, 3.0), M["gray"], holes=[(-6.2, 6.2, 0, 3.0)], course=(1.6, 1.4), lens=(2.2, 3.8), depth=.9, c=.06, chip=.12); s.box((cx - 15.3, -15., Z0), (cx + 15.3, 13.7, 93.4), M["gray"], chip=0, tone=.4)
        o = (cx, 0, Z0)
        for k, (w0, w1, h0, h1, y0, y1, mt) in enumerate(((4.75, 6.1, 12.2, 14.2, 16.7, 19.4, "sandstone"), (4.1, 5.1, 11.0, 12.8, 15.6, 17.4, "green"), (3.45, 4.4, 9.8, 11.5, 14.3, 15.9, "gray"))): frame(s, o, XX, YY, w0, w1, h0, h1, y0, y1, M[mt], seed=40 + k, c=.05)
        s.blocks([(cx, 18.5, Z0 + 14.65)], [(6.9, 1.5, .45)], M["sandstone"], c=.10); s.box((cx - 15.2, 13., Z0 + 9.8), (cx + 15.2, 14.3, Z0 + r0), M["gray"], chip=0, tone=.4)
        for q in (-3.42, .02): leaf(e, (cx + q, 14.45, Z0), XX, YY, 3.40, 9.7, M, 2, 5, wicket=(1.7, 1.1, 2.15) if q > 0 else None)
        # one tall recess that steps in, with two heavy blades
        z0, z1 = Z0 + r0, Z0 + r1; s.ashlar((cx, 14.25, z0), XX, UP, YY, (-7.0, 7.0), (0, r1 - r0), M["green"], course=(2.2, 1.7), lens=(1.5, 2.5), depth=.5, c=.02, chip=.03, jit=.006); frame(s, (cx, 0, z0), XX, YY, 5.6, 7.05, r1 - r0 - 2.4, r1 - r0, 14.2, 15.45, M["gray"], seed=55, c=.05, course=(2.2, 1.7))
        s.box((cx - 7.2, 13.9, z0 - .9), (cx + 7.2, 17.7, z0 + .1), M["sandstone"], c=.08); s.box((cx - 5.6, 14.1, z0 + .1), (cx + 5.6, 16.6, z0 + 1.3), M["sandstone"], c=.07); s.box((cx - 5.6, 14.1, z0 + 1.3), (cx + 5.6, 15.5, z0 + 2.4), M["sandstone"], c=.07)
        for q in (-1.95, 1.95):
            for k in range(14): a, b = z0 + 1.3 + k * 2.62, z0 + 1.3 + (k + 1) * 2.62; y1 = 16.5 - 1.0 * k / 13; s.blocks([(cx + q, (14.2 + y1) / 2, (a + b) / 2)], [(.72 - .012 * k, (y1 - 14.2) / 2, 1.306)], M["sandstone"], c=.06, chip=.08)
        for q in (-3.9, 0., 3.9): e.box((cx + q - .20, 14.2, z0 + 2.4), (cx + q + .20, 14.52, z1 - 4.2), M["bronze"], c=.04, chip=0); e.blocks([(cx + q, 14.45, z) for z in np.arange(z0 + 5, z1 - 5, 5.2)], [(.42, .22, .16)] * len(np.arange(z0 + 5, z1 - 5, 5.2)), M["bronze"], c=.04, chip=0)
        yt = yf - bt * 68.; a = 16.6 - .016 * 68.; pr = [(-2.0, 90.9), (.0, 90.9), (.05, 91.2)] + [(.05 + 1.25 * (1 - cos(q * pi / 2)), 91.2 + 1.5 * sin(q * pi / 2)) for q in np.linspace(.12, 1, 7)] + [(1.4, 92.8), (1.4, 94.0), (1.2, 94.35), (-2.0, 94.35)]; k = [(cx - a, -14.6), (cx + a, -14.6), (cx + a, yt), (cx - a, yt)]; s.box((cx - 15.4, -15., 93.0), (cx + 15.4, yt - 1., 94.2), M["gray"], chip=0, tone=.4)
        for i, n in ((1, (1, 0, 0)), (2, (0, 1, 0)), (3, (-1, 0, 0))): p, q = k[i], k[(i + 1) % 4]; s.course((*p, 0), (*q, 0), n, pr, M["sandstone"], (2.4, 3.6), m0=0 if i == 1 else 1., m1=0 if i == 3 else 1., jit=.012, c=.04)
    s.done(root); e.done(root)

def service(col, root, M):
    """what a working deck needs: water and fuel posts with a coiled hose"""
    s = Stone("Lower deck | water and fuel posts", col, 81)
    for sg in (-1, 1):
        x, y = sg * 49.0, 44.0; X = (0, 1, 0); s.blocks([(x, y, Z0 + .12), (x, y, Z0 + .72), (x, y, Z0 + 1.32)], [(1.0, .62, .14), (.82, .46, .48), (.92, .56, .10)], M["sandstone"], X=X, c=.035, chip=.14)
        n = -sg; s.blocks([(x + n * .465, y, Z0 + .74)], [(.52, .02, .32)], M["bronze"], X=X, c=.015, chip=0)
        for q, mt in ((-.42, "gold"), (.42, "steel")):
            P = lambda z, r: (z, r); s.lathe((x, y + q, Z0 + 1.42), [(0, .13), (.05, .13), (.07, .09), (.24, .09), (.26, .12), (.34, .12), (.36, .07), (.40, .05)], M[mt], 24)
        t = np.linspace(0, 2 * pi * 4.6, 230); R = .30 + .055 * t / (2 * pi); px = x + n * 1.45 + R * np.cos(t); py = y + .9 + R * np.sin(t); pz = Z0 + .045 + .02 * np.sin(t * .7) * 0; hose(s, np.c_[np.r_[px, np.linspace(px[-1], x + n * .55, 12)[1:]], np.r_[py, np.linspace(py[-1], y + .42, 12)[1:]], np.r_[pz + 0 * t, Z0 + .045 + .40 * np.linspace(0, 1, 12)[1:] ** 2]], .038, M["hose"])
    s.done(root)
def hose(s, P, r, mat, k=10):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T, UP); u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]; w = np.cross(u, T); a = np.arange(k) * 2 * pi / k; V = P[:, None] + r * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None]); m = len(P); q = np.arange(m * k).reshape(m, k); F = np.stack([q[:-1], np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:], q[1:]], -1).reshape(-1, 4); s.raw(V.reshape(-1, 3), F.ravel(), np.full(len(F), 4), mat, .5, 0., True)

def drift(s, P, n, w, h, mat, seed, z):
    """sand blown against a line of stone. P = points on the line, n = direction away from the stone"""
    rg = np.random.default_rng(seed); P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(12, int(L[-1] / .22)); t = np.linspace(0, L[-1], m); Q = np.stack([np.interp(t, L, P[:, i]) for i in range(2)], 1); nn = np.broadcast_to(np.asarray(n, float), (len(P), 2)); nn = np.stack([np.interp(t, L, nn[:, i]) for i in range(2)], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]
    a = sum(np.sin(t * f + rg.uniform(0, 6.28)) / f ** .5 for f in (.17, .41, .93, 2.1, 4.3)); a = np.clip(.42 + .30 * a, 0, 1.25) * sst(t, 0, 1.5) * sst(L[-1] - t, 0, 1.5); k = 14; v = np.linspace(0, 1, k); X = Q[:, None] + nn[:, None] * (v[None, :, None] * w * (a[:, None, None] * .85 + .02)); rp = .012 * np.sin(t[:, None] * 9 + v[None] * 7) * v[None] * (1 - v[None]) * 4; Zz = z - .012 + (h * a)[:, None] * (1 - v[None]) ** 1.8 + rp * a[:, None]
    V = np.concatenate([X, Zz[..., None]], -1); q = np.arange(m * k).reshape(m, k); F = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); p0, p1, p2 = V[1, 0], V[1, 1], V[2, 1]
    if np.cross(p1 - p0, p2 - p0)[2] < 0: F = F[:, ::-1]
    s.raw(V.reshape(-1, 3), F.ravel(), np.full(len(F), 4), mat, .5, 0., True)
def drifts(col, root, M):
    s = Stone("Lower deck | blown sand", col, 91); m = M["sand"]; i = 0
    for sg in (-1, 1):
        for P, n, w, h, z in (([(sg * 11.2, 10.4), (sg * 52., 10.4)], (0, 1), 1.5, .13, Z0), ([(sg * 62.7, 18.25), (sg * 52.2, 18.25)], (0, 1), 1.9, .24, Z0), ([(sg * 75.3, 18.25), (sg * 86., 18.25)], (0, 1), 2.2, .30, Z0), ([(sg * 51.9, 11.), (sg * 51.9, 18.)], (-sg, 0), 1.6, .22, Z0), ([(sg * 89.1, 19.), (sg * 89.1, 81.)], (-sg, 0), 1.5, .20, Z0), ([(sg * 88.8, 81.6), (sg * 76.4, 94.)], (-sg, -1), 1.4, .18, Z0), ([(sg * 76., 94.1), (sg * 1., 94.1)], (0, -1), 1.2, .15, Z0), ([(sg * 50., 2.45), (sg * 11., 2.45)], (0, 1), .9, .10, Z0 + .30)): drift(s, P, n, w, h, m, 300 + i, z); i += 1
        a = np.linspace(-.3, 1.5, 40) if sg > 0 else np.linspace(pi - 1.5, pi + .3, 40); drift(s, np.c_[sg * 24 + 20.88 * np.cos(a), 56 + 20.88 * np.sin(a)], np.c_[np.cos(a), np.sin(a)], 1.2, .11, m, 340 + sg, Z0)
    s.done(root)

def lights(col, root):
    """a few real lamps, all warm and weak"""
    def area(n, p, to, size, e, c=(1., .58, .27)): l = D.lights.new(n, "AREA"); l.size = size; l.energy = e; l.color = c; o = D.objects.new(n, l); col.objects.link(o); o.parent = root; from_ = A3(*p); o.location = p; import mathutils; o.rotation_euler = mathutils.Vector(tuple(A3(*to) - from_)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.visible_glossy = False
    for sg in (-1, 1):
        for x in (18.9, 26.3, 33.7, 41.1, 48.5): area("Lower deck | niche lamp", (sg * x, 1.35, 24.4), (sg * x, .7, 30), .4, 60)
        area("Lower deck | tower door lamp", (sg * 69, 16.4, 33.6), (sg * 69, 17.8, 23), 1.6, 130)
    area("Lower deck | portal lamp", (0, 10.4, 38.6), (0, 2.6, 25), 5., 300)

def build(col, root, M):
    import time
    for f in (paving, pads, path, edges, under, rear_wall, towers, service, drifts): t = time.time(); f(col, root, M); print("LOWER", f.__name__, round(time.time() - t, 1), "s")
    lights(col, root)
