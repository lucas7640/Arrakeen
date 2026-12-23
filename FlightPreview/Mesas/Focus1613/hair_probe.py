# Is a groom the same shape at different moments, seen from its own head? If yes it can be stored once instead of regrown for every frame. Saves nothing.
# blender -b --factory-startup FILE -P hair_probe.py -- "object name" frame frame frame
import bpy,sys,time,numpy as np
a=sys.argv[sys.argv.index('--')+1:];s=bpy.context.scene;o=bpy.data.objects[a[0]]
for q in bpy.data.objects:
    if q.type=='CURVES' and q is not o:q.hide_viewport=True
o.hide_viewport=False
if o.animation_data:o.animation_data.action=None
o.hide_viewport=False;o.hide_render=False
for m in o.modifiers:
    if m.name=='Free ends':m.show_viewport=False
    print('HAIR mod',m.name,m.type,m.show_viewport,m.show_render,[(n.name,n.bl_idname) for n in m.node_group.nodes if n.bl_idname in('GeometryNodeInputSceneTime','GeometryNodeObjectInfo','GeometryNodeIsViewport')],flush=True)
g=next(m for m in o.modifiers if m.name=='Groom').node_group
for n in g.nodes:
    for i in n.inputs:
        if i.name=='Viewport Amount':print('HAIR amount was',i.default_value);i.default_value=1.
P=[]
for f in map(int,a[1:]):
    t=time.perf_counter();s.frame_set(f);e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());d=e.data;p=np.empty(len(d.points)*3,'f');d.points.foreach_get('position',p);P.append(p.reshape(-1,3));print('HAIR',f,'strands',len(d.curves),'points',len(d.points),'seconds',round(time.perf_counter()-t,1),[(x.name,x.domain,x.data_type) for x in d.attributes][:12],flush=True)
    if len(P)>1 and len(P[-1])==len(P[0]):x=np.linalg.norm(P[-1]-P[0],axis=1)*1500;print('HAIR moved against first frame, mm: median %.4f 99th %.4f max %.3f'%(np.median(x),np.percentile(x,99),x.max()),flush=True)
