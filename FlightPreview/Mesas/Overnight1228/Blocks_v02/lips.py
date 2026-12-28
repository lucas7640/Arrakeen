# open edges of the blown sand must end inside a solid or under the surface they lie on; prints those that stand free. blender -b --factory-startup FILE.blend --python lips.py
import bpy,numpy as np,collections
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bad=[];tot=0
for o in bpy.data.objects:
    if not o.name.startswith('Block roof | '):continue
    m=o.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)*1.5;S=[i for i,k in enumerate(m.materials) if 'Dune sand' in k.name];sa=[tuple(p.vertices) for p in m.polygons if p.material_index in S];ot=[tuple(p.vertices) for p in m.polygons if p.material_index not in S];E=collections.Counter()
    for f in sa:
        for a,b in zip(f,f[1:]+f[:1]):E[(min(a,b),max(a,b))]+=1
    T=BVHTree.FromPolygons(v.tolist(),ot);z0=v[:,2].min()+.3
    for (a,b),c in E.items():
        if c>1:continue
        p=(v[a]+v[b])/2;tot+=1
        if p[2]<z0+.02:continue
        h=T.ray_cast(Vector(p),Vector((0,0,1)))
        if h[0] is not None:continue          # under or inside something
        d=T.ray_cast(Vector(p),Vector((0,0,-1)));g=p[2]-(d[0].z if d[0] is not None else z0)
        if g>.06 and not 2.45<p[2]<2.8:bad.append((round(float(g),2),o.name.split('|')[1].strip(),[round(float(x),1) for x in p]))
seam=collections.Counter((q[1],*[round(x,1) for x in q[2]]) for q in bad);n_=len(bad);bad=[q for q in bad if seam[(q[1],*[round(x,1) for x in q[2]])]!=2];print('LIP seams where one sheet closes on itself (two edges in the same place)',n_-len(bad),'; edges down in the joints between plates are not counted');k=collections.Counter((round(q[2][2]*2)/2,round(q[0]*2)/2) for q in bad);print('LIP height over the lid, free height: count',sorted(k.items(),key=lambda q:-q[1])[:10]);bad.sort(reverse=True);print('LIP open sand edges',tot,'standing free',len(bad),'worst',bad[:6])
