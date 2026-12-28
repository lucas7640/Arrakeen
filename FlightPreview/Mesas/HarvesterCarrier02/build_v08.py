# Builds harvester v05 and carrier v05 in one file, checks them, saves OUT.blend. Never overwrites. "check" as second argument saves nothing.
# blender -b --factory-startup --python-exit-code 1 --python build_v08.py -- OUT.blend [check]
import bpy as _blender
if not _blender.app.background:
    raise RuntimeError('Run in a fresh background Blender session')

import sys, os
HERE = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--python") + 1])); A = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(A[0]); CHECK = "check" in A[1:]
if os.path.exists(OUT) and not CHECK: raise SystemExit("Refusing to overwrite " + OUT)
run = lambda n: compile(open(os.path.join(HERE, n), encoding="utf-8-sig").read(), n, "exec")
exec(run("hkit.py")); bpy.ops.wm.read_factory_settings(use_empty=True); exec(run("harvester_v05.py")); exec(run("carrier_v05.py"))
rep = ["Spice harvester v05 and carrier v05: checks (metres)"] + [report(n, b) for n, b in PARTS.items()]
def moved(b, x=0, y=0, z=0): k = b.copy(); bmesh.ops.translate(k, verts=k.verts, vec=Vector((x, y, z)) * M); return k
H = {n: PARTS[n] for n in HARV_PARTS if n not in ("Track unit", "Sifter")}
for tx in TRACK_X:
    for s in (-1, 1): H[f"Track unit {tx} {s}"] = moved(PARTS["Track unit"], tx, s * TRACK_Y)
for k, p in enumerate(SIEVE_AT): H[f"Sifter {k + 1}"] = moved(PARTS["Sifter"], *p)
C = {n: PARTS[n] for n in CARR_PARTS if n != "Cables"}
n, bad = loose(H); rep.append(f"harvester: {n} pieces, loose {len(bad)} {bad[:12]}")
n, bad = loose(C); rep.append(f"carrier: {n} pieces, loose {len(bad)} {bad[:12]}")
n, bad = loose({**H, "Clamps": PARTS["Clamps"]}); rep.append(f"harvester with clamps on: {n} pieces, loose {len(bad)} {bad[:12]}")
T = lambda b: BVHTree.FromBMesh(b)
F0 = T(PARTS["Clamps"]); rep.append(f"clamps touch the harvester at: { {k: len(F0.overlap(T(b))) for k, b in H.items() if F0.overlap(T(b))} }")
CT = {k: T(b) for k, b in C.items()}
for lab, z in (("docked", DOCK_Z), ("lowered", LOWER_Z)):
    hit = {}
    for k, b in list(H.items()) + [("Clamps", PARTS["Clamps"])]:
        q = T(moved(b, z=z)); hit.update({(k, m): len(q.overlap(t)) for m, t in CT.items() if q.overlap(t)})
    rep.append(f"{lab}: harvester and frame against the carrier, hits {hit}")
for lab, z in (("docked", DOCK_Z), ("lowered", LOWER_Z)):                # do the cables reach from the mouths to the clamps?
    q = PARTS["Cables"].copy(); k_ = cable_scale(z)
    for v in q.verts: v.co.z = DRUM_Z * M + v.co.z * k_
    a, b_ = CT["Cable mouths"], T(moved(PARTS["Clamps"], z=z)); I = [itree(i)[0] for i in islands(q)]
    rep.append(f"{lab}: cables in a mouth {sum(1 for i in I if i.overlap(a))} of {len(I)}, on a clamp {sum(1 for i in I if i.overlap(b_))} of {len(I)}, touching anything else { {m: 1 for m, c in CT.items() if m != 'Cable mouths' and T(q).overlap(c)} }")
gap = min(abs(v.co.y) for v in PARTS["Grav lifters"].verts) * 1.5; wide = max(abs(v.co.y) for b in H.values() for v in b.verts) * 1.5
rep.append(f"room between the lifters: {2 * gap:.1f} m, harvester {2 * wide:.1f} m wide, so {gap - wide:.1f} m free on each side")
TK = [k for k in H if k.startswith("Track unit")]; hit = {}
for k in TK:
    q = T(H[k])
    for m, b in H.items():
        if m != k and m != "Chassis" and q.overlap(T(b)): hit[(k, m)] = len(q.overlap(T(b)))
rep.append(f"track units against everything but their own arms, hits {hit}")
tri = lambda ns: sum(sum(len(f.verts) - 2 for f in PARTS[n].faces) for n in ns)
rep.append(f"triangles stored: harvester {tri(HARV_PARTS)} (shown {tri(HARV_PARTS) + 5 * tri(['Track unit']) + 11 * tri(['Sifter'])}), carrier with frame {tri(CARR_PARTS + FRAME_PARTS)}")
print("\n".join(rep))
if CHECK: raise SystemExit(0)
sc = bpy.context.scene
def group(tag, parts, extra=()):
    col = bpy.data.collections.new(tag); sc.collection.children.link(col); root = bpy.data.objects.new(tag + " | Root", None); col.objects.link(root); return col, root, emit(tag, col, root, parts)
hcol, hroot, hob = group("Spice harvester v05", HARV_PARTS)
t = hob["Track unit"]; k = 0
for tx in TRACK_X:
    for s in (-1, 1):
        o = t if k == 0 else t.copy(); k += 1
        if o is not t: hcol.objects.link(o)
        o.name = f"Spice harvester v05 | Track unit {k}"; o.location = Vector((tx, s * TRACK_Y, 0)) * M
for k, p in enumerate(SIEVE_AT):
    o = hob["Sifter"] if k == 0 else hob["Sifter"].copy()
    if k: hcol.objects.link(o)
    o.name = f"Spice harvester v05 | Sifter {k + 1}"; o.location = Vector(p) * M
ccol, croot, cob = group("Harvester carrier v05", CARR_PARTS)
load = bpy.data.objects.new("Harvester carrier v05 | Load (moves the lifting frame)", None); ccol.objects.link(load); load.parent = croot
emit("Harvester carrier v05", ccol, load, FRAME_PARTS); cab = cob["Cables"]; cab.location.z = DRUM_Z * M
croot["docked_z"], croot["lowered_z"], croot["frame_top"] = DOCK_Z, LOWER_Z, FRAME_TOP
croot["cable_top"], croot["clamp_at"] = DRUM_Z, CLAMP_AT; croot["city_note"] = "Same origin and turn as carrier v01 (child of 'Tern • control', -90 deg about Z). Harvester v05 root goes on the two 'Collector' controls, also turned -90 deg about Z."
hroot.location.z = load.location.z = LOWER_Z * M; cab.scale.z = cable_scale(LOWER_Z)
open(os.path.splitext(OUT)[0] + "_checks.txt", "w", encoding="utf-8").write("\n".join(rep))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("SAVED", OUT)
