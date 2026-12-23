# Version 2 of the three palace materials: real block shapes, chipped edges, tooling marks, relief and blown sand, for close-ups. Same names of parts and same anchor as stone3.py.
# Lucas, 2026-12-22: "I'm setting you up to extra so you can make these textures really good."
import bpy
import stone3
from stone3 import W, tint, anchor, DUST
D = bpy.data
class Q(W):
    def rnd(s, a, b, seed):
        c = s.t.nodes.new("ShaderNodeCombineXYZ"); s.put(c.inputs[0], a); s.put(c.inputs[1], b); c.inputs[2].default_value = seed; w = s.t.nodes.new("ShaderNodeTexWhiteNoise"); w.noise_dimensions = "3D"; s.t.links.new(c.outputs[0], w.inputs["Vector"]); q = s.t.nodes.new("ShaderNodeSeparateColor"); s.t.links.new(w.outputs["Color"], q.inputs[0]); return q.outputs
    def sub(s, a, b): return s.math("SUBTRACT", a, b)
    def inv(s, a): return s.math("SUBTRACT", 1., a)
    def lerp(s, f, a, b): return s.add(s.mul(s.inv(f), a), s.mul(f, b))
    def grid(s, w, h, rag=0., ragk=5., wave=0., shift=.5, jig=0., split=None, seed=0.):
        """blocks with their own corner coordinates. Returns r (3 randoms per block), x and y from the block's middle in metres, d = distance to the nearest edge"""
        u, v = s.u, s.v
        if rag:
            a = s.sub(s.noise(ragk, 4., .62), .5); u = s.add(u, s.mul(a, rag)); v = s.add(v, s.mul(s.sub(s.noise(ragk * 1.13, 4., .62, .3), .5), rag))
        if wave: v = s.add(v, s.mul(s.math("SINE", s.mul(v, 1.83 / h)), wave * h))
        vr = s.math("DIVIDE", v, h); row = s.math("FLOOR", vr); y = s.mul(s.sub(s.sub(vr, row), .5), h)
        k = s.mul(s.math("FLOORED_MODULO", row, 2.), shift)
        if jig: k = s.add(k, s.mul(s.rnd(row, 3.7, seed + 11.)[0], jig))
        ur = s.add(s.math("DIVIDE", u, w), k); col = s.math("FLOOR", ur); fu = s.sub(ur, col)
        if split:
            p = s.add(split, s.mul(s.sub(s.rnd(col, row, seed + 5.)[0], .5), .30)); side = s.math("GREATER_THAN", fu, p); wide = s.lerp(side, p, s.inv(p)); mid = s.lerp(side, s.mul(p, .5), s.mul(s.add(1., p), .5)); x = s.mul(s.sub(fu, mid), w); half = s.mul(wide, w * .5); col = s.add(col, s.mul(side, .5))
        else: x = s.mul(s.sub(fu, .5), w); half = w * .5
        d = s.math("MINIMUM", s.sub(half, s.math("ABSOLUTE", x)), s.sub(h * .5, s.math("ABSOLUTE", y))); return s.rnd(col, row, seed), x, y, d
    def foot(s, med, h=2.6):
        """sand blown against the lowest metres"""
        return s.mul(s.ramp(s.add(s.z, s.mul(med, -1.8)), h, -.6), s.inv(s.flat))
    def tilt(s, normal, x, y, r, amount):
        """every plate leans a hair its own way, so low sun catches some and not others"""
        c = s.t.nodes.new("ShaderNodeCombineXYZ"); s.put(c.inputs[0], s.mul(s.sub(r[0], .5), amount)); s.put(c.inputs[1], s.mul(s.sub(r[1], .5), amount)); s.put(c.inputs[2], s.mul(s.sub(r[2], .5), amount)); a = s.t.nodes.new("ShaderNodeVectorMath"); a.operation = "ADD"; s.t.links.new(normal, a.inputs[0]); s.t.links.new(c.outputs[0], a.inputs[1]); b = s.t.nodes.new("ShaderNodeVectorMath"); b.operation = "NORMALIZE"; s.t.links.new(a.outputs[0], b.inputs[0]); return b.outputs[0]
