# Last step for each person: brows, lashes and beard as strands, painted marks, then the finished file (the drafts are never written over).
# blender -b --factory-startup FIG.blend --python run.py -- last.py OUT.blend
import bpy, sys, os, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import guides2 as gd, strands2 as st, face_hair, beard, longbeard
OUT=sys.argv[sys.argv.index("--")+1]; D=bpy.data; U=1.5; sst=gd.sst
root=next(o for o in D.objects if o.type=="EMPTY" and o.parent is None and any(c.name.endswith("| head") for c in o.children)); K=root.name; col=D.collections[K]; part={o.name.split(" | ")[-1]:o for o in root.children}
WHITE=dict(melanin=.002,redness=.0,roughness=.34,random_color=.0,tip_lighter=.0,clump_variation=.002,strand_variation=.004,dust=.035); GREY=dict(WHITE,melanin=.05,strand_variation=.06,clump_variation=.02); DARK=dict(melanin=.93,redness=.20,roughness=.36,random_color=.08,tip_lighter=.05,clump_variation=0.,strand_variation=.05,dust=.08)
MAN=dict(brow_hairs=900,brow_thick=1.45,brow_radius=.044,upper_lashes=150,lower_lashes=60,lash_scale=.84); WOMAN=dict(brow_hairs=760,brow_thick=1.05,brow_radius=.038,upper_lashes=190,lower_lashes=80,lash_scale=.98); BH=(.0135,.0172,.0208,.0168)
STYLE={"Stilgar":dict(MAN,look=DARK,brow_melanin=.92,lash_melanin=.98,brow_thick=1.7,beard=dict(kind="short",length=.0135,moustache=.0098,hairs=30000,look=dict(DARK,strand_variation=.09))),
 "Fremen scout":dict(MAN,look=DARK,brow_melanin=.92,lash_melanin=.98),
 "Fremen elder":dict(MAN,look=WHITE,brow_melanin=.05,lash_melanin=.30,brow_thick=1.9,beard=dict(kind="long",length=.165,moustache=.050,hairs=34000,look=WHITE)),
 "Salt elder":dict(MAN,look=GREY,brow_melanin=.12,lash_melanin=.40,brow_thick=1.8,beard=dict(kind="long",length=.085,moustache=.034,hairs=30000,guides=560,look=GREY)),
 "Dusk elder":dict(MAN,look=WHITE,brow_melanin=.05,lash_melanin=.30,brow_thick=2.0,beard=dict(kind="long",length=.205,moustache=.060,hairs=36000,look=WHITE)),
 "Fremen woman":dict(WOMAN,look=DARK,brow_melanin=.92,lash_melanin=.98), "Hoop cloak":dict(WOMAN,look=DARK,brow_melanin=.90,lash_melanin=.98), "Sun walker":dict(MAN,look=DARK,brow_melanin=.85,lash_melanin=.96),
 "Water keeper":dict(MAN,look=DARK,brow_melanin=.88,lash_melanin=.96), "Canopy pilgrim":dict(MAN,look=DARK,brow_melanin=.88,lash_melanin=.96), "Water-world pilgrim":dict(MAN,look=DARK,brow_melanin=.55,lash_melanin=.90,brow_hairs=520,brow_thick=1.0,paint=True)}
