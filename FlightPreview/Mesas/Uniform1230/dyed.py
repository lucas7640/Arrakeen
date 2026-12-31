# which objects outside the new uniform use a material that onegreen.py dyes
import bpy,os,sys;sys.path.insert(0,'.');os.environ['WEAR']='new';import walk_apply;walk_apply.apply()
D=bpy.data;new=set(D.collections['Hayt | new uniform'].objects);T=[m for m in D.materials if (m.name.startswith('09n | Garnet woven hem') and m.name.endswith('pine emerald')) or m.name.startswith(('Hayt | pine emerald wool','Hayt | pine emerald thread','Hayt | collar thread')) or m.name=='Hayt | original collar cloth']
print('DY dyed',sorted(m.name for m in T));print('DY used elsewhere',sorted({(o.name,m.name,[c.name for c in o.users_collection][0] if o.users_collection else None) for o in D.objects if o.type=='MESH' and o not in new for m in o.data.materials if m in T}))
