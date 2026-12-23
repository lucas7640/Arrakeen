# Leg and cover contact with the hull, worked out in the ship's own space so distance from the world origin adds no rounding. Saves nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
gc=D.collections['Landing gear 2.5'];body=D.objects['Ornithopter 2.5 | Body'];ck=D.objects['Cockpit 2.4 | frame']
for o in s.objects:
    if o.type!='EMPTY':o.hide_viewport=True
def L(o):
    M=Matrix()
    while o is not None and o is not ck:M=(o.matrix_parent_inverse@o.matrix_basis)@M;o=o.parent
    return np.array(M)
def pts(o):a=coords(o.data);M=L(o);return a@M[:3,:3].T+M[:3,3]
polys={o:[tuple(p.vertices) for p in o.data.polygons] for o in list(gc.objects)+[body] if o.type=='MESH'}
B=pts(body);bt=BVHTree.FromPolygons(B.tolist(),polys[body])
MV=[o for o in gc.objects if o.type=='MESH' and any(k in o.name for k in(' arm ',' shin ',' foot ','Cover'))]
res={}
for f in range(5564,5677):
    s.frame_set(f)
    for o in MV:
        P=pts(o);t=BVHTree.FromPolygons(P.tolist(),polys[o]);h=t.overlap(bt)
        if h:
            vs=sorted({v for a,_ in h for v in polys[o][a]});d=0
            for v in vs:
                q=bt.find_nearest(Vector(P[v]))
                if q[0] is not None:d=max(d,q[3])
            res.setdefault(o.name[11:],[]).append((f,len(h),round(d*1500 if False else d*1000,1)))
for k,v in res.items():print('GRAZE',k,'frames',v[0][0],'to',v[-1][0],'count',len(v),'max triangles',max(q[1] for q in v),'largest vertex distance to hull mm',max(q[2] for q in v))
print('GRAZE done, parts touching',len(res))