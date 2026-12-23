"""雪原 · 矿背斜。2026-12-07 旧井的检修竖道改由门内通行，开通采脉深巷西东两口。图层为冰雾、岩洞、远钻架、旧栈桥、冰壁、矿道与近石。
自选很亮。沿用 snowfield 阴天的冷丁香／紫灰 OKLCh。铁水与地热裂隙才有小片暖色。
--design 生成实尺度布局，--thumbs 为两档独立缩略，--stage final 输出正式七层、二维镜头及路线。
"""
from pathlib import Path
import sys,math,random,json,argparse
from functools import lru_cache
from PIL import Image,ImageDraw
import numpy as np
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import from_lch,to_lab,oklab_to_srgb
from oscarkit.checks import check_image,report
import snowfield_art as Snow
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/snow_orefold';P=OUT/'_preview';D=OUT/'_design';W,H=2760,1220
S={'sky':0,'ridge':.06,'far':.18,'midfar':.38,'mid':.62,'main':1,'front':1.4}
N={'camp':[72,280],'mould':[200,280],'gate':[353,302],'track':[500,330],'beam':[200,431],'timber':[500,431],'cart':[840,384],'strike':[1080,396],'service':[1410,435],'heel':[1650,500],'head':[1900,550],'face':[2185,568],'shaft':[2280,567],'sill':[2280,796],'rope':[2100,796],'old':[2100,1028],'wreck':[1660,1036],'deep':[1080,1058],'slab':[2340,988],'rift':[2670,1082],'belay':[1650,333],'drum':[1420,138],'rack':[1080,302],'tip':[1410,302],'walkway':[1660,953],'rescue':[2100,953]}
N['crew']=[315,297]
L=[]
def link(a,b,k='walk',pts=(),**opts):L.append(dict(a=a,b=b,kind=k,points=[N[a],*pts,N[b]],**opts))
link('camp','mould');link('mould','gate',pts=[[267,280],[315,297]]);link('gate','track',pts=[[393,303],[472,330]],requires='work')
link('mould','beam','ladder');link('beam','timber','platform');link('timber','track','ladder')
link('track','cart',pts=[[565,330],[663,363],[780,384]]);link('cart','strike',pts=[[910,384],[981,396]]);link('strike','service',pts=[[1164,396],[1280,428],[1350,435]])
link('service','heel',pts=[[1450,435],[1531,458],[1590,499]]);link('heel','head',pts=[[1712,501],[1790,542],[1841,550]]);link('head','face',pts=[[1993,552],[2040,568]]);link('face','shaft')
link('heel','belay','ladder');link('belay','drum','stairs',[[1590,333],[1470,182],[1436,182]])
link('strike','rack','ladder');link('rack','tip','platform');link('tip','service','ladder')
link('shaft','sill','ladder');link('sill','rope','platform');link('rescue','old','ladder');link('old','wreck',pts=[[2020,1028],[1910,1036]]);link('wreck','deep',pts=[[1550,1036],[1460,1056],[1190,1058]])
link('old','slab',pts=[[2170,1028],[2230,977]]);link('slab','rift',pts=[[2390,985],[2480,1054],[2570,1082]]);link('wreck','walkway','ladder');link('walkway','rescue','platform');link('rescue','rope','ladder')
# The route within each casing is behind the door. The lower return is at the wreck.
routes=[(e['a'],e['b']) for e in L if e['kind']=='ladder' and e['a']!='rescue']+[('rope','old')]
def mine_doors():
 links=[dict(at='face',to='snow_deepvein',entry='west'),dict(at='rift',to='snow_deepvein',entry='east')]
 for a,b in routes:
  links.extend([dict(at=a,to='snow_orefold',entry=b),dict(at=b,to='snow_orefold',entry=a)])
 return links
def walk_edges():
 # 同一条铸造斜坡的中间落脚点，站在工牌门前无需离开路面。
 out=[]
 for e in L:
  if (e['a'],e['b'])==('mould','gate'):
   n=e['points'].index(N['crew']);out+=[dict(e,b='crew',points=e['points'][:n+1]),dict(e,a='crew',points=e['points'][n:])]
  elif e['kind']!='ladder':out.append(e)
 return out
def jdata():
 return dict(size=[W,H],spawn='camp',nodes=N,paths=walk_edges(),doors=mine_doors()+[dict(at='crew',to='snow_spindle',entry='crew',requires='badge'),dict(at='camp',to='snow_spindle',entry='ore'),dict(at='cart',to='snow_power',entry='mine')],actions=[dict(at='strike',flag='strike')],effects=[dict(kind='ore',p=[1092,370],size=[7,4]),dict(kind='scanner',p=[358,279])],layers=[dict(name=k,speed=[s,s]) for k,s in S.items()],cameras={k:[*o,list(f)] for k,(o,f) in CAMS.items()})
