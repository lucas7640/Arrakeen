from pathlib import Path
import numpy as np,json
P=Path(__file__).parent
import bpy
D=bpy.data
scene=bpy.context.scene
assert Path(D.filepath).name=="Arrakis_1_6_6b_Triangle.blend"
assert scene.frame_end==6384 and scene.render.fps==24 and scene.render.fps_base==1
cam=scene.camera
assert cam.name=="166 | Paul • pilot to deck"
roots=[cam.name,"Passage | Airframe","Return | Duncan"]+["Return | Escort "+str(i) for i in range(1,5)]
roots += ["Stroke %02d | Upper fore hinge "%k+side for k in range(6) for side in ("port","starboard")]
objects=[D.objects[n] for n in roots]
seat=D.objects[cam["seat"]]
ship=np.empty((6384,len(roots),4,4),dtype=float)
eye=0
for i in range(6384):
 scene.frame_set(i+1)
 assert scene.camera==cam
 if i<5760:eye=max(eye,(cam.matrix_world.translation-seat.matrix_world.translation).length*1.5)
 ship[i]=[list(map(tuple,o.matrix_world)) for o in objects]
 if i%720==0:print("Checked frame",i+1,flush=True)
assert eye<.055
raw=np.load(P/'flight.npz')
p=raw['p'];a=raw['a'];sec=raw['S']
assert np.isfinite(ship).all()
assert np.linalg.norm(p[:,-1]-np.load(P.parent/'Homecoming17'/'tracks.npz')['p'][:,-1],axis=1).max()<.001
N=len(ship);t=np.arange(N)/24
origin=np.array([5.,52.+8046.72/1.5,0])
pos=(ship[:,1:7,:3,3]-origin)*1.5
error=float(np.max(np.abs(pos-p[:,np.minimum(np.arange(N),5759)].transpose(1,0,2))))
assert error<.009,error
print('Maximum position difference',error,'Maximum eye offset',eye)
diff=pos-pos[:,:1]
getyaw=lambda k:np.unwrap(np.arctan2(ship[:,k,0,2],-ship[:,k,1,2]))
yaw=getyaw(1)
x,y,z=diff.transpose(2,0,1)
coord=np.stack((x*np.cos(yaw[:,None])+y*np.sin(yaw[:,None]),y*np.cos(yaw[:,None])-x*np.sin(yaw[:,None])),axis=2)
base=coord[t<96]
rows=base[:,:,1]
# Check the three rows along the local flight direction. In a pitched, banked turn, vertical projection into plan view shifts the outer craft.
true_rows=(diff*-ship[:,1:2,:3,2]).sum(axis=-1)[t<96]
print('Aircraft basis',true_rows.min(0),true_rows.max(0))
assert np.min(rows[:,1])>165 and np.min(rows[:,3:5])>79
assert np.max(abs(true_rows[:,[0,2,5]]))<1.5
assert np.all(base[:,2,0]<-56) and np.all(base[:,5,0]>56)
print('Early formation ranges',rows.min(0),rows.max(0))
stats=[]
for k in range(6):
 rate=np.degrees(np.gradient(getyaw(1+k))*24)
 l,r=[roots.index('Stroke %02d | Upper fore hinge '%k+name) for name in ['port','starboard']]
 rise=(ship[:,r,2,3]-ship[:,l,2,3])*1.5
 bank=np.degrees(np.arcsin(ship[:,k+1,2,0].clip(-1,1)))
 turning=(np.abs(rate)>2)&(np.abs(bank)>2)
 reverse=turning&(rate*rise<0)
 stable=turning&(np.sign(rate)==np.sign(np.roll(rate,6)))&(np.sign(rate)==np.sign(np.roll(rate,-6)))
 print(roots[k+1],int(turning.sum()),'opposite',t[reverse][:5],'sustained',(stable&reverse).sum(),'max bank',abs(bank).max())
 assert not np.any(reverse)
 stats.append(dict(name=roots[k+1],sustained_frames=int(stable.sum()),sustained_reversed_frames=int((stable&reverse).sum()),transient_reversals=t[reverse].tolist()))
angle=np.angle(np.exp(1j*(yaw-getyaw(0))))
vel=np.linalg.norm(np.gradient(pos[:,0],axis=0),axis=1)*24
v=np.convolve(np.pad(vel,6,mode='edge'),np.ones(13)/13,mode='valid')
# Actual travel of the pilot after touchdown, relative to the hull.
walk=(ship[:,0,:3,3]-ship[:,1,:3,3])*1.5
aft=np.sum(walk*ship[:,1,:3,2],axis=1)
for i in [240,242,246,249,251,252,254,255,256,258,262,265]:
 print('clock',i,'camera aft',round(aft[i*24],3),'yaw',round(np.degrees(angle[i*24])))
assert aft[-1]>14
(P/'flight-check.json').write_text(json.dumps(dict(file='Arrakis_1_6_6b_Triangle.blend',craft=stats,frames=N,max_eye_error=eye,formation_min=rows.min(0).tolist(),formation_max=rows.max(0).tolist(),max_speed_mps=v.max(),position_error_m=error,landing_matches=True),indent=2))
