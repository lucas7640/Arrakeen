from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
from collections import Counter
W=out/'Roads129';W.mkdir(exist_ok=True)
source=out/'Arrakis_1_28_1_West_Market.blend'
DEST=out/'Arrakis_1_29_1_Crossroads.blend'
def geo(c):return [o for o in c.objects if o.type=='MESH' and not o.hide_render]

import bmesh,os
sys.path.insert(0,str(W/'deps'))
import shapely as g
def read(n):return json.loads((W/(n+'.json')).read_text())
assert Path(D.filepath)==source and hashlib.sha256(source.read_bytes()).hexdigest()=='1900966f7f0eb0a8f059cfe3302b3255e3972496d29f5d0a272c7ba42c395995'
if '--output' in sys.argv:
 name=sys.argv[sys.argv.index('--output')+1]
 assert Path(name).name==name and name.endswith('.blend')
 DEST=out/name
assert not DEST.exists()
cache=np.load(W/'surface.npz')
sig=hashlib.sha256((W/'network.json').read_bytes()+(W/'profiles.json').read_bytes()).hexdigest()
assert str(cache['source'])==sig,'Rebuild the road cache with roads129.py first'
net=read('network');spec=read('profiles');qa=read('validated')
assert qa['errors']==0 and qa['paths']==len(net['paths'])
labels={'industrial':'Industrial road','main':'Main travel road','trail':'Trail road'}
def surface_mat(k,settings):
 m=mat(labels[k],settings['color'])
 m.name='Crossroads | '+labels[k]
 m['profile']=k
 tree=m.node_tree;node=tree.nodes.new;link=tree.links.new
 def N(key,title,x,y):
  n=node('ShaderNode'+key);n.name=n.label=title;n.location=(x,y);return n
 bs=tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.82
 geo=N('NewGeometry','World metres',-1060,-230)
 noise=N('TexNoise','Aggregate grain',-820,-240);noise.inputs['Scale'].default_value=settings['grain']*U;noise.inputs['Detail'].default_value=3.3
 link(geo.outputs['Position'],noise.inputs[0])
 att=N('Attribute','Edge band',-1060,100);att.attribute_name='inlay'
 mix=N('MixRGB','Surface and edging',-800,90)
 mix.inputs[1].default_value=(*settings['color'],1);mix.inputs[2].default_value=(*settings['rim'],1)
 link(att.outputs['Fac'],mix.inputs[0])
 gain=N('MapRange','Grit contrast',-565,-250)
 gain.inputs[3].default_value=1-settings['grit'];gain.inputs[4].default_value=1+settings['grit']
 link(noise.outputs[0],gain.inputs[0])
 tint=N('MixRGB','Stone',-310,70);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.
 link(mix.outputs[0],tint.inputs[1]);link(gain.outputs[0],tint.inputs[2]);link(tint.outputs[0],bs.inputs['Base Color'])
 bump=N('Bump','Grit depth',-275,-320)
 bump.inputs['Strength'].default_value=settings['grit'];bump.inputs['Distance'].default_value=.026
 link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
 return m
mats={k:surface_mat(k,v) for k,v in spec.items()}
retired=[];slabs=[]
def retire(o):
 retired.append(o.name);o.hide_viewport=True;o.hide_render=True
def island_filter(o,choose):
 # Separate loose parts of combined architecture meshes without touching adjacent walls or lights.
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
 seen=set();gone=[];p=pts(o)
 for v in bm.verts:
  if v in seen:continue
  seen.add(v);q=[v];piece=[]
  while q:
   u=q.pop();piece.append(u)
   for e in u.link_edges:
    x=e.other_vert(u)
    if x not in seen:q.append(x);seen.add(x)
  a=p[[u.index for u in piece]]
  if choose(*a.mean(0),*np.ptp(a,axis=0)):gone+=piece
 if gone:
  if len(gone)==len(bm.verts):retire(o)
  else:
   bmesh.ops.delete(bm,geom=gone,context='VERTS')
   bm.to_mesh(o.data);o.data.update()
 bm.free()
def industrial(o):
 if o.hide_render:return
 o.data.materials.clear();o.data.materials.append(mats['industrial']);slabs.append(o.name)
for i in (114,116,131,161,205,334,382):
 for o in geo(gid(i)):
  if i==334 and ('Dust limestone' in o.name or 'Niche lamp' in o.name):continue
  retire(o)
for i in range(383,388):
 for o in geo(gid(i)):
  if o.name.startswith('Wards • entries'):retire(o)
