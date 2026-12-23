# Shared helpers for the 1.6.11c3 to 1.6.11f checkpoints. Loaded with exec after bpy is available.
import bpy,sys,json,math,time,hashlib,numpy as np
from math import pi,tau
from pathlib import Path
from mathutils import Vector,Matrix,Euler
D=bpy.data;s=bpy.context.scene;U=1.5;O0=np.array([7.5,8124.72,0])      # city metres = 1.5 * world - O0
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
T0=time.time()

def signature():
    h=hashlib.sha256()
    for action in sorted(D.actions,key=lambda a:a.name):
        h.update(action.name.encode())
        for l in action.layers:
            for strip in l.strips:
                for channel in strip.channelbags:
                    for f in channel.fcurves:
                        h.update((f.data_path+str(f.array_index)).encode())
                        a=np.empty(len(f.keyframe_points)*2,'f')
                        for k in ['co','handle_left','handle_right']:
                            f.keyframe_points.foreach_get(k,a);h.update(a.tobytes())
    return [h.hexdigest(),len(D.actions),s.camera.name,s.frame_start,s.frame_end,s.render.fps,sorted([[m.name,m.frame] for m in s.timeline_markers])]
def city(p):return (np.asarray(p,float)*U)-O0
def world(p):return (np.asarray(p,float)+O0)/U
def coords(me):
    a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)
def wcoords(o):
    M=np.array(o.matrix_world);return city(coords(o.data)@M[:3,:3].T+M[:3,3])
def attr(me,key,data,kind='FLOAT'):
    assert key not in me.attributes
    a=me.attributes.new(key,kind,'POINT')
    if kind=='FLOAT_VECTOR':a.data.foreach_set('vector',np.asarray(data,'f').ravel())
    else:a.data.foreach_set('value',np.asarray(data,'i' if kind=='INT' else 'f'))
def loose(me):
    n=len(me.vertices);g=np.arange(n)
    e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    while True:
        m=np.minimum(g[e[:,0]],g[e[:,1]]);h=g.copy();np.minimum.at(h,e[:,0],m);np.minimum.at(h,e[:,1],m);h=h[h]
        if (h==g).all():return g
        g=h

# Geometry Nodes shorthand. Set the global "tree" through group().
tree=None;col=[0]
def N(typ,x=0,y=0,label=''):
    n=tree.nodes.new(typ);n.location=(x,y);n.label=label;return n
def wire(x,sock):
    if hasattr(x,'links'):tree.links.new(x,sock)
    else:sock.default_value=x
def spot():
    col[0]+=1;return (col[0]%14)*190-1500,600-(col[0]//14)*210
def M(op,a,b=0.,c=None,label='',clamp=False):
    n=N('ShaderNodeMath',*spot(),label);n.operation=op;n.use_clamp=clamp;wire(a,n.inputs[0])
    if op not in ('SINE','COSINE'):wire(b,n.inputs[1])
    if c is not None:wire(c,n.inputs[2])
    return n.outputs[0]
def V(op,a,b,label=''):
    n=N('ShaderNodeVectorMath',*spot(),label);n.operation=op;wire(a,n.inputs[0]);wire(b,n.inputs[3 if op=='SCALE' else 1])
    return n.outputs[1 if op=='DOT_PRODUCT' else 0]
def XYZ(a,b,c):
    n=N('ShaderNodeCombineXYZ',*spot())
    for k,v in enumerate((a,b,c)):wire(v,n.inputs[k])
    return n.outputs[0]
def field(name,kind='FLOAT'):
    n=N('GeometryNodeInputNamedAttribute',*spot(),name);n.data_type=kind;n.inputs['Name'].default_value=name;return n.outputs['Attribute']
GEO='NodeSocketGeometry';FL='NodeSocketFloat';VE='NodeSocketVector'
def group(name,ins,outs,modifier=False):
    global tree
    tree=D.node_groups.new(name,'GeometryNodeTree');tree.is_modifier=modifier;col[0]=0
    for way,lst in (('INPUT',ins),('OUTPUT',outs)):
        for n,t in lst:tree.interface.new_socket(name=n,in_out=way,socket_type=t)
    return N('NodeGroupInput',-1800,700),N('NodeGroupOutput',1500,700)
def sine(turns,phase=0.):return M('SINE',M('MULTIPLY_ADD',turns,tau,phase))
def seconds():
    c=N('GeometryNodeInputSceneTime',*spot());return M('DIVIDE',M('SUBTRACT',c.outputs['Frame'],1.),24.)
def newcoll(name):
    c=D.collections.new(name);s.collection.children.link(c);return c
def note(name,text):
    t=D.texts.new(name);t.write(text);t.use_fake_user=True
def save(path):
    assert not path.exists();s.frame_set(1)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=True,copy=True)
    print('SAVED',path,path.stat().st_size,flush=True)
