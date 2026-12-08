# Tiny Checkers engine — readable source (v8).
# English draughts on a 128-bit integer board (four 32-bit planes),
# alpha-beta search with PVS, transposition table, killers and history,
# quiescence on captures, and a deterministic 10,000-node budget per move
# shaped only by counts (never a clock). This file is packed into the
# 4 KB entrypoint main.py with the kit command:
#   node cli/makefun.mjs compress engine.py --out main.py
import json,os,sys,http.client
from urllib.parse import urlparse as P
U=P(os.environ["MAKEFUN_ENV_URL"]);C=http.client.HTTPConnection(U.hostname,U.port or 80,timeout=30)
SJ=[]
for q in range(32):
 r,f=q//4,(q%4)*2+(q//4)%2;w=[]
 for a,b in((1,1),(1,-1),(-1,1),(-1,-1)):
  r2,f2=r+a,f+b
  if 0<=r2<8 and 0<=f2<8:
   m=r2*4+f2//2;r3,f3=r+2*a,f+2*b;n=r3*4+f3//2 if 0<=r3<8 and 0<=f3<8 else -1;w.append((m,n))
  else:w.append((-1,-1))
 SJ.append(tuple(w))
BM=[1<<i for i in range(32)]
MB=[0]*32;MW=[0]*32;MK=[0]*32;LB=[0]*32;LW=[0]*32;LK=[0]*32
for q in range(32):
 for x in(0,1):
  m,n=SJ[q][x]
  if m>=0:MB[q]|=BM[m]
  if n>=0:LB[q]|=BM[n]
 for x in(2,3):
  m,n=SJ[q][x]
  if m>=0:MW[q]|=BM[m]
  if n>=0:LW[q]|=BM[n]
 for x in range(4):
  m,n=SJ[q][x]
  if m>=0:MK[q]|=BM[m]
  if n>=0:LK[q]|=BM[n]
KFB=[BM[i]|BM[i]<<32 for i in range(32)];KFW=[BM[i]<<64|BM[i]<<96 for i in range(32)]
KTB=[BM[i]<<32 for i in range(32)];KTW=[BM[i]<<96 for i in range(32)]
PM=[0,0,0,0,2,3,3,2,3,5,5,3,5,7,7,5,7,9,9,7,9,12,12,9,6,8,8,6,10,10,10,10]
PK=[0,2,2,0,2,5,5,2,2,6,6,2,2,6,6,2,2,6,6,2,2,6,6,2,2,5,5,2,0,2,2,0]
PR=PM[::-1];KR=PK[::-1];KV=175;BUD=10000;MATE=100000
N=[0];T={};Y=[0]*400;H=[0]*2048;GM=[0,0,0]
class X(Exception):pass
def jp(f,s,o,p,c,g,d,Cm,M):
 a=0
 for x in d:
  m,n=SJ[s][x]
  if m<0 or n<0:continue
  if(p&BM[m])and not(o&BM[n]):
   a=1;e=c|BM[m]
   if not g and(Cm&BM[n]):M.append(f|n<<5|e<<10|1<<42)
   else:jp(f,n,o&~BM[m],p&~BM[m],e,g,d,Cm,M)
 if not a and c:M.append(f|s<<5|c<<10)
def spl(bd,s):
 if s==0:return bd&0xFFFFFFFF,bd>>32&0xFFFFFFFF,bd>>64&0xFFFFFFFF,bd>>96&0xFFFFFFFF
 return bd>>64&0xFFFFFFFF,bd>>96&0xFFFFFFFF,bd&0xFFFFFFFF,bd>>32&0xFFFFFFFF
