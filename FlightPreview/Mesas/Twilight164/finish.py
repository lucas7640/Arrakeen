from pathlib import Path
from mathutils import Vector as V
import bpy, math, numpy as np, json, hashlib, bmesh
P=Path(__file__).resolve().parent
D=bpy.data;s=bpy.context.scene
def sha(f):
 with open(f,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def read(f):return json.loads((P/f).read_text('utf-8-sig'))
exec((Path(__file__).resolve().parent/'snapshot.py').read_text('utf8'))
study=read('Arrakis_1_6_4_Sunset-verified.json')
grip=read('sleeves-verified.json')
assert bpy.app.background and Path(D.filepath).name=='Arrakis_1_6_4b_Hex_Grips.blend'
src=Path(D.filepath);digest=sha(src)
dest=P/'Arrakis_1_6_4c_Last_Light.blend'
assert not dest.exists()
proof=snapshot()
def geo(o):
 h=hashlib.sha256()
 h.update(np.array([v.co for v in o.data.vertices],dtype=np.float32).tobytes())
 return h.hexdigest()
meshes={o.name:geo(o) for o in D.objects if o.type=='MESH' and ('Grip sleeves' in o.name or 'pilot grip' in o.name or 'Control grips' in o.name)}
assert proof[-1]==study['animation']==grip['animation']
# Let the spill cards illuminate diffuse surfaces while remaining invisible
# to camera, transparent, transmission and mirror rays.
spill=['164 | Globe • downward pool','164 | Globe • plaster bounce','164 | Cold strip • wall wash']
for name in spill:
 m=D.materials[name];tree=m.node_tree
 out=next(q for q in tree.nodes if q.type=='OUTPUT_MATERIAL')
 emit=next(q for q in tree.nodes if q.type=='EMISSION')
 path=tree.nodes.new('ShaderNodeLightPath');path.location=(-860,680)
 clear=tree.nodes.new('ShaderNodeBsdfTransparent');clear.location=(-360,385)
 clear.inputs[0].default_value=(1,1,1,1)
 choose=tree.nodes.new('ShaderNodeMixShader');choose.location=(-55,230);choose.label='Conceal the spill card'
 out.location=(215,230)
 emit.location=(-360,105)
 g=path.outputs['Is Camera Ray']
 for i,key in enumerate(('Is Glossy Ray','Is Transmission Ray')):
  gate=tree.nodes.new('ShaderNodeMath');gate.operation='MAXIMUM';gate.location=(-563+192*i,700)
  tree.links.new(g,gate.inputs[0]);tree.links.new(path.outputs[key],gate.inputs[1]);g=gate.outputs[0]
 tree.links.new(g,choose.inputs[0]);tree.links.new(emit.outputs[0],choose.inputs[1])
 tree.links.new(clear.outputs[0],choose.inputs[2]);tree.links.new(choose.outputs[0],out.inputs[0])
 assert m.cycles.emission_sampling=='FRONT'
glass={'164 | Saffron opal','164 | Warm ivory','164 | Apricot glass'}
prototype=D.collections['164 | Reusable fixtures']
def crystal(obj):
 mats=obj.data.materials
 idx=[i for i,m in enumerate(mats) if m.name in glass]
 if not idx:return 0
 mesh=obj.data;bm=bmesh.new();bm.from_mesh(mesh)
 marked=[f for f in bm.faces if f.material_index in idx]
 dead=set(v for f in marked for v in f.verts)
 assert all(f.material_index in idx for v in dead for f in v.link_faces)
 count=0
 while dead:
  seed=dead.pop();stack=[seed];points=[seed]
  while stack:
   for e in stack.pop().link_edges:
    for v in e.verts:
     if v in dead:dead.remove(v);points.append(v);stack.append(v)
  xyz=np.array([v.co for v in points])
  mat=seed.link_faces[0].material_index
  c=(xyz.max(0)+xyz.min(0))*.5
  radius=np.max(np.abs(xyz[:,0]-c[0]))
  assert .18<radius<.23
  bmesh.ops.delete(bm,geom=points,context='VERTS')
  # A 36-sided sphere with both poles seated behind the metal sockets.
  obj0=bmesh.ops.create_uvsphere(bm,u_segments=36,v_segments=20,radius=float(radius))
  bmesh.ops.translate(bm,vec=V(c),verts=obj0['verts'])
  for v in obj0['verts']:
   for f in v.link_faces:f.material_index=mat;f.smooth=True
  count+=1
 bm.normal_update();bm.to_mesh(mesh);bm.free();mesh.update()
 assert not mesh.validate()
 return count
modelCount=sum(crystal(ob) for ob in prototype.objects)
assert modelCount==5
# The two card lights carry the real throw, so allow a softer amber limb on the glass itself.
for name in glass:
 m=D.materials[name];t=m.node_tree
 e=next(x for x in t.nodes if x.type=='EMISSION')
 e.location=(-200,0)
 edge=t.nodes.new('ShaderNodeLayerWeight');edge.location=(-706,-120)
 edge.inputs['Blend'].default_value=.50
 falloff=t.nodes.new('ShaderNodeMapRange');falloff.location=(-465,-90);falloff.label='Round opal edge'
 power=e.inputs[1].default_value
 for j,value in enumerate([0.,1.,power*.90,power*.24],1):falloff.inputs[j].default_value=value
 t.links.new(edge.outputs['Facing'],falloff.inputs[0]);t.links.new(falloff.outputs[0],e.inputs[1])
s['164c | revision']='Six-sided control sleeves, circular actuators, round glowglobes, hidden lighting cards.'
bpy.context.preferences.filepaths.file_preview_type='NONE'
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True,copy=True)
bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
s=bpy.context.scene
assert snapshot()==proof and sha(src)==digest
assert all(geo(D.objects[n])==h for n,h in meshes.items())
assert all(D.materials[n].node_tree.nodes.get('Transparent BSDF') for n in spill)
assert len(s.timeline_markers)==38
assert all(o.light_linking.receiver_collection for o in D.collections['164 | Flight deck • low light kit'].objects if o.type=='LIGHT')
instances=read('instances.json');found={}
for rec in bpy.context.evaluated_depsgraph_get().object_instances:
 if rec.is_instance and rec.parent and rec.parent.name in instances:
  k=rec.parent.name;found[k]=found.get(k,0)+1
assert found==instances
assert sha(P.parent/'Arrakis_1_5_8_Harkonnen_Blocks.blend')==study['verified_city']
assert sha(P.parent/'Sightline160/Arrakis_1_6_0_Sightline_Test.blend')==study['verified_copy']
results=dict(file=dest.name,sha256=sha(dest),markers=len(s.timeline_markers),proof=proof[-1],geometry_hashes=meshes,globes_prototypes=modelCount,hidden_emitter_materials=spill,city=study['city'],instances=sum(found.values()))
(P/'final-check.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),'utf-8')
print('FINAL VERIFIED',results['file'],len(s.timeline_markers),len(meshes),sum(found.values()))
