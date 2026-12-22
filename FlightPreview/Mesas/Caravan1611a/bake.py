from pathlib import Path
import bpy,sys,json,numpy as np,math,time
from math import *
from mathutils import Vector,Matrix,Euler,Quaternion
P=Path(__file__).parent
exec((P.parent/'Sirocco167c'/'common.py').read_text(encoding='utf-8-sig'))

import hashlib
def read(n):return json.loads((P/(n+'.json')).read_text('utf8'))
def dump(n,doc):(P/(n+'.json')).write_text(json.dumps(doc,indent=2,ensure_ascii=False),encoding='utf8')
out='Arrakis_1_6_11a_Caravan'
source='Arrakis_1_6_10i_Vesper'
verify='check' in args
assert Path(D.filepath).stem==(out if verify else source)
origin=np.array([7.5,8124.72,0])
def fc(o):
 a=o.animation_data
 if not a or not a.action:return []
 return a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
def fingerprint(o):
 rec=[]
 for f in fc(o):
  t=np.empty(len(f.keyframe_points)*2,'f')
  f.keyframe_points.foreach_get('co',t)
  rec.append((f.data_path,f.array_index,hashlib.sha256(t.tobytes()).hexdigest()))
 return hashlib.sha256(repr(sorted(rec)).encode()).hexdigest()
def guard():
 objs=[pov,cam,cam.data,follow,D.objects['Return | Duncan']]+[D.objects['Return | Escort '+str(i)] for i in range(1,5)]
 return dict(flight={o.name:fingerprint(o)for o in objs},
    camera=s.camera.name,timeline=[s.frame_start,s.frame_end,s.render.fps,s.render.fps_base],
    counts=[len(s.objects),len(D.materials),len(D.meshes)],
    markers=sorted([[m.frame,m.name] for m in s.timeline_markers]),
    roads=[fingerprint(o) for o in s.objects if o.get('road type')])
s.frame_set(1)
before=guard()
assert before['timeline']==[1,6672,24,1.0]
roots={o['Dray ID']:o for o in s.objects if o.get('Dray ID')}
assert sorted(roots)==list(range(1,41))
posed=np.load(P/'poses.npz')
meta=read('routes')
base=read('fleet')
assert not fc(roots[1]) and len(roots[1].children)==7
assert np.abs(np.array(roots[1].matrix_world)-base["1"]["matrix"]).max()<.0002
assert next(t for t in D.texts if 'Crossroads' in t.name and 'network.json' in t.name).as_string()==(P/'network.json').read_text('utf8')
def parent(o):
 if not o.parent:return np.zeros(3)
 assert not fc(o.parent) and not o.parent.constraints
 M=np.asarray(o.parent.matrix_world@o.matrix_parent_inverse)
 assert np.max(np.abs(M[:3,:3]-np.eye(3)))<1e-6
 return M[:3,3].copy()
def writecurve(o,key,j,y):
 # Shape-preserving Hermite handles. Local slopes in Blender units/frame.
 ix=np.unique(np.r_[np.arange(0,len(y),6),len(y)-1])
 x=ix+1
 v=y[ix];dv=np.gradient(y)[ix]
 o.keyframe_insert(data_path=key,index=j,frame=1,group='Caravan | lane and suspension')
 f=next(f for f in fc(o) if f.data_path==key and f.array_index==j)
 pts=f.keyframe_points
 pts.add(len(ix)-1)
 for q in pts:
  q.interpolation='BEZIER';q.handle_left_type='FREE';q.handle_right_type='FREE'
 for field,dx in [('co',0.),('handle_left',-np.r_[6,np.diff(ix)]/3),('handle_right',np.r_[np.diff(ix),6]/3)]:
  pts.foreach_set(field,np.column_stack([x+dx,v+dv*dx]).astype('f').ravel())
 f.extrapolation='CONSTANT';f.update()
def access(o):
 assert not o.constraints and o.rotation_mode=='XYZ' and len(o.children)==6
 assert max(abs(x-1) for x in o.scale)<1e-6
 assert all(not c.animation_data and c.type=='MESH' for c in o.children)
 return parent(o)