for i in (132,155,153,221,222,223,224,227,228,301,304,324,325,326,351,391,393,396,401,402,404,405,421,422,426):
 for o in geo(gid(i)):
  n=o.name;end=n.split(' | ')[-1].split('.')[0]
  if i==228 and 'Guest promenade' in n:retire(o)
  if i==221 and n.startswith('Saffron Way') and end in ('Dust limestone','Umber paving','Saffron lining'):retire(o)
  if i==221 and n.startswith('Saffron Way') and end in ('Palm lattice','Niche lamp'):
   island_filter(o,lambda x,y,z,w,d,h:y>8290 or abs(y-7510)<16 or abs(y-7465)<16)
  if i==304 and end=='03 Atreides racing green':
   island_filter(o,lambda x,y,z,w,d,h:abs(y-7593)<1 and w>350)
  if i==304 and end in ('Dust limestone','Chalk coping'):
   island_filter(o,lambda x,y,z,w,d,h:abs(abs(x)-500)<3 and 7360<y<7600)
  if i==325 and 'Transit • central walk' in n:
   if end=='Waystone':retire(o)
   if end=='Umber paving':island_filter(o,lambda x,y,z,w,d,h:d<90 or w<100)
   if end in ('Saffron lining','Gold inlay'):island_filter(o,lambda x,y,z,w,d,h:z<1.2)
   if end=='Dust limestone':island_filter(o,lambda x,y,z,w,d,h:z<1.1 and w<50)
  if i==402 and 'Pool • return lanes' in n:
   if end in ('Citadel • Cast apron','Citadel • Dust canvas'):retire(o)
   if end=='Citadel • Sand bronze':island_filter(o,lambda x,y,z,w,d,h:z<1)
  if i==402 and 'East • parade ground' in n and 'Cast apron' in n:island_filter(o,lambda x,y,z,w,d,h:min(w,d)<60 and max(w,d)>90)
  if i==396 and 'Cast apron' in n:island_filter(o,lambda x,y,z,w,d,h:(abs(x-4763)<1 and d>170) or (abs(y+14123)<1 and d<25))
  if i==393 and 'Cast apron' in n:
   island_filter(o,lambda x,y,z,w,d,h: (min(w,d)<43 and max(w,d)>88))
  if i==401 and 'Long barracks' in n and 'Cast apron' in n:island_filter(o,lambda x,y,z,w,d,h:d>105 and w<70)
  if ('Cast apron' in n or (i in [132,155,153,221,222,223,224,227,301] and end in ('Waystone','Umber paving','Slate') and (i!=221 or 'Saffron Way' in n) and (i==153 or end!='Slate')) or (i in [304,324,326] and end=='Slate') or (i==351 and end=='Single deck')):industrial(o)
print('Legacy and pad counts',len(retired),len(slabs),flush=True)

def level(xy):
 x,y=xy.T;ax=abs(x);z=np.full(len(x),.051)
 def grade(q):return np.clip(q,0,1)
 def rise(a):np.maximum(z,a,out=z)
 rise(.22*grade((y-6810)/110)*grade((2140-ax)/40))
 rise(.38*grade((y-6910)/42)*grade((2140-ax)/40))
 # The two sloped flight terrace accessways start clear of the transverse lanes.
 rise(grade((y-7479)/12)*grade((7614-y)/4)*grade((527-ax)/10)*(.38+44.23*grade((ax-80)/378)))
 rise(.57*grade((y-7290)/15)*grade((7386-y)/8)*grade((60-abs(x-326))/13))
 rise(.57*grade((34-abs(y-7111))/12)*grade((570-x)/18)*grade((x-510)/14))
 rise(.226*grade((x-3980)/75)*grade((y+3120)/48)*grade((-2920-y)/51))
 rise(.55*grade((x-3790)/30)*grade((4200-x)/37)*grade((y+4770)/50)*grade((-4250-y)/50))
 rise(.34*grade((x-3780)/50)*grade((y+5800)/65)*grade((-3140-y)/40))
 rise(1.1541*grade((x-3915)/80)*grade((6400-x)/46)*grade((y+5685)/96)*grade((-3800-y)/44))
 rise(2.112*grade((x-4410)/126)*grade((y+6370)/38)*grade((-6185-y)/35))
 rise(.051+32.18*grade((-13779-y)/151)*grade((x-4410)/30))
 rise(32.38*grade((-14075-y)/27)*grade((y+14136)/16)*grade((48-abs(x-4617))/16))
 rise(32.23*grade((-14940-y)/100)*grade((x-4240)/85))
 return z
