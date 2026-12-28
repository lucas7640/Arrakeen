# Three designs that replace the flat green panels of the palace's rear wall. Metres of the palace frame: x along the wall, y out of the wall, z up.
# One mesh per part, repeated as linked copies. Bays sit between the brick buttresses (every 48 m), fins on the storey above (every 14.5 m).
import bpy, sys, os
import numpy as np
from math import pi, radians
from mathutils import Matrix
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "RoyalPads"))
import kit, mats
from kit import Stone, sst
D = bpy.data
BAYS = [140., 188., 236., 284., 332., 380., 428.]          # middles of the full bays, right half of the rear wall
SIDE = 97.3                                                   # the narrow bay beside the stair tower
BUTTRESS = [116. + 48 * i for i in range(8)]
FINS = [87.51 + 14.5 * i for i in range(23)]
Z0, Z1, BACK = 13.1, 61.62, -6.6
front = lambda z: 5.95 - .031 * z                             # sloped face of a buttress

def materials(P):
    """P = brick, plasteel, plascrete of the approved set"""
    M = dict(P); g = lambda n: D.materials.get(n)
    M["block"] = g("Panel | pale sandstone") or mats.stone("Panel | pale sandstone", (.30, .205, .135), (.47, .345, .235), (.60, .47, .335), 14.)
    M["green"] = g("Panel | worn green granite") or mats.stone("Panel | worn green granite", (.006, .032, .022), (.011, .064, .043), (.034, .108, .076), 14., layers=0., wet=.8, polish=.45, vary=.7, sandy=.8)
    M["bronze"] = g("Panel | aged bronze") or mats.metal("Panel | aged bronze", (.088, .052, .026), (.30, .195, .100), .46, patina=(.034, .062, .047))
    M["dark"] = g("Panel | deep shadow") or mats.plain("Panel | deep shadow", (.030, .025, .021), .95)
    M["lamp"] = g("Panel | warm light") or mats.lamp("Panel | warm light", .55)
    M["ground"], M["figure"] = (M["plascrete"], M["green"]) if os.environ.get("HAWK") == "green" else (M["green"], M["block"])
    return M

# ---------- shapes
def slab(s, poly, x0, x1, mat, c=.18, tone=None):
    """outline in (y, z), thick from x0 to x1"""
    s.prism(poly, ((x0 + x1) / 2, 0, 0), (0, 1, 0), (0, 0, 1), x1 - x0, mat, c=c, tone=tone)
def plate(s, poly, y0, y1, mat, c=.16, tone=None):
    """outline in (x, z), thick from y0 to y1"""
    s.prism(poly, (0, (y0 + y1) / 2, 0), (1, 0, 0), (0, 0, 1), y1 - y0, mat, c=c, tone=tone)
def frame(s, hw, hole, y1, depth, mat, z=(Z0, Z1), **k):
    """wall of fitted blocks with one opening. hole = (half width, bottom, top)"""
    a = dict(course=(1.55, 1.05, 1.8), lens=(2.2, 4.2), c=.05, chip=.06, gap=.012, jit=.018); a.update(k)
    s.ashlar((0, y1, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (-hw, hw), z, mat, holes=[(-hole[0], hole[0], hole[1], hole[2])], depth=depth, **a)

# ---------- faceted carving: flat facets meet on a ridge, so low sun draws every edge
def facet(s, P, R, y, edge, rise, mat, tone=None):
    """six-point outline P (tip, right low, right high, tip, left high, left low) in (x, z) and a two-point ridge R; y = where it stands, edge = upright side, rise = height of the ridge"""
    P, R = np.asarray(P, float), np.asarray(R, float); V = np.concatenate([np.c_[P[:, 0], np.full(6, y), P[:, 1]], np.c_[P[:, 0], np.full(6, y + edge), P[:, 1]], np.c_[R[:, 0], np.full(2, y + edge + rise), R[:, 1]]])
    F = [(6, 7, 12), (7, 8, 13, 12), (8, 9, 13), (9, 10, 13), (10, 11, 12, 13), (11, 6, 12)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, np.roll(P, -1, 0))) > 0: F = [f[::-1] for f in F]
    s.faces(V, F, mat, s.rg.random() if tone is None else tone, 0.)
