# Arrakis 1.16 "Fleet, roads and people" builder.
# Opens nothing itself: run as  blender -b Arrakis_1_15_0_Watch_Galleries.blend --python build116.py
# Saves ONLY to Arrakis_1_16_0_Fleet_Roads_People.blend (refuses to overwrite an existing file).
# Scale: 1 Blender unit = 1.5 m.  Original designs; the ornithopter collections are not touched.
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler

M = 1/1.5                      # metres -> Blender units
OUTNAME = "Arrakis_1_16_0_Fleet_Roads_People.blend"
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
OUT = os.path.join(os.path.dirname(bpy.data.filepath), argv[0] if argv else OUTNAME)
if os.path.exists(OUT):
    raise SystemExit("Refusing to overwrite " + OUT)
rng = random.Random(116)
sc = bpy.context.scene

# ---------------------------------------------------------------- collections
def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or sc.collection
    if c.name not in p.children: p.children.link(c)
    return c
ROOT = coll("360 | FLEET, ROADS AND PEOPLE   •   1.16")
SRC = coll("361 | Vehicle sources - edit these", ROOT)
TRAFFIC = coll("362 | Supply road trains and city service", ROOT)
GUILD = coll("363 | Guild bulk carriers 2", ROOT)
OVOID = coll("364 | Ovoid carrier detailing", ROOT)
SRC.hide_render = False
# sources live at the origin; exclude from view layer so only the instances show
# (keep render on so instances resolve)

