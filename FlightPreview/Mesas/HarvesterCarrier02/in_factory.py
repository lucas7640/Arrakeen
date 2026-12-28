# Puts harvester and carrier v02 into the spice factory v01 clay at their city positions. Checks clearance, takes stills. Saves nothing.
# blender -b --factory-startup SPICE_FACTORY.blend --python-exit-code 1 --python in_factory.py -- V02.blend OUTDIR WIDTH check | view[,view]
import bpy, sys, os, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
SRC, OUT, W, VIEWS = (lambda a: (a[0], os.path.abspath(a[1]), int(a[2]), a[3].split(",")))(sys.argv[sys.argv.index("--") + 1:]); os.makedirs(OUT, exist_ok=True)
s = bpy.context.scene; D = bpy.data; U = 1.5
w = lambda p: Vector(((p[0] + 7.5) / U, (p[1] + 8124.72) / U, p[2] / U))
old = [o for o in s.objects if o.name.startswith(('Sand barge', 'Harvester carrier v01', 'Collector', 'Tern'))]
for o in old: o.hide_render = True                                 # the shapes these two replace
site = [o for o in s.objects if o.type == 'MESH' and o not in old]
flight = s.camera
with D.libraries.load(SRC, link=False) as (a, b): b.collections = [n for n in a.collections if n.startswith(("Spice harvester v", "Harvester carrier v"))]
for c in b.collections: s.collection.children.link(c)
hr, cr = (next(o for c in b.collections for o in c.objects if o.name.startswith(k) and o.name.endswith("| Root")) for k in ("Spice harvester v", "Harvester carrier v"))
turn = (0, 0, math.radians(-90))
hr2 = hr.copy(); s.collection.objects.link(hr2); second = []
for o in hr.children: k = o.copy(); k.parent = hr2; s.collection.objects.link(k); second.append(k)
def place(cx, cy, hz):                                             # hz = height of the hanging harvester's ground line
    hr.location = w((cx, cy, hz)); cr.location = w((cx, cy, hz + 64)); hr2.location = w((4849, -14437, 32.2))
    for r in (hr, cr, hr2): r.rotation_euler = turn
    bpy.context.view_layer.update()
def verts(obs):
    out = []
    for o in obs:
        n = len(o.data.vertices); a = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", a); m = np.array(o.matrix_world); out.append(a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    return np.concatenate(out)
