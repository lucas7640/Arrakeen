# Key T = walls plus pyramid ribs and tower blades (top.py); env TOP_SAVE=FILE.blend saves those alone.
# Pictures of the full wind blade walls.  blender -b STAGE.blend --python shoot_full.py -- OUTDIR old,B views samples WxH [SAVE.blend: new walls only]
import bpy, sys, os, time
from math import pi
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import panels, full, top
A = sys.argv[sys.argv.index("--") + 1:]; OUT, keys, views, S, wh = A[0], A[1].split(","), [v for v in A[2].split(",") if v], int(A[3]), [int(v) for v in A[4].split("x")]; D = bpy.data
if len(A) > 5 and os.path.exists(A[5]): raise SystemExit("Refusing to overwrite " + A[5])
sc = next(s for s in D.scenes if s.name.startswith("Palace rear")); bpy.context.window.scene = sc; FR = Matrix.Translation((-110.77, 6073.02, 0)) @ Matrix.Rotation(pi / 18, 4, "Z") @ Matrix.Scale(1 / 1.5, 4); bpy.context.view_layer.update()
root = D.objects.new("Palace walls | frame", None); sc.collection.objects.link(root); root.matrix_world = FR
M = panels.materials({k: D.materials["Palace stone 2 | " + k] for k in ("brick", "plasteel", "plascrete")}); old, new = full.strip_old(sc, FR); bpy.context.view_layer.update()
for o in old: o.hide_viewport = True
# is there room behind the wall? rays inwards from the wall planes, before the new parts stand there
dg = bpy.context.evaluated_depsgraph_get(); R3 = FR.to_3x3(); INV = FR.inverted(); hit = {}
def probe(p, d):
    ok, q, _, _, o, _ = sc.ray_cast(dg, FR @ Vector(p), (R3 @ Vector(d)).normalized(), distance=9.8 / 1.5)
    if ok: hit.setdefault(o.name.strip()[:50], []).append(tuple(round(v) for v in INV @ q))
for z in (15, 22, 30, 38, 46, 54, 60):
    for x in range(-478, 479, 4):
        if abs(x) > 85: probe((x, -.3, z), (0, -1, 0))
    for y in range(-1172, -16, 4):
        X = full.X1 if y > -607 else full.X2 if y < -631 else None
        if X: probe((X - .3, y, z), (-1, 0, 0)); probe((-X + .3, y, z), (1, 0, 0))
for n, p in hit.items(): print("ROOM behind the wall:", n, len(p), "rays, in the bays (more than 8.5 m from a buttress):", sum(1 for q in p if min(abs(q[0] - b) for b in full.REAR_BUTT) > 8.5))
if not hit: print("ROOM nothing stands within 9.8 m behind the wall")
C = full.build(sc, root, M); old2, new2 = top.strip_top(sc, FR, M); rt = D.objects.new("Palace top | frame", None); sc.collection.objects.link(rt); rt.matrix_world = FR; T = top.build(sc, rt, M)
V = dict(wide=((262, 150, 74), (158, -10, 48), 34), corner=((640, 130, 95), (470, -70, 40), 32), side=((640, -190, 60), (489, -330, 38), 30), sideclose=((530, -110, 12), (491, -158, 36), 27), left=((-640, 150, 95), (-460, -60, 40), 32), joint=((590, -540, 70), (484, -650, 38), 32), front=((640, -1330, 120), (400, -1130, 40), 32), all=((760, 620, 330), (150, -250, 60), 32), close=((172, 40, 13), (139, -4, 35), 27), pyr=((420, 160, 210), (130, -270, 185), 36), pyrclose=((190, -60, 150), (120, -215, 178), 32), tower=((262, 15, 128), (209, -64, 124), 38), pyrside=((520, -200, 190), (180, -345, 185), 34), ribtop=((165, -150, 300), (108, -258, 252), 36), ribfoot=((160, -45, 140), (110, -125, 122), 36), ribmid=((150, -120, 215), (108, -205, 200), 32), vent=((205, 20, 175), (108, -150, 150), 36), ventfront=((118, 15, 236), (107, -146, 144), 38), upper=((60, 60, 330), (15, -230, 232), 36), hawk=((420, 50, 190), (175, -215, 168), 36), crest=((264, -128, 255), (189.4, -203.2, 148.9), 34), hawkfront=((470, -830, 260), (120, -430, 165), 36), ventclose=((140, -70, 146), (109, -133, 130), 32), mid=((0, 260, 90), (0, 0, 60), 30))
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.render.use_motion_blur = False
sc.render.resolution_x, sc.render.resolution_y = wh; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "PNG"; co = D.objects.new("look", D.cameras.new("look")); sc.collection.objects.link(co); sc.camera = co; co.data.sensor_width = 36; co.data.clip_start = .05; co.data.clip_end = 60000; os.makedirs(OUT, exist_ok=True)
if len(A) > 5:
    X = D.scenes.new("Palace walls"); X.collection.objects.link(root); X.collection.objects.link(D.objects["Palace stone | anchor"]); X.collection.children.link(C); D.libraries.write(A[5], {X}, compress=True); print("SHOOT saved", A[5], round(os.path.getsize(A[5]) / 1e6, 1), "MB"); D.scenes.remove(X)
if os.environ.get("TOP_SAVE"):
    f = os.environ["TOP_SAVE"]
    if os.path.exists(f): raise SystemExit("Refusing to overwrite " + f)
    X = D.scenes.new("Palace top"); X.collection.objects.link(rt); X.collection.objects.link(D.objects["Palace stone | anchor"]); X.collection.children.link(T); D.libraries.write(f, {X}, compress=True); print("SHOOT saved", f, round(os.path.getsize(f) / 1e6, 1), "MB"); D.scenes.remove(X)
for k in keys:
    for o in old: o.hide_viewport = False; o.hide_render = k != "old"
    for o in new: o.hide_render = k == "old"
    C.hide_render = k == "old"; T.hide_render = k != "T"
    for o in new2: o.hide_render = k != "T"
    for o in old2:
        if k == "T": o.hide_render = True
        elif o not in new: o.hide_render = False
    for v in views:
        e, t, l = V[v]; e, t = FR @ Vector(e), FR @ Vector(t); co.location = e; co.rotation_euler = (t - e).to_track_quat("-Z", "Y").to_euler(); co.data.lens = l; sc.render.filepath = os.path.join(OUT, f"{v}_{k}.png"); a = time.time(); bpy.ops.render.render(write_still=True); print("SHOOT", k, v, round(time.time() - a, 1), "s", flush=True)
