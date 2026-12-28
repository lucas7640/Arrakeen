# python -I height.py plan.exr OUT.jpg : height map of the plan picture. Palace frame, 1200 x 1200 m, camera at world z 1500 (1 unit = 1.5 m).
import sys,numpy as np,OpenImageIO as oi
b=oi.ImageBuf(sys.argv[1]);X=None
for s in range(b.nsubimages):
    q=oi.ImageBuf(sys.argv[1],s,0);a=q.get_pixels(oi.FLOAT)
    for i,c in enumerate(q.spec().channelnames):
        if c.endswith(('Depth.Z','Depth.V')) or c.split('.')[-1]=='Z' and 'epth' in c:X=a[:,:,i]
print(b.nsubimages,X.shape);H=1500-X*1.5;print('height percentiles',np.percentile(H,[0,1,5,25,50,75,95,99,100]).round(2));np.save(sys.argv[2]+'.npy',H.astype('f4'))
v=np.clip(np.sqrt(np.clip(H,0,60)/60),0,1);im=np.repeat((v*235+20*(H>.05)).clip(0,255).astype('u1')[...,None],3,2)
for k in range(0,1600,133):       # 100 m grid
    pass
c=800;st=1600/1200
for m in range(-600,601,100):
    p=int(round(c+m*st))
    if 0<=p<1600:im[:,p]=np.maximum(im[:,p],[60,60,140]);im[p]=np.maximum(im[p],[60,60,140])
im[:,c]=[160,60,60];im[c]=[160,60,60]
o=oi.ImageBuf(oi.ImageSpec(1600,1600,3,oi.UINT8));o.set_pixels(oi.ROI(),im);o.write(sys.argv[2])
