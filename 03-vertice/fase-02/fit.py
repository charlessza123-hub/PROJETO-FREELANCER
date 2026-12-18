"""Ajuste dos pontos do manequim CC0 para a projeção do retrato aprovado."""
from base import *
from scipy.interpolate import RBFInterpolator
# coordenadas no render inicial da base e no retrato
pairs=[
(409,519,401,532),(456,499,458,509),(461,532,465,545),(514,521,521,535),
(698,521,692,532),(748,499,750,509),(754,532,748,545),(802,519,815,531),
(518,473,523,478),(463,453,457,458),(411,460,407,472),(699,473,691,476),(751,454,762,457),(804,460,810,467),
(607,505,604,510),(605,580,601,582),(606,680,602,683),(513,682,522,688),(699,682,698,690),
(538,708,548,711),(674,708,670,714),(606,735,609,735),
(496,837,485,844),(716,837,734,837),(606,830,609,836),(565,828,557,839),(647,828,659,835),
(575,786,575,800),(637,786,643,796),(606,901,609,885),
(607,948,606,957),(606,1053,610,1056),(426,970,431,977),(786,970,790,978),
(337,780,325,767),(875,780,889,767),(294,600,297,599),(918,600,918,596),
(277,443,289,442),(935,443,925,440),(313,335,318,339),(899,335,894,338),(608,310,607,311),
(335,228,356,250),(877,228,859,250),(606,12,606,125),(606,180,606,210)]
a=np.array(pairs)
q=P.copy()
x,y,d=P.T
clip=lambda a:np.clip(a,0,1)
front=clip((d-35)/245)
q[:,:2]+=RBFInterpolator(a[:,:2],a[:,2:]-a[:,:2],smoothing=48)(P[:,:2])*front[:,None]*clip((1115-y[:,None])/95)
# Volumes em profundidade estimados pela malha de base.
q[:,1]+=clip((315-y)/290)*(1-front)*104
ear=clip((abs(x-606)-250)/72)*clip((322-d)/208)*clip((y-388)/70)*clip((849-y)/96)
q[:,1]+=ear*46
q[:,0]+=ear*np.sign(x-606)*4
nose=np.exp(-((x-606)/72)**2-((y-686)/88)**2)*front
q[:,2]+=nose*48-18*np.exp(-((y-810)/137)**2)*front+13*np.exp(-((y-965)/60)**2)*front
q[:,2]+=np.exp(-((abs(x-606)-188)/79)**2-((y-599)/55)**2)*front*8
# Curvatura das pálpebras e contato labial
for cx in [466,749]:
 x1,y1,d1=q.copy().T
 w=clip((d1-362)/35)*np.exp(-((x1-cx)/57)**4-((y1-525)/36)**4)
 q[:,1]+=(525-y1)*.087*w+2*w
 q[:,2]+=w*1.5
q[:,1]+=-np.tanh((y-830)/4)*1.72*np.exp(-((y-830)/23)**2)*clip((d-490)/30)
q[:,0]+=np.sign(q[:,0]-606)*np.exp(-((y-877)/138)**2)*clip((abs(x-606)-115)/100)*9*clip((d+20)/180)
q[:,1]-=np.clip((q[:,1]-745)*.3,0,16)*ear
# Arredondar o hélix e os lóbulos, sem deformar os olhos.
x1,y1,d1=q.copy().T
aur=clip((abs(x1-606)-306)/25)*clip((260-d1)/141)
q[:,1]+=aur*(15*clip((589-y1)/55)-10*clip((y1-726)/42))
q[:,0]-=aur*np.sign(x1-606)*np.exp(-((y1-538)/30)**2)*7
# Hélice mais arredondada. Reorientar a orelha em direção à câmera.
x1,y1,d1=q.copy().T
sg=np.sign(x1-606)
r=np.abs(x1-606)
w=clip((r-278)/42)*clip((227-d1)/90)*clip((y1-432)/79)*clip((841-y1)/63)
q[:,1]+=w*(np.exp(-((y1-548)/47)**2)*(np.clip(r-346,-35,23)*.74-12)+np.exp(-((y1-746)/48)**2)*np.clip(9-(r-332)**2*.028,-22,11))
q[:,0]+=sg*w*(np.exp(-((y1-561)/49)**2)*7-np.exp(-((y1-753)/28)**2)*5)+sg*w*np.clip(d1*.135,-13,16)
q[:,2]+=w*(348-r)*.45
# Ajuste das comissuras e largura da mandíbula
q[:,0]+=sg*clip((r-130)/98)*np.exp(-((y1-912)/80)**2)*10*clip((d1+16)/100)
for cx in [466,749]:
 x1,y1,d1=q.copy().T
 rel=abs(x1-cx)
 w=clip((d1-355)/54)*np.exp(-((x1-cx)/86)**6-((y1-528)/39)**2)
 q[:,1]+=np.clip((rel-21)/32,0,1)*w*5.5
# Ajuste da nuca sob a gola. A borda inferior fica interna à camisa.
from collections import Counter
edges=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,np.roll(f,1)))
rim=set(i for edge,n in edges.items() if n==1 for i in edge)
loop=[min(rim)]
while len(loop)<len(rim):
 loop.append(next(i for i in rim if i not in loop and edges[tuple(sorted((i,loop[-1])))]==1))
angles=np.unwrap(np.arctan2(P[loop,2]+50,P[loop,0]-606))
angles=np.linspace(angles[0],angles[0]+np.sign(angles[-1]-angles[0])*2*np.pi,len(loop),endpoint=False)
q[loop]=np.c_[606+249*np.cos(angles),np.full(len(loop),1220),-65+239*np.sin(angles)]
mask=(q[:,1]>935)&(q[:,2]<310)
q[mask,0]=606+(q[mask,0]-606)*np.minimum(1,273/np.maximum(1,abs(q[mask,0]-606)))
F=F.tolist()
# Tampa de quads sob a gola
k=len(loop)//4
grid={}
for i in range(k):
 for j,pt in enumerate([(i,0),(k,i),(k-i,k),(0,k-i)]):grid[pt]=loop[i+j*k]
extra=[]
for j in range(1,k):
 for i in range(1,k):
  t=i/k;u=j/k
  def lerp(a,b,t):return q[grid[a]]*(1-t)+q[grid[b]]*t
  p=lerp((0,j),(k,j),t)+lerp((i,0),(i,k),u)-lerp((0,0),(k,0),t)*(1-u)-lerp((0,k),(k,k),t)*u
  grid[i,j]=len(q)+len(extra);extra.append(p)
for j in range(k):
 for i in range(k):F.append([grid[i,j],grid[i+1,j],grid[i+1,j+1],grid[i,j+1]])
q=np.r_[q,extra]
np.savez('head.npz',q=q,faces=np.array(F))
