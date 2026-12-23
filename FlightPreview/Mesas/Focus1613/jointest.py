# Quick test of the idea only: the ship's fixed parts as one object. Surface patterns may shift here, only the time counts.
import bpy,json,time,os
from mathutils import Matrix
D=bpy.data;s=bpy.context.scene;t=time.time();HERE=os.path.dirname(os.path.abspath(__file__));L=[D.objects[n] for n in json.load(open(HERE+'/data/ship.json'))];s.frame_set(3205)
dg=bpy.context.evaluated_depsgraph_get();L=[o for o in L if o.type in('MESH','FONT') and not o.hide_render];ref=D.objects['Ornithopter 2.3 | Canopy glass'];inv=ref.evaluated_get(dg).matrix_world.inverted();N=[]
for o in L:
    e=o.evaluated_get(dg);me=D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg);n=D.objects.new('J',me);s.collection.objects.link(n);n.matrix_world=inv@e.matrix_world;N.append(n)
for o in L:o.hide_render=True
bpy.context.view_layer.update()
with bpy.context.temp_override(active_object=N[0],object=N[0],selected_objects=N,selected_editable_objects=N):bpy.ops.object.join()
j=N[0];m=j.matrix_world.copy();j.parent=ref;j.matrix_parent_inverse=Matrix();j.matrix_basis=m;print('JOIN',len(N),'objects ->',len(j.data.polygons),'faces',len(j.material_slots),'materials',round(time.time()-t,1),'s',flush=True)
