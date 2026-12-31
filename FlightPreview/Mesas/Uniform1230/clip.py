# Real pictures with materials and light, small and quick. Changes go in on the fly, nothing is saved to the .blend.
# blender -b --factory-startup work/base.blend --python-exit-code 1 -P clip.py -- OUTDIR WIDTH SAMPLES frame frame ... | first-last[/every]
import bpy,sys,time,os
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));D=bpy.data;s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);W,N=int(a[1]),int(a[2]);t0=time.time();F=[]
for x in a[3:]:
    if '-' in x:r,_,e=x.partition('/');p,q=r.split('-');F+=list(range(int(p),int(q)+1,int(e or 1)))
    else:F.append(int(x))
if not os.environ.get('OLD'):
    import walk_apply;walk_apply.apply()
if not os.environ.get('CLOUDS'):
    import sky_clear;sky_clear.apply()
if os.environ.get('CALM','1')=='1':
    import cam_steady;cam_steady.apply()
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=N;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True;s.render.use_persistent_data=True
if hasattr(s.cycles,'volume_biased'):s.cycles.volume_biased=True
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=W,round(W*9/16),100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='PNG';i.color_mode='RGB';i.color_depth='8';out.mkdir(parents=True,exist_ok=True)
print('CLIP ready',round(time.time()-t0,1),'s blur',s.render.use_motion_blur,flush=True)
for f in F:
    p=out/f'f_{f}.png'
    if p.exists():continue
    t=time.time();s.frame_set(f);s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('CLIP',f,round(time.time()-t,1),'s',flush=True)
print('CLIP done',round(time.time()-t0,1),flush=True)
