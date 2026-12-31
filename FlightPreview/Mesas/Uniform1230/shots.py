# pictures of a built file: shots.py -- PREFIX SPP [(frame,[views]),...]
import bpy,sys,time;sys.path.insert(0,'.');import studio
a=sys.argv[sys.argv.index('--')+1:];t0=time.time();studio.setup(int(a[1]))
for f,v in eval(a[2]):studio.shoot('%s_%d'%(a[0],f),v,f,hair=False)
print('SHOTS s',round(time.time()-t0))
