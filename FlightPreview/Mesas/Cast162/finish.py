# Puts one figure together: head, eyes and bare hands from the real body, clothes from the tailoring step. Result in city units (1 unit = 1.5 m), pieces named "Who | piece".
# blender -b --factory-startup BODY.blend --python finish.py -- HARD.blend CAPE.npz|none OUT.blend Who
import bpy, sys, os, math, numpy as np
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(os.path.dirname(HERE),"Cast160")]
import cloths as C; from kit import *; from people import PEOPLE; import eyes as spice
HB,CP,OUT,WHO=sys.argv[sys.argv.index("--")+1:][:4]; S=PEOPLE[WHO]; U=1.5; NAME=S.get("name",WHO); b=D.objects["body"]; rig=D.objects["rig"]
bi=b.vertex_groups["body"].index; vg={g.index:g.name for g in b.vertex_groups}; bones={x.name for x in rig.data.bones}; inb=np.array([any(g.group==bi for g in v.groups) for v in b.data.vertices]); dom=np.array([max(((g.weight,vg[g.group]) for g in v.groups if vg[g.group] in bones),default=(0,""))[1] for v in b.data.vertices])
# ---------------------------------------------------------------- eyes: place on the eyeball measured from its own forward pole
E=D.objects["eyes"]; q=co(E); ia=np.zeros(len(q)); sp=np.zeros((len(q),3))
if S["eye"]=="white":          # one smooth ball per eye: the inner layer goes, the bulge over the iris is laid flat onto the ball
    par=np.arange(len(q))
    def top_(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for e_ in E.data.edges: par[top_(e_.vertices[0])]=top_(e_.vertices[1])
    isl=np.array([top_(i) for i in range(len(q))]); out_=np.zeros(len(q),bool)
    for sg in(1,-1): ks=[k for k in set(isl) if q[isl==k,0].mean()*sg>0]; best=max(ks,key=lambda k:np.ptp(q[isl==k,0])); out_|=(q[:,0]*sg>0)&(isl!=best)
    drop(E,out_); q=co(E); ia=np.zeros(len(q)); sp=np.zeros((len(q),3))
    for sg in(1,-1):
        ix=np.nonzero(q[:,0]*sg>0)[0]; a=q[ix]; c=(a.max(0)+a.min(0))/2; ax=unit(a[a[:,1]<np.percentile(a[:,1],3)].mean(0)-c); d=unit(a-c); an=np.arccos(np.clip(d@ax,-1,1)); g_=a[(an>.62)&(an<1.5)]; so=np.linalg.lstsq(np.c_[2*g_,np.ones(len(g_))],(g_**2).sum(1),rcond=None)[0]; c=so[:3]; R_=math.sqrt(so[3]+c@c); d=unit(a-c); r_=np.linalg.norm(a-c,axis=1); an=np.arccos(np.clip(d@ax,-1,1)); k_=1-sst(an,.75,1.05); a2=c+d*(r_*(1-k_)+R_*k_)[:,None]; th=np.arctan2(d[:,2],d[:,0]); ia[ix]=np.minimum(1,an); sp[ix]=np.stack([np.cos(th)*2,np.sin(th)*2,an*.6],1); q[ix]=a2; print("EYE flat: ball radius mm",round(R_*1000,2),"bulge removed mm",round(float((r_-R_)[an<.4].max())*1000,2),"left mm",round(float((np.linalg.norm(a2-c,axis=1)-R_)[an<.7].max())*1000,3),flush=True)
    put(E,q)
else:
  for sg in(1,-1):
    ix=np.nonzero(q[:,0]*sg>0)[0]; a=q[ix]; c=(a.max(0)+a.min(0))/2; f=a[a[:,1]<np.percentile(a[:,1],3)].mean(0); ax=unit(f-c); d=unit(a-c); an=np.arccos(np.clip(d@ax,-1,1)); th=np.arctan2(d[:,2],d[:,0]); ia[ix]=np.minimum(1,an); sp[ix]=np.stack([np.cos(th)*2,np.sin(th)*2,an*.6],1)
attr(E,"iris",ia); attr(E,"spoke",sp,"FLOAT_VECTOR")
def eye_metal():
    """Tleilaxu eyes: polished steel balls, a dark machined iris with fine blades, a small aperture"""
    s=C.Mat(NAME+" eye"); a=s.attr("iris"); v=s.attr("spoke",True); q=s.N("ShaderNodeSeparateXYZ"); s.L(v,q.inputs[0]); th=s.math("ARCTAN2",q.outputs[1],q.outputs[0]); r=s.N("ShaderNodeValToRGB"); s.L(a,r.inputs[0]); cr=r.color_ramp; pts=[(0,.003),(.135,.003),(.150,.80),(.175,.10),(.24,.55),(.38,.62),(.43,.30),(.450,.85),(.480,.012),(.515,.012),(.540,.17),(1,.15)]
    while len(cr.elements)<len(pts): cr.elements.new(.5)
    for e,(x,g) in zip(cr.elements,pts): e.position=x
    for e,(x,g) in zip(cr.elements,pts): e.color=(g*.96,g*.99,g*1.04,1)
    ir=s.math("MULTIPLY",s.step(a,.18,.20),s.math("SUBTRACT",1.,s.step(a,.43,.45))); bl=s.math("SINE",s.math("ADD",s.math("MULTIPLY",th,18.),s.math("MULTIPLY",a,22.))); ring=s.math("SINE",s.math("MULTIPLY",a,150.)); out=s.step(a,.53,.55); s.bump(s.math("MULTIPLY",bl,ir),.00016,.9); s.bump(s.math("MULTIPLY",ring,s.math("MULTIPLY",out,s.math("SUBTRACT",1.,s.step(a,.60,.72)))),.00004,.5)
    col=s.mix(1.,r.outputs[0],s.grey(s.math("ADD",1.,s.math("MULTIPLY",s.math("MULTIPLY",bl,ir),.45))),"MULTIPLY"); m=s.done(col,s.math("ADD",.17,s.math("MULTIPLY",ir,.10)),1.,0.,.5); s.p.inputs["Coat Weight"].default_value=1.; s.p.inputs["Coat Roughness"].default_value=.015; s.p.inputs["Coat IOR"].default_value=1.45; return m
def eye_white():
    """white Tleilaxu eyes: smooth pearl-white metal balls, the iris only a slightly deeper tone with a thin soft rim, no relief"""
    s=C.Mat(NAME+" eye"); a=s.attr("iris"); v=s.attr("spoke",True); r=s.N("ShaderNodeValToRGB"); s.L(a,r.inputs[0]); cr=r.color_ramp; pts=[(0,(.115,.125,.135)),(.085,(.125,.135,.145)),(.120,(.40,.43,.46)),(.24,(.50,.535,.565)),(.350,(.44,.475,.51)),(.392,(.215,.24,.265)),(.425,(.58,.60,.62)),(.50,(.69,.70,.71)),(1,(.60,.595,.59))]
    while len(cr.elements)<len(pts): cr.elements.new(.5)
    for e,(x,g) in zip(cr.elements,pts): e.position=x
    for e,(x,g) in zip(cr.elements,pts): e.color=(*g,1)
    n=s.noise(v,7.,5); ir=s.math("MULTIPLY",s.step(a,.10,.15),s.math("SUBTRACT",1.,s.step(a,.37,.42))); col=s.mix(ir,r.outputs[0],s.mix(1.,r.outputs[0],s.grey(s.step(n,.3,.7,.80,1.18)),"MULTIPLY")); m=s.done(col,.20,.30,0.,.5); s.p.inputs["Coat Weight"].default_value=1.; s.p.inputs["Coat Roughness"].default_value=.02; return m
def eye_human(rgb):
    s=C.Mat(NAME+" eye"); a=s.attr("iris"); v=s.attr("spoke",True); r=s.N("ShaderNodeValToRGB"); s.L(a,r.inputs[0]); cr=r.color_ramp; k=np.array(rgb,float); pts=[(0,(.003,.003,.003)),(.17,(.003,.003,.003)),(.20,tuple(k*1.5)),(.36,tuple(k)),(.45,tuple(k*.22)),(.50,(.40,.36,.33)),(.56,(.60,.56,.52)),(1,(.55,.40,.36))]
    while len(cr.elements)<len(pts): cr.elements.new(.5)
    for e,(x,g) in zip(cr.elements,pts): e.position=x
    for e,(x,g) in zip(cr.elements,pts): e.color=(*g,1)
    n=s.noise(v,7.,5); ir=s.math("SUBTRACT",1.,s.step(a,.44,.48)); col=s.mix(ir,r.outputs[0],s.mix(1.,r.outputs[0],s.grey(s.step(n,.3,.7,.5,1.6)),"MULTIPLY")); m=s.done(col,.10,0.,0.,.5); s.p.inputs["Coat Weight"].default_value=1.; s.p.inputs["Coat Roughness"].default_value=.015; s.p.inputs["Subsurface Weight"].default_value=.15; s.p.inputs["Subsurface Scale"].default_value=.001; return m
def eye_spice():
    m=D.materials.new(NAME+" eye"); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes.new,nt.links.new; p=nt.nodes["Principled BSDF"]; c=N("ShaderNodeAttribute"); c.attribute_name="iris"; rp=N("ShaderNodeValToRGB"); L(c.outputs["Fac"],rp.inputs[0]); n=N("ShaderNodeAttribute"); n.attribute_name="spoke"; w=N("ShaderNodeTexNoise"); w.inputs["Scale"].default_value=9; w.inputs["Detail"].default_value=5; L(n.outputs["Vector"],w.inputs["Vector"]); mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value,mr.inputs[2].default_value,mr.inputs[3].default_value,mr.inputs[4].default_value=.3,.7,.55,1.5; L(w.outputs[0],mr.inputs[0]); hs=N("ShaderNodeHueSaturation"); L(rp.outputs[0],hs.inputs["Color"]); L(mr.outputs[0],hs.inputs["Value"]); L(hs.outputs[0],p.inputs["Base Color"]); p.inputs["Roughness"].default_value=.07; p.inputs["Coat Weight"].default_value=1; p.inputs["Coat Roughness"].default_value=.02; spice.recolor(m); return m
def skin():
    f=S["skin"]; mh=next(os.path.join(f,x) for x in os.listdir(f) if x.endswith(".mhmat")); n=next(l.split(None,1)[1].strip() for l in open(mh,errors="ignore") if l.strip().startswith("diffuseTexture")); s=C.Mat(NAME+" skin"); im_=s.N("ShaderNodeTexImage"); im_.image=D.images.load(os.path.join(f,os.path.basename(n))); h=s.N("ShaderNodeHueSaturation"); [setattr(h.inputs[k],"default_value",v) for k,v in zip(("Hue","Saturation","Value"),S["hsv"])]; s.L(im_.outputs[0],h.inputs["Color"])
    un=s.attr("under"); warm=s.attr("warm"); col=s.mix(s.math("MULTIPLY",warm,.16),h.outputs[0],s.mix(1.,h.outputs[0],(1.18,.62,.52),"MULTIPLY")); col=s.mix(un,col,S.get("shadow",(.014,.009,.007))); nl=s.attr("nail"); col=s.mix(s.math("MULTIPLY",s.attr("vein"),.30),col,s.mix(1.,col,(.62,.80,.92),"MULTIPLY")); col=s.mix(s.math("MULTIPLY",nl,.45),col,(.62,.36,.29))
    tc=s.N("ShaderNodeTexCoord"); r=tc.outputs["Object"]; v=s.N("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=1900; s.L(r,v.inputs["Vector"]); n1=s.noise(r,420.,6); bw=s.N("ShaderNodeRGBToBW"); s.L(im_.outputs[0],bw.inputs[0]); hgt=s.math("ADD",s.math("ADD",v.outputs["Distance"],n1),s.math("MULTIPLY",bw.outputs[0],2.2)); b_=s.N("ShaderNodeBump"); b_.name="keep"; b_.inputs["Strength"].default_value=.24; b_.inputs["Distance"].default_value=.0004; s.L(hgt,b_.inputs["Height"]); s.bumps.append(b_.outputs[0])
    ro=s.math("SUBTRACT",s.step(s.noise(r,60.,5),.3,.7,.42,.60),s.math("ADD",s.math("MULTIPLY",warm,.07),s.math("MULTIPLY",nl,.22))); m=s.done(col,ro,0.,0.,.42); s.p.inputs["Subsurface Weight"].default_value=.85; s.p.inputs["Subsurface Radius"].default_value=(1,.42,.26); s.p.inputs["Subsurface Scale"].default_value=.0016; return m
# ---------------------------------------------------------------- take the figure out of the rig
sc.frame_set(S.get("frames",40)); root=D.objects.new(NAME,None); col=D.collections.new(NAME); sc.collection.children.link(col); col.objects.link(root); BP=lambda n:np.array(rig.pose.bones[n].head); nk=BP("neck_01"); hd=BP("head")
def take(o,name,keep=None,sub_=0):
    c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); bake(c); c.vertex_groups.clear()
    if keep is not None: drop(c,~keep)
    c.name="G "+name
    if sub_: sub(c,sub_)
    return c
bv,_=posed(b); ax=unit(hd-nk); K_=(bv-nk)@ax; head=take(b,"head",inb&np.isin(dom,("head","neck_01","spine_03","clavicle_l","clavicle_r"))&(K_>-.045)&(np.linalg.norm(bv-nk-np.outer(K_,ax),axis=1)<S.get("neckcut",.135)),2); head.data.materials.clear(); sm=skin(); head.data.materials.append(sm); head.data.polygons.foreach_set("material_index",np.zeros(len(head.data.polygons),"i"))
if S.get("bare"):          # bare hands (and other bare skin) from the same body, same skin
    import hands as HD
    attr(b,"rest",co(b),"FLOAT_VECTOR")
    for nme,test,lv in S["bare"]: o=take(b,nme,inb&test(dom,bv,BP),lv); HD.detail(o,rig,S.get("handage",1.)); o.data.materials.clear(); o.data.materials.append(sm); o.data.polygons.foreach_set("material_index",np.zeros(len(o.data.polygons),"i"))
for n,l in(("eyes",1),("lashes",0),("teeth",1)):
    o=take(D.objects[n],n,None,l)
    if n=="eyes": o.data.materials.clear(); o.data.materials.append(eye_metal() if S["eye"]=="metal" else eye_white() if S["eye"]=="white" else eye_spice() if S["eye"]=="spice" else eye_human(S["eye"])); o.data.polygons.foreach_set("material_index",np.zeros(len(o.data.polygons),"i"))
e=co(D.objects["G eyes"]); x0=(e[:,0].min()+e[:,0].max())/2; ce=[(q.min(0)+q.max(0))/2 for q in(e[e[:,0]>x0],e[e[:,0]<=x0])]; mid=(ce[0]+ce[1])/2; ln=ce[0]-ce[1]; yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.)))
l=(co(head)-mid)@RZ; x=np.abs(l[:,0]); f=np.maximum.reduce([np.exp(-((x-.0)/.016)**2-((l[:,2]+.040)/.016)**2)*(l[:,1]<.0),.75*np.exp(-((x-.043)/.020)**2-((l[:,2]+.036)/.018)**2)*(l[:,1]<.05),.9*(x>.070)*np.exp(-((l[:,1]-.095)/.022)**2-((l[:,2]+.015)/.035)**2)]); attr(head,"warm",f); attr(head,"under",np.zeros(len(l)))
with D.libraries.load(HB) as (a,q): q.objects=[n for n in a.objects if n.startswith("G ")]
for o in q.objects: sc.collection.objects.link(o)
if CP!="none":
    N=dict(np.load(CP)); nr,nc=N["shape"]; V_=N["v"].reshape(nr,nc,3); w_=(1-sst(N["rest"][:,1],.20,.46)).reshape(nr,nc,1); T_=of(*[o for o in D.objects if o.name in("G coat","G coat skirt")]); S_=N["rest"][:,1].reshape(nr,nc)
    for j in range(nc):          # the middle of the back reaches up under the collar
        e_=.085*math.exp(-((j-(nc-1)/2)/(nc*.13))**2); s1=S_[:,j]-e_*np.clip(1-S_[:,j]/.20,0,1); q_=np.stack([np.interp(s1,S_[:,j],V_[:,j,k]) for k in range(3)],1); q_+=np.maximum(-s1,0)[:,None]*np.array((0,-.22,1.)); V_[:,j]=q_
    V_=blur(blur(V_,2,0),2,1); tmp=grid("tmp cape",V_)
    for r_,k_ in enumerate((8,7,6,6,5,5,4,3)):          # the part fastened over the shoulders lies smooth, without bunched folds
        V_=V_+(blur(blur(V_,k_,0),k_,1)-V_)*w_; put(tmp,V_.reshape(-1,3)); clear(tmp,T_,.0075,only=(w_[...,0]>.01).ravel(),rounds=1); V_=co(tmp).reshape(nr,nc,3)
    D.objects.remove(tmp); N["v"]=V_.reshape(-1,3); cp=grid("G long cape",V_); m1,m2=S["cape"](C,N); setrest(cp,N["rest"]); v_=N["v"]; far_=(v_[:,1]<0)|(np.abs(v_[:,0])>.16); em=np.stack([v_[:,0]-v_[nc//2::nc,0][nr//5],v_[:,2]-1.325,v_[:,2]*0],1); em[far_]=(1,1,0); attr(cp,"em",em,"FLOAT_VECTOR"); attr(cp,"hem",N["hem"]); u_=N["rest"][:,0].reshape(nr,nc); ed=np.minimum(np.minimum(u_-u_[:,:1],u_[:,-1:]-u_),N["hem"].reshape(nr,nc)); attr(cp,"seam",ed-.018); attr(cp,"dust",.75*(1-sst(N["hem"],.0,.34))); cp.data.materials.append(m1); sub(cp,1); thick(cp,.0026,lining=m2)
    if "disc" in N:
        g_=D.materials.get("Hayt | old gold") or C.gold()
        for k in(0,1): e_=resample(blur(V_[:,-k],3),.006); tube(f"G cape piping {k}",e_,.0029,g_,seg=8)
        g_=g_; T=of(cp)
        for k,(i,j) in enumerate(N["disc"]):
            p=N["v"].reshape(nr,nc,3)[i,j]; h=T.find_nearest(Vector(p.tolist()),.1); n=np.array(h[1]); n=n if n[1]<0 or n@(p-np.array((0,0,p[2])))>0 else -n; t1=unit(np.cross(n,(0,0,1.))); t2=np.cross(n,t1); prof=[(0,.0105),(.005,.0104),(.0065,.0088),(.0085,.0082),(.0105,.0094),(.0125,.0094),(.0145,.0070),(.0185,.0066),(.0205,.0056),(.0215,.0030),(.0215,-.004)]; th=np.arange(64)/64*2*math.pi; Q=np.array([[np.array(h[0])+(t1*math.cos(a)+t2*math.sin(a))*r*1.08+n*z for a in th] for r,z in prof]); grid(f"G cape disc {k}",Q,g_,wrap=True)
P=[o for o in sc.objects if o.name.startswith("G ")]; low=0. if S.get("seat") else min(co(o)[:,2].min() for o in P)
for o in P:
    p=co(o); p[:,2]-=low; put(o,p/U); o.name=f"{NAME} | {o.name[2:].split('.')[0]}"; o.parent=root; o.matrix_parent_inverse.identity(); o.matrix_basis.identity()
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
for m in {m for o in P for m in o.data.materials if m and m.use_nodes}:
    for n in m.node_tree.nodes:
        if n.type=="BUMP" and n.name!="keep": n.inputs["Distance"].default_value/=U
for o in list(D.objects):
    if o is not root and o.parent is not root: D.objects.remove(o)
D.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("FINISH",NAME,len(P),"pieces, height",round(max(co(o)[:,2].max() for o in P)*U,3),"m, points",sum(len(o.data.vertices) for o in P),flush=True)
