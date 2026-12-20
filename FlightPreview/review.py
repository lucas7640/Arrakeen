import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
out=out/'Review';prefix=Path(bpy.data.filepath).stem
for f in [1,80,145,159,203,225,240,288]:
 s.frame_set(f);s.render.filepath=str(out/f'{prefix}_{f}.png');bpy.ops.render.render(write_still=True)
