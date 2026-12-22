from pathlib import Path
from mathutils import Vector,Euler,Matrix
import bpy,math,numpy as np,json,hashlib
from math import *
P=Path(__file__).parent
M=P.parent
s=bpy.context.scene;D=bpy.data
pov=D.objects['Passage | Airframe']
follow=D.objects['Kestrel | Camera follower']
pilots=[pov,D.objects['Return | Duncan']]+[D.objects['Return | Escort '+str(i)] for i in range(1,5)]
def fc(ob):
 a=ob.animation_data
 if not a or not a.action:return []
 return list(a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves)
def describe(o):
 return (o.name,o.parent and o.parent.name,[(c.type,c.target.name if hasattr(c,'target') and c.target else '') for c in o.constraints],len(fc(o)), [d.driver.expression for d in o.animation_data.drivers][:4] if o.animation_data else [])

from mathutils import Quaternion
import re,sys
assert bpy.app.background
dest=P/'Arrakis_1_6_6_Triangle.blend'
assert Path(D.filepath).name=='Arrakis_1_6_5b_Rear_Chevron.blend'
N=5760;T=np.arange(N)/24.;U=1.5;X=5.;Y=52+1609.344*5/1.5
data=np.load(P/'flight.npz')
Q=data['p'][0];A=data['a'][0];S=data['S']
def release(o):
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True
 o.animation_data_clear()
def curve(o,prop,j,vals,step=1,loop=False):
 frames=list(range(1,len(vals)+1,step))
 if frames[-1]!=len(vals):frames.append(len(vals))
 o.keyframe_insert(prop,index=-1 if prop=='lens' else j,frame=1)
 ad=o.animation_data;bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot);fc=bag.fcurves.find(prop,index=j);k=fc.keyframe_points
 k.add(len(frames)-1);k.foreach_set('co',np.column_stack([frames,np.asarray(vals)[np.array(frames)-1]]).flatten())
 for pt in k:pt.interpolation='LINEAR'
 fc.update()
 if loop:fc.modifiers.new('CYCLES')
def xyz(o,p,step=3):
 for j,a in enumerate((p/U+np.array([X,Y,0])).T):curve(o,'location',j,a,step)
def rotations(o,p,step=3):
 o.rotation_mode='XYZ'
 for j,a in enumerate(p.T):curve(o,'rotation_euler',j,a,step)

priorS=np.load(M/'Passage165'/'flight.npz')['S']
def warp(frames):return np.interp(np.interp((frames-1)/24,T,priorS),S,T)*24+1
def sync(o):
 for f in fc(o):
  keys=f.keyframe_points
  K={}
  for attr in ('co','handle_left','handle_right'):
   z=np.empty(len(keys)*2,np.float32);keys.foreach_get(attr,z)
   good=(z[::2]>=1)&(z[::2]<=N)
   z[::2][good]=warp(z[::2][good])
   K[attr]=z
  for attr,z in K.items():keys.foreach_set(attr,z)
  f.update()
tower=D.objects['Perimeter services Trade exchanges | Red plaster']
assert tower.material_slots[0].name=='Palette | 01 Fremen light blue'
tower.material_slots[0].link='OBJECT'
tower.material_slots[0].material=D.materials['163 | Bleached lime']
print('Matched port facades',tower.name,tower.material_slots[0].name,flush=True)

dust=D.objects['Sirocco • western edge | Sirocco']
dust.location=Vector((-3660,-2300,-120))/1.5
dust.scale=(1,1,.265)
dust.location.z=-38/1.5
for o in pilots:
 i=pilots.index(o);release(o);xyz(o,data['p'][i],1);rotations(o,data['a'][i],1)
 o.animation_data.action.name='166 • '+o.name
for name in ['Collector • inbound control','Tern • control','Sirocco • western edge | Sirocco','Concealed track | East','Concealed track | West','Meridian | Landing controls']:
 if name in D.objects:sync(D.objects[name])
for m in D.materials:
 if m.node_tree and fc(m.node_tree):sync(m.node_tree)
