from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
assert Path(D.filepath).resolve()==(out/'Landing/Port_Source.blend').resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().upper()=='E678F05F6D0E3D743CE0F11352C0E6F35EAA6B002F4D2FCEA906D077D45CBCA9'
dest=out/'Arrakis_Port_Landing_v2.blend'
assert not dest.exists()
sky,ice,royal,emerald,gold,red,grey,silver,slate=sorted([m for m in D.materials if m.name.startswith('Palette |')],key=lambda m:m.name)
ivory,clay,black,lit,cyan=[D.materials['Basin | '+q] for q in ['Ivory','Ochre','Basalt','Amber lamps','Port beacons']]
for c in D.collections:
 if c.name[:2] in ['43','45','84']:
  for o in c.objects:
   if o.type=='MESH':
    for j,m in enumerate(o.data.materials):
     if m in [sky,ice]:o.data.materials[j]={'43':royal if m==sky else emerald,'45':royal,'84':sky}[c.name[:2]]
# Recess the toe under the ninth tread and bridge the lip at the top of each detailed flight.
sites=np.array([r[1:] for r in json.loads((out/'land_use.json').read_text())['locations'] if r[0]==6])
counts=[0,0,0]
for o in D.collections['86 | Connected terrace homes'].objects:
 if not o.name.endswith(('Kiln plaster','Ochre','Ivory')):continue
 d=o.data;v=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',v);v=v.reshape(-1,8,3)
 for q in v:
  z=q[4,2]*U
  if abs(z-1.5)<.002:
   center=(q[0,:2]+q[2,:2])*U/2-np.array([X,Y])*U
   if np.min(np.linalg.norm(sites[:,:2]-center,axis=1))>.01:continue
   ids=[0,1,4,5];delta=.32;i=0
  elif abs(z-3.05)<.002 and o.name.endswith('Ochre'):ids=[2,3,6,7];delta=.085;i=1
  elif abs(z-5.45)<.002 and o.name.endswith('Ivory'):ids=[2,3,6,7];delta=.05;i=2
  else:continue
  vec=q[3,:2]-q[0,:2];q[ids,:2]+=vec/np.linalg.norm(vec)*delta/U;counts[i]+=1
 d.vertices.foreach_set('co',v.ravel());d.update()
print('Stairs',counts);assert counts[:2]==[len(sites)]*2
root=group('91 | Port quarter and landing')
guard=group('92 | Red barracks',root);flags=group('93 | Atreides standards',root);fremen=group('94 | Fedaykin blue court',root)
def local(c,n,x,y,z):
 o=obj(c,n);o.empty_display_type='PLAIN_AXES';o.empty_display_size=6;o.location=pos(x,y,z);return o
def piece(c,name,parent):
 b=Batch(c,name)
 def finish():
  for m,(v,f) in b.b.items():
   if v:
    o=mesh(c,name+' - '+m.name.split('| ')[-1],[(x/U,y/U,z/U) for x,y,z in v],f,m,True);o.parent=parent
  b.b.clear()
 b.finish=finish
 return b
station=local(guard,'Move | garrison courtyard',3570,1232,.32)
b=piece(guard,'Parade court',station);b.box(grey,0,0,0,228,114,.22)
for j in [-1,1]:
 b.box(gold,-28+j*17,-13,.22,.65,85,.04)
 b.box(slate,-28+j*79,-18,.22,3,74,1)
b.finish()
for j in range(3):
 b=piece(guard,'Barracks '+str(j+1),station);x=-88+46*j
 b.box(black,x,25,.22,44,43,2);b.box(red,x,25,2.22,43,41,16)
 b.box(red,x,29,18.22,40,29,6);b.box(slate,x,29,24.22,41,30,.8)
 b.box(gold,x,4,16,43,1,.5);b.box(slate,x,4,2.22,9,1.3,9)
 b.box(red,x,2,11,14,7,1.2)
 for k in [-1,1]:
  for i in range(4):b.box(slate,x+k*(8+i*4),4,8,2,.9,6)
 for k in range(11):b.box(clay,x,-.75+k*.46,.22,11,.465,(k+1)*2/11)
 b.finish()
b=piece(fremen,'Blue muster hall',station)
b.box(sky,68,26,.22,72,45,14);b.box(ice,68,30,14.22,65,29,4);b.drum(sky,68,30,18.22,14,8,24,True)
b.box(black,68,3,.22,19,1.4,10)
for x in [37,99]:
 b.box(grey,x,-24,.22,15,47,6)
 for j in range(4):
  b.box([sky,ice][j%2],x,-42+j*12,6.22,22,11.8,.8)
  b.box(sky,x-9 if x>60 else x+9,-42+j*12,.22,.65,.65,6)
