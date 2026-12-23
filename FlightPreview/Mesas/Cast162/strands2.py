# Full strand hair grown from the guides with Blender's own hair node groups. Every stage is a node group with its settings on it, in order.
# Flyaways and baby hairs are separate objects. Radii in millimetres are real units; 1 Blender unit = 1.5 m (U).
import bpy, math, os, numpy as np
from mathutils import Vector
D=bpy.data; LIB=os.path.join(bpy.utils.resource_path("LOCAL"),"datafiles","assets","nodes","procedural_hair_node_assets.blend")
def groups(names):
    with D.libraries.load(LIB,link=False) as (a,b): miss=[n for n in names if n not in a.node_groups]; b.node_groups=[n for n in names if n in a.node_groups]
    if miss: raise RuntimeError("missing hair node groups: "+", ".join(miss))
    return {n:g for n,g in zip([n for n in names if n not in miss],b.node_groups)}
def curves(name,root,col,V,rad,mat,W,U):
    """plain strands: V is strands x points x 3 in eye metres, rad in mm (strands x points)"""
    n,m,_=V.shape; cu=D.hair_curves.new(name); cu.add_curves([m]*n); cu.attributes["position"].data.foreach_set("vector",(W(V.reshape(-1,3))/U).astype("f").ravel()); r=cu.attributes.get("radius") or cu.attributes.new("radius","FLOAT","POINT"); r.data.foreach_set("value",(np.broadcast_to(rad,(n,m))/1000/U).astype("f").ravel()); cu.materials.append(mat); o=D.objects.new(name,cu); o.parent=root; col.objects.link(o); return o
def hair_material(name,c):
    m=D.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N,L=nt.nodes.new,nt.links.new; out=N("ShaderNodeOutputMaterial"); s=N("ShaderNodeBsdfHairPrincipled"); s.model="HUANG" if "HUANG" in [i.identifier for i in s.bl_rna.properties["model"].enum_items] else "CHIANG"; s.parametrization="MELANIN"
    for k,v in(("Roughness",c["roughness"]),("IOR",1.55),("Offset",math.radians(2.5)),("Random Color",c["random_color"]),("Random Roughness",.10),("Aspect Ratio",.88),("Melanin Redness",c["redness"])):
        if k in s.inputs: s.inputs[k].default_value=v
    def mth(op,a,b,cl=False): x=N("ShaderNodeMath"); x.operation=op; x.use_clamp=cl; [L(q,x.inputs[i]) if hasattr(q,"links") else setattr(x.inputs[i],"default_value",q) for i,q in enumerate((a,b))]; return x.outputs[0]
    def rng(v,a,b,lo,hi): x=N("ShaderNodeMapRange"); L(v,x.inputs[0]); [setattr(x.inputs[i+1],"default_value",q) for i,q in enumerate((a,b,lo,hi))]; return x.outputs[0]
    hi=N("ShaderNodeHairInfo"); at=N("ShaderNodeAttribute"); at.attribute_name="clump_tone"; tc=N("ShaderNodeTexCoord"); no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=14; L(tc.outputs["Object"],no.inputs["Vector"])
    mel=mth("ADD",rng(hi.outputs["Intercept"],0,1,c["melanin"]+.05,c["melanin"]-c["tip_lighter"]),mth("ADD",rng(at.outputs["Fac"],0,1,-c["clump_variation"],c["clump_variation"]),rng(hi.outputs["Random"],0,1,-c["strand_variation"],c["strand_variation"])),True); L(mel,s.inputs["Melanin"]); L(rng(hi.outputs["Intercept"],0,1,c["redness"]-.04,c["redness"]+.12),s.inputs["Melanin Redness"])
    d=N("ShaderNodeBsdfHairPrincipled"); d.model=s.model; d.parametrization="COLOR"; d.inputs["Color"].default_value=(.42,.29,.18,1); d.inputs["Roughness"].default_value=.60; dust=N("ShaderNodeValue"); dust.name=dust.label="Dust (0 clean, 1 heavy)"; dust.outputs[0].default_value=c["dust"]
    mx=N("ShaderNodeMixShader"); L(mth("MULTIPLY",dust.outputs[0],rng(no.outputs["Fac"],.35,.70,.15,1),True),mx.inputs[0]); L(s.outputs[0],mx.inputs[1]); L(d.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0]); return m
