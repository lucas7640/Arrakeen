# Stone building kit for the palace landing decks. Metres, palace frame: x along the rear wall, y away from the palace, z up.
# Everything is laid from separate fitted blocks with chamfered, sometimes chipped edges, so no long edge is perfectly straight.
import bpy, math
import numpy as np
from math import pi, sin, cos, tan, radians, sqrt
D = bpy.data
A3 = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-12)
sst = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))

# ---- template of a chamfered box: every corner has three points, one on each neighbouring face
_S = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float)
_id = lambda s: int((s[0] > 0) * 4 + (s[1] > 0) * 2 + (s[2] > 0))
def _template():
    F, edge = [], []
    P = lambda k, a: k * 3 + a
    pos = np.array([_S[k] * np.where(np.arange(3) == a, 1., .8) for k in range(8) for a in range(3)])
    def put(f, e):
        q = pos[list(f)]; n = np.cross(q[1] - q[0], q[2] - q[0]); f = tuple(f) if n @ q.mean(0) > 0 else tuple(f)[::-1]; F.append(f); edge.append(e)
    for a in range(3):
        p, q = [i for i in range(3) if i != a]
        for s in (-1, 1):
            c = []
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): t = [0, 0, 0]; t[a] = s; t[p] = u; t[q] = v; c.append(P(_id(t), a))
            put(c, 0.)
        for u in (-1, 1):
            for v in (-1, 1):
                t = [0, 0, 0]; t[p] = u; t[q] = v; t[a] = -1; k0 = _id(t); t[a] = 1; k1 = _id(t); put((P(k0, p), P(k1, p), P(k1, q), P(k0, q)), 1.)
    for k in range(8): put((P(k, 0), P(k, 1), P(k, 2)), 1.)
    return F, np.array(edge)
_F, _E = _template(); _L = np.concatenate([np.array(f) for f in _F]); _N = np.array([len(f) for f in _F])

