import bpy,sys
from pathlib import Path
out=Path(__file__).parent/'Review'
s=bpy.data.scenes.new('Decode');s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.render.fps=24;s.view_settings.view_transform='Standard'
bpy.context.window.scene=s
seq=s.sequence_editor_create()
name='Arrakis_R2_Approach'
movie=seq.strips.new_movie('Encoded',str(out/(name+'.mp4')),1,1)
print('Decoded',movie.frame_duration,movie.fps)
assert movie.frame_duration==288 and movie.fps==24
s.frame_end=288
import numpy as np
s.render.resolution_percentage=25
path=out/'decoded_sample.png';s.render.filepath=str(path)
peak=[];change=[];previous=None
for f in range(1,289):
 s.frame_set(f);bpy.ops.render.render(scene=s.name,write_still=True)
 im=bpy.data.images.load(str(path),check_existing=False)
 px=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(px);px=px.reshape(im.size[1],im.size[0],4)[:,:,:3]
 mask=px.max(axis=2)<.0007
 peak.append(float(mask.mean()));bpy.data.images.remove(im)
 if previous is not None:change.append(np.abs(px-previous).mean())
 previous=px
print('Black pixel fraction peak',max(peak),'frame',np.argmax(peak)+1,'max delta',max(change),'average',np.mean(change))
assert max(peak)<.17
