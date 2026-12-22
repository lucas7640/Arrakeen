def congregation():
 global tree
 tree=D.node_groups.new('Tides | Attention to the balcony','GeometryNodeTree')
 interface('Rotation','INPUT','NodeSocketVector');interface('Rotation','OUTPUT','NodeSocketVector')
 begin=N('NodeGroupInput',-270,415);end=N('NodeGroupOutput',685,400)
 # A brief staggered response. Original orientation is restored before landing.
 t=N('GeometryNodeInputSceneTime',-1270,60)
 time=mathf('SUBTRACT',t.outputs['Frame'],field('TidesArrival',-1260,-160),-1040,60)
 def ease(start,finish,x,y):
  z=N('ShaderNodeMapRange',x,y);z.interpolation_type='SMOOTHSTEP'
  wire(time,z.inputs[0]);z.inputs[1].default_value=start;z.inputs[2].default_value=finish
  return z.outputs[0]
 beat=mathf('SUBTRACT',ease(0,60,-808,144),ease(257,410,-796,-185),-569,35)
 turn=mathf('MULTIPLY',field('TidesTurn',-540,-211),beat,-305,78,'Partial turn')
 att=combine(0.,0.,turn,-36,120)
 wire(vector('ADD',begin.outputs[0],att,304,396),end.inputs[0])
 control=tree
 rnd=np.random.default_rng(161112)
 groups=set();num=0;count=0
 root=D.objects['167 | Alia, ceremony'];target=np.array(root.matrix_world.translation)[:2]
 for o in D.collections['102 | Pilgrim gatherings'].objects:
  if o.hide_render or ' | Group ' not in o.name:continue
  mesh=o.data;num+=len(mesh.vertices)
  v=np.empty((len(mesh.vertices),3),np.float32);r=np.empty_like(v)
  mesh.vertices.foreach_get('co',v.ravel());mesh.attributes['Rotation'].data.foreach_get('vector',r.ravel())
  M=np.array(o.matrix_world);p=(v@M[:3,:3].T+M[:3,3])[:,:2]
  dx,dy=(target-p).T;ang=np.arctan2(-dx,dy)-r[:,2]
  bearing=np.arctan2(np.sin(ang),np.cos(ang))
  follow=rnd.random(len(p))<.48
  turn=np.where(follow,np.clip(.73*bearing,-.42,.42),0)
  count+=int((np.abs(turn)>.02).sum())
  attr(mesh,'TidesTurn',turn);attr(mesh,'TidesArrival',4036+.115*U*np.hypot(dx,dy)+rnd.uniform(-18,88,len(p)))
  groups.add(o.modifiers[0].node_group)
 for tree in groups:
  q=next(j for j in tree.nodes if j.bl_idname=='GeometryNodeInstanceOnPoints')
  src=q.inputs['Rotation'].links[0].from_socket
  gaze=N('GeometryNodeGroup',-81,-412);gaze.node_tree=control
  wire(src,gaze.inputs[0]);wire(gaze.outputs[0],q.inputs['Rotation'])
 print('Original gathering',num,'significant turns',count,'shared groups',len(groups),flush=True)
 return num,count
def measure(w,fr):
 s.frame_set(fr)
 dg=bpy.context.evaluated_depsgraph_get()
 rows=[];types=[];pts=[]
 for k in dg.object_instances:
  if not k.is_instance:continue
  if k.parent.original==w:
   rows.append(np.array(k.matrix_world));types.append(k.object.name)
  elif k.parent.name=='Courtyard | Group 00' and len(pts)<150:pts.append(np.array(k.matrix_world))
 print('sample',fr,len(rows),len(pts),collections.Counter(types).most_common(2),flush=True)
 assert len(rows)==len(actors)
 return np.array(rows),types,np.array(pts)
def audit(w,frames):
 rows=[];spots=[];cols=[]
 for fr in frames:
  v,n,c=measure(w,fr);rows.append(v);cols.append(n);spots.append(c)
 rows=np.array(rows);spots=np.array(spots)
 target=['Pilgrim %02d'%a['Robe'] for a in actors]
 print('selection',cols[0][:10],target[:10],flush=True)
 print('position first',rows[0,:2,:3,3]*1.5-origin,flush=True)
 print('gaze',np.max(abs(spots[0,:,:3,:3]-spots[1,:,:3,:3])),flush=True)
 np.savez(P/('inspected.npz' if fresh else 'saved.npz'),frames=np.array(frames),matrix=rows,gaze=spots,models=np.array(cols))
 assert all(c==target for c in cols)
 assert np.max(abs(spots[0,:,:3,:3]-spots[1,:,:3,:3]))>.04
 assert np.max(abs(spots[0,:,:3,3]-spots[1,:,:3,3]))<.001
 assert np.min(np.linalg.norm(rows[-1,:,:2,3]-rows[0,:,:2,3],axis=1))>85.
 assert np.isfinite(rows).all()
if fresh:
 s.frame_set(1);base=signature();dump('signature',base)
 o=walking();n,c=congregation()
 s['Tides 1.6.11b']=f'{len(actors)} walkers, {o["cohorts"]} groups, {len(routes)} routes, {n} standing, {c} turn to balcony'
 audit(o,[1,4261,6672])
 assert signature()==base
 if 'save' in args:save(stem)
else:
 assert signature()==read('signature')
 audit(D.objects[name],[1,4261,1351,3562,4129,5218,6672])
 print('Reopened. Prior actions unchanged.',flush=True)
