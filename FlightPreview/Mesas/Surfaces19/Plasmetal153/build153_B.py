import bpy, json, numpy as np, math, time, hashlib, re, collections
from pathlib import Path
from mathutils import Vector
from math import *
P=Path(__file__).resolve().parent
R=P.parent.parent
U=1.5
D=bpy.data
assert bpy.app.background
city=R/'Arrakis_1_37_1_Foundation_Market.blend'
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
rot=pi/18
X=5.;Y=52+1609.344*5/U
def pos(x,y,z):return Vector((X+(x*cos(rot)-y*sin(rot))/U,Y+(y*cos(rot)+x*sin(rot))/U,z/U))
def local(p):
 x=(p[0]-X)*U;y=(p[1]-Y)*U;return (x*cos(rot)+y*sin(rot),-x*sin(rot)+y*cos(rot),p[2]*U)
def probe(x,y,z=45):
 hit,p,n,k,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),pos(x,y,z),Vector((0,0,-1)),distance=(z+15)/U)
 return [o.name,round(p.z*U,4),hue(o.material_slots[o.data.polygons[k].material_index].material) if o.type=='MESH' and 0<=k<len(o.data.polygons) and o.material_slots else None] if hit else ['none',-999,None]
exec((P/'operations_B.py').read_text('utf-8-sig'))
exec((P/'court.py').read_text('utf-8-sig'))
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def mesh_hash(me):
 h=hashlib.sha256()
 for d,key,t,i in [(me.vertices,'co','f',3),(me.edges,'vertices','i',2),(me.loops,'vertex_index','i',1),(me.polygons,'material_index','i',1)]:
  ar=np.empty(len(d)*i,t);d.foreach_get(key,ar);h.update(ar)
 return h.hexdigest()
def state():
 bpy.context.view_layer.update()
 def xform(o):
  return (hue(o.data),o.hide_render,o.hide_viewport,tuple(o.location),tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),hue(o.parent),tuple((mod.name,mod.type,hue(getattr(mod,'node_group',None))) for mod in o.modifiers),o.get('arr_seed_153'))
 def properties(b,keys):return [(b.name,tuple(getattr(b,f) for f in keys)) for b in b]
 def tree(t):
  if not t:return []
  return [(n.bl_idname,n.name,[str(i.default_value) if i.type in ('VALUE','INT','BOOLEAN','STRING') else list(i.default_value) if i.type in ('VECTOR','RGBA') else None for i in n.inputs if hasattr(i,'default_value')]) for n in t.nodes],[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links]
 return dict(objects={o.name:dig(xform(o)) for o in D.objects},blocks={me.name:mesh_hash(me) for me in D.meshes},mat={m.name:dig((list(m.diffuse_color),tree(m.node_tree))) for m in D.materials},slots={(k,i):(n,l) for k,i,n,l in inv()},other=dig((snapshot(),properties(D.cameras,['lens','clip_start','clip_end','type','shift_x','shift_y']),[(b.name,b.type,b.energy,list(b.color)) for b in D.lights],s.world.name,tree(s.world.node_tree),s.render.engine,s.render.fps,s.frame_current,s.view_settings.look,s.view_settings.exposure,s.view_settings.view_transform)))
def compare(x,y,man=None):
 a=set(e['object'] for e in man['placements'])|set(k[0] for k in man['parked'])|set(e['object'] for e in man['slots']) if man else set()
 b=set(man['added']) if man else set()
 say('compare',len(y['objects']),len(y['blocks']),len(y['mat']))
 assert y['other']==x['other'],'cameras, lighting or timeline'
 assert y['objects'].keys()==x['objects'].keys()|b, (set(y['objects'])^set(x['objects']))-b
 for k in ['objects','blocks','mat']:
  diff=[i for i,v in x[k].items() if v!=y[k].get(i) and not(k=='objects' and i in a)]
  assert not diff,(k,len(diff),diff[:9])
 sl=x['slots'].copy()
 if man:
  for e in man['slots']:sl[e['object'],e['index']]=(e['new'],e['link'])
  for n in b:sl[n,0]=(names[5],'DATA')
 delta=[(i,v,y['slots'].get(i)) for i,v in sl.items() if y['slots'].get(i)!=v]
 assert not delta and len(sl)==len(y['slots']),(len(delta),delta[:6])
 if man:
  for e in man['placements']:
   assert (D.objects[e['object']].location-Vector(e['current'])).length<.001
  for e in man['siting']:
   o=D.objects[e['palm']];q=D.objects[e['ref']]
   assert (o.location-q.location).xy.length*U<.001
   assert abs(q.location.z*U+.06)<.0001
   assert o.hide_render==q.hide_render==False
  keeper=D.objects['Water keeper • east basin 01']
  palm=D.objects['Ritual date palm • East 01']
  v=keeper.matrix_world@Vector((1.264,0,.192))
  say('Water stream, end relative to tree (m)',(v-palm.location).xy.length*U,v.z*U+.06)
  assert .58<(v-palm.location).xy.length*U<1.16 and .19<v.z*U+.06<.21
 return dict(existing_meshes=len(x['blocks']),original_materials=len(x['mat']),original_objects=len(x['objects']),result_objects=len(y['objects']),slot_checks=len(sl),cameras=len(D.cameras),flight=snapshot()[-1],marker_count=len(s.timeline_markers),camera_and_environment=y['other'])

def apply():
 assert sha(city)=='5a9ade42f495ad5bfce6ed95a65297039d4e8d82db0ee51307811b978991a384'
 assert sha(study)=='32964b9d182171f300d3c20aea374e05af64c0f0476e5579426e2193512a1098'
 op(city)
 assert not any(n in D.materials for n in names)
 with D.libraries.load(str(sample),link=False) as (a,b):
  assert all(n in a.materials for n in names[:6]);b.materials=names[:6]
 make_sites()
 for n in names:D.materials[n].use_fake_user=True
 man=gather()
 stats=collections.Counter(t['new'] for t in man['slots']);say('assignments',dict(stats))
 assert stats[names[4]]==2 and stats[names[3]]==45
 man.update(source=city.name,source_hash=sha(city),file=final.name,flight=snapshot()[-1],units=U)
 valid={e['object'] for e in man['slots']};stats=collections.Counter()
 for ob in s.objects:
  if ob.type!='MESH' or ob.hide_render:continue
  for mod in ob.modifiers:
   if mod.type!='NODES':continue
   for n in mod.node_group.nodes:
    if n.bl_idname=='GeometryNodeObjectInfo':
     q=n.inputs['Object'].default_value
     if q and q.name in valid and q.name.startswith('Module • '):stats[q.name]+=len(ob.data.vertices)
 man['ward_slots']=dict(stats)
 say('Affected instancer input points',len(stats),sum(stats.values()),'cottage points',sum(v for k,v in stats.items() if 'Cottage' in k))
 switch(man,True);layout(man)
 return man

op(city);orig=state();say('baseline done')
man=apply()
man['policy']='No construction timber in dwellings. Recesses, dye, royal finishes, spaceport and foliage preserved.'
man['assets']=names[:]
audit=compare(orig,state(),man)
say('live pass',audit)
dump('manifest_B.json',man)
save(final)
op(final)
proof=compare(orig,state(),man)
say('reloaded',proof)
assert sha(city)==man['source_hash']
dump('integrity_B.json',dict(review=proof,fingerprint=sha(final)))
restore(rd('manifest_B.json'))
undo=compare(orig,state())
say('restored',undo)
dump('integrity_B.json',dict(review=proof,fingerprint=sha(final),undo=undo,source_unchanged=True))