def blade(s, x, z, ang, L, w, y, edge, rise, mat, tone=None):
    """long feather blade from its root (x, z), ang from upright, outwards positive"""
    d = np.array([np.sin(ang), np.cos(ang)]); n = np.array([d[1], -d[0]]); o = np.array([x, z]); p = lambda t, k: o + d * t * L + n * k * w
    facet(s, [p(0, 0), p(.08, .85), p(1., 1.), p(.985, .55), p(.86, -1.), p(.08, -.85)], [p(.12, 0), p(.86, .35)], y, edge, rise, mat, tone)
def hawk(s, zc, y, mat, k=1.):
    """Atreides hawk of stone blades: raised fan of wings, spear body, head turned aside. About 26 m wide and 34 m high at k = 1"""
    g = np.radians; Z = lambda v: zc + v * k
    for q in (-1, 1):
        for i, (L, w) in enumerate(((12.6, 1.30), (15.6, 1.35), (17.4, 1.35), (17.6, 1.35), (16.6, 1.3), (14.2, 1.25), (11.0, 1.15))): blade(s, q * (2.5 + 1.02 * i) * k, Z(2.2 - 1.55 * i), q * g(7 + 3.7 * i), L * k, w * k, y, 2.6 - .36 * i, .7, mat, (.15, .8, .35, .95, .25, .7, .45)[i])
        for i, L in enumerate((6.6, 8.0, 8.4, 7.6, 6.0)): blade(s, q * (1.9 + 1.12 * i) * k, Z(.6 - 1.75 * i), q * g(9 + 4.5 * i), L * k, 1.3 * k, y + 1.7, 2.1 - .34 * i, .7, mat, (.7, .2, .85, .35, .6)[i])
        for i, L in enumerate((9.6, 7.8)): blade(s, q * 1.25 * (i + 1) * k, Z(-6.2 + .5 * i), q * g(180 - 5 * (i + 1)), L * k, 1.2 * k, y, 1.0 - .2 * i, .6, mat)
    blade(s, 0, Z(-6.2), g(180), 10.8 * k, 1.15 * k, y + .3, 1.2, .7, mat)
    p = lambda *a: [(x * k, Z(z)) for x, z in a]
    facet(s, p((0, -10.4), (2.3, -3.4), (2.7, 2.6), (0, 6.2), (-2.7, 2.6), (-2.3, -3.4)), p((0, -4.6), (0, 2.6)), y + 2.6, 1.0, 1.7, mat, .6)
    facet(s, p((-.2, 3.6), (1.7, 5.6), (1.75, 8.2), (.1, 9.9), (-1.7, 8.7), (-1.9, 5.6)), p((-.1, 6.3), (.2, 8.3)), y + 3.7, 1.0, 1.1, mat, .8); facet(s, p((1.2, 6.1), (2.5, 6.5), (3.7, 4.6), (3.75, 6.7), (2.7, 8.3), (1.2, 8.9)), p((2.0, 7.2), (3.0, 7.0)), y + 3.9, .8, .7, mat, .1)

