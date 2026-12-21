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

s.frame_set(1)
assert snapshot()[-1]=="f0886962deaf1a3df45ba2cf83f19e4c4ca00666ffe9d21860511cbac80982b6"
def label(o):return o.users_collection[0].name if o.users_collection else '-'
def xyz(o):
 a=np.array([unit(o.matrix_world@Vector(v)) for v in o.bound_box])
 return np.r_[a.min(0),a.max(0)]
def cg(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def save(dest):
 assert not dest.exists(),dest
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
 stamp('SAVED',dest,dest.stat().st_size)

import bmesh
from mathutils import Matrix
assert Path(D.filepath)==root/'Arrakis_1_32_1_Efficiency_Fleet.blend'
dest=root/'Arrakis_1_32_4_Efficiency_Route.blend'
assert not dest.exists()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()=='5d43e114f8e3e340b5ac5488b438e121071d2ad4b0baf6baa0db4c8a36c88997'
S=np.load(W/'schedule.npz')
state=S['state'];E=S['eligible'];idx=S['idx'];G=np.load(W/'inventory.npz')
refs=G['refs'][idx];tr=G['transforms'][idx]
O=json.loads((W/'inventory.json').read_text('utf8'))
cuts=json.loads((W/'cuts_report.json').read_text('utf8'))
orig=snapshot()
orig_stats=s.statistics(bpy.context.view_layer)
s['Route detail']=True
s.id_properties_ui('Route detail').update(default=True,description='Optimized for the approved 1080p camera cuts. Turn off for free views, edits, close-ups or other cameras.')
catalog=group('454 | Efficiency • distant shapes')
def proxy(source):
 # Four square rings for the hem, belt, wrap and hood, in meters.
 verts=[(x*a/U,(y*b+dy)/U,z/U) for z,a,b,dy in [(0,.207,.165,0),(1.12,.217,.131,.004),(1.44,.201,.141,0),(1.78,.088,.105,.035)] for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 faces=[[3,2,1,0]];matids=[0]
 for row in range(3):
  for j in range(4):
   a=row*4+j;b=row*4+(j+1)%4
   faces.append([a,b,b+4,a+4]);matids.append(1 if row==1 else 0)
 faces.append([12,13,14,15]);matids.append(0)
 m=mesh(catalog,'Route • '+source.name,verts,faces,source.material_slots[0].material,local=True)
 m.data.materials.append(source.material_slots[1].material)
 m.data.polygons.foreach_set('material_index',np.array(matids,'i'))
 m.hide_render=True;m.hide_set(True);m.data.update()
 return m

def tri(d):return len(d.loops)-2*len(d.polygons)
def distant(source,market):
 # Only remove small disconnected pieces. Never simplify the retained hulls or their shading.
 d=source.data.copy()
 bm=bmesh.new();bm.from_mesh(d)
 bm.verts.ensure_lookup_table()
 v=np.array([tuple(a.co) for a in bm.verts])
 limit=np.linalg.norm(np.ptp(v,axis=0))/(21 if market else 33)
 gone=[]
 for seed in bm.verts:
  if seed.tag:continue
  seed.tag=True;part=[seed]
  for a in part:
   for edge in a.link_edges:
    u=edge.other_vert(a)
    if not u.tag:u.tag=True;part.append(u)
  if np.linalg.norm(np.ptp(v[[x.index for x in part]],axis=0))<limit:gone.extend(part)
 if len(gone)<len(v) and gone:bmesh.ops.delete(bm,geom=gone,context='VERTS')
 bm.to_mesh(d);bm.free();d.update()
 assert 0<tri(d)<=tri(source.data)
 o=source.copy();o.data=d;o.name='Route • '+source.name
 catalog.objects.link(o);o.hide_render=True;o.hide_set(True)
 return o
# A single clock for every point layer. Evaluate the maximum over the entire shot, changing levels only at cuts.
logic=D.node_groups.new('Efficiency | Camera cut schedule','GeometryNodeTree')
logic.interface.new_socket(name='Full',in_out='OUTPUT',socket_type='NodeSocketBool')
logic.interface.new_socket(name='Distant',in_out='OUTPUT',socket_type='NodeSocketBool')
def node(tree,typ,x,y):
 q=tree.nodes.new(typ);q.location=(x,y);return q
link=logic.links.new
f=node(logic,'GeometryNodeInputSceneTime',-2350,250)
parts=[]
for i,c in enumerate(cuts[1:]):
 q=node(logic,'ShaderNodeMath',-2050,250-i*210)
 q.operation='GREATER_THAN';q.inputs[1].default_value=c['start']-.5
 link(f.outputs['Frame'],q.inputs[0]);q.label='Cut %02d'%c['cut'];parts.append(q.outputs[0])
x=-1800
while len(parts)>1:
 new=[]
 for i in range(0,len(parts),2):
  if i==len(parts)-1:new.append(parts[i]);continue
  q=node(logic,'ShaderNodeMath',x,240-210*i);q.operation='ADD'
  for n in (0,1):link(parts[i+n],q.inputs[n])
  new.append(q.outputs[0])
 parts=new;x+=185
pick=node(logic,'GeometryNodeIndexSwitch',-550,260)
pick.data_type='STRING'
while len(pick.index_switch_items)<len(cuts):pick.index_switch_items.new()
key=lambda i:'route.cut_%02d'%(i+1)
for i in range(38):pick.inputs[i+1].default_value=key(i)
link(parts[0],pick.inputs[0])
att=node(logic,'GeometryNodeInputNamedAttribute',-300,250);att.data_type='INT'
link(pick.outputs[0],att.inputs['Name'])
sw=node(logic,'GeometryNodeSwitch',-50,230);sw.input_type='INT'
sw.inputs['False'].default_value=2
link(att.outputs['Attribute'],sw.inputs['True'])
dr=sw.inputs['Switch'].driver_add('default_value').driver;dr.type='AVERAGE'
v=dr.variables.new();v.name='enabled';v.type='SINGLE_PROP';v.targets[0].id_type='SCENE';v.targets[0].id=s;v.targets[0].data_path='["Route detail"]'
outp=node(logic,'NodeGroupOutput',405,280)
for i in range(2):
 q=node(logic,'ShaderNodeMath',170,255-i*205);q.operation='COMPARE'
 link(sw.outputs[0],q.inputs[0]);q.inputs[1].default_value=2-i;q.inputs[2].default_value=.05
 link(q.outputs[0],outp.inputs[i])
groups={};shapes={};details=[];t=time.time();mismatch=0
for u in np.unique(refs[E,0]):
 info=O['objects'][u];p=D.objects[info['name']]
 assert p.data.users==1 and len(p.modifiers)==1
 ind=np.flatnonzero((refs[:,0]==u)&E)
 assert len(ind)==len(p.data.vertices)
 vtx=np.empty(len(ind)*3,'f');p.data.vertices.foreach_get('co',vtx)
 mt=np.array(p.matrix_world);posn=vtx.reshape(-1,3)@mt[:3,:3].T+mt[:3,3]
 err=np.max(np.abs(posn-tr[ind,:,3]))
 if err>.006:stamp('MISMATCH',p.name,err,posn[0],tr[ind[0],:,3])
 assert err<.006
 mismatch=max(mismatch,float(err))
 for i in range(38):
  a=p.data.attributes.new(key(i),'INT','POINT')
  a.data.foreach_set('value',state[i,ind].astype('i'))
 p.data.update()
 ng=p.modifiers[0].node_group
 if ng not in groups:
  g=ng.copy();g.name='1.32 • '+ng.name;groups[ng]=g
  N=g.nodes;L=g.links.new
  full=next(v for v in N if v.bl_idname=='GeometryNodeInstanceOnPoints')
  src=next(v for v in N if v.bl_idname=='GeometryNodeObjectInfo')
  origin=src.inputs['Object'].default_value
  assert not full.inputs['Selection'].is_linked and full.inputs['Selection'].default_value
  if origin not in shapes:
   crowd=info['c'].startswith('102 |')
   reduced=proxy(origin) if crowd else distant(origin,info['c'].startswith('442 |'))
   shapes[origin]=reduced
   details.append(dict(full=origin.name,proxy=reduced.name,original=tri(origin.data),low=tri(reduced.data)))
  source=node(g,'GeometryNodeObjectInfo',-300,930)
  source.inputs['Object'].default_value=shapes[origin];source.inputs['As Instance'].default_value=True
  source.transform_space=src.transform_space
  gates=node(g,'GeometryNodeGroup',-240,465);gates.node_tree=logic
  L(gates.outputs[0],full.inputs['Selection'])
  lite=node(g,'GeometryNodeInstanceOnPoints',110,730)
  for n in ('Points','Scale','Rotation'):L(full.inputs[n].links[0].from_socket,lite.inputs[n])
  L(gates.outputs[1],lite.inputs['Selection']);L(source.outputs[0 if source.outputs[0].name=='Geometry' else 'Geometry'],lite.inputs['Instance'])
  end=next(v for v in N if v.bl_idname=='NodeGroupOutput')
  join=node(g,'GeometryNodeJoinGeometry',400,350)
  L(full.outputs[0],join.inputs[0]);L(lite.outputs[0],join.inputs[0])
  end.location=(625,350);L(join.outputs[0],end.inputs[0])
 p.modifiers[0].node_group=groups[ng]
stamp('built',len(groups),len(shapes),'elapsed',time.time()-t,'transform deviation',mismatch)
stamp('variants',sum(a['original'] for a in details),sum(a['low'] for a in details))
assert snapshot()==orig
def counts(f,on=True):
 s.frame_set(f)
 bpy.context.view_layer.update()
 pg=set(D.objects[O['objects'][i]['name']] for i in np.unique(refs[E,0]))
 out=[0,0]
 for it in bpy.context.evaluated_depsgraph_get().object_instances:
  if it.is_instance and it.parent.original in pg:out[int(it.object.original.name.startswith('Route • '))]+=1
 gi=next(u for u,c in enumerate(cuts) if c['end']>=f)
 exp=[int(np.sum(state[gi,E]==x)) for x in (2,1)] if on else [int(E.sum()),0]
 stamp(f,out,exp,flush=True) if False else stamp(f,out,exp)
 assert out==exp,(out,exp)
def toggle(enabled):
 s['Route detail']=enabled;s.update_tag();bpy.context.view_layer.update()

counts(1);counts(1824);counts(4560);counts(4561);counts(5702)
toggle(False);counts(1,False)
toggle(True);counts(1)
assert snapshot()==orig
dump(W/'variants.json',dict(meshes=details,max_point_error_BU=mismatch,sets=len(groups),base=orig_stats))
s['Efficiency 1.32 route']=json.dumps(dict(base=Path(D.filepath).name,source='Efficiency132Route/schedule.npz',coverage=int(E.sum()),cuts=38))
save(dest)
