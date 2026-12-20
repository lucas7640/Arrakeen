import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))
plan=json.loads((out/'Sunward/plan2.json').read_text())
_,x0,y0,t0,*_=plan['test']
def at(x,y,z):return (x0+cos(t0)*x-sin(t0)*y,y0+sin(t0)*x+cos(t0)*y,z)
out=out/'Spice121';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=10



cam.data.clip_end=100000
def rot(x,y,z):return x*cos(pi/18)-y*sin(pi/18),x*sin(pi/18)+y*cos(pi/18),z

s.camera=cam;cam.data.lens=31
p=(126,8575,69);t=(0,8300,38)
cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
for c in D.collections:
 if c.name.startswith(('111 |','112 |','102 |')):
  for o in c.objects:o.hide_render=True
s.render.use_persistent_data=True
s.cycles.samples=4
s.render.resolution_percentage=50
s.render.image_settings.media_type='VIDEO';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='HIGH'
s.frame_start=4920;s.frame_end=5232;s.frame_step=6;s.render.filepath=str(out/'Collector6x.mp4')
bpy.ops.render.render(animation=True)
