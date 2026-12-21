"""Finish only the new city, using the backed-up 1.22.1 file as the input."""
from pathlib import Path
exec(Path(__file__).with_name('assembly123.py').read_text(encoding='utf-8-sig'))
assert catalog==json.loads((W/'library.json').read_text())
# A warm mineral palette, with the chalk wash surviving longest near the palace.
# Colour, scale and roughness are continuous in world space across the district borders.
finishes={}
def finish(m):
 if m in finishes:return finishes[m]
 linen=m in [indigo,madder,awn,ochre]
 if not linen and m not in [sand,lime,earth,shell,cream,red,pave,wood,road,silt] and not any(n in m.name.lower() for n in ['plaster','coping','sienna','render','stucco','chalk','adobe','limestone']):return m
 new=m.copy();new.name='Wards | '+m.name.split(' | ')[-1]
 finishes[m]=new
 nt=new.node_tree;N=nt.nodes.new;link=nt.links.new
 def node(k,x,y,label):
  n=N('ShaderNode'+k);n.location=(x,y);n.label=label;return n
 bs=nt.nodes.get('Principled BSDF')
 bs.location=(740,30);nt.nodes.get('Material Output').location=(1050,30)
 rgb=np.array(bs.inputs[0].default_value[:3])
 p=node('NewGeometry',-1100,140,'World metres × ⅔').outputs['Position']
 def noise(scale,y,label):
  t=node('TexNoise',-800,y,label);link(p,t.inputs[0])
  t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=3.4;t.inputs['Roughness'].default_value=.66
  return t.outputs['Fac']
 pat=noise(.168 if not linen else .84,230,'Wind scouring')
 fine=noise(18 if not linen else 54,-230,'Quartz and fibres')
 d=node('VectorMath',-800,490,'Palace centre');d.operation='DISTANCE';link(p,d.inputs[0]);d.inputs[1].default_value=pos(*orient(0,390,0))
 fall=node('MapRange',-570,510,'Outside exposure');link(d.outputs['Value'],fall.inputs[0])
 for j,v in enumerate((460,4900,.37,1.0),1):fall.inputs[j].default_value=v
 fringe=fall.outputs[0]
 mask=node('ValToRGB',-540,130,'Sand deposits')
 for e,t,v in zip(mask.color_ramp.elements,[.377,.612],[.08,1.0]):
  e.position=t;e.color=(v,v,v,1)
 link(pat,mask.inputs[0])
 mix=node('Math',-220,290,'Loss of lime wash');mix.operation='MULTIPLY'
 link(fringe,mix.inputs[0]);link(mask.outputs[0],mix.inputs[1])
 blend=node('MixRGB',15,300,'Chalk and oxidised clay')
 link(mix.outputs[0],blend.inputs[0])
 blend.inputs[1].default_value=(*np.minimum(1,rgb*1.09),1)
 worn=rgb*(.61,.51,.44)+(.053,.025,.013) if not linen else rgb*.61+(.18,.091,.046)
 blend.inputs[2].default_value=(*worn,1)
 grain=node('MixRGB',320,190,'Pores in the surface');grain.blend_type='MULTIPLY';grain.inputs[0].default_value=.35
 link(blend.outputs[0],grain.inputs[1]);link(fine,grain.inputs[2]);link(grain.outputs[0],bs.inputs['Base Color'])
 rough=node('MapRange',255,-60,'Polish to powder');link(mix.outputs[0],rough.inputs[0])
 rough.inputs[3].default_value=.64;rough.inputs[4].default_value=.94;link(rough.outputs[0],bs.inputs['Roughness'])
 bump=node('Bump',320,-380,'Fine grit');bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.008 if linen else .024
 link(fine,bump.inputs['Height']);link(bump.outputs['Normal'],bs.inputs['Normal'])
 return new
def coat(o):
 for i,m in enumerate(o.data.materials):
  if m and not m.name.startswith('Wards | '):o.data.materials[i]=finish(m)
