# Carrier v08: v07 after a closer look from every side: gold rear window, window frames without gaps at the bends, clean corners under the sun shade, sensor on solid plating instead of on the glass, no orange slivers behind the cabin.
# Carrier v07: v06 with fine detail on the outside of the cockpit; windows become tinted reflective gold in materials.py.
# Carrier v06: v05 with a better cockpit: see-through glass, a cockpit with crew inside, dark window frames, a sun shade that follows the windscreen.
# Spice harvester carrier v05: the approved v04 shape, size and materials with finer detail.
# Every added piece has a job: seams where plates meet, flanges, pins and brackets where the beams sit on the lifters, winch and service
# hatches, power lines from the cabin to the lifters, cable guides, sheaves in the clamps, window frames, doors, a crew walkway, lights.
# No turbines, no bulk, no extra machines. The reasoning for the shape is at the top of carrier_v04.py. Metres. +X bow, +Y port, origin = the city's 'Tern' control point, hanging height as before. Loaded by build_v11.py after harvester_v05.py.
BX, CAB_Y = (-22.0, 22.0), 9.0
CLAMP_TOP, DRUM_Z, CLAMP_AT = 27.4, 8.3, 26.45                                     # clamp in the harvester's own height; cables start inside the mouths
DOCK_Z, LOWER_Z, FRAME_TOP = 7.2 - CLAMP_TOP, -64.0, CLAMP_TOP
def rail(b, pts, h=1.1, step=2.2, mat=0, first=True):                       # as in hkit, but only one post where two stretches meet
    pts = [Vector(p) for p in pts]
    for i, (a, e) in enumerate(zip(pts[:-1], pts[1:])):
        n = max(1, round((e - a).length / step))
        for k in range(1 if i or not first else 0, n + 1): p = a.lerp(e, k / n); tube(b, p - Vector((0, 0, .15)), p + Vector((0, 0, h)), .06, 5, mat)
        for z in (.55, h): tube(b, a + Vector((0, 0, z)), e + Vector((0, 0, z)), .05, 5, mat)
def merge(*ls):
    out = []
    for v in sorted({float(q) for l in ls for q in l}):
        if not out or v - out[-1] > .1: out.append(v)
    return out
def lathe(b, o, axis, prof, n=16, mat=0):
    q = Vector(axis).to_track_quat('Z', 'Y'); o = Vector(o)
    return loft(b, [[o + q @ Vector((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), t)) for k in range(n)] for t, r in prof], mat=mat)
def bolt(b, o, axis, r=.2, h=.14, mat=0): return lathe(b, o, axis, [(-.1, r), (h, r)], 6, mat)
def bar(b, p0, p1, w, h, mat=0, up=(0, 0, 1)):
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized(); sd = d.cross(Vector(up)).normalized() * w / 2; u = sd.cross(d).normalized() * h / 2
    return loft(b, [[p - sd - u, p + sd - u, p + sd + u, p - sd + u] for p in (p0, p1)], mat=mat)
