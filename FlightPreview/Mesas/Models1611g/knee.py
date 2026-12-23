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
E=.004;hull=[tree(body,q) for q in ((0,0,0),(E,0,0),(-E,0,0),(0,E,0),(0,-E,0),(0,0,E),(0,0,-E))]
setp(0,.22);fix=[tree(o) for o in lin]
for o in cov:
    for d in (0,.002,.004,.006,.008,.012,.02,.03):
        if not tree(o,(0,0,-d)).overlap(hull[0]):break
    print('COVERDEPTH',o.name,'clear when lowered by',d*1000)
ct=[tree(o) for o in cov]
for late in (.22,.20,.18,.24,.26,.28,.15,.12,.30,.34,.38,.08,.04,0.):
    c=e=l=k=0;w=[]
    for i in range(0,69):
        setp(i/68,late)
        for o in legs:
            if 'port' not in o.name:continue
            T=tree(o);a=len(T.overlap(hull[0]));b=sum(bool(T.overlap(q)) for q in hull[1:]);c+=a;e+=b;l+=sum(len(T.overlap(q)) for q in fix);k+=sum(len(T.overlap(q)) for q in ct)
            if a or b:w.append((i,o.name[11:],a,b))
    print('DELAY',late,'hull',c,'within 4 mm',e,'lining',l,'covers',k,w[:7],flush=True)
    if not(c or e or l or k):break