def ln(d,p,c,w=1):d.line([(round(x),round(y)) for x,y in p],fill=c,width=w,joint='curve')
def pg(d,p,c):d.polygon([(round(x),round(y)) for x,y in p],fill=c)
def rr(d,x,y,u,v,c):d.rectangle((round(min(x,u)),round(min(y,v)),round(max(x,u)),round(max(y,v))),fill=c)
def ell(d,x,y,rx,ry,c):d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
def cam(f):return tuple(max(0,min(x-t,w-v)) for x,t,w,v in zip(f,[200,203],[W,H],[480,270]))
CAMS={k:(cam(f),f) for k,f in [('0',N['mould']),('300',N['track']),('640',N['cart']),('钻车',N['heel']),('刀盘',N['head']),('矿脉',N['face']),('旧矿',N['wreck']),('裂隙',N['rift']),('绞索台',N['rope']),('旧矿落点',N['old']),('救援架',N['rescue'])]}
def layout():
 im=Image.new('RGB',(W,H),'#d4c7d1');d=ImageDraw.Draw(im)
 for x,y,w,h,c in [(84,148,139,132,'#a27878'),(306,244,83,57,'#716b7b'),(1425,408,39,29,'#696574'),(2240,669,59,114,'#716a76')]:rr(d,x,y,x+w,y+h,c)
 pg(d,[(1348,77),(1443,55),(1968,464),(1985,502),(1920,546),(1819,493),(1376,178)],'#706c8b')
 pg(d,[(2510,1020),(2610,914),(2684,902),(2745,1063),(2643,1097)],'#ba8b7e')
 for e in walk_edges():ln(d,e['points'],'#606876',18 if e['kind']=='walk' else 7);ln(d,e['points'],'#fff0bb',4)
 for n in ('camp','cart','deep',*[e['at'] for e in mine_doors()]):x,y=N[n];ell(d,x,y-5,8,8,'#424d6e')
 im.save(D/'布局.png');(OUT/'walk.json').write_text(json.dumps(jdata(),indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__' and '--design' in sys.argv:layout();sys.exit()
from math import sin,cos,pi
Snow.set_mode('day');Snow.set_pal('lilac')
P0=[Snow.col(.15+i*.045,raw=True) for i in range(17)]
K=[tuple(from_lch(.145+i*.051,.028+.014*sin(i*.19),252+i*3.1)) for i in range(15)]
F=[tuple(from_lch(.22+i*.05,.059+.049*sin(i*.21),18+i*4.3)) for i in range(14)]
Q=[tuple(from_lch(.245+i*.048,.045+.028*sin(i*.3),250+i*3.9)) for i in range(15)]
def tile(k):s=S[k];return (math.ceil(480+(W-480)*s),math.ceil(270+(H-270)*s))
def small():
 for n,a in [('mid',0),('bright',3)]:
  im=Image.new('RGB',(480,270),P0[9+a]);d=ImageDraw.Draw(im)
  for pts,k in [([(0,0),(474,0),(430,39),(351,48),(337,72),(201,49),(137,68),(73,36),(0,54)],4), ([(0,160),(71,123),(173,152),(242,111),(330,119),(401,82),(479,106),(479,270),(0,270)],6)]:pg(d,pts,P0[k+a])
  from snow_stair_art import arch
  xf=305 if a else 206
  pg(d,[(xf-166,225),(xf-144,95),(xf-57,42),(xf+62,17),(xf+127,73),(xf+170,227)],P0[3+a])
  for t in (90,72,57):
   pg(d,arch(xf,218,t,t*1.74),Q[4 if t==90 else 7 if t==72 else 1])
  pg(d,arch(xf+14,218,36,95),Q[7+a])
  ln(d,[(xf-58,142),(xf-27,125),(xf-28,160)],K[3],5);ell(d,xf-28,161,6,9,F[11])
  pg(d,[(0,223),(197,203),(xf+39,218),(479,195),(479,270),(0,270)],P0[2])
  spr=Image.fromarray(Snow.chen_frame(7));im.paste(spr,(172,147),spr);im.save(P/'扩城/thumbs'/f'thumb_{n}.png')
if __name__=='__main__' and '--thumbs' in sys.argv:small();sys.exit()
def cv(a,b,c,d,n=22):
 return [tuple((1-t)**3*a[k]+3*(1-t)**2*t*b[k]+3*(1-t)*t*t*c[k]+t**3*d[k] for k in (0,1)) for t in np.linspace(0,1,n)]
def beam(d,a,b,w,pa=K,level=4):
 x,y=a;u,v=b;l=math.hypot(u-x,v-y) or 1;nx=(v-y)/l*w/2;ny=(x-u)/l*w/2
 if ny>0 or (ny==0 and nx>0):nx,ny=-nx,-ny
 def pts(k):return [(x+k*nx,y+k*ny),(u+k*nx,v+k*ny)]
 pg(d,pts(1)+pts(-1)[::-1],pa[level-1]);pg(d,pts(.79)+pts(-.60)[::-1],pa[level+1]);pg(d,pts(.96)+pts(.62)[::-1],pa[level+3])
def disc(d,x,y,r,pal=K,seed=1):
 for q,k in [(1,2),(.95,7),(.84,4),(.70,3),(.39,6),(.31,8),(.18,3)]:ell(d,x,y,r*q,r*q,pal[k])
 for a in np.linspace(0,2*pi,7)[:-1]+seed:
  u=x+.74*r*cos(a);v=y+.74*r*sin(a);ell(d,u,v,max(1,r*.062),max(1,r*.062),pal[2]);rr(d,u-1,v-1,u,v-1,pal[8])
def bolt(d,x,y,r=2,pa=K):ell(d,x,y,r+1,r+1,pa[2]);ell(d,x,y-1,r,r,pa[6]);rr(d,x-r+1,y-1,x,y-1,pa[10])
def cable(d,a,b,c,e,pa=K,w=2):p=cv(a,b,c,e);ln(d,p,pa[2],w+1);ln(d,[(x-1,y-1) for x,y in p],pa[5],w)
def geo(x,seed=0):return sin(x*.034+seed)*2.1+sin(x*.012-seed)*4+sin(x*.119+seed)*.8
def rim(d,x,y,wd,ht,seed,pal=P0):
 rng=random.Random(seed);pts=[(x-wd*.54,y-ht*.18),(x-wd*.39,y-ht*.62),(x-wd*.16,y-ht),(x+wd*.27,y-ht*.85),(x+wd*.5,y-ht*.32),(x+wd*.47,y-2),(x+wd*.17,y+1),(x-wd*.44,y)]
 pg(d,pts,pal[3]);pg(d,[pts[0],pts[1],pts[2],(x+wd*.11,y-ht*.5),(x-wd*.2,y-ht*.3)],pal[6]);pg(d,[pts[2],pts[3],(x+wd*.24,y-ht*.53),(x+.11*wd,y-.50*ht)],pal[9]);pg(d,[pts[2],(x-wd*.03,y-ht*.9),(x+wd*.12,y-ht*.55),(x+.09*wd,y-.51*ht)],pal[10]);pg(d,[pts[4],pts[5],pts[6],(x+wd*.21,y-ht*.42)],pal[4])
 for j in range(3):
  a=x+rng.uniform(-.32,.25)*wd;b=y-rng.uniform(.14,.56)*ht;ln(d,[(a,b),(a+3,b-1),(a+5,b-4)],pal[5])
import snow_stair_art as T
def bgs():
 ls={k:Image.new('RGBA',tile(k)) for k in S}
 w,h=480,270;y,x=np.mgrid[0:h,0:w];f=13+6*np.cos((x+.45*y-301)/125)-.025*y+T.grain(w,h,77,52,41)
 c=T.pal(T.col(.52,.065,283),T.col(.959,.036,80),21)
 ls['sky']=Image.fromarray(np.array(c,'uint8')[f.round().clip(0,20).astype(int)]).convert('RGBA')
 for i,k in enumerate(('ridge','far','midfar','mid')):
  im=ls[k];d=ImageDraw.Draw(im);w,h=im.size;r=random.Random(340+i)
  c=T.pal(T.col(.68-.077*i,.06,282),T.col(.93-.056*i,.035,324))
  def shard(x,y,u,v,z):
   a=(x+u,y-v);q=[(x-z,y),(a[0]-z*.56,a[1]+v*.24),a,(a[0]+z*.64,a[1]+v*.17),(x+z,y)]
   pg(d,q,c[3]);pg(d,[q[1],a,(x+u*.27,y),(x-z*.9,y)],c[6]);pg(d,[a,q[3],(x+z,y),(x+z*.44,y)],c[8])
   ln(d,[a,q[3],(x+z,y)],c[11],1)
  def ridge(u):return h-(156,112,101,62)[i]+sin(u*.016+i)*32+geo(u,12)*3
  def crown(u):return (50,32,19,6)[i]+sin(u*.022)*16+geo(u)*2
  for _ in range((38,19,11,7)[i]):
   x=r.randrange(w)
   for j in range(4):shard(x+j*10,ridge(x+j*10)+26,r.randrange(-29,39),r.randint(56,159),r.randint(10,44))
  for x in range(0,w,13+i*6):
   if r.random()<.43:shard(x,crown(x)-17,r.randrange(-9,10),-r.randrange(23,73),r.randrange(4,21))
  for fun,y0 in ((ridge,h),(crown,0)):
   q=[(x,fun(x)) for x in range(0,w+7,6)]
   T.paint(im,[(0,y0)]+q+[(w,y0)],c,lambda u,v:3.1+1.2*np.cos((u+.3*v)/19)+np.sin((u-.51*v)/6))
   ln(d,q,c[6],2)
  if i in (1,2):
   by=(208,426)[i-1]
   for x in range(-28,w+130,125):
    q=T.bez((x-65,by),((x-44,by+5),(x-13,by+8),(x-10,by+53)))+[(x-16,h),(x+18,h)]+T.bez((x+10,by+53),((x+11,by+12),(x+29,by+8),(x+65,by)))
    pg(d,q,c[3]);ln(d,q[:24],c[6],3)
   ln(d,[(0,by),(w,by)],c[2],9);ln(d,[(0,by-5),(w,by-5)],c[8],2)
   if i==2:
    for x in range(0,w+130,250):
     ln(d,[(x,by),(x,by-106)],c[2],5)
     ln(d,[(x-14,by-101),(x+14,by-101)],c[4],6)
     q=T.bez((x,by-102),((x+80,by-58),(x+190,by-70),(x+250,by-102)))
     ln(d,q,c[4],2)
     u,v=q[9];ln(d,[(u,v),(u,v+15)],c[2],2)
     pg(d,[(u-11,v+14),(u+12,v+14),(u+8,v+27),(u-8,v+27)],c[3])
   for x in ([18,369,781] if i==1 else []):
    T.headframe(d,x,by,1,c);ln(d,[(x-15,by-107),(x-15,by-60)],c[1],2)
    for j in range(3):
     u=x+68+j*32;pg(d,[(u,by-7),(u-3,by-21),(u+26,by-21),(u+21,by-7)],c[2])
     ln(d,[(u,by-21),(u+20,by-21)],c[7],2)
     for xx in [u+3,u+19]:ell(d,xx,by-6,3,3,c[1])
  if i>=2:
   for x,z in ([(86,55),(502,66),(901,100),(1321,54)] if i==2 else [(2,48),(598,39),(1281,42),(1850,78)]):
    a=[(x-z*2,0),(x-z*.91,70),(x-z*.72,119),(x-z*.67,181),(x-z*.43,h*.53),(x-z,h*.82),(x-z*2,h),(x+z*2,h),(x+z,h*.68),(x+z*.44,h*.49),(x+z*.53,185),(x+z*.88,95),(x+z*1.7,0)]
    T.paint(im,a,c,lambda u,v:3.4+1.4*np.sin(u*.11+np.sin(v*.019))+1.4*np.cos(u*.052+v*.009)+2.2*np.cos(v*.018))
    ln(d,a[8:],c[9],3)
  for x in range(250,w+240,380):T.glow(im,x,155,168,218,T.ice[12],.65-i*.094,.42)
  if i<=1:
   a=np.array(im);a[:,:,:3]=np.rint(a[:,:,:3]*.57+np.array(T.ice[10])*.43);ls[k]=im=Image.fromarray(a)
  T.glow(im,w-158,h-72,240,234,T.fire[10],.34)
 return ls
def ramppts(e):
 p=e['points'];out=[]
 for a,b in zip(p,p[1:]):
  if b[0]==a[0]:continue
  rev=b[0]<a[0]
  if rev:a,b=b,a
  for x in range(a[0],b[0],5):
   t=(x-a[0])/(b[0]-a[0]);out.append((x,a[1]+(b[1]-a[1])*t))
  out.append(tuple(b))
 return sorted(set(out))
def terrain(d,e,dep,seed):
 pp=ramppts(e)
 if len(pp)<2:return
 rng=random.Random(seed);x,y=zip(*pp);first,last=x[0],x[-1]
 # Irregular break underneath rock, gentle contact on walk surface.
 bottom=[(a,b+dep*(.88+.13*sin(a*.024+seed))+.7*geo(a)) for a,b in pp]
 pg(d,pp+bottom[::-1],P0[3])
 for j,(off,th,idx) in enumerate([(1,6,9),(8,5,7),(13,11,5),(27,8,4)]):
  q=[(a,b+off+.4*geo(a,seed+j)) for a,b in pp];w=[(a,b+th+1.7*sin(a*.037+j)) for a,b in q];pg(d,q+w[::-1],P0[idx])
 for j in range(max(1,(last-first)//11)):
  xx=rng.randint(first,last);v=float(np.interp(xx,x,y));ln0=rng.uniform(5,min(22,dep*.75));off=rng.uniform(7,min(dep*.67,38));dx=rng.choice([-1,1])
  ln(d,[(xx,v+off),(xx+3*dx,v+off+5),(xx+dx,v+off+9),(xx+5*dx,v+off+ln0)],P0[3],1)
  if j%4==0:ln(d,[(xx+dx,v+off),(xx+4*dx,v+off+4)],P0[8],1)
def plank(d,ps):
 for a,b in zip(ps,ps[1:]):
  beam(d,a,b,7);m=(b[0]-a[0],b[1]-a[1]);l=math.hypot(*m)
  for i in range(15,int(l),29):
   t=i/l;u=a[0]+m[0]*t;v=a[1]+m[1]*t;ln(d,[(u-1,v-3),(u+3,v-3)],K[8])
def casing(d,x,a,b):
 # A closed shaft, with its guides recessed in the iron casing.
 a,b=sorted([a,b])
 for dx,w,lv in [(0,25,1),(2,17,3),(-6,6,5),(7,3,4)]:
  ln(d,[(x+dx,a),(x+dx,b)],K[lv],w)
 for z in range(a+12,b,61):
  ln(d,[(x-14,z),(x,z+2),(x+15,z+1)],K[2],6)
  ln(d,[(x-12,z-2),(x-5,z-1),(x+9,z)],K[6],2)
def portals(im):
 import snow_stair_art as T
 d=ImageDraw.Draw(im)
 for i,(a,b) in enumerate(routes):
  for key in (a,b):
   x,y=N[key];s=-1 if N[a][1]<N[b][1] and key==b or N[a][1]>N[b][1] and key==a else 1
   h=52+(i%3)*5;w=16+i%3
   pl=T.arch(x,y,w+6,h+5)
   T.paint(im,pl,K,lambda u,v:4.8+1.6*np.cos(u*.41)+np.sin(v*.3))
   ln(d,pl[12:37],K[8],2)
   pg(d,T.arch(x,y,w,h),K[1]);pg(d,T.arch(x+1,y,w-4,h-5),K[3])
   ln(d,[(x-9,y-4),(x-9,y-h+16),(x-6,y-h+11)],K[6],2)
   for u in (-6,0,5):ln(d,[(x+u,y-24),(x+u,y-3)],K[2])
   ln(d,[(x-w-5,y),(x+w+6,y)],K[7],2)
   ell(d,x,y-h+18,9,9,K[2]);ell(d,x,y-h+18,7,7,Q[4])
   ln(d,[(x-4,y-h+18-s),(x,y-h+18+s*3),(x+4,y-h+18-s)],T.fire[9],2)
   for u in (-1,1):bolt(d,x+u*(w+3),y-7,2,K)
   T.glow(im,x,y-h+18,25,24,T.fire[9],.16)
 for j,key in enumerate(['face','rift']):
  x,y=N[key];h=122-j*11;w=54-j*7
  a=T.arch(x,y+3,w+12,h+9,70)
  T.paint(im,a,P0,lambda u,v:4.6+1.25*np.sin(u*.15+v*.07)+1.1*np.cos(v*.16-u*.035))
  ln(d,a[6:29],P0[8],3)
  for k in (8,16,27,42):
   u,v=a[k];ln(d,[(u,v),(x+(u-x)*.73,v+13)],P0[3],4)
  for i in range(4):
   c=[K[2],K[5],K[1],Q[4] if not j else F[3]][i]
   r=w-6*i;z=h-i*10
   q=T.arch(x,y+1,r,z,r*1.1)
   pg(d,q,c);ln(d,q[1:20],K[6 if i==1 else 3],2)
  horizon=T.arch(x+6,y,26,71)
  T.paint(im,horizon,Q if not j else F,lambda u,v:9.3-abs(u-x)*.052-(y-v)*.067)
  for k in (0,1,2):
   yy=y-22+k*8
   pg(d,[(x-26,yy),(x-19,yy-9),(x-12,yy-6),(x-7,yy-11),(x+9,yy-6),(x+25,yy-18),(x+33,yy+1),(x+32,y),(x-26,y)],Q[7-k] if not j else F[6-k])
  for side in (-1,1):
   u=x+side*(w-3)
   ln(d,[(u,y),(u,y-h+60),(u-side*16,y-h+30)],K[3],8)
   ln(d,[(u+1,y-2),(u+1,y-h+60)],K[7],2)
   bolt(d,u,y-23,3,K)
   for k in (0,1,2):
    rim(d,u+side*(k+1)*7,y-4*k,17+k*5,12+k*6,x+k,P0)
  ln(d,[(x-w,y-63),(x-27,y-79),(x-27,y-55)],K[2],4)
  T.lamp(d,x-27,y-47,1.4);T.glow(im,x-27,y-47,44,51,T.fire[9],.47)
  ln(d,[(x-32,y-2),(x+8,y-1),(x+38,y-2)],Q[8],2)
  ln(d,[(x-42,y+2),(x+36,y+2)],K[2],4)

def squarepanel(d,x,y,w,h,rng,pa=K):
 q=[(x+1,y+4),(x+6,y),(x+w-3,y+1),(x+w,y+6),(x+w-2,y+h),(x+2,y+h-1)]
 pg(d,q,pa[3]);pg(d,[(x+5,y+5),(x+w-5,y+4),(x+w-5,y+h-6),(x+3,y+h-4)],pa[5]);ln(d,q[:3],pa[8],2)
 for j in range(3):
  u=x+rng.uniform(5,w-7);v=y+rng.uniform(7,h-6);ln(d,[(u,v),(u+3,v-2),(u+7,v-3)],pa[6])
 for u,v in [q[1],(x+w-7,y+h-6)]:bolt(d,u,v,1,pa)
def wheel(d,x,y,r):
 # old cutting head: asymmetric replaceable teeth, ports, radial ribs, grease-sealed hubs
 rng=random.Random(512)
 for j in range(17):
  ang=j*2*pi/17+.03;tip=r*(1.06+.06*sin(j*1.43))
  def at(q,t):return (x+q*cos(ang+t),y+q*sin(ang+t))
  pg(d,[at(r*.78,-.17),at(tip,-.12),at(tip,.005),at(r*.88,.12)],K[3]);pg(d,[at(r*.88,-.14),at(tip,-.12),at(tip,.005),at(r*.98,.02)],Q[9])
 disc(d,x,y,r*.89,K,11)
 for j in range(10):
  aa=j*.2*pi+.02;u=x+r*.68*cos(aa);v=y+r*.68*sin(aa);w=(r*.49*cos(aa+.22),r*.49*sin(aa+.22))
  pg(d,[(u,v),(x+w[0],y+w[1]),(x+r*.38*cos(aa+.19),y+r*.38*sin(aa+.19)),(x+r*.58*cos(aa-.065),y+r*.58*sin(aa-.065))],K[6])
  bolt(d,u,v,2);q=(x+r*.56*cos(aa+.24),y+r*.56*sin(aa+.24));ell(d,*q,4,4,K[1])
 for a,k in [(1,3),(.8,5),(.65,6),(.32,8)]:ell(d,x,y,r*.30*a,r*.30*a,K[k])
def machine(d):
 rng=random.Random(671);x0,y0=1393,105;x1,y1=1920,453;lng=math.hypot(x1-x0,y1-y0);ex,ey=(x1-x0)/lng,(y1-y0)/lng
 def uv(u,v):return (x0+ex*u-ey*v,y0+ey*u+ex*v)
 def plate(p,c):pg(d,[uv(a,b) for a,b in p],c)
 def bar(a,b,w,pa=K,lev=4):beam(d,uv(*a),uv(*b),w,pa,lev)
 # fixed back gantry with guy ropes and wheels resting in a cast-iron saddle
 for x,y,w,h in [(1409,213,65,112),(1661,510,81,153),(1881,550,82,92)]:
  pg(d,[(x-w/2,y),(x-w*.28,y-h),(x-w*.09,y-h-3),(x+w*.37,y-4),(x+w*.46,y)],K[3]);beam(d,(x-w*.24,y-h),(x+w*.24,y),9)
 for x,y in [(1404,68),(1454,88)]:disc(d,x,y,27,K,2);beam(d,(x-2,y+1),(x-3,y+37),10)
 for x,y in [(1405,68),(1455,88)]:
  cable(d,(x-5,y),(x-29,y-40),(x-58,-10),(x-75,-7),K,3)
 # diagonally mounted multi-stage drill carriage, seen broadside
 plate([(-42,-3),(-29,-39),(25,-54),(126,-51),(164,-34),(441,-26),(584,-39),(614,-22),(634,9),(607,29),(215,37),(134,57),(28,72),(-26,51)],K[3])
 plate([(-30,-8),(-24,-31),(28,-45),(125,-43),(154,-27),(48,-15)],Q[8])
 plate([(-26,-2),(52,-16),(148,-24),(159,12),(131,42),(36,64),(-19,42)],K[6])
 plate([(-14,8),(47,-6),(108,-15),(123,-10),(126,12),(91,33),(35,40),(11,36)],K[4])
 for j in range(5):
  a=17+j*18;plate([(a,8),(a+9,7),(a+15,25),(a+4,29)],K[2]);bar((a,8),(a+4,26),2,K,6)
 bar((146,-28),(566,-27),9,Q,5);bar((137,32),(576,21),11,K,4)
 for u in range(155,565,45):
  bar((u,-22),(u+27,20),5,K,5);bar((u+27,20),(u+43,-23),5,K,4);bolt(d,*uv(u+27,20),2)
 for v,ww in [(-16,5),(-10,4),(3,7),(10,3)]:bar((174,v),(582,v-4),ww,K,5)
 for u in (165,279,407,555):
  plate([(u-3,-31),(u+6,-32),(u+12,26),(u+4,27)],K[7]);bolt(d,*uv(u+5,-25),2)
 for j in range(3):
  a=uv(104+j*4,30);b=uv(179+j*4,116+j*4);c=uv(240,43+j*5);e=uv(285+j*8,26);cable(d,a,b,c,e,K,3)
 for u in [18,63,101,132]:bolt(d,*uv(u,49-u*.08),3)
 for u in [j*18 for j in range(4)]:bar((u,-36),(u+11,-37),3,Q,7)
 # service cab, glass opening with driver seat and folded step
 pg(d,[(1487,167),(1500,137),(1522,141),(1541,166),(1533,184),(1502,188)],K[3]);pg(d,[(1495,164),(1504,145),(1519,147),(1531,164),(1526,176),(1500,179)],Q[9]);pg(d,[(1500,169),(1513,157),(1527,157),(1531,164),(1526,176),(1500,179)],Q[6])
 wheel(d,1923,457,79)
def lamp(d,x,y):
 ln(d,[(x,y),(x,y+6)],K[4],2);pg(d,[(x-6,y+10),(x-2,y+5),(x+2,y+5),(x+6,y+10)],K[4]);rr(d,x-3,y+10,x+3,y+14,F[8]);rr(d,x-1,y+11,x+1,y+13,F[12])
def house(d):
 rng=random.Random(533)
 # Induction furnace, a fork that can tip the ladle, and finished ingots stacked toward the return lift.
 x,y=147,277
 for c,w,h in [(K[3],109,119),(K[6],93,106)]:
  pg(d,[(x-w*.5,y),(x-w*.47,y-h*.74),(x-w*.34,y-h),(x+w*.19,y-h-3),(x+w*.42,y-h*.77),(x+w*.49,y)],c)
 for j in range(3):
  u=x-32+j*18;beam(d,(u,y-106),(u-2,y-51),6,Q,5)
 pg(d,[(x-39,y-46),(x-30,y-68),(x-5,y-69),(x+5,y-54),(x+5,y-23),(x-35,y-20)],F[4]);pg(d,[(x-30,y-44),(x-21,y-58),(x-6,y-57),(x+1,y-47),(x-1,y-29),(x-27,y-26)],F[9]);pg(d,[(x-23,y-35),(x-15,y-47),(x-8,y-45),(x-4,y-31)],F[12])
 pg(d,[(144,233),(167,227),(197,237),(191,253),(160,254)],K[5]);pg(d,[(144,233),(167,227),(197,237),(169,240)],F[9])
 cable(d,(173,233),(173,199),(168,169),(181,153),K,3);beam(d,(181,150),(216,147),8);beam(d,(214,144),(216,275),8)
 for j in range(5):
  xx=159+j*12;y0=278-(1 if j%2 else 3);pg(d,[(xx-3,y0),(xx,y0-8),(xx+8,y0-9),(xx+11,y0-2)],K[5]);ln(d,[(xx,y0-8),(xx+8,y0-9)],Q[10])
 for xx in (88,177):bolt(d,xx,265,2)
 # left door to shaft, shift lockers with boots and a rail scanner
 for x0,base,w,h in [(38,280,57,67),(302,301,83,57),(1418,435,39,29),(813,383,49,63)]:
  pg(d,[(x0-4,base),(x0,base-h+8),(x0+10,base-h),(x0+w-6,base-h),(x0+w,base-h+7),(x0+w-1,base)],K[3])
  pg(d,[(x0+4,base),(x0+6,base-h+12),(x0+14,base-h+6),(x0+w-8,base-h+5),(x0+w-6,base)],K[6])
  if x0 in (38,813):
   pg(d,[(x0+12,base),(x0+12,base-h+19),(x0+19,base-h+12),(x0+w-15,base-h+12),(x0+w-12,base)],K[2]);rr(d,x0+16,base-h+22,x0+20,base-2,K[7]);lamp(d,x0+w-6,base-h-6)
  elif x0==302:
   for j in range(5):
    u=x0+8+j*12;squarepanel(d,u,base-43,12,40,rng);ln(d,[(u+3,base-27),(u+8,base-27)],K[2]);rr(d,u+3,base-20,u+4,base-16,K[8])
  else:
   for j in range(3):lamp(d,x0+8+j*10,base-26)
 for xx in (351,370):beam(d,(xx,300),(xx,278),4);rr(d,xx-4,275,xx+4,281,K[5])
def cart(d,x,y,s=1,lean=0):
 def pts(p):return [(x+(u+v*lean)*s,y+v*s) for u,v in p]
 for xx in (-18,18):disc(d,x+xx*s,y-5*s,6*s,K)
 pg(d,pts([(-33,-37),(29,-39),(33,-33),(24,-12),(-22,-10)]),K[3]);pg(d,pts([(-30,-34),(26,-35),(20,-16),(-19,-15)]),K[6])
 for xx in (-22,0,20):ln(d,pts([(xx,-34),(xx*.8,-17)]),K[3],max(1,round(s*2)))
 for j in range(5):rim(d,x+(-20+10*j)*s,y-(36+sin(j*2)*4)*s,(14+j%3*2)*s,(10+j%2*4)*s,34+j,Q)
 ln(d,pts([(-33,-37),(-7,-36),(29,-39)]),Q[9],max(1,round(s*2)))
def cage(d,x,y):
 for u in (x-23,x+24):beam(d,(u,557),(u,y),3)
 beam(d,(x-31,y),(x+30,y),9);beam(d,(x-28,y-86),(x+27,y-86),7)
 for dx in [-25,-17,13,24]:beam(d,(x+dx,y-84),(x+dx,y-2),4)
 pg(d,[(x-28,y-18),(x+27,y-18),(x+26,y-3),(x-22,y-3)],K[5]);ln(d,[(x-21,y-16),(x+21,y-16)],K[8])
def ore(d,x,y,s,seed,hot=False):
 rng=random.Random(seed);pa=F if hot else Q
 for j in range(3):
  n=10+j;pts=[(x+(i*11+j*8)*s,y+(-i*6+sin(i*1.6+j)*9+j*11)*s) for i in range(n)];ww=8-j*2
  pg(d,pts+[(u+1,v+ww*s*(.5+.35*sin(i+j))) for i,(u,v) in enumerate(pts)][::-1],pa[8-j])
  ln(d,pts[:4+j],pa[12-j],max(1,round(s*1.5)))
  for i in [2,5]:
   u,v=pts[i];ln(d,[(u,v),(u+s*4,v-s*10),(u+s*12,v-s*16)],pa[9],2)
def devices(d):
 cart(d,714,371,.80);cart(d,955,391,1);cart(d,1731,1035,.81,-.45)
 house(d);cage(d,2263,784)
 for x,y in [(99,277),(1150,394),(1560,1036),(1790,1030),(2320,987)]:
  # spent picks; uneven timbers with a single lamp bent downward
  if y>900:
   beam(d,(x-16,y),(x-4,y-89),10,K);beam(d,(x-16,y-88),(x+68,y-83),11,K);beam(d,(x+66,y),(x+48,y-81),7,K);lamp(d,x+38,y-82)
 # Track stop lever, pawl and iridescent switch lamp in the rail cabinet
 x,y=N['strike'];squarepanel(d,x+4,y-38,21,38,random.Random(42));ln(d,[(x+14,y-15),(x+6,y-30)],F[5],3);ell(d,x+6,y-30,3,3,F[7])
def bridges(d):
 for x in range(1090,1408,62):
  beam(d,(x,303),(x+55,326),4);beam(d,(x+55,326),(x+64,303),4)
 for x in range(1680,2020,80):beam(d,(x,953),(x+40,974),5);beam(d,(x+40,974),(x+80,953),5)
 for (x,y) in [(200,431),(500,431),(1650,334),(2280,797),(2100,796)]:
  beam(d,(x-18,y+1),(x+25,y+1),9);beam(d,(x+2,y+21),(x+25,y+2),5)
def bed(d):
 # Layered ice seams in the septum between active workings and the older tunnels beneath.
 rng=random.Random(8657)
 for x0,x1,y0 in [(0,173,278),(520,1020,632),(1040,1540,735),(1550,2130,805),(2359,2760,640)]:
  pp=[(x,y0+geo(x,5)*2+sin(x*.008)*20) for x in range(x0,x1+6,6)];bb=[(x,y+21+sin(x*.018)*13+13*max(0,sin(x*.047))) for x,y in pp]
  pg(d,pp+bb[::-1],P0[4]);pg(d,pp+[(x,y+6+geo(x,2)*.6) for x,y in pp[::-1]],P0[8])
  for i in range(int((x1-x0)/43)):
   x=rng.randrange(x0,x1);y=y0+geo(x,5)*2+sin(x*.008)*20;rim(d,x,y+2,rng.randrange(17,34),rng.randrange(8,25),x,P0)
 # Lower route doesn't extend left / right beyond its mining benches. Rock abutment caps seal the seam ends.
 for x,y,w,h in [(34,283,72,36),(2249,568,70,30),(1066,1059,91,34),(2693,1082,150,77)]:rim(d,x,y,w,h,x)
 # Inclined abandoned shaft appears to collapse behind the one-way surface arrival.
 for dx in (0,130):beam(d,(1005+dx,1002),(1143+dx,1057),7)
 for j in range(6):
  x=1028+j*35;y=1014+j*8
  beam(d,(x,y),(x+20,y+13),4)
def ambient_front(im):
 d=ImageDraw.Draw(im)
 for x,y,w,h in [(5,380,124,40),(920,544,97,26),(1955,686,83,28),(2975,810,113,39),(2320,1420,151,41),(3450,1430,130,56)]:
  rim(d,x,y,w,h,x,[Snow.col(.10+i*.021,raw=True) for i in range(17)])
def crew_hatch(d):
 # Raised split gate fits under the original locker lintel; sole is on the existing graded sill.
 pg(d,[(297,294),(297,254),(304,245),(323,245),(329,252),(330,297)],K[3])
 pg(d,[(300,294),(300,255),(305,249),(323,249),(326,254),(326,296)],K[7])
 pg(d,[(303,294),(303,256),(308,252),(322,252),(323,295)],K[2])
 pg(d,[(304,291),(304,258),(308,253),(312,253),(312,289)],Q[6])
 for y in (256,260,264):ln(d,[(306,y),(322,y)],K[5])
 rr(d,321,271,328,282,K[4]);rr(d,323,273,327,276,Q[9]);rr(d,323,279,326,279,K[2])
 pg(d,[(307,292),(317,290),(324,292),(322,295),(307,295)],K[6]);ln(d,[(306,294),(314,293),(319,293)],Q[9])
 rr(d,308,245,319,247,Q[10]);ln(d,[(300,250),(304,245),(312,245)],K[9])
def old_lift(im):
 d=ImageDraw.Draw(im)
 casing(d,2100,796,1028)
 for s in [-1,1]:
  x=2100+s*17
  beam(d,(x,807),(x,1026),5,K,4)
  for y in (839,882,925,969):bolt(d,x,y)
 for x in [2100,2280]:
  u=1 if x==2100 else -1
  beam(d,(x+u*12,851),(x+u*73,797),7)
  beam(d,(x+u*12,852),(x+u*12,799),8)
  for a,b in [(x+u*13,845),(x+u*67,800)]:bolt(d,a,b)
 beam(d,(2102,806),(2280,806),5)
 for x in range(2117,2279,21):
  beam(d,(x,796),(x,807),5);bolt(d,x,799,1)
 q=[(2053,803),(2115,809),(2134,801),(2131,833),(2116,858),(2094,832),(2085,819)]
 pg(d,q,P0[4]);pg(d,[q[2],q[3],q[4],(2121,833)],P0[6]);ln(d,q[2:5],P0[8],2)
 beam(d,(2081,927),(2081,953),8);beam(d,(2066,953),(2097,953),8)
 disc(d,2099,935,13);bolt(d,2099,935)
 beam(d,(2080,920),(2117,920),8)
 for k in [796,1028]:
  beam(d,(2071,k-7),(2071,k-44),5);lamp(d,2070,k-48)
  T.glow(im,2070,k-43,25,32,T.fire[10],.55)
def build():
 ls=bgs();d=ImageDraw.Draw(ls['main']);bed(d);machine(d);devices(d);bridges(d)
 for j,e in enumerate(L):
  k=e['kind'];ps=e['points']
  if k=='walk':terrain(d,e,48 if N[e['a']][1]<900 else 95,741+j)
  elif k=='ladder':
   if e['a']!='rescue':casing(d,ps[0][0],ps[0][1],ps[-1][1])
  elif k=='stairs':plank(d,ps)
  else:plank(d,ps)
 r1_art(ls);r2_art(ls);old_lift(ls['main']);portals(ls['main']);r3_art(ls);crew_hatch(ImageDraw.Draw(ls['main']))
 return ls
def underfoot(d):
 # Natural rock carries both horizons into the bulk of the wall; cavities left for actual underpasses.
 for pts in [[(0,278),(71,279),(72,325),(146,329),(193,355),(194,422),(132,459),(64,489),(0,502)],
             [(554,362),(673,382),(1080,435),(1350,480),(1640,543),(1825,594),(2115,611),(2212,609),(2221,653),(2157,668),(2023,637),(1775,627),(1541,607),(1240,511),(881,478),(690,449),(537,399)],
             [(2273,566),(2370,552),(2443,529),(2760,474),(2760,674),(2630,661),(2485,623),(2398,626),(2291,612)],
             [(0,1101),(1040,1056),(1100,1062),(1550,1042),(1950,1035),(2120,1028),(2225,980),(2360,992),(2490,1061),(2570,1086),(2670,1082),(2760,1066),(2760,1220),(0,1220)]]:
  pg(d,pts,P0[3])
 rng=random.Random(7012)
 for x0,y0 in [(33,409),(706,436),(986,473),(1491,571),(1850,603),(2390,596),(1530,1129),(2580,1158)]:
  for j in range(14):
   u=x0+rng.randrange(-66,70);v=y0+rng.randrange(-14,17);pg(d,[(u,v),(u+13,v-4),(u+28,v-5),(u+18,v-2),(u+4,v+1)],P0[4])
def rails(d):
 # Rail chairs, splices and ballast. The two wheels on a rigid wagon sit on a level loading table.
 for x0,y0,x1 in [(669,373,754),(912,392,996),(1630,1037,1788)]:
  pg(d,[(x0-15,y0+5),(x0+3,y0),(x1-4,y0),(x1+16,y0+9),(x1+14,y0+13),(x0-10,y0+15)],P0[5]);beam(d,(x0,y0),(x1,y0),4,K,5)
  for xx in range(x0+5,x1,17):rr(d,xx,y0+2,xx+4,y0+6,K[3])
 for x0,y0 in [(701,367),(944,389),(1720,1032)]:
  # Frame spans bogie pins and underside of tub (not just two isolated wheels).
  beam(d,(x0-13,y0-5),(x0+32,y0-6),5);bolt(d,x0-5,y0-6,1)
 pg(d,[(927,352),(925,345),(940,339),(950,342),(949,353)],K[5]);pg(d,[(927,345),(940,339),(950,342),(936,346)],Q[9])
 pg(d,[(949,353),(956,344),(967,343),(970,351)],K[4]);ln(d,[(928,357),(946,357),(954,354)],Q[8])
 for j in range(6):x=999+j*8;beam(d,(x,394),(x+5,392),2,K,4)
def r1_art(ls):
 base=Image.new('RGBA',(W,H));d=ImageDraw.Draw(base);underfoot(d)
 # rock splinters naturally cut by cracks, first fill the stone and THEN paint contained ore inclusions
 for x0,y0,width,height,cold,seed in [(2018,569,414,157,True,540),(2470,1086,290,197,False,891)]:
  local=Image.new('RGBA',(width,height));dd=ImageDraw.Draw(local);r=random.Random(seed);pal=P0
  if cold:pts=[(0,height),(3,height*.68),(38,height*.40),(72,height*.46),(113,28),(132,24),(145,34),(176,8),(193,6),(218,20),(244,6),(274,31),(296,22),(329,49),(348,46),(width,85),(width,height)]
  else:pts=[(0,height),(8,117),(42,86),(77,91),(101,64),(118,25),(139,11),(164,14),(173,35),(192,44),(211,21),(229,4),(247,12),(267,47),(width,60),(width,height)]
  pg(dd,pts,P0[5]);aa=local.getchannel('A')
  for j in range(31):
   u=r.randrange(width);y=r.randrange(height);ww=r.randint(22,80);hh=r.randint(9,34)
   pg(dd,[(u,y),(u+ww*.37,y-hh),(u+ww*.61,y-hh-3),(u+ww,y-hh*.66),(u+ww*.77,y-4),(u+ww*.35,y+hh*.2)],P0[r.randint(3,7)])
  for j in range(10):
   u=r.randrange(width);y=r.randrange(20,height);q=[(u,y),(u+6,y-11),(u+16,y-16),(u+19,y-24),(u+36,y-32)]
   ln(dd,q,P0[3],2)
  if cold:
   for j in range(5):
    u=r.randrange(0,width-70);v=r.randrange(55,height);pts=[(u,v),(u+13,v-16),(u+23,v-18),(u+29,v-31),(u+55,v-46),(u+74,v-46),(u+84,v-57)]
    pg(dd,pts+[(a+1,b+2+(i%3)) for i,(a,b) in enumerate(pts)][::-1],Q[9]);ln(dd,pts[1:5],Q[13]);ln(dd,[pts[4],(u+62,v-59),(u+66,v-74)],Q[11],2)
  else:
   # opening has two walls, a folded lip and nested hot chambers inside.
   q=[(66,192),(83,162),(130,125),(141,86),(166,72),(172,36),(185,21),(185,62),(169,93),(168,120),(152,142),(126,150),(99,186)]
   pg(dd,q,F[3]);pg(dd,[(80,190),(105,156),(137,126),(146,91),(161,81),(150,117),(150,136),(120,157),(105,189)],F[6]);ln(dd,q[:7],F[8],4);ln(dd,q[1:4],F[10],2)
   ln(dd,[(132,124),(107,114),(92,119),(66,120)],F[7],2)
  local.putalpha(aa);ls['main'].alpha_composite(local,(x0,y0-height))
 # attach main shelves and loads to constructed material below without changing walk heights
 base.alpha_composite(ls['main']);ls['main']=base;d=ImageDraw.Draw(base);rails(d)
 for x,y in [(1810,1035),(1853,1036),(2130,1024),(1760,1036)]:rim(d,x,y,72 if x%3 else 52,33+(x%15),x)
 for x,y in [(1647,500),(1643,407),(1634,360)]:
  pg(d,[(x-15,y-11),(x+8,y-13),(x+19,y-5),(x+26,y),(x-16,y)],K[5]);bolt(d,x+4,y-8,3)
 beam(d,(1626,497),(1644,357),6);cable(d,(1647,351),(1664,369),(1654,421),(1678,482),Q,3)
 # restore route surface in front of enclosed ore placements, e.g. at the deepest end.
 for i,e in enumerate(L):
  if e['kind']=='walk' and e['a'] in ('head','face','old','slab'):terrain(d,e,56,741+i)

def miner(d,x,y,pose=0,s=.82):
 # Workers visible in profile, each posed around a real implement. Heavy coats share the ice-steel palette.
 mirror=-1 if pose==2 else 1
 def trace(ps):return [(x+a*mirror*s,y+b*s) for a,b in ps]
 def panel(ps,c):pg(d,trace(ps),c)
 def stroke(ps,c,w=1):ln(d,trace(ps),c,max(1,round(w*s)))
 lean={0:0,1:5,2:2}[pose]
 panel([(-6,-20),(0,-22),(5,-15),(4,-4),(8,-2),(8,0),(2,0),(-2,-12),(-4,-6),(-4,0),(-11,0),(-8,-4)],K[2])
 panel([(-8,-31),(-1,-35),(6,-30),(7,-20),(4,-15),(-8,-14),(-10,-20)],K[4])
 panel([(-7,-29),(0,-33),(4,-29),(3,-25),(-5,-23),(-7,-17),(-10,-19)],K[6])
 panel([(-2+lean,-44),(5+lean,-43),(7+lean,-40),(6+lean,-35),(1+lean,-32),(-3+lean,-37)],F[5])
 panel([(-6+lean,-43),(-4+lean,-47),(2+lean,-49),(7+lean,-47),(9+lean,-43),(11+lean,-42),(-6+lean,-40)],K[5])
 stroke([(-3+lean,-46),(2+lean,-47),(6+lean,-46)],Q[10],2);panel([(7+lean,-44),(10+lean,-44),(10+lean,-42),(8+lean,-42)],F[11])
 if pose==1:
  stroke([(2,-28),(8,-24),(19,-28)],K[3],5);stroke([(13,-16),(26,-39)],K[7],2);stroke([(19,-39),(28,-40),(33,-36)],K[3],3)
 elif pose==2:
  stroke([(3,-29),(11,-21),(15,-22)],K[3],4);stroke([(15,-22),(13,-16)],K[7]);panel([(9,-16),(17,-16),(17,-8),(11,-8)],F[6]);stroke([(12,-13),(15,-13)],F[10],2)
 else:
  stroke([(3,-28),(9,-24),(13,-27)],K[3],5);stroke([(10,-28),(16,-30)],Q[8],2)
def r2_art(ls):
 d=ImageDraw.Draw(ls['main']);rng=random.Random(990)
 # Hearth retaining arch: different wedge lengths on the hot face, ingot molds and a tapping hook.
 for a,b in [((108,231),(111,218)),((111,217),(117,211)),((119,208),(128,205)),((130,205),(141,205)),((143,205),(152,212)),((152,214),(155,222))]:
  beam(d,a,b,6,F,4)
 for j in range(3):
  ln(d,[(116+j*3,244-j),(127+j*2,239-j),(135+j*3,240-j)],F[6+j],2)
 ln(d,[(139,235),(146,230),(159,229),(173,234)],F[9],2)
 for xx in (98,175):
  ln(d,[(xx,193),(xx+2,204),(xx-2,217),(xx-1,231)],K[4],2);bolt(d,xx,189,2)
 for j in range(3):beam(d,(112+j*21,175),(120+j*21,175),3,Q,5)
 miner(d,258,280,2,.67)
 # Loose coat, service tag and a gap in the lamp rack.
 pg(d,[(307,271),(312,266),(319,267),(324,276),(320,278),(319,291),(309,291),(310,282),(306,283)],P0[3]);ln(d,[(313,268),(313,281),(311,288)],P0[6])
 for j in (0,2,3):lamp(d,330+j*9,251)
 rr(d,342,266,348,269,K[3]);rr(d,344,266,346,267,P0[10]);miner(d,407,310,0,.65)
 # Sealed service door with a small inspection window.
 pg(d,[(824,380),(824,345),(832,335),(851,335),(851,381)],K[3])
 for x in (835,847):rr(d,x,337,x+1,382,K[7])
 ell(d,841,352,6,7,K[6]);ell(d,841,352,4,5,Q[4]);ln(d,[(835,372),(847,372)],K[5],3)
 ln(d,[(825,382),(837,380),(850,380)],Q[8],2)
 for k in [1,2,4,5]:u=863+k*6;ln(d,[(u,383),(u+4,382)],Q[8],1)
 miner(d,1024,396,1,.64)
 # Rim teeth and hub show scars only on the leading faces exposed to the ore wall.
 for j in range(30):
  a=rng.uniform(-.5,4.7);r=rng.uniform(54,70);x=1923+r*cos(a);y=457+r*sin(a)
  ln(d,[(x,y),(x+3,y-1),(x+6,y-4)],K[5+j%3])
 for a in (0,.75,1.84,3.0,3.92):
  x=1923+76*cos(a);y=457+76*sin(a);pg(d,[(x-4,y),(x+1,y-3),(x+6,y-2),(x+2,y+1)],Q[10])
 pg(d,[(1906,448),(1917,440),(1940,447),(1947,459),(1939,471),(1921,470),(1910,463)],K[6]);disc(d,1928,455,11,Q);bolt(d,1916,463,2)
 # A draping ground strap carries the drill current, not a second rigid polygon.
 cable(d,(1770,371),(1773,395),(1831,413),(1875,416),K,4);beam(d,(1859,412),(1878,416),5)
 miner(d,1864,550,1,.71)
 # Sample cuts expose successive crystallization faces. The old survey cuttings are in open trays below.
 for x,y,sz in [(2078,532,1),(2142,481,.8),(2209,479,1.3),(2316,526,.65),(2353,531,.8)]:
  for q in range(5):
   xx=x+q*4;yy=y+sin(q*2.4)*4;hh=(7+q%3*7)*sz
   pg(d,[(xx,yy),(xx+1,yy-hh*.39),(xx+hh*.38,yy-hh),(xx+hh*.54,yy-hh*.91),(xx+4,yy-2)],Q[8])
   ln(d,[(xx+2,yy-2),(xx+hh*.38,yy-hh)],Q[11+q%2],1)
 for x,y in [(2053,556),(2235,557),(2370,552)]:
  pg(d,[(x-12,y),(x-8,y-4),(x+13,y-4),(x+16,y),(x+10,y+3),(x-10,y+3)],K[4]);ln(d,[(x-6,y-3),(x+10,y-3)],K[7],2)
 miner(d,2155,568,1,.72)
 # timber scars, shear band and collapsed cart bed differentiated from freshly cut aggregate.
 for x,y,w in [(1728,1036,44),(1790,1033,55),(1839,1036,56),(1850,1035,32)]:
  q=[(x-w*.4,y-5),(x-w*.28,y-16),(x+w*.2,y-21),(x+w*.49,y-17),(x+w*.34,y-8),(x+w*.08,y-3)]
  pg(d,q,P0[6]);ln(d,q[1:4],P0[8],2)
 beam(d,(1731,1025),(1801,1005),5);bolt(d,1735,1024,2)
 for x,y in [(1554,1036),(1790,1028)]:
  for j in range(5):
   a=x+rng.randrange(-5,9);b=y-rng.randrange(17,66);ln(d,[(a,b),(a+1,b-4),(a+1,b-8)],K[6])
 # Silicate vents: short drifting veils brightest just above the fissure. All are attached to the warm notch.
 for q in range(4):
  x=2601+q*7;y=1051-q*18
  ps=cv((x,y),(x+24,y-9),(x-16,y-28),(x-5,y-49),18)
  pg(d,ps+[(a+1+(1-t/(len(ps)-1))*4,b) for t,(a,b) in reversed(list(enumerate(ps)))],F[5+q%2])
 for x,y in [(2595,1037),(2619,1024),(2630,987)]:
  ln(d,[(x,y),(x+5,y-7),(x+13,y-11),(x+14,y-18)],F[10],2)

def labels8(image):
 mask=np.asarray(image.getchannel('A'))>0
 arr=np.zeros_like(mask,'int32');parent={};nn=0;prev=[]
 def find(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 for yy,row in enumerate(mask):
  bands=np.where(np.diff(np.r_[False,row,False]))[0].reshape(-1,2);now=[];j=0
  for a,b in bands:
   while j<len(prev) and prev[j][1]<a:j+=1
   ids=[];k=j
   while k<len(prev) and prev[k][0]<=b:ids.append(find(prev[k][2]));k+=1
   if ids:
    ii=min(ids)
    for i in ids:parent[i]=ii
   else:nn+=1;ii=nn;parent[nn]=nn
   arr[yy,a:b]=ii;now.append((a,b,ii))
  prev=now
 tab=np.array([0]+[find(i) for i in range(1,nn+1)]);arr=tab[arr];boundary=set(np.unique(np.r_[arr[0],arr[-1],arr[:,0],arr[:,-1]]));vals,cnt=np.unique(arr,return_counts=True)
 return arr,[(i,int(c)) for i,c in zip(vals,cnt) if i not in boundary and i!=0]
def nearwall():
 im=Image.new('RGBA',tile('front'));d=ImageDraw.Draw(im);w,h=im.size;rng=random.Random(6)
 # foreground is only intrusive at the lips of the cut, where players walk under it
 for x,y,ww in [(3,123,114),(410,34,82),(820,73,93),(1930,105,95),(2570,181,71),(3396,210,135)]:
  pg(d,[(x-ww,-2),(x+ww,-2),(x+ww*.64,y*.27),(x+ww*.4,y*.30),(x+ww*.22,y*.81),(x+ww*.06,y),(x-ww*.09,y*.61),(x-ww*.3,y*.56),(x-ww*.63,y*.23)],P0[2])
  pg(d,[(x-ww*.63,0),(x+ww*.27,0),(x+ww*.12,y*.53),(x+ww*.06,y*.84),(x-ww*.08,y*.53)],P0[3])
 for x,y,ww in [(33,h-139,99),(948,h-72,122),(2350,h-88,172),(3460,h-128,124)]:
  pg(d,[(x-ww,h),(x-ww*.78,y+23),(x-ww*.37,y+7),(x-ww*.09,y-9),(x+ww*.26,y-13),(x+ww*.43,y+3),(x+ww*.85,y+21),(x+ww,h)],P0[1])
  pg(d,[(x-ww*.78,y+23),(x-ww*.37,y+7),(x-ww*.09,y-9),(x+ww*.26,y-13),(x+ww*.1,y),(x-ww*.34,y+14)],P0[3])
 return im
def r3_art(ls):
 ls['front']=nearwall()
 # Two volcanic spandrels carry the upper vein above collapsed workings. Anchor the old incline cleat to its sleeper.
 im=ls['main'];under=Image.new('RGBA',(W,H));d=ImageDraw.Draw(under)
 for x,y,yy,ww in [(688,412,671,76),(1464,540,767,114)]:
  pg(d,[(x-ww*.47,y),(x+ww*.34,y-12),(x+ww*.27,y+47),(x+ww*.08,y+79),(x+ww*.41,yy-13),(x+ww*.65,yy+7),(x-ww*.45,yy+13),(x-ww*.16,yy-35),(x-ww*.34,y+89)],P0[4])
  pg(d,[(x-ww*.30,y+14),(x-ww*.02,y-3),(x+ww*.08,y+48),(x-ww*.12,y+92)],P0[6])
 beam(d,(1140,1045),(1146,1059),4)
 under.alpha_composite(im)
 # Delaminated quartz backs the edge of the survey cut.
 for x,y,w,h in [(2421,526,102,77),(2476,523,115,66),(2680,1140,111,39),(2729,1127,91,34)]:
  q=[(x-w,y+38),(x-w*.56,y-14),(x-w*.25,y-22),(x+w*.27,y-h),(x+w*.65,y-h+11),(x+w,y-3),(x+w,y+45)]
  T.paint(under,q,P0,lambda u,v:4.5+1.13*np.sin(.023*u+.092*v)+.85*np.sin(.08*v+.035*u))
  ln(d,q[1:5],P0[8],2)

 for x,y in [(2420,524),(2448,512),(2478,499)]:
  for j in range(4):
   u=x+j*7;v=y+(j%2)*4;w=5+j%3;h=(17,27,42,24)[(x+j)%4];z=u+h*.43
   pg(d,[(u-w,v),(z-w,v-h+6),(z+1,v-h),(z+w,v-h+5),(u+w,v)],Q[5])
   pg(d,[(u-w,v),(z-w,v-h+6),(z+1,v-h),(u+1,v-2)],Q[8])
   ln(d,[(u+1,v-4),(z+1,v-h),(z+w,v-h+5)],Q[12],2)
 for x,y in [(1560,1036),(1790,1030),(2320,987)]:
  beam(d,(x-8,y-52),(x+16,y-85),6);beam(d,(x+52,y-53),(x+28,y-84),7)
  beam(d,(x-21,y-79),(x+8,y-78),4)
  for a in [-4,39]:bolt(d,x+a,y-83)
  if x==1560:
   a=x+4;b=y-77
   ln(d,[(a,b-8),(a,b+10)],K[3]);pg(d,[(a-9,b+13),(a,b+6),(a+8,b+11),(a+12,b+28),(a+7,b+26),(a+6,b+45),(a-9,b+43),(a-7,b+21),(a-13,b+26)],F[3])
   ln(d,[(a,b+10),(a+5,b+16),(a+4,b+39)],F[7],2)
  T.glow(under,x+38,y-72,46,50,T.fire[11],.48)
 beam(d,(2610,1084),(2746,1084),7);beam(d,(2624,1090),(2730,1090),6)
 for x in (2618,2668,2734):bolt(d,x,1085)
 disc(d,182,152,8);ln(d,[(179,152),(179,215),(167,229),(179,234),(189,228),(184,214),(184,152)],K[4],2)
 pg(d,[(165,227),(189,227),(185,242),(171,242)],F[3]);ln(d,[(164,227),(190,227)],F[11],3)
 for x,y in [(1830,593),(1874,595),(1906,593)]:
  pg(d,[(x-48,y-5),(x-16,y-14),(x+35,y-7),(x+57,y+19),(x-27,y+14)],P0[3])
  ln(d,[(x-23,y+1),(x+2,y-4),(x+13,y-2)],P0[5],2)
 for i,x in enumerate([1937,1944,1948,1963,1969,1983,2009]):
  y=551.8+max(0,x-1993)*16/47;h=(5,8,4,3,6,4,7)[i]
  pg(d,[(x,y+3),(x+1,y-h+3),(x+4,y-h),(x+5+i%3,y-1),(x+11,y+4)],Q[6]);ln(d,[(x+2,y-h+2),(x+4,y-h),(x+5,y-h+2)],Q[10])
 for a,b in routes:
  x,top=N[a];top,bot=sorted([top,N[b][1]])
  for s in [-1,1]:
   beam(d,(x+s*31,top+1),(x+s*8,top+24),7);beam(d,(x+s*20,bot-26),(x+s*33,bot+1),7)
   bolt(d,x+s*27,top+3)
  beam(d,(x-33,top+3),(x+33,top+3),8);beam(d,(x-32,bot+2),(x+32,bot+2),7)
  for y in range(top+22,bot-40,43):
   beam(d,(x-17,y),(x+17,y),7);bolt(d,x+14,y)
 for x,y,r,c in [(127,234,84,T.fire[10]),(2183,511,151,Q[11]),(2670,1023,148,F[10]),(1923,430,108,Q[10])]:T.glow(under,x,y,r,r,c,.36)
 # Orphaned chips (e.g. hairline scuffs outside cut timber) are removed, not expanded.
 arr,un=labels8(under);a=np.asarray(under).copy()
 for ii,count in un:
  if count>250:raise ValueError(('unrooted structure',count))
  a[arr==ii]=0
 ls['main']=Image.fromarray(a)
def checks(ls):
 for k,s in S.items():
  im=ls[k];assert im.size==tile(k)
  if k=='sky':assert im.getchannel('A').getextrema()==(255,255)
  else:
   _,un=labels8(im);print(k,'8连通悬空',len(un),[n for i,n in un][:10]);assert not un
 for name,c in CAMS.items():
  checks=check_image(np.array(frame(ls,c)),school='block_room');print(report(checks,name));assert not any(i['level']=='FAIL' for i in checks)

def frame(ls,v):
 o,(fx,fy)=v;x,y=o;im=Image.new('RGBA',(480,270))
 for k,s in S.items():
  if k=='front':im.alpha_composite(Image.fromarray(Snow.chen_frame(7)),(fx-x-28,fy-y-56))
  a,b=round(x*s),round(y*s);im.alpha_composite(ls[k].crop((a,b,a+480,b+270)))
 return im
def stage(ls,label):
 if label=='final':
  for k,v in ls.items():v.save(OUT/(k+'.png'))
 for k,v in CAMS.items():
  im=frame(ls,v)
  if label=='final':
   im.save(P/f'final_cam_{k}.png')
   if k=='0':im.resize((1920,1080),Image.Resampling.NEAREST).save(P/'final_1920.png')
  else:im.resize((1920,1080),Image.Resampling.NEAREST).save(P/'selfcheck'/f'{label}_cam_{k}.png')
 if label=='final':
  r=Image.new('RGBA',(W,H),P0[11]);r.alpha_composite(ls['main']);d=ImageDraw.Draw(r)
  for e in walk_edges():ln(d,e['points'],(247,202,131) if e['kind']!='ladder' else (245,235,167),5)
  for n in ['deep','cart','camp','strike','crew',*[e['at'] for e in mine_doors()]]:x,y=N[n];ell(d,x,y,7,7,(245,160,98))
  r.resize((1380,610),Image.Resampling.NEAREST).save(P/'路线.png')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--stage',default='final');ap.add_argument('--check',action='store_true');p=ap.parse_args();ls=build()
 if p.check:checks(ls)
 else:stage(ls,p.stage)