def groove(b, faces, depth=.13, mat=None):
    """Plate seam: narrow strip pushed in."""
    faces = [f for f in faces if f.is_valid]; bmesh.ops.inset_region(b, faces=faces, thickness=0, depth=-depth * M, use_even_offset=True)
    for f in faces:
        if mat is not None: f.material_index = mat
    b.normal_update()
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
SEAM = [(-36.75, -36.5), (-.12, .12), (36.5, 36.75)]
XS = merge([x for p in BM.values() for x, _ in p], [v for f in FIELD for v in f], MID, (-22, 22, -30.7, 30.7, -35.3, 35.3), [v for f in SEAM for v in f])
gl = B("Grav lifters", "hull", "dark", "orange", "panel", "field"); gg = B("Lifter grids", "steel")
def span(rows, a, e, js): return [rows[i][j] for i in range(len(XS) - 1) if a - .01 < (XS[i] + XS[i + 1]) / 2 < e + .01 for j in js]
for s in (-1, 1):
    rows, caps = loft(gl, [bring(x, s) for x in XS])
    for r in rows:
        for j in (3, 9): r[j].material_index = 2
    sink(gl, list(caps), .5, .3, 0)                               # closed ends in hull colour, so nothing looks like an intake
    for a, e in FIELD:
        sink(gl, span(rows, a, e, (0,)), .55, .8, 4, True, 1)
        slats_x(gg, a + .6, e - .6, s * GY, -8.25, 3.76, .13, 12, 0, .11)      # shallow bars, so the glow stays visible from the side
        for q in (-1.9, 0, 1.9): box(gg, ((a + e) / 2, s * GY + q, -8.25), (e - a) / 2 - .56, .11, .12)
        for q in (-1, 1): box(gg, ((a + e) / 2, s * GY + q * 3.95, -8.42), (e - a) / 2 - .1, .2, .13); box(gg, ((a + e) / 2 + q * ((e - a) / 2 - .3), s * GY, -8.42), .2, 3.75, .13)      # frame around the field
    for j in (2, 10): sink(gl, span(rows, *MID, (j,)), .9, .8, 1, True, 1)
    for q in (-1, 1):
        slats_x(gg, MID[0] + 1, MID[1] - 1, s * (GY + q * 6.0), (-6.1 + .56) / 2, .5, 2.0, 22, q * s * 30, .08)
        for z in (-3.9, -1.65): box(gg, (0, s * (GY + q * 6.22), z), MID[1] - .85, .1, .13)
    groove(gl, span(rows, *SEAM[0], range(12)) + span(rows, *SEAM[2], range(12)), .14); groove(gl, span(rows, *SEAM[1], (4, 5, 6, 7, 8)), .14)
    for a, e in ((-35.3, -30.7), (30.7, 35.3)):
        for j in (4, 8, 2, 10): sink(gl, span(rows, a, e, (j,)), .35, .1, 0 if j in (4, 8) else 3, True)
# ---------------------------------------------------------------- B. two beams, saddled over the lifters
bm = B("Lift beams", "hull", "panel", "steel", "orange")
YK = {"t": [(0, 4.4), (12, 4.4), (25, 6.4), (37.2, 6.4)], "bot": [(0, 8.6), (13, 8.6), (22, 6.4), (27, 1.6), (37.2, 1.6)], "top": [(0, 16.2), (11, 16.2), (24, 13.2), (34.5, 10.6), (37.2, 9.0)]}
YS = sorted({q * v for q in (-1, 1) for v in (0, 6, 10.6, 10.85, 11.5, 16.5, 21.5, 22.7, 22.95, 24.5, 27, 31, 34.5, 37.2)})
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
    groove(bm, [f for i in range(len(YS) - 1) if abs(YS[i + 1] - YS[i]) < .3 for f in rows[i]], .14)
# ---------------------------------------------------------------- C. cable mouths under the beams, straight above the four posts
cm_ = B("Cable mouths", "steel", "dark")
for x in BX:
    for s in (-1, 1): loft(cm_, [rrect((x, s * CAB_Y, z), a, a * .85, a * .28, 4) for z, a in ((9.4, 3.4), (8.2, 3.4), (7.6, 4.2))]); box(cm_, (x, s * CAB_Y, 7.58), 1.45, .9, .05, 1)
# ---------------------------------------------------------------- D. pilot cabin on the front beam
COL["glow"], COL["screen"] = (255, 190, 120), (90, 70, 50); pc = B("Pilot cabin", "hull", "glass", "panel", "dark", "orange", "steel", "glow")
CB = {"w": [(17.9, 6.4), (22, 7.6), (32, 7.6), (36, 6.8), (40, 5.0)], "zb": [(17.9, 14.0), (22, 11.5), (26.6, 9.2), (34, 9.2), (40, 11.2)], "zs": [(17.9, 16.8), (26.6, 14.4), (34, 13.6), (40, 13.3)],
      "zg": [(17.9, 19.4), (26.6, 18.6), (34, 17.5), (40, 15.6)], "zr": [(17.9, 20.9), (24, 21.3), (31, 20.4), (36, 18.6), (40, 16.3)]}
