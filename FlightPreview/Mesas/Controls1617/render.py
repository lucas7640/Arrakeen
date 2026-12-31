# Render a stretch of the flight with one of the presets. Frames that already exist are skipped, so a stopped render can go on later. Saves nothing to the .blend.
# blender -b --factory-startup CHECKPOINT.blend --python-exit-code 1 -P render.py -- PREVIEW|REVIEW|FINAL OUTDIR FIRST LAST [EVERY]
import bpy,sys,json,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(0,str(Path(__file__).parent.parent/'Bank1617'));import bank,controls;bank.apply();controls.apply()
a=sys.argv[sys.argv.index('--')+1:];name,out,first,last=a[0],Path(a[1]),int(a[2]),int(a[3]);every=int(a[4]) if len(a)>4 else 1
s=bpy.context.scene;f=Path(__file__).parent.parent/'Factory1617'/'focus'/'focus_config.json';cfg=json.loads(f.read_text('utf8'))
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU'
for k,v in cfg['presets'][name].items():
    if k[:2] in('c.','r.'):setattr({'c':s.cycles,'r':s.render}[k[0]],k[2:],v)
i=s.render.image_settings;i.media_type='IMAGE';i.file_format='PNG';i.color_mode='RGB';i.color_depth='16'
out.mkdir(parents=True,exist_ok=True);s.render.use_overwrite=False;s.render.use_placeholder=False;s.render.filepath=str(out/'f_')
T=[time.time()]
def tick(*_):
    n=time.time();print('RENDER',name,s.frame_current,round(n-T[0],1),'s',flush=True);T[0]=n
bpy.app.handlers.render_write.append(tick)
# Stretches listed under "special" in focus_config.json get more samples and, if named there, another denoiser.
base,den=s.cycles.samples,s.cycles.denoiser;G=[]
def want(f):
    m=[m for m in cfg.get('special',[]) if m['frames'][0]<=f<=m['frames'][1]]
    return (round(base*max([x['times'] for x in m],default=1)),next((x['denoiser'] for x in m if 'denoiser' in x),den))
for f in range(first,last+1,every):
    w=want(f)
    if G and G[-1][2]==w:G[-1][1]=f
    else:G.append([f,f,w])
for x,y,w in G:
    print('RENDER frames',x,'to',y,'with',*w,flush=True);s.cycles.samples,s.cycles.denoiser=w;s.frame_start,s.frame_end,s.frame_step=x,y,every;bpy.ops.render.render(animation=True)
print('RENDER done',flush=True)