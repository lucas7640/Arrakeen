# v06 = v05 with that one fix and gold windows (materials.py).
# Spice harvester v05. Replaces the shape of "Sand barge • six track". Same place, same outer size, still six tracks.
# Original design: an armoured shell of overlapping plates over six real track units. Twelve plain sifters (sifter_v05.py) hang under the chassis
# between the tracks, a covered spice hold on top, four cast lifting posts for the carrier's frame.
# Metres. +X bow, +Y port, z 0 = ground. The old harvester measured x -37.0..40.2, y -20.5..20.5, z 0..27.0: stay inside.
# Loaded by build.py after hkit.py.
SH = {"w": [(-35, 12.5), (-29, 17.0), (-20, 18.8), (12, 18.8), (24, 17.0), (33, 12.6)],
      "roof": [(-35, 16.2), (-29, 20.0), (-17, 21.6), (8, 21.6), (19, 20.4), (27, 17.0), (33, 12.9)],
      "bot": [(-35, 11.0), (-30, 9.0), (27, 9.0), (33, 9.9)]}
SEAMS = [33, 26.5, 15.5, 4, -7.5, -19, -28.5, -35]               # plates overlap toward the stern, so blown sand runs off
TRACK_X, TRACK_Y = (-25.0, -2.0, 21.0), 15.7
LUG_X, LUG_Y, LUG_TOP = 22.0, 9.0, 25.2
def shell_half(x, off=0.0):
    w, r, b = (pl(SH[k], x) for k in ("w", "roof", "bot")); H = r - b
    h1, h2 = min(3.2, .38 * H), min(4.0, .47 * H); w += off; r += off
    return [(0, b), (w - 1.5, b), (w, b + 1.2 * min(1, H / 6)), (w, b + h1), (w - .45, b + h2), (.73 * w, b + .80 * H + off * .7), (.45 * w, r - .045 * H), (0, r)]
def ring(half, x): return [(x, y, z) for y, z in half + [(-y, z) for y, z in reversed(half[1:-1])]]
# ---------------------------------------------------------------- shell
b = B("Shell", "sand", "dark", "orange", "panel")
rings = []
for a, e in zip(SEAMS[:-1], SEAMS[1:]):
    n = 3
    for k in range(n + 1):
        t = k / n; rings.append(ring(shell_half(a + (e - a) * t, .5 * t), a + (e - a) * t - (.02 if k == 0 and a != 33 else 0)))
rows, caps = loft(b, rings)
for row in rows:                                                  # skirt band in the harvest colour
    for j in (2, 11): row[j].material_index = 2
sink(b, [caps[0]], .5, .25, 3); sink(b, [caps[1]], .6, .3, 3)
for i in range(1, 6):                                             # calm recessed fields on the upper slope, one per plate
    for j in (5, 8): sink(b, [rows[i * 4 + k][j] for k in range(3)], .7, .16, 3, True)
SHELL_T = BVHTree.FromBMesh(b)
def zs(x, y):
    h = SHELL_T.ray_cast(Vector((x, y, 60)) * M, Vector((0, 0, -1))); return h[0].z * 1.5
# ---------------------------------------------------------------- chassis with trunnion arms into the track units
c = B("Chassis", "steel", "dark")
def ch(x, w, lo, hi, belly, k=.8):                                # deep sills left and right, an open belly between them
    h = [(0, belly), (w - 2.3, belly), (w - 1.6, belly - .5), (w - 1.6, lo + .3), (w - 1.3, lo), (w - k, lo), (w, lo + k), (w, hi - k), (w - k, hi), (0, hi)]
    return [(x, y, z) for y, z in h + [(-y, z) for y, z in reversed(h[1:-1])]]
BELLY = 5.3
CX = [30.0, 27.5, 9.5, -13.5, -31.0, -34.0]
rows, _ = loft(c, [ch(x, w, lo, hi, BELLY) for x, w, lo, hi in zip(CX, (10.4, 10.4, 10.4, 10.4, 10.4, 9.0), (3.9, 3.4, 3.4, 3.4, 3.4, 4.6), (9.8, 9.8, 9.8, 9.8, 9.8, 11.2))])
sink(c, [r[j] for r in rows[1:4] for j in (6, 11)], .8, .35, 1)
sink(c, [r[j] for r in rows[1:4] for j in (0, 17)], .7, .25, 1)
for tx in TRACK_X:
    for s in (-1, 1):
        lathe_y(c, tx, 4.75, [(s * 9.8, 1.7), (s * 11.6, 1.7), (s * 11.9, 1.25), (s * 15.9, 1.25)], 16)
