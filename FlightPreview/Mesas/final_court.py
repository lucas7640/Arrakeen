from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
dg=bpy.context.evaluated_depsgraph_get()
def ray(a,b):
 p,q=[Vector(pos(*v)) for v in (a,b)];d=q-p
 hit,t,n,i,o,m=s.ray_cast(dg,p,d.normalized(),distance=d.length)
 return (o.name,tuple(round(v,3) for v in unit(t))) if hit else None
from collections import Counter
spots=[(1300+x,-6030+y) for x in range(-660,661,30) for y in range(-390,391,30) if (x/665)**2+(y/395)**2<=1]

import bmesh
def survey():
 p=(1300,-5382.5,34.05);bpy.context.view_layer.update()
 print('outer', [ray((x,-5880,2.05),p) for x in (700,1900)])
 hits=Counter()
 for x,y in spots:
  a=ray((x,y,2.05),p);hits[a[0] if a else 'clear']+=1
 print('Grid',len(spots),hits)
court=D.collections['45 | Pilgrim court and Great Square']
def groups(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 seen=set()
 for v in bm.verts:
  if v in seen:continue
  q=[v];seen.add(v)
  for w in q:
   for e in w.link_edges:
    a=e.other_vert(w)
    if a not in seen:seen.add(a);q.append(a)
  xyz=np.array([unit(w.co) for w in q]);x,y,z=xyz.mean(0)
  yield q,x-1300,y+6030,z
 bm.to_mesh(o.data);o.data.update();bm.free()

def reflow(ornaments):
 changed=Counter()
 for o in court.objects:
  if o.type!='MESH':continue
  for q,x,y,z in groups(o):
   sign=copysign(1,x)
   if ornaments:
    if abs(abs(x)-412)<.01 and abs(y)<.01:
     for v in q:
      xx,yy,zz=unit(v.co)
      v.co=pos(1300+sign*710+(xx-1300-x)*.72,-6030+(yy+6030)*.72,zz)
     changed[o.name]+=1
    continue
   if abs(x)<180 or len(q)>100:continue
   for k in [0,1,1.5,2,3]:
    rx,ry=749+k*16,471+k*14
    if abs(hypot(x/rx,y/ry)-1)>.00001:continue
    a=atan2(y/ry,abs(x)/rx)
    if a<0:break
    da=-(4.96/60)*a/1.24
    for v in q:
     xx,yy,zz=unit(v.co);u=xx-1300-x;w=yy-6030*(-1)-y
     v.co=pos(1300+sign*rx*cos(a+da)+u*cos(da)-sign*w*sin(da),-6030+ry*sin(a+da)+sign*u*sin(da)+w*cos(da),zz)
    changed[o.name]+=1
    break
 print(changed)
assert Path(D.filepath).name=='Arrakis_Tower_Walkout.blend'
dest=out/'Arrakis_Pilgrim_Court.blend'
assert not dest.exists()
reflow(False);survey()
reflow(True);survey()
for o in D.collections['46 | Evening pilgrims and arrivals'].objects:
 if o.type!='MESH':continue
 p=np.array([unit(v.co) for v in o.data.vertices]);d=np.hypot(abs(p[:,0]-1300)-710,p[:,1]+6030).min();print(o.name,d);assert d>32

D.texts['START HERE.txt'].write('\nCOURT REVIEW\n45 retains both curved colonnades with all column bays. The temple-side ends open wider. The two smaller court monuments now sit by the sides. Timeline, tower, stairs and speaking position are unchanged from the walk-out version.\n')
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=True,compress=True)
