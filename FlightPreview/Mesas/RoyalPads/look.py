# Stills of the palace decks.  blender -b FILE --python look.py -- OUTDIR views samples WxH light tag [hide=a,b] [show=a,b]
# Views are written in the palace's own frame: metres, x along the rear wall, y away from the palace, z up.
import bpy, sys, os
from math import *
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]
OUT, names, S, wh, light, tag = A[0], A[1].split(","), int(A[2]), [int(v) for v in A[3].split("x")], A[4], A[5]
opt = dict(a.split("=", 1) for a in A[6:])
D = bpy.data
sc = next((s for s in D.scenes if s.name.startswith("Palace rear")), bpy.context.scene)
bpy.context.window.scene = sc
FRAME = Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4)
V = dict(  # eye, target, lens on 36 mm
    air=((150, 210, 95), (-5, 38, 22), 32),
    paul=((-24.6, 67.8, 23.355 + 1.62), (10, 67.8, 23.355 + 1.30), 24),
    hayt=((23.2, 67.8, 23.355 + 1.62), (-24, 60, 23.355 + 3), 24),
    stand=((-3, 84, 23.355 + 1.7), (6, 20, 23.355 + 12), 22),
    upper=((70, 5, 228), (-5, -120, 200), 30),
    upstand=((-35, -86, 197.1 + 1.7), (30, -128, 197 + 7), 22),
    under=((95, 120, 6), (0, 60, 18), 30),
    plan=((0, 45, 260), (0, 45.01, 0), 60),
    uplan=((0, -115, 460), (0, -114.99, 0), 60),
)
if os.environ.get("LOOK_VIEWS"): exec(os.environ["LOOK_VIEWS"])
sc.render.engine = "CYCLES"; sc.cycles.device = "GPU"
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.transparent_max_bounces = 12
sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
sc.render.resolution_x, sc.render.resolution_y = wh; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "PNG"
for key, state in (("hide", True), ("show", False)):
    for n in filter(None, opt.get(key, "").split(",")):
        for c in D.collections:
            if c.name.startswith(n): c.hide_render = state
        for o in D.objects:
            if o.name.startswith(n): o.hide_render = state
if light == "gray":
    m = D.materials.new("plain gray"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.42, .41, .40, 1); b.inputs["Roughness"].default_value = .8
    sc.view_layers[0].material_override = m
    w = D.worlds.new("gray sky"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .62, .72, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75; sc.world = w
    for o in sc.objects:
        if o.type == "LIGHT" or (o.type == "MESH" and o.dimensions.z > 700): o.hide_render = True; print("LOOK hidden for gray", o.name) if o.type == "MESH" else None
    l = D.lights.new("gray sun", "SUN"); l.energy = 3.4; l.angle = .02; q = D.objects.new("gray sun", l); q.rotation_euler = (radians(50), 0, radians(180 - 35 + 10)); sc.collection.objects.link(q)
    sc.view_settings.exposure = 0
cam = D.cameras.new("look"); co = D.objects.new("look", cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_width = 36; cam.clip_start = .05; cam.clip_end = 60000
os.makedirs(OUT, exist_ok=True)
import time
for n in names:
    e, t, lens = V[n]; e = FRAME @ Vector(e); t = FRAME @ Vector(t); cam.lens = lens
    co.location = e; co.rotation_euler = (t - e).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, f"{tag}_{n}" + ("_gray" if light == "gray" else "") + ".png"); k = time.time(); bpy.ops.render.render(write_still=True)
    print("LOOK", tag, n, round(time.time() - k, 1), "s")
