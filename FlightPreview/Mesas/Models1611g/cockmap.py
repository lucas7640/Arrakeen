# Which film objects does cockpit 2.4 reuse, replace or leave alone? Renders nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
P=r'C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas\Fleet116\Ornithopter24\Ornithopter_v24_cockpit_a.blend'
before=set(D.objects)
with D.libraries.load(P) as (a,b):b.collections=list(a.collections)
new={c.name:c for c in b.collections if c}
C=lambda M4:Matrix(((-1/U,0,0,0),(0,0,1/U,0),(0,1/U,0,0),(0,0,0,1)))
cam=s.camera;print('CAM parent',cam.parent.name,'action',cam.animation_data and cam.animation_data.action and cam.animation_data.action.name)
air=D.objects['Passage | Airframe']
for f in (1,1000,2701,4300,5400,5713,5809,5905,5977,6100):
    s.frame_set(f);L=air.matrix_world.inverted()@cam.matrix_world;print('CAM',f,np.round(np.array(L.translation)*1,4).tolist(),[round(math.degrees(q),1) for q in L.to_euler()],'lens',round(cam.data.lens,2))
s.frame_set(1);bpy.context.view_layer.update()
def ctr(o,W):return np.mean([np.array(W@Vector(q)) for q in o.bound_box],0)
Ci=(cam.matrix_world@C(0));cov={}
for cn in ('ChatGPT cockpit','Replaced by 2.4 (hidden)','ChatGPT gloves and sleeves (film, unchanged)'):
    c=next(c for k,c in new.items() if k.startswith(cn));miss=[];off=[];mod=[]
    for o in c.objects:
        q=D.objects.get(o.name[2:]) if o.name.startswith('C ') else None
        if q is None:
            miss.append(o.name);continue
        cov[q.name]=cn
        if o.type=='MESH':
            d=float(np.linalg.norm(ctr(o,Ci@o.matrix_basis)-ctr(q,q.matrix_world))*U)
            if d>.004:off.append((o.name,round(d,3)))
            if len(o.data.vertices)!=len(q.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices):mod.append(o.name)
    print('MAP',cn,len(c.objects),'no match',miss[:20],'| off',off[:14],len(off),'| changed',mod[:14],len(mod))
    if cn.startswith('Rep'):print('MAP replaced list',[o.name for o in c.objects])
print('SHIP23',[(o.name) for o in new['Ship 2.3'].objects][:70])
W=np.array(cam.matrix_world.translation)
for f in (1,5820):
    s.frame_set(f);W=cam.matrix_world.translation;out={}
    for o in s.objects:
        if o.type in('MESH','CURVE','LIGHT') and not o.hide_render and o.name not in cov:
            d=min((o.matrix_world@Vector(q)-W).length for q in o.bound_box)*U if o.type!='LIGHT' else (o.matrix_world.translation-W).length*U
            if d<7 and max(o.dimensions)*U<30:out.setdefault(o.users_collection[0].name if o.users_collection else '-',[]).append(o.name)
    for k,v in out.items():print('LEFT',f,k,len(v),v[:34])
print('done',round(time.time()-T0))