veh = [o for o in hr.children] + [o for o in cr.children_recursive if o.type == 'MESH']
z = np.load(os.path.join(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--python") + 1])), "..", "SpiceFactory01", "movers.npz"))
best = (1e9, 0, "")
last = None
CHECK = VIEWS == ['check']
POSN = {}
for f in range(640, 801, 20) if CHECK else ():
    k = (z["F"] == f) & np.char.startswith(z["N"], "Harvester carrier v01 | Spine"); q = z["B"][k][0]     # the old spine's box gives the city's own position
    cx, cy, cz = (q[0, 0] + q[1, 0]) / 2, q[1, 1] - 60.0, q[0, 2] - 1.0
    place(cx, cy, cz - 64); last = POSN[f] = (cx, cy, cz - 64)
    a, b_ = verts(veh), verts(second)
    for g in range(max(640, f - 9), min(800, f + 10) + 1, 1):
        s.frame_set(g); p = np.array(flight.matrix_world.translation)
        for n, v in (("carrier with harvester", a), ("waiting harvester", b_)):
            d = float(np.sqrt(((v - p) ** 2).sum(1).min())) * U
            if d < best[0]: best = (d, g, n)
    pass
if CHECK: print(f"CLOSEST to the ship camera, frames 640-800: {best[0]:.1f} m at frame {best[1]}, {best[2]}")
s.frame_set(735); place(4680, -14350, 33.3)
def tree(o):
    m = o.data; me = [o.matrix_world @ v.co for v in m.vertices]; a = np.array(me); return BVHTree.FromPolygons(me, [tuple(p.vertices) for p in m.polygons]), a.min(0), a.max(0)
cache = {}
for f in (640, 660, 680, 700, 740, 780) if CHECK else ():          # the whole delivery, against everything that stays in the factory
    place(*POSN[f]); hits = {}; near = 0
    vt = [(o.name,) + tree(o) for o in (veh + second if f == 640 else veh) if len(o.data.polygons)]
    lo, hi = np.min([v[2] for v in vt], 0), np.max([v[3] for v in vt], 0)
    for o in site:
        if not len(o.data.polygons) or o.dimensions.z > 1500: continue
        c = np.array([o.matrix_world @ Vector(q) for q in o.bound_box])
        if (c.min(0) > hi).any() or (c.max(0) < lo).any(): continue
        if o.name not in cache: cache[o.name] = tree(o)
        t, a, b_ = cache[o.name]; near += 1
        for n, q, l, h in vt:
            if not ((a > h).any() or (b_ < l).any()) and q.overlap(t): hits[(n, o.name)] = len(q.overlap(t))
    print("TOUCHES at frame", f, "against", near, "nearby objects:", hits, flush=True)
if CHECK: raise SystemExit(0)
# ---------------------------------------------------------------- stills
cp = bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type = 'OPTIX'; cp.refresh_devices()
for d in cp.devices: d.use = d.type == 'OPTIX'
s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.use_denoising = True; s.cycles.samples = 48; s.cycles.max_bounces = 4; s.cycles.volume_bounces = 0
s.render.use_motion_blur = False; s.render.use_compositing = False; s.render.use_stamp = False; s.render.image_settings.file_format = 'PNG'
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, W * 9 // 16, 100
COLOR = 'color' in VIEWS; VIEWS = [q for q in VIEWS if q != 'color']      # color = the city's own sun, sky and materials
m = D.materials.new('clay view'); q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.42, .40, .37, 1); q.inputs['Roughness'].default_value = .8; s.view_layers[0].material_override = None if COLOR else m
wd = D.worlds.new('clay sky'); wd.node_tree.nodes['Background'].inputs[0].default_value = (.62, .70, .82, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .55; s.world = s.world if COLOR else wd
for o in s.objects if not COLOR else ():
    if o.type == 'LIGHT' or (o.type == 'MESH' and o.dimensions.z > 1500): o.hide_render = True
l = D.lights.new('clay sun', 'SUN'); l.energy = 0 if COLOR else 3.2; l.angle = .02; l.color = (1, .95, .88); o = D.objects.new('clay sun', l); s.collection.objects.link(o); o.rotation_euler = Vector((.62, -.55, -.52)).to_track_quat('-Z', 'Y').to_euler()
if not COLOR: s.view_settings.exposure = 0
c = D.cameras.new('view'); c.clip_end = 60000; v = D.objects.new('view', c); s.collection.objects.link(v)
CAM = {"yard": ((4470, -14520, 150), (4745, -14385, 66), 34), "low": ((4560, -14560, 62), (4720, -14385, 72), 26)}
for n in VIEWS:
    if n[0] == 'f' and n[1:].isdigit(): s.frame_set(int(n[1:])); s.camera = flight
    elif n in ('cabinS', 'cabinP'):                               # close to the carrier's cockpit, starboard or port
        mw = next(o for o in veh if o.name.endswith('| Pilot cabin')).matrix_world; k = -1 if n == 'cabinS' else 1; a_, b2 = mw @ (Vector((66, 24 * k, 18)) / 1.5), mw @ (Vector((32, 0, 14.5)) / 1.5)
        v.location = a_; v.rotation_euler = (b2 - a_).to_track_quat('-Z', 'Y').to_euler(); c.lens = 48; s.camera = v
    else: p, q, L = CAM[n]; v.location = w(p); v.rotation_euler = (w(q) - w(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = L; s.camera = v
    s.render.filepath = os.path.join(OUT, n + ".png"); bpy.ops.render.render(write_still=True); print("STILL", n)
