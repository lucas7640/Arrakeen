# Lists the nodes of some materials and the frame of the ground objects. Saves nothing.
import bpy
D=bpy.data
for e in('163 | Industrial road','163 | Earthen render','163 | Worn limestone','163 | Bleached lime','Umber paving','06 Carmine','08 Dove gray','07 Blue gray','Smoked indigo','Basin | Niche lamp','Citadel • Dust canvas','Basin | Slate','01 Fremen light blue'):
    for m in [m for m in D.materials if m.name.endswith(e)][:2]:
        print('MAT',m.name,'users',m.users)
        for n in m.node_tree.nodes:
            v={i.name:(tuple(round(x,3) for x in i.default_value) if hasattr(i.default_value,'__len__') and not isinstance(i.default_value,str) else i.default_value) for i in n.inputs if not i.is_linked and hasattr(i,'default_value') and (n.type!='BSDF_PRINCIPLED' or i.name in('Base Color','Metallic','Roughness','Emission Strength','Emission Color'))}
            print('  ',n.name,n.type,getattr(n,'operation',''),getattr(n,'blend_type',''),str(v)[:230])
            if n.type=='VALTORGB':print('      ramp',[(round(x.position,2),tuple(round(c,3) for c in x.color)) for x in n.color_ramp.elements])
        for l in m.node_tree.links:print('     ',l.from_node.name,l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
for o in D.collections['Existing port | from 1.6.16b'].objects:
    if 'paving' in o.name or 'Trade exchanges | Ivory' in o.name or 'Slate' in o.name:print('OBJ',o.name,o.matrix_world.translation[:],o.scale[:],o.rotation_euler[:],[m.name for m in o.data.materials],len(o.data.polygons),o.modifiers.keys())
