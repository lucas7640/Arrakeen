# numbers for the calm camera: same as before up to 6519, no jumps, no zoom during the clasp, nothing of Paul's sleeve end or inside in the picture. blender -b work/light.blend -P cam_check.py
import bpy,sys,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));D=bpy.data;s=bpy.context.scene;c=s.camera
import walk_apply,cam_steady;walk_apply.apply(only_walk=True);walk_apply.apply_arms();s.frame_set(6600)
def read(fr):
    Q,L=cam_steady.slot_curves(c),cam_steady.slot_curves(c.data)[('lens',0)];return np.array([[Q[('location',k)].evaluate(f) for k in range(3)]+[Q[('rotation_euler',k)].evaluate(f) for k in range(3)]+[L.evaluate(f)] for f in fr])
fr=np.arange(1,6673);A=read(fr);cam_steady.apply();B=read(fr);d=abs(A-B).max(1);print('CC first changed frame',int(fr[d>1e-7][0]),'largest difference before 6520',float(d[:6519].max()))
s.frame_set(6600);pw=c.parent.matrix_world@c.matrix_parent_inverse
from mathutils import Euler
def world(V):
    P=[];F=[]
    for v in V:m=pw@Matrix.LocRotScale(Vector(v[:3]),Euler(v[3:6],c.rotation_mode),c.scale);P.append(m.translation*1.5);F.append(-(m.to_3x3().normalized()@Vector((0,0,1))))
    return np.array(P),np.array(F)
fz=np.arange(6500,6673);i=fz-1;o=D.objects['Paul | coat'];rig=D.objects['Hayt 1.6.2 rig'];paul=D.objects['Paul 1.6.2 rig'];ring=[v.index for v in o.data.vertices if len(v.groups) and max(v.groups,key=lambda g:g.weight).group==o.vertex_groups['clavicle_r'].index]
for n,V in(('before',A[i]),('now',B[i])):
    P,F=world(V);v=np.linalg.norm(np.diff(P,axis=0),axis=1)*24;ac=np.abs(np.diff(v));pt=np.degrees(np.arcsin(F[:,2]));j=np.abs(np.diff(pt,2))
    print('CC',n,'tilt min',pt.min().round(1),'at',int(fz[pt.argmin()]),'| tilt range 6586 to 6672',round(float(np.ptp(pt[86:])),2),'| lens 6586 to 6672',V[86:,6].min().round(2),V[86:,6].max().round(2),'| moves in 6586 to 6672, cm',round(float(np.ptp(P[86:],axis=0).max()*100),1),'| tilt jerk max',j.max().round(3),'speed step max',ac.max().round(3))
for f in(6540,6552,6564,6570,6576,6582,6590,6610,6640,6672):
    s.frame_set(f);hb=rig.matrix_world@rig.pose.bones['head'].head;hr=paul.matrix_world@paul.pose.bones['hand_r'].head;top=hb+Vector((0,0,.24/1.5));u=[w2c(s,c,q) for q in(top,hb,hr)];dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();end=[w2c(s,c,o.matrix_world@m.vertices[k].co) for k in ring[-348:]];sh=sum(1 for q in end if q.z>0 and 0<q.x<1 and 0<q.y<1);ev.to_mesh_clear()
    print('CC frame',f,'height in the picture (0 bottom, 1 top): top of his head',round(u[0].y,2),'neck',round(u[1].y,2),'clasp',round(u[2].y,2),'across',round(u[2].x,2),'| face size',round(u[0].y-u[1].y,3),'| open sleeve end points in the picture',sh)
print('CC done')
