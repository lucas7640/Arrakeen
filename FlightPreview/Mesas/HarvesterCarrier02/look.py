# Clay stills of a built file, nothing saved. Works on v02 files and on the old Carrier_v01.blend (same cameras for before and after).
# blender -b --factory-startup FILE.blend --python-exit-code 1 --python look.py -- OUTDIR WIDTH view view ...
import sys, os
HERE = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--python") + 1])); A = sys.argv[sys.argv.index("--") + 1:]
for n in ("hkit.py", "studio.py"): exec(compile(open(os.path.join(HERE, n), encoding="utf-8-sig").read(), n, "exec"))
OUT, WID, VIEWS = os.path.abspath(A[0]), int(A[1]), A[2:]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; D_ = bpy.data.objects; OLD = "Harvester carrier v01 | Root" in D_
get = lambda e: next(o for o in D_ if o.name.endswith(e))
carrier = [o for o in D_ if o.type == 'MESH' and o.name.startswith("Harvester carrier v0")]
hroot = D_["Harvester (city copy, for fit and scale)"] if OLD else next(o for o in D_ if o.name.startswith("Spice harvester v") and o.name.endswith("| Root"))
harv = [o for o in hroot.children_recursive if o.type == 'MESH']
for o in D_:
    if o.type in ('MESH', 'LIGHT'): o.hide_render = o not in carrier and o not in harv
load, cab = get("(moves the lifting frame)"), get("| Cables")
floor = studio(sc); COLOR = 'color' in VIEWS; VIEWS = [v for v in VIEWS if v != 'color']
if 'sky' in VIEWS:                                                # only mirrors see this: dark blue above, warm bright band at the horizon, so reflective glass has something to reflect
    VIEWS.remove('sky'); nt = sc.world.node_tree; N = nt.nodes.new; L_ = nt.links.new; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); ow = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    tc, sx, rp, b2, lp, mx = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeBackground"), N("ShaderNodeLightPath"), N("ShaderNodeMixShader")
    e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.16, .10, .06, 1); e[1].position = 1; e[1].color = (.10, .16, .28, 1)
    for p, c in ((.47, (.30, .19, .11, 1)), (.505, (1.6, 1.05, .6, 1)), (.60, (.75, .62, .5, 1)), (.75, (.22, .28, .38, 1))): e.new(p).color = c
    mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; L_(tc.outputs["Generated"], sx.inputs[0]); L_(sx.outputs[2], mr.inputs[0]); L_(mr.outputs[0], rp.inputs[0]); L_(rp.outputs[0], b2.inputs[0]); b2.inputs[1].default_value = 1.3
    L_(lp.outputs["Is Glossy Ray"], mx.inputs[0]); L_(bg.outputs[0], mx.inputs[1]); L_(b2.outputs[0], mx.inputs[2]); L_(mx.outputs[0], ow.inputs[0])
if not COLOR: clay(carrier + harv)
DZ, LZ = -29.6, -64.0
V3 = next((o for o in D_ if o.name.startswith("Harvester carrier v0") and o.name.endswith("| Root") and o.name[19:21] >= "03"), None)      # from v03 on the file says where cables and clamps are
if V3: DZ = V3["docked_z"]
def state(z, fl, show=('c', 'h')):
    hroot.location.z = load.location.z = z * M; cab.scale.z = max(.05, ((V3.get("cable_top", 5.4) - (z + V3.get("clamp_at", 27.1))) if V3 else (1.2 - (z + 30.2 - .55))) * M); floor.location.z = (z if fl is None else fl) * M
    for o in carrier: o.hide_render = 'c' not in show
    near = lambda o: 'x' in show and (('Track unit' in o.name and o.location.y < 0) or 'Walkways' in o.name)      # x = the tracks on the near side taken off
    for o in harv: o.hide_render = 'h' not in show or near(o)
