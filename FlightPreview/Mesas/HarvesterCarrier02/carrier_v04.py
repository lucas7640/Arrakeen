# Carrier v04. Two long grav lifters support an open frame and a pilot cabin.
#  - Two long grav lifters, same shape family as v01 and v02, slimmer. No intakes, no exhausts, nothing that turns. Each has two lift fields
#    underneath, centred exactly under a beam end, so the lift goes straight into the beams.
#  - Two deep box beams over the harvester's four lifting posts (x +-22). Deepest in the middle where they bend most, and widest at the
#    lifters where they have to hold the corner. Lifters and beams make one closed frame, so nothing hangs on a neck or a spine.
#  - The gap between the lifters is wider than the harvester. Docked, it is pulled up between them, which keeps the load high and steady.
#  - The cabin sits on the front beam and grows out of it over the beam's full depth.
#  - Winches are inside the beams, out of the sand. Four cables go straight down, one clamp for each post, no lifting frame.
# Metres. +X bow, +Y port, origin = the city's 'Tern' control point, hanging height as before. Loaded by build_v07.py after harvester_v05.py.
BX, CAB_Y = (-22.0, 22.0), 9.0
CLAMP_TOP, DRUM_Z = 27.4, 8.3                                     # clamp in the harvester's own height; cables start inside the mouths
DOCK_Z, LOWER_Z, FRAME_TOP = 7.2 - CLAMP_TOP, -64.0, CLAMP_TOP
def merge(*ls):
    out = []
    for v in sorted({float(q) for l in ls for q in l}):
        if not out or v - out[-1] > .35: out.append(v)
    return out
def slats_x(b, x0, x1, y, z, hy, hz, n, ang=0, t=.14, mat=0):
    for k in range(n): box(b, (x0 + (k + .5) * (x1 - x0) / n, y, z), t, hy, hz, mat, Matrix.Rotation(math.radians(ang), 3, 'Z') if ang else None)
# ---------------------------------------------------------------- A. grav lifters
GY = 32.0
BM = {"w": [(-48, 3.4), (-42, 5.8), (-36, 6.5), (36, 6.5), (42, 5.8), (48, 3.4)], "bot": [(-48, -1.2), (-41, -6.6), (-36, -8.4), (36, -8.4), (41, -6.6), (48, -1.2)], "top": [(-48, 5.0), (-39, 8.2), (39, 8.2), (48, 5.0)]}
FIELD, MID = ((-34.0, -10.0), (10.0, 34.0)), (-13.0, 13.0)
def bh(x):
    w, b0, t0 = (pl(BM[n], x) for n in ("w", "bot", "top")); H = t0 - b0; c = min(2.3, w * .36)
    return [(-(w - c), b0), (w - c, b0), (w, b0 + c), (w, b0 + .54 * H), (w - .35, b0 + .60 * H), (w - .7, t0 - c), (w - .7 - c, t0)]
def bring(x, s):
    r = bh(x); r = r + [(-y, z) for y, z in reversed(r[2:])]; return [(x, s * (GY + y), z) for y, z in r]
XS = merge([x for p in BM.values() for x, _ in p], [v for f in FIELD for v in f], MID, (-22, 0, 22))
gl = B("Grav lifters", "hull", "dark", "orange", "panel", "field"); gg = B("Lifter grids", "steel")
def span(rows, a, e, js): return [rows[i][j] for i in range(len(XS) - 1) if a - .01 < (XS[i] + XS[i + 1]) / 2 < e + .01 for j in js]
for s in (-1, 1):
    rows, caps = loft(gl, [bring(x, s) for x in XS])
    for r in rows:
        for j in (3, 9): r[j].material_index = 2
    sink(gl, list(caps), .5, .3, 0)                               # closed ends in hull colour, so nothing looks like an intake
    for a, e in FIELD:
        sink(gl, span(rows, a, e, (0,)), .55, .8, 4, True, 1)
        slats_x(gg, a + .6, e - .6, s * GY, -8.05, 3.72, .38, 8, 0, .2); box(gg, ((a + e) / 2, s * GY, -8.05), (e - a) / 2 - .56, .2, .38)
    for j in (2, 10): sink(gl, span(rows, *MID, (j,)), .9, .8, 1, True, 1)
    for q in (-1, 1): slats_x(gg, MID[0] + 1, MID[1] - 1, s * (GY + q * 6.0), (-6.1 + .56) / 2, .5, 2.0, 13, q * s * 30, .13)