if not verify:
 assert not (P/(out+'.blend')).exists()
 assert len(read('precheck')['motion'])==39
 dump('protected',before)
 note=['ARRAKEEN    /    1.6.11a    /    CARAVAN','','Source    Vesper 1.6.10i','Scene    24 fps, frames 1–6672','','The passenger Dray 01 remains at the concourse with the stairs deployed.','The 39 transports on duty have native actions. The route follows the main','avenues and spaceport access lanes. No external path cache or handler is used.','Select the Dray root in the Outliner to edit its action. Positive local X is forward.','The original Transit placements register describes the parked Vesper layout.','The first-frame dispatch positions are stored in Caravan | dispatch.json.','','Look at 1350 around South Gate, 1699 around the terminal and 3562 for','opposing traffic along the market approach. Review in Solid view with overlays off.','','Dray     Service        Run (m)    Timed junction stops']
 dispatch={}
 for i in range(2,41):
  o=roots[i];offset=access(o)
  assert o.animation_data is None
  data=posed[str(i)].copy()
  data[:,:3]=(data[:,:3]+origin)/U-offset
  for j,v in enumerate(data.T):
   writecurve(o,'location' if j<3 else 'rotation_euler',j%3,v)
  action=o.animation_data.action
  action.name='Caravan | %02d | '%i+o.name.split(' | ')[1]
  rec=meta[str(i)];checks=read('precheck')['motion'][str(i)]
  o['Traffic | run m']=checks['metres']
  o['Traffic | stops']=len(rec['waits'])
  o['Traffic | top m/s']=checks['speedMax']
  o['Traffic | starting district']=o.name.split(' | ')[1]
  note.append('%02d       %-12s   %6.1f         %d'%(i,o['livery'],checks['metres'],len(rec['waits'])))
  dispatch[i]=dict(root=o.name,action=action.name,dispatch_metres=posed[str(i)][0].tolist(),original=base[str(i)]['start'],stops_m=rec['waits'],junctions_m=rec['crossings'])
 for name,t in [('Caravan | Read me','\n'.join(note)),('Caravan | dispatch.json',json.dumps(dispatch,indent=2,ensure_ascii=False))]:
  ob=D.texts.new(name);ob.write(t);ob.use_fake_user=True
 s['Caravan 1.6.11a']='39 active Drays / 01 boarding / 24 fps / see Caravan | Read me'
 assert guard()==before
 print('39 native actions. No flight or topology changes.',flush=True)
 save(out)
else:
 orig=read('protected')
 dump("guardAfter",before)
 for k in before:
  if orig[k]!=before[k]:print("DIFF",k,str(orig[k])[:500],str(before[k])[:500],flush=True)
 assert orig['flight']==before['flight'] and orig['timeline']==before['timeline'] and orig['camera']==before['camera'] and orig['markers']==before['markers'] and orig['roads']==before['roads']
 frames=range(1,6673)
 a={};errs=[]
 for i in range(2,41):
  o=roots[i];offset=access(o)
  assert o.animation_data.action.name.startswith('Caravan |')
  data=np.zeros((6672,6))
  assert len(fc(o))==6
  for f in fc(o):
   j=f.array_index+(0 if f.data_path=='location' else 3)
   data[:,j]=np.fromiter((f.evaluate(fr) for fr in frames),float,count=6672)
  data[:,:3]=(data[:,:3]+offset)*U-origin
  a[str(i)]=data
  e=np.abs(data-posed[str(i)])
  errs.append([np.linalg.norm(e[:,:3],axis=1).max(),e[:,3:].max()])
 errors=np.array(errs).max(0)
 print('All action error (m, rad)',errors,flush=True)
 assert errors[0]<.011 and errors[1]<.004
 np.savez_compressed(P/'evaluated.npz',**a)
 worlderr=0.
 for fr in [1,400,1297,1351,1625,1699,2242,3024,3562,3851,4318,5248,5760,6143,6672]:
  s.frame_set(fr)
  for i,o in roots.items():
   if i==1:
    assert np.abs(np.array(o.matrix_world)-base["1"]["matrix"]).max()<.0002
    continue
   t=a[str(i)][fr-1];w=np.array(o.matrix_world)
   worlderr=max(worlderr,np.max(abs(w[:3,3]*U-origin-t[:3])),np.max(abs(w[:3,:3]-np.array(Euler(tuple(t[3:]),'XYZ').to_matrix()))))
   assert all(np.linalg.norm(np.array(c.matrix_world.translation)-w[:3,3])<.004 for c in o.children)
 print('Hierarchy at 15 frames. Max component error',worlderr,flush=True)
 assert worlderr<.004
 dump('reload',dict(checkedTimeline=6672,roots=39,parked=1,positionErrorMetres=errors[0],orientationErrorRadians=errors[1],evaluatedWorldTransformSamples=600,maxWorldComponentError=worlderr,protected=before))
 print('Reopened checks complete.',flush=True)
