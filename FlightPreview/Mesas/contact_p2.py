from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
for o in D.collections['102 | Pilgrim gatherings'].objects:o.hide_viewport=True
root=D.objects['Meridian | Landing controls'];ship=D.collections['95 | Meridian - animated transport']
ad=root.animation_data;curve=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves[0]
touch=int(curve.keyframe_points[-2].co.x);print('Touchdown',touch)
s.frame_set(touch)
dg=bpy.context.evaluated_depsgraph_get()
def points(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 return (a.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation)-np.array(pos(0,0,0)))*U
center=np.array(unit(root.matrix_world.translation))[:2];print('Site',center)
# From above the whole descent column, cull by triangle bounds. Foot boxes clear painted rings.
pts=np.vstack([points(o) for o in ship.all_objects if o.type=='MESH'])
radius=np.max(np.linalg.norm(pts[:,:2]-center,axis=1))
print('Max projected radius',radius,'margin inside inscribed pad',450*cos(pi/80)-radius)
assert radius<300 and abs(pts[:,2].min()-1.74)<.002
# Clear obstacles within the cylinder, excluding the thin coplanar landing markings.
for o in s.objects:
 if o.type!='MESH' or o.hide_render or o.name in ship.all_objects or o.name.startswith(('Kit |','Sky shell')) or o.name in D.collections['Flight | Kestrel'].all_objects:continue
 v=points(o)
 if not len(v) or v[:,2].max()<1.80:continue
 if np.any(v[:,:2].min(0)>center+radius) or np.any(v[:,:2].max(0)<center-radius):continue
 tri=np.empty(3*len(o.data.loop_triangles),np.int32);o.data.loop_triangles.foreach_get('vertices',tri)
 if len(tri)==0:continue
 t=v[tri.reshape(-1,3)];t=t[t[:,:,2].max(1)>1.80]
 d=np.linalg.norm(np.maximum(np.maximum(t[:,:,:2].min(1)-center,center-t[:,:,:2].max(1)),0),axis=1)
 if np.any(d<radius):print('Investigate',o.name,d.min())
 assert not np.any(d<radius)
# all four soles must be between the 82 and 231 m rings, clear of every painted line
foot=[]
for o in D.collections['98 | Landing feet'].objects:
 v=points(o);v=v[v[:,2]<1.742]
 if len(v):
  assert len(v)==4
  c=v.mean(0);r=np.linalg.norm(c[:2]-center);extent=np.linalg.norm(v-c,axis=1).max()
  assert r-extent>86 and r+extent<226
  foot.extend([c,*v]);print(o.name,r-extent,r+extent)
assert len(foot)==20
for f in [touch-84,touch-24,touch,touch+20]:
 s.frame_set(f)
 z=unit(root.matrix_world.translation)[2]
 for x,y,_ in foot:
  o=D.objects["Flight pavement | Basalt"];h,p,n,i=o.ray_cast(Vector(pos(x,y,1.5)),Vector((0,0,1)),distance=.3/U)
  assert h and o.name=='Flight pavement | Basalt' and abs(p.z*U-1.74)<.002,(o,x,y,p)
 print('feet gap',f,z-p.z*U)
 if f>=touch:assert abs(z-p.z*U)<.002
s.frame_set(1)


pairs=json.loads((out/'land_use.json').read_text())['locations']
choices=sorted((hypot(x-u,y-v),[x,y,a],[u,v,b]) for k,x,y,a in pairs if k==6 for h,u,v,b in pairs if h==0)

def probe(site,u,v):
 x,y,a=site;a-=pi/2
 xx=x+cos(a)*u-sin(a)*v;yy=y+sin(a)*u+cos(a)*v
 h,p,n,i,o,m=s.ray_cast(dg,Vector(pos(xx,yy,7.9)),Vector((0,0,-1)),distance=30/U)
 assert h
 return round(p.z*U,3)
A=choices[3][1];B=choices[0][2]
print('Locations',A,B)
levels=[probe(A,0,-20+.36*i) for i in range(17)]
print('Main entry',levels)
strip=[probe(A,u*.5,-11.8) for u in range(-48,49)]
print('court',set(strip))
for u in [-24,-8,8,24]:
 steps=[probe(A,u,-10.02+.36*i) for i in range(13)]
 print('steps',u,steps)
 assert all(0<b-a<.19 for a,b in zip(steps,steps[1:]))
market=[probe(B,i,6) for i in range(-58,59)]
print('market',set(market))
assert set(strip)=={3.05} and set(market)=={.47}
assert all(0<b-a<.19 for a,b in zip(levels,levels[1:]))
print('PASS')



deviations=[]
for k,x,y,a in pairs:
 if k!=6:continue
 for i in range(17):
  z=probe((x,y,a),0,-20+i*.36)
  deviations.append(abs(z-(i+1)*3.05/17))
print('Tread centers',len(deviations),max(deviations));assert max(deviations)<.002
print('Checks passed')
assert sqrt(17**2+21**2)<35-3.5/2
for f in [6791,6792]:
 s.frame_set(f)
 print('Ring signal',f,D.materials['Basin | Pad confirmation'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value[:])
print('Footprints cleared ring inner radius')




