import bpy,sys
from pathlib import Path
out=Path(__file__).parent/'Review'
s=bpy.data.scenes.new('Decode');s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.render.fps=24;s.view_settings.view_transform='Standard'
seq=s.sequence_editor_create()
name='Arrakis_R2_Flight'
movie=seq.strips.new_movie('Encoded',str(out/(name+'.mp4')),1,1)
print('Decoded',movie.frame_duration,movie.fps)
assert movie.frame_duration==288 and movie.fps==24
s.frame_end=288
for f in [159]:
 s.frame_set(f);s.render.filepath=str(out/f'EarlyCut_{f:03}.png');bpy.ops.render.render(scene=s.name,write_still=True)
