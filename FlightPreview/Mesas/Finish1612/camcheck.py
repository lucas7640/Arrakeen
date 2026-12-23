# Camera of 1.6.12 minus the slide, against 1.6.11f2, every 4th frame, plus the lens. Saves nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
E=D.objects['1.6.12 | World slide'];keep=set()
def up(o):
    while o and o.name not in keep:keep.add(o.name);[up(c.target) for c in o.constraints if getattr(c,'target',None)];o=o.parent
up(s.camera)
for o in s.objects:
    if o.name not in keep:o.hide_viewport=True
C=np.load(Path(__file__).resolve().parent.parent/'Models1611g/trace_before.npz')['C'];A=[];Z=[]
for i in range(len(C)):
    s.frame_set(1+4*i);c=s.camera;M=np.array(c.matrix_world);S=np.array(E.matrix_world.translation);Z.append(np.linalg.norm(M[:2,3]));M[:3,3]-=S;A.append(np.r_[M.ravel(),c.data.lens,c.data.shift_x,c.data.shift_y])
d=np.abs(np.array(A)-C);print('CAMCHECK frames',len(C),'largest position difference mm',round(float(d[:,[3,7,11]].max()*1500),3),'rotation',float(np.delete(d[:,:16],[3,7,11],1).max()),'lens',float(d[:,16:].max()),'farthest from centre m',round(max(Z)*1.5))