# ---------------------------------------------------------------- materials
def _p(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (900, 0)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.location = (600, 0)
    nt.links.new(b.outputs[0], out.inputs[0])
    return nt, b

def mat_worn(name, base, rough=0.55, metal=0.3, grime=(0.08,0.06,0.05), dust=(0.62,0.45,0.30), edge=(0.42,0.40,0.38), dust_amt=0.55):
    """Worn industrial paint: grime noise, sand dust on upward faces, chipped bright edges."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt, b = _p(m); L = nt.links.new
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
    L(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[1].position = 0.75
    L(nz.outputs["Fac"], ramp.inputs[0])
    mix1 = nt.nodes.new("ShaderNodeMix"); mix1.data_type = 'RGBA'
    mix1.inputs[6].default_value = (*grime, 1); mix1.inputs[7].default_value = (*base, 1)
    L(ramp.outputs[0], mix1.inputs[0])
    # streaks: noise stretched vertically
    st = nt.nodes.new("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 6
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6, 6, 0.4)
    L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], st.inputs["Vector"])
    sr = nt.nodes.new("ShaderNodeValToRGB"); sr.color_ramp.elements[0].position = 0.55; sr.color_ramp.elements[1].position = 0.7
    L(st.outputs["Fac"], sr.inputs[0])
    mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = 'RGBA'; mix2.blend_type = 'MULTIPLY'
    mix2.inputs[0].default_value = 0.35
    L(mix1.outputs[2], mix2.inputs[6]); L(sr.outputs[0], mix2.inputs[7])
    # edge chips via pointiness
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    er = nt.nodes.new("ShaderNodeValToRGB"); er.color_ramp.elements[0].position = 0.52; er.color_ramp.elements[1].position = 0.6
    L(geo.outputs["Pointiness"], er.inputs[0])
    mix3 = nt.nodes.new("ShaderNodeMix"); mix3.data_type = 'RGBA'
    mix3.inputs[7].default_value = (*edge, 1)
    L(er.outputs[0], mix3.inputs[0]); L(mix2.outputs[2], mix3.inputs[6])
    # dust on top faces
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sep.inputs[0])
    dr = nt.nodes.new("ShaderNodeMapRange"); dr.inputs["From Min"].default_value = 0.4; dr.inputs["To Max"].default_value = dust_amt
    L(sep.outputs["Z"], dr.inputs["Value"])
    mix4 = nt.nodes.new("ShaderNodeMix"); mix4.data_type = 'RGBA'
    mix4.inputs[7].default_value = (*dust, 1)
    L(dr.outputs["Result"], mix4.inputs[0]); L(mix3.outputs[2], mix4.inputs[6])
    L(mix4.outputs[2], b.inputs["Base Color"])
    return m

def mat_plain(name, col, rough=0.5, metal=0.0, emit=None, strength=0.0, alpha=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt, b = _p(m)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m

def mat_panels(name, base, line=(0.05,0.045,0.04), tile=4.0, grime=(0.18,0.15,0.12), metal=0.15):
    """Large hull panels: brick-texture seams in object space, per-panel tint, vertical grime."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt, b = _p(m); L = nt.links.new
    b.inputs["Roughness"].default_value = 0.5; b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1/tile, 1/tile, 1/tile)
    L(tc.outputs["Object"], mp.inputs[0])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*base, 1)
    br.inputs["Color2"].default_value = tuple(min(1, c*0.86) for c in base) + (1,)
    br.inputs["Mortar"].default_value = (*line, 1)
    br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 0.5
    br.offset = 0.5
    # brick texture works in XY/XZ ambiguously; feed X+Y and Z
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(mp.outputs[0], sep.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = 'ADD'
    L(sep.outputs[0], add.inputs[0]); L(sep.outputs[1], add.inputs[1])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ"); L(add.outputs[0], cmb.inputs[0]); L(sep.outputs[2], cmb.inputs[1])
    L(cmb.outputs[0], br.inputs["Vector"])
    st = nt.nodes.new("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 3; st.inputs["Detail"].default_value = 6
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (0.08, 0.08, 0.008)
    L(tc.outputs["Object"], mp2.inputs[0]); L(mp2.outputs[0], st.inputs["Vector"])
    sr = nt.nodes.new("ShaderNodeValToRGB"); sr.color_ramp.elements[0].position = 0.45; sr.color_ramp.elements[1].position = 0.72
    sr.color_ramp.elements[0].color = (*grime, 1); sr.color_ramp.elements[1].color = (1, 1, 1, 1)
    L(st.outputs["Fac"], sr.inputs[0])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 0.85
    L(br.outputs["Color"], mul.inputs[6]); L(sr.outputs[0], mul.inputs[7])
    L(mul.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4; bump.invert = True
    L(br.outputs["Fac"], bump.inputs["Height"]); L(bump.outputs[0], b.inputs["Normal"])
    return m

def mat_paving(name, stone, joint, tile_bu, sand=(0.66,0.45,0.28), wear=0.25, rough=0.85):
    """Flagstone paving in world (object) space with per-stone tint, sand in joints and drifted sand patches."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt, b = _p(m); L = nt.links.new
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1/tile_bu, 1/tile_bu, 1)
    L(tc.outputs["Object"], mp.inputs[0])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.5
    br.inputs["Color1"].default_value = (*stone, 1)
    br.inputs["Color2"].default_value = tuple(c*0.78 for c in stone) + (1,)
    br.inputs["Mortar"].default_value = (*joint, 1)
    br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.04
    br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 0.66
    br.inputs["Bias"].default_value = 0.0
    L(mp.outputs[0], br.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexNoise"); vor.inputs["Scale"].default_value = 0.6/tile_bu*4; vor.inputs["Detail"].default_value = 10
    L(tc.outputs["Object"], vor.inputs["Vector"])
    vr = nt.nodes.new("ShaderNodeValToRGB"); vr.color_ramp.elements[0].position = 0.35; vr.color_ramp.elements[1].position = 0.65
    vr.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1)
    L(vor.outputs["Fac"], vr.inputs[0])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
    L(br.outputs["Color"], mul.inputs[6]); L(vr.outputs[0], mul.inputs[7])
    big = nt.nodes.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 0.04; big.inputs["Detail"].default_value = 6
    L(tc.outputs["Object"], big.inputs["Vector"])
    sr = nt.nodes.new("ShaderNodeMapRange"); sr.inputs["From Min"].default_value = 0.55; sr.inputs["From Max"].default_value = 0.7; sr.inputs["To Max"].default_value = wear
    L(big.outputs["Fac"], sr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.inputs[7].default_value = (*sand, 1)
    L(sr.outputs["Result"], mix.inputs[0]); L(mul.outputs[2], mix.inputs[6])
    L(mix.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.inputs["Distance"].default_value = 0.02
    L(br.outputs["Fac"], bump.inputs["Height"]); L(bump.outputs[0], b.inputs["Normal"])
    return m

MAT = {
    "ochre":   mat_worn("Fleet116 | Worn ochre paint", (0.46, 0.27, 0.12)),
    "rust":    mat_worn("Fleet116 | Oxide red paint", (0.30, 0.09, 0.05)),
    "sand":    mat_worn("Fleet116 | Sand grey paint", (0.50, 0.44, 0.36), dust_amt=0.35),
    "teal":    mat_worn("Fleet116 | Service teal paint", (0.06, 0.20, 0.22)),
    "steel":   mat_worn("Fleet116 | Dark steel", (0.07, 0.07, 0.075), rough=0.45, metal=0.8, dust_amt=0.4),
    "rubber":  mat_plain("Fleet116 | Balloon tyre", (0.03, 0.028, 0.026), rough=0.9),
    "glass":   mat_plain("Fleet116 | Smoked glass", (0.02, 0.025, 0.03), rough=0.08, metal=0.5),
    "lamp":    mat_plain("Fleet116 | Amber lamp", (1.0, 0.6, 0.2), emit=(1.0, 0.55, 0.18), strength=12),
    "ice":     mat_plain("Fleet116 | Ice lamp", (0.6, 0.85, 1.0), emit=(0.55, 0.85, 1.0), strength=10),
    "red":     mat_plain("Fleet116 | Tail lamp", (0.8, 0.05, 0.03), emit=(1.0, 0.05, 0.02), strength=8),
    "tarp":    mat_worn("Fleet116 | Sun tarp", (0.55, 0.42, 0.26), rough=0.95, metal=0.0, edge=(0.6, 0.5, 0.35)),
    "crate":   mat_worn("Fleet116 | Crate composite", (0.36, 0.30, 0.22), rough=0.8, metal=0.0),
    "hazard":  mat_plain("Fleet116 | Hazard yellow", (0.75, 0.48, 0.05), rough=0.6),
    "gnhull":  mat_panels("Fleet116 | Guild hull graphite", (0.12, 0.115, 0.11), tile=6.0),
    "gnbronze":mat_worn("Fleet116 | Guild bronze", (0.42, 0.26, 0.10), rough=0.35, metal=0.9, dust_amt=0.2),
    "gnpod":   mat_panels("Fleet116 | Guild cargo pod", (0.38, 0.30, 0.22), tile=3.0),
}

# ---------------------------------------------------------------- mesh kit
class Kit:
    def __init__(self, name, mats):
        self.name = name; self.bm = bmesh.new(); self.mats = list(mats)
    def mi(self, key):
        m = MAT[key] if isinstance(key, str) else key
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def _merge(self, tb, key, mtx=None):
        idx = self.mi(key)
        if mtx: bmesh.ops.transform(tb, matrix=mtx, verts=tb.verts)
        vmap = {}
        for v in tb.verts: vmap[v] = self.bm.verts.new(v.co)
        for f in tb.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts]); nf.material_index = idx; nf.smooth = f.smooth
            except ValueError: pass
        tb.free()
    def box(self, key, c, s, bevel=0.0, rot=None):
        tb = bmesh.new(); bmesh.ops.create_cube(tb, size=1.0)
        bmesh.ops.scale(tb, vec=Vector(s), verts=tb.verts)
        if bevel > 0:
            bmesh.ops.bevel(tb, geom=list(tb.edges), offset=min(bevel, min(s)*0.45), segments=1, affect='EDGES')
        mtx = Matrix.Translation(Vector(c)) @ (Euler(rot).to_matrix().to_4x4() if rot else Matrix())
        self._merge(tb, key, mtx)
    def cyl(self, key, c, r, depth, axis='Z', segs=16, r2=None, smooth=True, rot=None):
        tb = bmesh.new()
        bmesh.ops.create_cone(tb, cap_ends=True, segments=segs, radius1=r, radius2=(r if r2 is None else r2), depth=depth)
        for f in tb.faces: f.smooth = smooth and len(f.verts) == 4
        R = Matrix()
        if axis == 'X': R = Matrix.Rotation(math.pi/2, 4, 'Y')
        elif axis == 'Y': R = Matrix.Rotation(math.pi/2, 4, 'X')
        if rot: R = Euler(rot).to_matrix().to_4x4() @ R
        self._merge(tb, key, Matrix.Translation(Vector(c)) @ R)
    def sphere(self, key, c, r, scale=(1,1,1), segs=12, rings=8):
        tb = bmesh.new(); bmesh.ops.create_uvsphere(tb, u_segments=segs, v_segments=rings, radius=r)
        for f in tb.faces: f.smooth = True
        bmesh.ops.scale(tb, vec=Vector(scale), verts=tb.verts)
        self._merge(tb, key, Matrix.Translation(Vector(c)))
    def loft(self, key, rings, smooth=True, cap=True):
        """rings: list of lists of Vector (same count) -> quad loft."""
        tb = bmesh.new(); vs = [[tb.verts.new(p) for p in ring] for ring in rings]
        n = len(rings[0])
        for a, bb in zip(vs[:-1], vs[1:]):
            for i in range(n):
                f = tb.faces.new([a[i], a[(i+1) % n], bb[(i+1) % n], bb[i]]); f.smooth = smooth
        if cap:
            try: tb.faces.new(list(reversed(vs[0])))
            except ValueError: pass
            try: tb.faces.new(vs[-1])
            except ValueError: pass
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces)
        self._merge(tb, key)
    def wheel(self, c, r, w, key_hub="steel"):
        self.cyl("rubber", c, r, w, axis='Y', segs=20)
        # tread blocks
        for i in range(14):
            a = i/14*2*math.pi
            p = Vector(c) + Vector((math.cos(a)*r*0.98, 0, math.sin(a)*r*0.98))
            self.box("rubber", p, (r*0.16, w*0.96, r*0.08), rot=(0, -a + math.pi/2, 0))
        self.cyl(key_hub, Vector(c) + Vector((0, math.copysign(w*0.06, c[1]), 0)), r*0.5, w*0.95, axis='Y', segs=12)
        self.cyl("steel", Vector(c) + Vector((0, math.copysign(w*0.5, c[1]), 0)), r*0.18, w*0.12, axis='Y', segs=8)
    def build(self, coll_, loc=(0,0,0)):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me); ob.location = loc
        coll_.objects.link(ob)
        return ob

# ================================================================ VEHICLES (metres, converted)
def V(*a): return Vector(a) * M   # metre vector -> BU

def cab_forward(k, paint, length_m, width_m, cab_h_m, x0_m):
    """Shared cab: x0_m is the cab's rear wall x (metres). Front at x0+2.4 m."""
    w = width_m; L = 2.4; h = cab_h_m
    base = 1.15
    k.box(paint, V(x0_m + L/2, 0, base + h*0.42), V(L, w, h*0.84), bevel=0.06)
    # sloped brow over windscreen and sun visor louvres
    k.box(paint, V(x0_m + L - 0.15, 0, base + h*0.88), V(0.7, w*1.02, 0.28), bevel=0.04)
    for i in range(7):
        k.box("steel", V(x0_m + L + 0.22, -w*0.42 + i*w*0.14, base + h*0.66), V(0.04, w*0.12, 0.34), rot=(0, 0.5, 0))
    k.box("glass", V(x0_m + L + 0.02, 0, base + h*0.62), V(0.05, w*0.9, h*0.32))
    for sgn in (-1, 1):
        k.box("glass", V(x0_m + L*0.62, sgn*(w/2 + 0.01), base + h*0.62), V(L*0.55, 0.04, h*0.3))
        # mirror arm
        k.box("steel", V(x0_m + L + 0.1, sgn*(w/2 + 0.25), base + h*0.7), V(0.08, 0.5, 0.06))
        k.box("steel", V(x0_m + L + 0.12, sgn*(w/2 + 0.5), base + h*0.62), V(0.06, 0.12, 0.35))
        # ladder
        for j in range(4):
            k.box("steel", V(x0_m + 0.6, sgn*(w/2 + 0.08), 0.5 + j*0.35), V(0.5, 0.06, 0.05))
        # headlamps
        k.box("lamp", V(x0_m + L + 0.04, sgn*w*0.36, base + 0.35), V(0.06, 0.32, 0.16))
    # grille / bumper
    k.box("steel", V(x0_m + L + 0.12, 0, base + 0.05), V(0.3, w*1.02, 0.35), bevel=0.04)
    for i in range(9):
        k.box("steel", V(x0_m + L + 0.03, -w*0.36 + i*w*0.09, base + 0.6), V(0.05, 0.05, 0.5))
    # roof gear: dust filter drums, beacon, antenna
    k.cyl("sand", V(x0_m + 0.6, -w*0.25, base + h + 0.25), 0.28*M, 0.5*M, segs=12)
    k.cyl("sand", V(x0_m + 0.6, w*0.25, base + h + 0.25), 0.28*M, 0.5*M, segs=12)
    k.box("steel", V(x0_m + 1.4, 0, base + h + 0.05), V(1.2, w*0.8, 0.1))
    k.cyl("steel", V(x0_m + 0.2, w*0.4, base + h + 0.8), 0.015*M, 1.6*M, segs=6)

def chassis(k, x_from, x_to, w):
    k.box("steel", V((x_from+x_to)/2, 0, 0.95), V(x_to - x_from, w*0.55, 0.35))
    for sgn in (-1, 1):
        k.box("steel", V((x_from+x_to)/2, sgn*w*0.3, 0.8), V(x_to - x_from, 0.12, 0.2))

def axle(k, x, w, r=0.62, tw=0.55, guard=True, paint="sand"):
    for sgn in (-1, 1):
        k.wheel(V(x, sgn*(w/2 - tw/2 + 0.05), r), r*M, tw*M)
        if guard:
            k.box(paint, V(x, sgn*(w/2 - tw/2 + 0.05), r*2 + 0.08), V(r*2.3, tw + 0.12, 0.06), bevel=0.02)
    k.cyl("steel", V(x, 0, r), 0.09*M, (w - 0.3)*M, axis='Y', segs=8)

def make_tractor(name, paint):
    k = Kit(name, [])
    w = 2.6
    chassis(k, -3.2, 3.1, w)
    cab_forward(k, paint, 7.0, w, 2.0, 0.7)
    # engine housing with cooling fins behind cab
    k.box(paint, V(-0.4, 0, 2.0), V(2.0, w*0.85, 1.7), bevel=0.05)
    for i in range(10):
        k.box("steel", V(-0.4 - 0.9 + i*0.2, w*0.43 + 0.04, 2.0), V(0.06, 0.08, 1.4))
        k.box("steel", V(-0.4 - 0.9 + i*0.2, -w*0.43 - 0.04, 2.0), V(0.06, 0.08, 1.4))
    # exhaust stacks
    for sgn in (-1, 1):
        k.cyl("steel", V(0.45, sgn*(w*0.45), 3.4), 0.1*M, 2.2*M, segs=10)
        k.cyl("steel", V(0.45, sgn*(w*0.45), 4.55), 0.13*M, 0.15*M, segs=10)
    # fuel/water saddle tanks
    for sgn in (-1, 1):
        k.cyl("steel", V(-1.6, sgn*(w/2 - 0.25), 1.05), 0.38*M, 1.4*M, axis='X', segs=14)
    # fifth wheel / coupling
    k.cyl("steel", V(-2.6, 0, 1.25), 0.6*M, 0.12*M, segs=16)
    k.box("hazard", V(-3.25, 0, 1.0), V(0.08, w*0.9, 0.25))
    for sgn in (-1, 1):
        k.box("red", V(-3.28, sgn*w*0.42, 1.0), V(0.05, 0.18, 0.12))
    axle(k, 2.4, w, paint=paint); axle(k, -1.0, w, paint=paint); axle(k, -2.4, w, paint=paint)
    return k

def make_box_trailer(name, paint, length=10.0):
    k = Kit(name, [])
    w = 2.6; h = 3.0; z0 = 1.35
    k.box("steel", V(0, 0, 1.05), V(length, w*0.7, 0.3))
    k.box(paint, V(0, 0, z0 + h/2), V(length, w, h), bevel=0.05)
    # corrugation ribs both sides
    n = int(length/0.45)
    for i in range(n):
        x = -length/2 + 0.25 + i*(length - 0.5)/(n-1)
        for sgn in (-1, 1):
            k.box(paint, V(x, sgn*(w/2 + 0.03), z0 + h/2), V(0.12, 0.07, h*0.92))
    # top rails, rear doors, hinges, latch rods
    for sgn in (-1, 1):
        k.box("steel", V(0, sgn*(w/2), z0 + h + 0.04), V(length, 0.12, 0.1))
        k.box("steel", V(0, sgn*(w/2), z0 - 0.02), V(length, 0.14, 0.14))
    k.box("steel", V(-length/2 - 0.03, 0, z0 + h/2), V(0.06, 0.06, h*0.95))
    for sgn in (-1, 1):
        k.box("steel", V(-length/2 - 0.06, sgn*w*0.25, z0 + h/2), V(0.05, 0.05, h*0.9))
        k.box("red", V(-length/2 - 0.04, sgn*w*0.42, z0 + 0.2), V(0.05, 0.2, 0.12))
    k.box("hazard", V(-length/2 - 0.02, 0, z0 + 0.06), V(0.04, w*0.95, 0.12))
    # stencil band
    for sgn in (-1, 1):
        k.box("hazard", V(length*0.2, sgn*(w/2 + 0.075), z0 + h*0.82), V(length*0.3, 0.01, 0.22))
    # landing legs + drawbar
    for sgn in (-1, 1):
        k.box("steel", V(length/2 - 1.5, sgn*w*0.3, 0.6), V(0.15, 0.15, 1.2))
    k.box("steel", V(length/2 + 0.8, 0, 1.0), V(1.8, 0.18, 0.18))
    axle(k, -length/2 + 1.3, w, paint="steel"); axle(k, -length/2 + 2.7, w, paint="steel")
    return k

def make_flat_trailer(name, length=10.0):
    k = Kit(name, [])
    w = 2.6; z0 = 1.35
    k.box("steel", V(0, 0, 1.05), V(length, w*0.7, 0.3))
    k.box("rust", V(0, 0, z0), V(length, w, 0.18), bevel=0.03)
    for i in range(9):  # stake posts
        x = -length/2 + 0.3 + i*(length - 0.6)/8
        for sgn in (-1, 1):
            k.box("steel", V(x, sgn*(w/2 - 0.04), z0 + 0.55), V(0.1, 0.08, 1.0))
    # cargo: crates under tarp, water drums
    k.box("tarp", V(1.6, 0, z0 + 1.0), V(5.8, w*0.92, 1.85), bevel=0.25)
    for i in range(5):  # tie-down straps over the tarp
        k.box("steel", V(-1.0 + i*1.3, 0, z0 + 1.0), V(0.08, w*0.95, 1.9))
    for i in range(3):
        for j in range(2):
            k.cyl("teal", V(-length/2 + 0.7 + i*0.75, -0.55 + j*1.1, z0 + 0.6), 0.32*M, 1.0*M, segs=14)
    k.box("crate", V(-length/2 + 3.3, 0, z0 + 0.5), V(0.9, 2.2, 0.9), bevel=0.04)
    for sgn in (-1, 1):
        k.box("red", V(-length/2 - 0.04, sgn*w*0.42, z0 - 0.1), V(0.05, 0.2, 0.12))
    k.box("steel", V(length/2 + 0.8, 0, 1.0), V(1.8, 0.18, 0.18))
    axle(k, -length/2 + 1.3, w, paint="steel"); axle(k, -length/2 + 2.7, w, paint="steel")
    return k

def make_reclaimer(name):
    """Refuse and water-reclamation truck: rounded compactor body, rear hopper, reclaim tanks."""
    k = Kit(name, [])
    w = 2.55
    chassis(k, -4.6, 3.1, w)
    cab_forward(k, "teal", 8.5, w, 1.9, 0.7)
    # compactor body: lofted rounded section
    rings = []
    for x in (-4.0, -3.6, -1.0, 0.4, 0.55):
        ring = []
        for i in range(16):
            a = i/16*2*math.pi
            yy = math.cos(a)*w*0.5; zz = math.sin(a)*1.45
            zz = max(zz, -1.1)
            ring.append(V(x, yy, 2.75 + zz))
        rings.append(ring)
    k.loft("teal", rings)
    # body ribs
    for x in (-3.3, -2.5, -1.7, -0.9, -0.1):
        ring = []
        for i in range(17):
            a = i/16*math.pi
            ring.append(V(x, math.cos(a)*(w*0.5 + 0.04), 2.75 + math.sin(a)*1.49))
        for a_, b_ in zip(ring[:-1], ring[1:]):
            mid = (a_ + b_)/2
            d = (b_ - a_)
            k.box("steel", mid, (0.1*M, max(abs(d.y), 0.02), max(abs(d.z), 0.02)))
    # hazard chevron band and reclamation drop mark
    k.box("hazard", V(-2.0, w*0.5 + 0.02, 1.8), V(3.6, 0.02, 0.25))
    k.box("hazard", V(-2.0, -w*0.5 - 0.02, 1.8), V(3.6, 0.02, 0.25))
    # rear hopper tailgate, tilted
    k.box("steel", V(-4.55, 0, 2.5), V(0.9, w*1.0, 2.5), bevel=0.08, rot=(0, -0.25, 0))
    k.box("hazard", V(-5.0, 0, 1.5), V(0.1, w*0.98, 0.25), rot=(0, -0.25, 0))
    k.box("glass", V(-5.02, 0, 2.2), V(0.04, w*0.7, 0.9), rot=(0, -0.25, 0))  # hopper mouth (dark)
    k.box("steel", V(-5.2, 0, 1.05), V(0.4, w*0.9, 0.12))  # rear step
    for sgn in (-1, 1):
        k.box("steel", V(-5.0, sgn*w*0.46, 1.6), V(0.1, 0.06, 1.0))  # grab rails
        k.box("red", V(-4.95, sgn*w*0.42, 1.2), V(0.05, 0.18, 0.15))
        # reclamation water tanks under body
        k.cyl("sand", V(-2.0, sgn*(w/2 - 0.3), 1.05), 0.36*M, 3.0*M, axis='X', segs=14)
    # rotating beacons
    k.cyl("lamp", V(1.7, -0.6, 3.25), 0.12*M, 0.18*M, segs=10)
    k.cyl("lamp", V(1.7, 0.6, 3.25), 0.12*M, 0.18*M, segs=10)
    axle(k, 2.4, w, paint="teal"); axle(k, -2.0, w, paint="teal"); axle(k, -3.3, w, paint="teal")
    return k

def make_tanker(name):
    k = Kit(name, [])
    w = 2.5
    chassis(k, -4.0, 3.1, w)
    cab_forward(k, "sand", 7.5, w, 1.9, 0.7)
    k.cyl("steel", V(-1.6, 0, 2.35), 1.05*M, 4.6*M, axis='X', segs=20)
    for x in (-3.6, -2.2, -0.9, 0.4):
        k.cyl("ochre", V(x, 0, 2.35), 1.1*M, 0.15*M, axis='X', segs=20)
    k.box("steel", V(-1.6, 0, 3.45), V(4.0, 0.5, 0.08))     # catwalk
    k.cyl("steel", V(-1.6, 0, 3.5), 0.3*M, 0.1*M, segs=12)    # hatch
    k.cyl("steel", V(-4.1, 0, 1.4), 0.1*M, 0.7*M, axis='Y', segs=8)  # valve manifold
    for sgn in (-1, 1):
        k.box("red", V(-4.1, sgn*w*0.42, 1.0), V(0.05, 0.18, 0.12))
    axle(k, 2.4, w, paint="sand"); axle(k, -2.4, w, paint="sand"); axle(k, -3.6, w, paint="sand")
    return k

def make_runner(name, paint):
    """Short city supply runner: cab plus slatted cargo bed with crates."""
    k = Kit(name, [])
    w = 2.3
    chassis(k, -2.6, 2.2, w)
    cab_forward(k, paint, 5.0, w, 1.7, -0.2)
    k.box(paint, V(-1.4, 0, 1.25), V(2.6, w, 0.15))
    for sgn in (-1, 1):
        k.box(paint, V(-1.4, sgn*(w/2 - 0.03), 1.7), V(2.6, 0.06, 0.8))
    k.box(paint, V(-2.68, 0, 1.7), V(0.06, w, 0.8))
    for i, (x, y, s) in enumerate([(-0.6, -0.5, 0.8), (-0.6, 0.5, 0.8), (-1.6, 0, 1.0), (-2.2, -0.5, 0.6), (-2.2, 0.55, 0.7), (-1.6, 0.1, 0.6)]):
        zz = 1.32 + s/2 + (1.0 if i == 5 else 0)
        k.box("crate", V(x, y, zz), V(s, s, s), bevel=0.03, rot=(0, 0, rng.uniform(-0.15, 0.15)))
    for sgn in (-1, 1):
        k.box("red", V(-2.73, sgn*w*0.4, 1.1), V(0.04, 0.16, 0.12))
    axle(k, 1.5, w, r=0.55, tw=0.45, paint=paint); axle(k, -1.6, w, r=0.55, tw=0.45, paint=paint)
    return k

SOURCES = {}
def source(kit, offset_x):
    ob = kit.build(SRC)
    ob.location = (offset_x, -60, 0)   # lined up off the map origin; collection instance_offset handles placement
    c = bpy.data.collections.new("Fleet116 | " + kit.name)
    SRC.children.link(c)
    SRC.objects.unlink(ob); c.objects.link(ob)
    c.instance_offset = ob.location
    SOURCES[kit.name] = c
    return c

source(make_tractor("Mule tractor ochre", "ochre"), 0)
source(make_tractor("Mule tractor oxide", "rust"), 12)
source(make_box_trailer("Ribbed box trailer ochre", "ochre"), 24)
source(make_box_trailer("Ribbed box trailer sand", "sand"), 36)
source(make_flat_trailer("Tarp flat trailer"), 48)
source(make_reclaimer("Reclaimer refuse truck"), 60)
source(make_tanker("Water tanker"), 72)
source(make_runner("City runner teal", "teal"), 84)
source(make_runner("City runner oxide", "rust"), 94)

def place(cname, loc, yaw, parent=TRAFFIC, label=None):
    e = bpy.data.objects.new(label or ("Fleet116 • " + cname), None)
    e.instance_type = 'COLLECTION'; e.instance_collection = SOURCES[cname]
    e.location = loc; e.rotation_euler = (0, 0, yaw)
    e.empty_display_size = 3
    parent.objects.link(e)
    return e

TRACTOR_LEN = 7.0*M; TRAILER_LEN = 10.0*M; GAP = 1.6*M
def road_train(loc, yaw, tractor, trailers, label):
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    place(tractor, loc, yaw, label=label + " • tractor")
    p = Vector(loc) - d*(TRACTOR_LEN*0.5 + 0.2*M)
    for i, t in enumerate(trailers):
        p = p - d*(TRAILER_LEN*0.5 + GAP*0.5) if i == 0 else p - d*(TRAILER_LEN + GAP)
        place(t, p, yaw + rng.uniform(-0.04, 0.04), label=f"{label} • trailer {i+1}")

# ---------------------------------------------------------------- road helpers
def nearest_road(objname, p):
    o = bpy.data.objects[objname]; me = o.data; mw = o.matrix_world
    best = None
    for f in me.polygons:
        c = mw @ f.center
        d = (c.xy - Vector(p)).length
        if best is None or d < best[0]: best = (d, f, c)
    _, f, c = best
    vs = [mw @ me.vertices[i].co for i in f.vertices]
    edges = [(vs[i], vs[(i+1) % len(vs)]) for i in range(len(vs))]
    a, b = max(edges, key=lambda e: (e[1]-e[0]).length)
    d = (b - a); d.z = 0; d.normalize()
    # width estimate: shortest edge
    w = min((e[1]-e[0]).length for e in edges)
    return c, d, w

# ================================================================ ROADS
ROAD_OBJS = {
    "Umber paving": ["Caravan avenues | Umber paving", "Inland roads | Umber paving", "Five ways | Umber paving", "Court • approaches | Umber paving"],
    "Waystone": ["Caravan avenues | Waystone", "Inland roads | Waystone", "Five ways | Waystone", "Court • approaches | Waystone"],
    "Chalk coping": ["Caravan avenues | Chalk coping", "Five ways | Chalk coping", "Court • approaches | Chalk coping"],
    "Sun path": ["Caravan avenues | Sun path", "Inland roads | Sun path", "Five ways | Sun path", "Court • approaches | Sun path"],
    "Pale dune plaster": ["Inland roads | Pale dune plaster"],
}
RMAT = {
    "Umber paving": mat_paving("Fleet116 | Road • gutter setts", (0.20, 0.105, 0.065), (0.08, 0.045, 0.03), 0.35),
    "Waystone": mat_paving("Fleet116 | Road • waystone flags", (0.58, 0.38, 0.23), (0.22, 0.14, 0.09), 1.1, wear=0.35),
    "Chalk coping": mat_paving("Fleet116 | Road • chalk kerb", (0.86, 0.72, 0.52), (0.4, 0.3, 0.2), 0.8, wear=0.15, rough=0.7),
    "Sun path": mat_paving("Fleet116 | Road • sun path inlay", (0.92, 0.64, 0.27), (0.45, 0.28, 0.12), 0.6, wear=0.2, rough=0.6),
    "Pale dune plaster": mat_paving("Fleet116 | Road • pale flags", (0.8, 0.62, 0.42), (0.35, 0.24, 0.15), 1.1, wear=0.3),
}
# heights in BU: gutter 0.05 (7.5 cm), lanes 0.08 (12 cm), inlay 0.085, kerbs 0.2 (30 cm)
THICK = {"Umber paving": 0.05, "Waystone": 0.08, "Pale dune plaster": 0.082, "Sun path": 0.086, "Chalk coping": 0.2}
road_report = []
for layer, names in ROAD_OBJS.items():
    for n in names:
        o = bpy.data.objects.get(n)
        if not o: road_report.append("missing " + n); continue
        if o.data.users > 1:
            o.data = o.data.copy()
        for i in range(len(o.data.materials)):
            o.data.materials[i] = RMAT[layer]
        md = o.modifiers.new("Fleet116 road thickness", 'SOLIDIFY')
        md.thickness = THICK[layer]; md.offset = 1.0; md.use_even_offset = True
        md.use_rim = True
        road_report.append(f"{n}: {layer} -> {RMAT[layer].name}, +{THICK[layer]*1.5*100:.0f} cm")
print("\n".join(road_report))

# ================================================================ PEOPLE
def make_figure_bm(variant, nslots):
    """Robed figure ~1.8 m (1.2 BU). slot 0 robe, slot 1 accent (mantle/hood/sash), last slot dark (face, boots, staff)."""
    r = random.Random(variant*7 + 3)
    bm = bmesh.new()
    robe, accent, dark = 0, (1 if nslots > 2 else 0), nslots - 1
    hood_up = variant % 3 != 1
    cape = variant % 2 == 0
    pack = variant in (1, 4, 8)
    staff = variant in (3, 6)
    sx = 1.0; sy = 0.72        # shoulders wide in X, slimmer front-to-back in Y
    prof = [(0.0, 0.205), (0.08, 0.2), (0.35, 0.17), (0.6, 0.145), (0.8, 0.165), (0.93, 0.19), (0.99, 0.15), (1.03, 0.07)]
    flare = r.uniform(0.9, 1.1)
    segs = 10
    def ring(z, rad, cx=0, cy=0):
        return [Vector((cx + math.cos(i/segs*2*math.pi)*rad*sx, cy + math.sin(i/segs*2*math.pi)*rad*sy, z)) for i in range(segs)]
    rings = []
    for z, rad in prof:
        rad *= flare if z < 0.4 else 1.0
        rings.append([bm.verts.new(p) for p in ring(z, rad)])
    def quad_loft(rs, mat, cap_bottom=True, cap_top=True):
        for a, b in zip(rs[:-1], rs[1:]):
            n = len(a)
            for i in range(n):
                f = bm.faces.new([a[i], a[(i+1) % n], b[(i+1) % n], b[i]]); f.material_index = mat; f.smooth = True
        if cap_bottom:
            f = bm.faces.new(list(reversed(rs[0]))); f.material_index = dark
        if cap_top:
            f = bm.faces.new(rs[-1]); f.material_index = mat
    quad_loft(rings, robe)
    # sash
    sash = [[bm.verts.new(p) for p in ring(z, 0.152)] for z in (0.57, 0.64)]
    quad_loft(sash, accent, cap_bottom=False, cap_top=False)
    # head
    hv = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.085)["verts"]
    bmesh.ops.translate(bm, vec=Vector((0, 0, 1.1)), verts=hv)
    for f in {f for v in hv for f in v.link_faces}: f.material_index = dark if hood_up else accent; f.smooth = True
    if hood_up:
        hood = [[bm.verts.new(p) for p in ring(z, rad, cy=0.01)] for z, rad in ((0.97, 0.15), (1.07, 0.125), (1.16, 0.1), (1.21, 0.05))]
        quad_loft(hood, accent, cap_bottom=False, cap_top=True)
        # face opening: dark slit at the front
        fv = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        bmesh.ops.scale(bm, vec=Vector((0.1, 0.03, 0.09)), verts=fv)
        bmesh.ops.translate(bm, vec=Vector((0, -0.115*1.0, 1.09)), verts=fv)
        for f in {f for v in fv for f in v.link_faces}: f.material_index = dark
    # arms (sleeves), slightly forward, one bent for some variants
    for sgn in (-1, 1):
        bend = (variant + (sgn > 0)) % 3 == 0
        top = Vector((sgn*0.19, 0.0, 0.93)); bot = Vector((sgn*0.22, -0.06 if bend else -0.01, 0.58 if not bend else 0.7))
        av = []
        for t, rad in ((0, 0.06), (1, 0.05)):
            c = top.lerp(bot, t)
            av.append([bm.verts.new(c + Vector((math.cos(i/6*2*math.pi)*rad, math.sin(i/6*2*math.pi)*rad, 0))) for i in range(6)])
        quad_loft(av, accent if cape else robe, cap_bottom=True, cap_top=False)
    if cape:
        cv = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        bmesh.ops.scale(bm, vec=Vector((0.36, 0.035, 0.7)), verts=cv)
        bmesh.ops.translate(bm, vec=Vector((0, 0.15, 0.6)), verts=cv)
        # taper top
        for v in cv:
            if v.co.z > 0.8: v.co.x *= 0.85
            else: v.co.x *= 1.15; v.co.y += 0.03
        for f in {f for v in cv for f in v.link_faces}: f.material_index = accent
    if pack:
        pv = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        bmesh.ops.scale(bm, vec=Vector((0.22, 0.12, 0.3)), verts=pv)
        bmesh.ops.translate(bm, vec=Vector((0, 0.2, 0.78)), verts=pv)
        for f in {f for v in pv for f in v.link_faces}: f.material_index = dark
    if staff:
        sv = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.015, radius2=0.012, depth=1.45)["verts"]
        bmesh.ops.translate(bm, vec=Vector((0.27, -0.06, 0.72)), verts=sv)
        for f in {f for v in sv for f in v.link_faces}: f.material_index = dark
    # boots
    for sgn in (-1, 1):
        bv = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        bmesh.ops.scale(bm, vec=Vector((0.08, 0.14, 0.05)), verts=bv)
        bmesh.ops.translate(bm, vec=Vector((sgn*0.07, -0.08, 0.025)), verts=bv)
        for f in {f for v in bv for f in v.link_faces}: f.material_index = dark
    s = r.uniform(0.95, 1.04)
    bmesh.ops.scale(bm, vec=Vector((s, s, s)), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

people_report = []
for i in range(10):
    o = bpy.data.objects.get(f"Pilgrim {i:02d}")
    if not o: people_report.append(f"Pilgrim {i:02d} missing"); continue
    old = o.data
    # which way does the old figure face? dark slot centroid above shoulders
    ys = [old.vertices[v].co.y for f in old.polygons if f.material_index == len(old.materials)-1 for v in f.vertices if old.vertices[v].co.z > 0.95]
    front = -1 if (sum(ys)/len(ys) if ys else -1) < 0 else 1
    bm = make_figure_bm(i, len(old.materials))
    if front > 0:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi, 3, 'Z'))
    new = bpy.data.meshes.new(f"Pilgrim {i:02d} • 1.16")
    bm.to_mesh(new); bm.free()
    for m in old.materials: new.materials.append(m)
    users = [ob for ob in bpy.data.objects if ob.data == old]
    for ob in users: ob.data = new
    old.use_fake_user = True   # keep the original shapes in the file for comparison
    people_report.append(f"Pilgrim {i:02d}: {len(old.polygons)} -> {len(new.polygons)} faces, front {'-Y' if front < 0 else '+Y'}, {len(users)} objects")