def gen(bd,s):
 om,ok,em,ek=spl(bd,s);o=om|ok;p=em|ek;a=o|p;Cm=0xF0000000 if s==0 else 15;caps=[];qui=[];b=o
 while b:
  l=b&-b;q=l.bit_length()-1;b^=l;g=ok&l
  if g:d=(0,1,2,3);mm=MK[q]
  elif s==0:d=(0,1);mm=MB[q]
  else:d=(2,3);mm=MW[q]
  hj=0
  if p&mm:
   for x in d:
    m,n=SJ[q][x]
    if m>=0 and(p&BM[m])and n>=0 and not(a&BM[n]):hj=1;break
  if hj:jp(q,q,a,p,0,g,d,Cm,caps)
  elif not caps:
   for x in d:
    m,n=SJ[q][x]
    if m>=0 and not(a&BM[m]):qui.append(q|m<<5|((1<<42)if not g and(Cm&BM[m])else 0))
 return caps if caps else qui
def gcap(bd,s):
 om,ok,em,ek=spl(bd,s);o=om|ok;p=em|ek;a=o|p;Cm=0xF0000000 if s==0 else 15;caps=[];hq=0;b=o
 while b:
  l=b&-b;q=l.bit_length()-1;b^=l;g=ok&l
  if g:d=(0,1,2,3);mm=MK[q]
  elif s==0:d=(0,1);mm=MB[q]
  else:d=(2,3);mm=MW[q]
  if p&mm:
   for x in d:
    m,n=SJ[q][x]
    if m>=0 and(p&BM[m])and n>=0 and not(a&BM[n]):jp(q,q,a,p,0,g,d,Cm,caps);break
  if~a&mm:hq=1
 return caps,hq
def apl(bd,s,m):
 f=m&31;t=m>>5&31;c=m>>10&0xFFFFFFFF;w=m>>42&1
 if s==0:
  if bd&KTB[f]:bd=bd&~KFB[f]|KTB[t]
  else:
   bd&=~BM[f];bd|=KTB[t]if w else BM[t]
  bd&=~(c<<64);bd&=~(c<<96)
 else:
  if bd&KTW[f]:bd=bd&~KFW[f]|KTW[t]
  else:
   bd&=~(BM[f]<<64);bd|=KTW[t]if w else BM[t]<<64
  bd&=~c;bd&=~(c<<32)
 return bd
def pst(b,V):
 s=0
 while b:
  l=b&-b;s+=V[l.bit_length()-1];b^=l
 return s
def ev(bd,s):
 bm=bd&0xFFFFFFFF;bk=bd>>32&0xFFFFFFFF;wm=bd>>64&0xFFFFFFFF;wk=bd>>96&0xFFFFFFFF
 m=100*(bm.bit_count()-wm.bit_count())+KV*(bk.bit_count()-wk.bit_count())
 v=m+pst(bm,PM)+pst(bk,PK)-pst(wm,PR)-pst(wk,KR)+m*(24-(bm|bk|wm|wk).bit_count())//96
 return v if s==0 else -v
def order(v,t,p,s,ek):
 if t:
  try:v.remove(t);v.insert(0,t)
  except ValueError:pass
 if len(v)>1:
  k=Y[p*2];j=Y[p*2+1];h=s*1024;z=[]
  for m in v:
   c=m>>10&0xFFFFFFFF;q=0
   if c:q+=100*c.bit_count()+75*(c&ek).bit_count()
   if m>>42&1:q+=50
   if m==k or m==j:q+=40
   q+=H[h+(m&31)*32+(m>>5&31)]>>4;z.append((-q,m))
  z.sort();v[:]=[m for _,m in z]
