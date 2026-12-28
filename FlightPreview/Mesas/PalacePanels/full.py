# Wind blades (design B, Lucas's pick) on the rear wall and both side walls of the palace. Metres of the palace frame.
# Repeated parts are linked copies. Uses the shapes of panels.py; v01 files stay as they are.
import bpy, bmesh, sys, os
import numpy as np
from math import pi
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import panels
from panels import Stone, b_bay, b_fin, b_rib, front, slab, curve, Z0, Z1
D = bpy.data
REAR_BUTT = [q * (116. + 48 * i) for q in (1, -1) for i in range(8)]
REAR_BAYS = [q * (140. + 48 * i) for q in (1, -1) for i in range(7)]
FINS = [q * (15.01 + 14.5 * i) for q in (1, -1) for i in range(28)]
S1 = [-22. - 52.727 * i for i in range(12)]; S2 = [-636.5 - 53.1 * i for i in range(11)]      # buttresses of the side walls, two stretches
X1, X2 = 491.32, 480.52                                                                          # the two stretches stand on these planes
ZG = 43.95                                                                                       # underside of the old window gallery on the side walls, it stays
mid = lambda L: [(a + b) / 2 for a, b in zip(L, L[1:])]

def side_bay(s, M, hw=20.9, n=6):
    """as b_bay, six blades for the wider bays of the side walls"""
    back = -9.0; s.ashlar((0, back, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (-hw, hw), (Z0, ZG), M["green"], course=(4.9,), lens=(5.2, 7.2), depth=.7, gap=.03, c=.05, chip=.03, jit=.03); p = 2 * (hw - 1.6) / n
    s.prism([(back - .3, Z0), (1.6, Z0), (1.2, 16.2), (back - .3, 21.5)], (0, 0, 0), (0, 1, 0), (0, 0, 1), 2 * hw, M["plascrete"], c=.22)
    for i in range(n):
        u = (i - (n - 1) / 2) / ((n - 1) / 2); x = u * (hw - 1.6 - p / 2); lo = 18.6 + 7.5 * (1 - abs(u)) ** 1.1; L = ZG - lo - 2.2
        slab(s, curve([(back - .2, lo + 7.), (-2.6, lo + 2.2), (2.6, lo)], 4) + curve([(3.9, lo + 2.2), (3.6, lo + 2.2 + .3 * L), (3.2, lo + 2.2 + .65 * L), (2.7, ZG)], 5) + [(back - .2, ZG)], x - 1.45, x + 1.45, M["plasteel"], c=.55)
def buttress(s, M):
    """brick buttress like the ones on the rear wall, standing on the ground"""
    sec = lambda z, w, y: [(-w, -1.5, z), (-w, y - 2, z), (-w + 2.6, y, z), (w - 2.6, y, z), (w, y - 2, z), (w, -1.5, z)]
    V = sec(0., 7.9, front(0)) + sec(ZG, 6.1, front(ZG)); F = [(6, 7, 8, 9, 10, 11)[::-1]] + [(i, i + 6, i + 7, i + 1) for i in range(5)]; s.faces(V, F, M["brick"])
    slab(s, [(front(4) - .6, 4)] + curve([(front(4) + .5, 4), (front(9) + 1.7, 9), (front(26) + 1.5, 26), (front(ZG) + .4, ZG)], 5) + [(front(ZG) - .6, ZG)], -1.0, 1.0, M["plasteel"], c=.38)
def ledge(s, M, L): s.box((-L / 2, -1., ZG - .3), (L / 2, 0., Z1 - .02), M["plasteel"], c=.05, chip=0); s.box((-L / 2, -.9, Z1 - .02), (L / 2, 4.6, Z1 + 1.15), M["brick"], c=.15, chip=0)
def pier(s, M, lo, hi): s.box((*lo, 0.), (*hi, Z1 - .02), M["brick"], c=.35, chip=0); s.box((lo[0] - .5, lo[1] - .5, Z1 - .02), (hi[0] + .5, hi[1] + .5, Z1 + 1.2), M["brick"], c=.15, chip=0)

def build(sc, root, M, name="Palace walls | wind blades"):
    col = D.collections.new(name); sc.collection.children.link(col); once = 0; put = 0
    def part(label, fn, places, seed):
        nonlocal once, put
        s = Stone(f"Wind blades | {label}", col, seed); fn(s); o = s.done(root); once += len(o.data.vertices)
        for i, (x, y, r) in enumerate(places):
            q = o if i == 0 else o.copy()
            if i: col.objects.link(q)
            q.location = (x, y, 0); q.rotation_euler = (0, 0, r); put += len(o.data.polygons)
    both = lambda X, L: [(q * X, y, -q * pi / 2) for q in (1, -1) for y in L]
    part("rear bay", lambda s: b_bay(s, M, 18.6, True), [(x, 0, 0) for x in REAR_BAYS], 11)
    part("rear bay beside the stair towers", lambda s: b_bay(s, M, 12.9, False), [(97.3, 0, 0), (-97.3, 0, 0)], 12)
    part("rear end bay", lambda s: b_bay(s, M, 11.4, False), [(470.3, 0, 0), (-470.3, 0, 0)], 15)
    part("fin", lambda s: b_fin(s, M), [(x, 0, 0) for x in FINS], 13); part("rear buttress spine", lambda s: b_rib(s, M), [(x, 0, 0) for x in REAR_BUTT], 14)
    part("side bay", lambda s: side_bay(s, M), both(X1, mid(S1)) + both(X2, mid(S2)), 16); part("side buttress", lambda s: buttress(s, M), both(X1, S1) + both(X2, S2), 17)
    for i, (X, a, b) in enumerate(((X1, 2.5, -623.1), (X2, -620., -1183.4))): part(f"side ledge {i + 1}", lambda s: ledge(s, M, a - b), both(X, [(a + b) / 2]), 18 + i)
    for i, (lo, hi) in enumerate((((479., -16.5), (494., 2.6)), ((477., -623.4), (494., -607.5)), ((468., -631.), (483.4, -620.)), ((468., -1185.6), (483.4, -1173.)))):
        for q in (1, -1): part(f"corner pier {i + 1}{'' if q > 0 else ' left'}", lambda s: pier(s, M, (lo[0] if q > 0 else -hi[0], lo[1]), (hi[0] if q > 0 else -lo[0], hi[1])), [(0, 0, 0)], 30 + i)
    print("FULL", len(col.objects), "objects,", once, "points stored once,", put, "faces on screen"); return col

def strip_old(sc, FR):
    """hides nothing itself: returns the old objects and trimmed copies of them, without the flat green parts of rear and sides"""
    old, new = [], []; INV = FR.inverted(); tot = 0
    for o in list(sc.objects):
        if o.type != "MESH" or not o.name.startswith(("Royal \u2022 flight balcony", "1.6.11g trimmed | Royal", "Audience Keep | Red plaster", "Audience wings |")): continue
        me = o.data; n = len(me.vertices)
        if not n: continue
        co = np.empty(n * 3, "f"); me.vertices.foreach_get("co", co); Q = np.array(INV @ o.matrix_world); P = co.reshape(-1, 3) @ Q[:3, :3].T + Q[:3, 3]
        e = np.empty(len(me.edges) * 2, "i"); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); lab = np.arange(n)
        while len(e):
            m = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); nw = lab.copy(); np.minimum.at(nw, e[:, 0], m); np.minimum.at(nw, e[:, 1], m); nw = nw[nw]
            if (nw == lab).all(): break
            lab = nw
        _, inv = np.unique(lab, return_inverse=True); k = inv.max() + 1; lo = np.full((k, 3), 1e9); hi = -lo; np.minimum.at(lo, inv, P); np.maximum.at(hi, inv, P); c = (lo + hi) / 2; w = hi - lo; near = lambda v, L: np.min(abs(v[:, None] - np.array(L)), 1); royal = "flight balcony" in o.name
        kill = royal & (near(c[:, 0], FINS) < .6) & (w[:, 0] < 7.5) & (lo[:, 2] > 61.) & (hi[:, 2] < 91.) & (hi[:, 1] < -5.) & (lo[:, 1] > -18.)
        kill |= royal & (near(c[:, 0], REAR_BUTT) < .6) & (w[:, 0] < 6.) & (lo[:, 1] > 2.5) & (lo[:, 2] > 8.) & (hi[:, 2] < 63.)
        kill |= royal & (w[:, 0] > 300) & (hi[:, 1] < 1.6) & (lo[:, 1] > -2) & (lo[:, 2] > 50) & (hi[:, 2] < 61.3)
        kill |= (not royal) & (lo[:, 2] > 12.5) & (hi[:, 2] < 44.15) & (w[:, 2] > 1.) & (w[:, 0] < 13) & (w[:, 1] < 13) & (abs(c[:, 0]) > 478) & (abs(c[:, 0]) < 502) & (np.minimum(near(c[:, 1], S1), near(c[:, 1], S2)) < 1.5)
        ls = np.empty(len(me.polygons), "i"); me.polygons.foreach_get("loop_start", ls); lv = np.empty(len(me.loops), "i"); me.loops.foreach_get("vertex_index", lv); dead = kill[inv][lv[ls]]; sheets = 0; roof = []
        if o.name.startswith("Audience Keep | Red plaster"):
            for p in me.polygons:
                q = P[list(p.vertices)]; a, b = q.min(0), q.max(0)
                if a[2] < 12.5 or b[2] < 60 or b[2] > 62.5: continue
                flat = b - a < .3; X = abs(q[:, 0]).mean()
                if (flat[1] and abs(b[1]) < .3) or (flat[0] and (abs(X - X1) < .4 or abs(X - X2) < .4)): dead[p.index] = True; sheets += 1
                if flat[2] and b[2] > 61.: roof.append(p.index)
        if not dead.any(): continue
        t = o.copy(); t.data = me.copy(); t.data.materials.append(D.materials["Palace stone 2 | plascrete"])
        for i in roof: t.data.polygons[i].material_index = len(t.data.materials) - 1
        t.name = "Trimmed | " + o.name; o.users_collection[0].objects.link(t); bm = bmesh.new(); bm.from_mesh(t.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(dead)[0]], context="FACES"); bm.to_mesh(t.data); bm.free(); old.append(o); new.append(t)
        print("FULL trimmed", o.name.strip(), "| pieces", int(kill.sum()), "| wall sheets", sheets, "| roofs", len(roof))
    return old, new