class Stone:
    """collects blocks and shapes for one object"""
    def __init__(s, name, col, seed=1): s.name, s.col, s.rg = name, col, np.random.default_rng(seed); s.V, s.L, s.N, s.M, s.T, s.E, s.S, s.mats, s.n = [], [], [], [], [], [], [], [], 0
    def _mat(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def raw(s, V, L, N, mat, tone=.5, edge=0., smooth=False):
        V = np.asarray(V, float).reshape(-1, 3); N = np.asarray(N, int); s.V.append(V); s.L.append(np.asarray(L, int) + s.n); s.N.append(N); s.M.append(np.full(len(N), s._mat(mat))); s.T.append(np.broadcast_to(np.asarray(tone, float), len(V)).copy()); s.E.append(np.broadcast_to(np.asarray(edge, float), len(N)).copy()); s.S.append(np.full(len(N), smooth)); s.n += len(V); return s
    def faces(s, V, F, mat, tone=.5, edge=0., smooth=False): return s.raw(V, np.concatenate([np.asarray(f) for f in F]), [len(f) for f in F], mat, tone, edge, smooth)
    # ---- many blocks at once
    def blocks(s, C, H, mat, X=(1, 0, 0), Z=(0, 0, 1), c=.03, chip=.10, tone=None, warp=None, big=.13):
        """C centres, H half sizes (n x 3) along X, Y, Z; warp maps finished points, for rings"""
        C = np.asarray(C, float).reshape(-1, 3); n = len(C)
        if not n: return s
        H = np.broadcast_to(np.asarray(H, float), (n, 3)); rg = s.rg; cc = np.minimum(c, H.min(1) * .45)[:, None, None, None] * rg.uniform(.65, 1.45, (n, 8, 3, 3))
        bad = rg.random((n, 8)) < chip; room = np.minimum(big, H.min(1) * .8)[:, None, None, None]; cc = np.where(bad[..., None, None], np.maximum(cc, room * rg.uniform(.25, 1., (n, 8, 3, 3))), cc)
        off = np.where(np.eye(3, dtype=bool)[None, None], 0., cc)          # point a keeps full size along a
        P = _S[None, :, None, :] * (H[:, None, None, :] - off)
        X = np.asarray(X, float); Z = np.asarray(Z, float); X = np.broadcast_to(X, (n, 3)); Z = np.broadcast_to(Z, (n, 3)); X = X / np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(Z, X); Y /= np.linalg.norm(Y, axis=1)[:, None]; Z = np.cross(X, Y)
        W = C[:, None, None] + P[..., :1] * X[:, None, None] + P[..., 1:2] * Y[:, None, None] + P[..., 2:] * Z[:, None, None]; W = W.reshape(-1, 3)
        if warp is not None: W = warp(W)
        t = rg.random(n) if tone is None else np.broadcast_to(np.asarray(tone, float), n)
        L = (np.arange(n)[:, None] * 24 + _L[None]).ravel(); return s.raw(W, L, np.tile(_N, n), mat, np.repeat(t, 24), np.tile(_E, n))
    def box(s, lo, hi, mat, c=.03, chip=.06, tone=None): lo, hi = np.asarray(lo, float), np.asarray(hi, float); return s.blocks([(lo + hi) / 2], [(hi - lo) / 2], mat, c=c, chip=chip, tone=tone)
    # ---- a wall of fitted blocks with openings
    def cuts(s, a, b, lo, hi):
        """random lengths that fill a to b"""
        L = b - a
        if L <= hi * 1.02: return np.array([a, b])
        k = max(2, int(round(L / ((lo + hi) / 2)))); w = s.rg.uniform(lo, hi, k); return a + np.r_[0, np.cumsum(w)] * L / w.sum()
    def ashlar(s, O, u, v, n, U, W, mat, holes=(), course=(1.15, .72, 1.3), lens=(1.6, 3.1), depth=.5, gap=.006, c=.028, chip=.07, jit=.012, tone=None, narrow=None, span=None):
        """O origin on the outer face, u and v along the wall, n outwards; U = (u0, u1), W = (v0, v1); holes = (u0, u1, v0, v1)"""
        O, u, v, n = A3(*O), unit(u), unit(v), unit(n); lev = sorted({W[0], W[1]} | {h[i] for h in holes for i in (2, 3) if W[0] < h[i] < W[1]}); C, H = [], []; k = 0
        for a, b in zip(lev, lev[1:]):
            q = a
            rows = []
            while b - q > 1e-4:
                h = course[k % len(course)] * s.rg.uniform(.94, 1.06); k += 1; h = b - q if b - q < h * 1.45 else h; rows.append((q, q + h)); q += h
            for z0, z1 in rows:
                m = (z0 + z1) / 2; nar = narrow(m) if narrow else 0.; iv = [(U[0] + nar, U[1] - nar)] if span is None else [span(m)]
                for h in holes:
                    if h[2] < m < h[3]: iv = [p for (e, f) in iv for p in ((e, min(f, h[0])), (max(e, h[1]), f)) if p[1] - p[0] > .02]
                for e, f in iv:
                    x = s.cuts(e, f, *lens)
                    for x0, x1 in zip(x, x[1:]): C.append((x0 + x1, z0 + z1)); H.append((x1 - x0 - gap, z1 - z0 - gap))
        C, H = np.array(C) / 2, np.array(H) / 2; j = s.rg.uniform(-jit, jit, len(C)); P = O + C[:, :1] * u + C[:, 1:] * v + (j - depth / 2)[:, None] * n
        return s.blocks(P, np.c_[H[:, 0], np.full(len(H), depth / 2), H[:, 1]], mat, X=u, Z=v, c=c, chip=chip, tone=tone)
    # ---- moulding laid in lengths; profile points are (outwards, up)
    def course(s, p0, p1, out, prof, mat, lens=(1.8, 3.0), gap=.008, c=.025, m0=0., m1=0., jit=.006, tone=None, smooth=False, up=(0, 0, 1)):
        p0, p1, out, up = A3(*p0), A3(*p1), unit(out), unit(up); d = p1 - p0; L = np.linalg.norm(d); d /= L; Q = np.asarray(prof, float); k = len(Q); ce = Q.mean(0)
        if np.cross(np.r_[1., 0, 0], np.r_[0, 1., 0])[2] * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, np.roll(Q, -1, 0))) < 0: Q = Q[::-1]
        if np.cross(out, up) @ d < 0: Q = Q[::-1]
        x = s.cuts(0, L, *lens); In = Q + (ce - Q) * np.minimum(1, c / np.maximum(np.linalg.norm(ce - Q, axis=1), 1e-6))[:, None]
        for i, (a, b) in enumerate(zip(x, x[1:])):
            j = s.rg.uniform(-jit, jit); V = []
            for t, R in ((a + gap / 2, In), (a + gap / 2 + c, Q), (b - gap / 2 - c, Q), (b - gap / 2, In)):
                sh = (R[:, 0] * m0 if i == 0 and t < (a + b) / 2 else 0) + (-R[:, 0] * m1 if i == len(x) - 2 and t > (a + b) / 2 else 0)
                V.append(p0 + (t + sh)[:, None] * d if np.ndim(sh) else p0 + t * d * np.ones((k, 1))); V[-1] = V[-1] + (R[:, :1] + j) * out + R[:, 1:] * up
            F = [tuple(range(k))[::-1], tuple(range(3 * k, 4 * k))] + [(r * k + q, r * k + (q + 1) % k, (r + 1) * k + (q + 1) % k, (r + 1) * k + q) for r in range(3) for q in range(k)]
            s.faces(np.concatenate(V), F, mat, s.rg.random() if tone is None else tone, [0., 0.] + [1.] * k + [0.] * k + [1.] * k, smooth)
        return s
    def lathe(s, c, prof, mat, n=32, tone=None, smooth=True, phase=0., flute=None, square=0.):
        """rings (z, r) stacked; flute = (count, depth, z0, z1)"""
        f = np.arange(n) * 2 * pi / n + phase; V = []
        for z, r in prof:
            rr = np.full(n, float(r))
            if flute and flute[2] <= z <= flute[3]: rr = rr * (1 - flute[1] * np.abs(np.cos(flute[0] * f / 2)) ** .7)
            V.append(np.c_[c[0] + rr * np.cos(f), c[1] + rr * np.sin(f), np.full(n, c[2] + z)])
        m = len(prof); F = [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))] + [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
        return s.faces(np.concatenate(V), F, mat, s.rg.random() if tone is None else tone, 0., smooth)
    def prism(s, poly, o, ax, ay, depth, mat, c=.04, tone=None):
        """flat outline extruded, with chamfered rims"""
        ax, ay = unit(ax), unit(ay); az = np.cross(ax, ay); Q = np.asarray(poly, float)
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, np.roll(Q, -1, 0))) < 0: Q = Q[::-1]
        k = len(Q); e = np.roll(Q, -1, 0) - Q; e /= np.linalg.norm(e, axis=1)[:, None]; nn = np.c_[-e[:, 1], e[:, 0]]; mm = nn + np.roll(nn, 1, 0); mm /= np.maximum((mm * nn).sum(1), .3)[:, None]; In = Q + mm * c; o = A3(*o)
        V = np.concatenate([o + R[:, :1] * ax + R[:, 1:] * ay + z * az for z, R in ((-depth / 2, In), (-depth / 2 + c, Q), (depth / 2 - c, Q), (depth / 2, In))])
        F = [tuple(range(k))[::-1], tuple(range(3 * k, 4 * k))] + [(r * k + q, r * k + (q + 1) % k, (r + 1) * k + (q + 1) % k, (r + 1) * k + q) for r in range(3) for q in range(k)]
        return s.faces(V, F, mat, s.rg.random() if tone is None else tone, [0., 0.] + [1.] * k + [0.] * k + [1.] * k)
    def relief(s, O, u, v, n, W, H, f, mat, res=.06, depth=.12, tone=.5):
        """carved panel: f(x, y) gives 0 to 1 of the depth, x and y in metres from the panel's middle"""
        O, u, v, n = A3(*O), unit(u), unit(v), unit(n); a, b = max(8, int(W / res)), max(8, int(H / res)); x = np.linspace(-W / 2, W / 2, a); y = np.linspace(-H / 2, H / 2, b); X, Y = np.meshgrid(x, y); h = np.asarray(f(X, Y), float); rim = np.minimum(W / 2 - abs(X), H / 2 - abs(Y)); h = h * sst(rim, 0, .10)
        P = O + X[..., None] * u + Y[..., None] * v + (h * depth)[..., None] * n; q = np.arange(a * b).reshape(b, a); F = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4)
        if np.cross(u, v) @ n < 0: F = F[:, ::-1]
        return s.raw(P.reshape(-1, 3), F.ravel(), np.full(len(F), 4), mat, tone, 0., True)
    def done(s, parent=None):
        if not s.V: return None
        me = D.meshes.new(s.name); V = np.concatenate(s.V); L = np.concatenate(s.L); N = np.concatenate(s.N); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype("f").ravel()); me.loops.add(len(L)); me.loops.foreach_set("vertex_index", L.astype("i")); me.polygons.add(len(N)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(N)[:-1]].astype("i")); me.polygons.foreach_set("material_index", np.concatenate(s.M).astype("i")); me.polygons.foreach_set("use_smooth", np.concatenate(s.S))
        for m in s.mats: me.materials.append(m)
        me.update(calc_edges=True); me.validate(); me.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(s.T).astype("f")); me.attributes.new("edge", "FLOAT", "FACE").data.foreach_set("value", np.concatenate(s.E).astype("f"))
        o = D.objects.new(s.name, me); s.col.objects.link(o); o.parent = parent; return o

