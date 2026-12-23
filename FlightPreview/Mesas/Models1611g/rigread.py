import bpy,sys,numpy as np
s=bpy.context.scene;print('RIG',bpy.data.filepath[-20:],'frame',s.frame_current,'range',s.frame_start,s.frame_end,'objs',[(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else 0,[m.type for m in o.modifiers]) for o in s.objects])
s.frame_set(40);r=bpy.data.objects['rig']
for b in r.pose.bones:
    if not any(k in b.name for k in('index','middle','ring','pinky')) or b.name.startswith('index'):print('BONE',b.name,'par',b.parent.name if b.parent else '-','head/1.5',[round(v/1.5,3) for v in b.head],'tail/1.5',[round(v/1.5,3) for v in b.tail])
b=bpy.data.objects['body'];e=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();c=np.array([v.co[:] for v in e.vertices]);print('BODY lo',c.min(0)/1.5,'hi',c.max(0)/1.5,'groups',len(b.vertex_groups),[g.name for g in b.vertex_groups][:90])