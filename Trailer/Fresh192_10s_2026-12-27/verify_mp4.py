from pathlib import Path
import sys,struct,json,hashlib,time,numpy as np
P=Path(__file__).resolve().parent
from PIL import Image
def read(path):return json.loads(path.read_text('utf-8-sig'))
def u(a,n):return int.from_bytes(a[n:n+4],'big')
def boxes(a):
 n=0
 while n+8<=len(a):
  length=u(a,n);typ=bytes(a[n+4:n+8]);start=n+8
  if length==1:length=int.from_bytes(a[n+8:n+16],'big');start+=8
  if length==0:length=len(a)-n
  assert length>=8 and n+length<=len(a)
  yield typ,a[start:n+length]
  n+=length
def child(a,name):
 return next(b for k,b in boxes(a) if k==name)
def h(x):return hashlib.sha256(x.read_bytes()).hexdigest().upper()
def getMP4(path):
 a=memoryview(path.read_bytes());moov=child(a,b'moov')
 tracks=[v for k,v in boxes(moov) if k==b'trak'];assert len(tracks)==1
 mdia=child(tracks[0],b'mdia');assert child(mdia,b'hdlr')[8:12]==b'vide'
 mdhd=child(mdia,b'mdhd');assert mdhd[0]==0
 scale,length=u(mdhd,12),u(mdhd,16)
 stbl=child(child(mdia,b'minf'),b'stbl')
 stsd=child(stbl,b'stsd');codec=bytes(stsd[12:16]).decode()
 width,height=struct.unpack_from('>HH',stsd,40)
 stts=child(stbl,b'stts');samples=[struct.unpack_from('>II',stts,8+i*8)for i in range(u(stts,4))]
 count=u(child(stbl,b'stsz'),8)
 assert codec=='avc1'and width==1920 and height==1080 and count==sum(q[0]for q in samples)==240
 assert all(scale==24*d for k,d in samples) and length==10*scale
 return dict(width=width,height=height,codec=codec,tracks=len(tracks),frames=count,seconds=length/scale,fps=24,rate_table=samples,timescale=scale)
rec=read(P/'encode.json');file=P/rec['file']
assert h(file)==rec['sha256'].upper()
facts=getMP4(file);print(facts,flush=True)
if '--header' in sys.argv:sys.exit(0)
dec=read(P/'decode.json');assert dec['sha']==rec['sha256']
def sample(im):
 return np.array(im.convert('RGB').resize((240,135),Image.Resampling.BOX),dtype='f')
prev=None;stats=[];steps=[]
for i,e in enumerate(rec['ordered'],1):
 a=Image.open(P/e['file']);b=Image.open(P/f'Decoded_check/{i:03d}.png')
 assert a.size==(1920,1080) and b.size in [(480,270),a.size]
 x,y=sample(a),sample(b);delta=np.abs(x-y)
 assert 2<x.mean()<252 and 2<y.mean()<252 and y.std()>3 and delta.mean()<9,(i,y.mean(),delta.mean())
 change=float(np.abs(y-prev).mean()) if prev is not None else None
 if i>1:steps.append(change)
 stats.append(dict(index=i,frame=e['frame'],mean=float(y.mean()),difference_from_source=float(delta.mean()),previous=change))
 prev=y
print('Peak MAE',max(r['difference_from_source']for r in stats),'largest cut',np.argmax(steps)+2,'min step',min(steps))
assert np.argmax(steps)+2==121 and min(steps)>0
source=read(P/'source.json')
for path,digest in [(Path(source['study']),source['sha']),(Path(source['trailer']),source['trailer_sha']),(P.parent.parent/'FlightPreview/Mesas/Clasp1616/Arrakis_1_6_16b_Clasp.blend',source['master_sha'])]:
 assert h(path)==digest
with (P/'verified.json').open('x',encoding='utf8')as f:json.dump(dict(container=facts,source_hashes_preserved=True,decode=dec,largest_change_frame=int(np.argmax(steps))+2,decoded_comparisons=stats),f,indent=1)
print('File, duration, motion, shot change, decode and source verification passed')