def soft(poly, r=.05, n=3):
    """rounds the corners of a profile"""
    Q = np.asarray(poly, float); out = []; k = len(Q)
    for i in range(k):
        a, b, c = Q[i - 1], Q[i], Q[(i + 1) % k]; u, v = unit(a - b), unit(c - b); t = min(r, np.linalg.norm(a - b) * .45, np.linalg.norm(c - b) * .45)
        for w in np.linspace(0, 1, n): out.append((1 - w) ** 2 * (b + u * t) + 2 * w * (1 - w) * b + w * w * (b + v * t))
    return np.array(out)

def polar(cx, cy, z=0.):
    """for blocks laid out as (angle * mean radius, radius, z): bends them into a ring. x carries the angle in radians"""
    def f(W): a, r = W[:, 0], W[:, 1]; return np.c_[cx + r * np.cos(a), cy + r * np.sin(a), W[:, 2] + z]
    return f

def ring(s, cx, cy, r0, r1, z0, z1, mat, n, phase=0., gap=.008, jit=.003, c=.02, chip=.06, skip=None, tone=None, spans=None):
    """a ring of wedge blocks. skip(x, y) leaves out blocks"""
    a = phase + np.arange(n + 1) * 2 * pi / n if spans is None else np.asarray(spans); m = (a[1:] + a[:-1]) / 2; w = (a[1:] - a[:-1]) / 2; rm = (r0 + r1) / 2; keep = np.ones(len(m), bool)
    if skip is not None: keep = ~skip(cx + rm * np.cos(m), cy + rm * np.sin(m))
    m, w = m[keep], w[keep]; k = len(m)
    if not k: return
    # work in stretched units so the chamfer stays even, then bend
    f = polar(cx, cy); C = np.c_[m * rm, np.full(k, rm), np.full(k, (z0 + z1) / 2) + s.rg.uniform(-jit, jit, k)]; H = np.c_[w * rm - gap / 2, np.full(k, (r1 - r0 - gap) / 2), np.full(k, (z1 - z0) / 2)]
    s.blocks(C, H, mat, c=c, chip=chip, big=.07, tone=tone, warp=lambda W: f(np.c_[W[:, 0] / rm, W[:, 1], W[:, 2]]))

