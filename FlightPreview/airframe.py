# Local +Z points aft. Shared replacement skins on the three existing rigs.
import bmesh
from mathutils import Matrix
roots=[rig,D.objects['L1 | Formation'],D.objects['L2 | Formation']]
roots[1].location.x=-9;roots[1].location.z=-3.9
roots[2].location.x=-13.8;roots[2].location.z=-11.7
def finish(name,col,metal=.48):
 m=D.materials.new('Sirocco | '+name);m.use_nodes=True;m.diffuse_color=(*col,1)
 bs=m.node_tree.nodes['Principled BSDF'];bs.inputs[0].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=.36
 return m
body=finish('Desert olive',(.205,.198,.128))
carbon=finish('Ceramic',(.039,.051,.053))
smoke=finish('Smoked glass',(.038,.11,.142),.78)
copper=D.materials['Kestrel | Brushed brass'];red=D.materials['Kestrel | Ochre ID']
led=D.materials['Kestrel | Instruments']
for o in list(D.collections['Flight | Kestrel'].all_objects):
 if o.type!='MESH':continue
 name=o.name
 if any(k in name for k in ['Keel |','Spine |','Landing runner','Landing strut','Cheek armor',' | drive','Cooling collar','Intake','Exhaust','Running light']):
  o.hide_set(True);o.hide_render=True
 if 'Tail |' in name:o.location.z+=1.02;o.scale.y=.76
 if 'Airfoil' in name or 'Leading spar' in name:o.scale.x=1.34
 if name.startswith(('L1','L2')) and 'Glazing' in name:
  o.material_slots[0].link='OBJECT';o.material_slots[0].material=smoke;o.display_type='TEXTURED'
 if 'Hinge' in o.parent.name and 'Actuator' in name:o.scale.x=1.7
for h in hinges:h.location.x*=1.21
def skin(name,rings,m,sub=1):
 n=len(rings[0]);v=sum(rings,[]);faces=[tuple(range(n)),tuple(range(len(v)-n,len(v)))]
 for a in range(0,len(v)-n,n):
  for i in range(n):
   q=a+i;b=a+(i+1)%n;faces.append((q,b,b+n,q+n))
 data=D.meshes.new(name);data.from_pydata(v,[],faces);data.update()
 bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
 data.materials.append(m)
 for face in data.polygons:face.use_smooth=True
 for j,root in enumerate(roots):
  o=obj(root.users_collection[0] if j else D.collections['02 | Hero exterior'],('L'+str(j)+' | ' if j else '')+name,data);o.parent=root
  if sub:
   mod=o.modifiers.new('Fairing','SUBSURF');mod.levels=mod.render_levels=sub
def fair(name,sections,m,x=0,n=16):
 skin(name,[[(x+w*cos(i*tau/n),y+h*sin(i*tau/n),z) for i in range(n)] for z,y,w,h in sections],m)
def sphere(name,x,y,z,w,h,d,m):
 fair(name,[(z+d*sin(a*pi/12),y,w*cos(a*pi/12),h*cos(a*pi/12)) for a in range(-5,6)],m,x)
fair('Sirocco | monocoque',[(-2.16,-.425,.076,.05),(-2.06,-.43,.232,.119),(-1.77,-.412,.315,.15),(-1.3,-.375,.423,.176),(-.68,-.447,.563,.158),(-.22,-.46,.596,.16),(.2,-.426,.587,.19),(.66,-.122,.56,.47),(1.23,-.09,.484,.404),(1.78,-.046,.285,.226),(2.2,-.01,.153,.133),(3.35,.014,.087,.083),(3.88,.027,.066,.068),(4.08,.025,.013,.018)],body)
fair('Sirocco | stepped brow',[(-1.92,-.33,.17,.045),(-1.68,-.275,.29,.09),(-1.34,-.235,.357,.111),(-1.18,-.218,.365,.083)],carbon)
fair('Sirocco | spine',[(.15,.165,.36,.11),(.33,.236,.436,.22),(.72,.251,.435,.226),(1.18,.222,.33,.15),(1.97,.074,.088,.051)],body)
sphere('Chin | sensor',0,-.522,-1.881,.163,.16,.175,carbon)
sphere('Chin | lens',0,-.547,-2.028,.091,.081,.032,smoke)
sphere('Chin | optic',-.043,-.53,-2.055,.018,.018,.006,led)
for a in (-1,1):
 x=.5*a
 fair('Sirocco | turbine nacelle',[(.21,-.026,.108,.118),(.26,-.021,.162,.17),(.39,-.026,.215,.227),(.92,-.004,.21,.232),(1.45,.005,.157,.157),(1.69,.01,.133,.126)],body,x)
 sphere('Turbine | intake',x,-.027,.22,.106,.113,.043,carbon)
 for j in range(4):
  z=1.45+.064*j;w=.166-.008*j
  fair('Turbine | cooling ring',[(z,.01,w,w),(z+.038,.01,w,w)],carbon if j!=1 else copper,x)
 sphere('Turbine | exhaust',x,.01,1.712,.132,.12,.06,carbon)
 sphere('Sirocco | side fairing',a*.467,-.348,-.315,.123,.112,.877,body)
 sphere('ID | copper stripe',a*.582,-.35,-.34,.014,.027,.473,copper)
 for j in range(4):
  sphere('Intake | louver',a*.699,-.006,.53+.107*j,.022,.104,.027,carbon)
 sphere('Position lamp',a*.68,-.006,.31,.019,.026,.03,red if a<0 else led)
# Swept dorsal rudder
skin('Sirocco | rudder',[[(w*cos(tau*k/12),y,z+d*sin(tau*k/12)) for k in range(12)] for y,z,w,d in [(-.03,3.43,.07,.47),(.14,3.63,.065,.38),(.77,4.04,.031,.19),(.84,4.04,.026,.158)]],body)

