# Swatches for the palace sample card: every material on the same 4 x 4 m piece of upright wall, same camera, same light.
# blender -b --factory-startup --python sample_card.py -- OUTDIR neutral|evening samples pixels all|key,key [SAVE.blend]
# (card.py is the older test by another thread: flat samples, wrong colors on the deck stones.) Reads the materials from the saved files, changes none of them. Writes only pictures and, if asked, a new blend file.
import bpy, sys, os
from math import pi, atan
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "RoyalPads")]; import kit
A = sys.argv[sys.argv.index("--") + 1:]; OUT, light, S, PX, pick = A[0], A[1], int(A[2]), int(A[3]), A[4]; D = bpy.data; sc = bpy.context.scene
ALIA = os.path.join(H, "..", "Fleet116", "AliaPalace", "AliaPalace_v20.blend"); SET, DECK, PAL = os.path.join(H, "Palace_stone_set_v02.blend"), os.path.join(H, "..", "RoyalPads", "Palace_landing_decks_v01.blend"), os.path.join(H, "..", "RoyalPads", "Palace_rear_base.blend")
# key: (file, material, how it is laid). whole = one flat face, the pattern is in the material. blocks and slabs = separate stones as on the decks. plates = metal plates. panel = flat face as on the palace, city units
CARD = dict(
    brick=(SET, "Palace stone 2 | brick", "whole"), plasteel=(SET, "Palace stone 2 | plasteel", "whole"), plascrete=(SET, "Palace stone 2 | plascrete", "whole"),
    sandstone=(DECK, "Pads | pale sandstone", "blocks"), gray=(DECK, "Pads | weathered gray stone", "blocks"), paving=(DECK, "Pads | deck paving", "slabs"), landing=(DECK, "Pads | landing stone", "slabs"), path=(DECK, "Pads | path sandstone", "slabs"), granite=(DECK, "Pads | Atreides green granite", "blocks"),
    bronze=(DECK, "Pads | aged bronze", "plates"), gold=(DECK, "Pads | dull gold", "plates"), steel=(DECK, "Pads | worn landing steel", "plates"),
    green=(PAL, "Basin | House \u2022 Atreides green", "panel"), housebronze=(PAL, "Basin | House \u2022 Aged bronze", "panel"), maroon=(PAL, "Basin | House \u2022 Maroon lacquer", "panel"),
    graphite=(PAL, "Basin | Citadel \u2022 Milled graphite", "panel"), tungsten=(PAL, "Basin | Citadel \u2022 Tungsten", "panel"), pewter=(PAL, "Basin | Citadel \u2022 Pewter", "panel"), court=(PAL, "163 | Close court", "panel"), silk=(PAL, "Palette | 03 Atreides racing green", "panel"),
    emerald=(PAL, "Palette | 04 Emerald", "panel"), sandbronze=(PAL, "Basin | Citadel \u2022 Sand bronze", "panel"), towerbronze=(ALIA, "Alia20 | Aged bronze", "panel"), limestone=(ALIA, "Alia20 | Warm limestone", "panel"), turquoise=(PAL, "Basin | Cistern \u2022 deep turquoise", "panel"))
SEED = dict(sandstone=31, landing=44)
for o in list(D.objects): D.objects.remove(o)
FR = Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4); root = D.objects.new("Swatches | frame", None); sc.collection.objects.link(root); root.matrix_world = FR
M = {}
for f in (SET, DECK, PAL, ALIA):
    want = {k: v[1] for k, v in CARD.items() if v[0] == f}
    with D.libraries.load(f) as (a, b):
        real = {n.strip(): n for n in a.materials}; miss = [n for n in want.values() if n not in real]
        if miss: raise SystemExit("Not in %s: %s" % (f, miss))
        keys = list(want); b.materials = [real[want[k]] for k in keys]
        if f == SET: b.objects = ["Palace stone | anchor"]
    M.update(zip(keys, b.materials))
    if f == SET: anchor = b.objects[0]
if not anchor.users_collection: sc.collection.objects.link(anchor)
bpy.context.view_layer.update(); print("CARD anchor off by", max(abs(anchor.matrix_world[i][j] - FR[i][j]) for i in range(3) for j in range(4)))
X, Z, R = 97., 49., 3.4; O = {}          # middle of the swatch in metres of the palace frame; near a joint of the plasteel and plascrete panels
for i, (k, (_, _, how)) in enumerate(CARD.items()):
    name = "Swatch | " + k
    if how in ("whole", "panel"):
        q = 1.5 if how == "panel" else 1.; me = D.meshes.new(name); me.from_pydata([(x / q, 0, z / q) for x, z in ((X + R, Z - R), (X - R, Z - R), (X - R, Z + R), (X + R, Z + R))], [], [(0, 1, 2, 3)]); me.materials.append(M[k]); o = D.objects.new(name, me); sc.collection.objects.link(o); o.parent = root; o.scale = (q,) * 3
    else:
        s = kit.Stone(name, sc.collection, SEED.get(k, 7 + i)); a = dict(blocks=dict(course=(1.15, .72, 1.3), lens=(1.6, 3.1)), slabs=dict(course=(1.4, 1.4), lens=(1.4, 2.4), chip=.04, c=.018), plates=dict(course=(2.27,), lens=(3.2, 3.6), chip=0, c=.02, jit=.002))[how]
        s.box((X - R, -.8, Z - R), (X + R, -.12, Z + R), D.materials.get("joint") or D.materials.new("joint")); s.ashlar((X, 0, Z), (1, 0, 0), (0, 0, 1), (0, 1, 0), (-R, R), (-R, R), M[k], **a); o = s.done(root)
    O[k] = o; o["material"] = CARD[k][1]
j = D.materials["joint"]; j.use_nodes = True; j.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.105, .072, .046, 1); j.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .95
def aim(o, d): o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (FR.to_quaternion() @ Vector(d).normalized()).to_track_quat("-Z", "Y")
NEUTRAL = light == "neutral"; w = D.worlds.new("card light"); w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (1, 1, 1, 1) if NEUTRAL else (.36, .33, .46, 1); b.inputs[1].default_value = .75 if NEUTRAL else .55; sc.world = w
l = D.lights.new("card sun", "SUN"); l.energy = 3.4 if NEUTRAL else 4.2; l.angle = .03; l.color = (1, 1, 1) if NEUTRAL else (1., .62, .36); so = D.objects.new("card sun", l); sc.collection.objects.link(so); aim(so, (-.80, -.75, -.62) if NEUTRAL else (-.86, -.62, -.30))
c = D.objects.new("card camera", D.cameras.new("card camera")); sc.collection.objects.link(c); sc.camera = c; c.location = FR @ Vector((X, 12., Z)); aim(c, (0, -1, 0)); c.data.sensor_width = 36; c.data.lens = 36 * 12 / 4.
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.resolution_x = sc.render.resolution_y = PX; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "PNG"; os.makedirs(OUT, exist_ok=True)
if len(A) > 5:
    if os.path.exists(A[5]): raise SystemExit("Refusing to overwrite " + A[5])
    for i, o in enumerate(O.values()): o.hide_render = i > 0
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=A[5], compress=True); print("CARD saved", A[5])
for k in (CARD if pick == "all" else pick.split(",")):
    for n, o in O.items(): o.hide_render = n != k
    sc.render.filepath = os.path.join(OUT, f"{light}_{k}.png"); bpy.ops.render.render(write_still=True); print("CARD", light, k, flush=True)
