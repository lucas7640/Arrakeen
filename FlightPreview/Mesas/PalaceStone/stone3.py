# Three matching wall materials for the palace, the landing decks and Alia's tower: brick, plasteel, plascrete.
# Lucas, 2026-12-22: "We need a plasteel material for the entire palace and alias tower. Pretty much a mix between these sand bricks and the plastic look we see on the palace pyramid right now"; "This brick work looks too good to get rid of. I think we need a mix of bricks and plasteel and Plascement".
# All procedural. Coordinates come from the empty "Palace stone | anchor" (metres, turned with the palace), so walls need no UVs, courses line up around corners, and nothing swims when the city slides.
import bpy, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "RoyalPads"))
import mats
D = bpy.data; DUST = (.50, .335, .20)
class W(mats.N):
    """node builder with wall coordinates: s.u along the wall, s.v up (box mapping), s.far = 0 near, 1 far"""
    def __init__(s, name, anchor):
        super().__init__(name); T = s.t.nodes; L = s.t.links.new
        for n in T:
            if n.type == "TEX_COORD": n.object = anchor
        rot = T.new("ShaderNodeVectorRotate"); rot.rotation_type = "Z_AXIS"; rot.inputs["Angle"].default_value = -anchor.matrix_world.to_euler().z; L(s.geo.outputs["True Normal"], rot.inputs["Vector"])
        q = T.new("ShaderNodeSeparateXYZ"); L(rot.outputs[0], q.inputs[0]); s.nx, s.ny, s.nz = q.outputs
        ax, ay = s.math("ABSOLUTE", s.nx), s.math("ABSOLUTE", s.ny); side = s.math("GREATER_THAN", ax, ay); s.flat = s.math("GREATER_THAN", s.math("ABSOLUTE", s.nz), .8); wall = s.math("SUBTRACT", 1., s.flat); side = s.mul(side, wall)
        s.u = s.add(s.mul(s.x, s.math("SUBTRACT", 1., side)), s.mul(s.y, side)); s.v = s.add(s.mul(s.z, wall), s.mul(s.y, s.flat))
        cam = T.new("ShaderNodeCameraData"); s.dist = cam.outputs["View Distance"]
    def near(s, a, b): return s.ramp(s.dist, a / 1.5, b / 1.5, 1., 0.)          # 1 closer than a metres, 0 beyond b (city units are 1.5 m)
    def bricks(s, w, h, gap, soft=.1, wob=0., off=.5, sq=1., du=0., dv=0.):
        """returns tone per block (0..1) and joint (1 in the joint)"""
        c = s.t.nodes.new("ShaderNodeCombineXYZ"); s.put(c.inputs[0], s.add(s.u, du)); v = s.add(s.v, dv)
        if wob: v = s.add(v, s.mul(s.math("SINE", s.mul(v, 1.83 / h)), wob * h))
        s.put(c.inputs[1], v); n = s.t.nodes.new("ShaderNodeTexBrick"); s.t.links.new(c.outputs[0], n.inputs["Vector"]); n.offset = off; n.squash = sq; n.squash_frequency = 3
        for k, x in (("Scale", 1.), ("Mortar Size", gap), ("Mortar Smooth", soft), ("Bias", 0.), ("Brick Width", w), ("Row Height", h)): n.inputs[k].default_value = x
        n.inputs["Color1"].default_value = (0, 0, 0, 1); n.inputs["Color2"].default_value = (1, 1, 1, 1); n.inputs["Mortar"].default_value = (.5, .5, .5, 1); return n.outputs["Color"], n.outputs["Fac"]
    def weather(s, c, rough, med, big, dark, streak=.3, dust=1.):
        """rain and dust streaks down the walls, dust on ledges"""
        st = s.noise((.9, .9, .035), 4., .6); st = s.mul(s.mul(s.ramp(st, .52, .74), s.ramp(s.math("ABSOLUTE", s.nz), .75, .55)), streak); c = s.mix(st, c, dark)
        led = s.mul(s.mul(s.ramp(s.nz, .55, .95), s.ramp(s.add(big, s.mul(med, .3)), .50, .74)), .62 * dust); c = s.mix(led, c, DUST); return c, s.math("MAXIMUM", rough, s.mul(led, .9))
def tint(c, k): return tuple(min(1., v * k) for v in c)
BRICK = ((.30, .205, .135), (.47, .345, .235), (.60, .47, .335))      # the decks' own pale sandstone
def brick(a, name="Palace stone | brick"):
    n = W(name, a); t, j = n.bricks(2.35, 1.06, .011, .25, wob=.10, sq=1.34); near = n.near(260, 1100); mid = n.near(900, 3200)
    big = n.noise(.05, 4., .6); med = n.noise(1.5, 6., .62, .5, w=n.mul(t, 37.)); fine = n.noise(17., 4., .66); lay = n.noise((.7, .7, 8.), 4., .6, 1.2, w=n.mul(t, 91.)); t2 = n.mix(mid, (.5,) * 3, t)
    k = n.add(n.mul(t2, .46), n.add(n.mul(big, .34), n.mul(med, .42))); c = n.mix(n.ramp(k, .22, .60), BRICK[0], BRICK[1]); c = n.mix(n.ramp(k, .58, .98), c, BRICK[2]); c = n.mix(n.mul(n.ramp(lay, .50, .72), .30), c, tint(BRICK[1], .72)); c = n.mix(n.mul(n.ramp(fine, .52, .74), .26), c, BRICK[0])
    edge = n.ramp(j, .0, .5); c = n.mix(n.mul(n.mul(edge, near), n.ramp(med, .35, .60, 0., .5)), c, tint(BRICK[2], 1.12)); c = n.mix(n.mul(n.ramp(j, .55, .95), n.add(.30, n.mul(near, .55))), c, (.105, .072, .046))
    c, r = n.weather(c, n.add(n.mul(med, .22), .66), med, big, tint(BRICK[0], .60), .34); h = n.add(n.mul(n.ramp(j, .2, .9), -1.6), n.add(n.mul(med, .5), n.mul(fine, .22)))
    return n.finish(c, r, normal=n.bump(h, .020, .8), spec=.28, view=BRICK[1])