SANDY = (.60, .415, .255)
BRICK = ((.285, .190, .122), (.465, .340, .228), (.610, .480, .345)); ROSE, GRAYS = (.470, .305, .215), (.395, .335, .262)
def brick(a, name="Palace stone 2 | brick"):
    n = Q(name, a); near = n.near(200, 900); close = n.near(25, 110); mid = n.near(900, 3200); r, x, y, d = n.grid(4.7, 1.08, .050, 5.2, .10, .37, .5, .5); r0, r1, r2 = r
    big = n.noise(.05, 4., .6); med = n.noise(1.5, 6., .62, .5, w=n.mul(r0, 37.)); fine = n.noise(17., 5., .70); grain = n.noise(120., 2., .7); lay = n.noise((.7, .7, 8.), 4., .6, 1.2, w=n.mul(r1, 91.)); pit = n.pits(19.)
    chip = n.ramp(n.noise(3.4, 5., .66), .54, .74); lip = n.add(.012, n.mul(chip, .075)); body = n.ramp(d, .004, n.add(.020, lip)); joint = n.ramp(d, .017, .004); worn = n.mul(n.inv(n.ramp(d, .010, n.add(.055, n.mul(chip, .10)))), n.inv(joint))
    t = n.lerp(mid, .5, r0); k = n.add(n.mul(t, .44), n.add(n.mul(big, .32), n.mul(med, .46))); c = n.mix(n.ramp(k, .22, .60), BRICK[0], BRICK[1]); c = n.mix(n.ramp(k, .58, .98), c, BRICK[2])
    c = n.mix(n.mul(n.ramp(r1, .70, .95), n.mul(mid, .55)), c, ROSE); c = n.mix(n.mul(n.ramp(r1, .28, .06), n.mul(mid, .55)), c, GRAYS)
    c = n.mix(n.mul(n.ramp(lay, .50, .70), .36), c, tint(BRICK[1], .66)); c = n.mix(n.mul(n.ramp(lay, .46, .32), .22), c, BRICK[2]); c = n.mix(n.mul(n.ramp(fine, .53, .72), .34), c, BRICK[0]); c = n.mix(n.mul(n.mul(n.ramp(grain, .56, .72), close), .30), c, tint(BRICK[2], 1.2)); c = n.mix(n.mul(n.mul(n.ramp(grain, .42, .28), close), .34), c, tint(BRICK[0], .62))
    hole = n.mul(n.mul(n.ramp(pit, .20, .05), n.ramp(med, .46, .60)), near); c = n.mix(n.mul(hole, .60), c, tint(BRICK[0], .50)); c = n.mix(n.mul(n.mul(worn, near), n.ramp(fine, .34, .62, .15, .62)), c, tint(BRICK[2], 1.10))
    # chisel marks, one direction per block
    an = n.mul(r2, 3.14159); st = n.add(n.mul(x, n.math("COSINE", an)), n.mul(y, n.math("SINE", an))); tool = n.mul(n.math("SINE", n.add(n.mul(st, 150.), n.mul(med, 14.))), n.mul(n.ramp(n.noise(.9, 3., .6), .44, .62), close))
    c = n.mix(n.mul(n.ramp(tool, -.2, -.9), .22), c, tint(BRICK[0], .8)); c = n.mix(n.mul(joint, n.add(.42, n.mul(near, .50))), c, n.mix(n.ramp(fine, .35, .62), (.085, .058, .038), (.235, .160, .098)))
    c, ro = n.weather(c, n.add(n.mul(med, .22), .68), med, big, tint(BRICK[0], .52), .42); f = n.mul(n.foot(med), n.ramp(fine, .30, .64, .45, 1.)); c = n.mix(n.mul(f, .72), c, SANDY)
    h = n.add(n.add(n.mul(body, 1.5), n.mul(n.mul(n.sub(r1, .5), body), .95)), n.mul(n.add(n.mul(n.mul(x, n.sub(r0, .5)), .55), n.mul(n.mul(y, n.sub(r2, .5)), 1.0)), body)); h = n.add(h, n.add(n.mul(med, .85), n.add(n.mul(fine, .34), n.add(n.mul(tool, .055), n.mul(hole, -.55)))))
    nn = n.bump(h, .0135, 1.); nn = n.bump(n.mul(n.add(grain, n.mul(fine, .8)), close), .0016, .9, nn); return n.finish(c, n.math("MAXIMUM", ro, n.mul(f, .92)), normal=n.tilt(nn, x, y, r, .035), spec=.26, view=BRICK[1])
