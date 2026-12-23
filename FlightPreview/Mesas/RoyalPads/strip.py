# Takes the old deck parts out of a COPY of the scene in memory: whole objects are hidden, mixed objects lose only the loose parts that the new deck replaces.
import bpy
import numpy as np
from math import pi
from mathutils import Matrix
D = bpy.data
F = np.array((Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4)).inverted())
def island(me):
    n = len(me.vertices); ids = np.arange(n); e = np.empty(len(me.edges) * 2, "i"); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
    while True:
        m = np.minimum(ids[e[:, 0]], ids[e[:, 1]]); new = ids.copy(); np.minimum.at(new, e[:, 0], m); np.minimum.at(new, e[:, 1], m); new = new[new]
        if (new == ids).all(): return ids
        ids = new
def cut(o, test):
    me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); M = F @ np.array(o.matrix_world); P = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; ids = island(me); kill = np.zeros(n, bool); k = 0
    for r in np.unique(ids):
        m = ids == r; lo, hi = P[m].min(0), P[m].max(0)
        if test(lo, hi): kill |= m; k += 1
    if not k: return 0
    if kill.all(): o.hide_render = True; return k
    import bmesh
    o.data = me.copy(); b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[int(i)] for i in np.where(kill)[0]], context="VERTS"); b.to_mesh(o.data); b.free(); return k
def src(o): return str(o.get("from", "")) or (o.users_collection[0].name if o.users_collection else "")
def old(which):
    k = 0
    for o in list(D.objects):
        if o.type != "MESH" or o.hide_render: continue
        s = src(o)
        if which == "lower":
            if s.startswith("305 |") or o.name.startswith("167 | Terrace"): o.hide_render = True; k += 1
            elif s.startswith("331 |"):
                # deck, fins, old columns, canopy, old doors and windows, tower strips. The wings' pilasters and the tower tops stay
                k += cut(o, lambda lo, hi: (lo[0] > -92 and hi[0] < 92 and hi[1] > 13 and lo[1] > -7.5 and hi[2] < 25.5) or (lo[0] > -56 and hi[0] < 56 and lo[1] > -3.5 and lo[2] > 22 and hi[2] < 61.3) or (min(abs(lo[0]), abs(hi[0])) > 52 and max(abs(lo[0]), abs(hi[0])) < 86.5 and hi[1] > 12.5 and hi[2] < 94.2) or (lo[0] > -92 and hi[0] < 92 and hi[2] < 21 and lo[1] > -7.5 and hi[1] > 50))
        else:
            if s.startswith(("342 |", "343 |", "344 |")): o.hide_render = True; k += 1
            elif s.startswith("354 |") and o.name.startswith("High court"): o.hide_render = True; k += 1
    return k
