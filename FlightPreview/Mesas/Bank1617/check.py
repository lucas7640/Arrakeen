# Compares the harder bank with the old one in the same file: places, roll, roll speed, and what is near the ships.
import bpy,sys,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent));import bank
D=bpy.data;s=bpy.context.scene;sl=D.objects['1.6.12 | World slide'];S=[D.objects[n] for n in bank.SHIPS];cam=s.camera
fleet=set()
for o in S+[D.objects['Kestrel | Camera follower']]:fleet|={o,*o.children_recursive}
hid=[o for o in s.objects if o.type in('MESH','CURVES') and not o.hide_viewport and not o.hide_render and o.visible_get()]
for o in s.objects:
    if o.type in('MESH','CURVES'):o.hide_viewport=True
def rl(M):c=M.to_3x3().normalized();return degrees(asin(max(-1,min(1,c.col[0].z))))
def world(o,C):      # hidden shapes are not updated by Blender, so follow their holders by hand
    if o in C:return C[o]
    C[o]=(world(o.parent,C)@o.matrix_parent_inverse@o.matrix_basis) if o.parent and o.parent_type=='OBJECT' and not o.constraints and o.type in('MESH','CURVES') else o.matrix_world.copy();return C[o]
other=[o for o in D.objects if o not in fleet and o!=cam];near={}
def run(look):
    R=[];N=[]
    for f in range(700,961,2):
        s.frame_set(f);i=sl.matrix_world.inverted();R.append([(i@o.matrix_world).copy() for o in S+[cam]])
        if f in(700,760,820,900):C={};N.append([[x for q in world(o,C) for x in q] for o in other])
        if look and f in(740,770,800,830,860,900):
            C={};P=[(o.name,o.matrix_world.translation.copy()) for o in S]
            for o in hid:
                if o in fleet:continue
                M=world(o,C)
                try:I=M.inverted()
                except ValueError:continue
                lo,hi=o.bound_box[0],o.bound_box[6]
                for n,p in P:
                    q=I@p;q=Vector([min(max(q[k],lo[k]),hi[k]) for k in range(3)]);d=((M@q)-p).length*1.5
                    if d<40:near.setdefault(o.name,[]).append((round(d,1),n,f))
    return R,np.array(N)
A,a=run(False);bank.apply();B,b=run(True)
print('CHK others moved',int((np.abs(a-b).max((0,2))>1e-6).sum()),'of',len(other))
for j,o in enumerate(S+[cam]):
    d=max((x[j].translation-y[j].translation).length for x,y in zip(A,B))*1500;fw=max(degrees(x[j].to_3x3().col[2].angle(y[j].to_3x3().col[2])) for x,y in zip(A,B))
    r=[rl(y[j]) for y in B];q=[rl(x[j]) for x in A];w=np.diff(r)*12;w0=np.diff(q)*12
    print('CHK',o.name,'place moved mm',round(d,3),'nose moved deg',round(fw,3),'max bank',round(max(q),1),'->',round(max(r),1),'at',700+2*int(np.argmax(r)),'roll speed deg/s',round(abs(w0).max(),1),'->',round(abs(w).max(),1),'jump',round(np.abs(np.diff(w)).max(),2),'before',round(np.abs(np.diff(w0)).max(),2))
print('CHK bank by frame',[(f,round(rl(A[(f-700)//2][0])),round(rl(B[(f-700)//2][0]))) for f in range(720,951,20)])
print('CHK within 40 m (box distance)',len(near),{k:min(v) for k,v in sorted(near.items(),key=lambda x:min(x[1]))[:40]},flush=True)
