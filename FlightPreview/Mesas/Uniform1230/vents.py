import bpy,sys,numpy as np
def read(f):
    bpy.ops.wm.open_mainfile(filepath=f);r={}
    for n in('Hayt | square vents','Hayt | vent turned edges'):
        o=bpy.data.objects[n];v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);r[n]=(v.reshape(-1,3),len(o.data.polygons),[[(g.group,g.weight) for g in q.groups] for q in o.data.vertices])
    return r
a,b=read(sys.argv[-2]),read(sys.argv[-1])
for n in a:
    p,q=a[n][0],b[n][0];print('VENT',n,'points',len(p),len(q),'faces',a[n][1],b[n][1])
    if len(p)==len(q):print('VENT same order: largest move mm',round(float(np.abs(p-q).max())*1500,4),'| largest weight change',max((abs(x[1]-y[1]) if x[0]==y[0] else 9 for s,t in zip(a[n][2],b[n][2]) for x,y in zip(s,t)),default=0))
    from mathutils.kdtree import KDTree
    k=KDTree(len(q));[k.insert(x,i) for i,x in enumerate(q)];k.balance();print('VENT nearest point: largest distance mm',round(max(k.find(x)[2] for x in p)*1500,4))
