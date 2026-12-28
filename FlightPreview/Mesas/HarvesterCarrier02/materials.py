# Procedural materials for the harvester and carrier. Save to a new file.
# Same family as carrier v01: sun-worn gray hull, harvest orange, dark steel, dust thickening toward the ground. No image textures.
# blender -b --factory-startup CLAY.blend --python-exit-code 1 --python materials.py -- OUT.blend
import bpy, sys, os
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(OUT): raise SystemExit("Refusing to overwrite " + OUT)
lin = lambda c: tuple((u / 255 / 12.92 if u / 255 <= .04045 else ((u / 255 + .055) / 1.055) ** 2.4) for u in c)
DUST = (186, 146, 104)
def mat(m, rgb, rough=.55, metal=0.0, low=(0, 1), dust=.4, top=.3, wear=.0, bare=(96, 90, 84), streak=.0, vary=.05, emit=None, coat=0.0):
    """low = heights in metres (full dust, no dust); top = dust lying on upward faces; wear = share of paint rubbed off; streak = dark runs down the sides."""
    m.use_nodes = True; nt = m.node_tree; nd = nt.nodes
    for n in list(nd): nd.remove(n)
    L = nt.links.new; out = nd.new("ShaderNodeOutputMaterial"); bs = nd.new("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0]); tc = nd.new("ShaderNodeTexCoord").outputs["Object"]
    def ramp(v, a, b, c, d, smooth=True):
        n = nd.new("ShaderNodeMapRange"); n.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'; L(v, n.inputs[0])
        for k, q in zip((1, 2, 3, 4), (a, b, c, d)): n.inputs[k].default_value = q
        return n.outputs[0]
    def op(kind, a, b):
        n = nd.new("ShaderNodeMath"); n.operation = kind
        for k, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: L(v, n.inputs[k])
        return n.outputs[0]
    def noise(scale, s=(1, 1, 1), detail=3):
        mp = nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = s; L(tc, mp.inputs[0]); nz = nd.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail; L(mp.outputs[0], nz.inputs[0]); return nz.outputs[0]
    def mix(f, a, b):
        n = nd.new("ShaderNodeMix"); n.data_type = 'RGBA'
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            elif isinstance(v, tuple): n.inputs[i].default_value = (*lin(v), 1)
            else: L(v, n.inputs[i])
        return n.outputs[2]
    geo = nd.new("ShaderNodeNewGeometry"); hs = nd.new("ShaderNodeHueSaturation"); hs.inputs["Color"].default_value = (*lin(rgb), 1)
    L(op('MULTIPLY', ramp(geo.outputs["Random Per Island"], 0, 1, 1 - vary, 1 + vary, False), ramp(noise(.09), .3, .7, .93, 1.06)), hs.inputs["Value"]); col = hs.outputs[0]
    nrm = nd.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], nrm.inputs[0]); pos = nd.new("ShaderNodeSeparateXYZ"); L(tc, pos.inputs[0])
    rg = rough; mt = metal
    if wear:                                                      # small chips, gathered in a few places
        w = op('MULTIPLY', op('MULTIPLY', ramp(noise(2.6, detail=6), .60, .64, 0, 1), ramp(noise(.3), .5, .62, 0, 1)), wear); col = mix(w, col, bare); mt = ramp(w, 0, 1, metal, .5, False)
    if streak:                                                    # runs: noise stretched down the wall, only on steep faces
        side = ramp(nrm.outputs[2], .45, .15, 0, 1); r = op('MULTIPLY', ramp(noise(.9, (1, 1, .06), 2), .52, .72, 0, 1), side); col = mix(op('MULTIPLY', r, streak), col, (62, 50, 40))
    zm = op('MULTIPLY', pos.outputs[2], 1.5); d = op('MULTIPLY', ramp(zm, low[0], low[1], 1, 0), ramp(noise(.35, detail=2), .3, .7, .6, 1))
    t = op('MULTIPLY', op('MULTIPLY', ramp(nrm.outputs[2], .55, .97, 0, 1), ramp(noise(.22, detail=4), .35, .65, .45, 1)), top)
    d = op('MAXIMUM', op('MULTIPLY', d, dust), t); col = mix(d, col, DUST)
    L(col, bs.inputs["Base Color"]); L(ramp(d, 0, .8, rough, .92, False), bs.inputs["Roughness"])
    if isinstance(mt, (int, float)): L(ramp(d, 0, .7, mt, mt * .1, False), bs.inputs["Metallic"])
    else: L(op('MULTIPLY', mt, ramp(d, 0, .7, 1, .1, False)), bs.inputs["Metallic"])
    if emit: bs.inputs["Emission Color"].default_value = (*emit[0], 1); L(op('MULTIPLY', ramp(noise(.5, detail=1), .40, .60, .12, 1), emit[1]) if rgb[0] < 60 and rgb[2] < 26 else op('MULTIPLY', 1.0, emit[1]), bs.inputs["Emission Strength"])      # some windows lit, some dim
    m.diffuse_color = (*lin(rgb), 1)
