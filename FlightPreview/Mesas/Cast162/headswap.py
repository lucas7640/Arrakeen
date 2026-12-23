# Gives a finished figure without hair another head (head, eyes, lashes, teeth) made with finish.py from the same body. Never saves over the input.
# blender -b --factory-startup FIGURE.blend --python headswap.py -- HEADFIG.blend BONES.npz OUT.blend
import bpy, sys, os, numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
HF,BN,OUT=sys.argv[sys.argv.index("--")+1:][:3]; D=bpy.data; U=1.5; ob=lambda n:next(o for o in D.objects if o.name.endswith("| "+n) and "HAIR_OLD" not in o.name); root=ob("hands").parent; col=ob("hands").users_collection[0]
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
Z=np.load(BN); low=float(Z["z"])-co(ob("forearm wrapping 1"))[:,2].mean()*U; W=("head","eyes","lashes","teeth"); old={n:co(ob(n)) for n in W}; oldm=ob("head").data.materials[0]
def cheek(o,e):
    m=o.data.materials[0]; im=next(n for n in m.node_tree.nodes if n.type=="TEX_IMAGE").image; w,h=im.size; px=np.empty(w*h*4,"f"); im.pixels.foreach_get(px); px=px.reshape(h,w,4)[...,:3]; n=len(o.data.loops); uv=np.empty(n*2,"f"); o.data.uv_layers[0].data.foreach_get("uv",uv); uv=uv.reshape(-1,2); vi=np.empty(n,"i"); o.data.loops.foreach_get("vertex_index",vi); c=px[np.clip((uv[:,1]%1*h).astype(int),0,h-1),np.clip((uv[:,0]%1*w).astype(int),0,w-1)]; out=np.zeros((len(o.data.vertices),3)); out[vi]=c; mid=(e.max(0)+e.min(0))/2; l=(co(o)-mid)*U; k=(l[:,1]<.03)&(np.abs(np.abs(l[:,0])-.043)<.014)&(np.abs(l[:,2]+.040)<.016); return out[k].mean(0)
c0=cheek(ob("head"),old["eyes"])
for n in W: o=ob(n); D.objects.remove(o)
with D.libraries.load(HF) as (a,q): q.objects=[n for n in a.objects if n.split("| ")[-1] in W]
for o in q.objects:
    n=o.name.split("| ")[-1].split(".")[0]; m=o.matrix_world.copy(); p=co(o); p[:,2]-=low/U; o.data.vertices.foreach_set("co",p.astype("f").ravel()); o.data.update(); o.parent=root; o.matrix_parent_inverse.identity(); o.matrix_basis.identity(); [c.objects.unlink(o) for c in list(o.users_collection)]; col.objects.link(o); o.name=f"{root.name} | {n}"; print("SWAP",o.name,"moved mm",((p.mean(0)-old[n].mean(0))*U*1000).round(1).tolist())
for o in list(D.objects):
    if o.type=="EMPTY" and o is not root and not o.children: D.objects.remove(o)
hd=ob("head"); e=co(ob("eyes")); c1=cheek(hd,e); print("SKIN cheek before",c0.round(3),"now",c1.round(3)); hs=next(n for n in hd.data.materials[0].node_tree.nodes if n.type=="HUE_SAT"); print("SKIN gain",float(c0.mean()/c1.mean())); hs.inputs["Value"].default_value=.90*float(c0.mean()/c1.mean())
mid=(e.max(0)+e.min(0))/2; l=(co(hd)-mid)*U; k=(np.abs(l[:,0])<.0022)&(l[:,1]<.02); z=np.arange(-.135,-.030,.0025); y=[l[k&(np.abs(l[:,2]-a)<.0018),1].min() if (k&(np.abs(l[:,2]-a)<.0018)).any() else np.nan for a in z]; print("PROFILE z,y mm",[(round(a*1000,1),round(float(b)*1000,1)) for a,b in zip(z,y)])
# ---------------------------------------------------------------- 35 years of desert sun: light lines as real relief, a little more color in the skin
import math
from kit import sub, sst, normals, attr, blur
sub(hd,1); q=co(hd); ln=e[e[:,0]>mid[0]].mean(0)-e[e[:,0]<=mid[0]].mean(0); yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.))); l=((q-mid)*U)@RZ; P2=l[:,[0,2]]; G=lambda x,s:np.exp(-(x/s)**2); h=np.zeros(len(q)); rng=np.random.default_rng(35)
def line(pts,wd,dep,wob=.0004):
    global h
    p=np.array(pts,float)+rng.normal(0,.0006,(len(pts),2)); u=np.linspace(0,len(p)-1,40); c=np.stack([np.interp(u,np.arange(len(p)),p[:,k]) for k in(0,1)],1); c=blur(c,24); c[:,1]+=wob*np.sin(np.linspace(0,9,40)+rng.uniform(0,6)); near=(np.abs(P2-c.mean(0)).max(1)<.055)&(l[:,1]<.055); ix=np.nonzero(near)[0]; d=np.linalg.norm(P2[ix][:,None]-c[None],axis=2); k=d.argmin(1); a=k/39; f=sst(a,0,.22)*(1-sst(a,.74,1.))*(.75+.25*np.sin(a*17+rng.uniform(0,6))); d=d[np.arange(len(ix)),k]; h[ix]+=f*dep*(-G(d,wd)+.35*G(d-wd*2.1,wd*1.2))
