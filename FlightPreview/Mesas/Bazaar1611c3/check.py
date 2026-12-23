# Stallholders in the saved file: count, feet, travel and clearance to counters. Renders nothing.
import bpy,numpy as np,json
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
ob=D.objects['Bazaar | Stallholders'];rows=list(D.collections['446 | Palace souk • cross streets'].objects)
assert not any(m for o in rows for m in o.modifiers) and not [o for o in s.objects if 'treamer' in o.name] and not [g for g in D.node_groups if 'wind' in g.name.lower() and g.name.startswith('Bazaar')]
for o in s.objects:
    if o!=ob:o.hide_viewport=True
fr=list(range(1,6673,96));A=[]
for f in fr:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();A.append([np.array(k.matrix_world)[:3,3]*U for k in dg.object_instances if k.is_instance])
A=np.array(A);inv=[np.linalg.inv(np.array(o.matrix_world)) for o in rows];gap=9;step=0
for j in range(A.shape[1]):
    q=[(I[:3,:3]@(A[:,j]/U).T).T*U+I[:3,3]*U for I in inv];q=[r for r in q if abs(r[0,0])<16.6 and abs(r[0,1]-.05)<.05];assert len(q)==1
    x=((q[0][:,0]+16.5)%5.5)-2.75;y=q[0][:,1];gap=min(gap,(y+.62-.32).min(),(np.hypot(abs(x)-2.07,y-.65)-.46-.32).min(),(np.hypot(abs(x)-2.75,y)-.23-.32).min())
print('CHECK stallholders',A.shape[1],'foot height',np.ptp(A[:,:,2]).round(5),'largest travel m',np.linalg.norm(np.ptp(A[:,:,:2],0),axis=-1).max().round(2),'smallest gap m',round(float(gap),2))