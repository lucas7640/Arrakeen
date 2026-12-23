# Look for popping and flicker in a run of frames: each frame against the middle of its two neighbours, in blocks of 40 x 40 pixels.
# python -I flicker.py OUT.jpg frame frame frame ...      (Blender's own python; frames in order)
import sys,numpy as np,OpenImageIO as oi
from concurrent.futures import ThreadPoolExecutor as T
F=sys.argv[2:]
def rd(f):
    a=oi.ImageBuf(f).get_pixels(oi.FLOAT)[:,:,:3].mean(2)*255;return a[:a.shape[0]//2*2,:a.shape[1]//2*2].reshape(a.shape[0]//2,2,-1,2).mean((1,3))
with T(6) as p:V=np.stack(list(p.map(rd,F))).astype('f')
R=V[1:-1]-(V[:-2]+V[2:])/2;h,w=R.shape[1:];b=20;B=R[:,:h//b*b,:w//b*b].reshape(len(R),h//b,b,w//b,b)
light=np.abs(B.mean((2,4)));grain=np.abs(B).mean((2,4))
print('frames',len(V),'residual mean %.3f of 255'%np.abs(R).mean());g=light.mean((1,2));print('whole frame light jump: median %.3f max %.3f at %s'%(np.median(g),g.max(),F[1+int(g.argmax())].split('\\')[-1]))
s=light/(np.median(light,0)+.6);o=np.argsort(-s.ravel())[:14]
for i in o:
    f,y,x=np.unravel_index(i,s.shape);print('jump',F[f+1].split('\\')[-1],'at x %d y %d'%(x*40,y*40),'light change %.1f'%light[f,y,x],'usual %.2f'%np.median(light[:,y,x]))
m=np.median(grain,0);m=np.kron(m/ max(m.max(),1e-6),np.ones((b,b)));m=np.ascontiguousarray(np.repeat(m[:,:,None],3,2).astype('f'))
q=oi.ImageBuf(oi.ImageSpec(m.shape[1],m.shape[0],3,oi.UINT8));q.set_pixels(oi.ROI(0,m.shape[1],0,m.shape[0]),m);q.write(sys.argv[1])
