# Does hair under one pixel wide change the picture? Renders a 96 px window around Alia with the hair on, on with another seed (noise control), and off.
import bpy,sys,time,numpy as np
from pathlib import Path
s=bpy.context.scene;R=np.load(Path(__file__).resolve().parent/'vis.npy');T=time.time();a=sys.argv[sys.argv.index('--')+1:]
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.use_persistent_data=True;s.render.use_motion_blur=False;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False;s.cycles.samples=256;s.render.use_compositing=False
s.render.use_border=True;s.render.use_crop_to_border=True;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG'
h=bpy.data.objects['Vesper | hair'];h.animation_data.action=None
def shot(name,off,seed):
    h.hide_render=off;s.cycles.seed=seed;s.render.filepath=a[0]+name+'.png';bpy.ops.render.render(write_still=True)
    i=bpy.data.images.load(s.render.filepath);v=np.empty(len(i.pixels),'f');i.pixels.foreach_get(v);w,q=i.size;v=v.reshape(q,w,-1)[:,:,:3];bpy.data.images.remove(i);return v
for f in map(int,a[1:]):
    r=R[(f-1)//2];s.frame_set(f);x=960+r[4]*1920;y=540+r[5]*1920;k=48
    s.render.border_min_x,s.render.border_max_x=np.clip([(x-k)/1920,(x+k)/1920],0,1);s.render.border_min_y,s.render.border_max_y=np.clip([(y-k)/1080,(y+k)/1080],0,1)
    A=shot(f'{f}_on',False,0);B=shot(f'{f}_on2',False,7);C=shot(f'{f}_off',True,0);c=np.array(A.shape[:2])//2;w=np.s_[max(0,c[0]-5):c[0]+6,max(0,c[1]-5):c[1]+6]
    D=lambda p,q:(round(float(np.abs(p-q)[w].max())*255,1),round(float(np.abs(p-q)[w].mean())*255,2))
    print('SUB frame',f,'hair %.2f px'%r[2],'at (%d,%d)'%(x,1080-y),'noise max/mean of 255',D(A,B),'hair off max/mean',D(A,C),round(time.time()-T),'s',flush=True)