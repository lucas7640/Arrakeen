from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
W=out/'Transit126';W.mkdir(exist_ok=True)
source=out/'Arrakis_1_25_2_Cinder.blend'
DEST=out/'Arrakis_1_26_0_Transit.blend'
DRAY=out/'Fleet116/Transport/Dray_v07_color.blend'
def verify():
 assert Path(D.filepath)==source
 assert hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((out/'Cinder125/verification.json').read_text())['sha256']
def geo(c):return [o for o in c.all_objects if o.type=='MESH' and not o.hide_render]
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

from mathutils import Matrix
import json
def digest():
 s=bpy.context.scene
 old={}
 for o in s.objects:
  if o.type!='MESH': continue
  values=np.empty(3*len(o.data.vertices),np.float32)
  o.data.vertices.foreach_get('co',values)
  old[o.name]=[hashlib.sha256(values.tobytes()).hexdigest(),np.array(o.matrix_world).round(5).tolist(),o.hide_render,len(o.data.polygons)]
 return old
def count(i):
 return sum(len(o.data.vertices) for c in bpy.data.collections if c.name.startswith(str(i)+' |') for o in c.objects if o.type=='MESH')



def test(path,port):
 global s
 bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
 s=bpy.context.scene
 d=digest()
 assert snapshot()==base
 report={'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'inherited_animation_sha256':base[-1],'actions':len(D.actions),'camera':base[0],'markers':len(base[3])}
 allowed=set(json.loads(s['High Harbour'])['modified']) if port else set()
 changed={n for n in first if d.get(n)!=first[n]}
 assert changed==allowed,(changed-allowed,allowed-changed)
 assert all(o.name.startswith(('Octagon • passenger field','Guild • great landing grounds','Guild | ')) for o in geo(gid(324))+geo(gid(326))+geo(gid(53)) if o.name in changed)
 print('original',len(first),'updated',len(changed),'new meshes',len(d)-len(first),flush=True)
 report.update(modified_baseline_meshes=sorted(changed),unchanged_baseline_meshes=len(first)-len(changed))
 rows=json.loads(s['Transit placements'])
 assert rows==json.loads((W/'placements.json').read_text())
 vehicles=geo(gid(410))
 assert len(vehicles)==241 and len(set(o.data for o in vehicles))==13
 assert all(o.data.name.startswith('Dray v07 | ') and not o.data.library for o in vehicles)
 roots=[o for o in gid(410).all_objects if o.get('Dray ID')]
 assert sorted(o['Dray ID'] for o in roots)==list(range(1,41))
 for o in roots:
  i=o['Dray ID'];r=rows[i-1]
  assert np.allclose(unit(o.matrix_world.translation),[r['x'],r['y'],r['z']],atol=.002,rtol=0)
  assert abs(o.rotation_euler.z-r['heading'])<.0001 and o['livery']==r['livery']
  assert len(o.children)==6+(i==1)
  assert all(np.allclose(k.matrix_world.to_scale(),[1,1,1]) for k in o.children)
  assert sum('Boarding stairs' in k.data.name for k in o.children)==int(i==1)
 report['Drays']={lv:sum(o['livery']==lv for o in roots) for lv in ['civic','service','royal']}
 report['Dray_src_sha256']=hashlib.sha256(DRAY.read_bytes()).hexdigest()
 assert report['Dray_src_sha256']=='48e9a578cb08b480fd28ec4256d36f550325ebe2014ab8997b43a7e9c678489d'
 def trajectory(name):
  ad=D.objects[name].animation_data
  fc=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
  curves={f.array_index:f for f in fc if f.data_path=='location'}
  return (np.array([[curves[k].evaluate(j) for k in range(3)] for j in range(1,s.frame_end+1)])-[X,Y,0])*U

 tracks=np.load(out/'Wards123/tracks.npy')
 names=['Passage | Airframe','Return | Duncan']+['Return | Escort '+str(i) for i in range(1,5)]
 assert np.allclose(tracks,np.array([trajectory(n) for n in names]),rtol=0,atol=.002)
 assert tracks[:,:,2].min()>15 and all(pts(o)[:,2].max()<8 for o in vehicles)
 report['flight']={'paths':len(tracks),'frames':len(tracks[0]),'Dray_clearance_vertical_m':round(float(tracks[:,:,2].min()-max(pts(o)[:,2].max() for o in vehicles)),2)}
 if port:
  a=json.loads(s['High Harbour'])
  assert len(a['docks'])==8
  assert all(d[o.name]==transit[o.name] for o in vehicles)
  assert all(d[o.name]==transit[o.name] for k in (99,325,351,352,353) for o in geo(gid(k)))
  for o in geo(gid(53)):
   if 'Basalt' in o.name:assert abs(pts(o)[:,2].min()-105.74)<.01
  arch=geo(gid(420))
  ext=np.vstack([pts(o) for o in arch]+[pts(D.objects[n]) for n in changed])
  print('Bounds',extent(ext))
  lo,hi=ext.min(0),ext.max(0)
  p=np.minimum(tracks[:,1:],tracks[:,:-1]);q=np.maximum(tracks[:,1:],tracks[:,:-1])
  ids=np.all((q[:,:,:2]>lo[:2]-14.6)&(p[:,:,:2]<hi[:2]+14.6),axis=2)
  gap=float(p[:,:,2][ids].min()-hi[2]-6.5)
  assert gap>30
  report['flight']['port_vertical_margin_m_after_buffer']=round(gap,2)
  report['port']={'bbox':extent(ext),'docks':a['docks'],'preserved_egg':True,'preserved_center_Guild_pad':True}
  for k,rise in [(324,72),(326,104)]:
   for o in geo(gid(k)):
    A=pts(o);B=baseline_decks[o.name];delta=A-B
    assert abs(delta[:,:2]).max()<.002
    assert np.logical_or(abs(delta[:,2]-rise)<.002,abs(delta[:,2])<.002).all()
    if k==326:assert abs(delta[abs(B[:,0]-5185)<350,2]).max()<.002
  # clearance test from the unaltered animated carrier and final deck, including the flanking elevated piers
  s.frame_set(5600)
  mer=np.vstack([pts(o) for o in D.objects['Meridian | Landing controls'].children_recursive if o.type=='MESH' and not o.hide_render])
  print('meridian',extent(mer),flush=True)
  assert mer[:,0].min()>4840 and mer[:,0].max()<5530
  report['port']['carrier_frame_5600']=extent(mer)
  s.frame_set(1)
 print('Flight and Drays',report['flight'],report['Drays'],flush=True)
 (out/('Port127' if port else 'Transit126')/'verification.json').write_text(json.dumps(report,indent=2))
 return d
verify()
base=snapshot();first=digest()
baseline_decks={o.name:pts(o) for k in (324,326) for o in geo(gid(k))}
transit=test(DEST,False)
portfile=out/'Arrakis_1_27_0_High_Harbour.blend'
if portfile.exists():test(portfile,True)
verify_source=hashlib.sha256(source.read_bytes()).hexdigest()
assert verify_source==json.loads((out/'Cinder125/verification.json').read_text())['sha256']
print('OK')
