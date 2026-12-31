# Puts the new head (head, eyes, lashes, teeth) on a hairless copy of the approved Hayt. The approved file is only read.
# blender -b --factory-startup ..\Cast162\Hayt_162_white02.blend --python-exit-code 1 --python fit.py -- CONTROL_FIG.blend NEW_FIG.blend OUT.blend
import bpy, sys, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
CF,HF,OUT=sys.argv[sys.argv.index("--")+1:][:3]; D=bpy.data; U=1.5; W=("head","eyes","lashes","teeth"); root=D.objects["Hayt"]; col=D.collections["Hayt"]
if os.path.exists(OUT): raise SystemExit("exists already: "+OUT)
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
def load(f):
    with D.libraries.load(f) as (a,q): q.objects=[n for n in a.objects if n.split("| ")[-1] in W]
    return {o.name.split("| ")[-1].split(".")[0]:o for o in q.objects}
old={"head":co(D.objects["Hayt | head"]),"eyes":co(D.objects["Hayt | eyes"]),"teeth":co(D.objects["Hayt | teeth"]),"lashes":co(next(o for o in D.objects if "lashes" in o.name and o.type=="MESH"))}
C=load(CF); d=old["head"]-co(C["head"]); sh=d.mean(0); print("CONTROL shift mm",(sh*U*1000).round(2).tolist(),"left over mm",{n:round(float(np.abs(old[n]-co(C[n])-sh).max())*U*1000,3) for n in W}); hc=co(C["head"])+sh
for o in C.values(): D.objects.remove(o)
for o in list(D.objects):
    if o.type=="CURVES" or o.name in("Hayt | scalp",) or o.name.startswith("HAIR_OLD") or o.name.split("| ")[-1] in W: D.objects.remove(o)
if "HAIR_OLD" in D.collections: D.collections.remove(D.collections["HAIR_OLD"])
hm=D.objects["Hayt | hands"].data.materials[0]
for n,o in load(HF).items():
    o.data.vertices.foreach_set("co",(co(o)+sh).astype("f").ravel()); o.data.update(); o.parent=root; o.matrix_parent_inverse.identity(); o.matrix_basis.identity(); [c.objects.unlink(o) for c in list(o.users_collection)]; col.objects.link(o); o.name="Hayt | "+n
h=D.objects["Hayt | head"]; p=co(h); m=np.linalg.norm(p-hc,axis=1)*U*1000; z=p[:,2]*U; print("HEAD points",len(p),len(hc))
for a,b in((0,1.58),(1.58,1.60),(1.60,1.62),(1.62,1.64),(1.64,1.66),(1.66,1.70),(1.70,1.80),(1.80,2)): k=(hc[:,2]*U>=a)&(hc[:,2]*U<b); print("  height",a,b,"points",int(k.sum()),"moved mm median/max",m[k].mean().round(2) if k.any() else None,m[k].max().round(2) if k.any() else None)
e0,e1=old["eyes"]*U,co(D.objects["Hayt | eyes"])*U; c=lambda q:(q.max(0)+q.min(0))/2; print("EYES middle old",c(e0).round(4),"new",c(e1).round(4),"| top of head old",(hc[:,2].max()*U).round(4),"new",z.max().round(4),"| chin/teeth",c(co(D.objects["Hayt | teeth"])*U).round(3))
import math
E=e0/U; x0=(E[:,0].min()+E[:,0].max())/2; ce=[(q.min(0)+q.max(0))/2 for q in(E[E[:,0]>x0],E[E[:,0]<=x0])]; mid=(ce[0]+ce[1])/2; ln=ce[0]-ce[1]; yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.))); a=((hc-mid)*U)@RZ; b_=((p-mid)*U)@RZ; fr=a[:,1]<.03
for nme,x,z in(("brow inner",.010,.0135),("brow",.022,.0172),("brow top",.040,.0208),("brow end",.0535,.0168),("nose bridge",0,.005),("nose tip",0,-.036),("nose base",0,-.050),("mouth gap",0,-.0775),("upper lip edge",0,-.0683),("lower lip edge",0,-.0885),("mouth corner",.0270,-.0765),("chin front",0,-.108),("cheekbone",.056,-.022),("jaw corner",.060,-.080)):
    k=np.nonzero(fr if nme!="jaw corner" else a[:,1]<.08)[0]; d_=np.hypot(a[k,0]-x,a[k,2]-z); near=k[d_<d_.min()+.0008]; i=near[np.argmin(a[near,1])]; print("MARK",nme,"old",(a[i]*1000).round(1).tolist(),"new",(b_[i]*1000).round(1).tolist())
D.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("FIT saved",flush=True)

