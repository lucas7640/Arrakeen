# Irulan's deck, high on the sloped face of the palace. After Lucas's drawing: three round pads, a roof on paired columns, a deck on Roman columns.
from kit import *
import lower as L
ZU = 197.0; PADS = ((-55., -166.), (0., -166.), (55., -166.)); UP, YY, XX = L.UP, L.YY, L.XX
OUT = [(94., -203.), (94., -142.5), (91., -139.5), (-91., -139.5), (-94., -142.5), (-94., -203.)]

def shaft(s, x, y, z, h, r, M, n=72):
    """fluted column built of drums, square foot and stepped square head"""
    s.blocks([(x, y, z + .030 * h), (x, y, z + .072 * h)], [(1.62 * r, 1.62 * r, .030 * h - .004), (1.40 * r, 1.40 * r, .012 * h - .003)], M["gray"], c=.05, chip=.16); s.lathe((x, y, z), [(.084 * h, 1.10 * r), (.086 * h, 1.24 * r), (.094 * h, 1.30 * r), (.102 * h, 1.24 * r), (.104 * h, 1.10 * r)], M["sandstone"], n)
    a, b = .104 * h, .870 * h; k = max(4, int(round((b - a) / (1.35 * r)))); q = a + np.r_[0, np.cumsum(s.rg.uniform(.85, 1.15, k))]; q = a + (q - a) * (b - a) / (q[-1] - a); w = lambda t: r * (1.03 - .17 * ((t - a) / (b - a)) ** 1.5)
    for i, (e, f) in enumerate(zip(q, q[1:])):
        m = [(e + .004, w(e) * .965), (e + .030, w(e)), ((e + f) / 2, w((e + f) / 2)), (f - .030, w(f)), (f - .004, w(f) * .965)]; o = s.rg.uniform(-.006, .006, 2); s.lathe((x + o[0], y + o[1], z), m, M["sandstone"], 160, flute=(20, .085, 0, h))
    s.lathe((x, y, z), [(.870 * h, .90 * r), (.873 * h, .98 * r), (.882 * h, 1.0 * r), (.890 * h, .92 * r), (.893 * h, .92 * r)], M["gold"], n); c = lambda z0, z1, k: ((x, y, z + (z0 + z1) * h / 2), (k * r, k * r, (z1 - z0) * h / 2 - .004)); B = [c(.893, .925, 1.08), c(.925, .960, 1.34), c(.960, 1., 1.66)]; s.blocks([p for p, _ in B], [q for _, q in B], M["sandstone"], c=.05, chip=.12)

