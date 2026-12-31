# Materials with real scale. Every garment carries "rest" (metres on the cloth), so weave and seams follow the fabric. Optional: "seam" (metres to the nearest seam), "hem", "dust".
import bpy, math
D=bpy.data
class Mat:
    def __init__(s,name):
        s.m=D.materials.new(name); s.m.use_nodes=True; s.nt=s.m.node_tree; s.p=s.nt.nodes["Principled BSDF"]; s.bumps=[]
    def N(s,t,**k):
        n=s.nt.nodes.new(t)
        for a,b in k.items(): setattr(n,a,b)
        return n
    def L(s,a,b): s.nt.links.new(a,b)
    def math(s,op,*v,clamp=False):
        x=s.N("ShaderNodeMath",operation=op,use_clamp=clamp)
        for i,q in enumerate(v): s.L(q,x.inputs[i]) if hasattr(q,"links") else setattr(x.inputs[i],"default_value",q)
        return x.outputs[0]
    def step(s,v,a,b,lo=0.,hi=1.):
        x=s.N("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP"); s.L(v,x.inputs[0]); [setattr(x.inputs[i+1],"default_value",q) for i,q in enumerate((a,b,lo,hi))]; return x.outputs[0]
    def attr(s,n,vec=False): a=s.N("ShaderNodeAttribute"); a.attribute_name=n; return a.outputs["Vector" if vec else "Fac"]
    def noise(s,v,sc,det=4,rough=.55): n=s.N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=sc; n.inputs["Detail"].default_value=det; n.inputs["Roughness"].default_value=rough; s.L(v,n.inputs["Vector"]); return n.outputs[0]
    def mix(s,f,a,b,mode="MIX"):
        x=s.N("ShaderNodeMix",data_type="RGBA",blend_type=mode); s.L(f,x.inputs[0]) if hasattr(f,"links") else setattr(x.inputs[0],"default_value",f)
        for i,q in((6,a),(7,b)): s.L(q,x.inputs[i]) if hasattr(q,"links") else setattr(x.inputs[i],"default_value",(*q,1) if len(q)==3 else q)
        return x.outputs[2]
    def bump(s,h,dist,strength=1.):
        b=s.N("ShaderNodeBump"); b.inputs["Distance"].default_value=dist; b.inputs["Strength"].default_value=strength; s.L(h,b.inputs["Height"])
        if s.bumps: s.L(s.bumps[-1],b.inputs["Normal"])
        s.bumps.append(b.outputs[0])
    def seams(s):
        """metres to the nearest seam from up to four signed fields; a field that is not there reads as far away"""
        o=None
        for n in("seam","seam2","seam3","seam4"): v=s.math("ABSOLUTE",s.attr(n)); v=s.math("ADD",v,s.math("MULTIPLY",s.math("LESS_THAN",v,1e-9),9.)); o=v if o is None else s.math("MINIMUM",o,v)
        return o
    def grey(s,v): c=s.N("ShaderNodeCombineColor"); [s.L(v,c.inputs[i]) for i in range(3)]; return c.outputs[0]
    def done(s,color,rough,metal=0.,sheen=0.,spec=.4,coat=0.):
        for v,k in((color,"Base Color"),(rough,"Roughness"),(metal,"Metallic")):
            if hasattr(v,"links"): s.L(v,s.p.inputs[k])
            else: s.p.inputs[k].default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 else v
        s.p.inputs["Sheen Weight"].default_value=sheen; s.p.inputs["Sheen Roughness"].default_value=.45; s.p.inputs["Specular IOR Level"].default_value=spec; s.p.inputs["Coat Weight"].default_value=coat; s.p.inputs["Coat Roughness"].default_value=.25
        if s.bumps: s.L(s.bumps[-1],s.p.inputs["Normal"])
        return s.m
    def worn(s,col,lo=.72,hi=1.10,spread=.12,r=None):
        """darker in the folds, lighter on the edges, a little uneven"""
        g=s.N("ShaderNodeNewGeometry"); pt=s.step(g.outputs["Pointiness"],.455,.55,lo,hi); return s.mix(1.,s.mix(1.,col,s.grey(pt),"MULTIPLY"),s.grey(s.step(s.noise(r,5.,8,.65),.3,.7,1-spread,1+spread*.4)),"MULTIPLY")