for o in list(parts.values())+list(routes.objects):coat(o)
print('Surfaces',len(finishes),flush=True)
rng.seed(cfg['seed']+729)
def souk(collection,rows,detail):
 b=Batch(collection,'Palace • spice and textile stalls' if detail else 'Neighbourhood • traders')
 count=0
 for x,y,a,n,step in rows:
  l=Lot(b,x,y,a)
  box=l.box;drum=l.drum
  box(shell,0,0,-.1,n*step,6.4,.24)
  mbase=pick([awn,ochre,indigo,madder,awn,earth,jade])
  for j in range(n):
   count+=1
   u=(j-(n-1)/2)*step;w=step-rand(.05,.33);h=rand(3.48,4.62);m=pick([mbase,mbase,mbase,awn,madder,ochre,jade,indigo])
   l.cloth(m,u,0,h,w,6.1,.52)
   for du in [-1,1]:
    for vv in [-2.9,2.9]:box(wood,u+du*w*.49,vv,.14,.119,.126,h+.2)
    box(wood,u+du*w*.49,0,h-.24,.125,6.36,.27)
   box(wood,u,-1.3,.14,w*.82,1.32,1.03)
   box(earth,u,-1.3,1.16,w*.86,1.41,.12)
   box(wood,u,2.22,.14,w*.86,1.25,1.89)
   if detail:
    box(wood,u,1.32,2.01,w*.86,.96,.16)
    box(copper,u,-2.02,1.16,w*.84,.076,.055)
    # Edge stitch follows the curve of the canopy, leaving open air at the counter.
    for k in range(8):
     u1=u+w*(k/8-.5);u2=u1+w/8
     def e(v):return h-.24-.52*(1-4*((v-u)/w)**2)
     v0,ff=b.b[mbase if k%3 else cream];k0=len(v0)
     v0.extend([(*l.xy(p,-3.05),e(p)-r) for p,r in [(u1,0),(u1,.29),(u2,.29),(u2,0)]])
     ff.append((k0,k0+1,k0+2,k0+3))
    for k in range(4):
     xx=u+(.19*w)*(k-1.5)
     drum(wood,xx,-1.4,1.27,.411,.27,10)
     l.prism(pick([ochre,copper,madder,earth,lime]),xx,-1.4,1.54,.71,.71,rand(.24,.55),.28,.06)
     drum(copper,xx,-1.4,1.502,.426,.049,10)
     if j%3==1:
      box(wood,xx,1.32,2.18,.075,.19,1.16)
      for pp in range(2):box(pick([ochre,awn,indigo,earth]),xx,1.30,2.15+.2*pp,.72,.53,.18)
     box(pick([m,mbase,red,awn]),xx,1.49,.75,.81,.21,rand(1,1.96))
     if k%2==0:
      box(ochre,xx,1.366,1.22,.75,.052,.061)
      box(ochre,xx,1.366,1.08,.75,.052,.038)
    for v in [-.26,.7]:
     drum(earth,u+w*.36,v,.14,.42,.74,12);drum(lime,u+w*.36,v,.85,.36,.14,12)
    box(wood,u+w*.394,-2.44,h-.97,.052,.052,.72)
    box(wood,u+w*.398,-2.44,h-.26,1.34,.09,.116)
    drum(lamp,u+w*.394,-2.44,h-1.23,.147,.34,8)
   else:
    box(pick([ochre,red,awn]),u,-1.27,1.27,w*.66,.85,.43)
 b.flush();return count

royalCount=souk(zones[0],P['central'],True)
# Woven shading over short sections of the inner aisles keeps the central ceremonial way clear.
b=Batch(zones[0],'Spice lane • evening shade')
for sign in [-1,1]:
 for j,y in enumerate([-570,-505,-424,-365]):
  l=Lot(b,*orient(41.5*sign,y,0)[:2],rot)
  for v in [-4,4]:
   for u in [-2.7,2.7]:
    l.box(wood,u,v,-.02,.17,.17,6.14)
    l.drum(shell,u,v,-.04,.245,.42,8)
    l.drum(copper,u,v,6,.136,.37,8)
   l.box(wood,0,v,5.0,5.71,.16,.19)
  for u in [-2.7,2.7]:
   l.box(wood,u,0,5.73,.20,8.42,.32)
   for v in [-4,-1.37,1.37,4]:
    l.box(copper,u,v,5.65,.225,.14,.69)
  for k in [-1,0,1]:l.cloth([awn,ochre,red,awn][j],0,k*2.74,6.02,5.53,2.59,.92)
b.flush()

for col in zones:
 for o in col.objects:
  if not o.get('settlement module'):coat(o)
