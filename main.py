import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
SQ=[(i//4,(i%4)*2+(i//4)%2) for i in range(32)]
def IX(r,f):return r*4+(f-r%2)//2
ST=[]
for r,f in SQ:
 d=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  a,b=r+dr,f+df
  d.append(IX(a,b) if 0<=a<8 and 0<=b<8 else -1)
 ST.append(d)
NM=[F[f]+str(r+1) for r,f in SQ]
ADV=(0,2,4,7,11,16,22,0)
BUDGET=13000
class Stop(Exception):pass
def jumps(b,i,side,path):
 p=b[i];res=[]
 dirs=range(4) if p.isupper() else (0,1) if side=="b" else (2,3)
 for d in dirs:
  m=ST[i][d]
  if m<0:continue
  l=ST[m][d]
  if l<0:continue
  q=b[m]
  if q=="." or q.lower()==side or b[l]!=".":continue
  b2=b[:];b2[i]=".";b2[m]=".";b2[l]=p
  if p=="b" and SQ[l][0]==7 or p=="w" and SQ[l][0]==0:res.append(path+[l])
  else:
   s=jumps(b2,l,side,path+[l])
   res+=s if s else [path+[l]]
 return res
def gen(b,side):
 caps=[]
 for i in range(32):
  if b[i].lower()==side:caps+=jumps(b,i,side,[i])
 if caps:return caps,1
 mv=[]
 for i in range(32):
  p=b[i]
  if p.lower()!=side:continue
  dirs=range(4) if p.isupper() else (0,1) if side=="b" else (2,3)
  for d in dirs:
   j=ST[i][d]
   if j>=0 and b[j]==".":mv.append([i,j])
 return mv,0
def apply(b,mv):
 b=b[:];p=b[mv[0]];b[mv[0]]="."
 for a,c in zip(mv,mv[1:]):
  if abs(SQ[a][0]-SQ[c][0])==2:b[IX((SQ[a][0]+SQ[c][0])//2,(SQ[a][1]+SQ[c][1])//2)]="."
 b[mv[-1]]=p
 if p=="b" and SQ[mv[-1]][0]==7:b[mv[-1]]="B"
 elif p=="w" and SQ[mv[-1]][0]==0:b[mv[-1]]="W"
 return b
def ev(b):
 s=0;n=0
 for i,p in enumerate(b):
  if p==".":continue
  n+=1;r,f=SQ[i]
  if p=="b":s+=100+ADV[r]+(8 if r==0 else 0)
  elif p=="B":s+=175+(8 if 2<=r<=5 and 2<=f<=5 else 0)
  elif p=="w":s-=100+ADV[7-r]+(8 if r==7 else 0)
  else:s-=175+(8 if 2<=r<=5 and 2<=f<=5 else 0)
 if s>0:s+=(24-n)*2
 elif s<0:s-=(24-n)*2
 return s
def search(b,side,depth,alpha,beta,nc,ply,nodes,tt):
 nodes[0]+=1
 if nodes[0]>BUDGET:raise Stop
 mv,iscap=gen(b,side)
 if not mv:return -100000+ply
 if nc>=40:return 0
 if depth<=0 and not iscap:return ev(b) if side=="b" else -ev(b)
 key=("".join(b),side)
 ent=tt.get(key)
 if ent and ent[0]>=depth:
  _,v,fl,bm=ent
  if fl==0:return v
  if fl==1:alpha=max(alpha,v)
  else:beta=min(beta,v)
  if alpha>=beta:return v
 else:bm=None
 if bm and bm in mv:mv.remove(bm);mv.insert(0,bm)
 opp="w" if side=="b" else "b"
 best=-10**9;a0=alpha;bestmv=mv[0]
 for m in mv:
  v=-search(apply(b,m),opp,depth-1,-beta,-alpha,0 if iscap else nc+1,ply+1,nodes,tt)
  if v>best:best=v;bestmv=m
  if v>alpha:alpha=v
  if alpha>=beta:break
 fl=0 if a0<best<beta else 1 if best>=beta else 2
 tt[key]=(depth,best,fl,bestmv)
 return best
def choose(pos,legal):
 f=pos.split();b=list(f[0]);side=f[1];nc=int(f[2])
 mv,iscap=gen(b,side)
 if len(mv)==1:return "".join(NM[i] for i in mv[0])
 opp="w" if side=="b" else "b"
 best=mv[0];tt={};nodes=[0]
 try:
  for depth in range(1,40):
   alpha=-10**9;cur=mv[0]
   for m in mv:
    v=-search(apply(b,m),opp,depth-1,-10**9,-alpha,0 if iscap else nc+1,1,nodes,tt)
    if v>alpha:alpha=v;cur=m
   best=cur
   mv.remove(best);mv.insert(0,best)
 except Stop:pass
 s="".join(NM[i] for i in best)
 return s if s in legal else legal[0]
def post(path,body):
 req=urllib.request.Request(U+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(req) as r:return json.load(r)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
