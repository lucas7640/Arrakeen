from lanes import *
bed=np.load(P/'bed.npy')
st=g.STRtree(g.polygons(bed[:,:,:2]))
def elevation(pts):
 z=np.full(len(pts),-1.)
 for k in range(0,len(pts),8000):
  q=pts[k:k+8000]
  ii,jj=st.query(g.points(q),predicate='intersects')
  a,b,c=bed[jj].transpose(1,0,2)
  p=q[ii]-a[:,:2];u=b-a;v=c-a
  cross=lambda x,y:x[:,0]*y[:,1]-x[:,1]*y[:,0]
  h=a[:,2]+(u[:,2]*cross(p,v)+v[:,2]*cross(u,p))/cross(u,v)
  np.maximum.at(z,k+ii,h)
 if (z<0).any():
  print('missing samples',len(z[z<0]),pts[z<0][:2])
  assert (z<0).sum()<.003*len(z)
  z[z<0]=np.interp(np.where(z<0)[0],np.where(z>=0)[0],z[z>=0])
 return z
def drive(i,d):
 xy=d[:,:2];yaw=d[:,2];speed=d[:,3];dist=d[:,4]
 # Follow the measured apron/ramp smoothly with the long body supported
 # by independent fore and aft fields. Pitch up on thrust, dip under braking.
 z=elevation(xy)
 grade=smooth(z,10.)
 fore=np.interp(dist+5.25,dist,grade)
 aft=np.interp(dist-5.25,dist,grade)
 slope=np.arctan2(fore-aft,10.50)
 accel=smooth(np.gradient(speed)*fps,10.)
 lat=smooth(speed*np.gradient(yaw)*fps,8.)
 roll=-lat*.018
 pitch=-slope-.006*accel
 t=np.arange(len(d))/fps
 # Uncorrelated, damped suspension motion, no height oscillation on the docked transport.
 lift=.024+.013*np.sin(t*1.65+i*3.25)+.006*np.sin(3.3*t+.37*i+.47*np.sin(t*.8))
 lev=.30*(fore+aft)+.40*grade+lift
 proxy=lev-z+.876-7.1*abs(pitch)-1.6*abs(roll)
 print(i,'surface',np.round([np.min(z),np.max(z)],3),'max step',np.amax(np.abs(np.diff(z))).round(3),'min pod',round(proxy.min(),3), 'pitch', round(np.max(np.abs(pitch))*57.296,2),'bank',round(np.max(np.abs(roll))*57.296,2),flush=True)
 return np.column_stack([xy,lev,roll,pitch,yaw]),z
if __name__=='__main__':
 src=np.load(P/'selected.npz');assert len(src.files)==39
 poses={};heights={}
 for i in range(2,41):poses[str(i)],heights[str(i)]=drive(i,src[str(i)])
 np.savez_compressed(P/'poses.npz',**poses)
 np.savez(P/'grades.npz',**heights)
