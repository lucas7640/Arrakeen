# one green for every green part of Hayt's new uniform (Lucas, 2026-12-31: "All the greens needs to be the same color an they need to be darker")
# collar edge, green shoulders, edge of the fold, skirt and all green threads. apply('1') .. apply('6') or apply((r,g,b)) in linear colour; can be called again at any time.
import bpy
D=bpy.data
SAMPLES={'1':('Dark pine',(.0036,.0315,.0200)),'2':('Forest green',(.0068,.0285,.0092)),'3':('Racing green',(.0018,.0245,.0105)),'4':('Bottle green',(.0028,.0245,.0225)),'5':('Army green',(.0125,.0240,.0080)),'6':('Black green',(.0032,.0130,.0092))}
CLOTH=(.8,.775,.725)
GAIN={'skirt':1.,'fold':1.110,'shoulder':1.186,'collar':1.048,'thread':1.}               # measured with flatgreen.py, so that every part has the same average colour
PICK='1'                                                          # Lucas, 2026-12-31: "Pine green is my pick for favorite"
def one_green():
    """last step of sharp.apply(); GREEN=2 .. 6 in the environment takes another sample"""
    import os;apply(os.environ.get('GREEN',PICK))
def apply(c):
    c=SAMPLES[c][1] if isinstance(c,str) else c;k=lambda g,f=1.:(*[x*g*f for x in c],1.);done=[]
    pr=lambda m:next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED');ref=pr(D.materials['Hayt | pine emerald wool'])
    for m in D.materials:
        if not m.node_tree:continue
        N=m.node_tree.nodes
        if m.name.startswith('09n | Garnet woven hem') and m.name.endswith('pine emerald'):
            N['Dye'].inputs['Color1'].default_value=k(GAIN['skirt'],.92);N['Dye'].inputs['Color2'].default_value=k(GAIN['skirt'],1.08);b=pr(m)
            for i in('Roughness','Specular IOR Level','Sheen Weight','Sheen Roughness'):                                     # the same dull wool as the shoulders, so the same dye also looks the same
                if not b.inputs[i].is_linked and not ref.inputs[i].is_linked:b.inputs[i].default_value=ref.inputs[i].default_value
            if not ref.inputs['Sheen Tint'].is_linked:b.inputs['Sheen Tint'].default_value=ref.inputs['Sheen Tint'].default_value
            done.append(m.name)
        elif m.name.startswith('Hayt | pine emerald wool'):
            old=N['Mix'].inputs['A'].default_value[:3];w_=GAIN['shoulder' if 'rim' in m.name else 'fold']
            for i in N['Mix'].inputs:
                if i.type=='RGBA' and not i.is_linked:i.default_value=k(w_)
            if 'Edge dye colour' in N:                                                                                          # the garnet rim is a dye over the green: keep it garnet
                e=N['Edge dye colour'].inputs['B'];e.default_value=(*[a*o/n for a,o,n in zip(e.default_value[:3],old,k(w_)[:3])],1.)
            done.append(m.name)
        elif m.name=='Hayt | original collar cloth':
            N['Edge dye'].inputs['Factor'].default_value=1.;N['Edge dye colour'].inputs['B'].default_value=(*[a/b for a,b in zip(k(GAIN['collar'])[:3],CLOTH)],1.);done.append(m.name)
        elif m.name=='Hayt | pine emerald thread' or m.name.startswith('Hayt | collar thread'):pr(m).inputs['Base Color'].default_value=k(GAIN['thread']);done.append(m.name)
    print('ONE GREEN',[round(x,4) for x in c],done)