# ---- carved patterns, original, all from wind ripples and wings
def ripples(p=.62, bend=.30):
    """long dune lines that run along the wall and meet and part"""
    def f(x, y): t = (y / p + bend * np.sin(x * 1.05 + .5) * (1 + .5 * np.sin(x * .37 + 1.)) + .22 * np.sin(x * 2.3 + y * .8)) % 1; return sst(t, .0, .55) * (1 - sst(t, .80, .99))
    return f
def sun_dunes(W, H, n=6):
    """a sun with straight rays over rows of dunes"""
    def f(x, y):
        c, R = H * .17, W * .165; r = np.hypot(x, y - c); a = np.arctan2(x, y - c); t = abs(((a / (pi / 12) + .5) % 1) - .5) * 2; h = .20 * sst(.62 - t * (.5 + .5 * np.clip(r / R / 3, 0, 1)), 0, .10) * sst(r, R * 1.22, R * 1.26)
        h = np.where(r < R, .30 + .35 * sst(R - r, 0, .10) + .25 * sst(R * .74 - r, 0, .08) * 1. - .30 * sst(R * .40 - r, 0, .06), h)
        for k in range(n):
            y0 = H * (-.055 - .072 * k) + H * .050 * np.sin(x * (5.2 - .35 * k) / W + 1.9 * k) + H * .018 * np.sin(x * 11. / W + 2.7 * k); d = y0 - y; w = .5 + .5 * np.sin(d * 14. - x * .9 + k); h = np.where(d > 0, .30 + .115 * k + .10 * sst(d, 0, .07) - .07 * w * sst(d, .25, .5) * (1 - sst(d, 1.0, 1.7)), h)
        return h
    return f
