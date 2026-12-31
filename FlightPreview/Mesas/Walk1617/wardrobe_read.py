# rest shapes and bone weights of everything Hayt wears (reads only; with a second argument also saves the clothes as a small file of their own). -- OUT.npz [OUT.blend]
import bpy,sys,numpy as np
from pathlib import Path
D=bpy.data;a=sys.argv[sys.argv.index('--')+1:];R=D.objects['Hayt 1.6.2 rig'];iv=np.linalg.inv(np.array(R.matrix_world));vl=bpy.context.view_layer
def curves(x):
    q=x.animation_data
    return {} if not q or not q.action else {(f.data_path,f.array_index):f for l in q.action.layers for st in l.strips for c in st.channelbags if c.slot_handle==q.action_slot.handle for f in c.fcurves}
def shown(o):
    c=curves(o).get(('hide_render',0));return not(bool(c.evaluate(6560)>.5) if c else o.hide_render)
on=set()
def walk(lc,dead):
    dead=dead or lc.exclude or lc.collection.hide_render
    if not dead:on.update(o.name for o in lc.collection.objects)
    for q in lc.children:walk(q,dead)
walk(vl.layer_collection,False);L=[o for o in D.objects if (o.parent==R or any(m.type=='ARMATURE' and m.object==R for m in o.modifiers)) and o.name in on and shown(o)]
out={'bones':np.array([b.name for b in R.data.bones]),'par':np.array([b.parent.name if b.parent else '' for b in R.data.bones]),'B0':np.array([np.array(b.matrix_local) for b in R.data.bones]),'rigM':np.array(R.matrix_basis),'rigW':np.array(R.matrix_world)}
N=[]
for o in L:
    if o.type!='MESH':print('W curves',o.name,o.type,o.parent_type,o.parent_bone,[(m.name,m.type) for m in o.modifiers]);continue
    n=len(o.data.vertices);v=np.empty(n*3);o.data.vertices.foreach_get('co',v);M=iv@np.array(o.matrix_world);v=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*1.5
    if o.data.shape_keys:print('W keys',o.name,[k.name for k in o.data.shape_keys.key_blocks][:6],len(o.data.shape_keys.key_blocks))
    t=np.empty(len(o.data.loop_triangles)*3,'i') if (o.data.calc_loop_triangles() or True) else 0;o.data.loop_triangles.foreach_get('vertices',t);G=[g.name for g in o.vertex_groups];r=[(q.index,g.group,g.weight) for q in o.data.vertices for g in q.groups if g.weight>1e-4];N.append(o.name);k=str(len(N)-1);out['v'+k]=v;out['t'+k]=t.reshape(-1,3);out['g'+k]=np.array(G);out['w'+k]=np.array(r,'f').reshape(-1,3)
out['names']=np.array(N);np.savez(a[0],**out);print('W parts',len(N),'curves',len(L)-len(N))
if len(a)>1:
    p=Path(a[1]);assert not p.exists(),'never overwrite'
    keep={o for o in L if o.type=='MESH' and not o.name.startswith('1.6.11g')}|{R};R.animation_data_clear()
    for o in keep:o.animation_data_clear()
    bpy.data.libraries.write(str(p),keep,fake_user=True,compress=True);print('W saved',p.stat().st_size>>20,'MB')
