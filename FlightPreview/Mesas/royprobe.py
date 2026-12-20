from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
s.frame_set(1)
p=D.objects['Kestrel | Camera follower']
for o in D.collections['Flight | Kestrel'].all_objects:
 if o.type=='MESH' and (o.parent==p or o.parent.parent==p) and not o.hide_render:
  pts=np.array([p.matrix_world.inverted()@o.matrix_world@Vector(a) for a in o.bound_box])*U
  print(o.name,len(o.data.vertices),np.round(pts.min(0),1),np.round(pts.max(0),1))
for k in [41,103]:
 for o in layer(k).objects:
  if o.hide_render: continue
  t=pi/18;pts=np.array([(x*cos(t)+y*sin(t),y*cos(t)-x*sin(t),z) for x,y,z in [unit(v.co) for v in o.data.vertices]])
  print(o.name,np.unique(np.round(pts[pts[:,1]>238,2],1))[:20])
  if 'Ivory' in o.name:
   print(np.unique(np.round(pts[(pts[:,1]>230)&(pts[:,2]>170),1],0))[::3])
for k in [51,52,53,118,153,92,93,94]:
 print(k,set(o.parent.name if o.parent else 'None' for o in layer(k).objects if not o.hide_render))

