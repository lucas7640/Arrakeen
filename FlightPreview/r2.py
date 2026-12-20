from pathlib import Path
import sys,bpy,math,random,bmesh
from math import cos,sin,tau,pi
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from integration import D,s,out,Stage,baseline,audit,bounds
def build(t):
 assert Path(D.filepath).resolve()==(out/'Arrakeen.blend').resolve() and not D.collections.get('ARRAKIS_THOPTER_R2_PREVIEW')
 baseline.check()
 fleet=D.collections['Flight | Kestrel']
 col=t.group('ARRAKIS_THOPTER_R2_PREVIEW',fleet)
 roots=[D.objects[n] for n in ['Kestrel | Camera follower','L1 | Formation','L2 | Formation']]
 groups=[t.group(n,col) for n in ['Longbody | Hero','Longbody | Port 1','Longbody | Port 2']]
 def mat(n,c):
  m=t.new(D.materials,'R2 | '+n);m.use_nodes=True;m.diffuse_color=(*c,1)
  p=m.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=(*c,1);p.inputs['Metallic'].default_value=.38;p.inputs['Roughness'].default_value=.31
  return m
 shell=mat('Warm gray',(.395,.352,.291));belly=mat('Graphite',(.034,.043,.051));glass=D.materials['Sirocco | Smoked glass'];copper=D.materials['Kestrel | Brushed brass']
 foil=mat('Satin vanes',(.22,.272,.287))
 for o in list(fleet.all_objects):
  if o.type!='MESH' or o.hide_render:continue
  root=o.parent
  if root not in roots:root=root.parent
  i=roots.index(root)
  if 'Airfoil' in o.name or 'Leading spar' in o.name:
   cp=o.copy();t.ids.append((D.objects,cp));cp.name='R2 | '+o.name;groups[i].objects.link(cp)
   cp.data=o.data.copy();t.ids.append((D.meshes,cp.data))
   j=int(o.parent.name[-1])-1;span=[2.38,2.21,1.93][j];sweep=[-.09,.22,.74][j]
   for v in cp.data.vertices:
    x,y,z=v.co;u=min(1,abs(x)/span);k=max(0,(u-.67)/.33)
    mid=sweep*u+.15*u*u
    v.co.x=x*(1+.07*k)
    v.co.z=mid+(z-mid)*(1+.54*sin(u*pi)**2)+.17*k*k
    v.co.y=y+.034*sin(pi*u)
   if 'Airfoil' in o.name:
    cp.data.materials[0]=foil
    assert abs(max(abs(v.co.x) for v in cp.data.vertices)/span-1.07)<.001
   cp.data.update();t.hide(o)
  elif any(n in o.name for n in ['Sirocco |','Turbine |','Intake |','ID |','Tail |','Position lamp']) or (i and any(n in o.name for n in ['Glazing','Canopy |','Sill','Seat back','Head rest','Helmet','Visor','Suit','Handgrip','Side controls'])):t.hide(o)
  elif not i and 'Glazing' in o.name:t.hide(o)
 def skin(name,rings,material,sub=2,only=False,bel=False):
  v=sum(rings,[]);n=len(rings[0]);f=[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
  for a in range(0,len(v)-n,n):
   for k in range(n):
    q=a+k;b=a+(k+1)%n;f.append((q,b,b+n,q+n))
  data=t.new(D.meshes,'R2 | '+name);data.from_pydata(v,[],f);data.update();assert not data.validate()
  bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
  data.materials.append(material)
  if bel:data.materials.append(belly)
  for p in data.polygons:
   p.use_smooth=True
   if bel and p.index>=2 and (p.index-2)%n>=n*.61:p.material_index=1
  for i in range(int(only),3):
   o=t.new(D.objects,'R2 | '+name,data);groups[i].objects.link(o);o.parent=roots[i]
   if sub:
    mod=o.modifiers.new('Skin continuity','SUBSURF');mod.levels=mod.render_levels=sub
 def fair(name,sections,ma,x=0,only=False,bel=False):
  skin(name,[[(x+w*cos(tau*k/24),y+h*sin(tau*k/24)*(1 if k<=12 else .88),z) for k in range(24)] for z,y,w,h in sections],ma,2,only,bel)
 fair('Continuous hull',[(-2.16,-.434,.09,.059),(-1.2,-.39,.492,.205),(-.16,-.47,.592,.156),(.31,-.395,.658,.20),(.76,-.094,.803,.579),(1.59,-.048,.546,.394),(2.48,.018,.138,.116),(4.77,.089,.035,.042)],shell,bel=True)
 fair('Brow',[(-2,-.36,.151,.038),(-1.59,-.282,.319,.094),(-1.19,-.232,.382,.067)],belly)
 fair('Tandem canopy',[(-1.36,-.236,.27,.044),(-1.14,-.124,.394,.154),(-.78,.015,.461,.32),(-.26,.046,.492,.37),(.12,.12,.467,.348),(.39,.16,.403,.317),(.74,.18,.376,.184)],glass,only=True)
 fair('Aft shoulder',[(.178,.203,.33,.126),(.355,.205,.473,.292),(.674,.144,.617,.345),(1.29,.098,.48,.278),(1.96,.058,.214,.114)],shell)
 fair('Spine',[(.36,.426,.069,.046),(.69,.445,.129,.068),(1.37,.338,.115,.079),(2.11,.146,.081,.068),(3.35,.135,.064,.068),(4.52,.136,.045,.027)],belly)
 for a in [-1,1]:
  fair('Root fillet',[(.16,-.063,.088,.076),(.38,.012,.19,.183),(.79,.025,.24,.221),(1.26,.012,.187,.149),(1.97,.017,.04,.04)],shell,.485*a)
  fair('Aft duct',[(1.26,.016,.129,.102),(1.46,.013,.129,.096),(1.64,.022,.086,.079)],belly,.501*a)
  fair('Navigation stripe',[(.35,-.1,.022,.016),(.66,-.095,.034,.023),(1.25,-.068,.017,.014)],copper,.682*a)
  skin('Swept fork',[[ (a*x+w*cos(k*tau/16),y,z+r*sin(k*tau/16)) for k in range(16)] for x,y,z,w,r in [(.036,.068,3.16,.048,.417),(.102,.17,3.54,.059,.438),(.352,.552,4.14,.057,.343),(.49,.744,4.57,.028,.207),(.505,.77,4.64,.013,.128)]],shell)
  skin('Tailplane',[[(a*x,y+.026*cos(k*tau/12),z+r*sin(k*tau/12)) for k in range(12)] for x,y,z,r in [(0,.075,3.46,.327),(.36,.086,3.69,.252),(.79,.123,4.03,.068)]],belly)
 t.link()
if __name__=='__main__':
 t=Stage()
 try:
  build(t);tracks=audit.audit();bounds(D.collections['ARRAKIS_WALL_PREVIEW_v1'],tracks)
  bpy.ops.wm.save_as_mainfile(filepath=str(out/'Longbody.blend'),copy=True,relative_remap=True)
 except BaseException:t.rollback();raise