def csec(x):
    v = {k: pl(p, x) for k, p in CB.items()}; w = v["w"]; h = [(0, v["zb"]), (w * .72, v["zb"]), (w, v["zs"]), (w * .93, v["zg"]), (w * .66, v["zr"]), (0, v["zr"] + .12)]
    return [(x, y, z) for y, z in h + [(-y, z) for y, z in reversed(h[1:-1])]]
XC = [17.9, 20.4, 22.9, 25.4, 27.25, 29.3, 31.2, 33.1, 35.0, 36.7, 38.4, 40.0]
rows, cp = loft(pc, [csec(x) for x in XC]); at = lambda i: (XC[i] + XC[i + 1]) / 2
sink(pc, [r[j] for i, r in enumerate(rows) for j in (2, 7) if at(i) > 25.4] + [r[j] for i, r in enumerate(rows) for j in (0, 1, 8, 9) if at(i) > 35], .17, .2, 1)      # sides and chin
for i, r in enumerate(rows):
    if 27 < at(i) < 35:                                           # orange starts at the bolted strip
        for j in (1, 8): r[j].material_index = 4
sink(pc, [cp[1]], .3, .25, 1, True, 3)                           # windscreen
for y in (-2.3, 0, 2.3): box(pc, (39.92, y, 13.8), .16, .1, 2.45, 5)
sink(pc, [rows[i][j] for i in (3, 4, 5) for j in (4, 5)], .5, .12, 2)
gw = box(pc, (17.95, 0, 18.4), .22, 4.1, 1.15); sink(pc, [min(gw, key=lambda f: cm(f).x)], .2, .12, 1)      # rear window: the pilots look back and down at the load
for y in (-2.05, 0, 2.05): box(pc, (17.8, y, 18.4), .12, .09, 1.1)
# ---------------------------------------------------------------- D2. added detail
ti, bi, tw = (lambda y: pl(YK["top"], abs(y))), (lambda y: pl(YK["bot"], abs(y))), (lambda y: pl(YK["t"], abs(y)))
jt = B("Beam joints", "hull", "steel", "panel"); sh = B("Service hatches", "hull", "panel", "steel"); pw = B("Power lines", "steel"); cw = B("Crew walkway", "panel", "steel"); lm = B("Lamps", "lamp", "panel")
for xc in BX:
    inn = -1 if xc > 0 else 1                                     # side of the beam that faces the open middle
    for s in (-1, 1):
        for d in (-1, 1):
            for q in (-1, 1):                                     # bolted flanges on the saddles
                yf = s * (GY + q * 7.05); box(jt, (xc + d * 6.55, yf, -1.95), .42, .12, 2.35, 0)
                for z in (-3.8, -2.55, -1.3, -.05): bolt(jt, (xc + d * 6.55, yf + s * q * .1, z), (0, s * q, 0), .2, .15, 1)
            lathe_y(jt, xc + d * 3.1, -1.9, [(s * (GY + 6.9), 1.25), (s * (GY + 7.3), 1.25), (s * (GY + 7.42), 1.05)], 18, 0); lathe_y(jt, xc + d * 3.1, -1.9, [(s * (GY + 7.3), .62), (s * (GY + 7.75), .62), (s * (GY + 7.85), .5)], 12, 1)      # main pins
            prism(jt, xc + d * 3.6 - .28, xc + d * 3.6 + .28, [(s * y, z) for y, z in ((25.15, -4.0), (25.15, 3.7), (21.2, 6.95), (20.4, 7.05))], 0, 'x')      # corner bracket under the beam
            c = Vector((xc + d * 4.38, s * 9.2, 13.0)); box(sh, c, .12, 1.05, 1.65, 0); box(sh, c + Vector((d * .1, 0, 0)), .1, .78, 1.35, 1)      # winch hatch
            for q in (-1, 1): box(sh, c + Vector((d * .16, s * .95, q * .8)), .1, .14, .26, 2)
            box(sh, c + Vector((d * .24, -s * .5, 0)), .06, .08, .45, 2)
        for o in (0, .62):                                        # power lines, cabin to lifter, on the inner side of the beam
            P = [(xc + inn * (tw(y) + .16), s * y, bi(y) + 1.72 + o) for y in (8.0, 11.5, 13.0, 16.5, 22.0, 24.2)]
            P = [(xc + inn * (tw(8) - .5), s * 7.4, P[0][2])] + P + [(P[-1][0], s * 25.9, bi(25.9) + 2.0 + o)]
            for a, e in zip(P[:-1], P[1:]): tube(pw, a, e, .19, 6)
        for y in (9.6, 14.7, 19.2, 23.4): box(pw, (xc + inn * (tw(y) + .1), s * y, bi(y) + 2.03), .26, .16, .66)
        y0 = 7.3 if xc > 0 else 0.0; Y = [y for y in (y0, 11.0, 17.0, 24.0, 34.0) if y >= y0]        # crew walkway on top of the beam
        loft(cw, [[(xc + a, s * y, ti(y) + z) for a, z in ((-.8, -.12), (.8, -.12), (.8, .1), (-.8, .1))] for y in Y])
        for d in (-1, 1): rail(cw, [(xc + d * .98, s * y, ti(y) + .02) for y in ([8.5] if xc > 0 else [0.0]) + Y[1:]], 1.1, 2.4, 1, xc > 0 or s > 0)
        xl = xc + inn * 6.4; ladder(cw, (xl + inn * .5, s * 32.0, 8.6), (xl + inn * .5, s * 32.0, 12.0), (inn, 0, 0), .8, 1)
