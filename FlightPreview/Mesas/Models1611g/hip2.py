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
H=[o for o in gc.objects if 'flight' in o.keys()];bez=lambda t:t*t*(3-2*t)
for o in H:
    if o.animation_data:o.animation_data_clear()
legs=[o for o in MV if 'Cover' not in o.name];cov=[o for o in MV if 'Cover' in o.name];lin=[o for o in gc.objects if o.type=='MESH' and 'Bay lining' in o.name]
def setp(t,late):
    for o in H:
        q=lambda k:Quaternion(o[k])
        if 'Cover' in o.name:o.rotation_quaternion=q('moving')
        else:o.rotation_quaternion=q('flight').slerp(q('parked'),max(0,(bez(t)-(0 if ' hip ' in o.name else late))/(1-(0 if ' hip ' in o.name else late))))
def tree(o,sh=(0,0,0)):return BVHTree.FromPolygons((pts(o)+np.array(sh)).tolist(),polys[o])
E=.003;hull=[tree(body,q) for q in ((0,0,0),(E,0,0),(-E,0,0),(0,E,0),(0,-E,0),(0,0,E),(0,0,-E))]
for SIDE in ('port','starboard'):
    P=[o for o in legs if 'fore' in o.name and SIDE in o.name and ' foot ' not in o.name];hip=next(o for o in H if o.name=='Gear 2.5 | fore hip hinge '+SIDE)
    setp(.5,.22);fix=[tree(o) for o in lin+cov]
    setp(14/68,.22)
    for o in P:
        T=tree(o);v=pts(o);h=T.overlap(hull[0])
        if h:
            c=np.array([np.mean([B[k] for k in polys[body][j]],0) for _,j in h]);print('WHERE',o.name[11:],'hull faces centre',c.mean(0).round(3).tolist(),'spread',np.ptp(c,axis=0).round(3).tolist(),'islands',len({j for _,j in h}))
    qf,qp=Quaternion(hip['flight']),Quaternion(hip['parked']);bump=lambda i:max(0,math.cos(max(-1,min(1,(i-14)/13))*math.pi/2))**2
    best=[];print('HQ',SIDE,[round(v,3) for v in qf])
    import itertools
    def test(ax,deg,rng,full=False):
        c=e=0
        for i in rng:
            setp(i/68,.22);hip.rotation_quaternion=Quaternion(ax,math.radians(deg)*bump(i))@hip.rotation_quaternion
            for o in P:
                T=tree(o);c+=len(T.overlap(hull[0]))+sum(len(T.overlap(q)) for q in fix);e+=sum(bool(T.overlap(q)) for q in hull[1:])
        return c,e
    for deg in (1.5,3,5,8):
        for ax in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            r=test(ax,deg,(12,13,14,15,16))
            if r==(0,0):r=test(ax,deg,range(0,34))
            else:r=(r[0]+1000,r[1])
            best.append((r,deg,ax));print('BUMP',ax,deg,r,flush=True)
        if sum(q[0]==(0,0) for q in best)>1:break
    print('BEST',sorted(best)[:3])