# ---------------------------------------------------------------- B. two beams, saddled over the lifters
bm = B("Lift beams", "hull", "panel", "steel", "orange")
YK = {"t": [(0, 4.4), (12, 4.4), (25, 6.4), (37.2, 6.4)], "bot": [(0, 8.6), (13, 8.6), (22, 6.4), (27, 1.6), (37.2, 1.6)], "top": [(0, 16.2), (11, 16.2), (24, 13.2), (34.5, 10.6), (37.2, 9.0)]}
YS = sorted({q * v for q in (-1, 1) for v in (0, 6, 10.5, 11.5, 16.5, 21.5, 24.5, 27, 31, 34.5, 37.2)})
for xc in BX:
    for s in (-1, 1):
        def sad(x, o, lo):
            w, t0 = pl(BM["w"], x), pl(BM["top"], x); q = [(w + o, lo), (w + o, .7), (w - .7 + o, t0 - 2.2 + o * .4), (w - 3.0 + o * .4, t0 + o)]
            return [(x, s * (GY + y), z) for y, z in q + [(-y, z) for y, z in reversed(q)] + [(-(w - 1.2), lo), (-(w - 3.1), t0 - 2.0), (w - 3.1, t0 - 2.0), (w - 1.2, lo)]]
        loft(bm, [sad(xc + d, o, lo) for d, o, lo in ((-7.9, .12, -3.6), (-7.1, .55, -4.6), (0, .55, -4.6), (7.1, .55, -4.6), (7.9, .12, -3.6))])
    def yr(y):
        t_, b0, t0 = (pl(YK[n], abs(y)) for n in ("t", "bot", "top")); c = 1.4
        return [(xc + x, y, z) for x, z in ((-(t_ - c), b0), (t_ - c, b0), (t_, b0 + c), (t_, t0 - c), (t_ - c, t0), (-(t_ - c), t0), (-t_, t0 - c), (-t_, b0 + c))]
    rows, _ = loft(bm, [yr(y) for y in YS])
    for q in (-1, 1):
        idx = [i for i in range(len(YS) - 1) if 11.4 < q * (YS[i] + YS[i + 1]) / 2 < 21.6]
        for i in idx:
            for j in (2, 6): sink(bm, [rows[i][j]], .6, .5, 1)
# ---------------------------------------------------------------- C. cable mouths under the beams, straight above the four posts
cm_ = B("Cable mouths", "steel", "dark")
for x in BX:
    for s in (-1, 1): loft(cm_, [rrect((x, s * CAB_Y, z), a, a * .85, a * .28, 4) for z, a in ((9.4, 3.4), (8.2, 3.4), (7.6, 4.2))]); box(cm_, (x, s * CAB_Y, 7.58), 1.45, .9, .05, 1)
# ---------------------------------------------------------------- D. pilot cabin on the front beam
pc = B("Pilot cabin", "hull", "glass", "panel", "dark", "orange")
CB = {"w": [(17.9, 6.4), (22, 7.6), (32, 7.6), (36, 6.8), (40, 5.0)], "zb": [(17.9, 14.0), (22, 11.5), (26.6, 9.2), (34, 9.2), (40, 11.2)], "zs": [(17.9, 16.8), (26.6, 14.4), (34, 13.6), (40, 13.3)],
      "zg": [(17.9, 19.4), (26.6, 18.6), (34, 17.5), (40, 15.6)], "zr": [(17.9, 20.9), (24, 21.3), (31, 20.4), (36, 18.6), (40, 16.3)]}
def csec(x):
    v = {k: pl(p, x) for k, p in CB.items()}; w = v["w"]; h = [(0, v["zb"]), (w * .72, v["zb"]), (w, v["zs"]), (w * .93, v["zg"]), (w * .66, v["zr"]), (0, v["zr"] + .12)]
    return [(x, y, z) for y, z in h + [(-y, z) for y, z in reversed(h[1:-1])]]
XC = [17.9, 20.4, 22.9, 25.4, 27.4, 29.3, 31.2, 33.1, 35.0, 36.7, 38.4, 40.0]
rows, cp = loft(pc, [csec(x) for x in XC]); at = lambda i: (XC[i] + XC[i + 1]) / 2
sink(pc, [r[j] for i, r in enumerate(rows) for j in (2, 7) if at(i) > 25.4] + [r[j] for i, r in enumerate(rows) for j in (0, 1, 8, 9) if at(i) > 35], .17, .2, 1)      # sides and chin
for i, r in enumerate(rows):
    if at(i) < 35:
        for j in (1, 8): r[j].material_index = 4
sink(pc, [cp[1]], .3, .25, 1, True, 3)                           # windscreen
for y in (-1.5, 0, 1.5): box(pc, (39.92, y, 13.8), .16, .1, 2.45)
sink(pc, [rows[i][j] for i in (3, 4, 5) for j in (4, 5)], .5, .12, 2)
gw = box(pc, (17.95, 0, 18.4), .22, 4.1, 1.15); sink(pc, [min(gw, key=lambda f: cm(f).x)], .2, .12, 1)      # rear window: the pilots look back and down at the load
for y in (-2.05, 0, 2.05): box(pc, (17.8, y, 18.4), .12, .09, 1.1)
CARR_PARTS = [n for n in PARTS if n not in HARV_PARTS]
# ---------------------------------------------------------------- E. clamps in the harvester's own height, and the cables
fb = B("Clamps", "orange", "steel", "dark")
for x in BX:
    for s in (-1, 1):
        y = s * CAB_Y
        loft(fb, [rrect((x, y, z), a, a, .4) for z, a in ((LUG_TOP - .05, 2.7), (25.7, 2.9), (26.0, 3.5), (27.0, 3.5), (CLAMP_TOP, 2.9))])
        for d in (-1, 1): prism(fb, y - .85, y + .85, [(x + d * u, z) for u, z in ((1.6, 26.9), (2.3, 26.6), (2.3, 24.3), (1.9, 23.85), (1.12, 23.95), (1.12, 24.25), (1.62, 24.5))], 1)
FRAME_PARTS = ["Clamps"]
cu = B("Cables", "steel")                                         # two falls to each clamp; unit length down, scaled per state
for x in BX:
    for s in (-1, 1):
        for d in (-.75, .75): loft(cu, [[(x + d + .2 * math.cos(a), s * CAB_Y + .2 * math.sin(a), z) for a in (math.pi * k / 4 for k in range(8))] for z in (0, -1.5)])
CARR_PARTS.append("Cables")
def cable_scale(z): return max(.05, (DRUM_Z - (z + CLAMP_TOP - .3)) * M)