for s in (-1, 1):
    rail(cw, [(-13.4, s * (GY + 3.1), 8.2), (13.4, s * (GY + 3.1), 8.2)], 1.1, 2.4, 1)
    for x in (-7.0, 7.0):                                         # service hatches on the lifters
        _, cp2 = loft(sh, [rrect((x, s * (GY - .4), z), a, a * .74, .35) for z, a in ((8.0, 4.2), (8.42, 4.2), (8.55, 3.9))]); sink(sh, [cp2[1]], .38, .12, 1)
        for q in (-.9, .9): box(sh, (x + q, s * (GY - .4) - s * 1.5, 8.5), .28, .2, .13, 2)
        box(sh, (x, s * (GY - .4) + s * .75, 8.5), .5, .08, .1, 2)
    for q in (-1, 1):                                             # landing lights on the sloping nose and tail
        R_ = Matrix.Rotation(-q * math.radians(37.6), 3, 'Y'); c = Vector((q * 44.6, s * GY, -3.86)); n_ = R_ @ Vector((0, 0, -1))
        box(lm, c, .75, 1.75, .28, 1, R_)
        for k in (-1.12, 0, 1.12): box(lm, c + n_ * .26 + Vector((0, k, 0)), .5, .42, .1, 0, R_)
# cabin: raised window frames, brow, bolted foot, doors, belly lights, roof hatch and aerials
fr = B("Cabin frames", "steel", "hull", "dark")
def side(x, k, o=0.0):                                            # k: 0 sill, 1 top of the glass
    w = pl(CB["w"], x); return (w + o, pl(CB["zs"], x)) if k == 0 else (w * .93 + o, pl(CB["zg"], x))
