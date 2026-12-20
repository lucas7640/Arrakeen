import bpy
from itertools import pairwise
from math import cos, sin, radians, isfinite
from pathlib import Path
from random import Random

ORIGINAL = Path(r"C:\ArrakisProject\Arrakis.blend")
COPY = Path(r"C:\ArrakisProject\Preview\Arrakis_Wall_Test.blend")
SCENE_NAME = ""                    # Set after checking the test copy.
PREFIX = "ARRAKIS_WALL_PREVIEW_v1"
ORIGIN = (0.0, 0.0, 0.0)            # Saddle center at the receiving ground.
HEADING = 0.0                       # +X across wall; +Y toward desert.
SCALE = 1.0                         # World units per layout unit.
GAP_HALF = 43.0                     # Keep this much space on each side.
CLEARANCE = 4.0                     # World units; include full craft + margin.
PATH = []                           # (frame, world_x, world_y, world_z)

if not bpy.data.is_saved or bpy.context.mode != "OBJECT":
    raise RuntimeError("Open the saved test copy in Object Mode.")
p = Path(bpy.data.filepath)
if p.resolve(strict=True) != COPY.resolve(strict=True) or p.samefile(ORIGINAL):
    raise RuntimeError("Not the exact separate test copy.")
scene = bpy.context.scene
if not SCENE_NAME or scene.name != SCENE_NAME or scene.library is not None:
    raise RuntimeError("Set SCENE_NAME to the verified local test scene.")
if (len(ORIGIN) != 3 or not all(isfinite(v) for v in
        (*ORIGIN, HEADING, SCALE, GAP_HALF, CLEARANCE))
        or min(SCALE, GAP_HALF, CLEARANCE) <= 0):
    raise ValueError("Invalid layout or clearance values.")
if any(d.name.startswith("ARRAKIS_WALL_PREVIEW_") for g in
       (bpy.data.collections, bpy.data.objects, bpy.data.meshes) for d in g):
    raise RuntimeError("A wall preview already exists. Use a clean copy.")
if (len(PATH) < 2
        or any(len(p) != 4 or not all(isfinite(v) for v in p) for p in PATH)
        or PATH[0][0] > scene.frame_start or PATH[-1][0] < scene.frame_end
        or any(not 0 < b[0]-a[0] <= 1 for a, b in pairwise(PATH))):
    raise ValueError("Supply world-space camera samples across the shot, "
                     "at least every frame; use subframes near the wall.")

c, s = cos(radians(HEADING)), sin(radians(HEADING))

def world(x, y, z):
    return (ORIGIN[0]+SCALE*(c*x-s*y), ORIGIN[1]+SCALE*(s*x+c*y),
            ORIGIN[2]+SCALE*z)

def local(x, y, z):
    x, y, z = ((q-o)/SCALE for q, o in zip((x,y,z), ORIGIN))
    return (c*x+s*y, -s*x+c*y, z)

def hits_box(a, b, lo, hi):
    """Does a straight segment intersect the expanded local bounding box?"""
    enter, leave = 0.0, 1.0
    for x, y, low, high in zip(a, b, lo, hi):
        d = y-x
        if abs(d) < 1e-9:
            if not low <= x <= high:
                return False
            continue
        t0, t1 = sorted(((low-x)/d, (high-x)/d))
        enter, leave = max(enter, t0), min(leave, t1)
        if enter > leave:
            return False
    return True

# CCW octagon, broad faces and clipped corners. Rings move only in XY/Z.
OUTLINE = [(-.72,-1),(.72,-1),(1,-.65),(1,.65),(.72,1),
           (-.72,1),(-1,.65),(-1,-.65)]
CLIFF_LAYERS = [(0,1,.95),(.22,.96,.94),(.25,1,1.04),
                (.47,.87,.84),(.51,.89,.95),(.76,.80,.73),(1,.64,.67)]
ROCK_LAYERS = [(0,1,1),(.38,.88,.92),(1,.37,.42)]