STEEL = ((.345, .296, .240), (.525, .462, .380), (.665, .602, .512))
def plasteel(a, name="Palace stone 2 | plasteel"):
    n = Q(name, a); near = n.near(300, 1300); close = n.near(30, 130); mid = n.near(1500, 6000); R, X, Y, DD = n.grid(9.6, 4.8, seed=20.); r, x, y, d = n.grid(2.4, 1.2, seed=40.); r0, r1, r2 = r
    big = n.noise(.035, 4., .6); med = n.noise(.55, 6., .62, .6); fine = n.noise(13., 5., .66); grain = n.noise(150., 2., .7); fib = n.noise((2.2, 2.2, 60.), 4., .62, .15); fleck = n.pits(34.)
    seam = n.ramp(DD, .024, .012); lip = n.mul(n.ramp(DD, .075, .026), n.inv(seam)); ghost = n.mul(n.ramp(d, .011, .003), n.inv(seam)); P, g = n.lerp(mid, .5, R[0]), n.lerp(near, .5, r0)
    k = n.add(n.add(n.mul(P, .26), n.mul(g, .15)), n.add(n.mul(big, .42), n.mul(med, .20))); c = n.mix(n.ramp(k, .22, .54), STEEL[0], STEEL[1]); c = n.mix(n.ramp(k, .56, .88), c, STEEL[2])
    c = n.mix(n.mul(n.mul(n.ramp(fib, .52, .70), near), .24), c, tint(STEEL[0], .80)); c = n.mix(n.mul(n.mul(n.ramp(fib, .46, .30), near), .16), c, tint(STEEL[2], 1.12)); fl = n.mul(n.ramp(fleck, .20, .10), close); c = n.mix(n.mul(fl, .45), c, tint(STEEL[0], .50)); c = n.mix(n.mul(n.mul(n.ramp(grain, .60, .72), close), .40), c, tint(STEEL[2], 1.25))
    # scoured patches where sand has taken the sheen off
    sc = n.ramp(n.add(n.mul(n.noise(.21, 5., .64), .8), n.mul(fine, .22)), .50, .66); c = n.mix(n.mul(sc, .14), c, tint(STEEL[2], 1.02)); edge = n.mul(n.mul(lip, near), n.ramp(med, .35, .62, .30, .95)); c = n.mix(n.mul(edge, .62), c, tint(STEEL[2], 1.22)); c = n.mix(n.mul(n.mul(ghost, near), .42), c, tint(STEEL[0], .52)); c = n.mix(n.mul(seam, n.add(.45, n.mul(near, .48))), c, (.040, .031, .024))
    # small flush pins that hold each plate
    ax, ay = n.sub(4.45, n.math("ABSOLUTE", X)), n.sub(2.05, n.math("ABSOLUTE", Y)); pin = n.math("SQRT", n.add(n.mul(ax, ax), n.mul(ay, ay))); disc = n.mul(n.ramp(pin, .060, .052), near); rim = n.mul(n.mul(n.ramp(pin, .072, .062), n.inv(disc)), near); c = n.mix(n.mul(disc, .75), c, (.245, .180, .112)); c = n.mix(n.mul(rim, .85), c, (.045, .035, .027))
    ro = n.add(n.add(n.mul(med, .18), n.mul(fib, .18)), n.add(n.mul(g, .08), n.add(.27, n.mul(sc, .06)))); c, ro = n.weather(c, ro, med, big, tint(STEEL[0], .55), .34, .9); f = n.mul(n.foot(med), n.ramp(fine, .30, .64, .45, 1.)); c = n.mix(n.mul(f, .68), c, SANDY)
    h = n.add(n.mul(seam, -2.4), n.add(n.mul(ghost, -.42), n.add(n.mul(rim, -.6), n.add(n.mul(med, .42), n.add(n.mul(fine, .07), n.mul(n.mul(n.sub(r1, .5), n.ramp(d, .004, .03)), .16)))))); nn = n.bump(h, .014, .9); nn = n.bump(n.mul(n.add(n.mul(fib, .8), n.mul(grain, .25)), near), .0022, .55, nn)
    met = n.mul(n.sub(.30, n.mul(sc, .06)), n.inv(n.math("MAXIMUM", f, seam))); return n.finish(c, n.math("MAXIMUM", ro, n.mul(f, .92)), met, n.tilt(nn, X, Y, R, .055), .55, view=STEEL[1])