# ---------------------------------------------------------------- one track unit, shared six times
t = B("Track unit", "steel", "dark", "orange", "panel")
R_END, R_ROAD, BELT = 2.35, 1.3, .25
wheels = [(7.4, 5.1, R_END), (-7.4, 5.1, R_END)] + [(x, .6 + R_ROAD, R_ROAD) for x in (-4.2, -1.4, 1.4, 4.2)]
pts = sorted({(round(x + r * math.cos(a), 4), round(z + r * math.sin(a), 4)) for x, z, r in wheels for a in (2 * math.pi * k / 48 for k in range(48))})
def half_hull(p):
    h = []
    for q in p:
        while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 1e-9: h.pop()
        h.append(q)
    return h
hull = half_hull(pts)[:-1] + half_hull(pts[::-1])[:-1]
seg = [math.dist(p, q) for p, q in zip(hull, hull[1:] + hull[:1])]; total = sum(seg); NSH = round(total / 1.12)
def along(d):
    d %= total
    for i, s in enumerate(seg):
        if d <= s: p, q = hull[i], hull[(i + 1) % len(hull)]; u = d / s; return Vector((p[0] + (q[0] - p[0]) * u, 0, p[1] + (q[1] - p[1]) * u))
        d -= s
    return Vector((hull[0][0], 0, hull[0][1]))
belt = [along(total * k / (NSH * 2)) for k in range(NSH * 2)]; nrm = []
for k in range(len(belt)):
    d = (belt[(k + 1) % len(belt)] - belt[k - 1]).normalized(); nrm.append(Vector((d.z, 0, -d.x)))
W = 3.2
sec = [[(p + n * o) + Vector((0, y, 0)) for o, y in ((0, -W + .1), (0, W - .1), (BELT, W - .1), (BELT, -W + .1))] for p, n in zip(belt, nrm)]
vs = [[V(t, q) for q in r] for r in sec]; fs = []
for i in range(len(vs)):
    a, e = vs[i], vs[(i + 1) % len(vs)]
    for j in range(4): fs.append(t.faces.new((a[j], a[(j + 1) % 4], e[(j + 1) % 4], e[j])))
for f in fs: f.material_index = 1
bmesh.ops.recalc_face_normals(t, faces=fs)
for k in range(NSH):                                              # cast shoes: chamfered pads with a raised cleat
    p, n = belt[2 * k], nrm[2 * k]; d = Vector((n.z, 0, -n.x)) * -1
    def q(u, o, y): return p + d * u + n * o + Vector((0, y, 0))
    loft(t, [[q(-.46, BELT - .06, y), q(.46, BELT - .06, y), q(.40, BELT + .16, y), q(.17, BELT + .18, y), q(.09, BELT + .35, y), (q(-.09, BELT + .35, y)), q(-.17, BELT + .18, y), q(-.40, BELT + .16, y)] for y in (-W, W)])
def wheel(x, z, r, y0, y1, mat, hub):
    s = 1 if y1 > y0 else -1
    lathe_y(t, x, z, [(y0, r * .5), (y0, r), (y1, r), (y1 + s * .08, r * .93), (y1 + s * .08, r * .78), (y1 - s * .35, r * .70), (y1 - s * .35, r * .40), (y1 + s * .12, r * .34), (y1 + s * .12, r * .14)], 24 if r > 2 else 18, mat)
for i, (x, z, r) in enumerate(wheels):
    for s in (-1, 1): wheel(x, z, r + .03, s * .85, s * 2.75, 0, 3)
    lathe_y(t, x, z, [(-1.0, .5), (1.0, .5)], 10)
    if r < 2: prism(t, -.6, .6, [(x - .55, z - .3), (x + .55, z - .3), (x + .9, z + 1.3), (x - .9, z + 1.3)])
