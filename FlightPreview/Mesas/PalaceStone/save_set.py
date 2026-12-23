# Saves the drop-in file: three materials, their anchor and the sharing script.  blender -b --factory-startup --python save_set.py -- OUT.blend
import bpy, sys, os
from math import pi
from mathutils import Matrix
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import importlib; stone3 = importlib.import_module(os.environ.get("STONE", "stone3"))
OUT = sys.argv[sys.argv.index("--") + 1]
if os.path.exists(OUT): raise SystemExit("Refusing to overwrite " + OUT)
D = bpy.data
for o in list(D.objects): D.objects.remove(o)
c = D.collections.new("Palace stone set"); bpy.context.scene.collection.children.link(c)
M = stone3.make(stone3.anchor(Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4), c))
for k, m in M.items(): m.use_fake_user = True; m.asset_mark(); print("SET", m.name, len(m.node_tree.nodes), "nodes")
x = D.texts.new("share_out.py"); x.write(open(os.path.join(H, "share_out.py"), encoding="utf-8-sig").read()); x.use_fake_user = True
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("SET saved", OUT)
