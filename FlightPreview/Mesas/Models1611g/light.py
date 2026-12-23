# Light city version of one person: about 9,000 triangles, one mesh, colours baked into the vertices. The source file is only read.
# blender -b PERSON.blend -P light.py -- "Collection name" OUT.blend [triangles]
import bpy,sys,time,numpy as np
D=bpy.data;s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];name,out=a[:2];T=int(a[2]) if len(a)>2 else 9000;t0=time.time()
c=D.collections[name];old=D.collections.get('HAIR_OLD');src=[o for o in c.all_objects if o.type=='MESH' and not o.hide_render]
if old:src+=[o for o in old.objects if o.type=='MESH' and 'lash' not in o.name.lower()]
dg=bpy.context.evaluated_depsgraph_get();new=[];tot=0
def tri(me):return len(me.loops)-2*len(me.polygons)
E=[(o,D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)) for o in src];tot=sum(tri(m) for _,m in E)
area=[sum(p.area for p in m.polygons) for _,m in E];A=sum(area)
for (o,me),ar in zip(E,area):
    me.transform(o.matrix_world);q=D.objects.new('L '+o.name,me);s.collection.objects.link(q);n=tri(me);want=max(24,T*(ar/A)*1.0)
    if n>want:
        d=q.modifiers.new('d','DECIMATE');d.ratio=want/n
    new.append(q)
bpy.ops.object.select_all(action='DESELECT')
for q in new:q.select_set(True)
bpy.context.view_layer.objects.active=new[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.join();q=bpy.context.object;q.name=q.data.name='163 light | '+name
q.data.attributes.active_color=q.data.color_attributes.new('Baked','BYTE_COLOR','CORNER');q.data.color_attributes.render_color_index=q.data.color_attributes.active_color_index
for o in s.objects:
    if o is not q:o.hide_render=True
for m in D.materials:                                                       # metals give no diffuse colour, so bake them as paint
    if m.node_tree:
        for nd in m.node_tree.nodes:
            if nd.type=='BSDF_PRINCIPLED':
                for l in list(nd.inputs['Metallic'].links):m.node_tree.links.remove(l)
                nd.inputs['Metallic'].default_value=0
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.render.threads_mode='FIXED';s.render.threads=7
b=s.render.bake;b.use_pass_direct=b.use_pass_indirect=False;b.use_pass_color=True;b.target='VERTEX_COLORS';bpy.ops.object.bake(type='DIFFUSE')
v=np.empty(len(q.data.loops)*4,'f');q.data.color_attributes['Baked'].data.foreach_get('color',v);v=v.reshape(-1,4)[:,:3]
q.data.materials.clear();q.data.polygons.foreach_set('material_index',[0]*len(q.data.polygons))
for l in list(q.data.uv_layers):q.data.uv_layers.remove(l)
for k in [k.name for k in q.data.attributes if k.name not in('position','Baked','material_index','sharp_face','sharp_edge') and not k.name.startswith('.') and not k.is_required]:q.data.attributes.remove(q.data.attributes[k])
co=np.empty(len(q.data.vertices)*3,'f');q.data.vertices.foreach_get('co',co);co=co.reshape(-1,3)
print('LIGHT',name,'triangles',tot,'->',tri(q.data),'height m',round(float(np.ptp(co[:,2]))*1.5,2),'feet',round(float(co[:,2].min()),4),'colour mean',v.mean(0).round(3).tolist(),'black share',round(float((v.max(1)<.004).mean()),3),round(time.time()-t0),'s')
D.libraries.write(out,{q},compress=True)