import bpy
from math import cos, sin, tau, radians
from pathlib import Path

COPY_NAME = "Arrakis_Dune_Test.blend"
PREFIX = "ARRAKIS_DUNE_PREVIEW_v1"
ORIGIN = (0.0, 0.0, 0.0)  # Shelf edge at the existing ground height
HEADING_DEG = 0.0           # Rotation about Z; local +Y points downwind
SCALE = 1.0                 # Positive; scales layout and height together
EDGE_SINK = 0.12            # Tuck the dune borders beneath the ground plane

# center X, crest Y, width, windward run, lee run, height, horn sweep
NEAR = [
    (-92, 125, 125, 55, 22, 13, 34),
    ( 64, 245, 170, 72, 28, 17, 48),
    (-58, 380, 150, 64, 24, 12, 39),
]
FAR = [
    (-300, 1100, 420, 145, 55, 29, 92),
    ( 230, 1240, 510, 170, 65, 39, 120),
    ( -70, 1510, 610, 200, 75, 45, 135),
]
# center X, center Y, radii X and Y, height
ROCKS = [(-215, 660, 25, 16, 9), (180, 895, 41, 22, 12)]

if Path(bpy.data.filepath).name != COPY_NAME:
    raise RuntimeError(f"Open a separate manual Save As copy named {COPY_NAME}.")
if SCALE <= 0 or bpy.context.mode != "OBJECT":
    raise RuntimeError("Use Object Mode and a positive SCALE.")
if any(d.name.startswith(PREFIX) for group in (
    bpy.data.collections, bpy.data.objects, bpy.data.meshes
) for d in group):
    raise RuntimeError("Preview names already exist. Reopen a clean test copy.")

scene = bpy.context.scene
root = bpy.data.collections.new(PREFIX)
scene.collection.children.link(root)
near = bpy.data.collections.new(f"{PREFIX}_Near_Desert")
far = bpy.data.collections.new(f"{PREFIX}_Far_Desert")
root.children.link(near)
root.children.link(far)

angle = radians(HEADING_DEG)
c, s = cos(angle), sin(angle)

def place(x, y, z):
    return (ORIGIN[0] + SCALE * (c*x - s*y),
            ORIGIN[1] + SCALE * (s*x + c*y),
            ORIGIN[2] + SCALE * z)

def add_mesh(collection, tag, verts, faces, smooth=False):
    name = f"{PREFIX}_{tag}"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([place(*v) for v in verts], [], faces)
    mesh.update()
    if smooth:
        for face in mesh.polygons:
            face.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)

def dune(collection, tag, spec, n, m):
    x0, y0, width, wind, lee, height, sweep = spec
    stride = 2*m + 1
    verts, faces = [], []
    for i in range(n + 1):
        u = 2*i/n - 1
        crest_y = y0 + sweep*u*u
        crest_h = height * max(0, 1-u*u)**0.9
        taper = 1 - 0.38*abs(u)
        for j in range(stride):
            v = (j-m)/m
            run = wind if v < 0 else lee
            profile = (1+v)**1.55 if v < 0 else (1-v)**1.35
            verts.append((x0 + 0.5*width*u, crest_y + run*taper*v,
                          crest_h*profile - EDGE_SINK))
    for i in range(n):
        for j in range(stride - 1):
            k = i*stride + j
            faces.append((k, k+stride, k+stride+1, k+1))
    add_mesh(collection, tag, verts, faces, smooth=True)

def outcrop(tag, spec):
    x, y, rx, ry, h = spec
    widths = (1.0, 0.77, 0.95, 0.81, 1.07, 0.87)
    n = len(widths)
    verts = []
    for level in (0, 1):
        for i, wobble in enumerate(widths):
            a = tau*i/n
            r = wobble * (0.63 if level else 1.0)
            z = h*(0.82 + 0.17*cos(2*a)) if level else -EDGE_SINK
            verts.append((x + rx*r*cos(a) + level*rx*0.1,
                          y + ry*r*sin(a), z))
    faces = [tuple(reversed(range(n)))]
    for i in range(n):
        j = (i+1) % n
        faces.extend(((i, j, n+j), (i, n+j, n+i)))
        if 0 < i < n-1:
            faces.append((n, n+i, n+j))
    add_mesh(far, tag, verts, faces)

for i, spec in enumerate(NEAR, 1):
    dune(near, f"Near_Dune_{i:02}", spec, n=32, m=18)
for i, spec in enumerate(FAR, 1):
    dune(far, f"Far_Dune_{i:02}", spec, n=24, m=12)
for i, spec in enumerate(ROCKS, 1):
    outcrop(f"Far_Outcrop_{i:02}", spec)

print("Created preview geometry in memory only. No blend file saved.")