XF = [x for x in XC if x > 27]
for s in (-1, 1):
    for k, w_ in ((0, .15), (1, .21)):                            # one piece along the whole side, so no gaps where it bends
        loft(fr, [[(x, s * (side(x, k, .04)[0] + a), side(x, k)[1] + b_) for a, b_ in ((-w_, -.13), (w_, -.13), (w_, .13), (-w_, .13))] for x in [25.4] + XF])
    for x in [25.4] + XF[:-1]: (y0, z0), (y1, z1) = side(x, 0, .05), side(x, 1, .05); bar(fr, (x, s * y0, z0), (x, s * y1, z1), .2, .2, 0, (1, 0, 0))
    for p, q in (((40.02, 3.6, 11.2), (40.02, 5.0, 13.3)), ((40.02, 5.0, 13.3), (40.02, 4.65, 15.6)), ((40.02, 4.65, 15.42), (40.02, 3.3, 16.16))): bar(fr, (p[0], s * p[1], p[2]), (q[0], s * q[1], q[2]), .3, .3, 0, (1, 0, 0))
    zb, zs = pl(CB["zb"], 26.95), pl(CB["zs"], 26.95); bar(fr, (26.95, s * 7.6 * .72, zb), (26.95, s * 7.62, zs), .3, .7, 1, (1, 0, 0))
    nv = Vector((0, s * (zs - zb), -7.6 * .28)).normalized()
    for t_ in (.12, .37, .62, .87): p = Vector((26.95, s * 7.6 * .72, zb)).lerp(Vector((26.95, s * 7.62, zs)), t_) + nv * .13; bolt(fr, p, nv, .19, .13, 0)
    R_ = Matrix.Rotation(s * math.radians(9), 3, 'X'); box(fr, (22, s * 7.36, 17.5), .85, .16, 1.22, 1, R_); box(fr, (22, s * 7.42, 17.45), .6, .18, 1.0, 2, R_); box(fr, (22.4, s * 7.62, 17.4), .06, .1, .22, 0, R_)      # crew door at the end of the walkway
    box(lm, (22, s * 7.12, 18.98), .45, .22, .14, 0); box(lm, (33.0, s * 2.6, 9.12), .8, .55, .2, 1); box(lm, (33.0, s * 2.6, 8.9), .58, .36, .08, 0)
bar(fr, (26.95, -5.5, 9.16), (26.95, 5.5, 9.16), .7, .3, 1); bar(fr, (40.02, -3.6, 11.2), (40.02, 3.6, 11.2), .3, .3, 0)
SHADE = [(4.98, ((39.7, 15.6), (40.28, 15.52), (40.32, 15.68), (39.7, 15.9))), (4.4, ((39.3, 15.95), (40.5, 15.72), (40.55, 15.9), (39.3, 16.14))), (3.4, ((38.9, 16.6), (40.95, 16.1), (41.0, 16.32), (38.9, 16.9)))]
loft(fr, [[(x, -y, z) for x, z in q] for y, q in SHADE] + [[(x, y, z) for x, z in q] for y, q in reversed(SHADE)], mat=1)      # sun shade: flush on the roof, follows the windscreen, caps the corners of the frame
for s in (-1, 1):
    for y, z in ((4.72, 15.35), (5.03, 13.3), (3.62, 11.2)): box(fr, (40.0, s * y, z), .22, .23, .23, 0)      # corner blocks where the frames meet
    for x in (35.0, 36.7, 38.4): w = pl(CB["w"], x); zb = pl(CB["zb"], x); bar(fr, (x, s * (w * .72 + .03), zb), (x, s * (w + .05), pl(CB["zs"], x)), .2, .2, 0, (1, 0, 0)); bar(fr, (x, 0, zb - .02), (x, s * (w * .72 + .03), zb - .02), .2, .16, 0)
    bar(fr, (35.0, s * pl(CB["w"], 35) * .72, pl(CB["zb"], 35)), (40.0, s * 3.6, 11.2), .2, .2, 0)
_, cp2 = loft(fr, [rrect((21.0, 0, z), a, a * 1.15, .4) for z, a in ((20.9, 2.7), (21.62, 2.7), (21.74, 2.45))], mat=1); sink(fr, [cp2[1]], .3, .1, 0)
for y in (-2.5, 2.5): loft(fr, [rrect((19.6, y, z), a, a, a * .3) for z, a in ((20.4, .8), (21.4, .5))], mat=1); tube(fr, (19.6, y, 21.2), (19.0, y, 24.2), .07, 5)
# ---------------------------------------------------------------- D2b. fine detail on the outside of the cockpit
cd = B("Cockpit fittings", "hull", "steel", "panel", "dark", "lamp", "orange")
def shell(x, s, k, t):
    """Point on the cabin shell and its axes (bow, up the panel, outward). k: 0 lower side, 1 glass, 2 shoulder, 3 roof."""
    def at_(x, t):
        for a, e in zip(XC[:-1], XC[1:]):
            if x <= e + 1e-6: u = (x - a) / (e - a); break
        A, E = csec(a), csec(e); p = [Vector(A[k + 1 + i]).lerp(Vector(E[k + 1 + i]), u) for i in (0, 1)]; q = p[0].lerp(p[1], t); return Vector((q.x, s * q.y, q.z))
    p = at_(x, t); ex = (at_(min(x + .05, 40), t) - at_(max(x - .05, 17.9), t)).normalized(); ey = (at_(x, min(t + .02, 1)) - at_(x, max(t - .02, 0))).normalized(); n = ex.cross(ey).normalized() * -s
    if k == 3 and n.z < 0: n = -n
    ex = ex * -s; ey = n.cross(ex).normalized(); return p, Matrix((ex, ey, n)).transposed()