for x in (-2.6, 2.6): lathe_y(t, x, 7.45 - .59, [(-2.5, .3), (-2.4, .61), (2.4, .61), (2.5, .3)], 12); box(t, (x, 0, 6.3), .35, .7, .75)
prism(t, -.75, .75, [(-7.6, 4.2), (-5.2, 2.6), (5.2, 2.6), (7.6, 4.2), (7.6, 5.3), (4.4, 6.0), (-4.4, 6.0), (-7.6, 5.3)])
for s in (-1, 1):                                                 # outer frame plates carry the axles; recessed, bolted
    rows, cp = prism(t, s * 2.35, s * 3.0, [(-4.1, 3.75), (4.1, 3.75), (4.5, 4.4), (3.6, 6.35), (-3.6, 6.35), (-4.5, 4.4)], 2)
    sink(t, [cp[1] if abs(cm(cp[1]).y) > abs(cm(cp[0]).y) else cp[0]], .4, .18, 2)
    for x in (-2.0, 0, 2.0): tube(t, (x, s * .5, 5.0), (x, s * 3.1, 5.0), .42, 10)
# ---------------------------------------------------------------- side filter houses above each track unit, following the shell
f_ = B("Filter houses", "sand", "dark", "panel"); lv = B("Filter louvres", "steel")
for tx, L in ((-24.5, 11.5), (-2, 14), (19.5, 12)):
    for s in (-1, 1):
        def hs(x, k):
            w, r, bt = (pl(SH[q], x) for q in ("w", "roof", "bot")); H = r - bt; z0 = bt + min(4.0, .47 * H) - .5; z1 = bt + .80 * H - .6
            return [(x, s * y, z) for y, z in ((w * .60, z0), (w + .2 - k * 1.3, z0), (w - .25 - k * 2.2, z1 - .9), (w - 1.0 - k * 2.4, z1), (.73 * w - .1, z1 + 1.1 - k * .9), (w * .60, z1 + .6 - k))]
        xs_ = [(-L / 2, 1), (-L / 2 + 1.4, 0), (-L / 6 + .2, 0), (L / 6 - .2, 0), (L / 2 - 1.4, 0), (L / 2, 1)]
        rows, _ = loft(f_, [hs(tx + d, k) for d, k in xs_])
        face = [r[1] for r in rows[1:4]]
        sink(f_, face, .3, .9, 1)
        for fc in face:
            co = [v.co * 1.5 for v in fc.verts]; x0, x1 = min(p.x for p in co), max(p.x for p in co); z0, z1 = min(p.z for p in co), max(p.z for p in co)
            for k in range(5):
                z = z0 + (k + .5) * (z1 - z0) / 5; xm = (x0 + x1) / 2; o = pl(SH["w"], xm)
                xr = []                                           # v06: a slat only spans the opening at its own height, so none pokes through the sloping corner
                for zz in (z - .3, z + .3):
                    q = [p.lerp(r_, (zz - p.z) / (r_.z - p.z)).x for p, r_ in zip(co, co[1:] + co[:1]) if abs(r_.z - p.z) > 1e-6 and 0 <= (zz - p.z) / (r_.z - p.z) <= 1]
                    if len(q) >= 2: xr.append((min(q), max(q)))
                if len(xr) < 2 or min(b for a, b in xr) - max(a for a, b in xr) < .4: continue
                xa, xb = max(a for a, b in xr), min(b for a, b in xr)
                a, e = (Vector((xx, s * (pl(SH["w"], xx) - .28 - .1 * k), z)) for xx in (xa - .1, xb + .1)); d = e - a
                box(lv, (a + e) / 2, d.length / 2, .07, .42, rot=d.to_track_quat('X', 'Z').to_matrix() @ Matrix.Rotation(s * math.radians(-38), 3, 'X'))
# ---------------------------------------------------------------- bridge: low armoured wheelhouse behind the nose, between the lifting posts
br = B("Bridge", "sand", "glass", "panel", "dark")
LV = [(15.0, 1.06), (21.6, 1.0), (22.0, .93), (22.5, .93), (24.7, .97, .3), (24.9, 1.03, .45), (25.7, 1.03, .45), (26.1, 1.0, .3), (26.4, .88, 0)]
rows, cp = tower(br, 17.6, 0, 12.6, 13.6, LV, 2.4, 6, 7)
sink(br, [f for f in rows[3] if f.calc_area() * 2.25 > 1.5], .16, .22, 1)
for f in rows[3]:
    if f.is_valid and f.calc_area() * 2.25 < 1.5: f.material_index = 3
