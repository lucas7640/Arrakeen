# Everything that has to follow when the walk or the shoulder width changes, in the right order and side by side where possible. About 5 minutes.
# python refit.py [step ...]   steps: rest walk arms pose tails robe     env WIDTH=mid (default) or slim
import subprocess,sys,os,time
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import shoulders as S
W=H/'work';T=H/'test';PY=sys.executable;BL=r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe';t0=time.time();want=sys.argv[1:] or['rest','walk','arms','pose','tails','robe'];P={}
def go(name,cmd,**env):
    e=dict(os.environ,WIDTH=S.WIDTH,**env);P[name]=(subprocess.Popen(cmd,stdout=open(T/('rf_%s.log'%name),'w'),stderr=open(T/('rf_%s.err'%name),'w'),env=e,creationflags=0x08000000),time.time())
def done(name,limit):
    if name not in P:return
    p,_=P.pop(name)
    try:r=p.wait(limit)
    except subprocess.TimeoutExpired:p.kill();raise SystemExit(name+' took too long')
    print(name,'finished' if r==0 else 'FAILED','at',round(time.time()-t0),'s',flush=True)
    if r:print(open(T/('rf_%s.err'%name)).read()[-1500:]);print(open(T/('rf_%s.log'%name)).read()[-1500:]);[q.kill() for q,_ in P.values()];raise SystemExit(1)
bl=lambda s,*a:[BL,'-b','--factory-startup',str(W/'light.blend'),'--python-exit-code','1','-P',str(H/s),'--',*map(str,a)]
if 'rest' in want:go('rest',[PY,str(H/'narrow_rest.py')]);done('rest',60)
if 'walk' in want:go('walk',[PY,str(H/'gait.py')],REST=str(W/('rest%s.npz'%S.TAG)),WALKOUT=str(W/('walk%s.npz'%S.TAG)),SHIFT=str(-S.KIND['old']['d']));done('walk',200)
if 'robe' in want:go('robe',[PY,str(H/'skirt_sim.py'),'10'],NARROW='1',AP='1',MONO='0',UN='3')
if 'arms' in want:
    for k in('new','old'):go('arms_'+k,bl('clasp_walk.py',W/S.ARMS_FILE(k)),WEAR=k)
    for k in('new','old'):done('arms_'+k,200)
if 'pose' in want:go('pose',bl('pose_dump.py',W/('pose%s.npz'%S.TAG)),WEAR='new');done('pose',150)
if 'tails' in want:go('tails',[PY,str(H/'tail_sim.py'),'20']);done('tails',300)
if 'robe' in want:done('robe',500);go('mend',[PY,str(H/'mend.py'),str(W/('robe_raw%s.npz'%S.TAG)),str(W/('robe%s.npz'%S.TAG))]);done('mend',300)
print('REFIT done',round(time.time()-t0),'s')
