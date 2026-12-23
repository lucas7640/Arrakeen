# Parks two landed ornithopters on the deck, puts Hayt on the path and Paul at its end, and measures if all of it fits.
# blender -b DECKS.blend --python stage.py -- OUT.blend [hayt x]      The ship and people are read from their own files, which stay as they are.
import bpy, sys, os
import numpy as np
from math import pi
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; HX = float(A[1]) if len(A) > 1 else 7.0; D = bpy.data
M_ = r"C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas"
sc = next(s for s in D.scenes if s.name.startswith("Palace rear")); bpy.context.window.scene = sc
FRAME = Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4); INV = FRAME.inverted()
for c in D.collections:
    if c.name.startswith(("Craft in the film", "People in the film")): c.hide_render = c.hide_viewport = True
show = D.collections.new("On show"); sc.collection.children.link(show)
def bring(path, name):
    with D.libraries.load(path) as (a, b): b.collections = [name]
    return b.collections[0]
def put(col, name, x, y, z, turn):
    e = D.objects.new(name, None); e.instance_type = "COLLECTION"; e.instance_collection = col; e.matrix_world = FRAME @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(1.5, 4); show.objects.link(e); return e
ship = bring(M_ + r"\Fleet116\Ornithopter23_Landed\Ornithopter_v23_landed.blend", "Ornithopter 2.3 landed")
for o in ship.all_objects:
    if "Door" in o.name and "open" in o.keys(): o.matrix_basis = Matrix(np.array(o["open"]).reshape(4, 4).tolist())
ZP = 23.357
ships = [put(ship, "Paul's ornithopter, landed", -24., 51., ZP + .72, -pi / 2), put(ship, "Hayt's ornithopter, landed", 24., 51., ZP + .72, -pi / 2)]
hayt = bring(M_ + r"\Cast162\Hayt_162_white02.blend", "Hayt"); paul = bring(M_ + r"\Cast162\Paul_162_v03.blend", "Paul")
# ---- the ground: every solid part of the new decks, in metres of the palace frame
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
deck = [o for o in D.collections["Royal deck 2.0"].objects if o.type == "MESH"]; tree = {}
for o in deck:
    me = o.data; co = np.empty(len(me.vertices) * 3, "f"); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); W = np.array(INV @ o.matrix_world); co = co @ W[:3, :3].T + W[:3, 3]; tree[o.name] = BVHTree.FromPolygons(co.tolist(), [tuple(p.vertices) for p in me.polygons]) if o.name.split("| ")[1][:4] != "upper" else None
def down(x, y, z=24.6):
    best = None
    for n, t in tree.items():
        h = t.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)), 3.)
        if h[0] and (best is None or h[0].z > best[0]): best = (h[0].z, n)
    return best
def near(p, r=12.):
    b = (r, "")
    for n, t in tree.items():
        if any(k in n for k in ("paving", "landing", "drain", "path", "sand", "steel", "lamps", "beam", "pier")): continue
        h = t.find_nearest(Vector(p), b[0])
        if h[0] and h[3] < b[0]: b = (h[3], n)
    return b
# ---- ship: feet, stairs, wings
S = [(o, np.array(INV @ ships[0].matrix_world @ o.matrix_world)) for o in ship.all_objects if o.type == "MESH" and not o.hide_render]
def pts(o, W): co = np.empty(len(o.data.vertices) * 3, "f"); o.data.vertices.foreach_get("co", co); return co.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
for o, W in S:
    if "sole" in o.name or "Step ladder" in o.name:
        P = pts(o, W); low = P[P[:, 2] < P[:, 2].min() + .004]; g = [down(float(a), float(b)) for a, b, _ in low[:: max(1, len(low) // 8)]]; gap = [round(float(P[:, 2].min()) - v[0], 3) for v in g if v]; print("FIT", o.name[25:], "lowest", round(float(P[:, 2].min()), 3), "gap to stone m: min", min(gap), "max", max(gap), "at", P.mean(0).round(2))
for i, s in enumerate(ships):
    best = (99, "")
    for o, _ in S:
        if "wing" in o.name.lower() or "Tail" in o.name or "Body" in o.name or "nose" in o.name.lower():
            W = np.array(INV @ s.matrix_world @ o.matrix_world); P = pts(o, W); P = P[P[:, 2] > 25.]
            for p in P[:: max(1, len(P) // 60)]:
                d = near([float(v) for v in p], 60.)
                if d[0] < best[0]: best = (d[0], d[1], o.name[25:], p.round(1))
    print("FIT", s.name, "closest stone to wings, tail and body:", best)
# ---- Hayt's walk: height under both feet, slope between steps, free room both sides
line = []
for x in np.arange(22.6, -8.7, -.35):
    a, b = down(x, 67.8 - .16), down(x, 67.8 + .16); line.append((x, a[0], b[0]))
L = np.array(line); print("WALK from", L[0, 0], "to", round(L[-1, 0], 2), "height", L[:, 1:].min().round(3), "to", L[:, 1:].max().round(3), "biggest step", np.abs(np.diff(L[:, 1:], axis=0)).max().round(4), "left against right", np.abs(L[:, 1] - L[:, 2]).max().round(4))
room = []
for x in np.arange(22.6, -8.7, -1.5):
    for sy in (-1, 1):
        d = 9.
        for h in (.35, 1., 1.6):
            for n, t in tree.items():
                q = t.ray_cast(Vector((x, 67.8, ZP + h)), Vector((0, sy, 0)), d)
                if q[0]: d = min(d, q[3])
        room.append(d)
print("WALK free room to the sides, least", round(min(room), 2), "m (9 = as far as measured)")
sh = [round(float(np.abs(pts(o, np.array(INV @ ships[1].matrix_world @ o.matrix_world))[:, 1] - 67.8).min()), 2) for o, _ in S]; print("WALK nearest part of Hayt's own ship to the middle of the path:", min(sh), "m")
z = max(down(HX, 67.64)[0], down(HX, 67.96)[0]); put(hayt, "Hayt on the path", HX, 67.8, z, -pi / 2); z2 = down(-24.6, 67.8)[0]; put(paul, "Paul at the end of the path", -24.6, 67.8, z2, pi / 2); print("WALK Hayt stands at", HX, round(z, 3), "Paul at -24.6", round(z2, 3))
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False); print("STAGE saved")
