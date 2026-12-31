# Grows Hayt's long hair once, at full strand count and in the rest pose, and stores the strands. -> work/hair_store.blend   (run on work/base.blend)
# From then on the strands only have to be moved (sway_apply.py), so nothing is grown again per frame and nothing jumps.
import bpy,time,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent;D=bpy.data;s=bpy.context.scene;t=time.time();out=HERE/'work/hair_store.blend';assert not out.exists(),'never overwrite'
o=D.objects['Hayt | hair'];rig=D.objects['Hayt 1.6.2 rig'];s.frame_set(6500);rig.data.pose_position='REST'
for q in D.objects:
    if q.type=='CURVES' and q!=o:q.hide_viewport=True
if o.animation_data:o.animation_data.action=None
o.hide_viewport=False;g=o.modifiers['Groom'].node_group;n=0
for x in g.nodes:
    for i in x.inputs:
        if i.name=='Viewport Amount' and not i.is_linked:print('amount',i.default_value);i.default_value=1.;n+=1
bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;d=e.copy();d.name='Walk 1617 | Hayt hair, grown once';p=np.empty(len(d.points)*3,'f');d.points.foreach_get('position',p);p=p.reshape(-1,3)*1.5
print('strands',len(d.curves),'points',len(d.points),'size m',p.min(0).round(3),p.max(0).round(3),'materials',[m and m.name for m in d.materials],'attributes',[(a.name,a.data_type,a.domain) for a in d.attributes])
for z in(1.7,1.6,1.5,1.45,1.4,1.3,1.2,1.1,1.0):
    m=np.abs(p[:,2]-z)<.01;q=p[m]
    if len(q):print('height',z,'points',int(m.sum()),'x',np.percentile(q[:,0],[2,50,98]).round(3),'y',np.percentile(q[:,1],[2,50,98]).round(3))
D.libraries.write(str(out),{d},compress=False);print('HAIR stored',round(time.time()-t),'s',round(out.stat().st_size/1e6),'MB')
