# Material sample card: every palace material on the same 4 x 4 m sample, same light, same camera.
# blender -b --factory-startup --python card.py -- OUTDIR CITYLIKE.blend ALIA.blend PIXELS SAMPLES day,evening [name,name]
import bpy, sys, os, importlib
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); A = sys.argv[sys.argv.index("--") + 1:]; st = importlib.import_module("stone4"); D = bpy.data; sc = bpy.context.scene
for o in list(D.objects): D.objects.remove(o)
# card name, material in the files, sample lies flat (floor) or stands (wall)
CARD = [("Palace brick", "Palace stone 2 | brick", 0), ("Palace plasteel", "Palace stone 2 | plasteel", 0), ("Palace plascrete", "Palace stone 2 | plascrete", 0), ("Court stone", "163 | Close court", 0),
 ("Deck sandstone", "Pads | pale sandstone", 0), ("Deck paving", "Pads | deck paving", 1), ("Landing stone", "Pads | landing stone", 1), ("Path sandstone", "Pads | path sandstone", 1), ("Gray stone", "Pads | weathered gray stone", 0), ("Green granite", "Pads | Atreides green granite", 0), ("Landing steel", "Pads | worn landing steel", 1), ("Deck bronze", "Pads | aged bronze", 0),
 ("House green", "Basin | House \u2022 Atreides green", 0), ("Racing green", "Palette | 03 Atreides racing green", 0), ("Emerald", "Palette | 04 Emerald", 0), ("House bronze", "Basin | House \u2022 Aged bronze", 0), ("Sand bronze", "Basin | Citadel \u2022 Sand bronze", 0), ("Graphite", "Basin | Citadel \u2022 Milled graphite", 0), ("Tungsten", "Basin | Citadel \u2022 Tungsten", 0), ("Pewter", "Basin | Citadel \u2022 Pewter", 0),
 ("Tower green", "Alia20 | Atreides green", 0), ("Tower bronze", "Alia20 | Aged bronze", 0), ("Maroon lacquer", "Alia20 | Maroon lacquer", 0), ("Tower limestone", "Alia20 | Warm limestone", 0)]
new = st.make(st.anchor(Matrix.Scale(1 / 1.5, 4), sc.collection))
for f, key in ((A[1], ("163", "Pads", "Basin", "Palette")), (A[2], ("Alia20",))):
    with D.libraries.load(f) as (a, b): b.materials = [n for n in a.materials if n in [c[1] for c in CARD] and n.startswith(key)]
def quad(P, m, n):
    me = D.meshes.new(n); me.from_pydata([[q / 1.5 for q in p] for p in P], [], [(0, 1, 2, 3)]); me.materials.append(m); o = D.objects.new(n, me); sc.collection.objects.link(o); return o
w = D.worlds.new("w"); w.use_nodes = True; bg = w.node_tree.nodes["Background"]; sc.world = w; l = D.lights.new("sun", "SUN"); l.angle = .02; sun = D.objects.new("sun", l); sc.collection.objects.link(sun); c = D.objects.new("c", D.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.type = "ORTHO"; c.data.ortho_scale = 4 / 1.5
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = int(A[4]); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.view_settings.view_transform = "AgX"; sc.render.resolution_x = sc.render.resolution_y = int(A[3]); sc.render.resolution_percentage = 100
only = A[6].split(",") if len(A) > 6 else None
for i, (name, src, flat) in enumerate(CARD):
    m = D.materials.get(src)
    if not m: print("MISSING", src); continue
    if only and name not in only: continue
    x = i * 60.
    if flat: o = quad([(x - 9, -9, 20), (x + 9, -9, 20), (x + 9, 9, 20), (x - 9, 9, 20)], m, name); t = Vector((x, 0, 20)); n = Vector((0, 0, 1)); up = Vector((0, 1, 0))
    else: o = quad([(x - 9, 0, 11), (x + 9, 0, 11), (x + 9, 0, 29), (x - 9, 0, 29)], m, name); t = Vector((x, 0, 20)); n = Vector((0, -1, 0)); up = Vector((0, 0, 1))
    right = up.cross(n); R = Matrix((right, up, n)).transposed().to_4x4(); c.matrix_world = Matrix.Translation((t + n * 7) / 1.5) @ R
    ob = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); d = -(right * -.62 + up * .60 + n * .50); sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    for light in A[5].split(","):
        if light == "day": l.color = (1, 1, 1); l.energy = 4.6; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .75
        else: l.color = (1., .62, .36); l.energy = 5.0; bg.inputs[0].default_value = (.36, .33, .46, 1); bg.inputs[1].default_value = .55
        sc.render.filepath = os.path.join(A[0], f"{i + 1:02d}_{name.lower().replace(' ', '_')}_{light}.png"); bpy.ops.render.render(write_still=True)
    print("CARD", name, flush=True)
