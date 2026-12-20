import bpy,json
from pathlib import Path
D=bpy.data;out=Path(__file__).parent
records=[]
for l in D.libraries:
 p=Path(bpy.path.abspath(l.filepath)).resolve()
 print(l.name,p,p.exists(),l.users,l.version,len(l.users_id))
 records.append([l.name,str(p),l.users,len(l.users_id),list(l.version)])
print("linked",[(o.name,o.library.name) for o in D.objects if o.library][:10])
print('version',D.version, 'images',[(i.source,i.packed_file!=None) for i in D.images][:12])
(out/'Compass/libraries.json').write_text(json.dumps(records))
