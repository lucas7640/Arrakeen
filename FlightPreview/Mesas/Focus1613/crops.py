# crops of the same place side by side: crops.py OUT.jpg x y w h scale image image ...
import sys,numpy as np,OpenImageIO as oi
o=sys.argv[1];x,y,w,h,k=map(int,sys.argv[2:7]);L=[]
for f in sys.argv[7:]:
    a=oi.ImageBuf(f).get_pixels(oi.FLOAT)[y:y+h,x:x+w,:3];L+=[a.repeat(k,0).repeat(k,1),np.ones((h*k,6,3),'f')]
S=np.ascontiguousarray(np.concatenate(L,1));b=oi.ImageBuf(oi.ImageSpec(S.shape[1],S.shape[0],3,oi.UINT8));b.set_pixels(oi.ROI(0,S.shape[1],0,S.shape[0]),S);b.write(o)
