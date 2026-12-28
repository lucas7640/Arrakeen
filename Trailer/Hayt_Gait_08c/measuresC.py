from pathlib import Path
import numpy as np,json,hashlib
P=Path(__file__).resolve().parent;Q=P/'Review_08c'
v=np.load(Q/'verifiedc.npz');a=np.load(Q/'anchors.npz');b=np.load(P/'Review_08'/'verifiedb.npz');s=np.load(Q/'walk.npz');n=list(s['names'])
F=np.diag([-1.,-1.,1.,1.]);F[:3,3]=[0,67.72,-23.3635]
m=F@a['mx'][90:];w=v['mx'];old=m[:,None]@b['pose'];new=w[:,None]@v['pose']
v0=old[:,:,0:3,3];v1=new[:,:,0:3,3];lift=v['feet']
checks=json.load(open(P/'validation_08c.json'))
d={}
d['anchor_bones_abs_difference']=float(abs(new[94:]-old[94:]).max())
d['lens_abs_difference']=float(abs(v['lens']-b['lens']).max())
d['camera_in_deck_coordinates_abs_difference']=float(abs(w@v['cam']-m@b['cam']).max())
d['camera_relative_to_character_after_greeting_abs_difference']=float(abs(v['cam'][94:]-b['cam'][94:]).max())
d['frame_count_compare_from_6480']=len(w)
d['sole_min_mm']=float(lift[20:,:,2].min()*1000)
d['sole_min_including_transition_from_6470_mm']=float(lift[:,:,2].min()*1000)
d['foot_contact']=rows=[]
for i,t in enumerate([6488,6500,6513,6525,6538,6550,6562]):
 h=lift[(t-6470)*2+8:(t-6470)*2+17,i%2]
 rows.append(dict(frame=t,foot='right' if i%2==0 else 'left',full_support_xy_range_mm=(np.ptp(h[:,:2],axis=0)*1000).round(4).tolist(),x_m=round(float(h[0,0]),3)))
d['step_length_m']=np.diff([r['x_m']for r in rows]).round(4).tolist()
d['max_plant_axis_shift_mm']=max(max(r['full_support_xy_range_mm'])for r in rows)
d['knee_flexion_deg']={}
for j,sd in enumerate(['r','l']):
 aa=np.diff(v['legs'][20:,j*3:j*3+3],axis=1);aa/=np.linalg.norm(aa,axis=2,keepdims=True)
 ang=np.rad2deg(np.arccos(np.clip(np.sum(aa[:,0]*aa[:,1],axis=1),-1,1)))
 d['knee_flexion_deg'][sd]=[float(ang.min()),float(ang.max())]
for key,bones,f0,full,strikes in [('08',v0,6505,6555,5),('08c',v1,6488,6550,5)]:
 hip=bones[:,1];head=bones[:,n.index('head')];delta=head-hip
 ang=np.rad2deg(np.arctan2(delta[:,0],delta[:,2]))
 start=f0-6480;finish=full-6480;end=94;dist=hip[end,0]-hip[start,0]
 d[key]=dict(start=f0,x_start_m=float(hip[start,0]),x_end_m=float(hip[end,0]),distance_m=float(dist),seconds=(6574-f0)/24,speed_m_s=float(24*dist/(6574-f0)),cadence_spm=1440*strikes/(full-f0),vertical_travel_mm=float(np.ptp(hip[start:finish,2])*1e3),side_travel_mm=float(np.ptp(hip[start:finish,1])*1e3),lean_head_from_hips_mean_deg=float(ang[start:finish].mean()),lowest_forward_hip_step_mm=float(np.diff(hip[start:end+1,0]).min()*1000))
d['clearance_6480_to_6574_peak_triangle_overlap_counts']={k:max(checks[str(f)][k]for f in range(6480,6575)) for k in list(checks['6480'])[3:]}
print(json.dumps(d,indent=1),flush=True)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
d['sha256']={k:sha(P/k) for k in ['Hayt_08_Gait_02.blend','Hayt_08c_Gait.blend']}
assert d['sha256']['Hayt_08_Gait_02.blend']=='307153f005c136fb5f8c810f1ac096ec207c2518662005e9b0d832776ef1451b'
(Q/'measured.json').write_text(json.dumps(d,indent=2))
