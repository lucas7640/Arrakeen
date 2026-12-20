from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
plan=json.loads((out/'Sunward/plan2.json').read_text())
_,x0,y0,t0,*_=plan['test']
def at(x,y,z):return Vector(pos(x0+cos(t0)*x-sin(t0)*y,y0+sin(t0)*x+cos(t0)*y,z))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
for o in list(layer(102).objects):o.hide_viewport=True
s.frame_set(6028)
dg=bpy.context.evaluated_depsgraph_get()
def cast(p,q):
 v=q-p;hit,l,n,i,o,m=s.ray_cast(dg,p,v.normalized(),distance=v.length)
 return (o.name,round(l.z*U,3)) if hit else None
for x,y in [(14,-20),(0,-10),(0,-4),(0,1),(0,5.8),(0,-20),(22.8,-3)]:
 print('Support and shade',x,y,cast(at(x,y,1.7),at(x,y,-1)),cast(at(x,y,1.7),at(x,y,40)))
for x in [-.8,0,.8]:
 assert not cast(at(x,-21,1.7),at(x,6.35,1.7))
 print('Door',cast(at(x,5,1.7),at(x,7,1.7)))
assert not cast(at(-25,-21.4,1.7),at(24,-21.4,1.7))
p=np.loadtxt(out/'Procession/checked.csv',delimiter=',',skiprows=1)[:,1:].reshape(-1,3)
p=(p-[X,Y,0])*U
d=max(max(v.co.z for v in o.data.vertices)*U for o in layer(113).objects)
print('Roof max',d,'pilot gap after full route bound',np.min(p[:,2])-d-16)
print('Pedestrian and clearance tests passed')
