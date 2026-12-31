# Yoke and dial angles, and what the hands, sleeves and grips touch, old against new.
import bpy,sys,time,numpy as np
from pathlib import Path
from math import *
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent));import controls,bank
D=bpy.data;s=bpy.context.scene;YM=[float(x) for x in sys.argv[sys.argv.index('--')+1].split(',')]
fol=D.objects['Kestrel | Camera follower'];Y=D.objects['168 | Steering yoke'];H=next(o for o in fol.children if o.name.startswith('NJ | Moving horizon'));air=D.objects['Passage | Airframe']
P='Paul at the controls | ';arm=[P+x for x in('hands','palm wrapping -1','palm wrapping 1','forearm wrapping -1','forearm wrapping 1','sleeve hem -1','sleeve hem 1','coat')]
grip=[o.name for o in D.objects if o.name.startswith('C 167') and not o.hide_render]
hands=set(arm[:7]);still=[o.name for o in fol.children_recursive if o.type=='MESH' and not o.hide_render and o.name not in grip and o.name not in arm and any(x in o.name for x in('knee guard','thigh','trousers','Belt','belt','sash','robe skirt','Column','Panel','panel','Pedal','NJ |','Binnacle','Seat','seat','cloak','Arm rest','lamp','Dial'))]
keep={*arm,*grip,*still}
for o in s.objects:
    if o.type in('MESH','CURVES'):o.hide_viewport=o.name not in keep
def tree(o,dg,I):
    e=o.evaluated_get(dg)
    try:m=e.to_mesh()
    except RuntimeError:return None
    if not m or not m.polygons:return None
    v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);M=np.array(I@e.matrix_world);v=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*1500;m.calc_loop_triangles();t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear()
    t=t.reshape(-1,3);return BVHTree.FromPolygons(v.tolist(),t.tolist()),v,t
def seen(A,ov,cam,I):      # share of the touching places that the film camera has inside its picture (behind things or not)
    from bpy_extras.object_utils import world_to_camera_view as wv
    from mathutils import Vector
    W=I.inverted();k=sorted({x[0] for x in ov})[::3];n=0
    for i in k:
        p=wv(s,cam,W@Vector((A[1][A[2][i]].mean(0)/1500).tolist()));n+=0<p.x<1 and 0<p.y<1 and p.z>0
    return round(n/len(k),2)
def bk(M):return degrees(asin(max(-1,min(1,M.to_3x3().normalized().col[0].z))))
def report(tag,frames):
    for f in frames:
        s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();I=fol.evaluated_get(dg).matrix_world.inverted();y=Y.evaluated_get(dg);Hq=H.evaluated_get(dg).rotation_quaternion
        T={n:tree(D.objects[n],dg,I) for n in keep};T={k:v for k,v in T.items() if v};hit={}
        for a in arm[:7]+grip:
            for b in still+([P+'coat'] if a in grip else []):
                if a in T and b in T:
                    A,B=T[a][1],T[b][1]
                    if (A.min(0)>B.max(0)).any() or (B.min(0)>A.max(0)).any():continue
                    ov=T[a][0].overlap(T[b][0]);c=len(ov)
                    if c:hit[a.replace(P,'')+' x '+b.replace(P,'')]=(c,'in picture',seen(T[a],ov,s.camera,I))
        for b in still:
            if b in T and any(x in b for x in('knee','thigh shell','Column','Panel')):
                c=len(T[P+'coat'][0].overlap(T[b][0]))
                if c:hit['coat x '+b.replace(P,'')]=c
        hh=len(T[P+'hands'][1]);print('CHK',tag,f,'bank',round(bk(air.evaluated_get(dg).matrix_world)),'yoke',round(degrees(y.rotation_euler[2]),1),'pull',round(y.location[2]*1500),'dial',round(degrees(2*atan2(Hq.z,Hq.w)),1),'touches',hit,flush=True)
fr=(764,800,830)
print('CHK hidden at 800',(s.frame_set(800),[n for n in still if D.objects[n].hide_render])[1]);still=[n for n in still if not D.objects[n].hide_render];keep={*arm,*grip,*still}
report('OLD',(800,))
for n,ym in enumerate(YM):
    if n:
        P_=D.objects['168 | Pilot settings']
        for f in range(bank.IN0,bank.OUT1+1,2):P_['Maximum turn deg']=26+(ym-26)*bank.extra(f)/bank.EXTRA;P_.keyframe_insert('["Maximum turn deg"]',frame=f)
    else:controls.apply(ym)
    report('NEW%d'%ym,fr)
for f in range(700,961,20):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();Hq=H.evaluated_get(dg).rotation_quaternion;print('CHK all',f,'bank',round(bk(air.evaluated_get(dg).matrix_world),1),'yoke',round(degrees(Y.evaluated_get(dg).rotation_euler[2]),1),'dial',round(degrees(2*atan2(Hq.z,Hq.w)),1))