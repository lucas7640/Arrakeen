# "Dont zoom into the handshake" (Lucas, 2026-12-30). From frame 6520 on the camera no longer goes in to the hands: it stops a little earlier, does not tilt down to the hands and keeps one lens.
# Before frame 6520 every key stays exactly as it was. The old action stays in the file.
# As script: blender -b CITY.blend -P cam_steady.py -- NEW.blend   (never overwrites)
import bpy,sys,os,math
import numpy as np
from mathutils import Matrix,Vector,Euler
from pathlib import Path
F0,F1=6520,6672
BACK=float(os.environ.get('BACK','.05'));PITCH=float(os.environ.get('PITCH','-13.5'));LENS=float(os.environ.get('LENS','14.2'));SIDE=float(os.environ.get('SIDE','0'));UP=float(os.environ.get('UP','0'));KEEP=.35
q5=lambda f,a,b:(lambda t:t**3*(10-15*t+6*t*t))(min(1.,max(0.,(f-a)/(b-a))))
def gauss(x,s):
    n=int(3*s);k=np.exp(-.5*(np.arange(-n,n+1)/s)**2);k/=k.sum();return np.convolve(np.pad(x,n,'edge'),k,'valid')
def slot_curves(o):
    ad=o.animation_data;cb=next(c for l in ad.action.layers for st in l.strips for c in st.channelbags if c.slot_handle==ad.action_slot.handle);return {(f.data_path,f.array_index):f for f in cb.fcurves}