G, A = (3.0, 13.0), (-13.0, 2.0)                                  # dust heights: harvester stands on the sand, carrier hovers over it
WARM, AMBER = ((1.0, .50, .20), .65), ((1.0, .58, .24), 3.0)
tag = lambda s: next(m.name for m in bpy.data.materials if m.name.startswith(s)).split("|")[0] + "| "      # version comes from the file
H, C = tag("Spice harvester v"), tag("Harvester carrier v")
SPEC = {
    H + "sand":   dict(rgb=(158, 124, 92), rough=.6, low=G, dust=.55, top=.42, wear=.5, streak=.35),
    H + "orange": dict(rgb=(158, 76, 36), rough=.55, low=(2, 12), dust=.5, top=.4, wear=.75, streak=.3),
    H + "panel":  dict(rgb=(104, 94, 84), rough=.55, metal=.2, low=G, dust=.5, top=.4, wear=.3, streak=.25),
    H + "steel":  dict(rgb=(94, 88, 82), rough=.42, metal=.65, low=(0, 9), dust=.6, top=.35, vary=.12),
    H + "dark":   dict(rgb=(38, 35, 33), rough=.7, metal=.1, low=(0, 9), dust=.35, top=.2),
    H + "glass":  dict(rgb=(40, 28, 20), rough=.15, low=(0, 1), dust=0, top=0, vary=.0, emit=WARM),
    H + "lamp":   dict(rgb=(90, 60, 30), rough=.3, low=(0, 1), dust=0, top=0, vary=.0, emit=AMBER),
    C + "hull":   dict(rgb=(146, 137, 122), rough=.55, metal=.08, low=A, dust=.42, top=.28, wear=.35, streak=.32),
    C + "orange": dict(rgb=(164, 80, 38), rough=.55, metal=.05, low=A, dust=.35, top=.3, wear=.65, streak=.25),
    C + "panel":  dict(rgb=(108, 101, 92), rough=.55, metal=.2, low=A, dust=.4, top=.3, wear=.25, streak=.25),
    C + "steel":  dict(rgb=(90, 86, 82), rough=.42, metal=.6, low=A, dust=.3, top=.25, vary=.1),
    C + "dark":   dict(rgb=(42, 39, 38), rough=.7, low=A, dust=.2, top=.15),
    C + "field":  dict(rgb=(40, 44, 50), rough=.3, low=(-99, -98), dust=0, top=0, vary=0, emit=((.72, .84, 1.0), .55)),
    C + "glass":  dict(rgb=(46, 32, 22), rough=.15, low=(-99, -98), dust=0, top=0, vary=0, emit=WARM),
    C + "lamp":   dict(rgb=(90, 60, 30), rough=.3, low=(-99, -98), dust=0, top=0, vary=0, emit=AMBER),
}
if "v02" not in C: SPEC[C + "glass"] = dict(rgb=(30, 27, 26), rough=.12, low=(-99, -98), dust=0, top=0, vary=0, emit=((1.0, .55, .26), .16))      # big cabin panes: dark glass with a calm, even glow
SPEC[C + "glow"] = dict(rgb=(120, 84, 50), rough=.4, low=(-99, -98), dust=0, top=0, vary=0, emit=((1.0, .66, .38), 22.0)); SPEC[C + "screen"] = dict(rgb=(60, 48, 36), rough=.3, low=(-99, -98), dust=0, top=0, vary=0, emit=((1.0, .56, .22), .9))
used = {s.material.name for o in bpy.data.objects if o.type == 'MESH' for s in o.material_slots if s.material}
miss = [n for n in used if n not in SPEC]
if miss: raise SystemExit(f"No colour for {miss}")
for n in sorted(used): mat(bpy.data.materials[n], **SPEC[n])
if C + "glow" in used:                                            # carrier v06 on: see-through cockpit glass, clear with a light tint and real reflections
    m = bpy.data.materials[C + "glass"]; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
    o_, mx, tr, gs, fz, ad = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeLayerWeight"), N("ShaderNodeMapRange")
    gold = "v06" not in C                                         # carrier v07 on: tinted reflective gold
    tr.inputs[0].default_value = (.17, .10, .04, 1) if gold else (.84, .82, .77, 1); gs.inputs["Color"].default_value = (1.0, .66, .27, 1) if gold else (1, 1, 1, 1); gs.inputs["Roughness"].default_value = .05 if gold else .06; fz.inputs["Blend"].default_value = .35; ad.inputs[3].default_value = .5 if gold else .05; ad.inputs[4].default_value = .95 if gold else .75
    L_ = nt.links.new; L_(fz.outputs["Fresnel"], ad.inputs[0]); L_(ad.outputs[0], mx.inputs[0]); L_(tr.outputs[0], mx.inputs[1]); L_(gs.outputs[0], mx.inputs[2]); L_(mx.outputs[0], o_.inputs[0])
    if gold:                                                      # glare: a mirror-sharp reflection plus a wide soft one, and panes that are not perfectly flat
        g2, mg, nz, bp = N("ShaderNodeBsdfGlossy"), N("ShaderNodeMixShader"), N("ShaderNodeTexNoise"), N("ShaderNodeBump")
        g2.inputs["Color"].default_value = (1.0, .60, .24, 1); g2.inputs["Roughness"].default_value = .28; mg.inputs[0].default_value = .3; nz.inputs["Scale"].default_value = .5; nz.inputs["Detail"].default_value = 0; bp.inputs["Strength"].default_value = .12; bp.inputs["Distance"].default_value = .3
        L_(nz.outputs[0], bp.inputs["Height"]); L_(bp.outputs[0], gs.inputs["Normal"]); L_(gs.outputs[0], mg.inputs[1]); L_(g2.outputs[0], mg.inputs[2]); L_(mg.outputs[0], mx.inputs[2])
if C + "glow" in used and "v06" not in C:                         # harvester windows: the same gold, solid because there is no room behind them
    m = bpy.data.materials[H + "glass"]; nt = m.node_tree; nt.nodes.clear(); o_, bs = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(bs.outputs[0], o_.inputs[0])
    bs.inputs["Base Color"].default_value = (.62, .37, .13, 1); bs.inputs["Metallic"].default_value = 1; bs.inputs["Roughness"].default_value = .07; bs.inputs["Emission Color"].default_value = (1, .5, .2, 1); bs.inputs["Emission Strength"].default_value = .04
print("MATERIALS", len(used), "| not used:", [n for n in SPEC if n not in used])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("SAVED", OUT)