for r in rows[5:6]:
    for f in r: f.material_index = 2
sink(br, [cp[1]], 1.2, .25, 2)
# ---------------------------------------------------------------- spice hold: vaulted cover in pairs of doors, hinge ribs between
hd = B("Spice hold", "sand", "dark", "orange", "steel")
HX = [-19.4, -17.6, -9.0, -.4, 8.2, 10.0]
def vault(x, k, o=0.0):
    base = 20.2; w, h = 6.9 - 1.6 * k + o, 4.9 - 2.6 * k + o
    return [(x, y * w, base + z * h) for y, z in ((-1, -.2), (-1, .38), (-.86, .70), (-.58, .92), (-.10, 1), (.10, 1), (.58, .92), (.86, .70), (1, .38), (1, -.2))]
rows, _ = loft(hd, [vault(x, 1 if i in (0, len(HX) - 1) else 0) for i, x in enumerate(HX)])
sink(hd, [r[j] for r in rows[1:4] for j in (0, 7)], .55, .22, 1)
for r in rows[1:4]:
    for js in ((1, 2, 3), (5, 6)): sink(hd, [r[j] for j in ((1, 2, 3) if js[0] == 1 else (5, 6, 7)) if r[j].is_valid and r[j].material_index != 1], .5, .16, 0, True)
for x in HX[1:-1]: loft(hd, [vault(x - .54, 0, .28), vault(x + .54, 0, .28)], mat=3)      # v06: 4 cm wider each way, so rib ends no longer share a plane with the door recesses
box(hd, (-4.7, 0, 25.15), 12.9, .45, .3, 3)
# ---------------------------------------------------------------- lifting posts: cast, flared into the shell
lp = B("Lifting posts", "steel", "orange")
for x in (-LUG_X, LUG_X):
    for s in (-1, 1):
        z0 = min(zs(x + a, s * LUG_Y + e) for a in (-2.6, 2.6) for e in (-2.6, 2.6)) - .4
        rows, _ = loft(lp, [rrect((x, s * LUG_Y, z), 3.0 * k, 3.0 * min(k, 1.05), .6 * min(k, 1.05)) for z, k in [(z0, 1.9), (z0 + 1.3, 1.45), (z0 + 2.4, 1.05), (23.6, .95), (23.9, .72), (24.3, .72), (24.6, 1.0), (LUG_TOP, 1.0)]])      # v06: the foot flares fore and aft only, clear of the bridge
        for f in rows[6]: f.material_index = 1
# ---------------------------------------------------------------- twin exhausts leaning aft, clear of the carrier's frame
ex = B("Exhausts", "panel", "dark", "steel")
for s in (-1, 1):
    z0 = zs(-30.5, s * 4.2) - 1.8
    rows, cp = tower(ex, -29.6, s * 4.4, 4.2, 5.0, [(z0, 1.25), (z0 + 2.4, 1.0, -.4), (23.6, .86, -2.6), (23.9, .98, -2.8), (24.9, .98, -3.3)], 1.3)
    sink(ex, [cp[1]], .35, 1.0, 1, True, 1)
    for k in range(3): box(ex, (-32.9, s * 4.4 + (k - 1) * 1.15, 24.45), 1.75, .12, .3, 2)
# ---------------------------------------------------------------- stern: unloading door with frame and chute
st = B("Stern door", "sand", "dark", "steel", "orange")
rows, cp = loft(st, [[(x, y, z) for y, z in ((-w + 1, lo), (w - 1, lo), (w, lo + 1), (w, hi - 1.6), (w - 1.6, hi), (-w + 1.6, hi), (-w, hi - 1.6), (-w, lo + 1))] for x, w, lo, hi in ((-31.0, 8.4, 4.4, 14.6), (-34.6, 7.8, 4.6, 14.0), (-36.4, 7.2, 5.0, 13.2))])
sink(st, [cp[1]], 1.1, 1.3, 1, True, 1)
for k in range(8): box(st, (-35.35, 0, 6.6 + k * .74), .16, 6.25, .29, 2)
prism(st, -4.6, 4.6, [(-35.6, 6.4), (-37.0, 5.2), (-37.0, 4.8), (-34.5, 4.8), (-34.5, 6.4)], 3)
# ---------------------------------------------------------------- lower bow: the nose closes down to the chassis, nothing stands in front of it
lb = B("Lower bow", "sand", "dark", "steel", "orange")
def bw(x, w, lo, hi, k=1.2): return [(x, y, z) for y, z in ((-w + k, lo), (w - k, lo), (w, lo + k), (w, hi - .4), (w - .6, hi), (-w + .6, hi), (-w, hi - .4), (-w, lo + k))]
def slope(b_, w0, w1, x0, z0, x1, z1, back):                       # a raked plate: bottom edge at x0, z0 and top edge at x1, z1
    q = lambda w, x, z: [(x, -w, z), (x, w, z)]
    f0, f1 = q(w0, x0, z0), q(w1, x1, z1); return loft(b_, [[f0[0], f0[1], f1[1], f1[0]], [(x - back, y, z) for x, y, z in (f0[0], f0[1], f1[1], f1[0])]])
