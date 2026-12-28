# Decode all H.264 frames using Blender's sequencer in a clean background process.
from pathlib import Path
import bpy,sys,json,time,hashlib
P=Path(__file__).resolve().parent
rec=json.loads((P/'encode.json').read_text('utf8'));out=P/'Decoded_check';out.mkdir()
path=P/rec['file']
assert hashlib.sha256(path.read_bytes()).hexdigest()==rec['sha256']
s=bpy.context.scene;r=s.render
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100;r.use_sequencer=True;r.use_stamp=False;r.fps=24;r.fps_base=1
r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=12
s.frame_start=1;s.frame_end=240
ed=s.sequence_editor_create();m=ed.strips.new_movie('Fresh 1.92 decode',str(path),1,1)
size=(m.elements[0].orig_width,m.elements[0].orig_height)
assert size==(1920,1080) and m.frame_duration==240 and abs(m.fps-24)<1e-6
t=time.time()
for i in range(1,241):
 s.frame_set(i)
 r.resolution_percentage=100 if i in (1,59,120,121,169,211,240) else 25
 target=out/('%03d.png'%i)
 assert not target.exists()
 r.filepath=str(target)
 assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 assert target.exists()
assert len(list(out.glob('*.png')))==240
with (P/'decode.json').open('x',encoding='utf8')as f:json.dump(dict(name=path.name,sha=rec['sha256'],dimensions=size,frames=m.frame_duration,seconds=m.frame_duration/m.fps,fps=m.fps,elapsed=time.time()-t),f,indent=1)
print('All frames decoded',m.frame_duration,size,m.fps,flush=True)