def paving(col, root, M):
    s = Stone("Upper deck | paving", col, 111); g = Stone("Upper deck | drains and joints", col, 112); m = Stone("Upper deck | landing rings of worn steel", col, 113); la = Stone("Upper deck | pad lamps", col, 114); pt = Stone("Upper deck | path to the door", col, 115)
    on = lambda x, y, r: np.min([np.hypot(x - a, y - b) for a, b in PADS], 0) < r
    L.rows(s, -92.2, 92.2, -201.8, -141.2, ZU, M["floor"], wid=(1.2, 1.9), lens=(1.8, 3.6), drop=lambda x, y: on(x, y, 17.4)); g.box((-92, -202, ZU - .45), (92, -141, ZU - .016), M["joint"], chip=0); g.box((-91.5, -143.37, ZU - .1), (91.5, -143.03, ZU - .010), M["dark"], chip=0)
    for cx, cy in PADS:
        L.ring(s, cx, cy, 17.05, 18.65, ZU - .3, ZU + .012, M["path"], 54, .02); L.ring(s, cx, cy, 16.72, 17.05, ZU - .3, ZU - .05, M["dark"], 60, tone=.5); L.ring(m, cx, cy, 16.75, 17.02, ZU - .05, ZU + .008, M["steel"], 1180, gap=.030, c=.003, chip=0, jit=0)
        for r0, r1, n, ph in ((14.4, 16.72, 44, .05), (11.8, 14.4, 36, 0), (9.02, 11.8, 28, .07), (6.2, 8.13, 22, .1), (4.3, 6.2, 16, 0), (1.1, 2.4, 10, .2)): L.ring(s, cx, cy, r0, r1, ZU - .3, ZU + .010, M["landing"], n, ph)
        L.ring(m, cx, cy, 8.15, 9.0, ZU - .3, ZU + .016, M["steel"], 36, 0., gap=.006, c=.010, chip=0, jit=.001); a = np.arange(36) * pi / 18
        for q in (8.145, 9.005): m.lathe((cx, cy, ZU + .010), [(-.06, q + .055), (.006, q + .055), (.010, q + .048), (.010, q - .048), (.006, q - .055), (-.06, q - .055)], M["bronze"], 160, tone=.5)
        for r in (8.30, 8.85):
            for da in (.025, -.025): m.blocks(np.c_[cx + r * np.cos(a + da), cy + r * np.sin(a + da), np.full(36, ZU + .018)], np.tile([.028, .028, .007], (36, 1)), M["steel"], X=np.c_[np.cos(a), np.sin(a), a * 0], c=.006, chip=0)
        for q, mt in ((0, "path"), (1, "gray")): [L.ring(s, cx, cy, 2.4, 4.3, ZU - .3, ZU + .010, M[mt], 1, spans=[(2 * i + q) * pi / 8, (2 * i + q + .5) * pi / 8, (2 * i + q + 1) * pi / 8]) for i in range(8)]
        m.lathe((cx, cy, ZU + .01), [(-.3, 1.08), (.004, 1.08), (.012, 1.06), (.012, .94), (.004, .93), (-.05, .92), (-.05, .1)], M["bronze"], 64, tone=.4); L.ring(m, cx, cy, .40, .92, ZU - .04, ZU + .016, M["bronze"], 40, gap=.035, c=.006, chip=0, jit=0); m.lathe((cx, cy, ZU + .01), [(-.05, .39), (.012, .37), (.014, .16), (.030, .14), (.030, .02)], M["bronze"], 40)
        for i in range(12):
            t = (i + .5) * pi / 6; p = (cx + 17.85 * cos(t), cy + 17.85 * sin(t), ZU + .012); la.lathe(p, [(-.02, .115), (.010, .115), (.014, .105), (.014, .080), (.006, .076)], M["bronze"], 28, tone=.5); la.lathe(p, [(-.01, .076), (.008, .074), (.012, .05), (.013, .01)], M["lamp"], 20)
        for i in range(8): t = (i + .5) * pi / 4 + .12; p = (cx + 13.1 * cos(t), cy + 13.1 * sin(t), ZU + .010); m.lathe(p, [(-.02, .20), (.008, .20), (.012, .19), (.012, .165), (-.03, .150), (-.04, .02)], M["steel"], 32, tone=.4); L.torus(m, (p[0], p[1], ZU + .022), .095, .017, M["steel"], tilt=(.1 * cos(3 * t), .1 * sin(3 * t)))
    L.strip(pt, -58., 58., -189.8, -186.2, ZU + .006, M, core=1.6); L.strip(pt, -2.2, 2.2, -200.6, -189.9, ZU + .004, M, along="y", core=2.2)
    for x in np.arange(-56, 56.1, 5.6): [(la.blocks([(x, y, ZU + .016)], [(.16, .045, .012)], M["bronze"], c=.004, chip=0), la.blocks([(x, y, ZU + .022)], [(.13, .022, .010)], M["lamp"], c=.003, chip=0)) for y in (-189.665, -186.335)]
    L.grate(g, -91.5, 91.5, -143.2, .34, ZU + .012, M); [q.done(root) for q in (s, g, m, la, pt)]