rows, cp = slope(lb, 9.3, 9.3, 29.6, 4.7, 32.4, 10.4, 4.0)
sink(lb, [cp[0]], .9, .35, 0, True)
u = Vector((2.8, 0, 5.7)).normalized(); nrm_ = Vector((u.z, 0, -u.x))
R_ = Matrix((nrm_, Vector((0, 1, 0)), u)).transposed()
for k in range(4): box(lb, Vector((29.6, 0, 4.7)) + u * (1.75 + k * .95) - nrm_ * .22, .16, 6.6, .3, 2, R_)      # shutter over the front service bay
for s in (-1, 1):
    p = Vector((29.6, s * 8.35, 4.7)) + u * 1.5
    lathe_y(lb, p.x + .45, p.z, [(s * 7.95, .75), (s * 8.75, .75)], 14, 2); box(lb, p, .7, .9, .95, 2, R_)       # towing eyes
exec(compile(open(os.path.join(HERE, "sifter_v05.py"), encoding="utf-8-sig").read(), "sifter_v05.py", "exec"))
# ---------------------------------------------------------------- lamps set into cast hoods, walkways, rails, ladders
la = B("Lamp hoods", "panel", "lamp", "dark")
for s in (-1, 1):
    x, y = 28.4, s * 6.0; z = zs(x, y)
    rows, cp = loft(la, [[(xx, y + a, z + h) for a, h in ((-2.3, -.9 + dz), (2.3, -.9 + dz), (2.3, hi), (1.9, hi + .35), (-1.9, hi + .35), (-2.3, hi))] for xx, dz, hi in ((x - 3.0, .3, .75), (x + .9, -.9, .55))])
    sink(la, [cp[1]], .28, .45, 2, True, 2)
    for k in (-1, 0, 1): box(la, (x + .55, y + k * 1.25, z - .35), .12, .45, .38, 1)
    box(la, (-36.05, s * 6.6, 12.0), .5, .35, .3, 1)
wk = B("Walkways", "steel", "dark")
for s in (-1, 1):
    box(wk, (-4.7, s * 8.15, 21.95), 13.6, .95, .1)
    for x in range(-17, 9, 4): box(wk, (x, s * 8.1, 21.4), .12, .8, .6)
    rail(wk, [(-18.2, s * 9.0, 22.0), (8.8, s * 9.0, 22.0)])
    for x in (-13.6, 9.4):                                        # ways up the side, between the track units
        w = pl(SH["w"], x); wall = w + .45
        ladder(wk, (x, s * (wall + .5), 3.0), (x, s * (wall + .5), 13.4), (0, s, 0))
        box(wk, (x, s * (w - .9), 13.05), 1.6, 1.5, .1); rail(wk, [(x - 1.5, s * (w + .4), 13.1), (x - .7, s * (w + .4), 13.1)], step=.8); rail(wk, [(x + .7, s * (w + .4), 13.1), (x + 1.5, s * (w + .4), 13.1)], step=.8)
        h = shell_half(x, .4); P = [Vector((x, s * h[k][0], h[k][1])) for k in (4, 5, 6)]     # and on over the shell, plate by plate
        for p0, p1 in zip(P[:-1], P[1:]):
            u = (p1 - p0).normalized(); o = Vector((0, s * abs(u.z), abs(u.y))); ladder(wk, p0 + o * .45, p1 + o * .45, o)
HARV_PARTS = [n for n in PARTS]
