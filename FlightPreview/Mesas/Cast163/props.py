import bpy, sys, numpy as np
f,OUT=sys.argv[sys.argv.index("--")+1:][:2]; bpy.ops.wm.open_mainfile(filepath=f); Z={}; U=1.5
SKIP=("boot","belt","glove","hand ","shoe","knee guard","forearm guard","elbow pad","shoulder pad","chest pad","back pad","belly pad","rib pad","lower back","desert suit","suit tubes","collar","long cloak","long robe","under robe","under suit","cowl","coif","neck cowl","hooded mantle","headcloth","smock","trousers","skull cap","face cloth","crossbinding","head","eye","cloak","shin guard","hoop cloak","under","thigh","shawl","neck scarf","chest bands","shoulder bands","split skirt","tall hood","sun hood","felt","hood ","split collar","cheek cloth","tube")
for r in [o for o in bpy.data.objects if o.parent is None and o.children]:
    if r.name.startswith(("Salt","Dusk")): continue
    ch=[c for c in r.children_recursive if c.type=="MESH"]; eyes=[c for c in ch if c.name.split(" | ")[-1].startswith("eye")]; g=lambda c:(lambda a:(c.data.vertices.foreach_get("co",a),a.reshape(-1,3))[1]*U)(np.empty(len(c.data.vertices)*3,"f")); e=np.mean([(g(c).max(0)+g(c).min(0))/2 for c in eyes],0) if eyes else np.zeros(3); print("FIG",r.name,"eyes",e.round(3)); Z[r.name+"|eyes"]=e
    for c in ch:
        n=c.name.split(" | ")[-1]
        if n.startswith(SKIP) and not n.startswith(("staff head","walking staff")): continue
        v=g(c); print("   ",n,len(v),"min",v.min(0).round(3).tolist(),"max",v.max(0).round(3).tolist(),[x.name for x in c.data.materials if x][:3]); k=f"{r.name}|{n}"; Z[k+"|v"]=v; F=[tuple(p.vertices) for p in c.data.polygons]; Z[k+"|f"]=np.array([q for q in F if len(q)==4],"i").reshape(-1,4); Z[k+"|t"]=np.array([(q[0],q[i],q[i+1]) for q in F if len(q)!=4 for i in range(1,len(q)-1)],"i").reshape(-1,3); Z[k+"|m"]=np.array([p.material_index for p in c.data.polygons if len(p.vertices)==4],"i"); Z[k+"|names"]=np.array([x.name if x else "" for x in c.data.materials])
np.savez(OUT,**Z)
