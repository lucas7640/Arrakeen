# Scene update time over a few market frames, and mesh data that is unique per object. Renders nothing.
import bpy,time
s=bpy.context.scene;s.frame_set(3920);t=[]
for f in range(3921,3933):
    a=time.perf_counter();s.frame_set(f);bpy.context.evaluated_depsgraph_get();t.append(time.perf_counter()-a)
dg=bpy.context.evaluated_depsgraph_get();seen={};n=0
for k in dg.object_instances:
    o=k.object
    if o.type!='MESH':continue
    n+=1;m=o.data;seen[m.as_pointer()]=len(m.loops)-2*len(m.polygons)
t.sort();print('COST median s/frame',round(t[len(t)//2],3),'min',round(t[0],3),'instances',n,'unique meshes',len(seen),'unique triangles',sum(seen.values()))
import ctypes
class PMC(ctypes.Structure):_fields_=[('cb',ctypes.c_ulong),('pf',ctypes.c_ulong)]+[(q,ctypes.c_size_t) for q in 'abcdefgh']
p=PMC();p.cb=ctypes.sizeof(p);k=ctypes.windll.kernel32;k.GetCurrentProcess.restype=ctypes.c_void_p
if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(k.GetCurrentProcess()),ctypes.byref(p),p.cb):print('COST memory MB now',p.b//2**20,'peak',p.a//2**20)
