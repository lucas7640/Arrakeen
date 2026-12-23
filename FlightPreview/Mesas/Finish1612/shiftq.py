import re
# What would not follow if the whole world moved sideways? Reads only.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
HERE_=Path(__file__).resolve().parent.parent/'Models1611g'
for o in s.objects:
    for q in o.modifiers:q.show_viewport=False
s.frame_set(6660)
E=D.objects.new('World shift',None);s.collection.objects.link(E);R0=[o for o in s.objects if o.parent is None and o is not E]
b4={o.name:(o.matrix_world.translation.copy(),o.visible_get()) for o in s.objects}
print('SQ root parent inverse not identity',[(o.name) for o in R0 if (o.matrix_parent_inverse-Matrix()).to_translation().length>1e-6][:10])
for o in R0:o.parent=E;o.matrix_parent_inverse=Matrix()
E.location=(125,-6116,0);bpy.context.view_layer.update();s.frame_set(6660);S=Vector((125,-6116,0));n0=0
for o in s.objects:
    if o is E:continue
    p,v=b4[o.name];d=o.matrix_world.translation-p
    if (d-S).length>.01 and (d.length>.001 or v):
        n0+=1
        if n0<40:print('SQ off',o.name,o.type,'moved',[round(q,2) for q in d],'visible',v,'parent',o.parent.name,[(c.type,getattr(c,'target',None) and c.target.name) for c in o.constraints],'hide_vp',o.hide_viewport)
print('SQ count',n0)
import collections
def drs():
    for col in(D.objects,D.materials,D.lights,D.cameras,D.meshes,D.node_groups,D.scenes,D.worlds,D.curves,D.shape_keys,D.armatures):
        for i in col:
            for idb in(i,getattr(i,'node_tree',None)):
                if idb is not None and getattr(idb,'animation_data',None):
                    for d in idb.animation_data.drivers:yield i,d
c=collections.Counter();ex={}
for i,d in drs():
    for v in d.driver.variables:
        for t in v.targets:
            k=(v.type,getattr(t,'transform_type','') if v.type=='TRANSFORMS' else re.sub(r'\d+','#',t.data_path) if not 'matrix_world' in t.data_path else t.data_path,getattr(t,'transform_space','') if v.type=='TRANSFORMS' else '');c[k]+=1;ex.setdefault(k,(i.name,d.data_path,d.driver.expression[:120],t.id and t.id.name))
for k,q in c.items():
    if 'matrix_world' in str(k) or k[0] in('TRANSFORMS','LOC_DIFF') or 'location' in str(k):print('SQ driver',k,q,ex[k])
con=collections.Counter()
for o in s.objects:
    for q in o.constraints:con[(q.type,getattr(q,'owner_space',''),getattr(q,'target_space',''))]+=1
print('SQ constraints',dict(con));p5=[]
cz=np.load(HERE_/'trace_before.npz');print('SQ cam arr',cz['C'].shape,cz['C'][:2].round(1).tolist());P=np.zeros((1,3))
cur=None;st=[]
for i,p in enumerate(P):
    if cur is None or np.linalg.norm((p-cur)[:2])>600:cur=P[min(i+6,len(P)-1)];st.append((1+24*i,cur[:2].round().tolist()))
print('SQ steps',len(st),st)
for m in D.materials:
    if m.node_tree:
        for l in m.node_tree.links:
            if l.from_node.type=='NEW_GEOMETRY' and l.from_socket.name=='Position':print('SQ pos',m.name,l.to_node.type,l.to_socket.name) if m.name[:3]!='163' else None
for g in D.node_groups:
    if g.type=='SHADER' and any(l.from_node.type=='NEW_GEOMETRY' and l.from_socket.name=='Position' for l in g.links):print('SQ group with position',g.name,g.users)
print('SQ groups GN world',[g.name for g in D.node_groups if g.type=='GEOMETRY' and any(q.type in('OBJECT_INFO','SELF_OBJECT') for q in g.nodes)][:20])