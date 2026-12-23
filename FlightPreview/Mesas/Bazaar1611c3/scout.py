# Read-only area scout: ground heights, and where the pilot can really see the ground. Renders nothing.
# blender -b FILE -P scout.py -- OUT.npz x0 y0 x1 y1 STEP TOP_Z frame0 frame1 framestep EYE_HEIGHT
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
import re
out=args[0];x0,y0,x1,y1,st,top=map(float,args[1:7]);f0,f1,fs=map(int,args[7:10]);eye=float(args[10])
s.frame_set(1)
skip=re.compile(r'glass|haze|dust|sand sheet|blowing|smoke|plume|sky|storm|windscreen|reflection|canopy pane|Resident|walkers|Pilgrim',re.I)
for o in s.objects:
    if o.hide_render or skip.search(o.name) or any(skip.search(c.name) for c in o.users_collection) or o.type in('LIGHT','CAMERA'):o.hide_viewport=True
dg=bpy.context.evaluated_depsgraph_get()
X=np.arange(x0,x1+.1,st);Y=np.arange(y0,y1+.1,st);H=np.full((len(Y),len(X)),np.nan);names=[];who=np.full(H.shape,-1,int)
dn=Vector((0,0,-1))
for i,y in enumerate(Y):
    for j,x in enumerate(X):
        ok,loc,nor,_,ob,_=s.ray_cast(dg,Vector(world([x,y,top])),dn,distance=600/U)
        if ok:
            H[i,j]=loc.z*U
            if ob.name not in names:names.append(ob.name)
            who[i,j]=names.index(ob.name)
print('ground',round(time.time()-T0,1),flush=True)
Fr=np.arange(f0,f1+1,fs);cam=s.camera;S2=2 if H.size>6000 else 1;Yi=np.arange(0,len(Y),S2);Xi=np.arange(0,len(X),S2);PX=np.zeros((len(Fr),len(Yi),len(Xi)),'f4')
for k,f in enumerate(Fr):
    s.frame_set(int(f));dg=bpy.context.evaluated_depsgraph_get();W=np.array(cam.evaluated_get(dg).matrix_world);I=np.linalg.inv(W);cd=cam.evaluated_get(dg).data;foc=cd.lens/cd.sensor_width;o=Vector(W[:3,3])
    G=np.array([[X[j],Y[i],H[i,j]+eye] for i in Yi for j in Xi]);Q=world(np.nan_to_num(G));q=Q@I[:3,:3].T+I[:3,3];d=-q[:,2]
    with np.errstate(all='ignore'):u=q[:,0]/d*foc+.5-cd.shift_x;v=(q[:,1]/d*foc-cd.shift_y)*16/9+.5
    ok=(d>0)&(u>0)&(u<1)&(v>0)&(v<1)&~np.isnan(G[:,2])
    for n in np.where(ok)[0]:
        t=Vector(Q[n]);r=t-o;L=r.length;r/=L
        hit,loc,_,_,_,_=s.ray_cast(dg,o+r*.02,r,distance=L-1.2/U)
        if not hit:PX[k].ravel()[n]=1920*foc/(d[n]*U)
np.savez_compressed(out,X=X,Y=Y,H=H.astype('f4'),who=who,names=np.array(names),frames=Fr,PX=PX,Xs=X[Xi],Ys=Y[Yi]);print('SCOUT',out,H.shape,PX.shape,round(time.time()-T0,1))