def keep_out(t,N,L,last,head,U):
    """a strand that runs through the head is removed, a strand that only grazes the skin is laid on top of it"""
    oi=N("GeometryNodeObjectInfo"); oi.transform_space="RELATIVE"; oi.inputs["Object"].default_value=head; hg=[x for x in oi.outputs if x.name=="Geometry"][0]; ps=N("GeometryNodeInputPosition"); ix=N("GeometryNodeInputIndex")
    pr=N("GeometryNodeProximity"); pr.target_element="FACES"; L(hg,pr.inputs[0]); near=[x for x in pr.outputs if x.name=="Position"][0]; dist=[x for x in pr.outputs if x.name=="Distance"][0]
    ns=N("GeometryNodeSampleNearestSurface"); ns.data_type="FLOAT_VECTOR"; L(hg,ns.inputs["Mesh"]); nm=N("GeometryNodeInputNormal"); L(nm.outputs[0],[i for i in ns.inputs if i.name=="Value" and i.enabled][0]); nn=[x for x in ns.outputs if x.name=="Value" and x.enabled][0]
    def vm(op,a,b): x=N("ShaderNodeVectorMath"); x.operation=op; L(a,x.inputs[0]); L(b,x.inputs[1]) if op!="SCALE" else L(b,x.inputs["Scale"]); return x.outputs["Value"] if op=="DOT_PRODUCT" else x.outputs[0]
    def mt(op,*v):
        x=N("ShaderNodeMath"); x.operation=op
        for i,q in enumerate(v): L(q,x.inputs[i]) if hasattr(q,"links") else setattr(x.inputs[i],"default_value",q)
        return x.outputs[0]
    sd=vm("DOT_PRODUCT",vm("SUBTRACT",ps.outputs[0],near),nn); cl=N("GeometryNodeCurveOfPoint"); c_i=[x for x in cl.outputs if x.name=="Curve Index"][0]; p_i=[x for x in cl.outputs if x.name=="Index in Curve"][0]
    mm=lambda v:v/1000/U; sd=mt("MULTIPLY",sd,mt("LESS_THAN",dist,mm(45))); fm=N("GeometryNodeFieldMinAndMax"); fm.data_type="FLOAT"; fm.domain="POINT"; L(sd,[i for i in fm.inputs if i.name=="Value" and i.enabled][0]); L(c_i,[i for i in fm.inputs if "Group" in i.name][0]); lo=[x for x in fm.outputs if x.name=="Min" and x.enabled][0]
    st=N("GeometryNodeStoreNamedAttribute"); st.data_type="FLOAT"; st.domain="POINT"; st.inputs["Name"].default_value="depth"; L(last,st.inputs[0]); L(sd,[i for i in st.inputs if i.name=="Value" and i.enabled][0])
    sp=N("GeometryNodeSetPosition"); L(st.outputs[0],sp.inputs[0]); dq=N("GeometryNodeInputNamedAttribute"); dq.data_type="FLOAT"; dq.inputs[0].default_value="depth"; want=mt("MULTIPLY",mt("MINIMUM",p_i,4.),mm(.35)); L(vm("SCALE",nn,mt("MAXIMUM",mt("SUBTRACT",want,dq.outputs[0]),0.)),sp.inputs["Offset"]); L(mt("MULTIPLY",mt("GREATER_THAN",p_i,.5),mt("LESS_THAN",dist,mm(45))),sp.inputs["Selection"])
    dl=N("GeometryNodeDeleteGeometry"); dl.domain="CURVE"; L(st.outputs[0],dl.inputs[0]); L(mt("LESS_THAN",lo,mm(-9)),dl.inputs["Selection"]); L(dl.outputs[0],sp.inputs[0]); return sp.outputs[0]
