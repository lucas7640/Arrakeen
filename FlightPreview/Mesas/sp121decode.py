import bpy,sys
from pathlib import Path
out=Path(__file__).parent/'Spice121'
for name in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['Collector6x']:
 s=bpy.data.scenes.new(name);bpy.context.window.scene=s
 seq=s.sequence_editor_create()
 strip=seq.strips.new_movie(name,str(out/(name+'.mp4')),1,1)
 print(name,strip.frame_duration,strip.fps)
 s.render.fps=24;s.render.resolution_x=432;s.render.resolution_y=244;s.render.resolution_percentage=100
 elem=strip.elements[0];print('native size',elem.orig_width,elem.orig_height)
 s.render.resolution_x=elem.orig_width;s.render.resolution_y=elem.orig_height;s.render.resolution_percentage=50
 s.view_settings.view_transform='Standard'
 for f in [1,strip.frame_duration//2,strip.frame_duration]:
  s.frame_set(f);s.render.filepath=str(out/(name+str(f)+'_check.png'));bpy.ops.render.render(write_still=True)


