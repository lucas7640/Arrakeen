# Side ridge behind the western apron. Open saddle under the returning craft.
from mathutils import noise
from mathutils import Vector
def ridge():
 rng=np.random.default_rng(124533)
 pitch=10
 xs=np.arange(1210,5961,pitch);ys=np.arange(-17600,-14319,pitch)
 x,y=np.meshgrid(xs,ys)
 def smooth(q):
  q=np.clip(q,0.,1.);return q*q*(3-2*q)
 def ran(sp,stretch=1):
  A=(x-xs[0])/sp;B=(y-ys[0])/(sp*stretch)
  ii=A.astype(int);jj=B.astype(int);fx=smooth(A-ii);fy=smooth(B-jj)
  v=rng.uniform(-1,1,(jj.max()+2,ii.max()+2))
  return sum((fx if i else 1-fx)*(fy if j else 1-fy)*v[jj+j,ii+i] for i in [0,1] for j in [0,1])
 a=ran(140);b=ran(61);c=ran(23);d=ran(15)
 X=x+61*a+18*b+8*c;Y=y+52*ran(150)+24*ran(59)+7*ran(26)
 z=x*0.
 for u,v,w,h,peak in [(2440,-15550,1140,1200,548),(2770,-15880,823,1080,688),(2960,-15120,485,830,337),(3360,-16340,850,700,475),(3920,-16460,1250,650,201),(4830,-16380,890,693,534),(5110,-16020,795,531,309),(2650,-15020,750,679,388),(2190,-16300,720,1050,328),(1800,-15490,452,781,190)]:
  q=np.maximum(0,1-np.sqrt(((X-u)/w)**2+((Y-v)/h)**2))
  z=np.maximum(z,peak*q**.81)
 z*=1+.141*a+.084*b+.038*c+.017*d
 z+=np.minimum(1,z/72)*(9*np.sin(z*.076+X*.009)+4*np.sin(z*.14-Y*.007)+6*d)
 dist=np.maximum(3211-x,-15860-y)
 # Blend to sand around the apron and leave the northern hamlet alone.
 z=z*smooth((dist+10+12*a)/297)*smooth((-y-14480)/364)*smooth((y+17590)/600)
 z=np.minimum(z,182+smooth((np.abs(x-(4020+(y+16000)*.37))-208)/450)*565)
 z-=13
 heights=z.copy()
 pts=np.column_stack((x.ravel(),y.ravel(),z.ravel()))
 idx=np.arange(z.size).reshape(z.shape)
 t=idx[:-1,:-1].ravel();w=len(xs)
 quads=np.stack((t,t+1,t+w+1,t+w),axis=1)
 faces=quads[z.ravel()[quads].max(1)>-11.98]
 ids,inv=np.unique(faces,return_inverse=True)
 me=D.meshes.new('Saffron | Leeward shelf')
 me.from_pydata([pos(*p) for p in pts[ids]],[],inv.reshape(-1,4).tolist());me.materials.append(D.materials['Ridge | Windblown sandstone'])
 me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
 me.update();assert not me.validate()
 ob=D.objects.new('Saffron | Southwest shoulder and flight saddle',me);parent.objects.link(ob)
 def summit(u,v):
  i=np.clip(np.rint((u-xs[0])/pitch).astype(int),0,len(xs)-1);j=np.clip(np.rint((v-ys[0])/pitch).astype(int),0,len(ys)-1)
  return np.maximum.reduce([heights[np.clip(j+dj,0,len(ys)-1),np.clip(i+di,0,len(xs)-1)] for dj in (-1,0,1) for di in (-1,0,1)])
 motion=np.load(R/'Efficiency132Route/moving.npy')
 q=motion[(motion[:,:,0]<5900)&(motion[:,:,3]>1250)&(motion[:,:,1]<-14410)&(motion[:,:,4]>-17600)&(motion[:,:,2]<830)]
 safe=np.minimum.reduce([v[:,2]-summit(v[:,0]*(1-i)+v[:,3]*i,v[:,1]*(1-j)+v[:,4]*j) for v in [q] for i in [0,.5,1] for j in [0,.5,1]])
 fr=np.load(R/'Efficiency132Route/frames.npy')
 gap=fr[:,4]-summit(fr[:,2],fr[:,3])
 involved=(fr[:,2]>1210)&(fr[:,2]<5961)&(fr[:,3]<-14410)&(fr[:,3]>-17600)
 assert min(safe)>0 and min(gap[involved])>0
 hits=[]
 for o in new:
  vs=verts(o);lo=vs.min(0);hi=vs.max(0)
  i=np.where(((q[:,:3]<hi)&(q[:,3:]>lo)).all(1))[0]
  if len(i):hits.append((o.name,len(i)))
 say('ridge',z.max(),'motions',hits,'camera',min(gap[involved]),'bounds',min(safe))
 dump('ridge.json',dict(peak=float(z.max()),frames=len(fr),assemblyBoundsFlags=hits,sampledRidgeFlags=int((safe<=0).sum()),cameraRidgeFlags=int((gap[involved]<=0).sum())))
ridge()