# ---------- design A: hawk bays
def a_bay(s, M, hw, full):
    o = hw - 4.4; back = -7.6
    s.box((-hw, back - 1.2, Z0), (hw, back - .5, Z1), M["dark"], chip=0)
    frame(s, hw, (o, 16.8, 57.0), 1.7, 6.6, M["block"], z=(Z0, 58.9)); frame(s, o + .5, (o - 1.15, 18.0, 55.8), -2.9, 5., M["plasteel"], z=(16.4, 57.4), lens=(6., 10.), course=(3.2,), chip=.02)
    s.box((-hw, -2.2, 59.15), (hw, 2.7, Z1 - .02), M["plasteel"], c=.22, chip=0)
    W = o - .9; s.ashlar((0, back + .1, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (-W, W), (17.4, 56.4), M["ground"], course=(4.9,), lens=(5.2, 7.2), depth=.7, gap=.03, c=.05, chip=.03, jit=.03)
    if full: hawk(s, 36.6, back, M["figure"], .985)
    else:
        for x in np.linspace(-W + 1.9, W - 1.9, 4): slab(s, [(back, 18.4), (-3.4, 18.4), (-4.4, 55.6), (back, 55.6)], x - .62, x + .62, M["plasteel"], c=.25)
def a_fin(s, M):
    for x in (-1.95, 1.95): s.ashlar((x, -7.3, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (-1.05, 1.05), (63.6, 86.4), M["block"], course=(1.55, 1.05, 1.8), lens=(2.4, 2.6), depth=5., c=.05)
    s.box((-1.1, -12.2, 63.6), (1.1, -10.6, 86.4), M["green"], chip=0); s.box((-3.6, -12.3, Z1 - .1), (3.6, -6.5, 63.6), M["plasteel"], c=.14, chip=0); s.box((-3.5, -12.3, 86.4), (3.5, -6.7, 89.4), M["plasteel"], c=.16, chip=0)
def a_rib(s, M):
    for x in (-1.25, 1.25): slab(s, [(front(1) - .6, 1), (front(1) + 1.1, 1), (front(59.4) + 1.1, 59.4), (front(59.4) - .6, 59.4)], x - .62, x + .62, M["plasteel"], c=.16)
    slab(s, [(front(1) - .6, 1), (front(1) + .25, 1), (front(59.4) + .25, 59.4), (front(59.4) - .6, 59.4)], -.7, .7, M["green"], c=.02)
    for z in (20., 40.): s.box((-2.15, front(z) - .5, z - .42), (2.15, front(z) + 1.32, z + .42), M["bronze"], c=.08, chip=0)

# ---------- design B: wind blades
def curve(P, n=9):
    """smooth line through the given points"""
    P = np.asarray(P, float); t = np.arange(len(P)); u = np.linspace(0, len(P) - 1, n * (len(P) - 1) + 1); Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; out = []
    for v in u: i = min(int(v), len(P) - 2); f = v - i; a, b, c, d = Q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return [tuple(p) for p in out]
def b_bay(s, M, hw, full):
    back = -9.0; s.ashlar((0, back, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (-hw, hw), (Z0, Z1), M["green"], course=(4.9,), lens=(5.2, 7.2), depth=.7, gap=.03, c=.05, chip=.03, jit=.03); n = 5 if full else 3; p = 2 * (hw - 1.6) / n
    s.prism([(back - .3, Z0), (1.6, Z0), (1.2, 16.2), (back - .3, 21.5)], (0, 0, 0), (0, 1, 0), (0, 0, 1), 2 * hw, M["plascrete"], c=.22)
    for i in range(n):
        u = (i - (n - 1) / 2) / ((n - 1) / 2); x = u * (hw - 1.6 - p / 2); lo = 19.4 + 10.5 * (1 - abs(u)) ** 1.1
        slab(s, curve([(back - .2, lo + 7.), (-2.6, lo + 2.2), (2.6, lo)], 4) + curve([(3.9, lo + 2.2), (3.6, lo + 2.2 + .3 * (Z1 - lo - 2.2)), (2.5, lo + 2.2 + .65 * (Z1 - lo - 2.2)), (.9, Z1 - .05)], 5) + [(back - .2, Z1 - .05)], x - 1.45, x + 1.45, M["plasteel"], c=.55)
    s.box((-hw, back, 57.4), (hw, -.9, Z1 - .04), M["plascrete"], c=.2, chip=0)
def b_fin(s, M): slab(s, [(-12.3, Z1 - .1)] + curve([(-5.2, Z1 - .1), (-5.9, 69.), (-8.0, 80.), (-10.6, 90.8)], 5) + [(-12.3, 90.8)], -1.45, 1.45, M["plasteel"], c=.50)
def b_rib(s, M): slab(s, [(front(4) - .6, 4)] + curve([(front(4) + .5, 4), (front(9) + 1.9, 9), (front(34) + 1.7, 34), (front(60) + .5, 60)], 5) + [(front(60) - .6, 60)], -1.0, 1.0, M["plasteel"], c=.38)

# ---------- design C: sunken steps
def c_bay(s, M, hw, full):
    n = 5; step = 2.7; y0 = 2.3; o0, i0 = hw - 2.6, 3.0; s.box((-hw, y0 - n * step - 1.6, Z0), (hw, y0 - n * step - 1., Z1), M["dark"], chip=0); lean = .075
    for k in range(n):
        t = k / (n - 1); o = o0 + (i0 - o0) * t; bot = 14.4 + 7.0 * t; top = 59.0 - 8.5 * t; y1 = y0 - step * k; oo = hw if k == 0 else o + (o0 - i0) / (n - 1) + 1.0; b = Z0 if k == 0 else bot - 2.2; tt = Z1 - .04 if k == 0 else top + 2.6; m = M["brick" if k == 0 else "plasteel" if k == n - 1 else "plascrete"]; d = step + .5; sh = lambda z: lean * (z - bot) * (o / o0) ** .6
        for q in (-1, 1): plate(s, [(q * oo, b), (q * (o - sh(b)), b), (q * (o - sh(tt)), tt), (q * oo, tt)], y1 - d, y1, m, c=.12)
        w0, w1 = o - sh(top), o - sh(tt); plate(s, [(-w0 - .02, top), (w0 + .02, top), (w1 + .02, tt), (-w1 - .02, tt)], y1 - d + .02, y1 - .02, m, c=.12); v0, v1 = o - sh(b), o - sh(bot); plate(s, [(-v0 - .02, b), (v0 + .02, b), (v1 + .02, bot), (-v1 - .02, bot)], y1 - d + .02, y1 - .02, m, c=.12)
    e = y0 - n * step - .9; s.box((-3.6, e, 20.), (3.6, e + .5, 52.), M["green"], chip=0); s.box((-.22, e + .4, 24.), (.22, e + .75, 47.), M["bronze"], c=.02, chip=0)
def c_fin(s, M):
    for w, y, z, m in ((3.1, -8.6, 89.8, "brick"), (1.55, -6.4, 82.5, "plasteel")): plate(s, [(-w, Z1 - .1), (w, Z1 - .1), (w * .72, z), (-w * .72, z)], -12.3, y, M[m], c=.2)
def c_rib(s, M): pass
DESIGN = dict(A=(a_bay, a_fin, a_rib), B=(b_bay, b_fin, b_rib), C=(c_bay, c_fin, c_rib))
def build(key, sc, root, M):
    col = D.collections.new("Wall design " + key); sc.collection.children.link(col); bay, fin, rib = DESIGN[key]; count = 0
    def part(name, fn, places, seed):
        nonlocal count
        s = Stone(f"Wall design {key} | {name}", col, seed); fn(s); o = s.done(root)
        if o is None: return
        count += len(o.data.vertices); o.location = (places[0], 0, 0)
        for x in places[1:]: q = o.copy(); col.objects.link(q); q.location = (x, 0, 0)
    part("bay", lambda s: bay(s, M, 18.6, True), BAYS, 11); part("narrow bay", lambda s: bay(s, M, 12.9, False), [SIDE], 12); part("fin", lambda s: fin(s, M), FINS, 13); part("buttress rib", lambda s: rib(s, M), BUTTRESS, 14)
    print("PANELS", key, len(col.objects), "objects", count, "points stored once"); return col

# ---------- take the old flat parts out, in copies of the old objects
def strip_old(sc, FR, x_from=85.):
    """returns the untouched old objects and their trimmed copies"""
    old, new = [], []; INV = FR.inverted()
    for o in list(sc.objects):
        if o.type != "MESH" or not o.name.startswith(("Royal \u2022 flight balcony", "Audience Keep |", "1.6.11g trimmed | Royal")): continue
        me = o.data; n = len(me.vertices); co = np.empty(n * 3, "f"); me.vertices.foreach_get("co", co); Q = np.array(INV @ o.matrix_world); P = co.reshape(-1, 3) @ Q[:3, :3].T + Q[:3, 3]
        e = np.empty(len(me.edges) * 2, "i"); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); lab = np.arange(n)
        while len(e):
            m = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); nw = lab.copy(); np.minimum.at(nw, e[:, 0], m); np.minimum.at(nw, e[:, 1], m); nw = nw[nw]
            if (nw == lab).all(): break
            lab = nw
        u, inv = np.unique(lab, return_inverse=True); lo = np.full((len(u), 3), 1e9); hi = -lo; np.minimum.at(lo, inv, P); np.maximum.at(hi, inv, P)
        cx = (lo[:, 0] + hi[:, 0]) / 2; near = lambda L: np.min(abs(cx[:, None] - np.array(L)), 1); wid = hi[:, 0] - lo[:, 0]
        kill = (near(FINS) < .6) & (wid < 7.5) & (lo[:, 2] > 61.) & (hi[:, 2] < 91.) & (hi[:, 1] < -5.) & (lo[:, 1] > -18.)
        kill |= (near(BUTTRESS) < .6) & (wid < 6.) & (lo[:, 1] > 2.5) & (lo[:, 2] > 8.) & (hi[:, 2] < 63.)
        kill |= (lo[:, 0] > 85) & (lo[:, 0] < 100) & (hi[:, 0] > 400) & (hi[:, 1] < 1.6) & (lo[:, 1] > -2) & (lo[:, 2] > 50) & (hi[:, 2] < 61.3)
        vk = kill[inv]; ls = np.empty(len(me.polygons), "i"); me.polygons.foreach_get("loop_start", ls); lv = np.empty(len(me.loops), "i"); me.loops.foreach_get("vertex_index", lv); dead = vk[lv[ls]]
        sheet = [p.index for p in me.polygons if o.name.startswith("Audience Keep") and p.area and all(abs(P[v, 1]) < .3 for v in p.vertices) and min(P[v, 2] for v in p.vertices) > 12.5 and max(P[v, 2] for v in p.vertices) > 55]
        dead[sheet] = True
        if not dead.any(): continue
        import bmesh
        c = o.copy(); c.data = me.copy(); c.name = "Trimmed | " + o.name; o.users_collection[0].objects.link(c); bm = bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(dead)[0]], context="FACES"); bm.to_mesh(c.data); bm.free(); old.append(o); new.append(c)
        print("PANELS trimmed", o.name.strip(), "pieces", int(kill.sum()), "faces", int(dead.sum()), "of", len(dead), "wall sheets", len(sheet))
    return old, new
def rest_of_wall(sc, root, mat, x1=84.):
    """keeps the old green sheet where no design is built, so the left half stays closed"""
    me = D.meshes.new("Old green sheet | rest"); me.from_pydata([(x1, 0, Z0), (-491.3, 0, Z0), (-491.3, 0, Z1), (x1, 0, Z1), (491.3, 0, Z0), (446.8, 0, Z0), (446.8, 0, Z1), (491.3, 0, Z1)], [], [(0, 1, 2, 3), (4, 5, 6, 7)]); me.materials.append(mat); o = D.objects.new(me.name, me); sc.collection.objects.link(o); o.parent = root; return o
