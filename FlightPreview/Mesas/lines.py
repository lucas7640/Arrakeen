from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
dg=bpy.context.evaluated_depsgraph_get()
def ray(a,b):
 p,q=[Vector(pos(*v)) for v in (a,b)];d=q-p
 hit,t,n,i,o,m=s.ray_cast(dg,p,d.normalized(),distance=d.length)
 return (o.name,tuple(round(v,3) for v in unit(t))) if hit else None
from collections import Counter
spots=[(1300+x,-6030+y) for x in range(-660,661,30) for y in range(-390,391,30) if (x/665)**2+(y/395)**2<=1]
for off in [0,90,125,150,170]:
 pt=(1300,-5382.5-off,34.05)
 print('Offset',off,'outer', [ray((x,-5880,2.05),pt) for x in (700,1900)])
 print('Grid',len(spots),Counter('clear' if not a else a[0] for x,y in spots if (a:=ray((x,y,2.05),pt)) or a==None))

