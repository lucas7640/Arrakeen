# Hayt's new face on the film's skeleton. As a module: apply() once per file, after the walk and the uniform; afterwards face('new') / face('first') swaps the two faces at any time.
# As a script: blender -b --factory-startup FILE.blend --python-exit-code 1 --python face_apply.py -- NEW.blend      (never overwrites)
# Nothing old is thrown away: the first face with its hair goes to a collection of its own. Clothes, hands, skeleton and walk are not touched.
import bpy, sys, os, numpy as np
from pathlib import Path
from mathutils import Matrix
from mathutils.kdtree import KDTree
HERE=Path(__file__).resolve().parent; D=bpy.data; PARTS=HERE/"new_face_parts.blend"; FIRST,NEW="Hayt | first face","Hayt | new face"
# metres above the floor, standing: above TOP the hair belongs to the head, below LOW it lies on collar and back; END: the tips
TOP,LOW,END=1.76,1.60,1.46
def face(which):
    for n,on in((FIRST,which=="first"),(NEW,which=="new")):
        c=D.collections.get(n)
        if c: c.hide_render=c.hide_viewport=not on
    print("FACE he has the",which,"face")
def co(d): a=np.empty(len(d.vertices)*3,"f"); d.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
def weights(old,new):
    """every point of the new piece takes over how the old one hangs on the joints"""
    a,b=co(old.data),co(new.data); names=[g.name for g in old.vertex_groups]; W=np.zeros((len(a),len(names)))
    for v in old.data.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    if len(a)==len(b): R=W
    else:
        k=KDTree(len(a)); [k.insert(p,i) for i,p in enumerate(a.tolist())]; k.balance(); R=np.zeros((len(b),len(names)))
        for i,p in enumerate(b.tolist()):
            h=k.find_n(p,4); w=np.array([1/(q[2]+1e-6) for q in h]); R[i]=(w[:,None]*W[[q[1] for q in h]]).sum(0)/w.sum()
    R=np.round(R/np.maximum(R.sum(1,keepdims=True),1e-9),3)
    for j,n in enumerate(names):
        g=new.vertex_groups.new(name=n)
        for u in np.unique(R[:,j]):
            if u>0: g.add(np.where(R[:,j]==u)[0].tolist(),float(u),"REPLACE")
    return {n:int((R[:,j]>0).sum()) for j,n in enumerate(names)}
def rest_group():
    """the long hair rests on collar and back while the head nods and turns, and swings a little with the steps (made as in Walk1617\\sway_apply.py, with this hair's own heights)"""
    sys.path.insert(0,str(HERE.parent/"Walk1617")); import sway_apply as W
    W.TOP,W.LOW,W.END,W.NAME=TOP/1.5,LOW/1.5,END/1.5,"Hayt new face | Hair rests on collar and back"; return W.group()
def sway(coll):
    n="Hayt | new face, hair sway (data only)"; e=D.objects.new(n,None); coll.objects.link(e); e.hide_render=True
    p=Path(os.environ.get("WALK") or HERE.parent/"Walk1617/work/walk_m.npz"); Q=np.load(p); fr,v=Q["fr"],Q["sway"]/1.5; print("FACE sway from",p.name,"most mm",(np.abs(v).max(0)*1500).round(1))
    for i in range(3): e.keyframe_insert("location",index=i,frame=int(fr[0]))
    cb=next(c for l in e.animation_data.action.layers for t in l.strips for c in t.channelbags)
    for i in range(3):
        f=cb.fcurves.find("location",index=i); f.keyframe_points.clear(); f.keyframe_points.add(len(fr)); f.keyframe_points.foreach_set("co",np.c_[fr,v[:,i]].astype("f").ravel()); f.keyframe_points.foreach_set("interpolation",np.full(len(fr),1,"i")); f.update()
    return e
def apply():
    assert NEW not in D.collections,"the new face is already in this file"
    rig=D.objects["Hayt 1.6.2 rig"]; home=next(c for c in D.collections if c.name=="Hayt"); vl=bpy.context.view_layer
    clothes=lambda o:any(c.name.startswith(("Hayt | new uniform","Hayt | old uniform")) for c in o.users_collection)
    old=[o for o in rig.children if not clothes(o) and ((o.type=="MESH" and (o.name.startswith(("Hayt | head","Hayt | eyes","Hayt | teeth","Hayt | scalp")) or "distant hair" in o.name)) or o.type=="CURVES")]
    hide=next((o.animation_data for o in old if o.name.startswith("Hayt | head") and o.animation_data),None)
    c0=D.collections.new(FIRST); home.children.link(c0)
    for o in old:
        for c in list(o.users_collection): c.objects.unlink(o)
        c0.objects.link(o)
    print("FACE first face, parts",[o.name for o in old])
    with D.libraries.load(str(PARTS)) as (a,b): b.collections=["NF"]
    c1=D.collections.new(NEW); home.children.link(c1); T=b.collections[0]; new=list(T.objects)
    for o in new: o.name=o.name.replace("NF ",""); c1.objects.link(o); T.objects.unlink(o)
    D.collections.remove(T); B=lambda n:np.array(rig.data.bones[n].matrix_local); tail=lambda n:B(n)@np.array(Matrix.Translation((0,rig.data.bones[n].length,0))); g=None; sw=None
    print("FACE joint of the head at m",(B("head")[:3,3]*1.5).round(3))
    for o in new:
        n=o.name.split(", ")[1]; o.parent=rig
        if o.type=="MESH":
            q=next(x for x in old if x.type=="MESH" and x.name.startswith("Hayt | "+n)); assert np.abs(np.array(q.matrix_parent_inverse@q.matrix_basis)-np.eye(4)).max()<1e-4,q.name
            print("FACE weights",n,weights(q,o)); m=o.modifiers.new("joints","ARMATURE"); m.object=rig
        else:
            o.parent_type="BONE"; o.parent_bone="head"; o.matrix_parent_inverse=Matrix(np.linalg.inv(tail("head")).tolist())
            if n in("hair","hair flyaways","hair loose locks"):
                g=g or rest_group(); sw=sw or sway(c1)
                e=D.objects.new(o.name+" | chest anchor",None); c1.objects.link(e); e.hide_render=True; e.empty_display_size=.02; e.parent=rig; e.parent_type="BONE"; e.parent_bone="spine_03"; e.matrix_parent_inverse=Matrix(np.linalg.inv(tail("spine_03")).tolist())
                m=o.modifiers.new("Rests on collar and back","NODES"); m.node_group=g
                for it in g.interface.items_tree:
                    if it.item_type=="SOCKET" and it.in_out=="INPUT" and it.name in("Chest","Sway"): getattr(m.properties.inputs,it.identifier).value=e if it.name=="Chest" else sw
        if hide: o.animation_data_create(); o.animation_data.action=hide.action; o.animation_data.action_slot=hide.action_slot
    vl.update(); face("new"); vl.update(); print("FACE new face, parts",len(new))
if __name__=="__main__":
    out=Path(sys.argv[sys.argv.index("--")+1]).resolve(); assert not out.exists(),"never overwrite"; apply()
    bpy.context.preferences.filepaths.save_version=0; bpy.context.preferences.filepaths.file_preview_type="NONE"; bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,copy=True); print("SAVED",out.name,out.stat().st_size>>20,"MB")
