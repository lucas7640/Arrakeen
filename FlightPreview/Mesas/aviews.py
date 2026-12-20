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
out=out/'Axis';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=10


def rot(x,y,z):return (cos(pi/18)*x-sin(pi/18)*y,sin(pi/18)*x+cos(pi/18)*y,z)
view('Closed',4000,rot(0,-817,48),rot(0,-626,67),45)
view('Open',4500,rot(0,-817,48),rot(0,-626,67),45)
view('Axial',4320,rot(0,-2660,822),rot(0,-350,88),40)
view('PortDetail',6792,(4755,2220,2740),(4755,2220,0),36)
view('Ways',4320,(-3270,-2100,1790),(-3270,-2100,0),36)
view('Crown',4380,(1057,-6666,18),(1046.5,-6659,14),30)
view('Air',4380,(1068,-6699,25),(1043,-6666,10),26)
view('Street',4380,(1059,-6704,1.84),(1046,-6676,10),21)
view('Port',6792,(4710,1690,4650),(4710,1690,0),36)
view('Dock',6792,(2940,396,1780),(4660,1880,0),33)
view('Berth',6792)
view('Gate',4210,(0,-8160,93),(0,-7840,16),34)
view('District',4380,(1320,-7260,494),(910,-6630,3),36)
view('Shop',4380,(1051,-6625,1.83),(1054,-6584,5),25)
view('Gallery',4380,(1044.1,-6620,1.83),(1043.3,-6582,3),23)
view('Lane',4380,(1012.7,-6620,1.83),(1012,-6603,4),23)
view('Apartments',4380,(1038,-6712,41),(1054,-6615,7),33)
view('Pilot',4250)
view('LookRight',4250,(-226.62,-7026.24,333.33),(1040,-6650,0),51)
view('Core',4320,(1550,-4310,1880),(977,-423,160),33)
view('Needle',4320,(2680,-2170,290),(1940,-32,370),38)
view('Castle',4320,(460,-1910,284),(101,-435,87),35)
view('Plan',4320,(0,0,30600),(0,0,0),36)
view('Fan',4320,(700,-3610,9840),(700,-2110,0),29)
view('Overhead',4320,(850,-6620,1360),(850,-6620,0),34)
view('CityFlight',5620)
view('Flyby',6030)
view('Outlook',4320,(2014,-500,101.65),(2148,-1350,0),25)

def tr(x,y,z):
 C=cos(pi/18);S=sin(pi/18);return (C*x-S*y,S*x+C*y,z)
view('Ledge',4320,tr(1970,-960,132),tr(1896,-810,97),41)
view('Customs',6792,(3640,1480,180),(4440,2080,0),33)

