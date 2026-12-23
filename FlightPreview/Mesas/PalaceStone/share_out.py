# Shares brick, plasteel and plascrete out over the palace, the landing decks and Alia's tower. Works on the open file in memory; shapes are not touched, only which material a face uses.
# A rule: (object name starts with, old material contains, walls get, flat tops get). None = leave as it is. First match wins.
import bpy, numpy as np
D = bpy.data
RULES = [
    ("Keep \u2022 four sloped faces", "Warm limestone", "plasteel", "plascrete"), ("The high keep", "Warm limestone", "brick", "plascrete"),
    ("Audience Keep |", "Pearl grey", "plasteel", "plascrete"), ("Audience Keep |", "Burnt umber", "plascrete", "plascrete"),
    ("Audience wings |", "Pearl grey", "plasteel", "plascrete"), ("Audience wings |", "Warm limestone", "brick", "plascrete"), ("Audience wings |", "Burnt umber", "plascrete", "plascrete"),
    ("Royal \u2022 flight balcony", "Warm limestone", "brick", "plascrete"), ("Keep \u2022 lanterns", "Pearl grey", "brick", "plascrete"), ("Cistern \u2022", "Warm limestone", "plasteel", "plascrete"),
    ("Lower deck | piers", "sandstone", "plascrete", "plascrete"), ("Lower deck | piers", "gray stone", "plascrete", "plascrete"), ("Lower deck | edge", "gray stone", "plasteel", "plasteel"), ("Lower deck | corner towers", "gray stone", "plasteel", "plasteel"),
    ("Upper deck | beam", "gray stone", "plascrete", "plascrete"), ("Upper deck | edge", "gray stone", "plasteel", "plasteel"), ("Upper deck | gallery columns", "gray stone", "plascrete", "plascrete"),
    ("Alia 2.0 | Twin towers", "Pearl stone", "plasteel", "plascrete"), ("Alia 2.0 | Great balcony", "Pearl stone", "plasteel", "plascrete"), ("Alia 2.0 | Great balcony", "Warm limestone", "plascrete", "plascrete"), ("Alia 2.0 | Shade canopy", "Pearl stone", "plasteel", "plasteel"),
    ("Alia 2.0 | Shrine storey", "Pearl stone", "brick", "plascrete"), ("Alia 2.0 | Temple storey", "Pearl stone", "brick", "plascrete"), ("Alia 2.0 | Cleft", "Warm limestone", "brick", "plascrete")]
def share(M, rules=RULES, objects=None):
    rep = []
    for o in objects or list(D.objects):
        if o.type != "MESH" or o.hide_render or not len(o.data.polygons): continue
        todo = [(i, r) for i, sl in enumerate(o.material_slots) if sl.material for r in [next((r for r in rules if o.name.startswith(r[0]) and r[1] in sl.material.name), None)] if r]
        if not todo: continue
        me = o.data = o.data.copy(); n = len(me.polygons); mi = np.empty(n, "i"); me.polygons.foreach_get("material_index", mi); N = np.empty(n * 3, "f"); me.polygons.foreach_get("normal", N); R = np.linalg.inv(np.array(o.matrix_world.to_3x3())).T; N = N.reshape(-1, 3) @ R.T; nz = N[:, 2] / (np.linalg.norm(N, axis=1) + 1e-9); new = mi.copy(); slot = {}
        for i, (_, _, wall, top) in todo:
            for kind, k in ((wall, nz <= .8), (top, nz > .8)):
                if not kind: continue
                if kind not in slot: me.materials.append(M[kind]); slot[kind] = len(me.materials) - 1
                f = (mi == i) & k; new[f] = slot[kind]; rep.append((o.name.strip(), kind, int(f.sum())))
        me.polygons.foreach_set("material_index", new); me.update()
    return rep
