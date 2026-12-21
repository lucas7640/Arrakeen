import bpy, json, numpy as np, math, time, hashlib, re, collections
from pathlib import Path
from mathutils import Vector
from math import *
P=Path(__file__).resolve().parent
R=P.parent.parent
U=1.5
D=bpy.data
assert bpy.app.background
dest=R/'Arrakis_1_5_4_Foundry.blend'
study=P.parent/'Arrakis_1_5_2_Surface_Studies.blend'
final=R/'Arrakis_1_5_3_Foundation_Plasmetal_and_Palms_B.blend'
sample=P.parent/'Arrakis_1_5_3_Plasmetal_Study.blend'
def say(*v):print(*v,flush=True)
def op(f):
 global s
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.scene
def save(f):
 assert not f.exists(),f
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(f),copy=True,compress=True,relative_remap=True)
def sha(f):
 with open(f,'rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
def dump(f,v):(P/f).write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
def rd(f):return json.loads((P/f).read_text('utf-8-sig'))
def hue(m):return m.name if m else None
targets=['Basin | Cedar','Wards | Palm lattice','Basin | Palm lattice','Study • Date wood']
rot=0
X=5.;Y=52+1609.344*5/U
def pos(x,y,z):return Vector((X+(x*cos(rot)-y*sin(rot))/U,Y+(y*cos(rot)+x*sin(rot))/U,z/U))
def local(p):
 x=(p[0]-X)*U;y=(p[1]-Y)*U;return (x*cos(rot)+y*sin(rot),-x*sin(rot)+y*cos(rot),p[2]*U)
def snapshot():
 s=bpy.context.scene
 signature=hashlib.sha256()
 views=[(t.frame,t.name,t.camera.name if t.camera else '') for t in s.timeline_markers]
 for a in sorted(bpy.data.actions,key=lambda a:a.name):
  signature.update(a.name.encode())
  for layer in a.layers:
   for strip in layer.strips:
    for ch in strip.channelbags:
     for f in ch.fcurves:
      signature.update((f.data_path+str(f.array_index)).encode())
      v=np.empty(2*len(f.keyframe_points),np.float32)
      for key in ('co','handle_left','handle_right'):
       f.keyframe_points.foreach_get(key,v);signature.update(v.tobytes())
 return (s.camera.name,s.frame_start,s.frame_end,sorted(views),signature.hexdigest())




city=final
from mathutils import Matrix
from collections import defaultdict,Counter
def coll(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def verts(ob):
 a=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',a)
 w=np.array(ob.matrix_world)
 return (a.reshape(-1,3)@w[:3,:3].T+w[:3,3]-np.array((X,Y,0)))*U


district=R/'Arrakis_1_5_5_Deep_City.blend'
fleet=R/'Arrakis_1_5_6_Homecoming.blend'
repo=R/'Fleet116'
assets=['People/Heroes_v01.blend','People/Fremen_v01.blend','HarvesterCarrier/Carrier_v01.blend','Ornithopter23/Ornithopter_v23.blend']

def include(n):exec((P/(n+'.py')).read_text('utf-8-sig'),globals())
op(district)
initial=s.frame_current;proof=snapshot()
include('geometry')
home=group('Homecoming 156 | New cast and fleet')
include('inhabitants')
include('carrier')
include('wings')
bpy.context.view_layer.update()
def verify_actors():
 for f in [648,792,841,885,4321,5760]:
  s.frame_set(f)
  delta=(lead.matrix_world.inverted()@eye.matrix_world)-Matrix.Identity(4)
  E=np.max(abs(np.array(delta)))
  say('frame',f,'eye delta',round(E*U,5),'lift',round(load.location.z*U,3),'cable',round(cables.scale.z*U,3),'Paul',D.objects['Paul'].scale.x,'gear',get(thop,'Landing gear port hinge').location.z)
  assert E<.003
  assert abs(cables.scale.z*U-(1.2+hi-load.location.z*U))<.002
  assert not any(d for o in home.all_objects if o.animation_data for d in o.animation_data.drivers if not d.is_valid)
  if f==5760:
   for top,pair in copies:
    under=min(verts(q)[:,2].min() for q in top.objects if 'Landing blade' in q.name)
    say('feet',top.name,round(under,3))
 s.frame_set(initial)
verify_actors()
assert proof==snapshot()

info_hash=sha(district)

assert json.loads(json.dumps(snapshot()))==rd('manifest.json')['signature']
assert len(parked.objects)==26
sources={key:sha(repo/key) for key in assets}
s['Homecoming 156']='Six aircraft and one active harvest carrier | Press End for royal arrivals'
dump('homecoming.json',dict(city=info_hash,source=district.name,assets=sources,wing_joints=wingcount,parked=len(parked.objects),aviation=[u.name for u in active],live_instruments=[o.name for o in mapped],carrier=[hi,lo],cast=[o.name for c in [heroes,tribe] for o in c.all_objects if not o.parent]))
save(fleet)