print("\n".join(people_report))

# ================================================================ GUILD BULK CARRIER 2
def make_guild_carrier(name):
    k = Kit(name, [])
    L = 400.0*M*1.0   # 400 m hull -> 267 BU
    L = 267.0
    R = 34.0          # BU radius
    zc = 62.0
    n = 36
    def rad(t):
        if t < 0.12: return R*(0.35 + 0.65*math.sin(t/0.12*math.pi/2))
        if t > 0.9: return R*(1.0 - 0.25*(t - 0.9)/0.1)
        return R
    rings = []
    for j in range(n + 1):
        t = j/n; y = L/2 - t*L; rr = rad(t)
        ring = []
        for i in range(8):
            a = (i + 0.5)/8*2*math.pi
            ring.append(Vector((math.cos(a)*rr, y, zc + math.sin(a)*rr*0.72)))
        rings.append(ring)
    k.loft("gnhull", rings, smooth=False)
    # bronze rib bands every 1/12 of length
    for j in range(1, 12):
        t = j/12; y = L/2 - t*L; rr = rad(t)*1.04
        ring1 = [Vector((math.cos((i+0.5)/8*2*math.pi)*rr, y + 1.2, zc + math.sin((i+0.5)/8*2*math.pi)*rr*0.72)) for i in range(8)]
        ring2 = [p + Vector((0, -2.4, 0)) for p in ring1]
        k.loft("gnbronze", [ring1, ring2], smooth=False)
    # command blister and lit slit
    k.sphere("gnhull", (0, L/2 - 36, zc + R*0.62), 15, scale=(1, 1.8, 0.55), segs=16, rings=8)
    k.box("ice", (0, L/2 - 12, zc + R*0.62 + 2), (20, 1.2, 1.2), rot=(0.5, 0, 0))
    for sgn in (-1, 1):
        k.box("ice", (sgn*9, L/2 - 30, zc + R*0.62 + 3), (0.8, 28, 0.8))
    # cargo pods slung on both flanks, 6 per side
    for sgn in (-1, 1):
        for i in range(6):
            y = L/2 - 60 - i*30
            k.box("gnpod", (sgn*(R + 9), y, zc - 12), (17, 26, 22), bevel=1.2)
            k.box("gnbronze", (sgn*(R + 9), y, zc - 12), (17.6, 2.0, 22.6))
            k.box("steel", (sgn*(R + 1), y, zc - 6), (6, 6, 6))          # pod clamp
            k.box("lamp", (sgn*(R + 17.8), y + 10, zc - 3), (0.6, 2.0, 0.8))
    # spine: dorsal keel with masts
    k.box("gnbronze", (0, -10, zc + R*0.72 + 2), (5, L*0.62, 4), bevel=0.8)
    for i in range(5):
        k.cyl("steel", (0, 40 - i*40, zc + R*0.72 + 12), 0.5, 18, segs=6)
        k.box("ice", (0, 40 - i*40, zc + R*0.72 + 21.5), (1.5, 1.5, 1.5))
    # engine block: four drives with glowing throats
    for sx_ in (-1, 1):
        for sz in (-1, 1):
            c = (sx_*16, -L/2 - 6, zc + sz*11)
            k.cyl("gnhull", c, 10, 26, axis='Y', segs=16)
            k.cyl("gnbronze", (c[0], c[1] - 13.5, c[2]), 11, 3, axis='Y', segs=16)
            k.cyl("lamp", (c[0], c[1] - 15.2, c[2]), 7.5, 0.5, axis='Y', segs=16)
    # landing legs: six struts with pads
    for sgn in (-1, 1):
        for y in (L/2 - 50, 0, -L/2 + 50):
            top = Vector((sgn*R*0.6, y, zc - R*0.55)); foot = Vector((sgn*(R + 4), y, 2.5))
            mid = (top + foot)/2; d = foot - top
            ang = math.atan2(d.x, -d.z)
            k.box("steel", mid, (4, 5, d.length), rot=(0, ang, 0))
            k.cyl("gnbronze", (foot.x, foot.y, 1.2), 7, 2.4, segs=12)
            k.box("hazard", (foot.x, foot.y, 2.6), (8, 1.0, 0.4))
    # belly cargo ramp (lowered) and light strip
    k.box("steel", (0, L/2 - 110, 22), (18, 40, 1.5), rot=(0.38, 0, 0))
    k.box("lamp", (0, L/2 - 110, zc - R*0.72 - 0.5), (1, 100, 0.6))
    return k

