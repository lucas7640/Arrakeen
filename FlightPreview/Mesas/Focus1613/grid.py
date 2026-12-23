import sys,numpy as np,OpenImageIO as oi
o,x,y,w,h,s,cols=sys.argv[1],*map(int,sys.argv[2:8]);L=[np.kron(oi.ImageBuf(f).get_pixels(oi.FLOAT)[y:y+h,x:x+w,:3],np.ones((s,s,1),'f')) for f in sys.argv[8:]]
S=np.ascontiguousarray(np.concatenate([np.pad(np.concatenate(L[i:i+cols],1),((0,6),(0,0),(0,0)),constant_values=1) for i in range(0,len(L),cols)],0));b=oi.ImageBuf(oi.ImageSpec(S.shape[1],S.shape[0],3,oi.UINT8));b.set_pixels(oi.ROI(0,S.shape[1],0,S.shape[0]),S);b.write(o)
for f in sys.argv[8:]:q=oi.ImageBuf(f).get_pixels(oi.FLOAT)[y:y+h,x:x+w,:3].mean(2)*255;print(f.split('\\')[-1],'mean %.1f brightest 1%% %.0f'%(q.mean(),np.percentile(q,99)))
