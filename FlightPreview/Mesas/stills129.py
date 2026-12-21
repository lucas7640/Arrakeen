prefix='Built'
import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))


out=out/'Roads129';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=6;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.volume_bounces=0
s.render.resolution_percentage=100;s.render.resolution_x=1600;s.render.resolution_y=900
s.render.image_settings.file_format='PNG'

for f in [1320,2660]:
 s.frame_set(f);bpy.context.view_layer.update()
 name=prefix+'Flight'+str(f)
 print(name,s.camera.name,flush=True)
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
 a=D.images.load(str(out/(name+'.png')));a.scale(768,432);a.filepath_raw=str(out/('check'+name+'.png'));a.save()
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

rot=0

rows=json.loads((out/'drays.json').read_text())
def photo(n,i,e,t,lens):
 r=rows[i-1];a=r['heading']
 def p(x,y,z):return x*cos(a)-y*sin(a)+r['x'],x*sin(a)+y*cos(a)+r['y'],z+r['z']
 look(n,p(*e),p(*t),lens)

photo(prefix+'Stalls',7,(23,-9,3.4),(0,0,2.8),36)
photo(prefix+'Palace',4,(23,9,3.1),(-12,0,3),35)
look(prefix+'Fort',(650,6750,693),(380,7560,6),31,f=2900)
look(prefix+'Ramp',(3425,-6970,754),(5030,-6124,91),35,f=900)
look(prefix+'Port',(3910,-5490,1910),(4640,-4940,30),27,f=1200)
look(prefix+'Gate',(-255,-8434,210),(0,-8020,4),32,f=850)
look(prefix+'Shop',(502.1,-274.7,2.3),(493.6,-278.2,1.75),32)

look(prefix+'West',(3830,-6440,217),(4810,-6280,64),32,f=1250)
look(prefix+'Refinery',(4260,-13250,430),(4750,-14030,10),29,f=800)
look(prefix+'Local',(-2170,-640,126),(-2196,-597,0),30)

look(prefix+'Basin',(0,-3400,19600),(0,-3400,0),ort=44900,f=950)
look(prefix+'Ward',(-1910,-1020,542),(-2200,-644,3),35,f=1900)
look(prefix+'Arrival',(4000,-5040,456),(4610,-4555,14),30,f=1090)
