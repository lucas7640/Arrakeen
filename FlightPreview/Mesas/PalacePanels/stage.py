# Turns palace + decks into the light test stage: new stone set on, craft and people out. Run after RoyalPads\build.py.
# blender -b PALACE_WITH_DECKS.blend --python stage.py -- OUT.blend
import bpy, sys, os
from math import pi
from mathutils import Matrix
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "PalaceStone")); import share_out, stone4
OUT = sys.argv[sys.argv.index("--") + 1]; D = bpy.data
if os.path.exists(OUT): raise SystemExit("Refusing to overwrite " + OUT)
sc = next(s for s in D.scenes if s.name.startswith("Palace rear")); bpy.context.window.scene = sc
FR = Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4)
for c in list(D.collections):
    if c.name.startswith(("Craft", "People", "On show")):
        for o in list(c.objects): D.objects.remove(o)
M = stone4.make(stone4.anchor(FR, sc.collection))
for r in share_out.share(M): print("STAGE", *r)
for m in M.values(): m.use_fake_user = True
for s in list(D.scenes):
    if s != sc: D.scenes.remove(s)
D.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False); print("STAGE saved", round(os.path.getsize(OUT) / 1e6), "MB")
