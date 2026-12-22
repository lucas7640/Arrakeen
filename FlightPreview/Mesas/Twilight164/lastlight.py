from pathlib import Path
import bpy,math,time,json,hashlib,sys
from math import pi,sin,cos,radians
from mathutils import Vector
import numpy as np
P=Path(__file__).resolve().parent
M=P.parent
D=bpy.data
def read(p):return json.loads(p.read_text('utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False),'utf8')
def log(*a):print(*a,flush=True)
t0=time.perf_counter()
assert bpy.app.background
source=M/'Light163/Arrakis_1_6_3_Basin_Light.blend'
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=bpy.context.scene
exec((Path(__file__).resolve().parent/'snapshot.py').read_text('utf8'))
proof=snapshot()
assert json.loads(json.dumps(proof))==read(M/'Flight162/target/meta.json')['animation']
exec((P/'nodes.py').read_text('utf8'))
key=D.objects['Sun | late afternoon']
fill=D.objects['Wards | Sand bounce']
mist=next(n for n in D.materials['163 | Windborne mineral dust'].node_tree.nodes if n.type=='VOLUME_SCATTER')
s.world.name='164 | Afterglow over the Shield Wall'
start(s.world.node_tree)
direction=nt.nodes['Vector Math'].outputs[0]
up=nt.nodes['Vector Math.001'].outputs['Value']
sp=nt.nodes['Vector Math.002']
sunDot=sp.outputs['Value']
bg=nt.nodes['Mix (Legacy).008']
def val(n,v):
 a=node('Value',n);a.outputs[0].default_value=v;return a.outputs[0]
def scale(a,b):return vec('MULTIPLY',a,b)
def grad(a,b):
 return mix(hour,a,b)
def rgb(t):return (*t,1)
def expcone(exp):return op('POWER',op('MAXIMUM',sunDot,0),exp)
hour=val('Afterglow | 0 sunset to 1 blue hour',.22)
radiance=val('Visible disk brightness',1.)
haze=val('High wind streaks',.83)
skyLevel=val('Horizon luminance',1.)
fillLevel=val('Upper hemisphere fill',1.)
# Low, thin, stretched bands of dust and ice in the sky dome.
cloudV=vec('MULTIPLY',direction,(1.0,1.18,7.4))
warp=noise(cloudV,2.1,4,.56,.22,'Changing wind')
cloudV=vec('ADD',cloudV,vec('MULTIPLY',warp,(.155,.18,.18)))
f1=noise(cloudV,4.8,6,.577,.36,'Long cirrus')
f2=noise(vec('MULTIPLY',direction,(1.,1.,11.)),15.5,4,.6,.34,'Trailing edges')
streak=add(mul(.7,f1),mul(.3,f2))
skyn=rem(up,-.045,.40)
gold=ramp(skyn,[(0,(1.15,.35,.16)),(.095,(2.77,.81,.22)),(.14,(2.12,.585,.24)),(.21,(1.15,.31,.212)),(.34,(.526,.18,.222)),(.49,(.195,.108,.197)),(.76,(.065,.097,.176)),(1,(.032,.062,.134))],'Apricot | vermilion | dusty mauve')
violet=ramp(skyn,[(0,(.573,.192,.161)),(.085,(1.52,.347,.142)),(.139,(1.09,.232,.171)),(.19,(.58,.116,.143)),(.26,(.292,.093,.171)),(.43,(.075,.082,.20)),(.63,(.027,.049,.15)),(1,(.009,.019,.081))],'Cold violet | last coral band')
sky=grad(gold,violet)
# Sunward gradients are independent from the sharply resolved solar disk.
sky=mix(expcone(7.),sky,grad((1.37,.424,.071,1),(.49,.103,.018,1)),'ADD')
sky=mix(expcone(60.),sky,grad((3.19,1.37,.206,1),(.99,.253,.034,1)),'ADD')
sky=mix(expcone(612.),sky,grad((7.75,2.86,.38,1),(2.51,.77,.075,1)),'ADD')
alt=rem(up,.005,.215)
puff=mix(alt,grad((.88,.202,.108,1),(.53,.119,.110,1)),grad((.132,.082,.147,1),(.043,.031,.092,1)))
fringe=mul(rem(streak,.488,.583),rem(streak,.58,.69,1,0))
puff=mix(fringe,puff,grad((1.33,.55,.211,1),(.68,.191,.128,1)),'ADD','Illuminated lower edges')
cloudCover=mul(haze,mul(rem(up,-.012,.045,.32,1.),rem(streak,.50,.642)))
sky=mix(cloudCover,sky,puff,'MIX','Twilight streamers')
disc=rem(sunDot,cos(radians(.89)),cos(radians(.785)))
disc=mul(disc,rem(streak,.56,.72,1,.21))
sky=mix(mul(disc,radiance),sky,(62,34,8,1),'ADD','Single sun')
connect(nt.nodes['Mix (Legacy).004'],1,scale(sky,skyLevel))
# Keep the film's two original moons and switch the indirect sky to blue fill.
sunward=mul(rem(up,-.035,.34,1,0),expcone(5.))
broad=mix(rem(up,0,.64),grad((.47,.242,.191,1),(.30,.158,.198,1)),grad((.147,.202,.401,1),(.073,.122,.291,1)))
broad=mix(sunward,broad,grad((.56,.195,.051,1),(.31,.098,.069,1)),'ADD')
connect(bg,1,scale(broad,fillLevel))
arrange()
def lighting(d):
 az,el=map(radians,(d['azimuth'],d['elevation']))
 sunvec=Vector((cos(az)*cos(el),sin(az)*cos(el),sin(el)))
 key.rotation_euler=(-sunvec).to_track_quat('-Z','Y').to_euler()
 key.data.energy=d['sun'];key.data.angle=radians(d['angle']);key.data.color=d['tint']
 connect(sp,1,sunvec);s.world['Sun azimuth elevation']=[d['azimuth'],d['elevation']]
 connect(mist,'Density',d['dust']);connect(mist,'Anisotropy',d['scatter'])
 connect(mist,'Color',(.92,.83,.76,1.))
 hour.default_value=d['twilight'];radiance.default_value=d['disk'];haze.default_value=d['wisp'];skyLevel.default_value=d['brightness'];fillLevel.default_value=d['sky']
 fill.data.energy=d['bounce'];fill.data.color=d['bounceTint'];fill.data.angle=radians(20)
 fill.rotation_euler=(-Vector((cos(az),sin(az),.32))).to_track_quat('-Z','Y').to_euler()
 s.view_settings.exposure=d['exposure'];s.view_settings.look=d['contrast']
 s.world.node_tree.update_tag()
 s['164 | Sky']=json.dumps(d)
 bpy.context.view_layer.update()
 dimmers(d)
 log('SKY',d)
A=dict(azimuth=103.8,elevation=1.32,angle=.83,sun=12.6,tint=[1,.343,.098],dust=.000052,scatter=.19,sky=.94,exposure=-.30,twilight=.34,disk=.78,wisp=.91,brightness=.93,bounce=.74,bounceTint=[1,.427,.192],contrast='AgX - Medium High Contrast')
A.update({"twilight":0.89,"brightness":1.16,"sky":1.37,"azimuth":103.5,"elevation":1.15,"disk":0.94,"sun":12.15,"tint":[1,0.323,0.085],"wisp":0.98,"dust":0.000045,"scatter":0.15,"exposure":-0.16,"bounce":1.18,"bounceTint":[1,0.39,0.114],"angle":1.1,"glow":0.17})
exec((P/'cabin.py').read_text('utf-8-sig'))
exec((P/'city.py').read_text('utf-8-sig'))
A['cabin']={n:round(b.energy,3) for n,b in lamps.items()}
A.update(dict(twilight=.97,elevation=1.0,sky=1.02,exposure=-.29,brightness=1.27,dust=.000043,bounce=.83,sun=10.9,glow=.215))
lighting(A)
def stamp(*a):log(*a)
s.cycles.device='GPU'
s.cycles.denoiser='OPTIX'
s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
s.cycles.seed=0
s.cycles.use_animated_seed=False
r=s.render;q=s.cycles
r.use_motion_blur=True;r.motion_blur_shutter=.5
r.image_settings.color_depth='16';r.image_settings.color_mode='RGB';r.image_settings.compression=15
q.max_bounces=6;q.diffuse_bounces=2;q.glossy_bounces=3;q.transmission_bounces=6;q.volume_bounces=2
q.use_adaptive_sampling=True;q.adaptive_threshold=.01
def sizing(w,cap):
 r.resolution_percentage=100;r.resolution_x=w;r.resolution_y=w*9//16;q.samples=cap
def save(tag):
 sizing(1920,128)
 r.filepath='//frames/Arrakeen_'
 s.frame_set(proof[1]);bpy.context.view_layer.update();assert snapshot()==proof
 s['164 | Review']='Full-detail local sunset study. Same flight, city and cameras. Added lighting and fittings on pilot airframe.'
 if '163 | Review' in s:del s['163 | Review']
 if '163 | Look' in s:del s['163 | Look']
 target=P/('Arrakis_1_6_4_'+tag+'.blend')
 assert not target.exists()
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True,copy=True)
 log('SAVED',target)

save('Sunset')
