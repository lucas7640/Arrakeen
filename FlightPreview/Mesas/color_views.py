import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))
bpy.ops.file.report_missing_files()
pilot=s.camera
pairs=json.loads((out/'land_use.json').read_text())['locations']
choices=sorted((hypot(x-u,y-v),[x,y,a],[u,v,b]) for k,x,y,a in pairs if k==6 for h,u,v,b in pairs if h==0)
out=out/'Color';out.mkdir(exist_ok=True);cam=obj(s.collection,'Study',D.cameras.new('Study'));s.camera=cam;cam.data.lens=42;cam.data.clip_end=35000;s.cycles.samples=7
def view(n,p,t,lens=42):
 cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4();cam.data.lens=lens
 s.cycles.samples=12
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
for i,(d,A,B) in enumerate(choices[:4]):
 print(i,d,A,B,flush=True)
 if i not in [0,3]:continue
 x,y,a=A;u,v,b=B
 if i==3:view('Row'+str(i),(x-97*cos(a+.34),y-97*sin(a+.34),56),(x,y,6),35)
 if i==0:view('Bazaar'+str(i),(u+139*cos(b+1.1),v+139*sin(b+1.1),80),(u,v,3),34)
 if i==0:view('District'+str(i),((x+u)/2-221*cos(a+.23),(y+v)/2-221*sin(a+.23),242),((x+u)/2,(y+v)/2,1),29)
view('Temple',(2240,-6940,633),(1210,-4960,151),34)
view('Court',(975,-5960,88),(1300,-4970,184),31)
view('Trade',(3200,30,990),(4660,1700,0),32)
for f,n in [(4065,'Closed'),(4190,'Parted'),(4320,'Opened')]:
 s.frame_set(f)
 view(n,(-530,-5345,32),(-520,-5200,46),28)
view('Alia',(1560,-5910,67),(1300,-4950,275),25)

s.camera=pilot
for f in [2054,4210,4720,6028,6777]:
 s.frame_set(f);s.render.filepath=str(out/('Pilot'+str(f)+'.png'));bpy.ops.render.render(write_still=True)
s.camera=cam;s.frame_set(1);cam.data.type='ORTHO'
for n,w in [('Capital',20200),('Map',50200)]:
 cam.data.ortho_scale=w/U;cam.data.clip_end=90000;s.render.resolution_x=1600;s.render.resolution_y=1600
 view(n,(0,0,40000),(0,0,0))