shifts=0
for o in D.objects:
 if o.animation_data:
  for d in o.animation_data.drivers:
   ex=d.driver.expression
   if re.search(r'\((2[34-6]\d\d)-frame\)',ex):
    d.driver.expression=re.sub(r'\((2[34-6]\d\d)-frame\)',lambda m:'('+str(round(warp(float(m[1]))))+'-frame)',ex)
    shifts+=1
print('shifted wing envelopes',shifts)
speed,alt,horizon=[D.objects['NJ | '+n] for n in ('Indicated speed','Height above datum','Moving horizon • bank and climb')]
for o in (speed,alt,horizon):release(o)
tilt=Matrix.Rotation(-.211,3,'X')
def mount(o,x,y,z,bank=0):
 o.location=(Vector((0,-.244,-1.181))+tilt@Vector((x,z,y)))/U
 o.rotation_mode='QUATERNION';o.rotation_quaternion=tilt.to_quaternion()@Quaternion((0,0,1),bank)
for j in [*range(0,N,6),N-1]:
 up=Euler(A[j].tolist()).to_matrix().row[2].copy()
 kmh=np.linalg.norm(Q[min(N-1,j+2)]-Q[max(0,j-2)])*21.6
 a=atan2(-up.x,up.y);dz=max(-.0089,min(.0089,.054*up.z))
 mount(horizon,-dz*sin(a),0,dz*cos(a),a)
 mount(speed,-.152,.019,-.005,radians(134-268*min(800,kmh)/800));mount(alt,.328,.019,-.014,-tau*Q[j,2]/1000)
 for o in (speed,alt,horizon):o.keyframe_insert('rotation_quaternion',frame=j+1)
 horizon.keyframe_insert('location',frame=j+1)

previous=[(m.frame,m.name,m.camera and m.camera.name) for m in s.timeline_markers]
(P/'prior_cuts.json').write_text(json.dumps(previous,ensure_ascii=False,indent=2),encoding='utf-8')
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
for sec,label in [(0,'SW • rising clear of the storm'),(11,'Over the dust'),(29,'Receiving • harvester drop'),(50,'South Gate'),(68,'Spaceport'),(98,'Four to North Fort'),(110,'North Gate'),(128,'Inside the west wall'),(141,'Turn for the palace'),(161,'Palace'),(179,'Tower close pass'),(213,'Royal approach'),(238,'Touchdown')]:
 s.timeline_markers.new(label,frame=sec*24+1)
grp=D.collections.new('166 | Point forward')
s.collection.children.link(grp)
cam=s.camera;release(cam);cam.name='166 | Paul • pilot to deck'
cam['notes']='One forward tip. Paul at centre of the back row. Local Y bank corrected. Seat turns after arrival.'
for j in range(3):
 curve(cam,'location',j,data['eyeLoc'][:,j]/U)
 curve(cam,'rotation_euler',j,data['eyeRot'][:,j])
s.camera=cam;s.frame_step=1;s.render.fps=24;s.render.fps_base=1;s.use_preview_range=False
s.frame_set(1)
assert s.camera==cam
exec((P/'disembark.py').read_text(encoding='utf-8-sig'))
s.frame_set(1)
if 'save' in sys.argv:
 route=data['p'][2:6,:2900].mean(0);route[:2320]=Q[:2320]
 exec((P/'chart166.py').read_text(encoding='utf-8-sig'),{'__file__':__file__,'positions':route})
 newChart=D.images.load(str(P/'Atlas'/'Arrakeen.png'));newChart.name='166 | Shared return to North Fort';newChart.pack()
 next(n for n in D.materials['Atlas • position and heading'].node_tree.nodes if n.type=='TEX_IMAGE').image=newChart
print('pilot',tuple(cam.matrix_world.translation),tuple(D.objects[cam['seat']].matrix_world.translation))
if 'save' in sys.argv:
 assert not dest.exists()
 bpy.context.preferences.filepaths.file_preview_type='NONE';bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True,relative_remap=True)
