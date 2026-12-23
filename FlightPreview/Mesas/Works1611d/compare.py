# Compare two state.py fingerprints: python compare.py before.json after.json
import json,sys
from pathlib import Path
a,b=[json.load(open(x,encoding='utf8')) for x in sys.argv[1:3]]
R={}
for k in a:
    if isinstance(a[k],dict):
        r=dict(count=len(a[k]),removed=sorted(set(a[k])-set(b[k])),added=sorted(set(b[k])-set(a[k])),changed=[])
        for n in set(a[k])&set(b[k]):
            if a[k][n]!=b[k][n]:r['changed'].append([n,[q for q in a[k][n] if a[k][n][q]!=b[k][n][q]]] if k=='objects' else n)
        r['changed'].sort(key=str)
        R[k]=r;print(k,r['count'],'removed',r['removed'][:5],'added',r['added'][:16],'changed',len(r['changed']),r['changed'][:4])
    else:
        R[k]=a[k]==b[k];print(k,'same' if R[k] else ('DIFF',[ (x,y) for x,y in zip(a[k],b[k]) if x!=y][:8]))
Path(sys.argv[2]).with_name('compared.json').write_text(json.dumps(R,indent=1,ensure_ascii=False),encoding='utf8')