def below(col, root, M):
    s = Stone("Upper deck | beam, columns and footing", col, 121)
    # second, deeper beam under the cornice
    for a, b, n, w in (((-90.4, -142.4, 0), (90.4, -142.4, 0), YY, None), ((90.4, -200., 0), (90.4, -142.4, 0), XX, None), ((-90.4, -200., 0), (-90.4, -142.4, 0), (-1, 0, 0), None)):
        a, b = A3(*a), A3(*b); u = unit(b - a); Ln = np.linalg.norm(b - a); mid = (n is not YY); s.ashlar(a + A3(0, 0, 183.9), u, UP, n, (0, Ln), (0, 7.5), M["sandstone"], course=(2.0, 1.45), lens=(2.4, 4.2), depth=1., jit=.02, c=.06, chip=.10)
        pr = soft([(-1.5, 182.95), (.35, 182.95), (.55, 183.15), (.55, 183.75), (.35, 183.95), (-1.5, 183.95)], .08); s.course(a, b, n, pr, M["sandstone"], (2.4, 3.8), m0=0. if mid else 1., m1=1., jit=.01, c=.04); s.course(a, b, n, soft([(-1., 187.55), (.16, 187.55), (.26, 187.7), (.16, 187.95), (-1., 187.95)], .04), M["green"], (2.4, 3.4), m0=0. if mid else 1., m1=1.)
    s.box((-89.6, -216., 183.2), (89.6, -143.2, 191.6), M["gray"], chip=0, tone=.4)
    X = np.linspace(-81, 81, 10)
    for x in X: shaft(s, x, -154., 157., 26., 2.95, M)
    # beams from column to slope, so the deck sits on something
    for x in X: s.box((x - 1.9, -196., 181.4), (x + 1.9, -150.4, 183.0), M["sandstone"], c=.10)
    # footing: three great steps
    for z0, z1, y, hw, mt in ((140., 146.2, -146.2, 93.5, "gray"), (146.2, 152.0, -147.6, 92.2, "sandstone"), (152.0, 156.2, -148.8, 91.0, "sandstone")):
        s.ashlar((0, y, z0), XX, unit((0, -.03, 1)), YY, (-hw, hw), (0, z1 - z0 - .5), M[mt], course=(1.9, 1.4), lens=(2.4, 4.2), depth=.9, jit=.02, c=.06, chip=.12); s.box((-hw + .4, -185., z0), (hw - .4, y - .6, z1), M["gray"], chip=0, tone=.35)
        for q in (-1, 1): s.ashlar((q * hw, -186., z0), YY, UP, (q, 0, 0), (0, 186 + y - .1), (0, z1 - z0 - .5), M[mt], course=(1.9, 1.4), lens=(2.4, 4.2), depth=.7, jit=.02, c=.06); s.course((q * hw, -186., 0), (q * hw, y - .1, 0), (q, 0, 0), soft([(-3., z1 - .5), (.25, z1 - .5), (.35, z1 - .35), (.30, z1 - .02), (-3., z1)], .06), M["sandstone"], (2.4, 3.8), m1=1., jit=.01)
        s.course((-hw, y - .1, 0), (hw, y - .1, 0), YY, soft([(-3., z1 - .5), (.25, z1 - .5), (.35, z1 - .35), (.30, z1 - .02), (-3., z1)], .06), M["sandstone"], (2.4, 3.8), m0=1., m1=1., jit=.01)
    s.box((-90.6, -186., 156.0), (90.6, -149.4, 156.98), M["sandstone"], c=.08, tone=.6); s.done(root)

