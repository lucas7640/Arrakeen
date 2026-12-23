# blender -b Palace_rear_base.blend --python build.py -- OUT.blend lower,upper [gray]
import bpy, sys, os, importlib
import numpy as np
from math import pi
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A = sys.argv[sys.argv.index("--") + 1:]; OUT, parts = A[0], A[1].split(","); D = bpy.data
sc = next(s for s in D.scenes if s.name.startswith("Palace rear")); bpy.context.window.scene = sc
FRAME = Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4)
import strip, mats
root = D.objects.new("Palace landing decks | frame", None); root.matrix_world = FRAME; top = D.collections.new("Palace landing decks 2.0"); sc.collection.children.link(top); top.objects.link(root)
for p in parts:
    if not p: continue
    n = strip.old(p); print("BUILD old parts taken out of", p, n)
    c = D.collections.new({"lower": "Royal deck", "upper": "Irulan's deck"}[p] + " 2.0"); top.children.link(c); mod = importlib.import_module(p); img = None
    if "gray" not in A: import marks; img = marks.paint(p)
    area = {"lower": (-92., -7., 184., 104.), "upper": (-94., -223., 188., 84.)}[p]; M = mats.make({"lower": 22.91, "upper": 197.}[p], img, area, {"lower": "", "upper": " upper"}[p]); mod.build(c, root, M); print("BUILD", p, len(c.objects), "objects", sum(len(o.data.vertices) for o in c.objects if o.type == "MESH"), "points")
bpy.context.view_layer.update(); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False); print("BUILD saved")