def search(bd,s,d,a,b,p,n,L):
 if n>=40:return 0
 k=bd|s<<128|n<<129;e=T.get(k);t=0
 if e and e[0]>=d:
  g,v,m=e[1],e[2],e[3];t=m
  if g==1:return v
  if g==2 and v>=b:return v
  if g==3 and v<=a:return v
 N[0]+=1
 if N[0]>=L:raise X
 if d<=0:
  V,hq=gcap(bd,s)
  if not V:return -MATE+p if not hq else ev(bd,s)
  d=0
 else:
  V=gen(bd,s)
  if not V:return -MATE+p
 ek=(bd>>96 if s==0 else bd>>32)&0xFFFFFFFF
 if d>1:order(V,t,p,s,ek)
 B=-MATE;M=V[0];A=a
 for i,m in enumerate(V):
  q=apl(bd,s,m);r=0 if m>>10&0xFFFFFFFF else n+1
  if i==0:v=-search(q,s^1,d-1,-b,-A,p+1,r,L)
  else:
   v=-search(q,s^1,d-1,-A-1,-A,p+1,r,L)
   if A<v<b:v=-search(q,s^1,d-1,-b,-A,p+1,r,L)
  if v>B:B=v;M=m
  if v>A:
   A=v
   if A>=b:
    if not(m>>10&0xFFFFFFFF):
     if Y[p*2]!=m:Y[p*2+1]=Y[p*2];Y[p*2]=m
     H[s*1024+(m&31)*32+(m>>5&31)]+=d*d+1
    break
 T[k]=(d,3 if B<=a else 2 if B>=b else 1,B,M)
 return B
def best(bd,s,n):
 V=gen(bd,s)
 if len(V)==1:return V[0]
 if len(T)>400000:T.clear()
 base=BUD
 if GM[0]>20:base=base*4//5
 elif GM[0]>16:base=base*9//10
 if GM[1]>40:base=base*4//5
 if GM[2]>650000:base=min(base,2500)
 if(bd&0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF).bit_count()<=8:base=base*4//5
 L=max(800,base);N[0]=0;M=V[0]
 for d in range(1,40):
  try:search(bd,s,d,-MATE,MATE,0,n,L)
  except X:break
  e=T.get(bd|s<<128|n<<129)
  if e is None:break
  M=e[3]
 GM[2]+=N[0]
 return M
def path(bm,bk,wm,wk,s,m):
 f=m&31;t=m>>5&31;c=m>>10&0xFFFFFFFF
 if not c:return[f,t]
 if s:om,ok,em,ek=wm,wk,bm,bk
 else:om,ok,em,ek=bm,bk,wm,wk
 o=om|ok;p=em|ek;g=ok&BM[f];Cm=0xF0000000 if s==0 else 15;Dd=(0,1)if s==0 else(2,3);d=(0,1,2,3)if g else Dd;z=[(f,o,p,c,[f])]
 while z:
  q,oc,op,l,h=z.pop()
  if q==t and not l:return h
  if not l:continue
  for x in d:
   a,n=SJ[q][x]
   if a<0 or n<0:continue
   if(l&BM[a])and not(oc&BM[n]):
    if not g and(Cm&BM[n]):
     if n==t and(l&~BM[a])==0:return h+[n]
     continue
    z.append((n,oc&~BM[a],op&~BM[a],l&~BM[a],h+[n]))
 raise ValueError("no path")
def post(p,b):
 C.request("POST",p,body=json.dumps(b),headers={"content-type":"application/json"});r=C.getresponse();d=r.read()
 if r.status>=400:sys.exit(f"{p}: HTTP {r.status}")
 return json.loads(d)
def sqn(s):
 r,f=s//4,(s%4)*2+(s//4)%2;return "abcdefgh"[f]+str(r+1)
while __name__=="__main__":
 g=post("/game",{})
 if g["status"]=="done":
  print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr);break
 GM[0]=g["game"];GM[1]=0;GM[2]=0
 while g["status"]=="your_move":
  pp=g["position"].split();bm=bk=wm=wk=0
  for i,ch in enumerate(pp[0]):
   if ch=="b":bm|=1<<i
   elif ch=="B":bk|=1<<i
   elif ch=="w":wm|=1<<i
   elif ch=="W":wk|=1<<i
  s=0 if pp[1]=="b" else 1;n=int(pp[2])if len(pp)>2 else 0
  bd=bm|bk<<32|wm<<64|wk<<96
  m=best(bd,s,n);GM[1]+=1
  v="".join(sqn(x)for x in path(bm,bk,wm,wk,s,m))
  if v not in g["legal_moves"]:sys.exit(f"illegal {v}")
  g=post("/move",{"game":g["game"],"move":v})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
