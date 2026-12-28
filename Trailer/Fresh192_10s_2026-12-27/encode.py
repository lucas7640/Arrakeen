# Run using Blender 5.3.1 in a fresh, empty VSE session.
import bpy,sys,json,hashlib,time
from pathlib import Path
P=Path(__file__).resolve().parent
def read(x):return json.loads(x.read_text('utf-8-sig'))
def sha(x):
 with x.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
config=read(P/'cut.json')
out=P/config['movie']
assert not out.exists() and not list(P.glob('encoding_*.mp4'))
s=bpy.context.scene;r=s.render;r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
r.fps=24;r.fps_base=1;r.use_sequencer=True;r.use_stamp=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG';r.image_settings.color_mode='RGB'
v=r.ffmpeg;v.format='MPEG4';v.codec='H264';v.constant_rate_factor='PERC_LOSSLESS';v.ffmpeg_preset='GOOD';v.gopsize=24;v.audio_codec='NONE';v.use_autosplit=False
ed=s.sequence_editor_create()
pos=1;ordered=[]
for part in config['parts']:
 root=P/part['dir'];first,last=part['first'],part['last']
 assert last-first==119
 lst=[root/f'{n:04d}.png' for n in range(first,last+1)]
 for f in lst:
  rec=read(f.with_suffix('.json'))
  assert rec['frame']==int(f.stem) and sha(f).upper()==rec['sha'] and rec['camera'].startswith('167 | Paul')
  with f.open('rb')as h:
   sig=h.read(24);assert sig[:8]==b'\x89PNG\r\n\x1a\n' and sig[16:24]==bytes.fromhex('0000078000000438')
  ordered.append(rec)
 clip=ed.strips.new_image(part['title'],str(lst[0]),channel=1,frame_start=pos)
 for f in lst[1:]:clip.elements.append(f.name)
 clip.frame_final_duration=len(lst)
 assert len(clip.elements)==120 and clip.frame_final_start==pos and clip.frame_final_end==pos+120
 pos+=120
assert pos==241 and len(set(x['sha'] for x in ordered))==240
s.frame_start=1;s.frame_end=240;s.frame_step=1
r.filepath=str(P/'encoding_');r.use_file_extension=True;r.use_overwrite=False
t=time.time();print('Begin H.264 encode',flush=True)
assert 'FINISHED' in bpy.ops.render.render(animation=True)
file,=P.glob('encoding_*.mp4')
assert file.stat().st_size>100000 and not out.exists()
file.rename(out)
with (P/'encode.json').open('x',encoding='utf8')as f:
 json.dump(dict(file=out.name,codec=v.codec,color='Standard passthrough of AgX PNGs',compression=v.constant_rate_factor,audio=v.audio_codec,elapsed=time.time()-t,bytes=out.stat().st_size,sha256=sha(out),ordered=ordered),f,indent=1)
print('Encoded',out.name,out.stat().st_size,flush=True)
