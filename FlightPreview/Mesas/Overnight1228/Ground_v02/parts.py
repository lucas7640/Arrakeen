# Do any two parts of the ground share the same space in a wrong way? Looks for slabs of the lanes that lie on top of each other, and for parts that hang in the air. Reads only.
import bpy,numpy as np
O={o.name.split(' | ')[1]:o for o in bpy.data.objects if o.type=='MESH'}
def isl(o):
    me=o.data;n=len(me.vertices);P=np.empty(n*3,'f');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);L=np.arange(n)
    while True:
        M=L.copy();np.minimum.at(M,e[:,0],L[e[:,1]]);np.minimum.at(M,e[:,1],L[e[:,0]]);M=M[M]
        if (M==L).all():break
        L=M
    u,i=np.unique(L,return_inverse=True);lo=np.full((len(u),3),1e9);hi=-lo;np.minimum.at(lo,i,P);np.maximum.at(hi,i,P);return P,i,lo,hi
for n,o in O.items():
    P,i,lo,hi=isl(o);print('PARTS %-16s %5d pieces, lowest point of the highest-starting piece z %.2f'%(n,len(lo),lo[:,2].max()),'floating above 0.0 and not resting on anything known:',int((lo[:,2]>3.3).sum()))
    if n=='lane paving':
        top=P[:,2]>.2;c=np.zeros((len(lo),2));k=np.bincount(i[top],minlength=len(lo))
        for a in(0,1):c[:,a]=np.bincount(i[top],P[top,a],minlength=len(lo))/np.maximum(k,1)
        c=c[(k>0)&(hi[:,2]-lo[:,2]<.5)];g={};bad=0
        for q in c:
            key=tuple((q//2).astype(int))
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    for r in g.get((key[0]+dx,key[1]+dy),()):bad+=np.hypot(*(q-r))<.45
            g.setdefault(key,[]).append(q)
        print('PARTS slab centres closer than 0.45 m:',bad)
