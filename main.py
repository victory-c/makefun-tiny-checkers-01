# SPDX-License-Identifier: MIT
import os,json,urllib.request
S=[r*16+c for r in range(8) for c in range(8) if (r+c)%2==0]
N={s:chr(97+s%16)+str(s//16+1) for s in S}
D={1:(15,17),2:(15,17,-15,-17),3:(-15,-17),4:(15,17,-15,-17)}
V=[0,100,175,100,175]
T={(s,p):[s+d for d in D[p] if not (s+d)&136] for s in S for p in D}
J={(s,p):[(s+d,s+2*d) for d in D[p] if not (s+2*d)&136] for s in S for p in D}
E={}
for p in D:
 for s in S:
  r=s//16;c=s%16;a=7-r if p>2 else r
  E[p,s]=V[p]+(a*3+(7 if a==0 else 0)+(3 if c in (0,7) else 0) if p%2 else 12-abs(2*c-7)-abs(2*r-7))
class Stop(Exception):pass
def moves(b,t,leaf=False):
 cap=[];quiet=[]
 def jump(a,s,p,path):
  found=False
  for m,e in J[s,p]:
   q=a[m]
   if q and (q>2)!=(p>2) and not a[e]:
    z=a.copy();z[s]=z[m]=0;z[e]=p
    route=path+(e,);found=True
    if p%2 and e//16==(7 if p==1 else 0):
     z[e]=p+1;cap.append((route,z,True))
    else:jump(z,e,p,route)
  if not found and len(path)>1:cap.append((path,a,True))
 for s in S:
  p=b[s]
  if p and (p>2)==t:jump(b,s,p,(s,))
 if cap:return cap
 for s in S:
  p=b[s]
  if not p or (p>2)!=t:continue
  for e in T[s,p]:
   if not b[e]:
    z=b.copy();z[s]=0;z[e]=p+1 if p%2 and e//16==(7 if p==1 else 0) else p
    quiet.append(((s,e),z,False))
    if leaf:return quiet
 return quiet
def evaluate(b,t):
 total=0;material=[0,0]
 for s in S:
  p=b[s]
  if not p:continue
  side=p>2
  material[side]+=V[p];total+=E[p,s]*(-1 if side else 1)
 total+=(material[0]-material[1])*80/(sum(material)+1)
 return int(total)*(-1 if t else 1)
def search(b,t,d,alpha,beta,q,ply):
 global nodes
 nodes+=1
 if nodes>limit:raise Stop
 if q>=40:return 0
 key=(bytes(b),t,q);old=table.get(key);start=alpha
 if old and old[0]>=d and (old[2]==0 or old[2]==1 and old[1]>=beta or old[2]==2 and old[1]<=alpha):return old[1]
 ms=moves(b,t,d<=0)
 if not ms:return -20000+ply
 if ply>=end:return 0
 if d<=0 and not ms[0][2]:return evaluate(b,t)
 hint=old[3] if old else None
 ms.sort(key=lambda m:(m[0]==hint,len(m[0]),m[1][m[0][-1]]%2==0,history.get((t,m[0]),0)),reverse=True)
 best=-30000;bm=ms[0][0]
 for i,(path,z,cap) in enumerate(ms):
  v=-search(z,not t,d-1,-beta if i==0 else -alpha-1,-alpha,0 if cap else q+1,ply+1)
  if i and alpha<v<beta:v=-search(z,not t,d-1,-beta,-alpha,0 if cap else q+1,ply+1)
  if v>best:best=v;bm=path
  alpha=max(alpha,v)
  if alpha>=beta:
   history[t,path]=history.get((t,path),0)+max(d,1)**2
   break
 if len(table)>90000:table.clear()
 table[key]=(d,best,1 if best>=beta else 2 if best<=start else 0,bm)
 return best
def choose(g):
 global nodes,limit,table,history,end
 text,side,q=g['position'].split();b=[0]*128
 for s,p in zip(S,text):b[s]='.bBwW'.index(p)
 t=side=='w';ms=moves(b,t);legal=g['legal_moves'];answer=legal[0]
 if len(legal)==1:return answer
 end=400-g.get('plies',3)
 nodes=0;limit=max(1000,18000*1024//(32+max(0,(g.get('plies',3)-3)//2))**2);table={};history={}
 for depth in range(1,30):
  try:
   search(b,t,depth,-30000,30000,int(q),0)
   path=table[(bytes(b),t,int(q))][3]
   candidate=''.join(N[s] for s in path)
   if candidate in legal:answer=candidate
  except Stop:break
 return answer
def post(route,data):
 req=urllib.request.Request(os.environ['MAKEFUN_ENV_URL']+route,json.dumps(data).encode(),{'Content-Type':'application/json'})
 with urllib.request.urlopen(req) as r:return json.load(r)
def main():
 while True:
  g=post('/game',{})
  if g['status']=='done':break
  while g['status']=='your_move':g=post('/move',{'game':g['game'],'move':choose(g)})
if __name__=='__main__':main()