def rock(x, y, rx, ry, height, layers, seed, base=-2):
    rng = Random(seed)
    scallop = [rng.uniform(.94, 1.02) for _ in OUTLINE]
    top = [rng.uniform(-.06, .06)*height for _ in OUTLINE]
    verts, faces = [], []
    n = len(OUTLINE)
    for j, (level, sx, sy) in enumerate(layers):
        for k, (u, v) in enumerate(OUTLINE):
            verts.append((x+rx*sx*u*scallop[k], y+ry*sy*v*scallop[k],
                          base+height*level+(top[k] if j==len(layers)-1 else 0)))
    for j in range(len(layers)-1):
        for i in range(n):
            a, b = j*n+i, j*n+(i+1)%n
            faces.extend(((a,b,b+n),(a,b+n,a+n)))
    k = (len(layers)-1)*n
    for i in range(1,n-1):
        faces.extend(((0,i+1,i),(k,k+i,k+i+1)))
    return verts, faces

parts = []   # Each entry: label, zone, verts, faces
for side, sign in (("L",-1),("R",1)):
    for i,(w,y,depth,h) in enumerate(((31,-7,25,25),(35,-12,31,47),
                                      (41,-9,34,57),(48,-18,39,48))):
        x = sign*(GAP_HALF + 25 + i*64)
        # Wider sections nest behind neighbors; face depth varies visibly.
        parts.append((f"Cliff_{side}{i}","Cliffs",
                      *rock(x,y,w if i else 20,depth,h,CLIFF_LAYERS,i+17*sign)))
    rng = Random(93+sign)
    for i in range(12):
        x = sign*rng.uniform(GAP_HALF+12, GAP_HALF+205)
        y = rng.uniform(24,48)
        rx, ry, h = rng.uniform(2,6), rng.uniform(1.5,4), rng.uniform(2,5)
        parts.append((f"Talus_{side}{i:02}","Talus",
                      *rock(x,y,rx,ry,h,ROCK_LAYERS,i+41*sign,base=-.45)))

# Test the full layout before creating any Blender data.
path = [(p[0], local(*p[1:])) for p in PATH]
pad = CLEARANCE/SCALE
for tag, zone, verts, faces in parts:
    axes = list(zip(*verts))
    xlo, xhi = min(axes[0]), max(axes[0])
    if xlo < GAP_HALF and xhi > -GAP_HALF:
        raise ValueError(f"{tag} enters the reserved saddle.")
    lo = [min(a)-pad for a in axes]
    hi = [max(a)+pad for a in axes]
    for (f0,a),(f1,b) in pairwise(path):
        if hits_box(a,b,lo,hi):
            raise ValueError(f"{tag}: possible clearance conflict at {f0}-{f1}. "
                             "Move the rock, not the camera.")

created = []
def track(api, data):
    created.append((api,data))
    return data

try:
    root = track(bpy.data.collections,bpy.data.collections.new(PREFIX))
    zones = {}
    for label in ("Cliffs","Talus"):
        zones[label] = track(bpy.data.collections,
                            bpy.data.collections.new(f"{PREFIX}_{label}"))
        root.children.link(zones[label])
    for tag,zone,verts,faces in parts:
        name = f"{PREFIX}_{tag}"
        mesh = track(bpy.data.meshes,bpy.data.meshes.new(name))
        mesh.from_pydata([world(*v) for v in verts],[],faces)
        if mesh.validate():
            raise RuntimeError(f"Unexpected mesh repair: {tag}")
        mesh.update()
        obj = track(bpy.data.objects,bpy.data.objects.new(name,mesh))
        zones[zone].objects.link(obj)
    scene.collection.children.link(root)
except BaseException:
    for api, data in reversed(created):
        try:
            api.remove(data, do_unlink=True)
        except Exception:
            print("Cleanup incomplete; reopen the test copy without saving.")
    raise
print("Shield Wall preview created in memory. No file saved.")
