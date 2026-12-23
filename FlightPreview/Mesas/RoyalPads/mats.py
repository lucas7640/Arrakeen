# Materials for the palace landing decks. All procedural, in real metres of the palace frame; the wear map is painted in marks.py.
import bpy
D = bpy.data
class N:
    """short node builder"""
    def __init__(s, name):
        s.m = D.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new("ShaderNodeOutputMaterial"); s.co = s.t.nodes.new("ShaderNodeTexCoord").outputs["Object"]; s.geo = s.t.nodes.new("ShaderNodeNewGeometry"); sep = s.t.nodes.new("ShaderNodeSeparateXYZ"); s.t.links.new(s.co, sep.inputs[0]); s.x, s.y, s.z = sep.outputs
    def put(s, sock, v):
        if hasattr(v, "is_linked") or hasattr(v, "links"): s.t.links.new(v, sock)
        else: sock.default_value = v
    def math(s, op, a, b=0., c=0., clamp=False):
        n = s.t.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in zip(n.inputs, (a, b, c)): s.put(i, v)
        return n.outputs[0]
    def add(s, a, b): return s.math("ADD", a, b)
    def mul(s, a, b): return s.math("MULTIPLY", a, b)
    def ramp(s, v, a, b, lo=0., hi=1.):
        n = s.t.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
        for k, w in (("Value", v), ("From Min", a), ("From Max", b), ("To Min", lo), ("To Max", hi)): s.put(n.inputs[k], w)
        return n.outputs[0]
    def mix(s, f, a, b, mode="MIX"):
        n = s.t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode; n.clamp_factor = True; s.put(n.inputs[0], f); s.put(n.inputs[6], (*a, 1) if isinstance(a, tuple) else a); s.put(n.inputs[7], (*b, 1) if isinstance(b, tuple) else b); return n.outputs[2]
    def scale(s, k):
        n = s.t.nodes.new("ShaderNodeVectorMath"); n.operation = "MULTIPLY"; s.t.links.new(s.co, n.inputs[0]); n.inputs[1].default_value = k if isinstance(k, tuple) else (k, k, k); return n.outputs[0]
    def noise(s, k, detail=5., rough=.55, dist=0., w=None):
        n = s.t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = dist; s.t.links.new(s.scale(k), n.inputs["Vector"])
        if w is not None: n.noise_dimensions = "4D"; s.put(n.inputs["W"], w)
        return n.outputs[0]
    def pits(s, k, w=None):
        n = s.t.nodes.new("ShaderNodeTexVoronoi"); n.inputs["Scale"].default_value = 1.; s.t.links.new(s.scale(k), n.inputs["Vector"]); return n.outputs["Distance"]
    def attr(s, n): a = s.t.nodes.new("ShaderNodeAttribute"); a.attribute_name = n; return a.outputs["Fac"]
    def image(s, img, x0, y0, w, h):
        c = s.t.nodes.new("ShaderNodeCombineXYZ"); s.put(c.inputs[0], s.math("DIVIDE", s.math("SUBTRACT", s.x, x0), w)); s.put(c.inputs[1], s.math("DIVIDE", s.math("SUBTRACT", s.y, y0), h)); out = []
        for i in img:
            n = s.t.nodes.new("ShaderNodeTexImage"); n.image = i; n.interpolation = "Linear"; n.extension = "EXTEND"; s.t.links.new(c.outputs[0], n.inputs[0]); q = s.t.nodes.new("ShaderNodeSeparateColor"); s.t.links.new(n.outputs[0], q.inputs[0]); out.append(q)
        return out[0].outputs[0], out[0].outputs[1], out[0].outputs[2], out[1].outputs[0]
    def up(s): q = s.t.nodes.new("ShaderNodeSeparateXYZ"); s.t.links.new(s.geo.outputs["Normal"], q.inputs[0]); return q.outputs[2]
    def bump(s, h, dist, strength=1., normal=None):
        n = s.t.nodes.new("ShaderNodeBump"); n.inputs["Distance"].default_value = dist; n.inputs["Strength"].default_value = strength; s.put(n.inputs["Height"], h)
        if normal is not None: s.t.links.new(normal, n.inputs["Normal"])
        return n.outputs[0]
    def finish(s, col, rough=.8, metal=0., normal=None, spec=.35, emit=None, power=0., sheen=0., view=(.6, .5, .4)):
        b = s.t.nodes.new("ShaderNodeBsdfPrincipled"); s.put(b.inputs["Base Color"], (*col, 1) if isinstance(col, tuple) else col); s.put(b.inputs["Roughness"], rough); s.put(b.inputs["Metallic"], metal); b.inputs["Specular IOR Level"].default_value = spec
        if normal is not None: s.t.links.new(normal, b.inputs["Normal"])
        if emit: b.inputs["Emission Color"].default_value = (*emit, 1); s.put(b.inputs["Emission Strength"], power)
        if sheen: b.inputs["Sheen Weight"].default_value = sheen
        s.t.links.new(b.outputs[0], s.out.inputs[0]); s.m.diffuse_color = (*view, 1); return s.m

