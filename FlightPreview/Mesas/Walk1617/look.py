# Quick grey look. -- TAG view frames...   views: film (the real camera), side, sideL, front, feet, q   env APPLY=1 puts the new walk in first
import bpy,sys,time,os
from mathutils import Vector,Matrix
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here));D=bpy.data;s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];tag,view=a[0],a[1];fr=[int(x) for x in a[2:]];t0=time.time()
if len(fr)==3 and fr[2]<20:fr=list(range(fr[0],fr[1]+1,fr[2]))
if os.environ.get('APPLY'):
    import walk_apply;walk_apply.apply()
root=D.objects['167 | Hayt'];deck=D.objects['Palace landing decks | frame'];HV={'hlf':('Hayt 1.6.2 rig','hand_l',(.15,-.75,.05)),'hlo':('Hayt 1.6.2 rig','hand_l',(.75,-.1,.05)),'hrf':('Hayt 1.6.2 rig','hand_r',(-.15,-.75,.05)),'hro':('Hayt 1.6.2 rig','hand_r',(-.75,-.1,.05)),'hemF':('Hayt 1.6.2 rig','calf_l',(-.05,-1.5,.35)),'hemQ':('Hayt 1.6.2 rig','calf_l',(.8,-1.2,.3)),'hemR':('Hayt 1.6.2 rig','calf_r',(-1.5,-.25,.25)),'hemL':('Hayt 1.6.2 rig','calf_l',(1.5,-.25,.25)),'hemB':('Hayt 1.6.2 rig','calf_l',(-.25,2.1,.55)),'hemS':('Hayt 1.6.2 rig','calf_l',(-2.1,.3,.5)),'hemV':('Hayt 1.6.2 rig','calf_l',(-.35,-2.1,.75)),'gripA':('Hayt 1.6.2 rig','hand_r',(-.55,-.35,.25)),'gripB':('Hayt 1.6.2 rig','hand_r',(.45,-.1,.40)),'gripU':('Hayt 1.6.2 rig','hand_r',(-.1,-.25,-.65)),'gripT':('Hayt 1.6.2 rig','hand_r',(-.05,-.05,.8))};r=s.render;r.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.color_type='OBJECT';sh.show_cavity=True;sh.show_shadows=False;s.display.render_aa='FXAA';r.use_motion_blur=False
for o in D.objects:
    if o.type!='MESH':continue
    n=o.name;c=(.30,.27,.25)
    if n.startswith('Hayt') or 'distant hair' in n:c=(.93,.93,.92)
    if any(k in n for k in('trousers','cuff','sash','yoke','board','collar','strap','band')) and n.startswith('Hayt'):c=(.62,.42,.22)
    if n.startswith('Hayt | h') and ('hands' in n or 'head' in n):c=(.85,.60,.48)
    if 'distant hair' in n:c=(.12,.09,.08)
    if n.startswith('Paul'):c=(.45,.52,.60) if 'coat' in n or 'hem' in n else (.80,.62,.50)
    if 'sole' in n:c=(.2,.12,.08)
    if n.startswith('Field | Side tail'):c=(.10,.38,.20)
    if n.startswith(('09d','Hayt | boot','09g','09e','Field | Flush','Hayt | sash')) and os.environ.get('WEAR')=='new':c=(.45,.27,.14)
    if n.startswith(('Hybrid','09c','09h','Hayt | trousers')) and os.environ.get('WEAR')=='new':c=(.80,.76,.68)
    o.color=(*c,1)
r.resolution_x,r.resolution_y={'film':(640,360),'feet':(560,360)}.get(view,(420,560));r.resolution_percentage=int(os.environ.get('PCT','100'));r.image_settings.file_format='PNG'
if view!='film':
    c=D.cameras.new('look');cam=D.objects.new('look',c);s.collection.objects.link(cam);c.lens=60;c.clip_start=.05;c.clip_end=60
for f in fr:
    s.frame_set(f)
    if view!='film':
        k=deck.matrix_world.to_3x3().normalized();p=root.matrix_world.translation;off={'side':(0,-5.6,.95),'front':(-5.6,0,1.1),'feet':(0,-3.6,.35),'q':(-4.2,-3.2,1.3),'sideL':(0,5.6,.95),'back':(4.5,2.5,1.2),'rear':(5.6,.6,1.1)}.get(view,(0,-5,1));aim=p+Vector((0,0,(.93 if view!='feet' else .3)/1.5));e=p+k@(Vector(off)/1.5);cam.matrix_world=Matrix.LocRotScale(e,(aim-e).to_track_quat('-Z','Y'),None);s.camera=cam
        if view in HV:
            rg,bn,of=HV[view];b=D.objects[rg];p=b.matrix_world@b.pose.bones[bn].tail if 'hem' not in view else root.matrix_world@Vector((0,-.05,.62/1.5));R3=root.matrix_world.to_3x3().normalized();e=p+R3@(Vector(of)/1.5);cam.matrix_world=Matrix.LocRotScale(e,(p-e).to_track_quat('-Z','Y'),None);c.lens=70 if 'hem' not in view else 60
    r.filepath=str(here/'test'/f'{tag}_{view}_{f}.png');bpy.ops.render.render(write_still=True)
print('LOOK',view,len(fr),round(time.time()-t0,1))
