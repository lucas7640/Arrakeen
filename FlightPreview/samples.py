import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
for f in [159,217,248,264,288]:
 s.frame_set(f);s.render.filepath=str(out/f's{f}.png');bpy.ops.render.render(write_still=True)
