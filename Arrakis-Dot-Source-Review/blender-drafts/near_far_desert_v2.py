import bpy
from math import cos, sin, tau, radians, isfinite
from itertools import combinations
from pathlib import Path

ORIGINAL = Path(r"C:\ArrakisProject\Arrakis.blend")
TEST_COPY = Path(r"C:\ArrakisProject\Preview\Arrakis_Dune_Test.blend")
EXPECTED_SCENE = ""          # Set to the scene name you checked in the copy.
GROUND_DATUM_CHECKED = False # Set True after checking ground under both zones.
FAMILY = "ARRAKIS_DUNE_PREVIEW_"
PREFIX = FAMILY + "v2"
ORIGIN = (0.0, 0.0, 0.0)  # Shelf edge at the existing ground height
HEADING_DEG = 0.0           # Rotation about Z; local +Y points downwind
SCALE = 1.0                 # Positive; scales layout and height together
EDGE_SINK = 0.12            # Tuck the dune borders beneath the ground plane

# center X, crest Y, width, windward run, lee run, height, horn sweep
NEAR = [
    (-92, 125, 125, 55, 22, 13, 34),
    ( 64, 245, 170, 72, 28, 17, 48),
    (-58, 395, 150, 64, 24, 12, 39),
]
FAR = [
    (-300, 1100, 420, 145, 55, 29, 92),
    ( 230, 1240, 510, 170, 65, 39, 120),
    ( -70, 1630, 610, 200, 75, 45, 135),
]
# center X, center Y, radii X and Y, height
ROCKS = [(-215, 660, 25, 16, 9), (180, 895, 41, 22, 12)]

def preflight():
    if bpy.app.version[:2] != (4, 5):
        raise RuntimeError("Draft targets Blender 4.5.x. Review before porting.")
    if not bpy.data.is_saved or bpy.context.mode != "OBJECT":
        raise RuntimeError("Open the saved test copy in Object Mode.")
    active_file = Path(bpy.data.filepath)
    if (active_file.resolve(strict=True) != TEST_COPY.resolve(strict=True)
            or active_file.samefile(ORIGINAL)):
        raise RuntimeError("Refusing to run outside the exact, separate test copy.")
    scene = bpy.context.scene
    if (not EXPECTED_SCENE or scene.name != EXPECTED_SCENE
            or scene.library is not None):
        raise RuntimeError("Set EXPECTED_SCENE to the verified local test scene.")
    if not GROUND_DATUM_CHECKED:
        raise RuntimeError("Check the receiving ground and set ORIGIN first.")
    if (len(ORIGIN) != 3
            or not all(isfinite(v) for v in (*ORIGIN, HEADING_DEG, SCALE, EDGE_SINK))
            or SCALE <= 0 or EDGE_SINK <= 0):
        raise ValueError("Use finite coordinates and positive scale and edge sink.")
    groups = (bpy.data.collections, bpy.data.objects, bpy.data.meshes)
    if any(item.name.startswith(FAMILY) for group in groups for item in group):
        raise RuntimeError("Existing v1/v2 preview or name conflict. No changes made.")

    # Conservative local-XY bounds; intentionally reject near misses too.
    bounds = []
    for zone, specs in (("Near", NEAR), ("Far", FAR)):
        for i, spec in enumerate(specs, 1):
            x, y, w, wind, lee, h, sweep = spec
            if (not all(isfinite(v) for v in spec)
                    or min(w, wind, lee, h) <= 0
                    or h <= EDGE_SINK or sweep < 0):
                raise ValueError(f"Invalid {zone} dune {i}.")
            bounds.append((f"{zone} dune {i}", x-w/2, x+w/2, y-wind, y+sweep+lee))
    for i, spec in enumerate(ROCKS, 1):
        x, y, rx, ry, h = spec
        if not all(isfinite(v) for v in spec) or min(rx, ry, h) <= 0:
            raise ValueError(f"Invalid outcrop {i}.")
        bounds.append((f"Outcrop {i}", x-1.1*rx, x+1.1*rx, y-1.1*ry, y+1.1*ry))
    for (a, ax, aX, ay, aY), (b, bx, bX, by, bY) in combinations(bounds, 2):
        if max(ax, bx) <= min(aX, bX) and max(ay, by) <= min(aY, bY):
            raise ValueError(f"Footprint boxes overlap: {a} and {b}. Adjust layout.")
    return scene

created_collections, created_objects, created_meshes = [], [], []

def new_collection(name):
    collection = bpy.data.collections.new(name)
    created_collections.append(collection)
    return collection

angle = radians(HEADING_DEG)
c, s = cos(angle), sin(angle)

def place(x, y, z):
    return (ORIGIN[0] + SCALE * (c*x - s*y),
            ORIGIN[1] + SCALE * (s*x + c*y),
            ORIGIN[2] + SCALE * z)

def add_mesh(collection, tag, verts, faces, smooth=False):
    name = f"{PREFIX}_{tag}"
    mesh = bpy.data.meshes.new(name)
    created_meshes.append(mesh)
    mesh.from_pydata([place(*v) for v in verts], [], faces)
    if mesh.validate():
        raise RuntimeError(f"Blender needed to repair generated mesh: {name}")
    mesh.update()
    if smooth:
        for face in mesh.polygons:
            face.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    created_objects.append(obj)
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
            a, b, c, d = k, k+stride, k+stride+1, k+1
            faces.extend(((a, b, c), (a, c, d)))
    add_mesh(collection, tag, verts, faces, smooth=True)

def outcrop(collection, tag, spec):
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
    add_mesh(collection, tag, verts, faces)

def build():
    scene = preflight()
    try:
        root = new_collection(PREFIX)
        near = new_collection(f"{PREFIX}_Near_Desert")
        far = new_collection(f"{PREFIX}_Far_Desert")
        root.children.link(near)
        root.children.link(far)

        for i, spec in enumerate(NEAR, 1):
            dune(near, f"Near_Dune_{i:02}", spec, n=32, m=18)
        for i, spec in enumerate(FAR, 1):
            dune(far, f"Far_Dune_{i:02}", spec, n=24, m=12)
        for i, spec in enumerate(ROCKS, 1):
            outcrop(far, f"Far_Outcrop_{i:02}", spec)

        # Commit last: one new child link in the verified test scene.
        scene.collection.children.link(root)
    except BaseException:
        # Remove only IDs created by this invocation; no searches or purges.
        failures = []
        for items, api in (
            (created_objects, bpy.data.objects),
            (created_collections, bpy.data.collections),
            (created_meshes, bpy.data.meshes),
        ):
            for item in reversed(items):
                try:
                    api.remove(item, do_unlink=True)
                except Exception as cleanup_error:
                    failures.append(str(cleanup_error))
        if failures:
            print("Preview cleanup incomplete. Reopen the test copy without saving.")
        raise

    print("Dune preview created in memory. No blend file saved.")

build()