DUST=(.46,.33,.21)
def fabric(name,rgb,thread=.0011,rough=.86,sheen=.25,depth=.00016,extra=None,twill=False,dust=.55,lo=.74,spread=.10):
    s=Mat(name); r=s.attr("rest",True); q=s.N("ShaderNodeSeparateXYZ"); s.L(r,q.inputs[0]); k=2*math.pi/thread; x,y,z=q.outputs[0],q.outputs[1],q.outputs[2]
    nq=s.N("ShaderNodeSeparateXYZ"); s.L(s.attr("rn",True),nq.inputs[0]); ab=[s.math("ABSOLUTE",nq.outputs[i]) for i in range(3)]          # the weave lies in the plane of the cloth: chosen from the direction the cloth faced when it was cut
    def weave(u,v): return s.math("MULTIPLY",s.math("SINE",s.math("MULTIPLY",u,k)),s.math("SINE",s.math("MULTIPLY",v,k))) if not twill else s.math("SINE",s.math("MULTIPLY",s.math("ADD",u,v),k*.7))
    def pick(f,p,r_): return s.math("ADD",s.math("MULTIPLY",p,s.math("SUBTRACT",1.,f)),s.math("MULTIPLY",r_,f))
    h=pick(s.step(s.math("SUBTRACT",ab[2],s.math("MAXIMUM",ab[0],ab[1])),-.04,.04),pick(s.step(s.math("SUBTRACT",ab[0],ab[1]),-.04,.04),weave(x,z),weave(y,z)),weave(x,y)); wob=s.noise(r,900.,2)
    s.bump(s.noise(r,42.,6,.6),.0016,.35); d=s.seams()
    s.bump(s.math("SUBTRACT",1.,s.step(d,.0004,.0026)),-.0013,1.); st=s.math("SUBTRACT",1.,s.step(s.math("ABSOLUTE",s.math("SUBTRACT",d,.0062)),.0003,.0011)); s.bump(st,-.0006,.8); s.bump(s.math("ADD",h,s.math("MULTIPLY",wob,.8)),depth,.8)
    col=s.worn(rgb,lo,1.05,spread,r); col=s.mix(s.math("SUBTRACT",1.,s.step(d,.0,.0030)),col,s.mix(1.,col,(.55,.52,.48),"MULTIPLY"))
    if extra: col,rough,metal=extra(s,r,col,rough)
    else: metal=0.
    if dust: f=s.math("MULTIPLY",s.attr("dust"),s.step(s.noise(r,16.,6,.7),.35,.68,.25,1.)); col=s.mix(s.math("MULTIPLY",f,dust),col,DUST)
    return s.done(col,rough,metal,sheen,.25)
def leather(name,rgb,rough=.48,grain=.0004,dust=.5,lo=.62):
    s=Mat(name); r=s.attr("rest",True); v=s.N("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value=430; s.L(r,v.inputs["Vector"]); s.bump(s.noise(r,60.,6,.62),.0012,.40); s.bump(s.step(v.outputs[0],0,.12),grain,.55); d=s.seams(); s.bump(s.math("SUBTRACT",1.,s.step(d,.0003,.0022)),-.0012,1.); st=s.math("SUBTRACT",1.,s.step(s.math("ABSOLUTE",s.math("SUBTRACT",d,.0045)),.0003,.0010)); s.bump(st,-.0006,.8)
    n=s.noise(r,24.,8,.68); col=s.worn(rgb,lo,1.22,.20,r); f=s.math("MULTIPLY",s.attr("dust"),s.step(s.noise(r,16.,6,.7),.35,.68,.25,1.)); col=s.mix(s.math("MULTIPLY",f,dust),col,DUST); return s.done(col,s.step(n,.3,.7,rough-.10,rough+.16),0.,.05,.45,.08)
def gold(name="Hayt | old gold",rgb=(.62,.36,.105),rough=.28):
    s=Mat(name); tc=s.N("ShaderNodeTexCoord"); r=tc.outputs["Object"]; n=s.noise(r,30.,8,.7); s.bump(s.noise(r,260.,4),.0003,.35); col=s.worn(rgb,.42,1.35,.18,r); return s.done(col,s.step(n,.3,.7,rough-.06,rough+.20),1.,0.,.5)
def rubber(name,rgb,rough=.6): s=Mat(name); r=s.attr("rest",True); s.bump(s.noise(r,240.,4),.0004,.5); f=s.math("MULTIPLY",s.attr("dust"),.6); return s.done(s.mix(f,s.worn(rgb,.6,1.3,.15,r),DUST),rough)