def bake(col,k):
 d=D.meshes.new('Crossroads • '+labels[k]);v=cache[k+'xy'];faces=cache[k+'tri']
 top=np.column_stack((v,level(v)))/U
 sides=cache[k+'side'];p=sides.reshape(-1,2)
 lip=np.column_stack((p,level(p)))/U
 skirt=lip.copy();skirt[:,2]=-.20
 verts=np.vstack([top,lip,skirt]);verts[:,:2]+=[X,Y]
 # Keep a continuous fascia with no internal dividers.
 a=np.arange(len(top),len(top)+len(p),2,dtype=np.int32)
 ff=np.vstack([faces,np.stack([a,a+1,a+len(p)],1),np.stack([a+len(p),a+1,a+1+len(p)],1)])
 d.vertices.add(len(verts));d.vertices.foreach_set('co',verts.astype('f').ravel())
 d.loops.add(ff.size);d.polygons.add(len(ff))
 d.loops.foreach_set('vertex_index',ff.astype('i').ravel());d.polygons.foreach_set('loop_start',np.arange(0,ff.size,3,dtype='i'))
 d.update(calc_edges=True)
 att=d.attributes.new('inlay','FLOAT','FACE');att.data.foreach_set('value',np.r_[cache[k+'inlay'],np.zeros(len(ff)-len(faces),np.float32)])
 d.materials.append(mats[k]);o=obj(col,labels[k]+' • shared surface',d)
 o['road type']=k;o['profile']=json.dumps(spec[k]);o['triangles']=len(faces)
 print(k,len(v),len(ff),flush=True)
def guides(col,k):
 cu=D.curves.new(labels[k]+' • paths','CURVE');cu.dimensions='3D'
 routes=[r['points'] for r in net['paths'] if r['type']==k]
 lengths=[len(r) for r in routes];v=np.vstack(routes)
 a=np.column_stack([v/U+[X,Y],(level(v)+.13)/U,np.ones(len(v))]).astype('f')
 start=0
 for n in lengths:
  sp=cu.splines.new('POLY');sp.points.add(n-1);sp.points.foreach_set('co',a[start:start+n].ravel());start+=n
 o=obj(col,labels[k]+' • editable paths',cu);o['road type']=k;o.hide_render=True;o['routes']=len(routes)
# Cut a shallow roadbed through only those desert triangles which enter the right of way.
lines=np.array([g.LineString(r['points']) for r in net['paths']])
types=np.array([r['type'] for r in net['paths']])
tree=g.STRtree(lines)
def grade_pass():
 masks=[]
 for k in spec:
  part=lines[(types==k)&(g.bounds(lines)[:,1]<-7880)]
  if len(part):masks.append(g.buffer(part,spec[k]['width']/2+1))
 footprint=g.union_all(np.concatenate(masks))
 g.prepare(footprint);edited=0
 for i in (23,24,201,202,302):
  for o in geo(gid(i)):
   p=pts(o);x,y,z=p.T
   if not ((y<-7650)&(x>-1200)&(x<6500)&(y>-15500)).any():continue
   d=o.data;d.calc_loop_triangles();tri=np.empty((len(d.loop_triangles),3),'i')
   d.loop_triangles.foreach_get('vertices',tri.ravel())
   ok=(y<-7470)&(x>-1800)&(x<7400)&(y>-16150)
   sub=tri[ok[tri].any(1)]
   hit=g.intersects(footprint,g.polygons(p[sub,:2]))
   if not hit.any():continue
   jj=np.unique(sub[hit]);jj=jj[z[jj]>-.05]
   if not len(jj):continue
   if d.users>1:d=d.copy();o.data=d
   inv=o.matrix_world.inverted()
   for j in jj:d.vertices[j].co=inv@Vector(pos(x[j],y[j],-.052))
   d.update();edited+=len(jj)
 print('Roadbed clearance',edited,flush=True)
grade_pass()
roads=group('443 | Crossroads • three shared profiles')
paths=group('444 | Crossroads • path controls',roads);paths.hide_render=True;paths.hide_viewport=True
for k in spec:bake(roads,k);guides(paths,k)
drays=read('drays')
for o in gid(410).all_objects:
 i=o.get('Dray ID')
 if not i or i==1:continue
 r=drays[i-1];p=g.Point(r['x'],r['y']);j=tree.nearest(p);line=lines[j];k=types[j]
 t=line.project(p);a=np.array(line.interpolate(t).coords[0]);d=np.array(p.coords[0])-a
 maxoff={'main':7.5,'industrial':6.0,'trail':.48}[k]
 x,y=a+d*min(1,maxoff/max(.0001,np.linalg.norm(d)))
 h=float(level(np.array([[x,y]]))[0])
 r.update(x=x,y=y,z=h,ground=labels[k],route=int(j));r.pop('strip',None);r.pop('polygon',None)
 o.location=pos(x,y,h)
s['Transit placements']=json.dumps(drays)
for f in ['profiles.json','network.json','validated.json']:
 t=D.texts.new('Crossroads • '+f);t.write((W/f).read_text());t.use_fake_user=True
s['Crossroads']=json.dumps(dict(source=source.name,sha=sig,slabs=slabs,retired=retired,**qa))
bpy.context.view_layer.update()
assert not DEST.exists(),DEST
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,copy=True)
print(DEST,hashlib.sha256(DEST.read_bytes()).hexdigest())
