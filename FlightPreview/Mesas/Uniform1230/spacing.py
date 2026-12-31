import bpy,sys,numpy as np
from mathutils import Vector
D=bpy.data;s=bpy.context.scene
f=[int(a) for a in sys.argv[sys.argv.index('--')+1:]] or [6480]
new={o.name for o in D.collections['Hayt | new uniform'].objects}
for o in D.objects:
    if o.type=='MESH' and (o.name not in new or o.hide_render) and 'elt' not in o.name:o.hide_viewport=True
def pts(n,dg):
    o=D.objects[n];m=o.evaluated_get(dg).data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);W=(M.inverted()@o.matrix_world);W=np.array(W);return (v.reshape(-1,3)@W[:3,:3].T+W[:3,3])*1.5
r1=lambda L:[round(float(x)*1000,1) for x in L]
for fr in f:
    s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get();M=D.objects['167 | Hayt'].matrix_world.copy();o=D.objects['Hayt | folded front, buttons'];v=pts(o.name,dg);n=0;C=[]
    for k in o['parts']:C.append(v[n:n+48].mean(0));n+=k
    C=np.array(C);E=pts('Hayt | folded front, green edge',dg).reshape(-1,11,3)[:,3];g=pts('Hayt | folded front, gold line',dg);g=g[:len(g)//10*10].reshape(-1,10,3).mean(1)
    near=lambda A,c:np.linalg.norm(A-c,axis=1).min();flat=lambda A,c:np.hypot(A[:,0]-c[0],A[:,2]-c[2]).min()
    print('BS',fr,'button middles x,z',[(round(float(c[0]),4),round(float(c[2]),4)) for c in C]);print('BS   to green edge mm',r1(near(E,c) for c in C),'| flat from the front',r1(flat(E,c) for c in C));print('BS   to gold line mm ',r1(near(g,c) for c in C),'| flat from the front',r1(flat(g,c) for c in C))
    d=(M.to_3x3()@Vector((0,1,0))).normalized();b=None;c=C[-1];last=None
    for z in np.arange(c[2]-.012,c[2]-.12,-.0005):
        x=c[0]+(c[2]-z)*.1667;h=s.ray_cast(dg,M@(Vector((x,-1.0,z))/1.5),d)
        if h[0] and not h[4].name.startswith('Hayt | folded front'):b=(h[4].name,z,np.linalg.norm(np.array(M.inverted()@h[1])*1.5-c));break
    print('BS   button to button mm',r1(np.linalg.norm(a-b_) for a,b_ in zip(C,C[1:])),'| last to belt',None if b is None else (b[0],'height',round(float(b[1]),4),'mm',round(float(b[2])*1000,1)))
