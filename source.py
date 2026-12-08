import json,os,urllib.request
bl=int.bit_length;bc=int.bit_count
JUMP=[];MIR=[];MPST=[];KPST=[]
ADV=(0,0,1,1,6,7,23,0);CEN=(-11,0,-1,-1,-1,-1,0,-11)
def _sq(r,f):return r*4+(f-(r&1))//2
for s in range(32):
 r=s//4;f=(s%4)*2+(r&1);jp=[]
 for dr in (1,-1):
  for df in (-1,1):
   r1,f1=r+dr,f+df
   if 0<=r1<8 and 0<=f1<8:
    r2,f2=r+2*dr,f+2*df
    if 0<=r2<8 and 0<=f2<8:jp.append((dr,_sq(r1,f1),_sq(r2,f2)))
 JUMP.append(jp)
 MIR.append(_sq(7-r,7-f))
 MPST.append(ADV[r]+CEN[f]+12*(r==0))
 KPST.append((f in (0,7))*2+(r in (0,7)))
FULL=0xFFFFFFFF
EN7=0x0F0F0F0F;ON7=0x70707070;EN0=0x0E0E0E0E;ON0=0xF0F0F0F0
def NE_(x):return (((x&EN7)<<4)|((x&ON7)<<5))&FULL
def NW_(x):return (((x&EN0)<<3)|((x&ON0)<<4))&FULL
def SE_(x):return ((x&EN7)>>4)|((x&ON7)>>3)
def SW_(x):return ((x&EN0)>>5)|((x&ON0)>>4)
DIRS=((NE_,SW_),(NW_,SE_),(SE_,NW_),(SW_,NE_))
QDIRS=((NE_,-4,-5,1),(NW_,-3,-4,1),(SE_,4,3,0),(SW_,5,4,0))
KV=119;MATE=10**5
from random import Random
_r=Random(7);Z=[_r.getrandbits(64) for _ in range(129)];ZSIDE=Z[128]
def sqs(bb):
 while bb:
  l=bb&-bb;yield bl(l)-1;bb^=l
TTMASK=1048575
TTK=[0]*1048576;TTV=[0]*1048576;TTG=[0]*1048576;TTGENL=[1]
class _TT:
 def clear(self):
  TTGENL[0]+=1
TT=_TT()
nodes=0;budget=0
class Abort(Exception):pass
def _cap(s,king,bm,bk,wm,wk,side,cap,fr,out):
 occ=bm|bk|wm|wk;foe=(wm|wk) if side==0 else (bm|bk);ext=0
 for dr,mid,land in JUMP[s]:
  if not king and dr!=(1 if side==0 else -1):continue
  if (foe>>mid)&1 and not (occ>>land)&1:
   ext=1;mb=1<<mid;lb=1<<land;sb=1<<s
   if not king and land//4==(7 if side==0 else 0):
    out.append(fr|(land<<6)|((cap|mb)<<12)|(1<<44))
   else:
    P=[bm,bk,wm,wk];mi=side*2;fi=(1-side)*2
    P[mi+1 if king else mi]^=sb^lb;P[fi]&=~mb;P[fi+1]&=~mb
    _cap(land,king,P[0],P[1],P[2],P[3],side,cap|mb,fr,out)
 if not ext and cap:out.append(fr|(s<<6)|(cap<<12))