def gallery(col, root, M):
    """the covered walk at the back: a door that steps in, niches, paired columns at both ends and a heavy roof"""
    s = Stone("Upper deck | gallery wall", col, 131); c = Stone("Upper deck | gallery columns and roof", col, 132); e = Stone("Upper deck | gallery bronze and doors", col, 133); z = ZU; yw = -199.6
    bay = (14.6, 23.2, 31.8, 40.4); hw = 46.0
    for sg in (-1, 1):
        s.ashlar((0, yw, z), (sg, 0, 0), UP, YY, (7.0, hw), (0, 18.2), M["sandstone"], holes=[(x - 2.2, x + 2.2, .5, 12.6) for x in bay], course=(1.6, 1.1, 1.4), lens=(1.6, 3.0), depth=.8, c=.045, chip=.09); s.ashlar((sg * hw, 0, z), YY, UP, (sg, 0, 0), (-222., yw), (0, 18.2), M["sandstone"], course=(1.6, 1.1, 1.4), lens=(1.8, 3.2), depth=.6, c=.045); s.ashlar((0, yw + .55, z), (sg, 0, 0), UP, YY, (7.0, hw + .5), (0, 1.55), M["gray"], holes=[(x - 2.2, x + 2.2, .5, 2) for x in bay], course=(1.6,), lens=(2., 3.4), depth=.6, c=.05, chip=.12)
        for i, x in enumerate(bay):
            o = (sg * x, 0, z + .5); L.frame(s, o, XX, YY, 1.75, 2.5, 11.2, 12.4, yw - 2.2, yw - .9, M["gray"], seed=140 + i); s.box((sg * x - 2.6, yw - 3.4, z), (sg * x + 2.6, yw + .3, z + .5), M["sandstone"], c=.03); s.box((sg * x - 2.0, yw - 3.2, z + .4), (sg * x + 2.0, yw - 2.2, z + 12.2), M["green"], chip=0, tone=.5); s.relief((sg * x, yw - 2.2, z + 7.4), XX, UP, YY, 2.9, 6.4, sun_dunes(2.9, 6.4, 5), M["green"], res=.04, depth=.15)
            e.lathe((sg * x, yw - .85, z + .5), [(0, .38), (.05, .38), (.08, .28), (.34, .19), (.58, .27), (.67, .45), (.74, .48), (.76, .45), (.70, .38)], M["bronze"], 40, tone=.4); e.lathe((sg * x, yw - .85, z + .5), [(.68, .39), (.72, .34), (.74, .17), (.745, .02)], M["lamp"], 28)
        for x in (57.4, 74.0):
            for y in (-199.6, -192.0): shaft(c, sg * x, y, z, 17.6, 1.55, M)
        c.box((sg * 65.7 - 11.3, -201.6, z + 17.55), (sg * 65.7 + 11.3, -197.6, z + 18.35), M["sandstone"], c=.06); c.box((sg * 65.7 - 11.3, -194., z + 17.55), (sg * 65.7 + 11.3, -190., z + 18.35), M["sandstone"], c=.06)
        L.banner(sg * 8.7, -194.2, z + 16.2, 2.6, 10.6, col, root, M, 60 + sg, "Upper deck"); e.box((sg * 8.7 - 1.5, -194.3, z + 16.2), (sg * 8.7 + 1.5, -194.16, z + 16.34), M["bronze"], c=.03, chip=0)
    # portal
    o = (0, 0, z); P = ((6.9, 9.8, 14.4, 18.2, -197.4, -195.0, "sandstone"), (6.25, 7.3, 13.2, 14.8, -199.0, -197.0, "green"), (5.6, 6.65, 12.1, 13.6, -200.5, -198.6, "sandstone"), (5.02, 6.0, 11.1, 12.5, -201.6, -200.1, "gray"))
    for k, (w0, w1, h0, h1, y0, y1, mt) in enumerate(P): L.frame(s, o, XX, YY, w0, w1, h0, h1, y0, y1, M[mt], seed=150 + k, c=.05)
    for sg in (-1, 1): s.ashlar((sg * 9.8, 0, z), YY, UP, (sg, 0, 0), (-200., -195.05), (0, 18.2), M["sandstone"], course=(1.6, 1.1, 1.4), depth=.4, c=.045)
    s.relief((0, -194.98, z + 16.5), XX, UP, YY, 13., 2.2, ripples(.60, .30), M["sandstone"], res=.05, depth=.16)
    for q in (-5.0, .02): L.leaf(e, (q, -201.5, z), XX, YY, 4.98, 11.0, M, 2, 5, wicket=(2.4, 1.1, 2.15) if q > 0 else None)
    # roof: soffit beams, green band, carved band, great cornice, all round
    a = [(-80., -222.), (-80., -189.4), (80., -189.4), (80., -222.)]; b = [(-1, 0, 0), YY, XX]
    c.box((-79., -224., z + 18.3), (79., -190.4, z + 23.4), M["gray"], chip=0, tone=.4)
    for x in np.arange(-76, 76.1, 5.07): c.box((x - .55, -199., z + 17.5), (x + .55, -190.1, z + 18.4), M["sandstone"], c=.06)
    t_ = np.linspace(0, 1, 8); cav = [(-1.6, z + 21.1), (.0, z + 21.1), (.05, z + 21.35)] + [(.05 + 1.75 * (1 - cos(q * pi / 2)), z + 21.35 + 1.45 * sin(q * pi / 2)) for q in t_[1:]] + [(1.95, z + 22.85), (1.95, z + 23.7), (1.75, z + 24.0), (-1.6, z + 24.0)]
    for i, n in enumerate(b):
        p, q = (*a[i], 0), (*a[i + 1], 0); m0, m1 = (0. if i == 0 else 1.), (0. if i == 2 else 1.); f = lambda pr, mt, ln, **k: c.course(p, q, n, pr, M[mt], ln, m0=m0, m1=m1, **k)
        f(soft([(-1.4, z + 18.1), (-.1, z + 18.1), (-.1, z + 18.9), (.05, z + 18.95), (.05, z + 19.4), (-1.4, z + 19.4)], .03), "sandstone", (2.6, 4.2), jit=.01); f(soft([(-1.4, z + 19.4), (.18, z + 19.4), (.28, z + 19.52), (.18, z + 19.7), (-1.4, z + 19.7)], .04), "green", (2.4, 3.4)); f([(-1.4, z + 19.7), (-.30, z + 19.7), (-.30, z + 21.1), (-1.4, z + 21.1)], "gray", (3., 4.)); f(cav, "sandstone", (2.4, 3.8), jit=.012, c=.04)
        P_, Q_ = A3(*p), A3(*q); u = unit(Q_ - P_); l = c.cuts(.6, np.linalg.norm(Q_ - P_) - .6, 5.0, 6.2)
        for x0, x1 in zip(l, l[1:]): c.relief(P_ + u * (x0 + x1) / 2 - A3(*n) * .30 + A3(0, 0, z + 20.4), u, UP, n, x1 - x0 - .4, 1.28, ripples(.50, .28), M["sandstone"], res=.07, depth=.14, tone=.3 + .4 * c.rg.random())
        for x in l: c.blocks([P_ + u * x - A3(*n) * .15 + A3(0, 0, z + 20.4)], [(.20, .22, .69)], M["sandstone"], X=u, c=.04)
    c.box((-78., -226., z + 23.3), (78., -191., z + 23.9), M["gray"], chip=0, tone=.5)
    [q.done(root) for q in (s, c, e)]
