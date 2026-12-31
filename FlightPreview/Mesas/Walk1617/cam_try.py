# several framings from one start. blender -b work/base.blend -P cam_try.py -- OUTDIR frame,frame,... NAME:back:pitch:lens ...
import bpy,sys,os,time
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));a=sys.argv[sys.argv.index('--')+1:];s=bpy.context.scene
import walk_apply,sky_clear,cam_steady;walk_apply.apply();sky_clear.apply()
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.render.use_persistent_data=True;s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=960,540,100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='PNG'
if os.environ.get('CROP'):s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=[float(x) for x in os.environ['CROP'].split(',')];s.render.resolution_percentage=200;s.cycles.samples=12
for v in a[2:]:
    n,b,p,l=v.split(':');cam_steady.apply(BACK=float(b),PITCH=float(p),LENS=float(l))
    for f in a[1].split(','):s.frame_set(int(f));s.render.filepath=str(Path(a[0])/f'{n}_{f}.png');bpy.ops.render.render(write_still=True)
print('TRY done')
