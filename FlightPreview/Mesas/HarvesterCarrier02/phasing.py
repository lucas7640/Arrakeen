# Looks for parts that phase through each other. blender -b --factory-startup --python-exit-code 1 --python phasing.py -- carrier_v08.py carrier|harvester harvester_v07.py
# 1 pierced: an edge of one piece goes in one side of another piece and out the other, sticking out more than 4 cm on both sides. Printed: place, (length inside, sticking out). 2 flicker: two faces in the same plane, facing the same way. 3 crew or furniture outside the cabin shell.
import sys, os
HERE = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--python") + 1])); A = sys.argv[sys.argv.index("--") + 1:]
run = lambda n: compile(open(os.path.join(HERE, n), encoding="utf-8-sig").read(), n, "exec")
exec(run("hkit.py")); exec(run(A[2])); exec(run(A[0]))
NAMES = CARR_PARTS if A[1] == "carrier" else HARV_PARTS
if A[1] == "harvester":                                           # put tracks and sifters where they really are
    for n, at_ in (("Track unit", [(TRACK_X[1], TRACK_Y, 0)]), ("Sifter", [SIEVE_AT[0]])): bmesh.ops.translate(PARTS[n], verts=PARTS[n].verts, vec=Vector((*at_[0], 0)[:3]) * M)
G = [n for n in NAMES if n != "Cables"]
P = []
for n in G:
    for i in islands(PARTS[n]):
        _, lo, hi, k = itree(i); idx = {v: q for q, v in enumerate({v for f in i for v in f.verts})}      # exact tree: a tree with epsilon gives wrong ray hits
        P.append((n, i, BVHTree.FromPolygons([v.co.copy() for v in idx], [[idx[v] for v in f.verts] for f in i]), lo, hi))
order = sorted(range(len(P)), key=lambda i: P[i][3][0]); pierced, flick = {}, {}
def edges(i): return {e for f in P[i][1] for e in f.edges}
def through(i, j):
    for e in edges(i):
        a, b = e.verts[0].co, e.verts[1].co; L = (b - a).length
        if L < 1e-5: continue
        d = (b - a) / L; h = P[j][2].ray_cast(a, d, L)
        if h[0] is None: continue
        g = P[j][2].ray_cast(h[0] + d * .003, d, L - h[3] - .003)
        if g[0] is not None and h[1].dot(d) < -.05 and g[1].dot(d) > .05:
            out = min(h[3], L - (g[0] - a).length) * 1.5          # how far it sticks out on the shorter side
            if out > .04: return h[0].lerp(g[0], .5) * 1.5, (round((g[0] - h[0]).length * 1.5, 2), round(out, 2))
def coplanar(i, j):
    for f in P[i][1]:
        c = f.calc_center_median(); h = P[j][2].find_nearest(c, .004)
        if h[0] is not None and h[1].dot(f.normal) > .9995 and f.calc_area() * 2.25 > .01: return c * 1.5
for x, i in enumerate(order):
    for j in order[x + 1:]:
        if P[j][3][0] > P[i][4][0]: break
        if any(P[j][3][k] > P[i][4][k] or P[i][3][k] > P[j][4][k] for k in (1, 2)): continue
        for a, b in ((i, j), (j, i)):
            r = through(a, b)
            if r: pierced.setdefault((P[a][0], P[b][0]), []).append(([round(v, 1) for v in r[0]], r[1]))
            r = coplanar(a, b)
            if r: flick.setdefault((P[a][0], P[b][0]), []).append([round(v, 1) for v in r])
print("PIECES", len(P))
for k, v in sorted(pierced.items()): print("PIERCED", k, len(v), v[:7])
for k, v in sorted(flick.items()): print("FLICKER", k, len(v), v[:7])
if "Cockpit interior" in G:
    sh_ = max((p for p in P if p[0] == "Pilot cabin"), key=lambda p: len(p[1]))[2]; out = []
    def inside(c):
        n = 0; o = c.copy(); d = Vector((.013, .021, 1)).normalized()
        while n < 20:
            h = sh_.ray_cast(o, d)
            if h[0] is None: break
            n += 1; o = h[0] + d * .0005
        return n % 2 == 1
    for p in P:
        if p[0] == "Cockpit interior":
            q = [v.co for v in {v for f in p[1] for v in f.verts} if not inside(v.co)]
            if q: out.append([round(v * 1.5, 1) for v in q[0]])
    print("INTERIOR OUTSIDE THE SHELL", len(out), out[:12])