def get(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
F=lambda o:[tuple(q.vertices) for q in o.data.polygons]
q=STYLE.get(K)
if q and "eyes" in part:
    p=get(part["eyes"]); x0=(p[:,0].min()+p[:,0].max())/2; e=[(a.min(0)+a.max(0))/2 for a in(p[p[:,0]>x0],p[p[:,0]<=x0])]; mid=(e[0]+e[1])/2*U; ln=e[0]-e[1]; yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.))); loc=lambda a:(a*U-mid)@RZ; W=lambda l:l@RZ.T+mid; hv=loc(get(part["head"])); hf=F(part["head"]); H=gd.Head(hv,hf,hv,hf); bh=np.array(q.get("brow_height",BH))
    # find the lips and the base of the nose on this face
    z=np.arange(-.105,-.030,.0005); y=np.array([(lambda h:h[0][1] if h[0] is not None else 0.)(H.hb.ray_cast(Vector((.0004,-.3,a)),Vector((0,1,0)),.5)) for a in z]); gr=lambda w:np.array([y[i]-(y[max(0,i-w)]+y[min(len(y)-1,i+w)])/2 for i in range(len(y))]); a=(z>-.100)&(z<-.056); mouth=z[a][np.argmax(gr(6)[a])]; a=(z>mouth+.010)&(z<mouth+.036); nose=z[a][np.argmax(gr(12)[a])]; print("FACE",K,"mouth",round(mouth,4),"nose base",round(nose,4),flush=True)
    os.environ["X"]="1"; old=D.collections.new("HAIR_OLD "+K); bpy.context.scene.collection.children.link(old); old.hide_render=True; D.collections.get("HAIR_OLD") or D.collections.new("HAIR_OLD"); c=dict(q["look"]|{k:v for k,v in q.items() if k not in("look","beard","paint")}); cf=dict(seed=sum(map(ord,K)),brow_height=tuple(bh),strand=c)
    face_hair.build(K,root,col,cf,H,part,get,loc,W,U,gd,st,D); at=part["head"].data.attributes["under"]; un=np.empty(len(hv),"f"); at.data.foreach_get("value",un); x=np.abs(hv[:,0]); by=np.interp(x,(.010,.022,.040,.0535),bh); dk=min(1.,q["brow_melanin"]+.1); un=np.maximum(un,.42*dk*np.exp(-((hv[:,2]-by)/.0042)**2)*sst(x,.008,.014)*(1-sst(x,.046,.056))*(hv[:,1]<0))
    if "beard" in q:
        b=q["beard"]; t0=min(mouth+.0192,nose-.0018); dz=mouth+.0775; bc=dict(scale=1.,top=(t0,t0-.0003,t0-.0007,t0-.0007,t0+.0008,-.0480+dz*.6,-.0310,.0020,.0400),mouth=mouth,lip_up=.0072 if b["kind"]=="long" else .0082,lip_low=.0100 if b["kind"]=="long" else .0116,lip_side=.0285,bottom=-.150,fade=.013,seed=cf["seed"]); bk=b["look"]; dark=min(1,bk["melanin"]+.05)
        # the mask of the short beards serves both kinds
        def mask(l):
            xx,yy,zz=np.abs(l[:,0]),l[:,1],l[:,2]; rag=.0022*np.sin(l[:,0]*210+1)+.0018*np.sin(l[:,1]*330+l[:,0]*90)+.0012*np.sin(l[:,2]*510); top=np.interp(xx,(0,.010,.022,.030,.040,.052,.064,.074,.082),bc["top"]); ch=sst(top-zz+rag*np.where(xx<.03,.4,1.),0,np.where(xx<.030,.0045,bc["fade"])); mo=(xx/bc["lip_side"])**2+((zz-mouth)/np.where(zz>mouth,bc["lip_up"],bc["lip_low"]))**2; ch*=sst(mo,.95,1.25); ch*=1-(1-sst(xx,.0035,.0075))*sst(zz,mouth+.010,mouth+.014)*.75; low=bc["bottom"]+.35*np.clip(yy,0,.09); ch*=sst(zz+rag,low,low+.012); return np.clip(ch*(1-sst(yy,.066,.078)),0,1)
        if b["kind"]=="short": sh,nb=beard.build(K,root,col,bc|dict(length=b["length"],moustache=b["moustache"],hairs=b["hairs"],radius_mm=.056,tuft=11,clump=.50,curl=.0010,skin_shadow=.55,look=bk),H,part,get,loc,W,U,gd,st); un=np.maximum(un,sh)
        else:
            cv,ct,n=[],[],0
            for k,o in part.items():
                if o.type!="MESH" or k in("head","eyes","lashes","teeth") or "hand" in k or "tube" in k: continue
                v=loc(get(o)); near=(np.abs(v[:,0])<.20)&(v[:,2]>-.42)&(v[:,2]<.05)&(v[:,1]<.12)
                if not near.any(): continue
                f=[f_ for f_ in F(o) if all(near[i] for i in f_)]; cv.append(v); ct+=[tuple(i+n for i in f_) for f_ in f]; n+=len(v)
            CB=BVHTree.FromPolygons(np.concatenate(cv).tolist(),ct) if ct else None; nb=longbeard.build(K,root,col,bc|dict(length=b["length"],moustache=b["moustache"],hairs=b["hairs"],guides=b.get("guides",640),radius_mm=.068,look=bk),mask,H,CB,part,get,loc,W,U,gd,st); un=np.maximum(un,mask(hv)*(hv[:,1]<.085)*.30*dark)
        print("BEARD",K,b["kind"],nb,"hairs",flush=True)
    at.data.foreach_set("value",un.astype("f"))
    if q.get("paint"):          # a painted stripe over the bald head, worn thin at the edges
        r=part["head"].data; on=((hv[:,2]>.030)|(hv[:,1]>.10))*np.clip((hv[:,2]+.8*np.clip(hv[:,1]-.08,0,.2)-.020)/.030,0,1)
        for n_,v_ in(("paintx",np.abs(hv[:,0])),("painton",on)): A=r.attributes.new(n_,"FLOAT","POINT"); A.data.foreach_set("value",v_.astype("f"))
        for m in r.materials:
            nt=m.node_tree; N=nt.nodes.new; Lk=nt.links.new; pr=next(a for a in nt.nodes if a.type=="BSDF_PRINCIPLED"); lk=pr.inputs["Base Color"].links; src=lk[0].from_socket if lk else None
            def at_(n): q_=N("ShaderNodeAttribute"); q_.attribute_name=n; return q_.outputs["Fac"]
            def mr(v,a,b,c_=0.,d_=1.): q_=N("ShaderNodeMapRange"); Lk(v,q_.inputs[0]); [setattr(q_.inputs[i+1],"default_value",x) for i,x in enumerate((a,b,c_,d_))]; return q_.outputs[0]
            def mm(op,a,b): q_=N("ShaderNodeMath"); q_.operation=op; [Lk(x,q_.inputs[i]) if hasattr(x,"links") else setattr(q_.inputs[i],"default_value",x) for i,x in enumerate((a,b))]; return q_.outputs[0]
            tc=N("ShaderNodeTexCoord"); no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=120; no.inputs["Detail"].default_value=7; Lk(tc.outputs["Object"],no.inputs["Vector"]); f_=no.outputs["Fac"]; x_=mm("ADD",at_("paintx"),mr(f_,.3,.7,-.0007,.0007)); band=mr(x_,.0128,.0136,1.,0.); line=mm("MULTIPLY",mr(x_,.0170,.0176),mr(x_,.0196,.0202,1.,0.)); k_=mm("MULTIPLY",mm("MAXIMUM",band,line),mm("MULTIPLY",mr(mm("ADD",at_("painton"),mr(f_,.3,.7,-.10,.10)),.44,.52),mr(f_,.30,.46,.55,.92)))
            mx=N("ShaderNodeMix"); mx.data_type="RGBA"; Lk(k_,mx.inputs[0])
            if src: Lk(src,mx.inputs[6])
            else: mx.inputs[6].default_value=pr.inputs["Base Color"].default_value
            mx.inputs[7].default_value=(.030,.115,.120,1); Lk(mx.outputs[2],pr.inputs["Base Color"])
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True); print("LAST saved",K,round(os.path.getsize(OUT)/1e6),"MB",flush=True)
