import json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;b=json.load(open(P/'state_after.json',encoding='utf8'))['objects'];a0=json.load(open(P/'state_before.json',encoding='utf8'))['objects']
a=np.load(P/'trace_before.npz');q=[np.load(P/f'trace_after{i}.npz') for i in (0,1)];w={k:i for i,k in enumerate(q[0]['names'].tolist())};nm=a['names'].tolist();ix=[w[k] for k in nm];A=np.empty_like(a['A'])
for i in (0,1):A[i::2]=q[i]['A'][:,ix]
d=np.abs(A-a['A']).max((0,2,3));bad=[k for k,v in zip(nm,d) if v>1e-4];print('MOVED',len(bad),'still visible and moved',[k for k in bad if a0[k]['vis']==b[k]['vis']]);print('vis sample',[(a0[k]['vis'],b[k]['vis']) for k in bad[:3]])