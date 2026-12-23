# World transforms of every non-instanced object at frames across the film, plus the camera lens every 4 frames.
# blender -b FILE -P trace.py -- OUT.npz [part parts]   Read-only. Parts can run side by side. Mesh modifiers are switched off in memory for speed.
import bpy,sys,time,numpy as np
D=bpy.data;s=bpy.context.scene;argv=sys.argv[sys.argv.index('--')+1:];out=argv[0];part,parts=(int(argv[1]),int(argv[2])) if len(argv)>2 else (0,1);T=time.time()
names=sorted(o.name for o in s.objects if not o.name.startswith('Bazaar |'))
for o in s.objects:
    for m in o.modifiers:m.show_viewport=False
frames=[1,400,673,865,1177,1351,1633,2353,2665,2953,3562,3865,3974,4129,4273,4318,4633,5401,5713,5809,5977,6361,6601,6672][part::parts]
A=[]
for f in frames:
    s.frame_set(f);A.append([np.array(D.objects[n].matrix_world,dtype='f') for n in names])
keep=set()
def up(o):
    while o:
        keep.add(o.name);[up(c.target) for c in o.constraints if getattr(c,'target',None) and c.target.name not in keep];o=o.parent
up(s.camera)
for o in s.objects:
    if o.name not in keep:o.hide_viewport=True
C=[]
for f in range(1+4*part,6673,4*parts):
    s.frame_set(f);c=s.camera;C.append(np.r_[np.array(c.matrix_world).ravel(),c.data.lens,c.data.shift_x,c.data.shift_y])
np.savez_compressed(out,names=np.array(names),frames=frames,A=np.array(A),C=np.array(C));print('TRACE',len(names),len(C),round(time.time()-T,1),'s')