SAND = (.50, .30, .165)
def stone(name, dark, mid, light, floor, img=None, area=None, layers=.35, wet=1., polish=0., vary=1., sandy=1., scale=1.):
    """cut stone. floor = height where dust gathers. img = painted wear map for floors"""
    n = N(name); t = n.attr("tone"); e = n.attr("edge"); big = n.noise(.16 * scale, 5., .6); med = n.noise(1.7 * scale, 7., .62, .6, w=n.mul(t, 37.)); fine = n.noise(17., 6., .68); grain = n.noise(95., 2., .6); lay = n.noise((.8, .8, 9.), 5., .62, 1.4, w=n.mul(t, 91.)); pit = n.pits(24.)
    k = n.add(n.mul(t, .46 * vary), n.add(n.mul(big, .34), n.mul(med, .42))); c = n.mix(n.ramp(k, .22, .60), dark, mid); c = n.mix(n.ramp(k, .58, .98), c, light)
    c = n.mix(n.mul(n.ramp(lay, .50, .72), layers), c, tuple(v * .72 for v in mid)); c = n.mix(n.mul(n.ramp(lay, .46, .30), layers * .6), c, light)
    c = n.mix(n.mul(n.ramp(fine, .52, .74), .28), c, dark); c = n.mix(n.mul(n.ramp(pit, .16, .06), .45), c, tuple(v * .5 for v in dark))
    # streaks that run down upright faces, only where noise lets them
    up = n.up(); side = n.ramp(n.math("ABSOLUTE", up), .55, .25); st = n.noise((1.5, 1.5, .05), 5., .6); st = n.mul(n.mul(n.ramp(st, .54, .72), side), .38 * wet); c = n.mix(st, c, tuple(v * .55 for v in dark))
    # worn, lighter edges
    c = n.mix(n.mul(e, n.ramp(med, .30, .62, .10, .55)), c, tuple(min(1, v * 1.18) for v in light)); rough = n.add(n.mul(med, .22), .66 - .42 * polish)
    # dust on ledges and near the floor
    low = n.ramp(n.add(n.z, n.mul(med, -1.6)), floor + 1.5, floor - .7); ledge = n.mul(n.ramp(up, .55, .95), n.ramp(big, .42, .60)); d = n.math("MAXIMUM", n.mul(low, .62), n.mul(ledge, .45)); d = n.mul(d, n.ramp(fine, .30, .60, .55, 1.)); d = n.mul(d, sandy)
    h = n.add(n.mul(med, .5), n.add(n.mul(fine, .28), n.add(n.mul(n.ramp(pit, .0, .16), .16), n.mul(n.noise(4.6, 4., .6), .5))))
    if img is not None:
        soot, scuff, sand, damp = n.image(img, *area); soot = n.ramp(soot, .01, .50); scuff = n.ramp(scuff, .03, .60); sand = n.ramp(n.add(sand, n.mul(n.add(fine, -.5), .5)), .16, .62); wob = n.ramp(fine, .25, .70, .45, 1.15); top = n.ramp(up, .5, .9)
        c = n.mix(n.mul(n.mul(damp, top), .55), c, tuple(v * .42 for v in dark)); c = n.mix(n.math("MULTIPLY", n.mul(n.mul(soot, wob), top), .90, clamp=True), c, (.022, .019, .017)); c = n.mix(n.mul(n.mul(scuff, n.ramp(grain, .30, .55)), .75), c, tuple(min(1, v * 1.35) for v in light)); rough = n.add(rough, n.mul(n.mul(damp, top), -.22)); d = n.math("MAXIMUM", n.mul(d, .35), n.mul(n.mul(sand, top), .94), clamp=True)
    c = n.mix(d, c, n.mix(n.ramp(grain, .3, .7), SAND if img is None else (.68, .455, .265), tuple(v * .80 for v in SAND) if img is None else (.54, .35, .20))); rough = n.math("MAXIMUM", rough, n.mul(d, .92))
    nn = n.bump(h, .020, .75); nn = n.bump(n.add(n.mul(grain, .6), n.mul(fine, .6)), .0022, .8, nn); return n.finish(c, rough, normal=nn, spec=.28 + .3 * polish, view=mid)
