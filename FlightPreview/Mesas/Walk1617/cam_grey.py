# grey film pictures for several calm cameras. blender -b work/light.blend -P cam_grey.py -- OUTDIR frame,frame NAME:back:pitch:lens ...
import bpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));a=sys.argv[sys.argv.index('--')+1:];D=bpy.data;s=bpy.context.scene
import walk_apply,cam_steady;walk_apply.apply(only_walk=True);walk_apply.apply_arms();r=s.render;r.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.color_type='OBJECT';sh.show_cavity=True;s.display.render_aa='8';r.use_motion_blur=False;r.resolution_x,r.resolution_y,r.resolution_percentage=640,360,100;r.image_settings.file_format='PNG'
for v in a[2:]:
    n,b,p,l=v.split(':');cam_steady.apply(BACK=float(b),PITCH=float(p),LENS=float(l));D.objects['Paul | coat'].color=(.8,.6,.35,1)
    for f in a[1].split(','):s.frame_set(int(f));r.filepath=str(Path(a[0])/f'{n}_{f}.png');bpy.ops.render.render(write_still=True)
    e=s.camera.matrix_world.translation*1.5;rig=D.objects['Paul 1.6.2 rig'];j=lambda q:(rig.matrix_world@rig.pose.bones[q].head)*1.5;g=(.985,.174);fwd=lambda q:round((j(q).x-e.x)*g[0]+(j(q).y-e.y)*g[1],3);print('GREY',n,'joints ahead of the eye m',{q:(fwd(q),round(j(q).z-e.z,3)) for q in('head','upperarm_r','lowerarm_r','hand_r')})
print('GREY done')