def apply(BACK=BACK,PITCH=PITCH,LENS=LENS,SIDE=SIDE,UP=UP):
    D=bpy.data;s=bpy.context.scene;c=s.camera;sys.path.insert(0,str(Path(__file__).resolve().parent));import sleeve_new;sleeve_new.build()
    for x in(c,c.data):
        ad=x.animation_data;n_=ad.action.name
        if n_.endswith(' | calm handshake'):i_=ad.action_slot.identifier;ad.action=D.actions[n_[:-17]];ad.action_slot=next(y for y in ad.action.slots if y.identifier==i_);D.actions.remove(D.actions[n_])
    deck=D.objects['Palace landing decks | frame'];sc0=s.frame_current;s.frame_set(F0);W={};S=1.5;dk=deck.matrix_world.copy();dr=dk.to_3x3().normalized()
    OR=c.rotation_mode;assert len(OR)==3,OR
    # read straight from the curves (its parent, the parked ship, stands still here): stepping through the frames takes minutes
    Q,QL=slot_curves(c),slot_curves(c.data)[('lens',0)];pw=c.parent.matrix_world@c.matrix_parent_inverse
    for f in range(F0-40,F1+1):W[f]=(pw@Matrix.LocRotScale(Vector([Q[('location',k)].evaluate(f) for k in range(3)]),Euler([Q[('rotation_euler',k)].evaluate(f) for k in range(3)],OR),c.scale),QL.evaluate(f),pw)
    s.frame_set(6600);e_=max(abs(c.matrix_world[i][j]-W[6600][0][i][j]) for i in range(3) for j in range(4));assert e_<1e-4,('camera read wrong',e_);par0=c.parent.matrix_world.copy()
    fr=np.arange(F0-40,F1+1);P=np.array([W[f][0].translation for f in fr])*S;R=[W[f][0].to_3x3().normalized() for f in fr];fw=np.array([-(r@Vector((0,0,1))) for r in R]);pt=np.degrees(np.arcsin(fw[:,2]));hd=np.degrees(np.unwrap(np.arctan2(fw[:,0],fw[:,1])));rl=np.degrees([math.asin(max(-1,min(1,(r@Vector((1,0,0))).z))) for r in R])
    h=math.radians(80.);go=np.array([math.sin(h),math.cos(h),0.]);rt=np.array([math.cos(h),-math.sin(h),0.]);a=P@go;b=P@rt;z=P[:,2];i0=lambda f:f-fr[0]
    stop=a[i0(6576)]-BACK                                          # where the walk ends now
    A,B,Z,PT,HD,LN=[],[],[],[],[],[];zs=gauss(z,5);ps=gauss(pt,5);bs=b[i0(6576):i0(6596)].mean()+SIDE;z1=z[i0(6576):i0(6600)].mean()+UP
    for i,f in enumerate(fr):
        w=q5(f,F0,6584);u=a[i]-BACK*q5(f,F0,6578);v=q5(f,6566,6586);A.append(u*(1-v)+stop*v);B.append(b[i]*(1-w)+(bs+(b[i]-gauss(b,5)[i])*KEEP)*w);Z.append(z[i]*(1-w)+(z1+(z[i]-zs[i])*KEEP+.0022*math.sin((f-6590)/24*2*math.pi/3.6))*w);PT.append(pt[i]*(1-w)+(PITCH+(pt[i]-ps[i])*KEEP)*w if f>=F0 else pt[i]);HD.append(hd[i]*(1-w)+80.*w);LN.append(W[f][1]*(1-q5(f,F0,6576))+LENS*q5(f,F0,6576))
    ob=c.animation_data.action.copy();ob.name=c.animation_data.action.name+' | calm handshake';old=c.animation_data.action;slot=c.animation_data.action_slot.identifier;old.use_fake_user=True;c.animation_data.action=ob;c.animation_data.action_slot=next(x for x in ob.slots if x.identifier==slot)
    cd=c.data;ca=cd.animation_data.action.copy();ca.name=cd.animation_data.action.name+' | calm handshake';oc=cd.animation_data.action;slot=cd.animation_data.action_slot.identifier;oc.use_fake_user=True;cd.animation_data.action=ca;cd.animation_data.action_slot=next(x for x in ca.slots if x.identifier==slot)
    C=slot_curves(c);L=slot_curves(cd)[('lens',0)];K={k:{round(p.co[0]):p for p in f.keyframe_points if p.co[0]>=F0-2} for k,f in C.items()};KL={round(p.co[0]):p for p in L.keyframe_points if p.co[0]>=F0-2};prev=None;scl=W[F1][0].to_scale()
    def put(p,v):d=v-p.co[1];p.co[1]=v;p.handle_left[1]+=d;p.handle_right[1]+=d
    for i,f in enumerate(fr):
        f=int(f)
        if f<F0:prev=Euler([K_.evaluate(f) for K_ in(C[('rotation_euler',0)],C[('rotation_euler',1)],C[('rotation_euler',2)])],OR);continue
        pp,hh=math.radians(PT[i]),math.radians(HD[i]);d=Vector((math.sin(hh)*math.cos(pp),math.cos(hh)*math.cos(pp),math.sin(pp)));x=d.cross(Vector((0,0,1))).normalized();y=x.cross(d);M=Matrix((x,y,-d)).transposed()@Matrix.Rotation(math.radians(rl[i]*(1-q5(f,F0,6584))),3,'Z');pos=(go*A[i]+rt*B[i]);pos[2]=Z[i];mw=Matrix.LocRotScale(Vector(pos/S),M.to_quaternion(),scl);ml=W[f][2].inverted()@mw;e=ml.to_euler(OR,prev);prev=e
        for k in range(3):put(K[('location',k)][f],ml.translation[k]);put(K[('rotation_euler',k)][f],e[k])
        put(KL[f],LN[i])
    for x in list(C.values())+[L]:x.update()
    s.frame_set(sc0);v=np.diff(A)*24;print('CAMERA calm: back',BACK,'m, tilt',PITCH,'lens',LENS,'| speed towards Hayt m/s at 6520/6550/6565/6575/6590',[round(float(v[i0(f)]),2) for f in(6520,6550,6565,6575,6590)],'largest change of speed per frame',round(float(np.abs(np.diff(v[i0(F0):])).max()),3))
if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1]);assert not out.exists(),'never overwrite';apply();bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);print('SAVED',out)
