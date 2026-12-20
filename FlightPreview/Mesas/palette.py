from pathlib import Path
exec((Path(__file__).parent/'identity.py').read_text(encoding='utf-8-sig'))
assert Path(D.filepath).resolve()==(out/'Arrakis_Basic_City.blend').resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().upper()=='2A04FF9A4F8E474BD38C62424C9E9623443D06DDC214623B294D19BAF2021033'
dest=out/'Arrakis_Basic_Atreides.blend'
assert not dest.exists()
base=record()
(out/'original_identity.json').write_text(json.dumps(base,indent=2))
def paint(name,rgb,metal=0,rough=.64):
 m=mat('Color '+name,rgb,0,metal);m.name='Palette | '+name
 m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=rough
 return m
sky=paint('01 Fremen light blue',(.078,.587,1.0))
ice=paint('02 Pale blue',(.33,.787,1.0))
royal=paint('03 Atreides racing green',(.006,.138,.068),.08,.41)
emerald=paint('04 Emerald',(.009,.398,.162),.12,.42)
gold=paint('05 Sun gold',(.97,.584,.082),.46,.34)
red=paint('06 Carmine',(.58,.032,.034))
grey=paint('07 Blue gray',(.242,.326,.408))
silver=paint('08 Dove gray',(.534,.599,.683))
slate=paint('09 Graphite',(.065,.093,.13))
count=0
def apply(o,default,rules=[]):
 global count
 if default is None and not rules:return
 d=o.data;assert len(d.materials)==1 and d.users==1
 if default:d.materials[0]=default
 if rules:
  # Every piece has its own vertex interval in the source batches. Keep the complete part one color.
  vv=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',vv);z=vv[2::3]*U
  idx=np.empty(len(d.loops),np.int32);d.loops.foreach_get('vertex_index',idx)
  ll=np.empty(len(d.polygons),np.int32);d.polygons.foreach_get('loop_start',ll)
  ends=np.maximum.accumulate(np.maximum.reduceat(idx,ll))
  starts=np.minimum.accumulate(np.minimum.reduceat(idx,ll)[::-1])[::-1]
  cut=np.r_[0,1+np.flatnonzero(ends[:-1]<starts[1:])]
  first=starts[cut]
  lo=np.minimum.reduceat(z,first);hi=np.maximum.reduceat(z,first);ids=np.arange(len(first))
  ix=np.zeros(len(cut),np.int32)
  for m,mask in rules:
   q=mask(lo,hi,ids)
   if np.any(q):
    d.materials.append(m);ix[q]=len(d.materials)-1
  d.polygons.foreach_set('material_index',np.repeat(ix,np.diff(np.r_[cut,len(d.polygons)])))
  d.update()
 count+=1
for o in list(s.objects):
 if o.type!='MESH' or len(o.data.materials)!=1:continue
 lab=o.data.materials[0].name
 if not lab.startswith('Basin | '):continue
 t=lab[8:];k=o.users_collection[0].name[:2];m=None;rules=[]
 if k=='33':
  ward=int(o.name.split()[1]);m={'Umber':grey,'Red plaster':red if ward%5==0 else None}.get(t)
  if t=='Ivory':
   m=silver if ward%3 else None
   rules=[(sky,lambda l,h,i:(l>1)&((i+ward)%3!=0)),(ice,lambda l,h,i:(l>1)&((i+ward)%3==0))]
 elif k=='34':m={'Red plaster':grey,'Ivory':sky,'Bronze':gold}.get(t)
 elif k in ['41','42','43','44','45','46']:
  m={'Fremen green':emerald,'Bronze':gold,'Red plaster':royal,'Umber':slate}.get(t)
  if k=='42' and t=='Basalt':m=royal
  if k in ['41','43','44'] and t=='Ivory':
   m=silver
   if k=='44':rules=[(emerald,lambda l,h,i:l>509),(royal,lambda l,h,i:(l>465)&(h<501))]
   if k=='43':rules=[(sky,lambda l,h,i:l>194),(ice,lambda l,h,i:(h-l<36)&(l>80))]
   if k=='41':rules=[(emerald,lambda l,h,i:l>183)]
  if k=='44' and t=='Ochre':m=royal
  if k=='45':m={'Red plaster':sky,'Bronze':gold,'Ochre':grey}.get(t)
  if k=='46':m={'Slate':sky,'Ivory':ice,'Red plaster':red,'Fremen green':emerald}.get(t)
 elif k=='52':m={'Red plaster':sky,'Ivory':silver,'Slate':slate,'Ochre':red}.get(t)
 elif k=='53':m={'Bronze':gold,'Ivory':silver,'Slate':grey}.get(t)
 elif k=='54':m={'Ivory':ice,'Slate':sky,'Red plaster':red}.get(t)
 elif k=='81':
  m={'Canopy saffron':gold,'Fremen green':emerald,'Ivory':ice,'Bronze':gold,'Cedar':slate,'Umber':grey}.get(t)
  if t=='Red plaster':m=grey;rules=[(red,lambda l,h,i:l>7)]
  if t=='Ochre':rules=[(sky,lambda l,h,i:l>7)]
  if t=='Canopy saffron':rules=[(sky,lambda l,h,i:i%2==1)]
 elif k in ['82','83','84','85']:
  m={'Slate':grey,'Bronze':gold,'Kiln plaster':red,'Fremen green':sky,'Red plaster':royal,'Ivory':silver}.get(t)
  if k=='83' and t=='Ivory':rules=[(sky,lambda l,h,i:l>26)]
  if k=='84' and t=='Slate':rules=[(ice,lambda l,h,i:l>22)]
 elif k=='86':
  m={'Fremen green':sky,'Slate':ice,'Bronze':gold,'Kiln plaster':slate,'Sun-dried earth':grey}.get(t)
  if t=='Kiln plaster':rules=[(red,lambda l,h,i:l>6)]
  if t=='Ochre':rules=[(sky,lambda l,h,i:l>5.4)]
  if t=='Sun-dried earth':rules=[(ice,lambda l,h,i:l>13)]
  if t=='Lime wash':rules=[(silver,lambda l,h,i:l>5)]
  if t=='Red plaster':rules=[(red,lambda l,h,i:i%3==1)]
 apply(o,m,rules)
print('Recolored objects',count)
assert base==record()
D.texts['START HERE.txt'].write('\nCOLOR STUDY\nUse Rendered view for the saved sunset. Search Palette in Material Properties. Change Base Color on the shared material to edit that color everywhere it is used. The object suffix describes the old grouping. Original colors remain in Arrakis_Basic_City.blend.\n')
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=True,compress=True)

