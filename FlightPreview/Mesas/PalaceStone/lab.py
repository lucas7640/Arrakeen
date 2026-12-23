# Test scene: palace, decks and Alia's tower with the three materials.  blender -b DECKS_AND_PALACE.blend --python lab.py -- OUTDIR views samples WxH old|new [SAVE.blend]
import bpy, sys, os, time
from math import pi
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import importlib, share_out; stone3 = importlib.import_module(os.environ.get("STONE", "stone3"))
A = sys.argv[sys.argv.index("--") + 1:]; OUT, names, S, wh, state = A[0], A[1].split(","), int(A[2]), [int(v) for v in A[3].split("x")], A[4]; D = bpy.data
sc = next(s for s in D.scenes if s.name.startswith("Palace rear")); bpy.context.window.scene = sc; FR = Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4)
with D.libraries.load(os.path.join(H, "..", "Fleet116", "AliaPalace", "AliaPalace_v20.blend")) as (a, b): b.objects = [n for n in a.objects if n.startswith("Alia 2.0")]
for o in b.objects: sc.collection.objects.link(o)
for c in D.collections:
    if c.name.startswith(("Craft", "People", "On show")): c.hide_render = True
bpy.context.view_layer.update()
if state == "new":
    M = stone3.make(stone3.anchor(FR, sc.collection))
    for r in share_out.share(M): print("SHR", *r)
V = dict(air=((150, 330, 150), (0, -120, 70), 26), rear=((95, 175, 62), (-8, -40, 72), 26), wall=((185, 62, 9), (128, -20, 34), 26), close=((139, 14, 7), (118, -14, 13), 30), slope=((60, -40, 215), (-60, -190, 188), 26), tower=((600, -120, 190), (1136, -815, 318), 27), far=((900, 1500, 520), (60, -350, 60), 32), foot=((1050, -585, 95), (1165, -770, 128), 26), meet=((112, 30, 58), (88, -22, 66), 30), pyr=((-104, -128, 172), (-84, -196, 180), 28), shaft=((1056, -640, 200), (1110, -760, 214), 28), near=((1096, -640, 86), (1118, -700, 100), 28))
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
sc.render.resolution_x, sc.render.resolution_y = wh; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "PNG"
co = D.objects.new("look", D.cameras.new("look")); sc.collection.objects.link(co); sc.camera = co; co.data.sensor_width = 36; co.data.clip_start = .05; co.data.clip_end = 60000; os.makedirs(OUT, exist_ok=True)
HIT = dict(cpillar=((185, 62, 9), (164, 2, 11.3), 6., .5), cbrick=((139, 14, 7), (111, -14, 12), 5.5, .55), cplascrete=((139, 14, 7), (125, -18, 5), 5.5, -.6), cplasteel=((-104, -128, 172), (-84, -196, 178), 6., .6), cshaft=((1056, -640, 200), (1118, -760, 206), 7., .5), mplasteel=((-104, -128, 172), (-84, -196, 178), 26., .5), mbrick=((1050, -585, 95), (1140, -770, 118), 22., .5))
dg = bpy.context.evaluated_depsgraph_get()
for n in names:
    if n not in HIT: continue
    e, t, d, sl = HIT[n]; e, t = FR @ Vector(e), FR @ Vector(t); ok, p, N, _, ob, _ = sc.ray_cast(dg, e, (t - e).normalized())
    if N.dot(t - e) > 0: N = -N
    side = N.cross(Vector((0, 0, 1))).normalized(); c = p + (N + side * sl).normalized() * d / 1.5; print("HIT", n, ob.name, N[:], flush=True); INV = FR.inverted(); V[n] = (tuple(INV @ c), tuple(INV @ p), 30)
for n in names:
    e, t, l = V[n]; e, t = FR @ Vector(e), FR @ Vector(t); co.location = e; co.rotation_euler = (t - e).to_track_quat("-Z", "Y").to_euler(); co.data.lens = l; sc.render.filepath = os.path.join(OUT, f"{state}_{n}.png"); k = time.time(); bpy.ops.render.render(write_still=True); print("LAB", state, n, round(time.time() - k, 1), "s", flush=True)
