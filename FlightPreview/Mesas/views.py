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
pairs=json.loads((out/'land_use.json').read_text())['locations']
choices=sorted((hypot(x-u,y-v),[x,y,a],[u,v,b]) for k,x,y,a in pairs if k==6 for h,u,v,b in pairs if h==0)
out=out/'Basic';cam=obj(s.collection,'Study',D.cameras.new('Study'));s.camera=cam;cam.data.lens=42;cam.data.clip_end=35000;s.cycles.samples=7
def view(n,p,t,lens=42):
 cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4();cam.data.lens=lens
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
for i,(d,A,B) in enumerate(choices[:4]):
 print(i,d,A,B,flush=True)
 x,y,a=A;u,v,b=B
 view('Row'+str(i),(x-97*cos(a+.34),y-97*sin(a+.34),56),(x,y,6),35)
 view('Bazaar'+str(i),(u+139*cos(b+1.1),v+139*sin(b+1.1),80),(u,v,3),34)
 view('District'+str(i),((x+u)/2-221*cos(a+.23),(y+v)/2-221*sin(a+.23),242),((x+u)/2,(y+v)/2,1),29)
for f,n in [(4065,'Closed'),(4190,'Parted'),(4320,'Opened')]:
 s.frame_set(f)
 view(n,(-530,-5345,32),(-520,-5200,46),28)
view('Alia',(1560,-5910,67),(1300,-4950,275),25)

