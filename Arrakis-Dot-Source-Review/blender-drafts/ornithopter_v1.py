import bpy
from pathlib import Path
from math import isfinite, radians
from mathutils import Vector

BASE = Path(r"C:\ArrakisProject")
COPY = BASE / "Preview" / "Arrakis_Thopter_Test.blend"
P = "ARRAKIS_THOPTER_PREVIEW_v1"
FAMILY = "ARRAKIS_THOPTER_PREVIEW_"
SCENE, CAMERA, CARRIER = "", "", "" # Exact names from the test copy.
PILOT = (0.0, 0.0, 0.0)            # Pilot eye in verified carrier axes.
S = 1.0                            # World units per design unit.
ESCORTS = ()                       # Try ((-14, 10, 2), (-22, -5, -2)).
GLASS, GLANCE = False, True        # Glance camera is never made active.
# Carrier axes: +X right, +Y forward, +Z up. Escort offsets in design units.

if bpy.app.version[:2] != (4, 5) or bpy.context.mode != "OBJECT":
    raise RuntimeError("Use Blender 4.5.x and Object Mode.")
p = Path(bpy.data.filepath)
if (not bpy.data.is_saved or p.resolve(strict=True) != COPY.resolve(strict=True)
        or p.samefile(BASE / "Arrakis.blend")):
    raise RuntimeError("Open the exact separate Save As test copy.")
scene = bpy.context.scene
cam, carrier = scene.objects.get(CAMERA), scene.objects.get(CARRIER)
if (not SCENE or scene.name != SCENE or scene.library or cam is None
        or scene.camera != cam or cam.type != "CAMERA"
        or cam.data.type != "PERSP" or carrier is None or carrier == cam
        or carrier.type == "CAMERA"):
    raise RuntimeError("Set the active perspective camera and a distinct body carrier.")
if (not isfinite(S) or S <= 0 or len(PILOT) != 3
        or not all(isfinite(v) for v in PILOT) or len(ESCORTS) > 2
        or any(len(q) != 3 or not all(isfinite(v) for v in q)
               or q[0] >= 0 for q in ESCORTS)):
    raise ValueError("Check design scale, the pilot position and left spacing.")
if any(d.name.startswith(FAMILY) for group in
       (bpy.data.collections, bpy.data.meshes, bpy.data.objects,
        bpy.data.cameras, bpy.data.materials) for d in group):
    raise RuntimeError("Preview already exists. Start from a clean copy.")

ids, assets = [], {}
def new(group, *args):
    item = group.new(*args)
    ids.append((group, item))
    return item

def scaled(q):
    return Vector(q) * S

def make(tag, data, col, parent=None, pos=(0,0,0)):
    obj = new(bpy.data.objects, f"{P}_{tag}", data)
    col.objects.link(obj)
    obj.parent = parent
    obj.location = scaled(pos)
    return obj

def material(tag, color, rough, metallic=0, light=0, glass=0):
    m = new(bpy.data.materials, f"{P}_{tag}")
    m.use_nodes = True
    m.diffuse_color = (*color,1)
    bs = m.node_tree.nodes.get("Principled BSDF")
    for key, value in {"Base Color": (*color,1), "Roughness": rough,
                       "Metallic": metallic, "Emission Color": (*color,1),
                       "Emission Strength": light, "Transmission Weight": glass}.items():
        bs.inputs[key].default_value = value
    return m

def part(label, key, col, parent, vs, fs, mat, pos=(0,0,0), bevel=0):
    if key not in assets:
        m = new(bpy.data.meshes, f"{P}_{key}")
        m.from_pydata([scaled(v) for v in vs], [], fs)
        if m.validate():
            raise ValueError(f"Unexpected mesh repair: {key}")
        m.materials.append(mat)
        m.update()
        assets[key] = m
    obj = make(label, assets[key], col, parent, pos)
    if bevel:
        mod = obj.modifiers.new("Edge highlight", "BEVEL")
        mod.width, mod.segments = bevel*S, 2
    return obj

def box(tag, key, col, parent, center, size, mat, bevel=.02):
    x,y,z = (v/2 for v in size)
    vs = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
          (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    fs = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),
          (2,3,7,6),(3,0,4,7)]
    return part(tag,key,col,parent,vs,fs,mat,center,bevel)

def beam(tag, col, parent, a, b, width, mat):
    a,b = Vector(a),Vector(b)
    d = b-a
    o = box(tag,tag,col,parent,(a+b)/2,(width,width,d.length),mat,.012)
    o.rotation_euler = d.to_track_quat("Z","Y").to_euler()

def hull(tag,col,parent,mat):
    # Ordered X/Z sections from rear to nose, under the eye line.
    rings = [(-2.6,.43,-.50,.23),(-1.50,1.02,-.79,.49),
             (.40,.95,-.94,.40),(2.35,.49,-.71,.22),(2.85,.22,-.67,.10)]
    outline = [(-.68,-1),(.68,-1),(1,-.44),(1,.44),
               (.68,1),(-.68,1),(-1,.44),(-1,-.44)]
    vs=[(x*w,y,z+d*h) for y,w,z,h in rings for x,d in outline]
    n=8
    fs=[tuple(range(n)),tuple(reversed(range(len(vs)-n,len(vs))))]
    for j in range(len(rings)-1):
        for k in range(n):
            a,b=j*n+k,j*n+(k+1)%n
            fs.extend(((b,a,a+n),(b,a+n,b+n)))
    part(tag,"HullMesh",col,parent,vs,fs,mat,bevel=.045)

