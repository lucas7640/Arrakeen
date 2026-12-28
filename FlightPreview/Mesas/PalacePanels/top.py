# Pyramid ribs and roof tower blades that match the wind blade walls. Own collection and own frame, so the walls work without it. Metres of the palace frame.
import bpy, bmesh, sys, os
import numpy as np
from math import pi, sqrt
from mathutils import Euler, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from panels import Stone, slab, curve
from falcon import crest
import mats
D = bpy.data; R2 = sqrt(2); LEN = 152 * R2 - .1                        # the old strips climb from z 110 to 262 at 45 degrees
BANDS = [(z - 110) * R2 for z in (137.65, 179.65, 221.65, 257.65)]    # horizontal bands of the pyramid cross the ribs here
REAR = [(q * 108.4, -112.7, 0.) for q in (1, -1)]                       # rear face: closed ventilation windows. They stop at z 183, above that the corner of the pyramid slants away
RUNS = [(3, [(q * 71, -582.3, pi) for q in (1, -1)] + [(q * 279.8, y, -q * pi / 2) for q in (1, -1) for y in (-373.5, -321.5)])]
TOWERS = [("large", 209.65, -63.5, 17.7, 5.4, 106., 132.2), ("middle", 399.05, -338., 13.65, 4.2, 103.2, 123.9), ("small", 348.7, -713., 11.6, 3.55, 149.4, 164.4), ("stair", 69., -1., 11.15, 3.4, 101.1, 115.8)]    # name, x, y, reach of the old strips, spacing, bottom, top

WALL = dict(large=(15.6, 93.), middle=(12.05, 93.), small=(10.25, 146.), stair=(9.75, 93.))       # half width of a tower under its collar, foot of its wall; the walls lean in by 5 cm per metre
UPPER = [-68., -34., 0., 34., 68.]                                     # row of ventilation windows above the gallery, between the two top bands
HAWKS = [(a * 216.85, -347.5 + b * 171.85, 110., -a * (pi / 4 if b > 0 else 3 * pi / 4)) for a in (1, -1) for b in (1, -1)]   # the four empty corner faces
def red():
    n = "Panel | red lacquered stone"; return D.materials.get(n) or mats.stone(n, (.045, .0005, .003), (.165, .001, .008), (.270, .004, .015), 14., layers=0., wet=.8, polish=.5, vary=.6, sandy=.08)
def flat(name, base, mid, light):
    return D.materials.get(name) or mats.stone(name, base, mid, light, 14., layers=0., wet=.5, polish=.35, vary=.35, sandy=.05)
def falcon(col, root, y0=-3.2, red=-.88):
    """our own falcon as a flat image on the four corner faces: thin red plates, no relief. The stone lies at -1.45, the band it covers reaches -0.93"""
    V, F = [], []
    for P in crest():
        n, o = len(P), len(V); V += [(x, red, z) for x, z in P] + [(x, y0, z) for x, z in P]; G = [list(range(o, o + n))] + [[o + i, o + i + n, o + (i + 1) % n + n, o + (i + 1) % n] for i in range(n)]; F += G
    me = D.meshes.new("Palace top | flat falcon"); me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.y * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.materials.append(flat("Panel | falcon red", (.12, .006, .006), (.25, .015, .013), (.34, .026, .021)))
    a = me.attributes.new("tone", "FLOAT", "FACE"); a.data.foreach_set("value", [.5] * len(me.polygons))
    for i, (x, y, z, r) in enumerate(HAWKS):
        o = D.objects.new("Palace top | flat falcon" + (f" {i + 1}" if i else ""), me); col.objects.link(o); o.parent = root; o.location = (x, y, z); o.rotation_euler = Euler((pi / 4, 0, r))
    return len(me.vertices), 4 * len(me.polygons)
def vent_up(s, M, hw=10.5, n=3, L=44.):
    """shorter ventilation window for the top step of the pyramid, same parts as the ones below"""
    window(s, M, hw - 2., 3., L - 3)
    for q in (1, -1): s.box((q * (hw - 1.1) - 1.1, -2.6, .5), (q * (hw - 1.1) + 1.1, 2.8, L - 2), M["plasteel"], c=.28, chip=0)
    slab(s, [(-2.6, -1.), (3.1, -1.), (3.6, 1.), (3.1, 3.8), (1., 5.4), (-2.6, 5.4)], -hw - .6, hw + .6, M["plascrete"], c=.26); slab(s, [(-2.6, L - 6), (3., L - 6), (3.7, L - 4.6), (3.7, L - 1.4), (1.5, L + .8), (-2.6, L + .8)], -hw - .6, hw + .6, M["plascrete"], c=.26)
    s.box((-hw + 1.3, -2., L * .52 - .7), (hw - 1.3, 1.9, L * .52 + .7), M["plascrete"], c=.16, chip=0); p = 2 * (hw - 2.2) / n
    for i in range(n): x = (i - (n - 1) / 2) * p; slab(s, [(-1.5, 3.4), (2.3, 3.4)] + curve([(3.5, 5.2), (4.3, 8.4), (4.1, 18.), (3.5, 29.), (2.7, L - 4)], 6) + [(-1.5, L - 4)], x - .75, x + .75, M["plasteel"], c=.34)