for z,x,d in((.0325,.034,.00030),(.0405,.038,.00038),(.0480,.033,.00030)): line([(-x,z-.0025),(-x*.5,z+.0012),(0,z-.0008),(x*.5,z+.0014),(x,z-.0020)],.00105,d)
for g in(1,-1):
    for a_ in(((.0505,.0040),(.0560,.0085),(.0615,.0140)),((.0515,-.0010),(.0580,-.0008),(.0650,.0015)),((.0505,-.0060),(.0565,-.0100),(.0620,-.0155))): line([(g*x,z) for x,z in a_],.00085,.00036,.0002)
    line([(g*.0062,.0095),(g*.0070,.0175),(g*.0062,.0260)],.0011,.00042,.0002); line([(g*.0185,-.0140),(g*.0290,-.0185),(g*.0410,-.0135)],.0014,.00030); line([(g*.0190,-.0480),(g*.0255,-.0580),(g*.0305,-.0690),(g*.0325,-.0800)],.0021,.00058); line([(g*.0300,-.0860),(g*.0315,-.0940),(g*.0305,-.1010)],.0014,.00026)
v=q+normals(hd)*(h/U)[:,None]; hd.data.vertices.foreach_set("co",v.astype("f").ravel()); hd.data.update(); attr(hd,"line",np.clip(-h/.00040,0,1)); print("LINES depth mm",round(float(-h.min())*1000,2),"points",len(q))
m=hd.data.materials[0]; nt=m.node_tree; N=nt.nodes; L=nt.links.new; p=next(x for x in N if x.type=="BSDF_PRINCIPLED"); src=p.inputs["Base Color"].links[0].from_socket
def mixc(fac,a,c): x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; L(fac,x.inputs[0]); L(a,x.inputs[6]); x.inputs[7].default_value=(*c,1); return x.outputs[2]
def at_(nme,k): a=N.new("ShaderNodeAttribute"); a.attribute_name=nme; x=N.new("ShaderNodeMath"); x.operation="MULTIPLY"; L(a.outputs["Fac"],x.inputs[0]); x.inputs[1].default_value=k; return x.outputs[0]
def spots(sc_,lo,hi,k): t=N.new("ShaderNodeTexCoord"); x=N.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=sc_; x.inputs["Detail"].default_value=5; L(t.outputs["Object"],x.inputs["Vector"]); r=N.new("ShaderNodeMapRange"); r.inputs[1].default_value,r.inputs[2].default_value,r.inputs[4].default_value=lo,hi,k; L(x.outputs[0],r.inputs[0]); return r.outputs[0]
lid=np.max([np.exp(-(((l[:,0]-g*.0300)/.0190)**2+((l[:,2]-.0050)/.0115)**2)**2) for g in(1,-1)],0)*(l[:,1]<.03); attr(hd,"lid",lid); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; L(at_("lid",.62),x.inputs[0]); L(src,x.inputs[6]); x.inputs[7].default_value=(*[float((v*.93)**2.2) for v in c1*.90*float(c0.mean()/c1.mean())],1); src=x.outputs[2]
c=mixc(at_("warm",.30),src,(1.02,.76,.66)); c=mixc(spots(34.,.45,.72,.45),c,(.86,.76,.70)); c=mixc(spots(330.,.60,.74,.50),c,(.78,.62,.52)); c=mixc(at_("line",.35),c,(.80,.62,.54)); L(c,p.inputs["Base Color"]); hs.inputs["Value"].default_value*=.95; hs.inputs["Saturation"].default_value=1.02
for x in N:
    if x.type=="BUMP": x.inputs["Strength"].default_value=.40
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SWAP saved",flush=True)
