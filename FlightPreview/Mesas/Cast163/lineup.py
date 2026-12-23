# Pictures of several people at once, lit wide. Uses the stage of Cast162/shots.py. Never saves.
# blender -b --factory-startup FIRST.blend --python lineup.py -- OUTDIR samples WxH SPEC.json [city=...]
# SPEC: {"files":[others], "put":[[name,x,y,turn],...], "shots":[[name,[camera],[target],height,[focus,fstop] or null],...], "light":1.0}
import sys, os, json
A=sys.argv[sys.argv.index("--")+1:]; OUT_,SM_,RES_,SPEC=A[:4]; Q=json.load(open(SPEC,encoding="utf-8-sig")); extra=[a for a in A[4:]]; HERE=os.path.dirname(os.path.abspath(__file__))
sys.argv=sys.argv[:sys.argv.index("--")+1]+[OUT_,",".join(q[0] for q in Q["shots"]),SM_,RES_]+["with="+f for f in Q.get("files",[])]+extra
exec(open(os.path.join(HERE,"..","Cast162","shots.py")).read().split("c0=cols[0]")[0])
k=Q.get("light",0)
if k and not CITY:
    for o in list(D.objects):
        if o.type=="LIGHT": D.objects.remove(o)
    lamp((-4.4,-4.6,4.0),(0,0,.8),1150*k,1.8,(1,.88,.74)); lamp((4.6,-3.6,1.8),(0,0,.9),150*k,4.0,(.72,.85,1)); lamp((3.6,3.0,3.4),(.6,0,1),900*k,1.2,(1,.84,.66)); lamp((-4.2,2.8,3.2),(-.6,0,1),520*k,1.2,(.80,.88,1))
P={r.name:c for r,c in zip(roots,cols)}; put=[(P[n],x,y,t) for n,x,y,t in Q["put"]]
for n,cam_,tgt,h,f in Q["shots"]: shot(n,cam_,tgt,h,put,f)
