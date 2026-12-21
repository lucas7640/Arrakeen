from pathlib import Path
import time,os,collections
W=Path(__file__).resolve().parent
root=W.parent
exec((root/'base.py').read_text(encoding='utf-8-sig'))
assert bpy.app.background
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



def dump(path,v):path.write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def stamp(*a):print(*a,flush=True)
def fingerprint(e):
 d=e.data
 buf=hashlib.sha256()
 def add(seq,n,k,t):
  v=np.empty(len(seq)*k,t);seq.foreach_get(n,v);buf.update(v.tobytes())
 add(d.vertices,'co',3,'f');add(d.polygons,'loop_total',1,'i')
 add(d.loops,'vertex_index',1,'i');add(d.polygons,'material_index',1,'i')
 add(d.polygons,'use_smooth',1,'?')
 for uv in d.uv_layers:
  buf.update(uv.name.encode());add(uv.data,'uv',2,'f')
 for a in d.color_attributes:
  buf.update((a.name+a.domain+a.data_type).encode());add(a.data,'color',4,'f')
 materials=[sl.material.name if sl.material else '' for sl in e.material_slots]
 buf.update(str(materials).encode())
 normal=np.empty(len(d.corner_normals)*3,'f');d.corner_normals.foreach_get('vector',normal)
 return dict(geometry=buf.hexdigest(),normals=hashlib.sha256(normal.tobytes()).hexdigest(),triangles=len(d.loops)-2*len(d.polygons),transform=np.array(e.matrix_world).tolist(),vertices=len(d.vertices),corners=len(d.loops))
def save(dest):
 assert not dest.exists(),dest
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
 stamp('SAVED',dest,dest.stat().st_size)

source=root/'Arrakis_1_31_4_Surveyor.blend'
dest=root/'Arrakis_1_32_0_Efficiency.blend'
assert Path(D.filepath)==source and not dest.exists()
assert hashlib.sha256(source.read_bytes()).hexdigest()=='9ffa169f7b2231152ab4686702aaab5571105a71f60656c24a88b09712a3b25c'
def cg(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
bpy.context.view_layer.update()
anim=snapshot()
dg=bpy.context.evaluated_depsgraph_get()
report=dict(original=source.name,copy=dest.name,animation=anim,initial=s.statistics(bpy.context.view_layer),groups=[],originals={})
for category,groups in [('Rook',[403,394]),('Spearpoint',[311,312,313,314,315]),('Parapet',[362])]:
 objs=[o for i in groups for o in cg(i).objects if o.type=='MESH' and not o.hide_render and [m.type for m in o.modifiers]==['BEVEL','WEIGHTED_NORMAL']]
 by=defaultdict(list)
 for o in objs:
  assert not (o.library or o.animation_data or o.vertex_groups or o.data.animation_data or o.data.shape_keys)
  assert all(m.show_viewport and m.show_render for m in o.modifiers)
  e=o.evaluated_get(dg)
  f=fingerprint(e)
  by[(f['geometry'],f['normals'])].append((o,f))
 stamp(category,len(objs),len(by))
 for batch in by.values():
  if len(batch)<2:continue
  o,f=batch[0];ev=o.evaluated_get(dg)
  d=D.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
  d.name='132 • '+category+' • '+o.data.name
  report['groups'].append(dict(family=category,mesh=d.name,placements=len(batch),triangles=f['triangles'],avoided=(len(batch)-1)*f['triangles']))
  for ob,fp in batch:
   report['originals'][ob.name]=dict(source=ob.data.name,shared=d.name,**fp)
   ob.modifiers.clear();ob.data=d
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for name,row in report['originals'].items():
 e=D.objects[name].evaluated_get(dg)
 f=fingerprint(e)
 assert all(row[k]==v for k,v in f.items()),(name,[k for k,v in f.items() if v!=row[k]])
stamp('exact matches',len(report['originals']))
report.update(avoided=sum(r['avoided'] for r in report['groups']),optimized=s.statistics(bpy.context.view_layer))
stamp('avoided',report['avoided'],report['optimized'])
assert anim==snapshot()
dump(W/'sharing.json',report)
s['Efficiency 1.32']=json.dumps(dict(source=source.name,report='Efficiency132/sharing.json',placements=len(report['originals']),shared=len(report['groups']),avoided=report['avoided']))
save(dest)
