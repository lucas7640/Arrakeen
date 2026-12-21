def source(name):return (R/(name+'.py')).read_text('utf-8-sig')
def part(name,A,B):
 t=source(name);return t[t.index(A):t.index(B,t.index(A)+len(A))]
exec(part('base','class Batch:',' def line('))
exec(part('cinder1252','bone=D.materials','def section_mesh'))
ember=D.materials['Basin | Cinder • furnace light'];coke=D.materials['Basin | Cinder • stack throat']
exec(part('factory124','def bridge','b=Kit(plant'))
exec(part('smelter1251','def flue','b=Kit(pyre'))
batches={};removal=defaultdict(list);counts=Counter();small=[]
def remember(b):batches[b.n]=b
Kit.flush=remember
def watch(f):
 def wrapped(b,*args,**kw):
  prior={m:len(v) for m,(v,faces) in b.b.items()}
  f(b,*args,**kw)
  key=f.__name__
  if key=='duct' and b.c==406:return
  if key=='linepipe' and b.c!=406 and not (b.c==396 and 4900<args[0][0][0]<5300):return
  if key=='stack':small.append(args)
  counts[key]+=1
  for m,(v,faces) in b.b.items():
   i=prior.get(m,0)
   if len(v)>i:removal[b.n,m].append((i,len(v)))
 return wrapped
orig=bridge,linepipe,stack,flue,duct
bridge,linepipe,stack,flue,duct=map(watch,orig)
plant=395;yard=396;pyre=405;arc=406;audit={'lanes':[]}
for name,start in [('factory124','b=Kit(plant'),('yard124','b=Kit(yard'),('smelter1251','b=Kit(pyre')]:
 script=source(name);exec(script[script.index(start):])
yard=404
exec(part('ramp1252','b=Kit(yard','# Reuse'))
bridge,linepipe,stack,flue,duct=orig
say('counts',counts)
retire={}
for (batch,m),spans in removal.items():
 name=batch+' | '+m.name.split('| ')[-1]
 obj0=D.objects.get(name)
 old=np.array(batches[batch].b[m][0])
 if not obj0:say('MISSING',name);continue
 new=verts(obj0)
 if len(old)!=len(new):say('mismatch',name,len(old),len(new));continue
 delta=new-old
 if batch.startswith("Receiving"):
  q=np.where(delta[:,0]>1)[0]
  if len(q):say('moved',m.name,np.rint(old[q].min(0)),np.rint(old[q].max(0)))
  delta[:,0]-=np.where(delta[:,0]>1,38,0)
 if np.abs(delta).max()>.02:say('offset',name,delta.min(0),delta.max(0));continue
 if m==umber:say('verified',name,np.round(delta.mean(0),2))
 retire[obj0]=spans
say('verified',len(retire),'of',len(removal))
assert len(retire)==len(removal)