gsrc = source(make_guild_carrier("Guild bulk carrier 2"), 140)
guild_report = []
for gid in ("0", "3"):
    parts = [o for o in bpy.data.objects if o.name.startswith(f"Guild | {gid} | ")]
    if not parts: continue
    xs = [ (o.matrix_world @ Vector(v)) for o in parts for v in o.bound_box]
    cx = (min(p.x for p in xs) + max(p.x for p in xs))/2; cy = (min(p.y for p in xs) + max(p.y for p in xs))/2
    dx = max(p.x for p in xs) - min(p.x for p in xs); dy = max(p.y for p in xs) - min(p.y for p in xs)
    yaw = 0.0 if dy >= dx else math.pi/2
    for o in parts:
        o.hide_render = True; o.hide_viewport = True
    place("Guild bulk carrier 2", (cx, cy, 0), yaw, parent=GUILD, label=f"Guild bulk carrier 2 • berth {gid}")
    guild_report.append(f"Guild {gid}: old {len(parts)} parts hidden (kept), new carrier at ({cx:.0f},{cy:.0f}) yaw {math.degrees(yaw):.0f}")
print("\n".join(guild_report))

# ================================================================ OVOID DETAILING
hull = bpy.data.objects.get("Carrier | Pressure hull")
ov_report = []
if hull:
    mw = hull.matrix_world
    pts = [mw @ v.co for v in hull.data.vertices]
    cx = sum(p.x for p in pts)/len(pts); cy = sum(p.y for p in pts)/len(pts)
    zmin = min(p.z for p in pts); zmax = max(p.z for p in pts)
    # radial profile
    bins = 60; prof = [0.0]*(bins + 1)
    for p in pts:
        b = int((p.z - zmin)/(zmax - zmin)*bins)
        prof[b] = max(prof[b], math.hypot(p.x - cx, p.y - cy))
    for b in range(1, bins):  # fill gaps
        if prof[b] == 0: prof[b] = (prof[b-1] + prof[b+1])/2
    def R_at(z):
        t = (z - zmin)/(zmax - zmin)*bins; i = max(0, min(bins - 1, int(t))); f = t - i
        return prof[i]*(1 - f) + prof[i+1]*f
    k = Kit("Ovoid detail", [])
    # hull material swap (copy-file only): panelled cream / limestone / dark
    ovm = [mat_panels("Fleet116 | Ovoid panels cream", (0.80, 0.66, 0.48), tile=14.0, metal=0.05),
           mat_panels("Fleet116 | Ovoid panels limestone", (0.62, 0.50, 0.36), tile=14.0, metal=0.05),
           mat_panels("Fleet116 | Ovoid panels dark", (0.06, 0.055, 0.06), tile=10.0, metal=0.3)]
    for i in range(min(3, len(hull.data.materials))):
        hull.data.materials[i] = ovm[i]
    # 24 meridian ribs as raised strips
    zs = [zmin + 40 + (zmax - zmin - 60)*j/40 for j in range(41)]
    for m_ in range(24):
        a = m_/24*2*math.pi + math.pi/24
        ca, sa = math.cos(a), math.sin(a)
        rings = []
        for z in zs:
            rr = R_at(z) + 1.2
            c = Vector((cx + ca*rr, cy + sa*rr, z))
            t = Vector((-sa, ca, 0))
            rings.append([c - t*2.2, c + t*2.2, c + t*2.2 + Vector((ca, sa, 0))*2.0, c - t*2.2 + Vector((ca, sa, 0))*2.0])
        k.loft("gnbronze", rings, smooth=False)
    # find widest z for the port band
    zw = max(range(len(prof)), key=lambda b: prof[b]); zw = zmin + zw/bins*(zmax - zmin)
    for z_off, key in ((24, "ice"), (-30, "lamp")):
        z = zw + z_off; rr = R_at(z) + 0.6
        for i in range(120):
            a = i/120*2*math.pi
            k.box(key, (cx + math.cos(a)*rr, cy + math.sin(a)*rr, z), (1.0, 5.0, 2.2), rot=(0, 0, a))
    # cargo hatches on the lower hull: six large dark doors with bronze frames
    for i in range(6):
        a = i/6*2*math.pi
        z = zmin + (zmax - zmin)*0.22; rr = R_at(z) + 0.8
        k.box("steel", (cx + math.cos(a)*rr, cy + math.sin(a)*rr, z), (2.0, 60, 44), rot=(0, 0, a))
        k.box("gnbronze", (cx + math.cos(a)*(rr + 0.6), cy + math.sin(a)*(rr + 0.6), z + 23), (2.0, 64, 3), rot=(0, 0, a))
        k.box("hazard", (cx + math.cos(a)*(rr + 0.6), cy + math.sin(a)*(rr + 0.6), z - 23), (2.0, 64, 2), rot=(0, 0, a))
    # crown: sensor mast, dish ring, beacons
    k.cyl("steel", (cx, cy, zmax + 30), 3, 60, segs=12)
    k.cyl("gnbronze", (cx, cy, zmax + 18), 26, 3, segs=32)
    for i in range(8):
        a = i/8*2*math.pi
        k.cyl("steel", (cx + math.cos(a)*22, cy + math.sin(a)*22, zmax + 26), 1.2, 14, segs=6)
        k.box("red", (cx + math.cos(a)*22, cy + math.sin(a)*22, zmax + 33.5), (2, 2, 2))
    k.box("ice", (cx, cy, zmax + 61), (5, 5, 5))
    k.build(OVOID)
    ov_report.append(f"Ovoid: centre ({cx:.0f},{cy:.0f}) z {zmin:.0f}-{zmax:.0f}, widest at z {zw:.0f} r {max(prof):.0f}; 24 ribs, 240 ports, 6 hatches, crown mast; hull mats -> panels")
