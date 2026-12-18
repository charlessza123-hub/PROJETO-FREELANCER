from scipy.optimize import milp,LinearConstraint,Bounds
import numpy as np
for shifts in [[(5,14,7),(5,14,8),(7,16,7),(9,19,8),(12,22,8),(14,22,7),(18,22,4)],[(5,13,7),(5,14,7),(7,17,8),(9,18,7),(11,21,8),(13,22,7),(18,22,4)]]:
 m=8*7*7;x=np.eye(m).reshape((8,7,7,m));a=[];lo=[];hi=[]
 def add(c,l,h):a.append(c);lo.append(l);hi.append(h)
 for d in range(7):
  for t in range(7):
   n=int((d,t)!=(6,6));add(x[:,d,t].sum(0),n,n)
 for i in range(8):
  for d in range(7):
   n=int(d!=min(i,6));add(x[i,d].sum(0),n,n)
   if not n:continue
   delay=2 if (d+1)%7==min(i,6) else 1
   for end in set(z[1] for z in shifts):
    add(sum(x[i,d,t] for t,(_,e,_) in enumerate(shifts) if e>=end)+sum(x[i,(d+delay)%7,t] for t,(s,_,_) in enumerate(shifts) if s<end-13),0,1)
  add(sum(x[i,:,t].sum(0)*n for t,(_,_,n) in enumerate(shifts)),39,44)
 cost=np.array([abs((i*6/7)-t) for i in range(8) for d in range(7) for t in range(7)])
 res=milp(cost,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(a,lo,hi),options={'time_limit':10})
 print(res.message)
 if res.x is not None:
  for row in res.x.reshape((8,7,7)):
   print(''.join('ABCDEFG'[np.argmax(r)] if max(r)>.5 else '-' for r in row),round(np.dot(row.sum(0),[e[2] for e in shifts])))
