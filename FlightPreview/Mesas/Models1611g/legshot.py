from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1920,1080,100;s.cycles.samples=48;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.view_settings.exposure+=2.2
c=D.objects.new('legcam',D.cameras.new('legcam'));s.collection.objects.link(c);c.data.lens=30;c.data.clip_end=20000;c.data.clip_start=.05
for f in (5626,5790):
    s.frame_set(f);w=D.objects['Hayt ship | gear frame'].matrix_world
    t=w@Vector((-.8,1.6,-1.0));best=None
    e=w@Vector((5.6,-4.2,-1.15 if f>5700 else -1.6));c.matrix_world=Matrix.LocRotScale(e,(t-e).to_track_quat('-Z','Y'),None);s.camera=c
    s.render.filepath=args[0]+f'{f}.png';s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True);print('SHOT',f)