from pathlib import Path
import sys,hashlib
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
P='ARRAKIS_POP_PREVIEW_v1'
src=out/'Population_Source.blend';dst=out/'Arrakis_Population_Test.blend'
assert Path(D.filepath).resolve()==src.resolve() and not src.samefile(out/'Arrakis_Sunset.blend')
assert hashlib.sha256(src.read_bytes()).hexdigest().upper()=='E4415D2A1B5A1998E0B4A19074198520B3182900C199FC9BE0EB00507BAD9CA0'
assert s.name=='Scene' and s.unit_settings.scale_length==U and bpy.app.version[:2]==(5,3)
assert not any(c.name.startswith(P) for c in D.collections)
route=np.loadtxt(out/'formation.csv',delimiter=',',skiprows=1)[:,1:].reshape(-1,3)
anchors=['East court','Customs north'];seed=random.Random(397)
dg=bpy.context.evaluated_depsgraph_get()
occupied=[];spec=[]
def survey(x,y,Z,radius):
 d=float(np.linalg.norm(route-np.array(pos(x,y,Z)),axis=1).min())*U
 assert d>radius+20
 heights=[]
 for j in range(25):
  a=tau*j/24;rad=radius if j else 0;p=pos(x+cos(a)*rad,y+sin(a)*rad,Z+5)
  hit,pt,n,i,o,m=s.ray_cast(dg,Vector(p),Vector((0,0,-1)),distance=6/U)
  assert hit and n.z>.999 and abs(pt.z*U-Z)<.004,(pt,o,n,Z)
  heights.append(pt.z*U)
 assert max(heights)-min(heights)<.003
 return sum(heights)/len(heights),d
for j,label in enumerate(anchors):
 a=D.objects['Anchor | '+label];ox,oy,z=unit(a.location)
 w,d=a['usable metres']
 places=[(0,1.75),(-1.45,-.45),(.16,-.43),(1.55,-.51),(-1.73,-2),(.05,-2.21),(1.67,-2.06)]
 if j:places=[(0,1.58),(-1,-.48),(.95,-.52),(-.9,-1.86),(.95,-1.99),(-.84,-3.24),(.96,-3.43)]
 for k,(dx,dy) in enumerate(places):
  h=seed.uniform(1.57,1.86)
  if k:dx+=seed.uniform(-.083,.083);dy+=seed.uniform(-.091,.091)
  x=ox+dx;y=oy+dy;r=(.55 if k else (1.55 if j else 1.65))
  assert abs(dx)+r<w/2 and abs(dy)+r<d/2
  assert all(hypot(x-X0,y-Y0)>r+r0 for X0,Y0,r0 in occupied)
  occupied.append((x,y,r));Z,dist=survey(x,y,z,r)
  spec.append((j,k,x,y,Z,r,h,dist))
print('Floor and flight masks PASS',min(i[-1] for i in spec),flush=True)
root=group(P);C=[group(n,root) for n in ['CourtPeople','ArrivalPeople','VendorStalls','TradeProps']]
linen=mat('Wrap',(.81,.668,.436));indigo=mat('Indigo',(.043,.07,.117));red=mat('Oxide',(.54,.135,.051));och=mat('Saffron',(.76,.345,.052));cloth=mat('Canvas',(.54,.32,.168));jade=mat('Green cloth',(.036,.183,.136));wood=mat('Wood',(.167,.077,.034));iron=mat('Gunmetal',(.126,.132,.128),0,.51);light=mat('Lantern',(1,.44,.124),3)
for j,k,x,y,z,r,h,d in spec:
 b=Batch(C[j if k else 2+j],('Merchant' if not j else 'Freight')+f' {k:02}')
 if k==0 and not j:
  for a in [-1,1]:
   for l in [-1,1]:b.box(wood,x+a*1.02,y+l*.66,z,.085,.085,2.18)
  b.box(wood,x,y-.19,z,1.95,.65,.85)
  for i in range(7):
   X0=x+(i-3)*.354
   b.box(red if i%2 else och,X0,y,z+2.14,.354,1.8,.084)
   b.box(red if i%2 else och,X0,y-.879,z+1.97,.354,.04,.19)
   b.drum(linen,X0 if i in (1,2,3,4,5) else x+(i-3)*.26,y-.21,z+.85,.091,.12+.1*(i%2),10)
  for a in [-1,1]:b.drum(light,x+a*.83,y-.55,z+1.64,.082,.26,10)
 elif not k:
  b.box(iron,x,y,z,2.25,1.21,.19)
  for u,v,ht in [(-.56,0,.72),(.42,-.17,.52),(.42,.32,.83)]:
   b.box(wood,x+u,y+v,z+.19,.78,.47,ht)
   for a in [-1,1]:b.box(och,x+u+a*.25,y+v,z+.19,.054,.49,ht+.021)
   b.box(linen,x+u,y+v-.24,z+.31,.18,.015,.093)
 else:
  coat=[indigo,linen,jade,red,cloth,och][(k+j)%6];h0=h/1.74
  for a in [-1,1]:
   b.box(wood,x+a*.116,y+.01,z,.112,.23,.22*h0)
   b.drum(coat,x+a*.257,y,z+.65*h0,.063,.65*h0,8)
  b.rings(coat,[[(x+w*cos(i*tau/12),y+dep*sin(i*tau/12),z+Z*h0) for i in range(12)] for w,dep,Z in [(.29,.214,.10),(.258,.189,.45),(.194,.138,1),(.269,.169,1.32),(.14,.12,1.46)]])
  b.drum(wood,x,y,z+1.44*h0,.124,.22*h0,10);b.drum(linen if k%2 else indigo,x,y,z+1.57*h0,.146,.17*h0,10)
  b.drum(och if k%2 else linen,x,y,z+1.36*h0,.199,.126*h0,12)
  if j or k%2:b.box(wood,x+.307,y,z+.24*h0,.216,.28,.411*h0)
 b.flush()
bpy.context.view_layer.update()
for o in root.all_objects:
 pts=[unit(o.matrix_world@v.co) for v in o.data.vertices];index=int(o.name.split(' | ')[0].split()[-1]);j=int(o.name.startswith('Freight'))
 _,_,x,y,z,r,h,d=spec[7*j+index]
 assert max(hypot(p[0]-x,p[1]-y) for p in pts)<=r+.001
 assert min(p[2] for p in pts)>=z-.001
print('Actual extents fit disjoint pads',len(spec),'placements')
(out/'population.json').write_text(json.dumps(spec))
bpy.ops.wm.save_as_mainfile(filepath=str(dst),copy=True,relative_remap=True,compress=True)