V_ = {"lower": (LZ, None, "ch", (190, -176, 6), (0, 0, -25), 44), "carry": (DZ, DZ - 18, "ch", (185, -165, 62), (0, 0, -10), 40), "carry_rear": (DZ, DZ - 18, "ch", (-185, -160, 70), (0, 0, -8), 40),
      "below": (DZ, -400, "ch", (105, -95, -72), (4, 0, -8), 34), "bow": (DZ, DZ - 18, "ch", (128, -62, 34), (34, -4, 6), 44), "yoke": (DZ, DZ - 18, "ch", (60, -96, 62), (18, -18, 8), 42),
      "top": (DZ, DZ - 18, "ch", (0, -1, 320), (0, 0, 0), 62), "side": (DZ, DZ - 18, "ch", (0, -330, 0), (0, 0, -4), 80), "front": (DZ, DZ - 18, "ch", (330, 0, 0), (0, 0, -4), 80),
      "c_frame": (LZ, LZ, "c", (112, -104, 58), (9, 0, 2), 44), "c_carry": (DZ, DZ - 18, "ch", (118, -118, 34), (4, 0, -8), 42), "c_rear": (DZ, DZ - 18, "ch", (-112, -112, 40), (0, 0, -8), 42), "c_low": (LZ, None, "ch", (138, -130, -46), (2, 0, -24), 31),
      "c_under": (DZ, -400, "ch", (110, -92, -78), (0, 0, -4), 40), "c_bow": (DZ, DZ - 18, "ch", (92, -58, 36), (24, -4, 8), 42),
      "d_cabin": (DZ, DZ - 18, "ch", (70, -40, 31), (28, -3, 14), 52), "d_joint": (DZ, DZ - 18, "ch", (52, -84, 24), (20, -31, 5), 50), "d_mid": (LZ, None, "c", (-12, 14, 30), (22, -9, 11), 38), "d_clamp": (LZ, None, "ch", (44, -32, LZ + 36), (22, -9, LZ + 26), 62), "d_mouth": (LZ, -400, "c", (40, -30, -12), (22, -12, 5), 40),
      "d_nose": (DZ, DZ - 18, "ch", (64, -19, 20), (34, -.5, 14.6), 58), "d_crew": (DZ, DZ - 18, "ch", (52, -9, 17), (35, 0, 14.4), 58),
      "h_bridge": (LZ, None, "h", (52, -30, LZ + 31), (18, -1, LZ + 22), 50),
      "e_corner": (DZ, DZ - 18, "ch", (50, -13, 19), (39.6, -4.2, 15.6), 70), "e_port": (DZ, DZ - 18, "ch", (44, 32, 20), (31, 6, 15), 52), "e_roof": (DZ, DZ - 18, "ch", (20, -26, 34), (23, -4, 19.5), 52), "e_back": (DZ, DZ - 18, "ch", (2, -14, 27), (19, -3, 18), 46),
      "e_belly": (LZ, -400, "c", (52, -20, -4), (33, 0, 10.5), 50), "e_wiper": (DZ, DZ - 18, "ch", (52, 5, 13.5), (40, .5, 13.2), 60), "e_orange": (DZ, DZ - 18, "ch", (36, -24, 12), (30, -6.5, 12.5), 60),
      "e_slats": (LZ, None, "h", (32, -44, LZ + 22), (19.5, -16, LZ + 14.5), 58), "e_post": (LZ, None, "h", (38, -24, LZ + 28), (21, -8.5, LZ + 19), 55), "e_stern": (LZ, None, "h", (-52, -40, LZ + 26), (-26, -14, LZ + 15), 50),
      "e_lamp": (LZ, None, "h", (50, -24, LZ + 25), (27, -8, LZ + 16.5), 70), "e_door": (LZ, None, "h", (-64, -20, LZ + 17), (-35.5, -2, LZ + 10), 48),
      "clamp": (LZ, None, "ch", (62, -44, LZ + 44), (22, -7, LZ + 27), 42),
      "h_open": (LZ, None, "hx", (22, -66, LZ + 5.5), (2, 0, LZ + 4.5), 34), "h_scoop": (LZ, -400, "h", (52, -14, LZ - 11), (18, 0, LZ + 3), 38), "h_sieves": (LZ, -400, "hx", (18, -34, LZ - 13), (4, -1, LZ + 3), 34),
      "h_under": (LZ, -400, "h", (74, -30, LZ - 26), (4, 0, LZ + 5), 40), "h_bow": (LZ, None, "h", (72, -30, LZ + 7), (20, -2, LZ + 8), 44), "h_belly": (LZ, -400, "h", (-2, -2, LZ - 130), (-2, 0, LZ), 58), "h_side": (LZ, None, "h", (0, -170, LZ + 14), (0, 0, LZ + 11), 62),
      "h_front": (LZ, None, "h", (88, -78, LZ + 38), (2, 0, LZ + 9), 42), "h_rear": (LZ, None, "h", (-85, -80, LZ + 40), (-2, 0, LZ + 10), 42), "h_head": (LZ, None, "h", (74, -44, LZ + 21), (27, -4, LZ + 9), 42), "h_track": (LZ, None, "h", (14, -62, LZ + 14), (4, -14, LZ + 8), 40)}
fill = D_.new("Underside fill", bpy.data.lights.new("Underside fill", 'SUN')); sc.collection.objects.link(fill); fill.data.energy = 2.6; fill.data.angle = .5; fill.rotation_euler = (-Vector((.5, -.35, -.8))).to_track_quat('-Z', 'Y').to_euler()      # only for views from below
for v in VIEWS:
    z, f, sh, loc, tgt, lens = V_[v]; state(z, f, sh); fill.hide_render = f != -400; floor.hide_render = f == -400; shoot(sc, loc, tgt, lens, os.path.join(OUT, v + ".png"), WID)