CAST = ((.165, .146, .126), (.275, .248, .216), (.395, .360, .315))
def plascrete(a, name="Palace stone 2 | plascrete"):
    n = Q(name, a); near = n.near(220, 900); close = n.near(25, 110); mid = n.near(1200, 5000); R, X, Y, DD = n.grid(6., 3., .030, 4., shift=0., seed=60.)
    big = n.noise(.045, 5., .62); med = n.noise(.8, 6., .66, .8); fine = n.noise(21., 5., .72); grain = n.noise(130., 2., .7); pit = n.pits(8.5); pit2 = n.pits(31.); stone_ = n.pits((26., 26., 26.))
    # poured in thin layers: soft, wavy bands, no board marks
    lay = n.noise((.10, .10, 1.7), 3., .5, .5, w=n.mul(R[0], 19.)); band = n.ramp(lay, .28, .72); P = n.lerp(mid, .5, R[1])
    seam = n.ramp(DD, .016, .005); arris = n.mul(n.ramp(DD, n.add(.030, n.mul(n.ramp(med, .5, .72), .10)), .012), n.inv(seam))
    k = n.add(n.add(n.mul(P, .20), n.mul(n.lerp(near, .5, band), .13)), n.add(n.mul(big, .40), n.mul(med, .44))); c = n.mix(n.ramp(k, .34, .66), CAST[0], CAST[1]); c = n.mix(n.ramp(k, .62, .96), c, CAST[2])
    # broken skin: the stones in the mix show
    raw = n.mul(n.ramp(n.add(n.mul(med, .7), n.mul(n.noise(.33, 4., .6), .5)), .735, .80), near); peb = n.ramp(stone_, .42, .20); pc = n.mix(n.ramp(n.noise(11., 1.), .40, .60), (.200, .150, .112), (.520, .470, .400)); c = n.mix(n.mul(raw, .50), c, n.mix(peb, tint(CAST[0], .75), pc))
    c = n.mix(n.mul(n.ramp(fine, .54, .74), .34), c, tint(CAST[0], .85)); c = n.mix(n.mul(n.mul(n.ramp(grain, .58, .72), close), .34), c, tint(CAST[2], 1.25))
    air = n.mul(n.math("MAXIMUM", n.mul(n.ramp(pit, .15, .06), n.ramp(med, .50, .62)), n.mul(n.ramp(pit2, .16, .07), n.ramp(fine, .50, .62))), near); c = n.mix(n.mul(air, .72), c, tint(CAST[0], .34))
    # tie holes, two by four in every lift, each with its own run-off stain
    fu = n.sub(n.math("FRACT", n.math("DIVIDE", n.add(X, 9.), 1.5)), .5); fv = n.sub(n.math("FRACT", n.math("DIVIDE", n.add(Y, 9.), 1.5)), .5); rr = n.math("SQRT", n.add(n.mul(fu, fu), n.mul(fv, fv))); wall = n.inv(n.flat); hole = n.mul(n.mul(n.ramp(rr, .024, .017), near), wall); cone = n.mul(n.mul(n.ramp(rr, .036, .024), near), wall); run = n.mul(n.mul(n.mul(n.ramp(n.math("ABSOLUTE", fu), .030, .004), n.ramp(fv, .0, -.46, 1., 0.)), n.math("LESS_THAN", fv, 0.)), n.mul(near, wall)); c = n.mix(n.mul(n.mul(run, n.ramp(med, .40, .60)), .40), c, tint(CAST[0], .50)); c = n.mix(n.mul(cone, .45), c, tint(CAST[0], .60)); c = n.mix(n.mul(hole, .92), c, (.022, .017, .013))
    c = n.mix(n.mul(n.mul(arris, near), .40), c, tint(CAST[2], 1.12)); c = n.mix(n.mul(seam, n.add(.32, n.mul(near, .45))), c, tint(CAST[0], .34)); c, ro = n.weather(c, n.add(n.mul(med, .12), .80), med, big, tint(CAST[0], .46), .50); f = n.mul(n.foot(med), n.ramp(fine, .30, .64, .45, 1.)); c = n.mix(n.mul(f, .72), c, SANDY)
    h = n.add(n.add(n.mul(seam, -1.5), n.mul(arris, -.35)), n.add(n.add(n.mul(med, .80), n.mul(band, .10)), n.add(n.mul(fine, .30), n.add(n.mul(cone, -1.3), n.mul(air, -.9))))); h = n.add(h, n.mul(raw, n.sub(n.mul(peb, .35), .50))); nn = n.bump(h, .0145, 1.); nn = n.bump(n.mul(n.add(grain, n.mul(fine, .8)), close), .0018, .9, nn)
    return n.finish(c, n.math("MAXIMUM", ro, n.mul(f, .92)), normal=n.tilt(nn, X, Y, R, .020), spec=.22, view=CAST[1])
def make(a): return {"brick": brick(a), "plasteel": plasteel(a), "plascrete": plascrete(a)}
