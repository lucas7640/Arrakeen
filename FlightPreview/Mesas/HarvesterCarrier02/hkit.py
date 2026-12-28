# Shared modelling helpers for harvester v02 and carrier v02. Metres in, 1 Blender unit = 1.5 m. +X bow, +Y port, z up.
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
M = 1 / 1.5
PARTS, ROLES = {}, {}
def B(part, *roles):
    if part not in PARTS: PARTS[part] = bmesh.new(); ROLES[part] = list(roles) or ["hull"]
    return PARTS[part]
def V(b, p): return b.verts.new(Vector(p) * M)
def pl(p, x):
    if x <= p[0][0]: return p[0][1]
    for (x0, v0), (x1, v1) in zip(p[:-1], p[1:]):
        if x <= x1: return v0 + (v1 - v0) * (x - x0) / (x1 - x0)
    return p[-1][1]
def cm(f): return f.calc_center_median() * 1.5
def loft(b, rings, caps=True, mat=0, closed=True):
    """Skin a list of point rings. Returns (rows of side faces, caps)."""
    rs = [[V(b, p) for p in r] for r in rings]; n = len(rs[0]); rows = []
    for r0, r1 in zip(rs[:-1], rs[1:]):
        rows.append([b.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i])) for i in range(n if closed else n - 1)])
    cp = [b.faces.new(list(reversed(rs[0]))), b.faces.new(rs[-1])] if caps else []
    fs = [f for r in rows for f in r] + cp
    for f in fs: f.material_index = mat
    bmesh.ops.recalc_face_normals(b, faces=fs); b.normal_update()
    return rows, cp
def rrect(c, w, h, r, seg=3, nx=1, ny=1):
    c = Vector(c); cor = []; pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        cc = c + Vector((sx * (w / 2 - r), sy * (h / 2 - r), 0))
        cor.append([cc + Vector((r * math.cos(math.radians(a0 + 90 * k / seg)), r * math.sin(math.radians(a0 + 90 * k / seg)), 0)) for k in range(seg + 1)])
    for i, arc in enumerate(cor):
        pts += arc; a, e = arc[-1], cor[(i + 1) % 4][0]; n = nx if i % 2 == 0 else ny
        pts += [a.lerp(e, t / n) for t in range(1, n)]
    return pts
def tower(b, xc, yc, w, h, levels, r=1.0, nx=1, ny=1, mat=0):
    """Upright body: levels are (z, scale[, dx])."""
    return loft(b, [rrect((xc + (l[2] if len(l) > 2 else 0), yc, l[0]), w * l[1], h * l[1], r * l[1], 3, nx, ny) for l in levels], mat=mat)
def box(b, c, hx, hy, hz, mat=0, rot=None):
    c = Vector(c); q = [Vector((sx * hx, sy * hy, sz * hz)) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    vs = [V(b, c + (rot @ p if rot else p)) for p in q]
    fs = [b.faces.new([vs[i] for i in k]) for k in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))]
    for f in fs: f.material_index = mat
    bmesh.ops.recalc_face_normals(b, faces=fs); return fs
def prism(b, y0, y1, poly, mat=0, axis='y'):
    """Extrude an outline along y (outline in x, z) or along x (outline in y, z)."""
    f = (lambda t, p: (p[0], t, p[1])) if axis == 'y' else (lambda t, p: (t, p[0], p[1]))
    return loft(b, [[f(t, p) for p in poly] for t in (y0, y1)], mat=mat)
def lathe_y(b, x, z, prof, n=20, mat=0):
    """Solid of revolution about a y axis. prof is (y, radius) with closed ends."""
    return loft(b, [[(x + r * math.cos(2 * math.pi * k / n), y, z + r * math.sin(2 * math.pi * k / n)) for k in range(n)] for y, r in prof], mat=mat)
def tube(b, p0, p1, r, n=10, mat=0, r1=None):
    p0, p1 = Vector(p0), Vector(p1); q = (p1 - p0).to_track_quat('Z', 'Y')
    return loft(b, [[p + q @ Vector((rr * math.cos(2 * math.pi * k / n), rr * math.sin(2 * math.pi * k / n), 0)) for k in range(n)] for p, rr in ((p0, r), (p1, r if r1 is None else r1))], mat=mat)
def sink(b, faces, rim, depth, mat=None, region=False, wall=None):
    """Framed recess: inset by rim, then push in by depth (metres)."""
    faces = [f for f in faces if f.is_valid]
    if not faces: return []
    if region:
        bmesh.ops.inset_region(b, faces=faces, thickness=rim * M, depth=0, use_even_offset=True)
        r = bmesh.ops.inset_region(b, faces=faces, thickness=0, depth=-depth * M, use_even_offset=True)
    else:
        bmesh.ops.inset_individual(b, faces=faces, thickness=rim * M, depth=0, use_even_offset=True)
        r = bmesh.ops.inset_individual(b, faces=faces, thickness=0.01 * M, depth=-depth * M, use_even_offset=True)
    if wall is not None:
        for f in r["faces"]: f.material_index = wall
    if mat is not None:
        for f in faces: f.material_index = mat
    b.normal_update(); return faces
