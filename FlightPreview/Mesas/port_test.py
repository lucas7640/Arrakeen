from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
dg=bpy.context.evaluated_depsgraph_get()
def down(x,y):
 h,v,n,i,o,m=s.ray_cast(dg,Vector(pos(x,y,350)),Vector((0,0,-1)),distance=400/U)
 return (o.name,round(v.z*U,3)) if h else ('miss',-1)

from collections import Counter
print(Counter(down(x,y) for x in range(3450,3691,5) for y in range(1170,1296,5)))
for x in [-76,76]:
 for y in [-147,147]:print(down(5260+x*cos(-.26)-y*sin(-.26),1070+x*sin(-.26)+y*cos(-.26)))
print('details',len([r for r in json.loads((out/'land_use.json').read_text())['locations'] if r[0]==6]))
for o in D.collections['86 | Connected terrace homes'].objects:
 if 'Kiln' in o.name:print(o.name, [tuple(round(a,3) for a in unit(v.co)) for v in o.data.vertices[:8]]);break
