# One green on Hayt's new uniform (Lucas, 2026-12-30): the collar like the skirt, both a little darker, a blend of pine and emerald.
# apply() once per file after wardrobe.apply. Works on copies of the materials; the old ones stay in the file. The brown shoulder pieces keep their colour.
import bpy
D=bpy.data;DARK,LIGHT=(.0056,.0495,.0310,1.),(.0076,.0675,.0420,1.)            # linear; before: (.0036,.0594,.0268) and (.0049,.0805,.0364)
TAILS,COLLAR=('Field | Side tail',),('Hayt | standing collar','09c | Collar facing','Hayt | inner collar','09c | Neckline binding')
TRIM=('09l | Deep emerald braid','09l | Emerald cuff binding')                  # the thin green edges on coat, collar and cuffs: the same shade, a touch lighter as before
def mix(m,a,b,names):
    n=0
    for q in m.node_tree.nodes:
        if q.type=='MIX_RGB' and q.name in names:q.inputs['Color1'].default_value=a;q.inputs['Color2'].default_value=b;n+=1
    assert n==1,(m.name,n)
def apply():
    import wardrobe,os
    if os.environ.get('GREENS')=='old':print('GREENS left as they were');return
    new={}
    def recolour(slot_owner,i,kind):
        m=slot_owner.data.materials[i]
        if m is None or m.name.endswith('pine emerald'):return
        k=(m.name,kind)
        if k not in new:
            m.use_fake_user=True;c=m.copy();c.name=m.name+' | pine emerald';new[k]=c
            if kind=='trim':
                if m.name.startswith(TRIM[0]):mix(c,DARK,tuple(x*1.35 for x in LIGHT[:3])+(1.,),('Satin emerald',))
                else:next(q for q in c.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=LIGHT
            else:
                mix(c,DARK,LIGHT,('Dye','Roasted umber','Cloth dye'));b=next(q for q in c.node_tree.nodes if q.type=='BSDF_PRINCIPLED')      # the same dull wool everywhere, so the same dye also looks the same
                print('GREENS surface',m.name,[(k_,round(b.inputs[k_].default_value,3)) for k_ in('Roughness','Specular IOR Level','Sheen Weight','Sheen Roughness')],[round(x,3) for x in b.inputs['Sheen Tint'].default_value[:3]])
                for k_,v_ in(('Specular IOR Level',.2),('Sheen Weight',.12),('Sheen Roughness',.6)):b.inputs[k_].default_value=v_
                b.inputs['Sheen Tint'].default_value=(.10,.34,.22,1)
        slot_owner.data.materials[i]=new[k]
    for o in D.collections[wardrobe.NEW].objects:
        if o.type!='MESH':continue
        kind='cloth' if o.name.startswith(TAILS+COLLAR) else None
        for i,m in enumerate(o.data.materials):
            if m and kind:recolour(o,i,kind)
            elif m and m.name.startswith(TRIM):recolour(o,i,'trim')
    print('GREENS',sorted(c.name for c in new.values()))