def plate(x, s, k, t, hx, hy, h, mat=0, up=0.0, dx=0.0, dy=0.0):
    p, R_ = shell(x, s, k, t); box(cd, p + R_ @ Vector((dx, dy, up + h / 2 - .05)), hx, hy, h / 2 + .05, mat, R_); return p, R_
for s in (-1, 1):
    for x in (22.9, 31.2, 36.7):                                  # cover strips where the roof plates meet, with bolts
        P = [shell(x, s, 2, t)[0] for t in (.06, 1.0)] + [shell(x, s, 3, .999)[0]]
        for a, e in zip(P[:-1], P[1:]): bar(cd, a, e, .12, .24, 0, (1, 0, 0))
        for t in (.25, .6): p, R_ = shell(x, s, 2, t); bolt(cd, p + R_ @ Vector((0, 0, .05)), R_.col[2], .07, .07, 1)
    for t_ in (.2, .5):                                           # hinged access covers in the orange panel
        x = 28.6 + (t_ > .3) * 2.9; p, R_ = plate(x, s, 0, .5, .95, 1.0, .07, 5); q = R_ @ Vector((0, 0, 1))
        for a in (-.8, .8):
            for b_ in (-.85, .85): bolt(cd, p + R_ @ Vector((a, b_, .06)), q, .07, .06, 1)
        box(cd, p + R_ @ Vector((0, -.45, .11)), .28, .06, .07, 1, R_)
    p, R_ = plate(24.0, s, 1, .5, .62, .8, .1, 0)                 # air filter grille beside the crew door
    box(cd, p + R_ @ Vector((0, 0, .1)), .5, .68, .04, 3, R_)
    for k in range(6): box(cd, p + R_ @ Vector((0, -.55 + k * .22, .15)), .5, .035, .06, 1, R_)
    P = [shell(x, s, 2, .12) for x in (27.4, 29.3, 31.8, 33.1, 35.0)]      # hand rail above the side windows
    for (a, Ra), (e, Re) in zip(P[:-1], P[1:]): tube(cd, a + Ra.col[2] * .34, e + Re.col[2] * .34, .055, 6, 1)
    for a, Ra in P: tube(cd, a - Ra.col[2] * .05, a + Ra.col[2] * .37, .045, 6, 1)
    for k in range(5):                                            # steps from the door up to the roof hatch
        p, R_ = shell(20.6, s, 2, .12 + k * .19)
        tube(cd, p + R_ @ Vector((-.27, 0, .2)), p + R_ @ Vector((.27, 0, .2)), .045, 6, 1)
        for a in (-.27, .27): tube(cd, p + R_ @ Vector((a, 0, -.05)), p + R_ @ Vector((a, 0, .22)), .035, 5, 1)
    x = 37.7; p, R_ = shell(x, s, 2, .45); box(cd, p + R_ @ Vector((0, 0, .16)), .5, .36, .22, 0, R_); box(cd, p + R_ @ Vector((-s * .5, 0, .18)), .05, .28, .14, 4, R_)      # head lights on the brow shoulders
    y = s * 1.15; tube(cd, (40.12, y, 11.35), (40.2, y, 11.35), .16, 10, 1); bar(cd, (40.17, y, 11.35), (39.86, y + s * .43, 13.72), .07, .06, 1, (1, 0, 0)); bar(cd, (39.83, y + s * .12, 12.7), (39.83, y + s * .75, 14.75), .06, .1, 3, (1, 0, 0))      # sand wipers
    box(cd, (30.0, s * 3.4, 9.14), 1.5, 1.0, .1, 0)               # belly service plate
    for a in (-1.35, 1.35):
        for b_ in (-.85, .85): bolt(cd, (30.0 + a, s * 3.4 + b_, 9.05), (0, 0, -1), .08, .06, 1)