def on_cloth(t,N,L,last,cloth,back,zmax,U,cap=5000,limit=None):
    """hair behind the shoulders lies on the clothes: seen from behind, no strand is under the outer surface"""
    jn=N("GeometryNodeJoinGeometry")
    for o in cloth: oi=N("GeometryNodeObjectInfo"); oi.transform_space="RELATIVE"; oi.inputs["Object"].default_value=o; L([x for x in oi.outputs if x.name=="Geometry"][0],jn.inputs[0])
    ps=N("GeometryNodeInputPosition"); rc=N("GeometryNodeRaycast"); L(jn.outputs[0],rc.inputs["Target Geometry"] if "Target Geometry" in rc.inputs else rc.inputs[0]); ad=N("ShaderNodeVectorMath"); L(ps.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=(back*.5/U).tolist(); inp={}; [inp.setdefault(i.name,i) for i in rc.inputs if i.enabled]; L(ad.outputs[0],inp["Source Position"]); inp["Ray Direction"].default_value=(-back).tolist(); inp["Ray Length"].default_value=.56/U; oo={}; [oo.setdefault(x.name,x) for x in rc.outputs if x.enabled]
    def mt(op,*v):
        x=N("ShaderNodeMath"); x.operation=op
        for i,q in enumerate(v): L(q,x.inputs[i]) if hasattr(q,"links") else setattr(x.inputs[i],"default_value",q)
        return x.outputs[0]
    mm=lambda v:v/1000/U; sx=N("ShaderNodeSeparateXYZ"); L(ps.outputs[0],sx.inputs[0]); rv=N("FunctionNodeRandomValue"); rv.data_type="FLOAT"; cl=N("GeometryNodeCurveOfPoint"); L([x for x in cl.outputs if x.name=="Curve Index"][0],[i for i in rv.inputs if i.name=="ID"][0]); rn=[x for x in rv.outputs if x.enabled][0]
    want=mt("ADD",mt("MULTIPLY",rn,mm(5)),mm(1.5)); sd=mt("SUBTRACT",.5/U,oo["Hit Distance"]); sd=mt("SUBTRACT",mt("MULTIPLY",mt("ADD",sd,mm(900)),mt("LESS_THAN",sd,mm(cap))),mm(900))      # how far under the surface
    ramp=N("ShaderNodeMapRange"); ramp.interpolation_type="SMOOTHSTEP"; L(sx.outputs[2],ramp.inputs[0]); [setattr(ramp.inputs[i+1],"default_value",q) for i,q in enumerate((zmax,zmax-mm(35),0,1))]
    of=mt("MULTIPLY",mt("MULTIPLY",mt("MAXIMUM",mt("ADD",sd,want),0.),oo["Is Hit"]),ramp.outputs[0])
    if limit is None: sc=N("ShaderNodeVectorMath"); sc.operation="SCALE"; sc.inputs[0].default_value=back.tolist(); L(of,sc.inputs["Scale"]); sp=N("GeometryNodeSetPosition"); L(last,sp.inputs[0]); L(sc.outputs[0],sp.inputs["Offset"]); return sp.outputs[0]
    if limit is not None:          # hair in front is only moved forward, hair behind only backward
        dp=N("ShaderNodeVectorMath"); dp.operation="DOT_PRODUCT"; L(ps.outputs[0],dp.inputs[0]); dp.inputs[1].default_value=back.tolist(); of=mt("MULTIPLY",of,mt("GREATER_THAN",dp.outputs["Value"],limit)); sc=N("ShaderNodeVectorMath"); sc.operation="SCALE"; sc.inputs[0].default_value=back.tolist(); L(of,sc.inputs["Scale"]); sp=N("GeometryNodeSetPosition"); L(last,sp.inputs[0]); L(sc.outputs[0],sp.inputs["Offset"]); return sp.outputs[0]
def groom_tree(name,c,area,mat,U,head,cloth,back,zmax,front=False):
    G=groups(["Interpolate Hair Curves","Create Guide Index Map","Clump Hair Curves","Hair Curves Noise","Curl Hair Curves","Frizz Hair Curves","Trim Hair Curves","Set Hair Curve Profile","Redistribute Curve Points"]); t=D.node_groups.new(name,"GeometryNodeTree"); t.interface.new_socket("Geometry",in_out="INPUT",socket_type="NodeSocketGeometry"); t.interface.new_socket("Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry"); N,L=t.nodes.new,t.links.new; a=N("NodeGroupInput"); z=N("NodeGroupOutput"); last=[a.outputs[0]]; x=[0]
    def put(g,label,seen=(),**kw):
        n=N("GeometryNodeGroup"); n.node_tree=G[g]; n.label=n.name=label; x[0]+=220; n.location=(x[0],0); cnt={}
        for i in n.inputs: cnt.setdefault(i.name,i)
        for k,v in kw.items():
            k=k.replace("_"," ");
            if k not in cnt: raise RuntimeError(f"{g} has no input {k}: {list(cnt)}")
            if hasattr(v,"links"): L(v,cnt[k])
            else: cnt[k].default_value=v
        L(last[0],n.inputs[0]); last[0]=n.outputs[0]; return n
    def attr(nm): q=N("GeometryNodeInputNamedAttribute"); q.data_type="FLOAT"; q.inputs[0].default_value=nm; return q.outputs[0]
    mm=lambda v:v/1000/U
    n=put("Interpolate Hair Curves","1 Interpolate",Resting_Surface=False,Follow_Surface_Normal=False,Part_by_Mesh_Islands=True,Interpolation_Guides=c["interpolation_guides"],Density=c["strands"]/area,Density_Mask=attr("density"),Viewport_Amount=.15,Seed=3)
    rs=N("GeometryNodeResampleCurve"); [setattr(i,"default_value",c["points"]) for i in rs.inputs if i.name=="Count"]; L(last[0],rs.inputs[0]); last[0]=rs.outputs[0]
    for lab,gd,f,sh,sp,sd in c["clumps"]: 
        gm=N("GeometryNodeInputNamedAttribute"); gm.data_type="INT"; gm.inputs[0].default_value="side"; gi=put("Create Guide Index Map",lab+" map",Guide_Distance=mm(gd),Group_ID=[q for q in gm.outputs if q.enabled][0])      # a lock is never gathered across the part
        n=put("Clump Hair Curves",lab,Factor=f,Shape=sh,Tip_Spread=mm(sp),Guide_Distance=mm(gd),Existing_Guide_Map=True,Seed=sd)
        if gd>6:          # one tone per medium clump, for the colour
            rv=N("FunctionNodeRandomValue"); rv.data_type="FLOAT"; [L(n.outputs["Guide Index"],i) for i in rv.inputs if i.name=="ID"]; sa=N("GeometryNodeStoreNamedAttribute"); sa.data_type="FLOAT"; sa.domain="CURVE"; sa.inputs["Name"].default_value="clump_tone"; L(last[0],sa.inputs[0]); L([o for o in rv.outputs if o.enabled][0] if any(o.enabled for o in rv.outputs) else rv.outputs[1],[i for i in sa.inputs if i.name=="Value" and i.enabled][0]); last[0]=sa.outputs[0]
    def vary(v,lo,hi):          # every lock gets its own width and pitch
        r=N("ShaderNodeMapRange"); L(attr("clump_tone"),r.inputs[0]); [setattr(r.inputs[i+1],"default_value",w) for i,w in enumerate((0,1,v*lo,v*hi))]; return r.outputs[0]
    for k_,q in enumerate(c.get("curls",())):          # ringlets: every lock winds round its own middle line, loose at the root and open at the end
        gm=N("GeometryNodeInputNamedAttribute"); gm.data_type="INT"; gm.inputs[0].default_value="side"; gi=put("Create Guide Index Map",f"C{k_} curl map",Guide_Distance=mm(q["lock"]),Group_ID=[w for w in gm.outputs if w.enabled][0]); put("Curl Hair Curves",f"C{k_} curls",Factor=q.get("factor",1.),Subdivision=q.get("sub",1),Curl_Start=q["start"],Radius=vary(mm(q["radius"]),.62,1.35),Factor_Start=q.get("root",.35),Factor_End=q.get("tip",1.15),Frequency=vary(1000*U/(3*q["pitch"]),.80,1.25),Random_Offset=q.get("random",.5),Existing_Guide_Map=True,Guide_Distance=mm(q["lock"]),Seed=q.get("seed",7))
        if q.get("gather"): put("Clump Hair Curves",f"C{k_} ringlets held together",Factor=q["gather"],Shape=q.get("gather_shape",.05),Tip_Spread=mm(q.get("spread",2.)),Guide_Distance=mm(q["lock"]),Existing_Guide_Map=True,Seed=q.get("seed",7))
    nw=c["noise"]; put("Hair Curves Noise","5 Low wave noise",Distance=mm(nw[0]),Scale=nw[1],Scale_along_Curve=nw[2],Offset_per_Curve=nw[3],Shape=.35); put("Frizz Hair Curves","5 Strand frizz",Distance=mm(c["frizz"]),Shape=.6)
    last[0]=on_cloth(t,N,L,keep_out(t,N,L,last[0],head,U),cloth,back,zmax,U,60 if front else 5000,front[0] if front else None)
    if front: last[0]=on_cloth(t,N,L,last[0],cloth,-back,zmax,U,60,front[1])
    put("Trim Hair Curves","6 Staggered ends",Replace_Length=False,Length_Factor=1.,Random_Offset=c["length_variation"]); put("Set Hair Curve Profile","7 Strand thickness",Replace_Radius=True,Radius=mm(c["root_radius_mm"]),Shape=.35,Factor_Min=c["tip_factor"],Factor_Max=1.)
    m=N("GeometryNodeSetMaterial"); m.inputs["Material"].default_value=mat; L(last[0],m.inputs[0]); L(m.outputs[0],z.inputs[0]); return t
def build(K,root,col,cf,scalp,go,G,SH,H,part,get,loc,W,U,gd):
    c=cf["strand"]; rng=np.random.default_rng(cf["seed"]+1); me=scalp.data; dn=np.empty(len(me.vertices),"f"); me.attributes["density"].data.foreach_get("value",dn); area=sum(p.area*float(np.mean([dn[i] for i in p.vertices])) for p in me.polygons); mat=hair_material(f"{K} strands",c)
    cu=go.data.copy(); cu.name=f"{K} | hair"; cu.surface=scalp; cu.surface_uv_map="ScalpUV"; cu.materials.clear(); cu.materials.append(mat); o=D.objects.new(f"{K} | hair",cu); o.parent=root; col.objects.link(o); md=o.modifiers.new("Groom","NODES"); md.node_group=groom_tree(f"{K} groom",c,area,mat,U,part["head"],[o for k,o in part.items() if o.type=="MESH" and any(s in k for s in cf.get("lies_on",("scarf","collar","desert suit","chest shell","arm shell")))],W(np.array([[0,1.,0]]))[0]-W(np.zeros((1,3)))[0],float(W(np.array([[0,0,-.080]]))[0,2]/U),(lambda bk:(float(W(np.array([[0,.075,0]]))[0]@bk/U),float(-W(np.array([[0,.030,0]]))[0]@bk/U)))(W(np.array([[0,1.,0]]))[0]-W(np.zeros((1,3)))[0]) if cf.get("front_fall") else False)
    md.node_group.nodes["1 Interpolate"].inputs["Viewport Amount"].default_value=1.; dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); d=ev.data; n=len(d.curves); m=len(d.points); q=np.empty(m*3,"f"); d.attributes["position"].data.foreach_get("vector",q); r=np.empty(m,"f"); d.attributes["radius"].data.foreach_get("value",r); q=q.reshape(-1,3); print("STRANDS",n,"points",m,"per strand",round(m/max(n,1),1),"radius mm",round(float(r.min())*U*1000,4),round(float(r.max())*U*1000,4),"| hair area cm2",round(area*U*U*1e4),"| bad numbers",int((~np.isfinite(q)).sum()),"| attributes",[a.name for a in d.attributes],flush=True)
    rt=loc(q.reshape(n,-1,3)[:,0].astype(float)); tp=rt[rt[:,2]>.085,0]-cf["part_x"]; print("STRANDS roots per mm from the part, right side then left:",np.histogram(tp,np.arange(-.016,.0161,.002))[0].tolist(),flush=True)
    fine(K,root,col,cf,loc(q.astype(float)).reshape(n,-1,3),r,H,part,get,loc,W,U,gd,rng,G)
    md.node_group.nodes["1 Interpolate"].inputs["Viewport Amount"].default_value=.15
