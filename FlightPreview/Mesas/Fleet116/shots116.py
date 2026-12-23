# Fleet 1.16 still renderer. Renders named views of the currently opened .blend.
# Usage: blender -b FILE --python shots116.py -- OUTDIR VIEW1,VIEW2,... [samples]
# Never saves the .blend.
import bpy, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//Fleet116/out"
WANT = argv[1].split(",") if len(argv) > 1 else None
SAMPLES = int(argv[2]) if len(argv) > 2 else 64

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
try:
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = (d.type == 'OPTIX')
    sc.cycles.device = 'GPU'
except Exception as e:
    print("GPU setup failed", e)
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.use_motion_blur = False

# Views: name -> (camera location, look-at target, lens mm, optional frame)
VIEWS = {
    "guild_row":    ((3460, 2950, 230), (3460, 2040, 45), 30),
    "guild_close":  ((4260, 2600, 140), (3930, 2040, 45), 35),
    "ovoid":        ((4150, -150, 320), (3461, 1229, 330), 30),
    "road_aerial":  ((-1915, 4810, 45), (-1960, 4873, 0), 30),
    "road_street":  ((-5, 5992, 2.2), (-5, 6040, 1.2), 28),
    "people_lane":  ((987, 5107, 1.7), (980, 5114, 0.8), 40),
    "people_court": ((760, 5380, 14), (760, 5470, 4), 35),
    "trailers":     None, "service": None,  # filled by build files via custom props
}
# Extra views stored in the file (custom prop 'fleet116_views' on scene) override/add
extra = sc.get("fleet116_views")
if extra:
    for k, v in extra.items():
        VIEWS[k] = (tuple(v[0]), tuple(v[1]), float(v[2]))

cam_data = bpy.data.cameras.new("Fleet116 still cam")
cam = bpy.data.objects.new("Fleet116 still cam", cam_data)
sc.collection.objects.link(cam)
cam_data.clip_start = 0.05; cam_data.clip_end = 60000
for m in sc.timeline_markers:   # camera markers would override our still camera (in memory only)
    m.camera = None
sc.camera = cam
os.makedirs(bpy.path.abspath(OUT), exist_ok=True)
for name, v in VIEWS.items():
    if v is None or (WANT and name not in WANT):
        continue
    loc, tgt, lens = v
    cam.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam_data.lens = lens
    sc.render.filepath = os.path.join(bpy.path.abspath(OUT), name + ".png")
    print("RENDER", name, sc.render.filepath, flush=True)
    bpy.ops.render.render(write_still=True)
print("DONE")
