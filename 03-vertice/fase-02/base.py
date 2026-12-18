import numpy as np,hashlib,os
from pathlib import Path
folder=Path(os.environ.get('MH','..'))
v=[];g={}
def asset(n,sha):
 p=folder/n
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 return p
for l in asset('base.obj','8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c').read_text().splitlines():
 a=l.split()
 if l.startswith('v '):v.append(list(map(float,a[1:])))
 if l.startswith('g '):f=g.setdefault(a[1],[])
 if l.startswith('f '):f.append([int(i.split('/')[0])-1 for i in a[1:]])
v=np.array(v)
for i,x,y,z in np.loadtxt(asset('african-male-young.target','894abc1fbb3d28543a51fef16f89d5d4bdf9aa2e1534413339811a3d47818b7d')):v[int(i)]+=[x,y,z]
# posição na projeção e profundidade
P=np.c_[606+450*v[:,0],526+450*(8.814-v[:,1]),450*(v[:,2]-.45)]
F=np.array([f for f in g['body'] if min(v[f,1])>7.3])
ids=np.unique(F)
