import bpy,numpy as np
from pathlib import Path
D=bpy.data
def groupid(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def meshes():return {o.name:o for i in (321,322) for o in groupid(i).objects}
def coords(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);return a
root=Path(__file__).parent
dest=root/'Arrakis_1_17_0_Alia_Restored.blend'
assert not dest.exists()
original={n:coords(o) for n,o in meshes().items()}
bpy.ops.wm.open_mainfile(filepath=str(root/'Arrakis_1_16_0_High_Watch_Final.blend'),use_scripts=False)
assert meshes().keys()==original.keys()
for n,o in meshes().items():
 assert len(coords(o))==len(original[n])
 o.data.vertices.foreach_set('co',original[n]);o.data.update()
for o in list(groupid(356).objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(groupid(356))
bpy.context.view_layer.update()
assert all(np.array_equal(coords(o),original[n]) for n,o in meshes().items())
h=max((o.matrix_world@v.co).z for o in groupid(321).objects for v in o.data.vertices)*1.5
assert abs(h-600)<.01
print('Restored',len(original),h)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True)
import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))


out=out/'Revision117';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=7;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.volume_bounces=0
s.render.resolution_percentage=100;s.render.resolution_x=1440;s.render.resolution_y=810
s.render.image_settings.file_format='PNG'

for m in list(s.timeline_markers):s.timeline_markers.remove(m)
cam=obj(s.collection,'Plate camera',D.cameras.new('Plate'));cam.data.clip_start=.2;cam.data.clip_end=42000
s.camera=cam;rot=pi/18
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)
def look(n,eye,tar,lens=42,ort=0,f=1):
 s.frame_set(f);s.camera=cam
 cam.data.lens=lens;cam.data.type='ORTHO' if ort else 'PERSP'
 if ort:cam.data.ortho_scale=ort/U
 cam.location=pos(*eye)
 cam.rotation_euler=(Vector(tar)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 if ort:cam.rotation_euler.z=rot
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
 a=D.images.load(str(out/(n+'.png')));a.scale(768,432);a.filepath_raw=str(out/('check'+n+'.png'));a.save()
look('Alia',(1430,-1449,318),(1117,140,260),39)