def drifts(col, root, M):
    s = Stone("Upper deck | blown sand", col, 141); i = 0
    for P, n, w, h in (([(-91.9, -201.), (-91.9, -143.)], (1, 0), 1.4, .18), ([(91.9, -201.), (91.9, -143.)], (-1, 0), 1.6, .24), ([(-90., -141.4), (90., -141.4)], (0, -1), 1.2, .13), ([(-46., -199.), (-10.2, -199.)], (0, 1), 1.2, .13), ([(46., -199.), (10.2, -199.)], (0, 1), 1.4, .16), ([(-92., -201.4), (-47., -201.4)], (0, 1), 2.2, .30), ([(92., -201.4), (47., -201.4)], (0, 1), 2.4, .34)): L.drift(s, P, n, w, h, M["sand"], 400 + i, ZU); i += 1
    s.done(root)
def build(col, root, M):
    import time, mathutils
    for f in (paving, below, gallery, drifts): t = time.time(); f(col, root, M); print("UPPER", f.__name__, round(time.time() - t, 1), "s")
    L.edges(col, root, M, OUT=OUT, name="Upper deck", shift=(0, 0, ZU - 22.91), core=[(92., -203.), (92., -141.5), (-92., -141.5), (-92., -203.)], start=1.0, middle=(0, -180))
    def area(n, p, to, size, e, c=(1., .58, .27)): l = D.lights.new(n, "AREA"); l.size = size; l.energy = e; l.color = c; o = D.objects.new(n, l); col.objects.link(o); o.parent = root; o.location = p; o.rotation_euler = mathutils.Vector(tuple(A3(*to) - A3(*p))).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.visible_glossy = False
    for sg in (-1, 1):
        for x in (14.6, 23.2, 31.8, 40.4): area("Upper deck | niche lamp", (sg * x, -200.4, ZU + 1.4), (sg * x, -201.4, ZU + 9), .4, 80)
    area("Upper deck | portal lamp", (0, -195.6, ZU + 13.2), (0, -200.6, ZU + 1), 4., 190)
