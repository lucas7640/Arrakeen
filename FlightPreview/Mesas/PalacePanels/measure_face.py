# Gap between the plane of the old strips and the pyramid behind it, by height and position. Reads only. Plane: rear y = -112.7 - (z - 110), sides x = 279.8 - (z - 110)
import bpy
from math import pi, sqrt
from mathutils import Matrix, Vector
D = bpy.data; sc = next(s for s in D.scenes if s.name.startswith("Palace rear")); bpy.context.window.scene = sc
for o in sc.objects:
    if "Imperial silk" in o.name: o.hide_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
FR = Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4); R = FR.to_3x3(); IN = FR.inverted(); r = 1 / sqrt(2)
def gap(p, n):
    """distance from the plane down to the building, negative = building sticks out"""
    a = Vector(p) + Vector(n) * 12; ok, q, _, _, o, _ = sc.ray_cast(dg, FR @ a, (R @ -Vector(n)).normalized(), distance=60 / 1.5)
    return (12 - (IN @ q - a).length, o.name.strip()[:22]) if ok else (None, "")
Z = list(range(104, 270, 6)) + [257, 259, 261, 263]
print("GAPR rear, x =", list(range(84, 136, 3)))
for z in sorted(Z): print("GAPR", z, " ".join("  -- " if g[0] is None else f"{-g[0]:5.1f}" for g in (gap((x, -112.7 - (z - 110), z), (0, r, r)) for x in range(84, 136, 3))))
print("GAPS side, y+347.5 =", list(range(-60, 61, 6)))
for z in sorted(Z): print("GAPS", z, " ".join("  -- " if g[0] is None else f"{-g[0]:5.1f}" for g in (gap((279.8 - (z - 110), -347.5 + d, z), (r, 0, r)) for d in range(-60, 61, 6))))
print("GAPF front, x =", list(range(36, 121, 6)))
for z in sorted(Z): print("GAPF", z, " ".join("  -- " if g[0] is None else f"{-g[0]:5.1f}" for g in (gap((x, -582.3 + (z - 110), z), (0, -r, r)) for x in range(36, 121, 6))))
