import bpy,sys
from pathlib import Path
out=Path(__file__).parent/'Review'
s=bpy.data.scenes.new('Decode');s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.render.fps=24;s.view_settings.view_transform='Standard'
bpy.context.window.scene=s
seq=s.sequence_editor_create()
from pathlib import Path
s.render.resolution_percentage=50
for i,(name,first) in enumerate([('Arrakeen_Glance',1),('Arrakis_R2_Approach',140)]):
 strip=seq.strips.new_movie(name,str(out/(name+'.mp4')),1,1)
 s.frame_start=first;s.frame_end=first+47;s.render.filepath=str(out/(name+'_sample_'))
 for k in [5,7,9,11,13]:
  s.frame_set(first+k);s.render.filepath=str(out/f'beat_{i}_{k}.png');bpy.ops.render.render(scene=s.name,write_still=True)
 if i:
  s.render.image_settings.media_type='VIDEO';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='HIGH'
  s.render.resolution_percentage=100;s.render.filepath=str(out/'Longbody_Glance.mp4');bpy.ops.render.render(scene=s.name,animation=True)
 seq.strips.remove(strip)