def rail(b, pts, h=1.1, step=2.2, mat=0):
    pts = [Vector(p) for p in pts]
    for a, e in zip(pts[:-1], pts[1:]):
        n = max(1, round((e - a).length / step))
        for k in range(n + 1): p = a.lerp(e, k / n); tube(b, p - Vector((0, 0, .15)), p + Vector((0, 0, h)), .06, 5, mat)
        for z in (.55, h): tube(b, a + Vector((0, 0, z)), e + Vector((0, 0, z)), .05, 5, mat)
def ladder(b, p0, p1, out, w=.7, mat=0):
    p0, p1, out = Vector(p0), Vector(p1), Vector(out); up = (p1 - p0).normalized(); sd = up.cross(out).normalized() * w / 2
    for s in (-1, 1): tube(b, p0 + sd * s, p1 + sd * s, .07, 5, mat)
    n = int((p1 - p0).length / .6)
    for k in range(1, n): p = p0.lerp(p1, k / n); tube(b, p - sd, p + sd, .045, 5, mat)
    for t in (.12, .88):
        for s in (-1, 1): p = p0.lerp(p1, t) + sd * s; tube(b, p, p - out * .7, .06, 5, mat)
# ---------------------------------------------------------------- checks
def islands(b):
    b.faces.index_update(); seen = set(); out = []
    for f in b.faces:
        if f.index in seen: continue
        st, isl = [f], []; seen.add(f.index)
        while st:
            g = st.pop(); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        out.append(isl)
    return out
def itree(isl):
    idx = {}; polys = [[idx.setdefault(v, len(idx)) for v in f.verts] for f in isl]; co = [None] * len(idx)
    for v, k in idx.items(): co[k] = v.co.copy()
    lo = [min(c[i] for c in co) for i in range(3)]; hi = [max(c[i] for c in co) for i in range(3)]
    return BVHTree.FromPolygons(co, polys, epsilon=.004), lo, hi, len(isl)
def loose(groups):
    """groups: {name: bmesh}. Joins every touching piece; returns the pieces that hang on nothing."""
    P = [(n,) + itree(i) for n, b in groups.items() for i in islands(b)]; par = list(range(len(P)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    order = sorted(range(len(P)), key=lambda i: P[i][2][0])
    for a, i in enumerate(order):
        for j in order[a + 1:]:
            if P[j][2][0] > P[i][3][0] + .01: break
            if root(i) == root(j) or any(P[j][2][k] > P[i][3][k] + .01 or P[i][2][k] > P[j][3][k] + .01 for k in (1, 2)): continue
            if P[i][1].overlap(P[j][1]): par[root(i)] = root(j)
    cl = {}
    for i in range(len(P)): cl.setdefault(root(i), []).append(i)
    big = max(cl.values(), key=lambda c: sum(P[i][4] for i in c))
    return len(P), [(P[i][0], [round(v * 1.5, 1) for v in P[i][2]], [round(v * 1.5, 1) for v in P[i][3]]) for c in cl.values() if c is not big for i in c]
def report(name, b):
    vs = [v.co * 1.5 for v in b.verts]; lo = [round(min(p[i] for p in vs), 1) for i in range(3)]; hi = [round(max(p[i] for p in vs), 1) for i in range(3)]
    return f"[{name}] tris {sum(len(f.verts) - 2 for f in b.faces)}, open edges {sum(1 for e in b.edges if not e.is_manifold)}, flat faces {sum(1 for f in b.faces if f.calc_area() * 2.25 < 1e-5)}, box {lo} {hi}"
# ---------------------------------------------------------------- placeholder colours
COL = {"hull": (150, 142, 128), "dark": (44, 42, 42), "orange": (168, 84, 40), "panel": (112, 106, 98), "steel": (74, 72, 70), "gold": (176, 138, 72),
       "glass": (52, 34, 20), "lamp": (255, 170, 90), "sand": (171, 128, 92), "field": (60, 66, 74)}
def rolemat(tag, r):
    n = f"{tag} | {r}"; m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    c = tuple((u / 255 / 12.92 if u / 255 <= .04045 else ((u / 255 + .055) / 1.055) ** 2.4) for u in COL[r]); bs.inputs["Base Color"].default_value = (*c, 1)
    bs.inputs["Roughness"].default_value = .25 if r == "glass" else .6; bs.inputs["Metallic"].default_value = .4 if r in ("steel", "gold") else 0
    if r in ("glass", "lamp"): bs.inputs["Emission Color"].default_value = (1, .55, .25, 1); bs.inputs["Emission Strength"].default_value = 3 if r == "lamp" else .8
    m.diffuse_color = (*c, 1); return m
def emit(tag, col, parent, names, angle=28):
    out = {}
    for n in names:
        b = PARTS[n]; b.normal_update(); me = bpy.data.meshes.new(f"{tag} | {n}"); b.to_mesh(me)
        for r in ROLES[n]: me.materials.append(rolemat(tag, r))
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(angle))
        o = bpy.data.objects.new(me.name, me); col.objects.link(o); o.parent = parent; out[n] = o
    return out