STEEL = ((.385, .328, .262), (.540, .474, .388), (.655, .590, .500))   # between the brick and the old, smooth ivory
def plasteel(a, name="Palace stone | plasteel"):
    n = W(name, a); P, J = n.bricks(9.6, 4.8, .030, .35, off=.5); g, gj = n.bricks(2.4, 1.2, .010, .6, off=.5); near = n.near(300, 1300); mid = n.near(1500, 6000)
    big = n.noise(.035, 4., .6); med = n.noise(.55, 5., .6, .6); fine = n.noise(13., 3., .6); fib = n.noise((3., 3., 46.), 3., .6)
    P2, g2 = n.mix(mid, (.5,) * 3, P), n.mix(near, (.5,) * 3, g)
    k = n.add(n.add(n.mul(P2, .26), n.mul(g2, .13)), n.add(n.mul(big, .44), n.mul(med, .26))); c = n.mix(n.ramp(k, .28, .56), STEEL[0], STEEL[1]); c = n.mix(n.ramp(k, .54, .84), c, STEEL[2])
    c = n.mix(n.mul(n.ramp(fib, .54, .72), .10), c, STEEL[0]); c = n.mix(n.mul(n.mul(n.ramp(gj, .3, .9), near), .26), c, tint(STEEL[0], .62)); lip = n.mul(n.ramp(J, .02, .4), near); c = n.mix(n.mul(lip, .40), c, tint(STEEL[2], 1.12)); c = n.mix(n.mul(n.ramp(J, .5, .9), n.add(.45, n.mul(near, .4))), c, (.070, .054, .040))
    r = n.add(n.add(n.mul(med, .20), n.mul(fib, .14)), n.add(n.mul(g2, .08), .20)); c, r = n.weather(c, r, med, big, tint(STEEL[0], .60), .24, .9); h = n.add(n.add(n.mul(n.ramp(J, .15, .9), -2.6), n.mul(n.ramp(gj, .1, .95), -.42)), n.add(n.mul(med, .30), n.mul(fine, .05)))
    return n.finish(c, r, .20, n.bump(h, .016, .75), .55, view=STEEL[1])
CAST = ((.180, .160, .138), (.285, .257, .224), (.385, .352, .308))
def plascrete(a, name="Palace stone | plascrete"):
    n = W(name, a); P, J = n.bricks(6.0, 3.0, .016, .4, off=0.); b, bj = n.bricks(6.0, .375, .005, .5, off=.0); near = n.near(220, 900); mid = n.near(1200, 5000)
    big = n.noise(.045, 5., .62); med = n.noise(.8, 6., .64, .8); fine = n.noise(21., 4., .7); pit = n.pits(9.); b2, P2 = n.mix(near, (.5,) * 3, b), n.mix(mid, (.5,) * 3, P)
    fu = n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", n.add(n.u, .75), 1.5)), .5); fv = n.math("SUBTRACT", n.math("FRACT", n.math("DIVIDE", n.add(n.v, .75), 1.5)), .5); d = n.math("SQRT", n.add(n.mul(fu, fu), n.mul(fv, fv))); hole = n.mul(n.mul(n.ramp(d, .026, .019), near), n.math("SUBTRACT", 1., n.flat))
    k = n.add(n.add(n.mul(P2, .16), n.mul(b2, .10)), n.add(n.mul(big, .48), n.mul(med, .42))); c = n.mix(n.ramp(k, .30, .60), CAST[0], CAST[1]); c = n.mix(n.ramp(k, .56, .86), c, CAST[2]); c = n.mix(n.mul(n.ramp(fine, .55, .76), .24), c, CAST[0])
    air = n.mul(n.mul(n.ramp(pit, .13, .05), n.ramp(med, .50, .64)), near); c = n.mix(n.mul(air, .6), c, tint(CAST[0], .45)); c = n.mix(n.mul(hole, .85), c, (.045, .034, .026)); c = n.mix(n.mul(n.ramp(J, .4, .9), n.add(.30, n.mul(near, .35))), c, tint(CAST[0], .42))
    c, r = n.weather(c, n.add(n.mul(med, .12), .80), med, big, tint(CAST[0], .52), .42); h = n.add(n.add(n.mul(n.ramp(J, .2, .9), -1.3), n.mul(n.ramp(bj, .1, .9), -.35)), n.add(n.add(n.mul(med, .45), n.mul(fine, .20)), n.add(n.mul(hole, -1.6), n.mul(air, -.8))))
    return n.finish(c, r, normal=n.bump(h, .016, .8), spec=.22, view=CAST[1])
def anchor(matrix, col):
    a = D.objects.get("Palace stone | anchor") or D.objects.new("Palace stone | anchor", None); a.empty_display_size = 20.; a.matrix_world = matrix
    if not a.users_collection: col.objects.link(a)
    bpy.context.view_layer.update(); return a
def make(a): return {"brick": brick(a), "plasteel": plasteel(a), "plascrete": plascrete(a)}
