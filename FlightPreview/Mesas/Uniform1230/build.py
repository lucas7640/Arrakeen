import bpy,sys;sys.path.insert(0,'.');import sharp,numpy as np,time
t0=time.time();sharp.apply();S=sharp.S;o=S['part']('09i | Atreides hawk');p=sharp.getP(o);xm=70.5e-3
for a,sg in(('his right',-1),('his left',1)):
    f=[q for q in o.data.polygons if all(sg*(p[i][0]-xm)>.006 for i in q.vertices)];F=[]
    for q in f:
        v=p[list(q.vertices)];n=np.cross(v[1]-v[0],v[2]-v[0]);l=np.linalg.norm(n)
        if l>0:F.append((*(n/l),l*1e6,q.material_index,q.use_smooth))
    F=np.array(F);k=np.abs(F[:,1])>.6;m=(F[k,:3]*F[k,3:4]).sum(0);m/=np.linalg.norm(m);print('WING',a,len(F),'front',int(k.sum()),'tilt from mean deg',np.percentile(np.degrees(np.arccos(np.clip(np.abs(F[k,:3]@m),0,1))),[10,50,90,100]).round(1),'area by material',[(int(i),round(F[k&(F[:,4]==i),3].sum(),1)) for i in(0,1)],'smooth',F[k,5].mean())
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True);print('BUILT s',round(time.time()-t0))
