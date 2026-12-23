# Every drawn object and instance, with and without the slide, at the same frame: the difference must be the slide itself. Saves nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
E=D.objects['1.6.12 | World slide'];fcs=[fc for l in E.animation_data.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
def grab():
    dg=bpy.context.evaluated_depsgraph_get();N=[];M=[]
    for k in dg.object_instances:
        N.append((k.object.name,k.parent.name if k.parent else ''));M.append(np.array(k.matrix_world,dtype='d').ravel())
    return N,np.array(M)
for f in map(int,args):
    s.frame_set(f);S=np.array(E.matrix_world.translation);N1,A=grab();ca=np.array(s.camera.matrix_world)
    for fc in fcs:fc.mute=True
    E.location=(0,0,0);s.frame_set(f);N0,B=grab();cb_=np.array(s.camera.matrix_world)
    for fc in fcs:fc.mute=False
    if N0!=N1:print('SLIDECHECK',f,'different lists',len(N0),len(N1));continue
    dl=A-B;dl[:,3]-=S[0];dl[:,7]-=S[1];e=np.abs(dl).max(1);w=np.nonzero(e>.01)[0];print('SLIDECHECK',f,'slide',S.round().tolist(),'items',len(N0),'largest difference BU',round(float(e.max()),5),'off',len(w),sorted({N0[i] for i in w})[:12],'camera distance from centre',round(float(np.linalg.norm(ca[:2,3]))),flush=True)