def fine(K,root,col,cf,S,r,H,part,get,loc,W,U,gd,rng,G):
    c=cf["strand"]; sst,unit,C=gd.sst,gd.unit,gd.C; n,m,_=S.shape; t=np.linspace(0,1,m); tag=lambda s:f"{K} | {s}"
    # flyaways: single hairs that have come loose from the outside of the mass, most at the crown, the part and the nape
    rt=S[:,0]; ab=gd.above(rt,cf); w=.25+1.*np.exp(-((rt[:,0]-cf["part_x"])/.022)**2)*(rt[:,2]>.07)+.8*sst(rt[:,2],.085,.105)+.5*(rt[:,1]>.14); w=w*(np.linalg.norm(S[:,m//4]-C,axis=1)>.095); i=rng.choice(n,c["flyaways"],replace=False,p=w/w.sum()); V=S[i]; L=rng.uniform(.30,.95,len(i)); x=np.clip(t[None]*L[:,None]*(m-1),0,m-1.001); a=x.astype(int); f=(x-a)[...,None]; V=np.take_along_axis(V,a[...,None],1)*(1-f)+np.take_along_axis(V,a[...,None]+1,1)*f
    out=V-np.stack([V[...,0]*0,np.full(V.shape[:2],.10),np.minimum(V[...,2],.02)],2); out=unit(unit(out)+rng.normal(0,.45,(len(i),1,3))); am=(.002+.013*rng.random(len(i))**2.6)[:,None]; d=np.linalg.norm(np.diff(V,axis=1,prepend=V[:,:1]),axis=2).cumsum(1); V=V+out*(am*sst(d,.004,.07)*(1+.5*np.sin(d*rng.uniform(25,70,len(i))[:,None]+rng.random(len(i))[:,None]*6.28)))[...,None]+(rng.normal(0,.0035,(len(i),1,3))*np.sin(d*55+rng.random(len(i))[:,None]*6.28)[...,None]*sst(d,.02,.12)[...,None])
    M2=hair_material(f"{K} flyaways",{**c,"melanin":c["melanin"]-.02,"dust":c["dust"]*1.4}); curves(tag("hair flyaways"),root,col,V,.030*np.linspace(1,.3,m),M2,W,U)
    # single locks that have come loose: hand-placed, each a small tapering bundle
    tl=[]
    for q,(pts,num,wd) in enumerate(cf.get("tendrils",())):
        lie=cf.get("tendril_lie")
        if lie:          # locks given as front view points: laid over the forehead, lifted a little off the skin
            q2=np.array(pts,float); a2=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q2,axis=0),axis=1))]; b2=np.linspace(0,a2[-1],40); q2=np.stack([np.interp(b2,a2,q2[:,k]) for k in(0,1)],1); q2[1:-1]=gd.blur(q2,8)[1:-1]; pts=[]
            for x_,z_ in q2: h_=H.hb.ray_cast(Vector((x_,-.3,z_)),Vector((0,1,0)),.6); pts.append(np.array(h_[0]) if h_[0] is not None else pts[-1])
            nv=np.array([np.array(H.hb.find_nearest(Vector(p.tolist()))[1]) for p in pts]); pts=np.array(pts)+gd.unit(gd.blur(nv,6))*np.interp(np.linspace(0,1,40),(0,.35,.8,1),(0,lie*1.1,lie,lie*.6))[:,None]
        p_=np.array(pts,float); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p_,axis=0),axis=1))]; s2=np.linspace(0,s_[-1],36); ln=np.stack([np.interp(s2,s_,p_[:,k]) for k in range(3)],1); ln[1:-1]=gd.blur(ln,14)[1:-1]; h_=H.hb.find_nearest(Vector(ln[0].tolist())); ln+=(np.array(h_[0])-ln[0])*np.exp(-s2/.02)[:,None]; T_=unit(np.gradient(ln,axis=0)); N_=unit(np.cross(T_,np.array((0,-1.,.2)))); B_=np.cross(T_,N_); an=rng.random(num)*6.283; rr=np.sqrt(rng.random(num))*wd; w_=np.interp(np.linspace(0,1,36),(0,.15,.6,1),(1.5,1.,.75,.25)); tw=s2*(14 if lie else 38); V=ln[None]+(rr[:,None]*w_[None]*np.cos(an[:,None]+tw[None]))[...,None]*N_[None]+(rr[:,None]*w_[None]*np.sin(an[:,None]+tw[None])*(.45 if lie else 1.))[...,None]*B_[None]; cut=rng.uniform(.80,1,num)[:,None]*np.linspace(0,35,36)[None]; a_=np.minimum(cut.astype(int),34); f_=(cut-a_)[...,None]; V=np.take_along_axis(V,a_[...,None],1)*(1-f_)+np.take_along_axis(V,a_[...,None]+1,1)*f_; tl.append(V+rng.normal(0,.0004,(num,1,3)))
    if tl: curves(tag("hair loose locks"),root,col,np.concatenate(tl),.043*np.linspace(1,.35,36),bpy.data.materials[f"{K} strands"],W,U)
    # along the part some hairs start on one side and fall to the other, so the part is a soft line and not a bare strip
    if c["part_crossers"]: near=np.nonzero((np.abs(rt[:,0]-cf["part_x"])<.0085)&(rt[:,2]>.062))[0]; i=rng.choice(near,min(len(near),c["part_crossers"]),replace=False); V=S[i].copy(); tp=V[:,0,0]-cf["part_x"]; go_=-np.sign(tp)*(np.abs(tp)+rng.uniform(-.0005,.0040,len(i))); d=np.linalg.norm(np.diff(V,axis=1,prepend=V[:,:1]),axis=2).cumsum(1); r0=V[:,0].copy(); r0[:,0]+=go_; r0=np.array([(lambda h:np.array(h[0])-np.array(h[1])*.0004)(H.hb.find_nearest(Vector(x.tolist()))) for x in r0]); V+=(r0-V[:,0])[:,None]*np.exp(-d/.011)[...,None]; b_=np.exp(-((d-.012)/.010)**2)*.0016; V[...,2]+=b_; curves(tag("hair over the part"),root,col,V,.036*np.linspace(1,.28,m),bpy.data.materials[f"{K} strands"],W,U)
    if c["back_crossers"]: near=np.nonzero((np.abs(rt[:,0]-cf["part_x"])<.020)&(rt[:,1]>.108))[0]; i=rng.choice(near,min(len(near),c["back_crossers"]),replace=False); V=S[i].copy(); d=np.linalg.norm(np.diff(V,axis=1,prepend=V[:,:1]),axis=2).cumsum(1); V[...,0]+=(cf["part_x"]-V[...,0].mean(1)+rng.normal(0,.009,len(i)))[:,None]*gd.sst(d,.0,.06)*.8; V[...,1]+=.0015*gd.sst(d,.01,.05); curves(tag("hair over the back"),root,col,V,.040*np.linspace(1,.28,m),bpy.data.materials[f"{K} strands"],W,U)      # and down the back nothing splits left from right
    # baby hairs along the hairline: short, thin, not quite in line with the rest
    hd=part["head"]; P=loc(get(hd)); T=np.array([(q.vertices[0],q.vertices[k],q.vertices[k+1]) for q in hd.data.polygons for k in range(1,len(q.vertices)-1)]); ce=P[T].mean(1); a_=gd.above(ce,cf); ph=np.arctan2(np.abs(ce[:,0]),-(ce[:,1]-.095)); ok=(a_>.0022)&(a_<.0105)&(ph<2.9)&(np.linalg.norm(ce-C,axis=1)<.14)&~((ph>1.30)&(ph<1.95)); T=T[ok]; ce=ce[ok]; ar=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)*np.interp(a_[ok],(.0022,.005,.0105),(.25,1,.6)); k=rng.choice(len(T),c["baby_hairs"],p=ar/ar.sum()); b=rng.dirichlet((1,1,1),len(k)); X=(P[T[k]]*b[...,None]).sum(1); N=unit(np.cross(P[T[k,1]]-P[T[k,0]],P[T[k,2]]-P[T[k,0]])); N*=np.sign((N*(X-C)).sum(1,keepdims=True))
    g0=G[:,0]; j=np.array([np.argmin(((g0-x)**2).sum(1)+1e3*(np.sign(g0[:,0]-cf["part_x"])!=np.sign(x[0]-cf["part_x"]))) for x in X]); fl=unit(G[j,4]-G[j,0]); d0=unit(fl+rng.normal(0,.13,X.shape)); d0=unit(d0-N*(d0*N).sum(1,keepdims=True)); ln=rng.uniform(.010,.030,len(X))*np.interp(rng.random(len(X)),(0,1),(.7,1)); s=np.linspace(0,1,9)[None,:,None]; dn=unit(fl-N*(fl*N).sum(1,keepdims=True))
    B=X[:,None]-N[:,None]*.0004+ln[:,None,None]*(d0[:,None]*(s-.35*s*s)+dn[:,None]*.35*s*s+N[:,None]*(.30*s-.20*s*s))+rng.normal(0,.0006,(len(X),1,3))*np.sin(s*3); curves(tag("hair baby hairs"),root,col,B,.024*np.linspace(1,.25,9),M2,W,U)
    # skin under the hair: darker and a little rougher, so a gap reads as scalp
    ab=gd.above(P,cf); ph=np.arctan2(np.abs(P[:,0]),-(P[:,1]-.095)); at=hd.data.attributes["under"]; o_=np.empty(len(P),"f"); at.data.foreach_get("value",o_); new=np.maximum(c["scalp_dark"],.96*np.exp(-((P[:,0]-cf["part_x"])/.009)**4)*(P[:,2]>.05))*sst(ab,.0005,.014)*(np.linalg.norm(P-C,axis=1)<.14)*(P[:,2]>-.09); brow=(P[:,2]<.036)&(P[:,2]>.004)&(ph<.80); at.data.foreach_set("value",np.where(brow,o_*.8,new).astype("f")); mt=hd.data.materials[0]; nt=mt.node_tree; pn=nt.nodes["Principled BSDF"]; q=nt.nodes.new("ShaderNodeAttribute"); q.attribute_name="under"; md=nt.nodes.new("ShaderNodeMath"); md.operation="MULTIPLY_ADD"; md.inputs[1].default_value=.25; rl=pn.inputs["Roughness"]; nt.links.new(q.outputs["Fac"],md.inputs[0])
    if rl.is_linked: nt.links.new(rl.links[0].from_socket,md.inputs[2])
    else: md.inputs[2].default_value=rl.default_value
    nt.links.new(md.outputs[0],rl)
    # brows
    old=D.collections["HAIR_OLD"]
    for k_ in [q for q in("brows","lashes") if q in part]: o=part[k_]; col.objects.unlink(o); old.objects.link(o); o.hide_render=True; o.name="HAIR_OLD "+o.name.replace(" | "," ")
    def face(x,z):
        h=H.hb.ray_cast(Vector((x,-.2,z)),Vector((0,1,0)),.3); return (np.array(h[0]),np.array(h[1])) if h[0] is not None else (np.array((x,-.03,z)),np.array((0,-1.,0)))
    M3=hair_material(f"{K} brows",{**c,"melanin":c["brow_melanin"],"tip_lighter":.05,"redness":c["redness"]-.12,"dust":0.,"roughness":.36}); BX=(.0100,.0220,.0400,.0535); BZ=cf["brow_height"]; nb=c["brow_hairs"]; Q=[]; RR=[]
    for g in(1,-1):
        for _ in range(nb):
            a=rng.random()**.92; bt=c.get("brow_thick",1.); x=.0100+.0435*a; hw=np.interp(a,(0,.12,.35,.7,1),(.0026,.0042,.0040,.0025,.0008)); v=np.clip(rng.normal(0,.52),-1.15,1.15); z=np.interp(x,BX,BZ)+v*hw*bt; p,nn=face(g*x,z); up=np.interp(a,(0,.10,.30,.65,1),(1.5,1.05,.42,.02,-.35))-v*np.interp(a,(0,.15,.5,1),(.05,.45,.55,.25)); d=np.array((g*np.interp(a,(0,.1,.3,1),(.28,.65,1,1)),0,up))+rng.normal(0,.11,3); d=unit(d-nn*(d@nn)); L_=rng.uniform(.0060,.0098)*np.interp(a,(0,.12,.6,1),(.72,1,.95,.62)); s_=np.linspace(0,1,8)[:,None]; bend=unit(np.array((g*1.,0,-.10))-nn*(np.array((g*1.,0,-.10))@nn)); q_=p-nn*.0003+L_*(d*(s_-.22*s_**2)+bend*.22*s_**2)+nn*L_*(.16*s_-.13*s_**2)
            for e in range(1,8):
                f_=H.hb.find_nearest(Vector(q_[e].tolist()),.01)
                if f_[0] is not None: sd=(Vector(q_[e].tolist())-f_[0]).dot(f_[1]); q_[e]+=np.array(f_[1])*max(0,.00022*min(e,3)-sd)
            Q.append(q_)
    curves(tag("brow hairs"),root,col,np.array(Q),(c.get("brow_radius",.036)*np.linspace(1,.25,8))[None]*rng.uniform(.75,1.1,(len(Q),1)),M3,W,U)
    # lashes, rooted on the edge of the lids and gathered in small groups
    lm=loc(get(part["lashes"])); par=np.arange(len(lm))
    def find(a):
        while par[a]!=a: a=par[a]
        return a
    for e in part["lashes"].data.edges: par[find(e.vertices[0])]=find(e.vertices[1])
    ids=np.array([find(a) for a in range(len(lm))]); A=[]; ra=[]
    isl=[lm[ids==k_] for k_ in np.unique(ids)]; print("LASH islands",[(len(q),*(q.mean(0)*1000).round(1)) for q in isl],flush=True)
    for q in isl:          # the upper lid is the higher island of each eye, whatever the shape of the lids
        g=np.sign(q[:,0].mean()); up=q[:,2].mean()>=max(o_[:,2].mean() for o_ in isl if np.sign(o_[:,0].mean())==g)-1e-6; ax=np.abs(q[:,0]); w_=np.ptp(ax); lim=(ax.min()+w_*(.05 if up else .10),ax.max()-w_*(.10 if up else .14)); xs=np.linspace(*lim,13); edge=[]
        for x in xs: near=q[np.abs(ax-x)<.0016]; near=near if len(near) else q[np.argsort(np.abs(ax-x))[:3]]; edge.append(near[np.argmax(near[:,1])])
        edge=gd.blur(np.array(edge),1); num=c["upper_lashes"] if up else c["lower_lashes"]; al=np.sort(np.clip((np.arange(num)+rng.uniform(-.45,.45,num))/num,0,1)) if up else np.sort(rng.uniform(.12,1,num)); grp=np.floor(al*num/rng.choice((3.4,4.2))); 
        for z_,b_ in enumerate(al):
            rt_=np.array([np.interp(b_,np.linspace(0,1,13),edge[:,q_]) for q_ in range(3)])+rng.normal(0,.00018,3); gc=al[grp==grp[z_]].mean(); fan=(b_*.35+gc*.65-.38)*1.15+rng.normal(0,.05); s_=np.linspace(0,1,10)[:,None]
            if up: L_=rng.uniform(.0078,.0112)*np.interp(b_,(0,.2,.75,1),(.62,.88,1.02,.86)); v_=rt_+L_*(np.array((0,-1.,0))*(.86*s_-.22*s_**2)+np.array((0,0,1.))*(-.10*s_+.72*s_**2)+np.array((g*fan,0,0))*(.55*s_+.35*s_**2))
            else: L_=rng.uniform(.0042,.0068)*np.interp(b_,(0,.3,.8,1),(.6,.9,1,.8)); v_=rt_+L_*(np.array((0,-1.,0))*(.72*s_-.10*s_**2)+np.array((0,0,-1.))*(.62*s_-.22*s_**2)+np.array((g*fan,0,0))*(.55*s_+.25*s_**2))
            v_=rt_+(v_-rt_)*c.get("lash_scale",1.)
            for q_ in range(1,10):          # no lash runs under the skin of the lid
                h_=H.hb.find_nearest(Vector(v_[q_].tolist())); d_=(Vector(v_[q_].tolist())-h_[0]).dot(h_[1]) if h_[0] is not None else 1.; v_[q_]+=np.array(h_[1])*max(.00012+.00004*q_-d_,0) if h_[0] is not None else 0
            A.append(v_); ra.append(.050 if up else .032)
    M4=hair_material(f"{K} lashes",{**c,"melanin":c["lash_melanin"],"tip_lighter":0.,"redness":.12,"random_color":.02,"dust":0.,"roughness":.34}); curves(tag("lash hairs"),root,col,np.array(A),np.array(ra)[:,None]*np.linspace(1,.18,10)[None]**.8,M4,W,U); print("FINE flyaways",c["flyaways"],"baby hairs",c["baby_hairs"],"brow hairs",len(Q),"lashes",len(A),flush=True)
