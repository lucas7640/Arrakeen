# Fast test wall: three materials side by side with a corner, low warm sun.  blender -b --factory-startup --python swatch.py -- OUTDIR module samples WxH dist,dist [brick,plasteel,plascrete]
import bpy, sys, os, time, importlib
from math import pi, radians
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); A = sys.argv[sys.argv.index("--") + 1:]; mod = importlib.import_module(A[1]); D = bpy.data; sc = bpy.context.scene
for o in list(D.objects): D.objects.remove(o)
M = mod.make(mod.anchor(Matrix.Scale(1 / 1.5, 4), sc.collection)); K = A[5].split(",") if len(A) > 5 else ["brick", "plasteel", "plascrete"]
def box(lo, hi, m, name):
    v = [(x / 1.5, y / 1.5, z / 1.5) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)]; me = D.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = D.objects.new(name, me); sc.collection.objects.link(o); return o
g = D.materials.new("ground"); g.use_nodes = True; g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.42, .28, .17, 1); g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .95; box((-900, -900, -2), (900, 900, 0), g, "ground")
for i, k in enumerate(K): box((i * 60 - 14, 0, 0), (i * 60 + 2, 20, 40), M[k], k)
w = D.worlds.new("w"); w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.36, .33, .46, 1); b.inputs[1].default_value = .55; sc.world = w
l = D.lights.new("sun", "SUN"); l.energy = 4.2; l.angle = .012; l.color = (1., .62, .36); o = D.objects.new("sun", l); o.rotation_euler = Vector((-.80, .62, -.36)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = int(A[2]); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; wh = A[3].split("x"); sc.render.resolution_x, sc.render.resolution_y = int(wh[0]), int(wh[1]); sc.render.resolution_percentage = 100
c = D.objects.new("c", D.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 30; c.data.sensor_width = 36; c.data.clip_end = 5000
for i, k in enumerate(K):
    for d in A[4].split(","):
        q = float(d); t = Vector((i * 60 - .16 * q, 0, max(1.9, .36 * q))) / 1.5; e = Vector((i * 60 + .50 * q, -.86 * q, max(1.7, .30 * q))) / 1.5; c.location = e; c.rotation_euler = (t - e).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(A[0], f"sw_{A[1]}_{k}_{d}.png"); x = time.time(); bpy.ops.render.render(write_still=True); print("SW", k, d, round(time.time() - x, 1), "s", flush=True)
