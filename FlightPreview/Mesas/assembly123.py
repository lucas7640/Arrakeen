from pathlib import Path
exec(Path(__file__).with_name('modules123.py').read_text(encoding='utf-8-sig'))
def options(flag,default):
 return sys.argv[sys.argv.index(flag)+1] if flag in sys.argv else default
P=json.loads((W/(options('--plan','plan')+'.json')).read_text())
cfg=P['config']
zones=[group(str(383+j)+' | '+name,root) for j,name in enumerate(cfg['districts'])]
# Share libraries across the city and keep one editable point mesh per model per zone.
groups=defaultdict(list)
for z,n,x,y,a,sx,sy,sz in P['plots']:groups[z,n].append([x,y,a,sx,sy,sz])
for (z,n),data in sorted(groups.items()):
 o=plant(zones[z],cfg['districts'][z]+' • '+n,sources[n],data)
 o['settlement module']=n;o['plots']=len(data)
silt=mat('Fine sand tracks',(.58,.34,.192))
exec(Path(__file__).with_name('links123.py').read_text(encoding='utf-8-sig'))
extra,drives=approaches(P,catalog,json.loads((W/'survey.json').read_text()))
b=Batch(routes,'Wards • footpaths and collectors')
for j,(p,w) in enumerate(P['network']+extra):
 x,y=p[len(p)//2];r=hypot(x+68,y-384)
 z=.021+(j%13)*.00117
 m=road if r<2600 and w>=12 else (silt if r>5950 else pave)
 vv,ff=b.b[m];k=len(vv)
 b.line(m,p,w if r<5950 else w*.83,z)
 # Turn the edges down into the plain instead of hovering as a paper plane.
 count=len(vv)-k
 vv.extend((a,c,-.14) for a,c,_ in vv[k:])
 for t in range(k,k+count-2,2):
  ff.extend([(t,t+2,t+2+count,t+count),(t+1,t+1+count,t+3+count,t+3)])
 for t in (k,k+count-2):ff.append((t,t+count,t+count+1,t+1))
b.flush()
# Sloped, sand-set aprons stop short of the traffic lane. The lip overlaps the local pavement.
batches=[Batch(col,'Wards • entries') for col in zones]
for z,n,p,q,w,scale in drives:
 m=lime if z==0 else (shell if z<3 else silt)
 if n in ['Fire','Water','Watch','Caravan','Headquarters']:m=pave
 x,y=p;u,v=q;l=dist(p,q);sina=(v-y)/l;cosa=(u-x)/l
 high=.112*scale if n in ['Fire','Water','Watch','Caravan'] else .164*scale
 if n.startswith('Square'):high=.28*scale
 pts0=[(x+sina*w*.5,y-cosa*w*.5,high),(u+sina*w*.53,v-cosa*w*.53,.029),(u-sina*w*.53,v+cosa*w*.53,.029),(x-sina*w*.5,y+cosa*w*.5,high)]
 batches[z].rings(m,[[(a,b,-.128) for a,b,h in pts0],pts0])
for b in batches:b.flush()
bpy.context.view_layer.update()
print('City built',len(P['plots']),len(groups),len(P['network']),flush=True)
def spot(n,near=None):
 rows=[row[2:5] for row in P['plots'] if row[1]==n]
 return rows[0] if not near else min(rows,key=lambda a:dist(near,a[:2]))
def photo(name,where,eye,focus,mm):
 x,y,a=where
 look(name,(*local(x,y,a,*eye[:2]),eye[2]),(*local(x,y,a,*focus[:2]),focus[2]),mm)