def tower2(s, M, f1, foot, z0, z1):
    """one side of a tower: brick corner piers carry a corbel table under the collar, a tall leaded window stands between them"""
    k = f1 / 15.6; f = lambda z: f1 + .05 * (z1 - z); w = .625 * f1; P = 1.25 * k; zc = z1 - 1.7 * k
    for q in (1, -1): x = q * (w - P); slab(s, [(f(foot) - 1.2, foot), (f(foot) + 1.9 * k, foot), (f(foot) + 1.9 * k, foot + 5 * k), (f(foot) + 1.35 * k, foot + 6 * k), (f(zc) + 1.15 * k, zc), (f(zc) - 1.2, zc)], x - P, x + P, M["brick"], c=.22 * k)
    s.box((-w - .1, f1 - 1.2, zc), (w + .1, f1 + 1.45 * k, z1 + .05), M["plascrete"], c=.18 * k, chip=0); g = w - 2 * P
    for x in np.linspace(-g + .9 * k, g - .9 * k, 5): slab(s, [(f(zc) - 1., zc - 3.2 * k), (f(zc) + .3 * k, zc - 3.2 * k), (f(zc) + .75 * k, zc - 1.3 * k), (f(zc) + 1.25 * k, zc - .9 * k), (f(zc) + 1.25 * k, zc + .1), (f(zc) - 1., zc + .1)], x - .6 * k, x + .6 * k, M["plascrete"], c=.12 * k)
    a, b, h = z0 - .5 * k, zc - 5. * k, 3. * k; y = f(a)
    s.box((-h, y - 2., a), (h, y + .02, b), M["bronze"], c=.03, chip=0); s.ashlar((0, y + .22, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (-h, h), (a, b), glass(), course=(2.1 * k, 1.5 * k), lens=(1.1 * k, 1.7 * k), depth=.3, gap=.16, c=.03, chip=0, jit=.01)
    for q in (1, -1): s.box((q * (h + .6 * k) - .65 * k, y - 2.2, a), (q * (h + .6 * k) + .65 * k, y + 1.05 * k, b), M["plasteel"], c=.18 * k, chip=0)
    s.box((-.32 * k, y - 1., a), (.32 * k, y + .7 * k, b), M["plasteel"], c=.1 * k, chip=0)
    for z in (a + (b - a) * .36, a + (b - a) * .7): s.box((-h, y - 1., z - .28 * k), (h, y + .6 * k, z + .28 * k), M["plasteel"], c=.09 * k, chip=0)
    slab(s, [(y - 2.4, b - .1), (y + 1.5 * k, b - .1), (y + 1.9 * k, b + .7 * k), (y + 1.9 * k, b + 1.3 * k), (y - 2.4, b + 1.9 * k)], -h - 1.8 * k, h + 1.8 * k, M["plascrete"], c=.15 * k)
    slab(s, [(y - 1.5, a - 2.4 * k), (y + .5 * k, a - 2.4 * k), (y + 1.7 * k, a - 1. * k), (y + 1.7 * k, a + .1), (y - 1.5, a + .5 * k)], -h - 1.8 * k, h + 1.8 * k, M["plascrete"], c=.15 * k)
def glass():
    """green stained glass, every pane a little different, faint light from inside"""
    n = "Panel | green stained glass"; m = D.materials.get(n)
    if m: return m
    m = D.materials.new(n); m.use_nodes = True; T = m.node_tree; b = next(k for k in T.nodes if k.type == "BSDF_PRINCIPLED"); a = T.nodes.new("ShaderNodeAttribute"); a.attribute_name = "tone"; r = T.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].color = (.003, .030, .018, 1); e[1].color = (.018, .150, .076, 1); k = e.new(.55); k.color = (.006, .075, .042, 1); T.links.new(a.outputs["Fac"], r.inputs[0]); T.links.new(r.outputs[0], b.inputs["Base Color"]); T.links.new(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .35; b.inputs["Roughness"].default_value = .16
    return m
def window(s, M, hw, z0, z1):
    """leaded panes in front of a bronze sheet"""
    s.box((-hw, -2.4, z0), (hw, -.25, z1), M["bronze"], c=.05, chip=0)
    s.ashlar((0, .1, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (-hw, hw), (z0, z1), glass(), course=(3.4, 2.2), lens=(1.7, 2.9), depth=.5, gap=.26, c=.04, chip=0, jit=.02)
def vent(s, M, n=3, hw=12.):
    """closed ventilation window on the slope: stone frame, stained glass, wind blades seated in sill and lintel and carried by cross beams"""
    top = 103.; window(s, M, hw - 2., 4., top - 3)
    for q in (1, -1): s.box((q * (hw - 1.2) - 1.2, -2.6, 1.), (q * (hw - 1.2) + 1.2, 3., top - 2), M["plasteel"], c=.3, chip=0)
    slab(s, [(-2.6, -1.8), (3.4, -1.8), (3.9, 1.), (3.4, 4.8), (1.2, 6.8), (-2.6, 6.8)], -hw - .7, hw + .7, M["plascrete"], c=.28)
    slab(s, [(-2.6, top - 7.5), (3.2, top - 7.5), (4., top - 5.8), (4., top - 1.6), (1.6, top + 1), (-2.6, top + 1)], -hw - .7, hw + .7, M["plascrete"], c=.28)
    for b in (BANDS[0], (BANDS[0] + BANDS[1]) / 2): s.box((-hw + 1.4, -2., b - .8), (hw - 1.4, 2.1, b + .8), M["plascrete"], c=.18, chip=0)
    p = 2 * (hw - 2.4) / n
    for i in range(n): x = (i - (n - 1) / 2) * p; slab(s, [(-1.5, 4.), (2.6, 4.)] + curve([(3.7, 6.2), (4.5, 10.), (4.4, 34.), (3.8, 68.), (2.9, top - 5)], 7) + [(-1.5, top - 5)], x - .8, x + .8, M["plasteel"], c=.36)

def run(s, M, n):
    """n stone ribs lying on the slope. x across, y away from the slope, z up along it"""
    hw = 7. * n - 1
    s.ashlar((0, .2, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (-hw + 1.7, hw - 1.7), (4., LEN), M["green"], course=(4.9,), lens=(5.2, 7.2), depth=2.6, gap=.03, c=.05, chip=.03, jit=.03)
    for q in (1, -1): s.box((q * (hw - .9) - .9, -2.4, 3.), (q * (hw - .9) + .9, 1.5, LEN), M["plasteel"], c=.25, chip=0)
    slab(s, [(-2.6, -1.5), (2.6, -1.5), (2.2, 3.6), (.3, 6.5), (-2.6, 6.5)], -hw - .5, hw + .5, M["plascrete"], c=.25)
    for b in BANDS: s.box((-hw + 1.6, -2., b - .9), (hw - 1.6, 1.0, b + .9), M["plascrete"], c=.18, chip=0)
    for i in range(n):
        x = 14. * (i - (n - 1) / 2); lo = 20. if n == 3 and i == 1 else 9.; L = LEN - lo
        slab(s, curve([(-1.5, lo + 9.), (3.2, lo + 3.), (6.6, lo)], 4) + curve([(8.2, lo + 2.6), (7.8, lo + .28 * L), (5.6, lo + .62 * L), (2.6, LEN)], 7) + [(-1.5, LEN)], x - 1.7, x + 1.7, M["plasteel"], c=.6)

def tower(s, M, r, gap, z0, z1):
    """three blades on one side of a tower, outwards is +y, the middle of the tower is the origin"""
    k = r / 17.7
    for i in (-1, 0, 1):
        lo = z0 - (2. if i else -2.6) * k; L = z1 - lo
        slab(s, curve([(r - 4. * k, lo + 4. * k), (r + .1 * k, lo + 1.1 * k), (r + 1.5 * k, lo)], 4) + curve([(r + 2.1 * k, lo + 1.3 * k), (r + 1.7 * k, lo + .33 * L), (r + .3 * k, lo + .7 * L), (.915 * r, z1)], 5) + [(r - 4. * k, z1)], i * gap - 1.1 * k, i * gap + 1.1 * k, M["plasteel"], c=.38 * k)

def build(sc, root, M, name="Palace top | ribs and tower blades"):
    col = D.collections.new(name); sc.collection.children.link(col); once = put = 0
    def part(label, fn, places, seed, tilt=0.):
        nonlocal once, put
        s = Stone(f"Palace top | {label}", col, seed); fn(s); o = s.done(root); once += len(o.data.vertices)
        for i, (x, y, z, r) in enumerate(places):
            q = o if i == 0 else o.copy()
            if i: col.objects.link(q)
            q.location = (x, y, z); q.rotation_euler = Euler((tilt, 0, r)); put += len(o.data.polygons)
    for n, P in RUNS: part(f"{n} ribs", lambda s: run(s, M, n), [(x, y, 110., r) for x, y, r in P], 40 + n, pi / 4)
    part("ventilation window", lambda s: vent(s, M), [(x, y, 110., r) for x, y, r in REAR], 45, pi / 4)
    for i, (nm, X, Y, r, gap, z0, z1) in enumerate(TOWERS): part(f"{nm} tower side", lambda s: tower2(s, M, *WALL[nm], z0, z1), [(q * X, Y, 0., a * pi / 2) for q in (1, -1) for a in range(4)], 50 + i)
    part("upper ventilation window", lambda s: vent_up(s, M), [(x, -112.7 - 115.2, 225.2, 0.) for x in UPPER], 46, pi / 4)
    a, b = falcon(col, root); once += a; put += b
    print("TOP", len(col.objects), "objects,", once, "points stored once,", put, "faces on screen"); return col

def strip_top(sc, FR, M):
    """returns the old visible objects and trimmed copies: silk strips and tower strips gone, thin green trim on pyramid and towers in stone. Hides nothing."""
    old, new = [], []; INV = FR.inverted(); C = [(q * t[1], t[2], t[3]) for t in TOWERS for q in (1, -1)]
    for o in list(sc.objects):
        if o.type != "MESH" or o.hide_render or o.hide_viewport or not len(o.data.vertices): continue
        nm = o.name.strip()
        if "Imperial silk | 0" in nm: old.append(o); print("TOP hide", nm); continue
        faces = "Keep \u2022 four sloped faces | Massing" in nm; lamp = "Keep \u2022 lanterns | Massing \u2022 Plinth" in nm; royal = "Royal \u2022 flight balcony | 03 Atreides racing green" in nm
        if not (faces or lamp or royal): continue
        me = o.data; n = len(me.vertices); co = np.empty(n * 3, "f"); me.vertices.foreach_get("co", co); Q = np.array(INV @ o.matrix_world); P = co.reshape(-1, 3) @ Q[:3, :3].T + Q[:3, 3]
        e = np.empty(len(me.edges) * 2, "i"); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); lab = np.arange(n)
        while len(e):
            m = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); nw = lab.copy(); np.minimum.at(nw, e[:, 0], m); np.minimum.at(nw, e[:, 1], m); nw = nw[nw]
            if (nw == lab).all(): break
            lab = nw
        names = [sl.material.name if sl.material else "" for sl in o.material_slots]; green = {i for i, k in enumerate(names) if k.endswith("House \u2022 Atreides green")}; own = {}
        for p in me.polygons: own.setdefault(int(lab[p.vertices[0]]), []).append(p.index)
        dead, paint = [], {"plascrete": [], "green": []}; fins = 0
        for k, F in own.items():
            if me.polygons[F[0]].material_index not in green: continue
            q = P[lab == k]; lo, hi = q.min(0), q.max(0); w = hi - lo; c = (lo + hi) / 2; near = min(max(abs(c[0] - x), abs(c[1] - y)) / r for x, y, r in C) < 1.05
            if faces:
                if w[0] > 240: paint["plascrete" if "Plinth" in nm else "green"] += F
            elif near and lo[2] > 90:
                if len(q) == 8 and w[2] > 14 and max(w[0], w[1]) < 5: dead += F; fins += 1
                elif len(q) == 16 and hi[2] - lo[2] > 1 and any(abs(c[0] - x) < 1 and abs(c[1] - y) < 1 and w[0] < 1.8 * r for x, y, r in C): paint["green"] += F
                else: paint["plascrete"] += F
            elif lamp: paint["plascrete"] += F
        if not dead and not any(paint.values()): continue
        t = o.copy(); t.data = me.copy(); t.name = "Trimmed top | " + nm; o.users_collection[0].objects.link(t); ps = t.data.polygons
        for k, F in paint.items():
            if not F: continue
            t.data.materials.append(M[k]); j = len(t.data.materials) - 1
            for i in F: ps[i].material_index = j
        if "tone" not in t.data.attributes: a = t.data.attributes.new("tone", "FLOAT", "FACE"); a.data.foreach_set("value", np.full(len(ps), .55, "f"))
        bm = bmesh.new(); bm.from_mesh(t.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in dead], context="FACES"); bm.to_mesh(t.data); bm.free(); old.append(o); new.append(t)
        print("TOP trimmed", nm, "| tower strips", fins, "| faces to plascrete", len(paint["plascrete"]), "| to green granite", len(paint["green"]))
    return old, new