def fly(tag,col,root,phase,hero=False):
    hull(tag+"_Hull",col,root,metal)
    box(tag+"_Tail", "TailMesh",col,root,(0,-2.50,-.13),
        (.22,1.70,.42),metal)
    for side in (-1,1):
        for i in range(4):
            key=f"{tag}_{side:+d}_{i}"
            y=-.45-.52*i
            joint=make(key+"_Hinge",None,col,root,(side*.94,y,-.45))
            box(key+"_Root","HingeMesh",col,joint,(0,0,0),
                (.27,.23,.22),metal)
            L=4.6-.54*i
            vs=[(0,-.12,0),(side*.56*L,-.50,0),
                (side*L,-.75,0),(side*.95*L,-.35,0),
                (side*.30*L,.16,0)]
            face=(0,1,2,3,4)
            if side < 0:
                face=tuple(reversed(face))
            wing=part(key+"_Wing",f"WingMesh_{side:+d}_{i}",col,
                      joint,vs,[face],membrane)
            mod=wing.modifiers.new("Membrane edge","SOLIDIFY")
            mod.thickness=.016*S
            driver=joint.driver_add("rotation_euler",1).driver
            driver.expression=(f"{-side*.28}*sin((frame-1)*1.17+{phase+i*.36})")
    if not hero:
        roof=[(-.67,-.56,-.38),(.67,-.56,-.38),(.56,.48,-.43),(-.56,.48,-.43),
              (-.40,-.44,.32),(.40,-.44,.32),(.30,.24,.24),(-.30,.24,.24)]
        part(tag+"_Canopy","EscortCanopy",col,root,roof,
             [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),
              (2,3,7,6),(3,0,4,7)],frame)

try:
    root=new(bpy.data.collections,P)
    def zone(label):
        c=new(bpy.data.collections,f"{P}_{label}")
        root.children.link(c)
        return c

    ext, pit, escorts, tests = (zone(n) for n in
        ("HeroExterior","PilotView","LeftFormation","TestViews"))
    metal=material("DustyAlloy",(.085,.073,.064),.54,.48)
    frame=material("Charcoal",(.028,.025,.024),.48,.22)
    membrane=material("WingMembrane",(.155,.129,.105),.48,.28)
    amber=material("DimGyro",(.31,.11,.025),.40,light=.25)

    rig=make("Airframe",None,ext)
    for constraint_type in ("COPY_LOCATION","COPY_ROTATION"):
        c=rig.constraints.new(constraint_type)
        c.target,c.target_space,c.owner_space=carrier,"WORLD","WORLD"
    body=make("PilotDatum",None,ext,rig,PILOT)
    fly("Hero",ext,body,0.0,hero=True)
    for side in (-1,1):
        top=(side*.71,.51,.47)
        toe=(side*1.05,1.55,-.48)
        beam(f"Rail{side:+d}",pit,body,top,toe,.082,frame)
        beam(f"Rim{side:+d}",pit,body,top,(side*.94,-.62,.50),.070,frame)
    beam("Brow",pit,body,(-.71,.51,.47),(.71,.51,.47),.082,frame)
    box("Dash","DashMesh",pit,body,(0,1.13,-.54),(1.48,.46,.20),frame)
    box("Gyro","GyroMesh",pit,body,(.28,.91,-.416),(.23,.08,.035),amber,.009)
    if GLASS:
        glass=material("CanopyGlass",(.92,.96,1),.10,glass=1)
        part("FrontGlass","GlassMesh",pit,body,
            [(-.71,.51,.47),(.71,.51,.47),(1.05,1.55,-.48),(-1.05,1.55,-.48)],
            [(0,1,2,3)],glass)
    for i,pos in enumerate(ESCORTS):
        offset=(pos[0],pos[1],pos[2])
        escort=make(f"Escort{i}_Carrier",None,escorts,body,offset)
        fly(f"Escort{i}",escorts,escort,1.27*(i+1))

    if GLANCE:
        view=new(bpy.data.cameras,f"{P}_GlanceLens")
        for name in ("lens","sensor_fit","sensor_width","sensor_height",
                     "shift_x","shift_y","clip_start","clip_end"):
            setattr(view,name,getattr(cam.data,name))
        glance=make("LeftGlance",view,tests,body)
        glance.rotation_euler=(radians(90),0,radians(26))
    scene.collection.children.link(root)
except BaseException:
    for group,item in reversed(ids):
        try:
            group.remove(item,do_unlink=True)
        except Exception:
            print("Cleanup incomplete. Reopen the test copy without saving.")
    raise
print("Additive ornithopter preview staged in memory; no file saved.")