def wings(R=8., rows=6, n=9):
    """feathers that open like a fan from the bottom middle"""
    def f(x, y):
        y = y + R * .52; r = np.hypot(x, y); a = np.arctan2(x, np.maximum(y, -9)); h = np.zeros_like(r)
        for k in range(rows):
            r0, r1 = R * (.16 + .84 * k / rows), R * (.16 + .84 * (k + 1.45) / rows); m = n + 2 * k; b = pi * .98 / m; t = (a + pi / 2 + (k % 2) * b / 2) % b / b - .5; q = (r - r0) / (r1 - r0); tip = 1 - 1.9 * t * t; inside = (q > 0) & (q < tip); d = np.minimum(.5 - abs(t), np.maximum(tip - q, 0) * 1.1); g = sst(d, .015, .09) * (.35 + .55 * q) * (1 - .45 * np.exp(-(t / .035) ** 2)); h = np.where(inside, np.maximum(g, .16), h)
        return h
    return f
def winged_sun(R=9., rows=5):
    """a disc on a tall spear between two spread wings, all in low steps"""
    def f(x, y):
        y0 = y + R * .60; r = np.hypot(x, y0); a = np.arctan2(abs(x), y0); h = np.zeros_like(r)
        for k in range(rows):
            m = 5 + k; q0, q1 = .20, 1.72; b = (q1 - q0) / m; t = (a - q0) / b; i = np.floor(t); t = t - i - .5; L = R * (.34 + .17 * k) * (1.10 - .055 * i); r0 = R * (.10 + .14 * k); q = (r - r0) / (L - r0); tip = 1 - 1.5 * t * t; ok = (a > q0) & (a < q1) & (q > 0) & (q < tip) & (i >= 0); d = np.minimum(.5 - abs(t), np.maximum(tip - q, 0) * 1.6); g = sst(d, .01, .10) * (.45 + .45 * q); h = np.where(ok, np.maximum(g, .14), h)
        w = R * .060 * (1 + .9 * np.clip(y0 / R, 0, 1)); sp = np.minimum(w - abs(x), R * 1.02 - y0); h = np.where((sp > 0) & (y0 > 0), .30 + .45 * sst(sp, 0, .10) + .25 * sst(sp, R * .030, R * .034), h); c = np.hypot(x, y0 - R * .98); rr = R * .19; return np.where(c < rr, .35 + .35 * sst(rr - c, 0, .12) + .30 * sst(rr * .62 - c, 0, .10), h)
    return f
def steps_pattern(p=1.5, k=4):
    """nested diamonds in low steps"""
    def f(x, y): a = (abs(((x / p + .5) % 1) - .5) + abs(((y / p + .5) % 1) - .5)) * 2 * k; t = a % 1; return (np.floor(a) + sst(t, .0, .18)) / (2 * k)
    return f