def metal(name, base, worn, rough=.42, patina=None, floor=None, bright=.55):
    n = N(name); t = n.attr("tone"); e = n.attr("edge"); a = n.noise(1.9, 6., .62, w=n.mul(t, 23.)); f = n.noise(22., 5., .65); g = n.noise((60., 4., 60.), 3., .6)
    c = n.mix(n.ramp(n.add(n.mul(a, .8), n.mul(t, .25)), .30, .70), tuple(v * .55 for v in base), base); m = n.math("MAXIMUM", n.mul(e, n.ramp(a, .30, .55, .25, 1.)), n.ramp(f, .60, .76, 0., .5)); c = n.mix(n.mul(m, bright), c, worn); met = .95; r = n.add(n.mul(f, .28), rough - .12)
    if patina: p = n.mul(n.ramp(n.noise(7.5, 7., .7), .42, .78), n.ramp(f, .30, .62)); c = n.mix(n.mul(p, .55), c, patina); met = n.add(n.mul(p, -.45), .95); r = n.add(r, n.mul(p, .3))
    up = n.up(); d = n.mul(n.ramp(up, .6, .95), n.ramp(n.noise(.7, 5.), .42, .62, .06, .62)); c = n.mix(d, c, SAND); met = n.math("SUBTRACT", met, d, clamp=True); r = n.math("MAXIMUM", r, n.mul(d, .9))
    return n.finish(c, r, met, n.bump(n.add(n.mul(f, .5), n.mul(g, .3)), .0025, .6), .5, view=base)
def cloth(name, col, trim):
    n = N(name); f = n.noise(9., 5., .6); w = n.noise((260., 260., 34.), 2., .5); e = n.attr("tone"); c = n.mix(n.ramp(f, .3, .7), tuple(v * .72 for v in col), col); c = n.mix(n.ramp(e, .70, .74), c, trim); c = n.mix(n.ramp(n.noise(.55, 5.), .50, .72, 0., .34), c, SAND)
    return n.finish(c, .86, normal=n.bump(n.add(w, n.mul(f, .6)), .0016, .6), spec=.2, sheen=.35, view=col)
def sand(name="Pads | blown sand"):
    n = N(name); a = n.noise(1.3, 6., .6); g = n.noise(210., 2., .7); rp = n.noise((7., 1.6, 2.), 4., .55, 1.2); c = n.mix(n.ramp(a, .3, .7), tuple(v * .84 for v in SAND), SAND); c = n.mix(n.ramp(g, .58, .72, 0., .5), c, (.62, .42, .25)); c = n.mix(n.ramp(g, .40, .28, 0., .5), c, (.20, .11, .06)); return n.finish(c, .95, normal=n.bump(n.add(n.mul(rp, 1.), n.mul(g, .10)), .012, .55), spec=.15, view=SAND)
def lamp(name="Pads | warm lamp glass", power=3.2, col=(1., .47, .15)): n = N(name); return n.finish((.8, .55, .30), .35, emit=col, power=power, view=col)
def plain(name, col, rough=.7, metal=0.): n = N(name); return n.finish(col, rough, metal, view=col)
def make(floor, img=None, area=None, tag=""):
    M = {}
    M["sandstone"] = stone(f"Pads{tag} | pale sandstone", (.30, .205, .135), (.47, .345, .235), (.60, .47, .335), floor)
    M["gray"] = stone(f"Pads{tag} | weathered gray stone", (.085, .078, .072), (.165, .150, .135), (.265, .242, .215), floor, layers=.15)
    M["green"] = stone(f"Pads{tag} | Atreides green granite", (.008, .026, .018), (.016, .052, .034), (.040, .100, .068), floor, layers=.0, wet=.5, polish=.62, vary=.6, sandy=.7)
    M["floor"] = stone(f"Pads{tag} | deck paving", (.118, .104, .090), (.215, .188, .158), (.320, .283, .236), floor - 9, img, area, layers=.12)
    M["landing"] = stone(f"Pads{tag} | landing stone", (.092, .083, .075), (.172, .154, .136), (.262, .236, .206), floor - 9, img, area, layers=.10)
    M["path"] = stone(f"Pads{tag} | path sandstone", (.36, .255, .165), (.52, .385, .262), (.65, .505, .360), floor - 9, img, area, layers=.22, vary=.8)
    M["bronze"] = metal(f"Pads{tag} | aged bronze", (.088, .052, .026), (.30, .195, .100), .46, patina=(.034, .062, .047)); M["gold"] = metal(f"Pads{tag} | dull gold", (.40, .255, .092), (.62, .44, .20), .38); M["steel"] = metal(f"Pads{tag} | worn landing steel", (.17, .16, .15), (.46, .44, .41), .40); M["dark"] = plain(f"Pads{tag} | deep joint", (.012, .010, .009), .9)
    M["joint"] = plain(f"Pads{tag} | dust in the joints", (.105, .072, .046), .95); M["sand"] = sand(f"Pads{tag} | blown sand"); M["lamp"] = lamp(f"Pads{tag} | warm lamp glass"); M["window"] = lamp(f"Pads{tag} | lit window", .42, (1., .43, .15)); M["banner"] = cloth(f"Pads{tag} | green banner", (.012, .062, .036), (.36, .23, .085)); M["hose"] = plain(f"Pads{tag} | hose", (.030, .027, .024), .62)
    return M
