# measures the plain colour (no light) of every green part: flatgreen.py -- sample
import bpy,sys,numpy as np;sys.path.insert(0,'.');import onegreen,studio
from mathutils import Vector
D=bpy.data;s=bpy.context.scene;c=sys.argv[-1]
if c=='asis':c=onegreen.PICK                     # the file as it was saved
else:onegreen.apply(c)
T=np.array(onegreen.SAMPLES[c][1]);studio.setup(4);s.frame_set(6480);col=D.collections['Hayt | new uniform'];M=D.objects['167 | Hayt'].matrix_world
s.view_settings.view_transform='Raw' if 'Raw' in [i.name for i in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
def flat(m,on):
    m=m.copy();t=m.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');e=t.nodes.new('ShaderNodeEmission');i=b.inputs['Base Color']
    if not on:e.inputs[0].default_value=(0,0,0,1)
    elif i.is_linked:t.links.new(i.links[0].from_socket,e.inputs[0])
    else:e.inputs[0].default_value=i.default_value
    t.links.new(e.outputs[0],next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL' and q.is_active_output).inputs[0]);return m
black=D.materials.new('black');black.use_nodes=True;black=flat(black,False);w=D.worlds.new('none');w.use_nodes=True;next(q for q in w.node_tree.nodes if q.type=='BACKGROUND').inputs[1].default_value=0.;s.world=w
for o in s.objects:
    if o.type=='LIGHT':o.hide_render=True
groups={'skirt':('Field | Side tail',),'shoulders':('Hayt | green shoulder',),'fold':('Hayt | folded front, green edge',),'collar edge':('Hayt | original collar',),'threads':('Hayt | folded front, green stitches','Hayt | original collar, stitches')}
for o in s.objects:
    if o.type=='MESH' and not o.hide_render:
        for i in range(len(o.material_slots)):o.material_slots[i].link='OBJECT';o.material_slots[i].material=o.data.materials[i] or black
base={o:[x.material for x in o.material_slots] for o in s.objects if o.type=='MESH' and not o.hide_render};fl={}
cd=D.cameras.new('f');cam=D.objects.new('f',cd);s.collection.objects.link(cam);s.camera=cam;cd.lens=80;s.render.resolution_x,s.render.resolution_y=2100,3000;s.render.resolution_percentage=100;p=M@(Vector((-1.6,-4.2,1.6))/1.5);at=M@(Vector((0,0,1.2))/1.5);cam.matrix_world=(at-p).to_track_quat('-Z','Y').to_matrix().to_4x4();cam.location=p;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32';s.cycles.use_denoising=False;s.cycles.samples=6
for g,names in groups.items():
    for o,ms in base.items():
        on=o.name.startswith(names) and not(g=='collar edge' and ('inner' in o.name or 'stitches' in o.name or 'button' in o.name))
        for i,m in enumerate(ms):
            if on and m.name not in fl:fl[m.name]=flat(m,True)
            o.material_slots[i].material=fl[m.name] if on else black
    f=bpy.path.abspath('//flat_%s.exr'%g.replace(' ','_'));s.render.filepath=f;bpy.ops.render.render(write_still=True);im=D.images.load(f,check_existing=False);im.colorspace_settings.name='Non-Color';a=np.empty(len(im.pixels),'f');im.pixels.foreach_get(a);a=a.reshape(im.size[1],im.size[0],4)[:,:,:3];k=(a.sum(2)>.0008)&(a[:,:,1]>1.15*a[:,:,0])&(a[:,:,1]<.09);e=k.copy()
    for _ in range(1 if g=='threads' else 3):e[1:-1,1:-1]=e[1:-1,1:-1]&e[:-2,1:-1]&e[2:,1:-1]&e[1:-1,:-2]&e[1:-1,2:]
    k=e;q=a[k]
    print('FLAT',g,'pixels',int(k.sum()),'mean',q.mean(0).round(4).tolist() if len(q) else None,'against the sample',(q.mean(0)/T).round(3).tolist() if len(q) else None)