_, _c = loft(cd, [rrect((33.0, 0, z), a, a * .8, a * .22) for z, a in ((9.35, 1.7), (8.8, 1.7), (8.55, 1.3))]); lathe(cd, (33.0, 0, 8.61), (0, 0, -1), [(0, .42), (.22, .42), (.3, .3)], 14, 3)      # downward sensor for lining up with the harvester
# ---------------------------------------------------------------- D3. inside the cockpit: deck and bulkhead stand on the front beam
ci = B("Cockpit interior", "panel", "dark", "steel", "glow", "screen", "orange")
FL = 13.2
loft(ci, [[(x, y, z) for y, z in ((-w, FL - .3), (w, FL - .3), (w, FL), (-w, FL))] for x, w in ((26.2, 6.7), (31.0, 6.7), (34.4, 6.3))])
box(ci, (35.9, 0, FL - .16), 1.75, 2.7, .15)
prism(ci, 26.45, 26.75, [(-6.5, 13.0), (6.5, 13.0), (6.9, 15.6), (6.5, 18.2), (4.4, 20.3), (-4.4, 20.3), (-6.5, 18.2), (-6.9, 15.6)], 0, 'x')
box(ci, (26.8, 0, FL + 1.15), .12, .7, 1.15, 1)                   # door to the beam
for y in (-3.6, 3.6): box(ci, (26.8, y, 15.2), .16, 1.7, 1.3, 1); box(ci, (26.98, y, 15.5), .05, 1.4, .7, 4); box(ci, (26.85, y, 17.6), .14, 1.8, .12, 3)
for y in (-2.6, 2.6): bar(ci, (26.6, y, 19.1), (35.0, y, 17.3), .3, .25, 2); bar(ci, (27.6, y, 18.76), (34.6, y, 17.26), .2, .08, 3)      # overhead lights
def seat(x, y, face, crew=True):
    """Seat with a crew member; face is the direction they look in."""
    R_ = Matrix.Rotation(math.radians(face), 3, 'Z'); P = lambda a, b_, z: Vector((x, y, FL)) + R_ @ Vector((a, b_, z)); tilt = R_ @ Matrix.Rotation(math.radians(-10), 3, 'Y')
    box(ci, P(0, 0, .2), .22, .22, .25, 2); box(ci, P(0, 0, .48), .36, .36, .09, 1, R_); box(ci, P(-.4, 0, 1.0), .08, .36, .58, 1, tilt); box(ci, P(-.5, 0, 1.68), .07, .19, .15, 1, tilt)
    if not crew: return
    q = lambda a, z, w, h: [P(a + w * math.cos(k * math.pi / 4), h * math.sin(k * math.pi / 4), z) for k in range(8)]
    loft(ci, [q(-.14, .5, .19, .22), q(-.17, .9, .17, .2), q(-.2, 1.18, .17, .27), q(-.2, 1.32, .08, .1), q(-.18, 1.4, .07, .08)], mat=0)
    loft(ci, [q(-.16, 1.34, .08, .07), q(-.15, 1.44, .14, .12), q(-.15, 1.56, .15, .125), q(-.16, 1.67, .08, .07)], mat=2)
    for s in (-1, 1):
        tube(ci, P(-.1, s * .12, .62), P(.42, s * .15, .64), .1, 8, 0, .08); tube(ci, P(.38, s * .15, .68), P(.5, s * .15, .08), .08, 8, 0, .07)
        tube(ci, P(-.18, s * .27, 1.16), P(.05, s * .32, .86), .075, 8, 0, .06); tube(ci, P(.03, s * .32, .88), P(.45, s * .22, .93), .06, 8, 0, .045)
