# Review pictures: top old | new, bottom difference x8 | close-up with the old left and the new right.
import sys,numpy as np,OpenImageIO as oi
o,a,b,x,y=sys.argv[1:4]+[int(v) for v in sys.argv[4:6]]
R=lambda f:oi.ImageBuf(f).get_pixels(oi.FLOAT)[:,:,:3]
A,B=R(a),R(b);W,H=1200,675
def fit(v):
    s=oi.ImageBuf(np.ascontiguousarray(v));return oi.ImageBufAlgo.resize(s,roi=oi.ROI(0,W,0,H,0,1,0,3)).get_pixels(oi.FLOAT)
D=np.clip(np.abs(A-B)*8,0,1);c=lambda v:np.kron(v[y:y+H//2+1,x:x+W//4-1],np.ones((2,2,1),'f'))[:H]
g=np.ones((H,4,3),'f');Z=np.concatenate([c(A),g,c(B)],1);Z=Z[:,:W] if Z.shape[1]>=W else np.pad(Z,((0,0),(0,W-Z.shape[1]),(0,0)))
S=np.concatenate([np.concatenate([fit(A),g,fit(B)],1),np.ones((4,2*W+4,3),'f'),np.concatenate([fit(D),g,Z],1)],0);S=np.ascontiguousarray(np.clip(S,0,1).astype('f'))
q=oi.ImageBuf(oi.ImageSpec(S.shape[1],S.shape[0],3,oi.UINT8));q.specmod().attribute('CompressionQuality',90);q.set_pixels(oi.ROI(0,S.shape[1],0,S.shape[0]),S);q.write(o);print(o,S.shape)
