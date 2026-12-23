# What a file holds: collections, objects, sizes, triangles, parents, modifiers. Read only.
import bpy,sys,collections,numpy as np
from pathlib import Path
D=bpy.data;s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];print('INV FILE',Path(D.filepath).name,'unit',s.unit_settings.scale_length,'frame',s.frame_current,'packed images',sum(1 for i in D.images if i.packed_file),'of',len(D.images))
def tri(o):return len(o.data.loops)-2*len(o.data.polygons) if o.type=='MESH' else 0
def tree(c,d=0):
    ob=list(c.objects)
    if ob:print('INV '+'  '*d+c.name,'| objects',len(ob),'tris',sum(map(tri,ob)),'hidden',c.hide_render,collections.Counter(o.type for o in ob).most_common(4))
    for k in c.children:tree(k,d+1)
if 'city' not in a:
    tree(s.collection)
    for o in s.objects:
        if o.type in('MESH','CURVES','ARMATURE','EMPTY','CURVE') and (o.type!='MESH' or tri(o)>400) :
            w=[o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box];lo=np.min(w,0);hi=np.max(w,0)
            print('INV OBJ',o.name,o.type,tri(o),'par',o.parent.name if o.parent else '-','hid',o.hide_render,'lo',np.round(lo,2).tolist(),'hi',np.round(hi,2).tolist(),[x.type[:5]+(':'+x.node_group.name[:24] if x.type=='NODES' and x.node_group else '') for x in o.modifiers][:4])
else:
    K=('hayt','paul','duncan','alia','vesper','cockpit','helm','binnacle','pilot','walker','pilgrim','crowd','keeper','stilgar','scout','elder','woman','guard','people','cast','resident','yoke','glove','figure','305','342','343','344','354','331','loggia','terrace','clasp','fremen')
    for c in D.collections:
        if any(k in c.name.lower() for k in K):print('INV COLL',c.name,'| objs',len(c.objects),'tris',sum(map(tri,c.objects)),'hid',c.hide_render,'linked',c in s.collection.children_recursive,[o.name for o in c.objects][:14])
    use=collections.defaultdict(set)
    for g in D.node_groups:
        for q in g.nodes:
            if q.bl_idname in('GeometryNodeObjectInfo','GeometryNodeCollectionInfo'):
                v=q.inputs[0].default_value
                if v:use[v.name].add(g.name)
    P=[(k,sorted(v)[:4],len(v)) for k,v in use.items() if any(w in k.lower() for w in K)]
    for p in P:
        o=D.objects.get(p[0]);print('INV INST',p,tri(o) if o else D.collections[p[0]].name)
    for o in s.objects:
        if o.instance_type!='NONE':print('INV DUPLI',o.name,o.instance_type,o.instance_collection.name if o.instance_collection else '')