for s in (-1, 1):
    seat(35.7, s * 1.3, 0)
    box(ci, (36.75, s * 1.3, FL + .4), .3, .95, .42, 0); R_ = Matrix.Rotation(math.radians(28), 3, 'Y')
    box(ci, (36.7, s * 1.3, FL + .9), .42, 1.0, .08, 1, R_.inverted()); box(ci, (36.68, s * 1.3, FL + .98), .28, .8, .03, 4, R_.inverted())
    seat(31.2, s * 4.6, 90 * s, True)                             # load crew at the side stations, watching the lifters
    box(ci, (31.2, s * 5.75, FL + .45), 1.5, .3, .47, 0); box(ci, (31.2, s * 5.72, FL + .95), 1.4, .32, .05, 1); box(ci, (31.2, s * 5.7, FL + 1.0), 1.15, .2, .03, 4)
box(ci, (36.0, 0, FL + .3), .7, .16, .35, 0); tube(ci, (36.1, 0, FL + .6), (36.25, 0, FL + .95), .05, 6, 2)      # lift lever between the pilots
# cable mouths: guide rollers on both sides of the cables, bolts in the flange
for x in BX:
    for s in (-1, 1):
        for d in (-1, 1):
            lathe_y(cm_, x + d * 1.27, 7.55, [(s * CAB_Y - .72, .27), (s * CAB_Y + .72, .27)], 10, 0)
            for q in (-1, 1): box(cm_, (x + d * 1.27, s * CAB_Y + q * .82, 7.6), .33, .12, .27, 0)
            for q in (-1.1, 1.1): bolt(cm_, (x + d * 1.72, s * CAB_Y + q, 7.62), (0, 0, -1), .16, .1, 1)
CARR_PARTS = [n for n in PARTS if n not in HARV_PARTS]
# ---------------------------------------------------------------- E. clamps in the harvester's own height, and the cables
fb = B("Clamps", "orange", "steel", "dark")
for x in BX:
    for s in (-1, 1):
        y = s * CAB_Y
        loft(fb, [rrect((x, y, z), a, a, .4) for z, a in ((LUG_TOP - .05, 2.7), (25.1, 2.9), (25.3, 3.4), (25.75, 3.4))])
        for q in (-1, 1):
            prism(fb, y + q * .55, y + q * 1.15, [(x + a, z) for a, z in ((-1.6, 25.6), (1.6, 25.6), (1.6, 26.6), (.8, 27.4), (-.8, 27.4), (-1.6, 26.6))])
            lathe_y(fb, x, 26.45, [(y + q * 1.05, .42), (y + q * 1.4, .42)], 12, 1)
        lathe_y(fb, x, 26.45, [(y - .6, .3), (y + .6, .3)], 10, 1)
        lathe_y(fb, x, 26.45, [(y - .42, .93), (y - .2, .66), (y + .2, .66), (y + .42, .93)], 20, 2)
        for d in (-1, 1):
            prism(fb, y - .85, y + .85, [(x + d * u, z) for u, z in ((1.6, 25.7), (2.3, 25.4), (2.3, 24.3), (1.9, 23.85), (1.12, 23.95), (1.12, 24.25), (1.62, 24.5))], 1)
            for q in (-.45, .45): bolt(fb, (x + d * 2.28, y + q, 24.95), (d, 0, 0), .17, .12, 2)
FRAME_PARTS = ["Clamps"]
cu = B("Cables", "steel")                                         # two falls to each clamp; unit length down, scaled per state
for x in BX:
    for s in (-1, 1):
        for d in (-.75, .75): loft(cu, [[(x + d + .2 * math.cos(a), s * CAB_Y + .2 * math.sin(a), z) for a in (math.pi * k / 4 for k in range(8))] for z in (0, -1.5)])
CARR_PARTS.append("Cables")
def cable_scale(z): return max(.05, (DRUM_Z - (z + CLAMP_AT)) * M)
