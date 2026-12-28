from pathlib import Path
import bpy, numpy as np, hashlib, json
D=bpy.data;P=Path(__file__).resolve().parent;S=bpy.context.scene
bpy.context.view_layer.update()
def val(o):
 if o is None or isinstance(o,(str,int,float,bool)):return o
 if isinstance(o,bpy.types.ID):return o.name
 if isinstance(o,set):return sorted(o)
 try:return [val(x) for x in o]
 except Exception:return str(type(o))
def props(o,exclude=()):
 return {p.identifier:val(getattr(o,p.identifier)) for p in o.bl_rna.properties if p.identifier not in exclude and p.identifier!='rna_type' and p.type not in ('COLLECTION','POINTER') and not p.is_readonly}
def sha(a):return hashlib.sha256(json.dumps(a,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def digestmesh(me):
 h=hashlib.sha256()
 for attr,field,t,n in [(me.vertices,'co','f',3),(me.edges,'vertices','i',2),(me.loops,'vertex_index','i',1),(me.polygons,'loop_start','i',1),(me.polygons,'material_index','i',1),(me.polygons,'use_smooth','?',1)]:
  a=np.empty(len(attr)*n,dtype=t);attr.foreach_get(field,a);h.update(a.tobytes())
 for layer in me.uv_layers:
  a=np.empty(len(layer.data)*2,dtype='f');layer.data.foreach_get('uv',a);h.update(a.tobytes())
 if me.shape_keys:
  for kb in me.shape_keys.key_blocks:
   a=np.empty(len(kb.data)*3,dtype='f');kb.data.foreach_get('co',a);h.update(a.tobytes())
 return [len(me.vertices),len(me.polygons),h.hexdigest()]
def curve(c):
 return [c.data_path,c.array_index,[props(m) for m in c.modifiers],[[list(p.co),list(p.handle_left),list(p.handle_right),p.interpolation,p.easing] for p in c.keyframe_points],[list(p.co) for p in c.sampled_points]]
def action(a):return sha([props(a),[[props(l),[[[curve(f) for f in b.fcurves] for b in s.channelbags] for s in l.strips]] for l in a.layers]])
def anim(ob):
 ad=ob.animation_data
 if not ad:return None
 return [val(ad.action),[[curve(f),f.driver.expression,[[v.name,v.type,[[val(t.id),t.data_path] for t in v.targets]] for v in f.driver.variables]] for f in ad.drivers],[[[s.name,val(s.action),s.frame_start,s.frame_end] for s in t.strips] for t in ad.nla_tracks]]
def mat(m):
 t=m.node_tree
 nodes={} if not t else {n.name:[n.bl_idname,props(n,{'location','select','show_options','show_preview','show_texture','width','height','location_absolute'}),[val(getattr(i,'default_value',None)) for i in n.inputs],val(getattr(n,'image',None)),val(getattr(n,'node_tree',None))] for n in t.nodes}
 links=[] if not t else sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links)
 return sha([nodes,links,anim(m),anim(t) if t else None])
result={
 'meshes':{m.name:digestmesh(m) for m in D.meshes},
 'objects':{o.name:sha([o.type,val(o.data),val(o.parent),val(o.matrix_basis),val(o.matrix_world),o.hide_render,o.hide_viewport,o.visible_camera,sorted(c.name for c in o.users_collection),[props(m) for m in o.modifiers],[props(c) for c in o.constraints],anim(o)]) for o in D.objects},
 'materials':{m.name:mat(m) for m in D.materials},
 'slots':{o.name:[m.name for m in o.material_slots] for o in D.objects},
 'actions':{a.name:action(a) for a in D.actions},
 'lights':{l.name:sha([props(l),anim(l)]) for l in D.lights},
 'cameras':{c.name:[props(c),props(c.dof),anim(c)] for c in D.cameras},
 'images':{i.name:[i.filepath,hashlib.sha256(i.packed_file.data).hexdigest() if i.packed_file else None] for i in D.images if i.source!='VIEWER'},
 'scene':{'settings':props(S),'world':val(S.world),'camera':val(S.camera),'frame_current':S.frame_current,'frame_range':[S.frame_start,S.frame_end],
           'render':props(S.render),'image_settings':props(S.render.image_settings),'eevee':props(S.eevee),'cycles':props(S.cycles),'view':props(S.view_settings),'animation':anim(S)}
}
print('CHECK',Path(D.filepath).name, {k:len(q) for k,q in result.items()})
(P/(Path(D.filepath).stem+'_audit.json')).write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=1),encoding='utf8')
