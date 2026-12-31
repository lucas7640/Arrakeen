# Small working file from the newest city: Hayt, Paul (body and arm), camera, near lights, the landing decks and Hayt's ship ramp.
import bpy,sys,json,numpy as np
D=bpy.data;s=bpy.context.scene;out=sys.argv[sys.argv.index('--')+1]
print('CAM',s.camera.name,s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y,s.render.engine)
for m in sorted(s.timeline_markers,key=lambda m:m.frame):
    if m.frame>5600:print('MARK',m.frame,m.name)
root=D.objects['167 | Hayt'];rig=D.objects['Hayt 1.6.2 rig'];deck=D.objects.get('Palace landing decks | frame')
print('DECK',deck and deck.name,[c.name for c in D.collections if 'deck' in c.name.lower()][:20])
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
T=[]
for f in list(range(5761,6673,12))+[6672]:
    s.frame_set(f);c=s.camera;M=root.matrix_world;k=deck.matrix_world.inverted() if deck else None
    h=M@Vector((0,0,1.15));p=w2c(s,c,h);q=w2c(s,c,M.translation)
    pos=(k@M.translation) if k else M.translation;cp=(k@c.matrix_world.translation)
    e=M.to_euler()
    print('F',f,'hayt deck m',[round(x,2) for x in pos],'yaw',round(np.degrees(e.z),1),'cam',[round(x,2) for x in cp],'head in view',[round(x,2) for x in p],'feet',[round(x,2) for x in q],'lens',round(c.data.lens,1),flush=True)
keep=set()
def up(o):
    while o and o not in keep:
        keep.add(o);[up(c.target) for c in o.constraints if getattr(c,'target',None)];o=o.parent
for c in D.collections:
    if c.name in('1.6.11g | Hayt','1.6.11g | Paul, arm in the clasp') or 'landing deck' in c.name.lower() or c.name.startswith('1.6.11g | '):print('COLL',c.name,len(c.all_objects),c.hide_render)
for c in ('1.6.11g | Hayt','1.6.11g | Paul, arm in the clasp'):
    for o in D.collections[c].all_objects:up(o)
for o in D.objects:
    if o.name.startswith(('Palace landing decks',)) or (o.parent and o.parent.name.startswith('Palace landing decks')):up(o)
up(s.camera);s.frame_set(6640);cam=s.camera.matrix_world.translation
for o in s.objects:
    if o.type=='LIGHT' and not o.hide_render and (o.data.type=='SUN' or (o.matrix_world.translation-cam).length<25):up(o);print('LIGHT',o.name,o.data.type,round(o.data.energy,1),round((o.matrix_world.translation-cam).length,1))
near=[(round((o.matrix_world.translation-cam).length,1),o.name,o.type,o.users_collection[0].name if o.users_collection else '-') for o in s.objects if o.type in('MESH','CURVES') and not o.hide_render and (o.matrix_world.translation-cam).length<14]
for n in sorted(near)[:140]:print('NEAR',n)
D.batch_remove([o for o in D.objects if o not in keep])
for _ in range(4):D.orphans_purge(do_recursive=True)
for o in D.objects:print('KEPT',o.type,o.name,'|',o.parent.name if o.parent else '-',o.hide_render,len(o.data.vertices) if o.type=='MESH' else '')
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True);print('DONE')
