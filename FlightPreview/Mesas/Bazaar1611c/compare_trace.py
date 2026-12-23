# Compares the full 1.6.11b trace with the 1.6.11c trace, which was recorded in parts.
import numpy as np,json
from pathlib import Path
P=Path(__file__).resolve().parent;a=np.load(P/'trace_before.npz');parts=[np.load(P/f'trace_after{i}.npz') for i in (0,1)];n=len(parts)
assert all((q['names']==a['names']).all() for q in parts)
A=np.empty_like(a['A']);C=np.empty_like(a['C']);fr=np.empty_like(a['frames'])
for i,q in enumerate(parts):A[i::n]=q['A'];C[i::n]=q['C'];fr[i::n]=q['frames']
assert (fr==a['frames']).all()
d=np.abs(A-a['A']).max((0,2,3));r=dict(objects=len(d),frames=fr.tolist(),maxTransformDifference=float(d.max()),objectsDiffering=[str(x) for x in a['names'][d>1e-4]][:20],cameraFrames=len(C),maxCameraDifference=float(np.abs(C-a['C']).max()),movingObjects=int((np.ptp(a['A'],0).max((1,2))>1e-3).sum()))
(P/'motion_compared.json').write_text(json.dumps(r,indent=1));print(r)
