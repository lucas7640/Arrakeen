from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
dg=bpy.context.evaluated_depsgraph_get()
def h(x,y):
 a,p,n,i,o,m=s.ray_cast(dg,Vector(pos(x,y,300)),Vector((0,0,-1)),distance=305/U)
 return (o.name,round(p.z*U,3)) if a else None
for y in range(-5760,-5600,10):
 print(y,[h(x,y) for x in [-600,-560,-520,-480,-440]])
for x,y in [(1300,-5428),(1300,-5460),(1300,-5520),(1300,-5550)]:
 print(x,y,h(x,y))

