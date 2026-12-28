# Read-only plan view of the ground behind the palace, in the palace's own frame (metres, "Palace landing decks | frame"). Saves nothing to the city.
# blender -b --factory-startup CITY.blend --python-exit-code 1 --python survey_ground.py -- OUTDIR
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector,Matrix
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;s.frame_set(5388);dg=bpy.context.evaluated_depsgraph_get()
F=bpy.data.objects['Palace landing decks | frame'];W=bpy.data.objects['1.6.12 | World slide']
M=F.matrix_world.copy();I=M.inverted()
print('FRAME parent',F.parent.name if F.parent else None,'world',[[round(v,4) for v in r] for r in M]);print('SLIDE',[[round(v,4) for v in r] for r in W.matrix_world])
cams={}
for f in range(5100,5700,24):
    s.frame_set(f);A=F.matrix_world.inverted();c=s.camera.matrix_world;cams[f]=dict(loc=[round(x,1) for x in A@c.translation],look=[round(x,3) for x in (A.to_3x3()@-c.col[2].xyz).normalized()])
s.frame_set(5388);M=F.matrix_world.copy();I=M.inverted()
L=[]
for i in dg.object_instances:
    o=i.object
    if o.type!='MESH' or not len(o.data.vertices):continue
    if o.original.hide_render:continue
    T=I@i.matrix_world;P=[T@Vector(c) for c in o.bound_box]
    a=[min(p[k] for p in P) for k in range(3)];b=[max(p[k] for p in P) for k in range(3)]
    if b[0]<-900 or a[0]>900 or b[1]<-900 or a[1]>900:continue
    L.append(dict(n=o.name,inst=i.parent.name if i.is_instance and i.parent else None,a=[round(x,1) for x in a],b=[round(x,1) for x in b],v=len(o.data.vertices),m=[x.name for x in o.data.materials if x][:4]))
json.dump(dict(cams=cams,obj=L),open(out/'ground.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
print('SURVEY',len(L),'things within 900 m')
# plan picture with depth
cd=bpy.data.cameras.new('plan');cd.type='ORTHO';cd.ortho_scale=1200/1.5;cd.clip_end=5000;co=bpy.data.objects.new('plan',cd);s.collection.objects.link(co)
co.matrix_world=M.to_quaternion().to_matrix().to_4x4();co.location=M@Vector((0,0,1500));s.camera=co
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.use_compositing=False;s.render.use_sequencer=False
s.render.resolution_x=s.render.resolution_y=1600;s.render.resolution_percentage=100
vl=bpy.context.view_layer;vl.use_pass_z=True
for m in bpy.data.materials:
    if m.node_tree:
        o=next((k for k in m.node_tree.nodes if k.type=='OUTPUT_MATERIAL' and k.is_active_output),None)
        if o:
            for l in list(o.inputs['Volume'].links):m.node_tree.links.remove(l)
s.world.node_tree.nodes  # evening sky stays
s.view_settings.exposure+=1.5
i=s.render.image_settings;i.media_type='MULTI_LAYER_IMAGE';i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='32'
s.render.filepath=str(out/'plan.exr');bpy.ops.render.render(write_still=True)
im=bpy.data.images['Render Result'];i.media_type='IMAGE';i.file_format='JPEG';i.quality=88;im.save_render(str(out/'overnight_plan.jpg'))
print('SURVEY done')
