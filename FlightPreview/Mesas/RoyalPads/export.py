# Writes the new decks alone into their own file, ready to be appended to a city file. blender -b WORK.blend --python export.py -- OUT.blend
import bpy, sys, os
OUT = sys.argv[-1]; D = bpy.data
if os.path.exists(OUT): raise SystemExit("Refusing to overwrite " + OUT)
sc = next(s for s in D.scenes if s.name.startswith("Palace rear")); bpy.context.window.scene = sc; keep = {o.name for o in D.collections["Palace landing decks 2.0"].all_objects}
for o in list(D.objects):
    if o.name not in keep: D.objects.remove(o)
for c in list(D.collections):
    if c.name not in ("Palace landing decks 2.0", "Royal deck 2.0", "Irulan's deck 2.0"): D.collections.remove(c)
for s in list(D.scenes):
    if s != sc: D.scenes.remove(s)
sc.name = "Palace landing decks"; sc["how to use"] = "Append the collection 'Palace landing decks 2.0'. The empty 'Palace landing decks | frame' already carries place, turn and scale. Then hide the old parts: see strip.py beside this file."
D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); f = D.objects["Palace landing decks | frame"]; print("EXPORT", len(D.objects), "objects", len(D.materials), "materials", len(D.images), "images", round(os.path.getsize(OUT) / 1e6), "MB", f.matrix_world.translation[:], [m.name for m in D.materials if not m.name.startswith("Pads")])
