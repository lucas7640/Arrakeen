# grey-and-colour check pictures in the rest pose, before and after. -- KIND OUTPREFIX   (new: work/uni_clothes.blend, old: work/light.blend)
import bpy,sys
from pathlib import Path
from mathutils import Vector,Matrix
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import shoulders as S
D=bpy.data;kind,out=sys.argv[sys.argv.index('--')+1:][:2];s=bpy.context.scene
if kind=='new':
    with D.libraries.load(str(H/'work/uni_clothes.blend')) as (a,b):b.objects=a.objects
    for o in b.objects:s.collection.objects.link(o)
rig=D.objects['Hayt 1.6.2 rig'];L=[o for o in D.objects if o.type=='MESH' and any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers) and 'distant' not in o.name and 'scarf' not in o.name and 'Drape' not in o.name]
for o in L:o.hide_render=False
bpy.context.view_layer.update();T=bpy.data.scenes.new('look');
for o in L+[rig]:T.collection.objects.link(o)
if kind=='old':
    for o in D.objects:
        if 'distant hair' in o.name:T.collection.objects.link(o);o.hide_render=False
T.frame_set(s.frame_current);rig.data.pose_position='REST';W=rig.matrix_world.copy();c=D.cameras.new('c');cam=D.objects.new('c',c);T.collection.objects.link(cam);T.camera=cam;c.type='ORTHO';c.clip_end=100;k=W.to_scale()[0]/1.5
bpy.context.window.scene=T;r=T.render;r.engine='BLENDER_WORKBENCH';sh=T.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.show_shadows=True;T.display.render_aa='8';r.resolution_x,r.resolution_y=460,560;r.image_settings.file_format='PNG'
def shots(tag):
    for n,e in(('front',(0,-4,.1)),('back',(0,4,.1)),('q',(-2.4,-3.1,.5))):
        at=Vector((0,0,1.36));p=at+Vector(e);R=(at-p).to_track_quat('-Z','Y');cam.matrix_world=Matrix.Translation(W@(p/1.5))@(W.to_quaternion()@R).to_matrix().to_4x4();c.ortho_scale=1.18*k;r.filepath=f'{out}_{kind}_{tag}_{n}.png';bpy.ops.render.render(write_still=True)
shots('a');rig.data.pose_position='POSE';S.apply(rig,L,kind);rig.data.pose_position='REST';bpy.context.view_layer.update();shots('b');print('PIC done')