# Add loose goods, patched walls and signs of habitation within the measured parcel bounds.
# Local coordinates refer to the original slab datum, including its ground offset.
def furnished(n,o):
 cat,w,d,h,wear=catalog[n];b=Batch(library,n);l=Lot(b)
 box=l.box;dr=l.drum
 if n.startswith(('Terrace','Grand')):
  big=n.startswith('Grand');i=int(n[5:] if big else n[7:])%4
  h1=([29,35,25,31] if big else [18,23,18,21])[i];h2=h1-3*(i%3+1)
  span,wid=(18,17) if big else (13,12)
  for side in (-1,1):
   u=side*((w-wid)/2-1)
   def front(x,y,width,height):
    for j,z in enumerate(np.arange(3.1,height-1.,4.1)):
     box(wood,x,y-.075,z+.08,width*.88,.29,1.04)
     for k in range(max(3,int(width/4.3))):
      t=x+width*(k/(max(3,int(width/4.3))-1)-.5)*.8
      box(lime,t,y-.22,z+.08,.69,.25,1.15)
     if j==0 or (j+i)%4==0:
      box(shell,x,y-.37,z-.48,width*.79,1.18,.31)
      box([madder,awn,ochre,indigo][i],x,y-.84,z-.17,width*.75,.16,.75)
      for k in (-.37,.37):box(wood,x+k*width,y-.49,z-.22,.19,.86,.97)
   front(u,-d/2+1,wid,h2 if side<0 else h1-3)
   if big or i in (1,2):
    bw=w*.5-wid-5.1
    front(side*(4.1+bw*.5),-d/2+1.4,bw,h2-3)
    box(jade,side*3.79,-d/2+1.11,.24,.32,.29,5.32)
    box(lamp,side*3.79,-d/2+.96,4.22,.27,.15,.74)
  if big or i in (1,2):
   box(wood,0,-d/2+1.32,5.58,9.22,.65,.48)
   box([madder,awn,ochre,indigo][i],0,-d/2+1.32,6.06,6.82,.32,1.62)
   for k in [-2.63,-1.4,0,1.4,2.63]:box(cream,k,-d/2+1.11,6.44,.22,.18,.87)
 elif n.startswith('Cottage'):
  i=int(n[-1]);side=1 if i%2 else -1
  u=-side*(w*.5-5.9);v=-d*.26
  z=.235
  for k in range(2+i%3):
   x=u-2.7+k*1.37;y=v+1.49
   dr(earth,x,y,z,.5,.89,10);dr(wood,x,y,z+.78,.531,.1,10);dr(shell,x,y,z+.88,.38,.21,10)
  box(wood,u,v-.17,z,5.67,1.33,.28)
  box([madder,indigo,ochre][i%3],u,v-.17,z+.27,5.71,1.33,.08)
  v=-5.1-(d-11.6)*.5
  for j in range(3):
   box([sand,lime,earth][(i+j)%3],side*(w/2-5.53)+j*.38,v+.06,.26+j*.66,4.1-.56*j,.32,.74)
  box(wood,side*(w/2-4.8),v+.05,2.63,3.8,.54,1.15)
  for j in range(6):box(lime,side*(w/2-4.8)-1.6+j*.61,v-.21,2.63,.137,.13,1.19)
 elif n.startswith(('Store','Artisan')):
  for j in [-1,1]:
   for k in range(3):
    z=.225+(k//2)*1.3;x=j*(21.6-k%2*2.78);v=-12.1
    box(wood,x,v,z,2.64,2.1,1.3)
    for side in (-1,1):box(copper,x+side*.97,v,z,.08,2.13,1.33)
 elif n.startswith(('Merchant','Tea','Exchange')):
  hall=n.startswith('Exchange');v=-d*.26
  h=(20+int(n[-1])%3*3) if hall else (9+3.6*(int(n[-1])%3))
  y=d*.005
  for j,z in enumerate(np.arange(2.35,h-1.1,3.85)):
   for u in np.linspace(-w*.369,w*.369,9 if hall else 7):
    if j==0 and abs(u)<10:continue
    box(wood,u,y-.16,z,2.53,.37,1.85)
    box(cream,u,y-.52,z+1.67,3.08,1.29,.23)
    for t in [-.7,0,.7]:box(earth,u+t,y-.36,z,.15,.16,1.69)
  for sign in [-1,1]:
   for u in np.arange(.05*w,w*.4,3.85)*sign:
    box(wood,u,d*.465,h-3.26,1.67,.72,1.33)
   box(earth,sign*w*.37,y-.89,5.1,1.04,1.54,h-4.88)
   box(copper,sign*w*.37,y-1.67,6.4,.56,.135,h*.38)
  for j in range(6 if hall else 4):
   x=(j-(2.5 if hall else 1.5))*(9 if hall else w/4.32)
   y=v-3.97
   sw=8.72 if hall else w/4.4;front=v-(6.5 if hall else 5.3);height=5.4 if hall else 4.36
   for k in range(12):
    u=(k+.5)/12-.5;z=height-.24-.94*(1-4*u*u)
    box([madder,indigo,ochre,jade][j%4],x+sw*u,front,z-.3,sw/12+.02,.056,.4+abs(u)*.22)
    box(cream,x+sw*u,front-.03,z-.21,sw/12,.065,.046)
   for sign in [-1,1]:
    box(wood,x+sign*(sw*.49-.3),front,height-1.12,.8,.149,.14)
    box(wood,x+sign*(sw*.49-.58),front,height-1.75,.045,.08,.73)
    dr(lamp,x+sign*(sw*.49-.58),front,height-1.86,.122,.42,8)
   for sign in (-1,1):
    dr(wood,x+sign*3.5,y,.235,.42,.89,9)
    dr(ochre,x+sign*3.5,y,1.11,.48,.13,9)
   if n.startswith('Tea'):
    for k in range(4):
     dr(copper,x+cos(1.57*k)*.86,v+sin(1.57*k)*.86,1.28,.19,.25,9)
   else:
    for k in range(4):
     u=x+1.68*(k-1.5)
     box([indigo,madder,awn,ochre][(k+j)%4],u,v+2.22,.55,1.52,.16,2.18)
     for t in [1.01,1.23,2.4]:box(ochre,u,v+2.13,t,1.49,.05,.068)
 elif n.startswith('Square'):
  for i in (-22,22):
   for j in range(5):
    v=j*7-14;dr(wood,i,v,.422,1.34,.89,12)
    for side in (-1,1):box(earth,i+side*2.3,v,.421,.77,3,.63)
 if not b.b:return
 vs,ff=unpack(o);mats=[];faces=[];indices=[]
 for m,(v,f) in b.b.items():
  k=len(vs);vs.extend(v);ff[finish(m)].extend(tuple(k+q for q in p) for p in f)
 for m,f in ff.items():
  indices.extend([len(mats)]*len(f));mats.append(m);faces.extend(f)
 a=np.array(vs)
 assert np.all(np.abs(a[:,:2])<=np.array([w,d])*.5+.01),n
 m=D.meshes.new('Furnished • '+n);m.from_pydata((a/U).tolist(),[],faces)
 for mat0 in mats:m.materials.append(mat0)
 m.polygons.foreach_set('material_index',np.asarray(indices,np.int32));m.update();o.data=m
for n,o in parts.items():
 furnished(n,o)
 # The city sand plane is 60 mm below datum. Lower just the underside of each base.
 v=attr(o.data,'position')
 low=v[:,2]<(.011/U)
 v[low,2]=-0.24/U
 o.data.vertices.foreach_set('co',v.ravel());o.data.update()
 assert all(-.24*r[-1]<-.06 for (z,name),rows in groups.items() if name==n for r in rows)
for o in zones[0].objects:
 if o.name.startswith('Spice lane'):
  for v in o.data.vertices:
   if v.co.z<0:v.co.z=-.153/U
  o.data.update()
# Soft sky bounce from the open end of the alleys. Keep the original sunset, flight and cameras.
light=D.lights.new('Wards | Sand bounce','SUN');light.energy=1.07;light.angle=radians(39);light.color=(1,.81,.66)
fill=obj(root,'Wards | Sand bounce',light)
fill.rotation_euler=Vector((-.13,1,-.68)).to_track_quat('-Z','Y').to_euler()
bpy.context.view_layer.update()
print('Royal street',royalCount,'stalls',len(finishes),'surface variants',flush=True)
DEST=ROOT/'Arrakis_1_23_2_Five_Districts.blend'
s['Five districts • version']='1.23.2'
info=dict(config=cfg,district_counts=P['stats'],modules=len(parts),plots=len(P['plots']),stalls=royalCount,centers=len(P['centers']),new_paths=len(P['network']),connections=len(extra),aprons=len(drives),retired=retired)
s['Five districts • distribution']=json.dumps(info)
D.texts.new('Read me • Five districts').write("""Arrakeen / Five districts   1.23.2
Open collection 380. The five districts share the hidden masters in 381.
382 holds new local roads. In 383 to 387 each vertex is a linked building.
The Rotation and Scale vector attributes are per plot. The original flight is intact.
See Wards123/README.md beside this blend file for the survey, settings and regeneration guide.
"""+json.dumps(info,indent=2))
if '--save' in sys.argv:
 stem=options('--output',DEST.stem)
 assert stem.startswith('Arrakis_') and Path(stem).name==stem and '.' not in stem
 DEST=ROOT/(stem+'.blend')
 if DEST.exists():raise FileExistsError(DEST)
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(DEST),copy=True,compress=True)
 print('Wrote',DEST,DEST.stat().st_size,flush=True)
