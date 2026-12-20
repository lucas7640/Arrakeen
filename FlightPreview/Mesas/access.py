import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Vector,Matrix
exec((out/'base.py').read_text(encoding='utf-8-sig'))
dg=bpy.context.evaluated_depsgraph_get();out=out/'Basic'
def hit(x,z):
 h,p,n,i,o,m=s.ray_cast(dg,Vector(pos(-520+x,-5191,z)),Vector((0,-1,0)),distance=24/U)
 return o.name if h else None
for f in [4065,4190,4320,5705]:
 s.frame_set(f)
 print(f,[hit(x,44) for x in [-20.1,-19.9,-.1,.1,19.9,20.1]],flush=True)
 if f==4320:
  for x in (-19.98,-9,.1,9,19.98):
   for z in [4.01,30,62,83.98]:assert hit(x,z)==None,(x,z,hit(x,z))
   assert hit(x,84.1)
  assert hit(-20.1,50) and hit(20.1,50)
 elif f in (4065,5705):
  for x in (-19.98,-9,.1,9,19.98):
   for z in [4.01,30,62,83.98]:assert 'leaf' in hit(x,z),(x,z,hit(x,z))

out=out.parent

pairs=json.loads((out/'land_use.json').read_text())['locations']
choices=sorted((hypot(x-u,y-v),[x,y,a],[u,v,b]) for k,x,y,a in pairs if k==6 for h,u,v,b in pairs if h==0)

def probe(site,u,v):
 x,y,a=site;a-=pi/2
 xx=x+cos(a)*u-sin(a)*v;yy=y+sin(a)*u+cos(a)*v
 h,p,n,i,o,m=s.ray_cast(dg,Vector(pos(xx,yy,7.9)),Vector((0,0,-1)),distance=30/U)
 assert h
 return round(p.z*U,3)
A=choices[3][1];B=choices[0][2]
print('Locations',A,B)
levels=[probe(A,0,-20+.36*i) for i in range(17)]
print('Main entry',levels)
strip=[probe(A,u*.5,-11.8) for u in range(-48,49)]
print('court',set(strip))
for u in [-24,-8,8,24]:
 steps=[probe(A,u,-10.02+.36*i) for i in range(13)]
 print('steps',u,steps)
 assert all(0<b-a<.19 for a,b in zip(steps,steps[1:]))
market=[probe(B,i,6) for i in range(-58,59)]
print('market',set(market))
assert set(strip)=={3.05} and set(market)=={.47}
assert all(0<b-a<.25 for a,b in zip(levels,levels[1:]))
print('PASS')

