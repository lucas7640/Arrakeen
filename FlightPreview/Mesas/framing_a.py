from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from bpy_extras.object_utils import world_to_camera_view
root=D.objects['Meridian | Landing controls']
dg=bpy.context.evaluated_depsgraph_get()
ship=D.collections['95 | Meridian - animated transport']
t=int(root.animation_data.action.layers[0].strips[0].channelbag(root.animation_data.action_slot).fcurves[0].keyframe_points[-2].co.x)
q=np.array([(*(o.matrix_local@v.co),1) for o in ship.all_objects if o.type=='MESH' for v in o.data.vertices]).T
fr=[]
for f in range(t-144,t+24):
 s.frame_set(f);cam=s.camera
 proj=np.array(cam.calc_matrix_camera(dg,x=1152,y=648)@cam.matrix_world.inverted()@root.matrix_world)@q
 uv=.5+.5*proj[:2]/proj[3]
 a=uv.min(1);b=uv.max(1)
 vis=[]
 for x in [-76,76]:
  for y in [-147,147]:
   pt=root.matrix_world@Vector((x/U,y/U,3/U))
   origin=cam.matrix_world.translation;v=pt-origin
   h,point,n,i,o,m=s.ray_cast(dg,origin,v.normalized(),distance=v.length)
   vis.append(h and o.name in D.collections['98 | Landing feet'].objects)
 fr.append(sum(vis))
 if (f-t)%24==0:print(f,'width',round(100*(b[0]-a[0]),2),'%','visible feet',sum(vis))
print('Min visible feet over clip',min(fr))

