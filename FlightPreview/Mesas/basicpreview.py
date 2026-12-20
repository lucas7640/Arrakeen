import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Vector,Matrix
exec((out/'base.py').read_text(encoding='utf-8-sig'))
s.cycles.samples=10;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
out=out/'Basic';out.mkdir(exist_ok=True)
def render(n):
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
for f in [2054,3896,4210,4340,4720,6028,6777,7200]:
 s.frame_set(f);render('Pilot'+str(f))
s.frame_set(1);cam=D.objects.new('Survey',D.cameras.new('Survey'));s.collection.objects.link(cam);s.camera=cam;cam.data.clip_end=90000
def view(n,p,t,lens=40,ortho=0):
 cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 cam.data.type='ORTHO' if ortho else 'PERSP';cam.data.lens=lens
 if ortho:cam.data.ortho_scale=ortho/U
 render(n)
view('Temple',(2240,-6940,633),(1210,-4960,151),34)
view('Gate',(-545,-5360,24),(-520,-5200,53),32)
s.frame_set(4450);view('Open',(-541,-5360,21),(-520,-5200,51),32)
view('Court',(1300,-5321,37),(1300,-6170,0),22)
view('Porch',(1180,-5670,18),(1300,-5250,44),28)
view('Trade',(3200,30,990),(4660,1700,0),32)
sites=json.loads((out.parent/'land_use.json').read_text())['locations']
for kind,title in [(0,'Market'),(6,'Homes')]:
 u,x,y,a=min([i for i in sites if i[0]==kind],key=lambda i:hypot(i[1]+300,i[2]+6100))
 dist=92 if kind==6 else 161
 view(title,(x+dist*cos(a+.32),y+dist*sin(a+.32),dist*.6),(x,y,7),42)
view('Gallery',(1298,-5383,34.3),(1300,-5770,0),24)
view('Sun',(0,-10300,362),(6500,-12900,723))
view('Moons',(0,-12300,100),(-4600,-10350,8780))
sun=D.objects['Sun | late afternoon'];sun.rotation_euler=(.72,-.43,.62);sun.data.energy=4;sun.data.color=(1,.88,.74)
s.render.resolution_x=1740;s.render.resolution_y=1740;s.render.film_transparent=True
view('Oblique',(-7100,-13100,11000),(0,-400,0),40,22100)
view('Capital',(0,0,24000),(0,0,0),40,20200)
view('Map',(0,0,41000),(0,0,0),40,50200)