def gen(bm,bk,wm,wk,side):
 occ=bm|bk|wm|wk
 allp,kings,cr,foe=(bm|bk,bk,7,wm|wk) if side==0 else (wm|wk,wk,0,bm|bk)
 emp0=~occ&FULL
 src=0
 for i,(fw,rv) in enumerate(DIRS):
  p=allp if (i<2)==(side==0) else kings
  L=fw(fw(p)&foe)&emp0
  src|=rv(rv(L))
 caps=[]
 for s in sqs(src):_cap(s,(kings>>s)&1,bm,bk,wm,wk,side,0,s,caps)
 if caps:return caps
 qs=[]
 dirs=QDIRS if side==0 else [(a,b,c,1-d) for a,b,c,d in (QDIRS[2],QDIRS[3],QDIRS[0],QDIRS[1])]
 for fw,oO,oE,fwd in dirs:
  p=allp if fwd else kings
  tg=fw(p)&emp0
  while tg:
   l=tg&-tg;sq=bl(l)-1;tg^=l;fr=sq+(oO if (sq//4)&1 else oE)
   qs.append(fr|(sq<<6)|((1<<44) if (fwd and not (kings>>fr)&1 and sq//4==cr) else 0))
 return qs
def apply(bm,bk,wm,wk,side,mv,sc,h=0):
 fr=mv&63;to=(mv>>6)&63;cap=(mv>>12)&FULL;crown=mv>>44
 b=1<<fr;t=1<<to;h^=ZSIDE
 P=[bm,bk,wm,wk];mi=side*2;ki=mi+1;fi=2-mi;sgn=1-side*2
 mf,mt=(fr,to) if side==0 else (MIR[fr],MIR[to])
 if P[mi]&b:
  P[mi]^=b;h^=Z[mi*32+fr]
  if crown:P[ki]|=t;h^=Z[ki*32+to];sc+=sgn*(KV-100+KPST[to]-MPST[mf])
  else:P[mi]|=t;h^=Z[mi*32+to];sc+=sgn*(MPST[mt]-MPST[mf])
 else:P[ki]^=b^t;h^=Z[ki*32+fr]^Z[ki*32+to];sc+=sgn*(KPST[to]-KPST[fr])
 vk=P[fi+1];P[fi]&=~cap;P[fi+1]&=~cap
 for s in sqs(cap):
  isking=(vk>>s)&1
  sc+=sgn*((KV+KPST[s]) if isking else (100+(MPST[MIR[s]] if sgn>0 else MPST[s])))
  h^=Z[(fi+1 if isking else fi)*32+s]
 return P[0],P[1],P[2],P[3],sc,h
def scorehash(bm,bk,wm,wk,side):
 s=0;h=ZSIDE if side else 0
 for bb,v,pst,mir,off in ((bm,100,MPST,0,0),(bk,KV,KPST,0,32),(wm,-100,MPST,1,64),(wk,-KV,KPST,0,96)):
  for sq in sqs(bb):s+=v+(pst[MIR[sq]] if mir else pst[sq])*(1 if v>0 else -1);h^=Z[off+sq]
 return s,h

def ev(bm,bk,wm,wk,nc,sc):
 nb,nB,nw,nW=bc(bm),bc(bk),bc(wm),bc(wk)
 mat=100*(nb-nw)+KV*(nB-nW)
 s=sc+mat*(24-nb-nB-nw-nW)//48
 if nc>18:s-=mat*(nc-18)//60
 if not (nb or nw):
  if nB==nW:s=(s-sc)//4
  else:
   weak,sgn=(wk,1) if nB>nW else (bk,-1)
   hd=0
   for sq in sqs(weak):
    r=sq//4;f=(sq%4)*2+(r&1);hd+=(3-min(f,7-f,r,7-r))*25
   s+=sgn*(250+hd)
 return s
def order(moves,ttmv,ply=0,fk=0):
 def v(mv):
  fr=mv&63;to=(mv>>6)&63;cap=(mv>>12)&FULL
  return -(1000000 if fr*32+to==ttmv else (500000+100*cap.bit_count()+30*(cap&fk).bit_count() if cap else 0))
 return sorted(moves,key=v)
def search(bm,bk,wm,wk,side,nc,depth,alpha,beta,ply,sc,h,TTK=TTK,TTV=TTV,TTG=TTG,TTGENL=TTGENL):
 global nodes;nodes+=1
 if nodes>budget:raise Abort
 if nc>=40:
  mat=(100*(bc(bm)-bc(wm))+KV*(bc(bk)-bc(wk)))*(1-side*2)
  return -max(-120,min(120,mat//2))
 ttmv=0;ti=h&TTMASK;gen_=TTGENL[0]
 if depth>0 and TTG[ti]==gen_ and TTK[ti]==(h>>20):
  ent=TTV[ti];ttmv=ent&1023
  if (ent>>42)>=depth and ply>0:
   v=((ent>>10)&0x3FFFFFFF)-200000;fl=(ent>>40)&3
   if v>MATE-1000:v-=ply
   elif v<-MATE+1000:v+=ply
   if fl==0 or (fl==1 and v>=beta) or (fl==2 and v<=alpha):return v
 moves=gen(bm,bk,wm,wk,side)
 if not moves:return -MATE+ply
 if depth<=0 and ((moves[0]>>12)&FULL)==0:
  v=ev(bm,bk,wm,wk,nc,sc);stand=(v if side==0 else -v)+4
  return beta if stand>=beta else (stand if stand>alpha else alpha)
 a0=alpha;best=-MATE;bmv=moves[0]
 for i,mv in enumerate(order(moves,ttmv,ply,wk if side==0 else bk)):
  cap=(mv>>12)&FULL
  a,b2,c,d,e,f=apply(bm,bk,wm,wk,side,mv,sc,h);nnc=0 if cap else nc+1
  if i==0:
   v=-search(a,b2,c,d,side^1,nnc,depth-1,-beta,-alpha,ply+1,e,f)
  else:
   red=1 if (depth>=3 and i>=3 and not cap and not (mv>>44)) else 0
   v=-search(a,b2,c,d,side^1,nnc,depth-1-red,-alpha-1,-alpha,ply+1,e,f)
   if v>alpha and (red or v<beta):
    v=-search(a,b2,c,d,side^1,nnc,depth-1,-beta,-alpha,ply+1,e,f)
  if v>best:
   best=v;bmv=mv
   if v>alpha:alpha=v
   if alpha>=beta:break
 fl=2 if best<=a0 else (1 if best>=beta else 0)
 v=best+(ply if best>MATE-1000 else (-ply if best<-MATE+1000 else 0))
 if depth>0:
  TTK[ti]=h>>20;TTG[ti]=gen_
  TTV[ti]=(depth<<42)|(fl<<40)|((v+200000)<<10)|((bmv&63)*32+((bmv>>6)&63))
 return best
def path_of(bm,bk,wm,wk,side,mv):
 fr=mv&63;to=(mv>>6)&63;cap=(mv>>12)&FULL
 if not cap:return (fr,to)
 occ=(bm|bk|wm|wk)&~(1<<fr)
 def dfs(s,rem,occ,path):
  if not rem:return path if s==to else None
  for dr,mid,land in JUMP[s]:
   if (rem>>mid)&1 and not (occ>>land)&1:
    r=dfs(land,rem&~(1<<mid),occ&~(1<<mid),path+[land])
    if r:return r
 return dfs(fr,cap,occ,[fr]) or (fr,to)
def _bookidx():
 S=[(0xFFF,0,0xFFF00000,0,0)]
 for d in range(3):
  S2=[]
  for bm,bk,wm,wk,side in S:
   for m in gen(bm,bk,wm,wk,side):
    nb=apply(bm,bk,wm,wk,side,m,0)
    S2.append((nb[0],nb[1],nb[2],nb[3],side^1))
  S=S2
 return {k[:4]:i for i,k in enumerate(sorted(set(S)))}
BOOKIDX=_bookidx()
from base64 import b85decode
BOOK=b85decode("009681p)v800#vH0RRL51poj91p@#80|o{I00aO4000950{{dC00RI6000001O^8N1_A~I1O@^C0s#gF00IL500ja71ONa5000620|o#B00IC20|5X4000001^@s60|Nj90ssI2000L71^@;J1qKEI0RsjG1OWg90RRF90|Ed60ssI20000600aO41po#G0000200IU80ssaE0RaF81_1#800993000320RR910096200032000010000000031009930RRC2000C5")
def choose(bm,bk,wm,wk,side,nc,nb_):
 global nodes,budget
 budget=nb_;nodes=0
 moves=gen(bm,bk,wm,wk,side)
 if len(moves)==1:return moves[0],0,1
 if side==1:
  bi=BOOKIDX.get((bm,bk,wm,wk))
  if bi is not None:return sorted(moves)[BOOK[bi]],0,1
 sc0,h0=scorehash(bm,bk,wm,wk,side)
 best=moves[0];bestsc=0;depth=1
 while depth<=64:
  try:
   alpha=-MATE;bs=-MATE;bmv=best
   for mv in order(moves,(best&63)*32+((best>>6)&63)):
    a,b2,c,d,e,f=apply(bm,bk,wm,wk,side,mv,sc0,h0);nnc=0 if ((mv>>12)&FULL) else nc+1
    if alpha==-MATE:
     v=-search(a,b2,c,d,side^1,nnc,depth-1,-MATE,-alpha,1,e,f)
    else:
     v=-search(a,b2,c,d,side^1,nnc,depth-1,-alpha-1,-alpha,1,e,f)
     if v>alpha:v=-search(a,b2,c,d,side^1,nnc,depth-1,-MATE,-alpha,1,e,f)
    if v>bs:bs=v;bmv=mv
    if v>alpha:alpha=v
   best=bmv;bestsc=bs
  except Abort:break
  if nodes>budget*.45:break
  depth+=1
 return best,bestsc,nodes
def parse(pos):
 p=pos.split();bb=[0]*4
 for i,ch in enumerate(p[0]):
  if ch in 'bBwW':bb['bBwW'.index(ch)]|=1<<i
 return *bb,p[1]!='b',int(p[2])
def mvstr(bm,bk,wm,wk,side,mv):
 return "".join("abcdefgh"[(s%4)*2+((s//4)&1)]+str(s//4+1) for s in path_of(bm,bk,wm,wk,side,mv))
TOTAL_NODES=5.5e6;spent=0
def move_budget(rating,pieces,game_no,nc,capchoice):
 base=(20000,28000,38000,55000,85000)[(pieces<19)+(pieces<15)+(pieces<11)+(pieces<7)]
 mult=(.05,.4,1.3,1.8,2.6)[(rating>911)+(rating>1235)+(rating>1385)+(rating>1585)]
 avg=(TOTAL_NODES-spent)/((24-game_no)*50+25)
 b=base*mult
 lim=4 if (pieces<=8 or rating>1385) else 2.2
 b=min(max(b,avg*.3),avg*lim)
 if capchoice:b*=1.25
 if nc>=30:b*=1.4
 return max(800,min(34000,int(b)))
def main():
 global spent
 url=os.environ["MAKEFUN_ENV_URL"]
 def post(p,b):
  return json.load(urllib.request.urlopen(urllib.request.Request(url+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})))
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   legal=g["legal_moves"]
   if len(legal)==1:mv=legal[0]
   else:
    bm,bk,wm,wk,side,nc=parse(g["position"])
    capchoice=abs(int(legal[0][3])-int(legal[0][1]))==2
    b=move_budget(g.get("opponent_rating") or 1200,bc(bm|bk|wm|wk),g.get("game") or 1,nc,capchoice)
    m,sc,nd=choose(bm,bk,wm,wk,side,nc,b);spent+=nd
    mv=mvstr(bm,bk,wm,wk,side,m)
    if mv not in legal:mv=legal[0]
   g=post("/move",{"game":g["game"],"move":mv})
if os.environ.get("MAKEFUN_ENV_URL"):main()
