from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
c=D.collections['102 | Pilgrim gatherings']
dg=bpy.context.evaluated_depsgraph_get()
from collections import Counter
targets=[[],[],[]]
sizes=[];yaws=[];seen=0
for o in c.objects:
 n=len(o.data.vertices)
 xyz=np.empty(3*n,np.float32);o.data.vertices.foreach_get('co',xyz)
 p=(xyz.reshape(-1,3)-[X,Y,0])*U
 def get(name):
  ar=np.empty(n*3,np.float32);o.data.attributes[name].data.foreach_get('vector',ar);return ar.reshape(-1,3)[:,2]
 sc=get('Scale');rot=get('Rotation')
 obj=next(nd for nd in o.modifiers[0].node_group.nodes if nd.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value
 assert obj.name.startswith('Pilgrim ')
 height=max(v.co.z for v in obj.data.vertices)*U
 sizes.extend([sc.min()*height,sc.max()*height])
 yaws.append(rot)
 err=np.max(abs(p[:,2]-(10.41 if o.name.startswith('Porch') else .411 if o.name.startswith('Courtyard') else .41+(np.floor((p[:,1]+5549)/(110/56))+1)*10/56)))
 assert err<.002,(o.name,err)
 assert min(abs(p[:,0]-1300))>3.39
 seen+=n
 for j in np.linspace(1,n-1,3,dtype=int):
  x,y,z=p[j]
  targets[0 if o.name.startswith('Porch') else 1 if o.name.startswith('Stair') else 2].append((x,y,z,sc[j]))
print('count',seen,min(sizes),max(sizes),flush=True)
def cast(a,q):
 u=Vector(pos(*a));v=Vector(pos(*q))-u
 h,p,n,i,o,m=s.ray_cast(dg,u,v.normalized(),distance=v.length)
 return (o.name,p.z*U) if h else ('clear',None)
for z in targets:
 obs=Counter()
 for x,y,ht,sc in z:
  u=np.array([x,y,ht+1.64*sc]);v=np.array([1300,-5382.5,34.05])
  hit=cast(u+(v-u)*.27/np.linalg.norm(v-u),v)
  obs[hit[0]]=obs[hit[0]]+1
 print('standing to speaker',obs,flush=True)
for o in c.objects:o.hide_viewport=True
bpy.context.view_layer.update()
for z in targets:
 for x,y,ht,sc in z:
  name,ground=cast((x,y,ht+.6),(x,y,ht-.3))
  assert ground!=None and abs(ht-ground)<.05,(x,y,name,ht,ground)
print('90 floor probes OK')

