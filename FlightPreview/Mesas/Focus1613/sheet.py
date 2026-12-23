# contact sheet: sheet.py OUT.jpg COLUMNS image image ...
import sys,numpy as np,OpenImageIO as oi
o,c=sys.argv[1],int(sys.argv[2]);I=[]
for f in sys.argv[3:]:
    a=oi.ImageBuf(f).get_pixels(oi.FLOAT)[:,:,:3];I.append(a)
h,w=I[0].shape[:2];r=-(-len(I)//c);S=np.zeros((r*(h+6),c*(w+6),3),'f')
for i,a in enumerate(I):S[(i//c)*(h+6):(i//c)*(h+6)+h,(i%c)*(w+6):(i%c)*(w+6)+w]=a
b=oi.ImageBuf(oi.ImageSpec(S.shape[1],S.shape[0],3,oi.UINT8));b.set_pixels(oi.ROI(0,S.shape[1],0,S.shape[0]),S);b.write(o)