for j in [-1,1]:b.box(sky,68+j*10,-24,.22,1,50,.04)
b.finish()
# Original angular wing motif on a shaped cloth panel, visible from either side.
for i,x in enumerate([-101,-44,14]):
 b=piece(flags,'Standard '+str(i+1),station);y=-39
 b.drum(slate,x,y,.22,2.3,2);b.drum(gold,x,y,2,.43,31);b.drum(gold,x,y,33,.79,1.5)
 def wave(u):return y+1.1*sin(u*.46)-.32*u
 def cloth(m,points,off):
  v,f=b.b[m];k=len(v);v.extend((x+u,wave(u)+off,32-h) for u,h in points);f.append(tuple(range(k,len(v))))
 for j in range(36):
  a=j*.5;c=a+.51
  for low,high,m in [(0,.52,gold),(.52,9.8,royal),(9.8,11.4,black),(11.4,12,gold)]:cloth(m,[(a,low),(a,high),(c,high),(c,low)],0)
 for off in [-.19,.19]:
  for side in [-1,1]:
   for j in range(12):
    u=j*.55;w=u+.55
    def bird(t):return (9+side*t,4.7-.43*t,7.4-.67*t)
    a,h,g=bird(u);c,l,r=bird(w);cloth(gold,[(a,h),(a,g),(c,r),(c,l)],off)
  cloth(red,[(8,4),(9,2.7),(10,4),(9,9.4)],off*1.8)
 b.finish()
ship=group('95 | Meridian - animated transport',root)
body=group('96 | Freighter hull and bridge',ship);cargo=group('97 | Freight pods',ship);legs=group('98 | Landing feet',ship)
carrier=local(ship,'Meridian | Landing controls',5260,1070,1.74);carrier.rotation_euler.z=-.26
def loft(b,m,stations,x=0,n=32):
 def sp(v):return copysign(abs(v)**.68,v)
 b.rings(m,[[(x+w*sp(cos(tau*i/n)),y,z-h*sp(sin(tau*i/n))) for i in range(n)] for y,w,z,h in stations])
b=piece(body,'Pearl shell',carrier)
profile=[(-250,6,64,4),(-247,26,64,12),(-238,47,64,21),(-224,64,64,28),(-197,80,64,35),(-155,94,64,40),(-98,99,64,42),(110,99,64,42),(195,88,64,37),(233,74,64,31),(250,62,64,24)]
loft(b,silver,profile)
loft(b,slate,[(y,w+1.2,56,6) for y,w,z,h in profile[1:]])
loft(b,grey,[(-219,40,44,9),(-165,76,40,18),(155,76,40,18),(235,61,44,12)])
loft(b,slate,[(-190,21,94,5),(-164,44,103,13),(-113,51,106,16),(32,49,105,9),(107,32,101,5)])
loft(b,ivory,[(-170,32,111,4),(-127,48,117,10),(-52,47,115,10),(40,36,109,5)])
b.box(cyan,0,-171,105,67,4,3)
for sign in [-1,1]:
 b.box(gold,sign*37,-35,112,4,192,3)
 for j in range(5):b.box(slate,sign*32,92+j*21,103,40,10,5)
b.finish()
for a in [-1,1]:
 b=piece(cargo,'Port nacelle' if a<0 else 'Starboard nacelle',carrier);x=102*a
 loft(b,slate,[(-184,9,57,11),(-157,23,58,20),(153,23,58,20),(202,19,58,15)],x)
 for j in range(7):
  y=-126+j*46
  loft(b,clay if j in [0,6] else grey,[(y-21,24,59,22),(y-18,28,59,27),(y+18,28,59,27),(y+21,24,59,22)],x)
  b.box(gold,x,y,85,32,5,2);b.box(black,x+27*a,y,53,3,27,12);b.box(lit,x+29*a,y,61,1,20,1.3)
 b.finish()
 for j,y in enumerate([-147,147]):
  x=a*76;b=piece(legs,('Left' if a<0 else 'Right')+(' nose' if j==0 else ' aft'),carrier)
  b.box(slate,x,y,0,34,42,5);b.box(gold,x,y,5,29,37,2)
  for yy in [y-10,y+10]:b.drum(grey,x,yy,7,8,35);b.drum(black,x,yy,16,11,24)
  b.finish()
for f,z in [(1,3400),(5700,1120),(6200,555),(6370,305),(6450,194),(6510,116),(6560,62),(6600,30),(6630,13),(6650,5.3),(6664,1.82),(6674,.46),(6684,0),(7200,0)]:
 carrier.location.z=(1.74+z)/U;carrier.keyframe_insert('location',index=2,frame=f)
ad=carrier.animation_data;fc=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves[0]
for p in fc.keyframe_points:p.interpolation='LINEAR'
for title,f in [('Transport descent',6450),('Berth in view',6570),('Touchdown',6684)]:s.timeline_markers.new(title,frame=f)
s.frame_set(1)
D.texts['START HERE.txt'].write('\nPORT LANDING\nJump to 6510 in the pilot camera. Touchdown at 6684. Collection 91 contains the new work. Move the entire ship with Meridian | Landing controls. Only Z is keyed. 92 red barracks, 93 standards, 94 blue Fedaykin hall, 95 transport. All are basic proxies. Save a new version before edits.\n')
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=True,compress=True)

