import bpy
from math import atan2, cos, hypot, isfinite, sin
from pathlib import Path
from random import Random

# Manually Save As from the approved integration scene to this exact file.
BASE = Path(r"C:\ArrakisProject")
COPY = BASE / "Preview" / "Arrakis_Population_Test.blend"
P = "ARRAKIS_POP_PREVIEW_v1"
SCENE = ""      # Exact local scene name.
U = None       # Measured Blender world units per meter.
SEED = 397
STRICT = True

# (kind, unique label, world_x, world_y, yaw_radians,
#  half-width_m, half-depth_m, nominal count, density multiplier)
# Kinds: court, queue, far, stall, trade. Empty intentionally until surveyed.
ANCHORS = ()

def placement_z(kind, x, y, radius):
    """Codex must implement against the surveyed integration copy.
    Return a world-space floor Z, or None if any part of the disk is unsafe.
    Reject unsurveyed floor, excessive slope, aisles/doors/ramps, active
    landing zones, and the protected shot/craft corridor. xy/radius are world units.
    """
    raise NotImplementedError("Supply the surveyed placement mask and floor query.")

RADIUS = {"court":.50,"queue":.55,"far":.55,"stall":1.65,"trade":1.55}
PALETTE = {
    "linen":(.38,.27,.16), "dusk":(.14,.12,.13), "umber":(.26,.13,.072),
    "clay":(.36,.16,.10), "wrap":(.55,.40,.23), "metal":(.11,.13,.13),
    "canvas":(.50,.34,.17), "cargo":(.22,.16,.10),
}
GROUP = {"court":"CourtPeople","queue":"ArrivalPeople","far":"FarPeople",
         "stall":"VendorStalls","trade":"TradeProps"}

def stage_placements():
    rng = Random(SEED)
    occupied, specs = [], []
    # Fixed props first; independently seeded people cannot overlap their pads.
    for kind, label, ox, oy, yaw, w, d, count, density in sorted(
            ANCHORS, key=lambda row: (row[0] not in {"stall","trade"}, row[1])):
        goal = round(count*density)
        c,s = cos(yaw),sin(yaw)
        pad = RADIUS[kind]
        placed = 0
        for _ in range(max(20,goal*120)):
            if placed == goal:
                break
            lx = rng.uniform(-w+pad,w-pad)
            ly = rng.uniform(-d+pad,d-pad)
            if kind == "queue":  # Place in two loose lanes along local +Y.
                lane = (w-pad)*.55
                lx = rng.choice((-lane,lane)) + rng.uniform(-.14,.14)
                if abs(lx) > w-pad:
                    continue
            x,y = ox+U*(c*lx-s*ly),oy+U*(s*lx+c*ly)
            r = U*pad
            if any(hypot(x-a,y-b) < r+q for a,b,q in occupied):
                continue
            z = placement_z(kind,x,y,r)
            if z is None:
                continue
            if not isfinite(z):
                raise ValueError(f"{label}: invalid floor Z.")
            face = atan2(x-ox,oy-y) if kind == "court" else yaw
            turn = face+rng.uniform(-.16,.16)
            look = rng.randrange(6)
            height = rng.uniform(.89,1.08) if kind in {"court","queue","far"} else 1.
            occupied.append((x,y,r))
            specs.append((kind,label,placed,(x,y,z),turn,look,height))
            placed += 1
        if placed < goal:
            note = f"{label}: {placed}/{goal} fit; check corridor, density and floor."
            if STRICT:
                raise ValueError(note)
            print(note)
    return specs