print("\n".join(ov_report))

# ================================================================ PLACE TRAFFIC
views = {}
spots = [
    # (search point, kind)
    ((-1960, 4873), "train3"), ((-1500, 4300), "reclaimer"), ((-2600, 5600), "train2"),
    ((1947, 8236), "tanker"), ((2134, 2610), "train3b"), ((-154, 6807), "runners"),
]
traffic_report = []
for p, kind in spots:
    c, d, w = nearest_road("Caravan avenues | Umber paving", p)
    yaw = math.atan2(d.y, d.x)
    side = Vector((-d.y, d.x, 0))
    base = Vector((c.x, c.y, 0.08)) + side*(-3.0)   # keep right of the centre inlay
    if kind == "train3":
        road_train(base, yaw, "Mule tractor ochre", ["Ribbed box trailer ochre", "Tarp flat trailer", "Ribbed box trailer sand"], "Supply train A")
        road_train(base + side*6.0 - d*10, yaw + math.pi, "Mule tractor oxide", ["Tarp flat trailer", "Ribbed box trailer ochre"], "Supply train B")
        place("City runner teal", base + d*14, yaw, label="Runner A")
        views["fleet_road"] = (tuple(base + d*16 + side*-9 + Vector((0, 0, 3.2))), tuple(base - d*6 + Vector((0, 0, 1.2))), 30)
        views["fleet_road_high"] = (tuple(base + d*30 + side*-26 + Vector((0, 0, 22))), tuple(base - d*10), 32)
        views["road_after_low"] = (tuple(base + side*3 + d*-22 + Vector((0, 0, 2.0))), tuple(base + side*3 + d*20 + Vector((0, 0, 0.6))), 24)
    elif kind == "train2":
        road_train(base, yaw, "Mule tractor oxide", ["Ribbed box trailer sand", "Ribbed box trailer ochre"], "Supply train C")
    elif kind == "train3b":
        road_train(base, yaw, "Mule tractor ochre", ["Tarp flat trailer", "Tarp flat trailer", "Ribbed box trailer sand"], "Supply train D")
    elif kind == "reclaimer":
        place("Reclaimer refuse truck", base, yaw, label="Reclaimer 1")
        place("City runner oxide", base - d*12, yaw, label="Runner B")
        views["service_road"] = (tuple(base + d*12 + side*-8 + Vector((0, 0, 2.6))), tuple(base - d*4 + Vector((0, 0, 1.2))), 30)
    elif kind == "tanker":
        place("Water tanker", base, yaw, label="Water tanker 1")
        place("Reclaimer refuse truck", base + side*6 - d*14, yaw + math.pi, label="Reclaimer 2")
        views["tanker_road"] = (tuple(base + d*12 + side*-8 + Vector((0, 0, 2.6))), tuple(base - d*5 + Vector((0, 0, 1.2))), 30)
    elif kind == "runners":
        for j in range(3):
            place(["City runner teal", "City runner oxide", "Water tanker"][j], base - d*(j*9), yaw, label=f"Runner C{j}")
    traffic_report.append(f"{kind}: road point ({c.x:.0f},{c.y:.0f}) width {w*1.5:.0f} m, heading {math.degrees(yaw):.0f}")
print("\n".join(traffic_report))

# guild views reuse before cameras; add a close one on the new carrier
sc["fleet116_views"] = {k: [list(v[0]), list(v[1]), v[2]] for k, v in views.items()}

# hide sources from the view layer (instances still render)
def lc_find(lc, name):
    if lc.collection.name == name: return lc
    for ch in lc.children:
        r = lc_find(ch, name)
        if r: return r
lc = lc_find(bpy.context.view_layer.layer_collection, SRC.name)
if lc: lc.exclude = True

with open(os.path.join(os.path.dirname(__file__) if "__file__" in dir() else os.path.dirname(OUT), "build116_report.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(road_report + people_report + guild_report + ov_report + traffic_report))
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False)
print("SAVED", OUT)
