# Makes a small still copy of the palace rear and its surroundings out of the city file.
# The city file is only read. Result: Palace_rear_base.blend (city units, 1 unit = 1.5 m, evening light, frame 6601).
import bpy, sys
import numpy as np
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
D = bpy.data; sc = bpy.context.scene; sc.frame_set(6601)
dg = bpy.context.evaluated_depsgraph_get()
C = Vector((-116, 6105, 16)); R = 330.
craft = ("01 |", "04 |", "278 |", "L1 |", "L2 |", "Ornithopter 2.3", "23 |", "166 |", "168 |", "164 | Binnacle", "311 |", "163 |")
people = ("167 |", "170 |")
new = {n: D.collections.new(n) for n in ("Palace rear", "City around", "Craft in the film", "People in the film", "Evening light")}
skip = 0; pts = 0
for o in list(sc.objects):
    if o.hide_render: continue
    col = o.users_collection[0].name if o.users_collection else ""
    if o.type == "LIGHT":
        if o.data.type == "SUN":
            q = D.objects.new("Evening | " + o.name, o.data); q.matrix_world = o.matrix_world.copy(); new["Evening light"].objects.link(q)
        continue
    if o.type not in ("MESH", "CURVE", "FONT"): continue
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    dx = max(lo[0] - C.x, 0, C.x - hi[0]); dy = max(lo[1] - C.y, 0, C.y - hi[1]); d = (dx * dx + dy * dy) ** .5
    if d > R: continue
    where = "Craft in the film" if col.startswith(craft) else "People in the film" if col.startswith(people) else "Palace rear" if d < 60 and max(hi[0] - lo[0], hi[1] - lo[1]) < 6000 and not col.startswith(("38", "44", "Under")) else "City around"
    if where in ("Craft in the film", "People in the film") and d > 70: continue
    if o.type != "MESH" or o.modifiers or (o.data.shape_keys is not None):
        me = D.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        if not len(me.vertices): continue
    else: me = o.data
    q = D.objects.new(o.name + " ", me); q.matrix_world = o.matrix_world.copy(); new[where].objects.link(q); pts += len(me.vertices)
    q["from"] = col
    for i, s in enumerate(o.material_slots):
        if s.link == "OBJECT" and i < len(q.material_slots): q.material_slots[i].link = "OBJECT"; q.material_slots[i].material = s.material
for n, c in new.items(): print("BASE", n, len(c.objects), sum(len(o.data.vertices) for o in c.objects if o.type == "MESH"))
S = D.scenes.new("Palace rear at sunset"); S.world = sc.world
for c in new.values(): S.collection.children.link(c)
S.unit_settings.scale_length = 1.5
S.view_settings.view_transform = sc.view_settings.view_transform; S.view_settings.look = sc.view_settings.look; S.view_settings.exposure = sc.view_settings.exposure
D.libraries.write(OUT, {S}, compress=True)
print("BASE saved")
