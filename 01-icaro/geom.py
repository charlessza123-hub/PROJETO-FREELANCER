import numpy as np,json
v=[];g={}
for l in open('base.obj'):
 a=l.split()
 if l.startswith('v '):v.append(list(map(float,a[1:])))
 if l.startswith('g '):f=g.setdefault(a[1],[])
 if l.startswith('f '):f.append([int(i.split('/')[0])-1 for i in a[1:]])
v=np.array(v)
for i,x,y,z in np.loadtxt('african-male-young.target'):v[int(i)]+=[x,y,z]
s=json.load(open('default.mhskel'))
j={k:v[ix].mean(0) for k,ix in s['joints'].items()}
bones=s['bones']
w=json.load(open('default_weights.mhw'))['weights']
import re,os
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from collections import defaultdict
data=open('face-poseunits.bvh').read()
order=re.findall(r'(?:ROOT|JOINT) (\S+)',data)
rot=np.array([list(map(float,l.split()[3:])) for l in data.splitlines()[-60:]]).reshape(60,-1,3)
def convert(x):return x[..., [0,2,1]]*[1,-1,1]
v=convert(v);j={k:convert(a) for k,a in j.items()}
# dark fitted uniform under the shell, eyeballs with iris geometry
faces=[];mats=[];weights=defaultdict(list)
for k,p in w.items():
 for ix,val in p:weights[ix].append((k,val))
for k,m in [('body',0),('helper-tights',1),('helper-upper-teeth',6),('helper-lower-teeth',6),('helper-tongue',7)]:
 for p in g[k]:
  x,y,z=v[p].mean(0);x=abs(x)
  if k=='body':
   m=0 if z>7.16 else 2
   if 8.01<z<8.31 and -y>1.57 and x<.32:m=7
  if k=='helper-tights':
   if z>7.6:continue
   m=1 if z>2.5 else 2
   if x>4.6 or z>7.02 or 1.95<z<2.55:m=2
   if 4.28<x<4.56 or 1.75<x<2 and z>5 or 2.55<z<2.77:m=3
   if x<.22 and z>2.7 and y<0:m=2
   if z< -6.72:m=1 if z< -7.95 else 2
  faces.append(p);mats.append(m)
ids=np.unique(np.concatenate(faces)); idx={a:i for i,a in enumerate(ids)}
faces=[[idx[i] for i in p] for p in faces]
points=v[ids].tolist();wg=[weights[i] for i in ids]
def ringmesh(rings,colors,groups):
 start=len(points);n=len(rings[0])
 for i,ring in enumerate(rings):
  points.extend(ring);wg.extend(groups[i])
  if i:
   for h in range(n):
    a=start+(i-1)*n+h;b=start+(i-1)*n+(h+1)%n
    faces.append([a,b,b+n,a+n]);mats.append(colors[i-1])
angles=np.arange(48)*np.pi/24
for side,k in [(1,'L'),(-1,'R')]:
 c=j['eye.'+k+'____head']
 rings=[]
 for a in [.001,.138,.15,.32,.37,.41,.44,*np.linspace(.58,3.14,18)]:
  rings.append([c+np.array([0,0,-.016])+.158*np.array([np.sin(a)*np.cos(t),-np.cos(a),np.sin(a)*np.sin(t)]) for t in angles])
 ringmesh(rings,[5,5,4,4,5,5]+[6]*18,[[[('eye.'+k,1)]]*48]*len(rings))
 # brows, anchored to the nearest skin
 tree=cKDTree(v[np.unique(g['body'])])
 rings=[];groups=[]
 for x,y,z,h in [(.102,1.55,9.017,.009),(.136,1.554,9.036,.042),(.245,1.542,9.047,.045),(.38,1.493,9.06,.041),(.49,1.411,9.052,.032),(.565,1.307,9.018,.024),(.619,1.203,8.97,.003)]:
  rings.append([[side*x,-y+.023*np.cos(t),z+h*np.sin(t)] for t in angles])
  groups.append([weights[np.unique(g['body'])[tree.query([side*x,-y,z])[1]]]]*48)
 ringmesh(rings,[5]*6,groups)
# stand collar
rings=[]
for z,r in [(6.84,1.02),(6.96,1.04),(7.27,.86),(7.51,.768),(7.54,.767),(7.58,.765),(7.61,.76),(7.63,.735),(7.63,.67),(7.5,.645),(7.15,.62)]:
 rings.append([[r*np.cos(t),-.32+r*np.sin(t),z] for t in angles])
ringmesh(rings,[2,2,2,3,1,1,2,2,2,2],[[[('neck01',1)]]*48]*len(rings))
P=np.array(points)
W=defaultdict(list)
for i,ww in enumerate(wg):
 for k,value in ww:W[k].append((i,value/sum(b for a,b in ww)))
poses=[]
for row in rot:
 matrices={None:np.eye(4)}
 delta=np.zeros_like(P)
 for k,r in zip(order,row):
  b=bones[k];c=j[b['head']];R=Rotation.from_euler('XYZ',r,degrees=True).as_matrix()
  M=np.eye(4);M[:3,:3]=R;M[:3,3]=c-R@c
  M=matrices[k]=matrices[b['parent']]@M
  if W[k] and np.max(abs(M-np.eye(4)))>1e-4:
   ix,wt=np.array(W[k]).T;ix=ix.astype(int)
   delta[ix]+=(P[ix]@(M[:3,:3]-np.eye(3)).T+M[:3,3])*wt[:,None]
 poses.append(delta)
d=poses
shapes=dict(browInnerUp=d[5]+d[6],cheekPuff=d[24],jawForward=d[30],jawLeft=d[27],jawRight=d[28],jawOpen=d[39],mouthClose=d[31]-.18*d[39],mouthFunnel=.65*d[41]+.29*d[39],mouthPucker=d[41],mouthLeft=d[42],mouthRight=d[43],mouthRollLower=d[33],mouthRollUpper=d[36],mouthShrugLower=d[31],mouthShrugUpper=.55*d[35]+.35*d[37],tongueOut=d[52])
for i,side in enumerate(['Left','Right']):
 mask=np.clip(.5+P[:,0:1]*(1-2*i)*6,0,1)
 for k,a in dict(browDown=d[1+i],browOuterUp=d[3+i],cheekSquint=d[22+i],eyeBlink=d[10+i]+.25*d[12+i],eyeLookDown=d[14+i],eyeLookIn=d[18+3*i],eyeLookOut=d[20-i],eyeLookUp=d[16+i],eyeSquint=d[12+i],eyeWide=d[8+i],mouthDimple=.5*d[46+i]+.25*d[44+i],mouthFrown=d[48+i],mouthLowerDown=d[32]*mask,mouthPress=(.55*d[31]+.28*d[33])*mask,mouthSmile=d[44+i],mouthStretch=d[46+i],mouthUpperUp=d[35]*mask,noseSneer=d[7]*mask).items():shapes[k+side]=a
assert len(shapes)==52
print('maxima',[(k,round(float(np.abs(a).max()),3)) for k,a in shapes.items() if np.abs(a).max()<.005 or np.abs(a).max()>.52])
import pickle
pickle.dump((P,faces,mats,W,bones,j,shapes),open('model.dat','wb'))
