from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
from collections import Counter
W=out/'Roads129';W.mkdir(exist_ok=True)
source=out/'Arrakis_1_28_0_Solstice.blend'
DEST=out/'Arrakis_1_29_0_Crossroads.blend'
def geo(c):return [o for o in c.objects if o.type=='MESH' and not o.hide_render]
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


sys.path.insert(0,str(W/'deps'))
import shapely as g
meta=json.loads(s['Crossroads'])
def check():
 cam,f0,f1,markers,sig=snapshot()
 prior=json.loads((out/'Port127'/'solstice.json').read_text())
 assert cam==prior['camera'] and sig==prior['actions_sha256'] and prior['sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
 assert all(D.objects[n].hide_render for n in meta['retired'])
 assert len(geo(gid(443)))==3
 assert len({o.data.materials[0].name for o in geo(gid(443))})==3
 assert len({D.objects[n].data.materials[0].name for n in meta['slabs']})==1
 paths=json.loads(D.texts['Crossroads • network.json'].as_string())['paths']
 assert len(paths)==sum(len(o.data.splines) for o in gid(444).objects)==meta['paths']
 assert len([o for o in gid(410).all_objects if o.get('Dray ID')])==40
 assert sum(o.get('traders',0) for o in s.objects)==1402
 assert abs(D.objects['Solstice | Ship and lowered ramp'].rotation_euler.z+pi/2)<1e-6
 print('Checkpoint verified',sig,flush=True)
 samples=g.get_coordinates(g.segmentize([g.LineString(p['points']) for p in paths],8))
 samples=np.unique(samples,axis=0)
 trees=[];tot=0
 for o in geo(gid(443)):
  v=pts(o);t=np.empty(3*len(o.data.polygons),np.int32)
  o.data.loops.foreach_get('vertex_index',t)
  trees.append(BVHTree.FromPolygons(v.tolist(),t.reshape(-1,3)[:o['triangles']].tolist(),all_triangles=True))
  tot+=o['triangles']
 misses=[];destinations={tuple(x['point']) for x in json.loads((W/'network.json').read_text())['destinations']}
 for x,y in samples:
  if (x,y) in destinations:continue
  if not any(t.ray_cast((x,y,80),(0,0,-1),82)[0] is not None for t in trees):misses.append((x,y))
 print('MISS',len(misses),misses[:5],flush=True)
 final=meta.copy()
 final.update({'slabs':len(meta['slabs']),'retired':len(meta['retired']),'camera':cam,'timeline_markers':len(markers),'flight_actions_sha256':sig,'frames':f1,'surface_triangles':tot,'sample_count':len(samples)-len(destinations),'misses':misses,'ramp':'West','trailers':1402,'sha256':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'file':Path(D.filepath).name})
 (W/('checkpoint.json' if Path(D.filepath).stem=='Arrakis_1_29_1_Crossroads' else Path(D.filepath).stem+'.checks.json')).write_text(json.dumps(final,indent=2))
 assert not misses, 'See checkpoint.json for missing road samples'
check()
