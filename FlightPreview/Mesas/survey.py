from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
dg=bpy.context.evaluated_depsgraph_get()
def down(x,y):
 h,v,n,i,o,m=s.ray_cast(dg,Vector(pos(x,y,350)),Vector((0,0,-1)),distance=400/U)
 return (o.name,round(v.z*U,3)) if h else ('miss',-1)
for x,y in [(5260,1070),(4250,2240),(3210,510),(2800,410)]:print(x,y,down(x,y))
for o in D.collections['86 | Connected terrace homes'].objects:
 if 'Kiln' in o.name or 'Ochre' in o.name:print(o.name,len(o.data.vertices))
for c in D.collections:
 if c.name[:2] in ['41','42','43','44','45','46','84','54']:
  for o in c.objects:
   if o.type=='MESH' and any(m.name.startswith(('Palette | 01','Palette | 02')) for m in o.data.materials):print(c.name,o.name)
sites=[]
for x in range(2400,3300,20):
 for y in range(20,1200,20):
  if down(x,y)[1]>.03:continue
  if all(down(x+i,y+j)[1]<.03 for i in range(-110,111,20) for j in range(-90,91,20)):sites.append((x,y))
print('sites',len(sites),sorted(sites,key=lambda p:hypot(p[0]-3040,p[1]-460))[:18])

