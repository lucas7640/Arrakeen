# Picture series to a small film. blender -b --factory-startup -P make_mp4.py -- FOLDER FIRST LAST OUT.mp4
import bpy,sys
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];d=Path(a[0]);f0,f1=int(a[1]),int(a[2]);out=Path(a[3]);assert not out.exists(),'never overwrite';s=bpy.context.scene;files=[d/f'f_{f}.png' for f in range(f0,f1+1)];miss=[f.name for f in files if not f.exists()];assert not miss,miss[:5]
im=bpy.data.images.load(str(files[0]));W,H=im.size;ed=s.sequence_editor_create();st=ed.strips.new_image(name='clip',filepath=str(files[0]),channel=1,frame_start=1)
for f in files[1:]:st.elements.append(f.name)
st.frame_final_duration=len(files);s.view_settings.view_transform='Standard';s.view_settings.look='None';s.render.fps=24;s.frame_start,s.frame_end=1,len(files);s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=W,H,100
i=s.render.image_settings;i.media_type='VIDEO';i.file_format='FFMPEG';q=s.render.ffmpeg;q.format='MPEG4';q.codec='H264';q.constant_rate_factor='HIGH';q.gopsize=12;q.audio_codec='NONE';s.render.use_file_extension=False;s.render.filepath=str(out);bpy.ops.render.render(animation=True);print('MP4',out.exists(),out.stat().st_size,len(files))
