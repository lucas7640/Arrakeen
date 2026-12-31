# Small pictures of other shots with the clear sky, from the fast render copy. Saves nothing to the .blend. -- OUTDIR WIDTH SAMPLES frames...
import bpy,sys,time
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);W,N=int(a[1]),int(a[2]);s=bpy.context.scene;t0=time.time()
import sky_clear,os;sky_clear.apply()
if os.environ.get('WALK'):
    import walk_apply;walk_apply.apply()
    if os.environ.get('CALM','1')=='1':import cam_steady;cam_steady.apply()
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=N;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True;s.render.use_persistent_data=bool(os.environ.get('WALK'))
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=W,round(W*9/16),100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='PNG';i.color_mode='RGB';i.color_depth='8';out.mkdir(parents=True,exist_ok=True);print('FLY ready',round(time.time()-t0,1),flush=True)
F=[]
for x in a[3:]:
    if '-' in x:p,q=x.split('-');F+=list(range(int(p),int(q)+1))
    else:F.append(int(x))
for f in F:
    p=out/f'f_{f}.png'
    if p.exists():continue
    t=time.time();s.frame_set(f);s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('FLY',f,round(time.time()-t,1),'s',flush=True)
print('FLY done',flush=True)
