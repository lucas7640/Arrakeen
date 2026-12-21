def survey():
 dg=bpy.context.evaluated_depsgraph_get()
 nr=[]
 for o in s.objects:
  if o.hide_render or o.type!='MESH' or o.name.startswith(('Ritual date palm','Date court','Water keeper','ARR19 • Sand drift')):continue
  ev=o.evaluated_get(dg)
  if not len(ev.data.polygons):continue
  a=np.array([local(ev.matrix_world@Vector(v)) for v in ev.bound_box])
  x,y,z=a.min(axis=0);X1,Y1,Z=a.max(axis=0)
  if y>-193 or Y1< -385 or x>335 or X1< -335 or z>38 or Z<-.21:continue
  inv=ev.matrix_world.inverted_safe()
  nr.append((ev,x,y,X1,Y1,inv,(inv.to_3x3()@Vector((0.,0.,-1.))).normalized()))
 say('Meshes',len(nr))
 def query(x,y):
  p=pos(x,y,36)
  h=-999;name='none'
  for ev,m,n,a,b,i,d in nr:
   if x<m or x>a or y<n or y>b:continue
   ok,v,_,index=ev.ray_cast(i@p,d)
   if ok:
    cur=(ev.matrix_world@v).z*U
    if cur>h:h=cur;name=ev.name
  return (name,round(h,3))
 return query

def collar(old):
 # Original caps are polygons 8 and 9. Replace only those two caps with annuli.
 assert [len(f.vertices) for f in old.polygons[:10]]==[4]*8+[8,8]
 assert 'Cast apron' in old.materials[old.polygons[9].material_index].name and not old.uv_layers
 verts=[tuple(v.co) for v in old.vertices];start=len(verts)
 assert abs(verts[0][2]+.025)<1e-5 and abs(verts[16][2]-.08)<1e-5
 # Allow undisturbed sand under the centre. Keep the original coping, trim, lamps and mulch.
 for j in range(16,24):
  x,y,z=verts[j];verts[j]=(x,y,-.13)
 for z in [-.025,.082]:
  for j in range(8):
   a=tau*(j+.5)/8;verts.append((1.46*cos(a),1.46*sin(a),z))
 faces=[];ids=[]
 for f in old.polygons:
  if f.index in [8,9]:continue
  faces.append(tuple(f.vertices));ids.append(f.material_index)
 for j in range(8):
  k=(j+1)%8
  faces.extend([(k,j,start+j,start+k),(j+8,k+8,start+8+k,start+8+j),(start+k,start+j,start+8+j,start+8+k)])
  ids.extend([old.polygons[8].material_index]*3)
 me=D.meshes.new('ARR19 • Date well | open below soil')
 me.from_pydata(verts,[],faces)
 for m in old.materials:me.materials.append(m)
 me.polygons.foreach_set('material_index',np.array(ids,np.int32));me.update()
 assert not me.validate()
 assert all(min(hypot(me.vertices[v].co.x,me.vertices[v].co.y) for v in f.vertices)>1.44 and len(f.vertices)==4 for f in me.polygons if f.material_index==0)
 return me
def drift(k):
 # Low windward ridge against the outer step. The thin lower edge disappears below existing undisturbed sand.
 vs=[];fs=[];N=112
 for j in range(10):
  for i in range(N):
   a=i*tau/N;t=j/9
   ct=cos(a);st=sin(a)
   foot=1.706/cos((a+pi/8)%(pi/4)-pi/8)
   lobe=(.5+.5*cos(a-1.01))**3
   r=foot+(1.47+.45*sin(3*a+k)+.17*cos(7*a+k*2)+.97*lobe)*t
   h=(.047+.093*lobe+.017*sin(a*4+k)+.009*sin(a*13+k*3))*((1-t)**2)+.014*sin(4*t*pi+3*a+k)*t*(1-t)-.009*t
   if k==0:h=h*min(1,max(0,(ct+.94)*4))
   vs.append((r*ct,r*st,h-.0009))
   if j:
    a0=(j-1)*N+i;b=(j-1)*N+(i+1)%N;fs.append((a0,a0+N,b+N,b))
 me=D.meshes.new('ARR19 • Sand at coping %d'%k);me.from_pydata(vs,[],fs)
 me.materials.append(D.materials[names[5]])
 me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool));me.update();assert not me.validate()
 return me
def layout(man):
 fn=survey()
 ids=man['placements'];man['siting']=[]
 def relocate(o,x,y,z,newmesh=None):
  assert o.parent is None
  old=o.data
  record=dict(object=o.name,previous=list(o.location),current=list(pos(x,y,z)),metres=[x,y,z],original_mesh=old.name,mesh=(newmesh or old).name)
  if newmesh:o.data=newmesh
  o.location=pos(x,y,z)
  ids.append(record)
 old=D.objects['Date court • basin 01'].data
 man['archive']=[old.name,old.use_fake_user];old.use_fake_user=True
 base=collar(old);drifts=[drift(k) for k in range(5)]
 garden=D.collections['Ritual | The processional walk']
 ctr=[];ground=-.06
 for sign,row in ((-1,'West'),(1,'East')):
  for i in range(10):
   x,y=sign*(68.+i*18),-249.
   ctr.append([x,y])
   basin=D.objects['Date court • basin %02d'%(i+1+(10 if sign>0 else 0))]
   palm=D.objects['Ritual date palm • %s %02d'%(row,i+1)]
   assert basin.data==old
   assert (palm.location-basin.location).xy.length*U<.002
   rays=[fn(x+r*cos(tau*j/32),y+r*sin(tau*j/32)) for r in [0.,1.98,4.7,9] for j in range(32)]
   assert all(n.startswith('Sand plain') and abs(z-ground)<.002 for n,z in rays),[x,y,set(rays)]
   man['siting'].append(dict(palm=palm.name,ref=basin.name,x=x,y=y,z=ground,subgrade=rays[0][0],radii=[0,1.98,4.7,9],samples=len(rays)))
   relocate(basin,x,y,ground,base)
   relocate(palm,x,y,ground+.16)
   k=0 if sign==1 and not i else 1+((i*3+sign)%4)
   d=D.objects.new('ARR19 • Sand drift %s %02d'%(row,i+1),drifts[k]);garden.objects.link(d)
   d.location=basin.location;d.scale=basin.scale;d.rotation_euler=basin.rotation_euler
   d['arr_seed_153']=seedval(d.name)
   man['added'].append(d.name)
 relocate(D.objects['Water keeper • east basin 01'],68.-2.23,-249.,ground+.004)
 for o in garden.objects:
  if o.name.startswith('Thin bronze inlays'):
   man['parked'].append([o.name,o.hide_viewport,o.hide_render]);o.hide_render=True;o.hide_viewport=True
 assert len(ids)==41 and len(man['parked'])==2
 assert min(math.dist(q,t) for i,q in enumerate(ctr) for t in ctr[i+1:])==18.
 bpy.context.view_layer.update()
def restore(man):
 switch(man,False)
 for old in man['placements']:
  o=D.objects[old['object']];assert o.data.name==old['mesh']
  o.location=old['previous'];o.data=D.meshes[old['original_mesh']]
 for k,h,r in man['parked']:
  o=D.objects[k];o.hide_viewport=h;o.hide_render=r
 if man.get('archive'):
  k,f=man['archive'];D.meshes[k].use_fake_user=f
 for k in man['added']:
  assert k.startswith('ARR19 • Sand drift')
  D.objects.remove(D.objects[k],do_unlink=True)
 bpy.context.view_layer.update()
