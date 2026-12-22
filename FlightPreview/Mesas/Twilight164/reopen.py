import bpy,hashlib,json
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
M=p.parent
D=bpy.data;s=bpy.context.scene
def rd(path):return json.loads(path.read_text('utf8'))
def sha(path):
 with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
exec((Path(__file__).resolve().parent/'snapshot.py').read_text('utf8'))
survey=rd(M/'Sightline160/survey.json')
assert sha(M/'Arrakis_1_5_8_Harkonnen_Blocks.blend')==survey['master']
assert sha(M/'Sightline160/Arrakis_1_6_0_Sightline_Test.blend')==survey['file']
assert json.loads(json.dumps(snapshot()))==survey['animation']
q=rd(M/'Light163/material-map.json')
old=rd(M/'Light163/mats.json')
for row in q:
 assert row['replacement'] in D.materials,row['replacement']
 assert row['original'] in old,row['original']
assert all((m.node_tree and m.node_tree.nodes) for m in (D.materials[r['replacement']] for r in q))
assert D.objects['163 | Suspended dust'].active_material.name=='163 | Windborne mineral dust'
assert s.render.use_persistent_data and s.render.use_motion_blur and s.cycles.samples==128
assert s.render.resolution_x==1920 and s.render.resolution_y==1080 and s.render.resolution_percentage==100
links=[bpy.path.abspath(l.filepath) for l in D.libraries]
assert all(Path(n).is_file() for n in links)
obs=rd(M/'Light163/obs.json')
missing=[x for x in obs if x not in D.objects]
assert not missing,(len(missing),missing[:12])
for n,d in obs.items():
 o=D.objects[n]
 if o.type=='MESH':assert len(o.data.vertices)==d[4],n
rig=D.collections['164 | Flight deck • low light kit']
assert all(o.parent.name=='Kestrel | Camera follower' for o in rig.objects)
inst=rd(p/'instances.json')
assert len(D.objects)==len(obs)+1+len(rig.objects)+len(inst)+6,(len(D.objects),len(obs),len(inst))
assert all('Review lens' not in o.name for o in D.objects)
assert len([o for o in rig.objects if o.type=='LIGHT' and o.light_linking.receiver_collection is not None])==8
found={}
for e in bpy.context.evaluated_depsgraph_get().object_instances:
 if e.is_instance and e.parent is not None and e.parent.name in inst:
  n=e.parent.name;found[n]=found.get(n,0)+1
assert inst==found,found
cir=rd(p/'circuits.json')
assert sum(found.values())==cir['cold_fixtures']+cir['warm_globes']-cir['standing_pairs']
assert all(D.objects[n].data.attributes.get('Scale') and D.objects[n].data.attributes.get('Rotation') for n in inst)
assert len([n for n in D.objects if n.name.startswith('Old city |') and n.get('Raised housing',-1)==0])==286
assert all(D.materials[x['replacement']].node_tree for x in q)
print('Verified city lights',sum(found.values()),'placements',len(inst),'batches')
env=json.loads(s['164 | Sky'])
assert s.compositing_node_group and len(rig.objects)==11
for k,v in env['cabin'].items():assert abs(v-D.lights['164 | '+k].energy)<.0001
for o in rig.objects:
 if o.type=='MESH':
  assert len(o.data.polygons)>0
  assert not o.data.validate(verbose=True)
assert len(s.timeline_markers)==38
print('Verified pilot assembly',len(rig.objects))
dump=dict(material_edits=len(q),original_objects=len(obs),added=[x.name for x in D.objects if x.name not in obs],markers=len(s.timeline_markers),animation=snapshot()[-1],verified_copy=survey['file'],verified_city=survey['master'],lights=env,libraries=links,fixtures=sum(found.values()),city=json.loads(s['164 | City lighting']))
print('Verified',dump)
(p/(Path(D.filepath).stem+'-verified.json')).write_text(json.dumps(dump,indent=1,ensure_ascii=False),'utf8')