def build():
    if bpy.app.version[:2] != (4,5) or bpy.context.mode != "OBJECT":
        raise RuntimeError("Use Blender 4.5.x in Object Mode.")
    path = Path(bpy.data.filepath)
    if (not bpy.data.is_saved or path.resolve(strict=True) != COPY.resolve(strict=True)
            or path.samefile(BASE / "Arrakis.blend")):
        raise RuntimeError("Open the exact separate population test copy.")
    scene = bpy.context.scene
    if (not SCENE or scene.name != SCENE or scene.library is not None
            or U is None or not isfinite(U) or U <= 0 or not ANCHORS):
        raise ValueError("Set the verified scene, scale and anchors.")
    if len({a[1] for a in ANCHORS}) != len(ANCHORS):
        raise ValueError("Use unique anchor labels.")
    for kind,label,x,y,yaw,w,d,n,mult in ANCHORS:
        if (kind not in GROUP or not label
                or not all(isfinite(v) for v in (x,y,yaw,w,d,n,mult))
                or min(w,d) <= RADIUS[kind]+(.16 if kind == "queue" else 0)
                or n < 0 or mult < 0 or n*mult > 1200):
            raise ValueError(f"Invalid anchor: {label}")
    if any(a.name.startswith("ARRAKIS_POP_PREVIEW_") for g in
           (bpy.data.collections,bpy.data.meshes,bpy.data.materials,bpy.data.objects)
           for a in g):
        raise RuntimeError("Existing population preview; use a clean test copy.")
    specs = stage_placements()  # Compute surveyed placements before any scene writes.
    ids, meshes = [], {}

    def new(api,*args):
        item = api.new(*args)
        ids.append((api,item))
        return item

    def make_mesh(kind, v):
        key = kind,v
        if key in meshes:
            return meshes[key]
        verts, faces, slots = [], [], []
        used = list(PALETTE)
        outline = [(-.65,-1),(.65,-1),(1,-.65),(1,.65),
                   (.65,1),(-.65,1),(-1,.65),(-1,-.65)]

        def block(x,y,z,w,d,h,mat,taper=1):
            k = len(verts)
            for zz,f in ((z,1),(z+h,taper)):
                verts.extend((U*(x+u*w*.5*f),U*(y+t*d*.5*f),U*zz)
                             for u,t in outline)
            faces.extend([tuple(k+i for i in range(7,-1,-1)),
                          tuple(k+8+i for i in range(8))])
            slots.extend([used.index(mat)]*2)
            for i in range(8):
                a,b = k+i,k+(i+1)%8
                faces.append((a,b,b+8,a+8))
                slots.append(used.index(mat))

        if kind == "stall":
            for x in (-1.02,1.02):
                for y in (-.66,.66):
                    block(x,y,0,.085,.085,1.96,"cargo")
            block(0,0,1.92,2.50,1.80,.12,"canvas",.92)
            block(0,.26,0,1.68,.58,.84,"cargo")
            block(.31,.26,.84,.46,.30,.13,"linen")
        elif kind == "trade":
            block(0,0,0,2.25,1.21,.19,"metal",.96)
            block(-.41,.03,.19,.83,.77,.67,"cargo")
            block(.49,-.15,.19,.52,.48,.41,"umber")
            block(.49,-.15,.60,.42,.40,.21,"wrap")
        else:
            coat = ("linen","dusk","umber","clay","wrap","umber")[v]
            seated = kind == "court" and v == 2
            height = 1.02 if seated else 1.49 + .04*(v%3)
            # Two components at distance: body and hood/head.
            block(0,0,0,.54 if seated else .47,.40,height,coat,.77)
            block(0,.02,height,.24,.23,.25,"wrap",.81)
            if kind != "far" and v in (1,3,5):
                offset = -.28 if v == 1 else .28
                block(offset,-.04,.22,.19,.27,.42,"cargo",.91)
            if kind != "far" and v in (0,4):
                block(0,-.18,.48,.36,.17,.62,"dusk",.87)

        m = new(bpy.data.meshes,f"{P}_{kind}_{v}")
        m.from_pydata(verts,[],faces)
        if m.validate():
            raise RuntimeError(f"Unexpected mesh repairs: {key}")
        for name in used:
            m.materials.append(materials[name])
        for face,slot in zip(m.polygons,slots):
            face.material_index = slot
        m.update()
        meshes[key] = m
        return m

    try:
        root = new(bpy.data.collections,P)
        groups, materials = {}, {}
        for role,label in GROUP.items():
            groups[role] = new(bpy.data.collections,f"{P}_{label}")
            root.children.link(groups[role])
        for label,rgb in PALETTE.items():
            m = new(bpy.data.materials,f"{P}_{label}")
            m.diffuse_color = (*rgb,1.)
            m.use_nodes = True
            bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bs.inputs["Base Color"].default_value = (*rgb,1.)
            bs.inputs["Roughness"].default_value = .84
            materials[label] = m
        for kind,label,i,xyz,yaw,v,h in specs:
            mesh = make_mesh(kind,v if kind not in {"stall","trade"} else 0)
            obj = new(bpy.data.objects,f"{P}_{label}_{i:03d}",mesh)
            groups[kind].objects.link(obj)
            obj.location, obj.rotation_euler.z = xyz,yaw
            obj.scale.z = h
        scene.collection.children.link(root)
    except BaseException:
        for api,item in reversed(ids):
            try:
                api.remove(item,do_unlink=True)
            except Exception:
                print("Cleanup incomplete; reopen the test copy without saving.")
        raise

# Run build() manually ONLY after supplying the measured anchors and mask.
