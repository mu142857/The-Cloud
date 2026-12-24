# 把 镇子.py 的数据画成色块世界（1:1，6000×1400）。scene(cut=True) 是拿掉前墙、看得见屋里的样子。
import os,sys,math,random,json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,"/Users/jiamulin/Desktop/程序programs/AI Oscar"]; sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
from oscarkit.palette import oklab_to_srgb
import 镇子 as Z
from 镇子 import W,H,LOW,UP,TOP,G
# 纯正面：没有侧墙、没有斜退的边。前后只靠分层。
def lch(L,C,h,a=255):
    r=math.radians(h); return tuple(int(q) for q in oklab_to_srgb(np.array([[L,C*math.cos(r),C*math.sin(r)]]))[0])+(a,)
R=random.Random
WALL=dict(tu=(.74,.055,62),hui=(.86,.028,78),zhuan=(.62,.075,42),mu=(.60,.05,58),shi=(.78,.022,80))
TILE=dict(red=(.56,.105,38),dark=(.47,.075,30),ochre=(.66,.09,66),grey=(.55,.03,60),rose=(.62,.085,28))
def q(d,pts,c): d.polygon([(round(x),round(y)) for x,y in pts],fill=c)
def rc(d,x0,y0,x1,y1,c): d.rectangle([round(min(x0,x1)),round(min(y0,y1)),round(max(x0,x1)),round(max(y0,y1))],fill=c)
def shade(m,k): return lch(m[0]+k,m[1],m[2]+(8 if k>0 else -10 if k<0 else 0))
def patch(d,x0,y0,x1,y1,m,seed,n,k=.03):          # 墙上零星一档深浅
    r=R(seed)
    for _ in range(n):
        w,h=r.randint(6,20),r.randint(3,9); x,y=r.uniform(x0,max(x0,x1-w)),r.uniform(y0,max(y0,y1-h)); rc(d,x,y,min(x+w,x1),min(y+h,y1),shade(m,r.choice([-k,k])))
def courses(d,P,m,seed,rows):                     # 瓦：一排排，零星深浅；P(u,v) 把 0~1 映到屋面
    r=R(seed)
    for j in range(rows):
        v0,v1=j/rows,(j+1)/rows
        q(d,[P(0,v0),P(1,v0),P(1,v0+.22/rows),P(0,v0+.22/rows)],shade(m,-.045))
        u=0
        while u<1:
            w=r.uniform(.03,.09)
            if r.random()<.34: q(d,[P(u,v0+.25/rows),P(min(1,u+w),v0+.25/rows),P(min(1,u+w),v1),P(u,v1)],shade(m,r.choice([-.04,.035,.06])))
            u+=w
def window(d,x,y,w,h,shut=None):
    rc(d,x-2,y-2,x+w+1,y+h+1,lch(.84,.03,75)); rc(d,x,y,x+w-1,y+h-1,lch(.36,.035,40)); rc(d,x,y,x+w-1,y+1,lch(.30,.03,30)); rc(d,x+w//2,y,x+w//2,y+h-1,lch(.70,.04,66)); rc(d,x-3,y+h+1,x+w+2,y+h+3,lch(.90,.03,80))
    if shut:
        for a in(x-9,x+w+2): rc(d,a,y-1,a+6,y+h,lch(*shut)); rc(d,a,y+h//2,a+6,y+h//2,lch(shut[0]-.07,*shut[1:]))
def door(d,x,y,w,h,c=(.50,.06,48),open_=False):
    rc(d,x-2,y-h-2,x+w+1,y-1,lch(.42,.05,40)); rc(d,x,y-h,x+w-1,y-1,lch(.27,.03,30) if open_ else lch(*c))
    if not open_:
        for k in range(1,3): rc(d,x+k*w//3,y-h,x+k*w//3,y-1,lch(c[0]-.06,*c[1:]))
        rc(d,x+w-5,y-h//2,x+w-4,y-h//2+1,lch(.80,.05,80))
def house(d,h,wall,tile,cut=False,wall2=None):    # 纯正面
    x,y,w,hh,r=h['x'],h['base'],h['w'],h['h'],h['r']; F=WALL[wall]; T=TILE[tile] if tile else None; t=y-hh; o=7; s=sum(map(ord,h['id'])); m=y-Z.FLOOR_H; U=WALL[wall2] if wall2 and h['f']==2 else F
    if cut:
        c=(F[0]-.19,F[1],F[2]-6); rc(d,x,t,x+w-1,y-1,lch(*c)); patch(d,x,t,x+w-1,y-4,c,s,12,.02); rc(d,x,t,x+3,y-1,shade(F,.02)); rc(d,x+w-4,t,x+w-1,y-1,shade(F,-.05)); rc(d,x+4,t,x+w-5,t+3,lch(c[0]-.06,*c[1:]))
        if h['f']==2: rc(d,x+4,m,x+w-5,m+4,lch(.58,.05,52)); rc(d,x+4,m+5,x+w-5,m+7,lch(c[0]-.06,*c[1:]))
    else:
        rc(d,x,t,x+w-1,y-1,shade(F,0)); patch(d,x,t+8,x+w-1,y-6,F,s,18)
        if h['f']==2: rc(d,x,t,x+w-1,m,shade(U,0)); patch(d,x,t+8,x+w-1,m,U,s+1,10); rc(d,x-1,m-1,x+w,m+2,lch(.50,.05,46))
        rc(d,x,y-6,x+w-1,y-1,shade(F,-.09))
    if h['roof']=='front':
        rc(d,x-o,t-r,x+w+o-1,t+3,shade(T,0)); courses(d,lambda u,v:(x-o+(w+2*o-1)*u,t-r+(r+3)*v),T,s,max(3,round(r/7))); rc(d,x-o-1,t-r-2,x+w+o,t-r+2,shade(T,.09)); rc(d,x-o,t+2,x+w+o-1,t+5,shade(T,-.12)); 
        if not cut: rc(d,x,t+6,x+w-1,t+10,shade(U,-.10))
    elif h['roof']=='gable':
        ap=(x+w/2,t-r); q(d,[(x,t),(x+w-1,t),ap],shade(U,0 if not cut else -.10)); el=(x-o,t+o*r/(w/2)); er=(x+w+o,el[1]); q(d,[el,ap,(ap[0],ap[1]+9),(el[0]+4,el[1]+8)],shade(T,.05)); q(d,[er,ap,(ap[0],ap[1]+9),(er[0]-4,er[1]+8)],shade(T,-.03)); n=8
        for k in range(1,n):
            for e in(el,er): a=(ap[0]+(e[0]-ap[0])*k/n,ap[1]+(e[1]-ap[1])*k/n); d.line([a,(a[0],a[1]+8)],fill=shade(T,-.12))
    elif h['roof']=='flat': rc(d,x-3,t,x+w+2,t+6,shade(U,.07)); rc(d,x-3,t+7,x+w+2,t+8,shade(U,-.11))
    elif h['roof']=='shed': rc(d,x-o,t-r,x+w+o-1,t+3,shade(T,0)); courses(d,lambda u,v:(x-o+(w+2*o-1)*u,t-r+(r+3)*v),T,s,3); rc(d,x-o,t+2,x+w+o-1,t+5,shade(T,-.12))
# ---------------------------------------------------------------- 零碎
JAR=[(.50,.075,38),(.58,.085,48),(.42,.05,30),(.66,.06,68)]
def jar(d,x,y,w,h,c=0):
    L,C,hh=JAR[c%4]; a,b=x-w/2,x+w/2; t=y-h; q(d,[(a+w*.22,t+2),(b-w*.22,t+2),(b,t+h*.42),(b-w*.2,y),(a+w*.2,y),(a,t+h*.42)],lch(L,C,hh)); q(d,[(a+w*.22,t+2),(a+w*.42,t+2),(a+w*.26,t+h*.42),(a+w*.4,y),(a+w*.2,y),(a,t+h*.42)],lch(L+.12,C,hh+12)); q(d,[(b-w*.36,t+2),(b-w*.22,t+2),(b,t+h*.42),(b-w*.2,y),(b-w*.34,y),(b-w*.2,t+h*.42)],lch(L-.08,C,hh-10)); rc(d,a+w*.16,t,b-w*.16,t+2,lch(L+.06,C,hh+6))
def bowls(d,x,y,n,w=9,c=1,s=0):
    for i in range(n): L,C,hh=JAR[(c+(i*7+s)%3)%4]; a=x+i*(w+2); q(d,[(a,y-5),(a+w,y-5),(a+w-2,y),(a+2,y)],lch(L+.08,C,hh)); rc(d,a,y-5,a+w,y-5,lch(L+.17,C,hh+8))
def tiles(d,x,y,w,h,t='red',s=1):                 # 瓦垛：一摞摞弧瓦
    T=TILE[t]; r=R(s); yy=y
    while yy>y-h+3:
        a=x+r.randint(-1,1)
        while a<x+w-6: rc(d,a,yy-5,a+8,yy-1,shade(T,r.choice([0,0,-.03,.03]))); rc(d,a,yy-5,a+2,yy-1,shade(T,.09)); rc(d,a+8,yy-5,a+8,yy-1,shade(T,-.09)); rc(d,a+2,yy-1,a+7,yy-1,shade(T,-.13)); a+=9
        yy-=5
def rack(d,x,y,w,h,rows,s=0,wet=False):           # 晾坯架
    p=lch(.56,.045,54)
    for a in(x,x+w-2): rc(d,a,y-h,a+2,y,p)
    for j in range(rows):
        yy=y-6-j*(h-8)/rows; rc(d,x-2,yy,x+w+1,yy+1,lch(.64,.05,58)); r=R(s+j); a=x+4
        while a<x+w-12:
            k=r.random(); L,C,hh=(.62,.04,46) if wet else JAR[r.randint(0,1)]
            if k<.45: q(d,[(a,yy-6),(a+9,yy-6),(a+7,yy-1),(a+2,yy-1)],lch(L+.05,C,hh)); a+=11
            elif k<.8: jar(d,a+5,yy-1,10,min(12,(h-8)/rows-3),r.randint(0,1)); a+=12
            else: a+=8
def ladder(d,x,y0,y1,w=10,c=(.52,.055,50)):
    for a in(x-w//2,x+w//2-1): rc(d,a,y1,a+1,y0,lch(*c))
    for yy in range(int(y1)+4,int(y0),8): rc(d,x-w//2,yy,x+w//2,yy+1,lch(c[0]+.10,c[1],c[2]+8))
def stairs(d,x0,y0,x1,y1,n,c=(.72,.05,60)):       # 从下往上
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; t=y0+(y1-y0)*(i+1)/n; rc(d,min(a,b),t,max(a,b),y0,lch(c[0]-.10,c[1],c[2]-14)); rc(d,min(a,b),t,max(a,b),t+3,lch(c[0]+.10,c[1],c[2]+6))
def cloth(d,x0,y0,x1,y1,s,sag=9):
    r=R(s); n=int((x1-x0)/6); P=lambda t:(x0+(x1-x0)*t,y0+(y1-y0)*t+sag*4*t*(1-t)); d.line([P(i/n) for i in range(n+1)],fill=lch(.45,.03,50)); t=.05
    while t<.9:
        w=r.choice([12,16,22,9]); hgt=r.randint(13,26); a,b=P(t),P(min(1,t+w/(x1-x0))); c=r.choice([(.90,.02,80),(.90,.02,80),(.74,.07,62),(.66,.09,30),(.80,.06,88),(.60,.045,320)])
        q(d,[a,b,(b[0]-1,b[1]+hgt),(a[0]+1,a[1]+hgt-2)],lch(*c)); q(d,[(b[0]-4,b[1]),b,(b[0]-1,b[1]+hgt),(b[0]-4,b[1]+hgt)],lch(c[0]-.08,*c[1:])); t+=(w+r.choice([4,8,16]))/(x1-x0)
def table(d,x,y,w,h=13): rc(d,x,y-h,x+w,y-h+2,lch(.66,.055,58)); [rc(d,a,y-h+3,a+2,y,lch(.48,.05,48)) for a in(x+3,x+w-5)]
def bench(d,x,y,w): table(d,x,y,w,8)
def tree(d,x,y,s=1.):
    Q=lambda P,c: q(d,[(x+a*s,y+b*s) for a,b in P],c)
    Q([(-9,0),(-5,-60),(-34,-88),(-28,-93),(0,-74),(16,-98),(22,-94),(9,-60),(11,0)],lch(.48,.045,46)); Q([(-9,0),(-5,-60),(-1,-60),(-3,0)],lch(.60,.05,56)); r=R(3)
    for L,o,n in((.47,0,26),(.55,-6,22),(.64,-12,15)):
        for _ in range(n): a=r.gauss(0,26); b=-104+r.gauss(0,11)+o+abs(a)*.10; w=r.randint(14,27); Q([(a-w,b+5),(a-w*.55,b-7),(a+w*.2,b-10),(a+w*.8,b-1),(a+w*.4,b+9),(a-w*.5,b+10)],lch(L,.06,102))
    rc(d,2425,LOW-120,2495,LOW-116,lch(.50,.05,48)); rc(d,2425,LOW-120,2495,LOW-119,lch(.66,.05,58))      # 能走的横枝
def big_stairs(d): stairs(d,2404,LOW,2541,LOW-128,14); rc(d,2541,LOW-128,2584,LOW,lch(.62,.05,46)); rc(d,2541,LOW-128,2584,UP,lch(.70,.065,50)) if 0 else None; n=10; [ (rc(d,2541+i*9.9,LOW-128-(i+1)*9.2,2541+(i+1)*9.9,LOW-60,lch(.62,.05,46)),rc(d,2541+i*9.9,LOW-128-(i+1)*9.2,2541+(i+1)*9.9,LOW-125-(i+1)*9.2,lch(.82,.05,66))) for i in range(n)]
def ox(d,x,y,f=1):
    c=lch(.47,.045,44); hi=lch(.58,.05,54); lo=lch(.37,.035,30); [rc(d,x+a*f-3,y-14,x+a*f+3,y,lo if i%2 else c) for i,a in enumerate((-20,-13,12,19))]
    q(d,[(x-26*f,y-30),(x-18*f,y-37),(x+10*f,y-38),(x+22*f,y-34),(x+24*f,y-18),(x+10*f,y-12),(x-20*f,y-12),(x-27*f,y-18)],c); q(d,[(x-24*f,y-31),(x-18*f,y-37),(x+10*f,y-38),(x+20*f,y-34),(x+4*f,y-31)],hi); q(d,[(x+20*f,y-36),(x+34*f,y-36),(x+41*f,y-24),(x+36*f,y-20),(x+24*f,y-22)],c); q(d,[(x+24*f,y-36),(x+20*f,y-44),(x+23*f,y-45),(x+30*f,y-37)],lch(.86,.03,80)); rc(d,x-28*f-1,y-30,x-28*f+1,y-14,lo)
def basket(d,x,y,w,h): q(d,[(x-w/2,y-h),(x+w/2,y-h),(x+w*.38,y),(x-w*.38,y)],lch(.62,.06,66)); q(d,[(x-w/2,y-h),(x-w*.2,y-h),(x-w*.14,y),(x-w*.38,y)],lch(.73,.06,74)); rc(d,x-w/2-1,y-h,x+w/2+1,y-h+2,lch(.52,.05,56))
def fig(d,x,y,f=1,pose='stand',top=(.70,.06,60),hair=(.35,.03,40),hat=None):     # 没画过图的人：小色块人
    sk=lch(.72,.065,50); c,cl,cd=lch(*top),lch(top[0]+.09,*top[1:]),lch(top[0]-.09,*top[1:]); leg=lch(.42,.035,40)
    if pose=='lie': q(d,[(x-20,y),(x-18,y-9),(x+8,y-11),(x+11,y)],c); rc(d,x-18,y-10,x+8,y-9,cl); d.ellipse([x+9,y-12,x+20,y-1],fill=sk); rc(d,x+12,y-13,x+21,y-9,lch(*hair)); rc(d,x-30,y-5,x-19,y-1,leg); return
    if pose=='sit': rc(d,x-3,y-7,x+9*f if f>0 else x+4,y-2,leg) if f>0 else rc(d,x-9,y-7,x+4,y-2,leg); q(d,[(x-7,y-6),(x-6,y-23),(x+5,y-24),(x+7,y-6)],c); b=y-24
    elif pose=='bend': [rc(d,x+a,y-12,x+a+4,y,leg) for a in(-6,1)]; q(d,[(x-8,y-11),(x-7*f,y-25),(x+15*f,y-27),(x+17*f,y-19),(x+7,y-11)],c); d.ellipse([x+14*f-5,y-30,x+14*f+5,y-19],fill=sk); rc(d,x+13*f-5,y-31,x+13*f+4,y-28,lch(*hair)); d.line([(x+12*f,y-20),(x+15*f,y-9)],fill=sk,width=3); return
    else: [rc(d,x+a,y-11,x+a+4,y,leg) for a in(-6,1)]; q(d,[(x-7,y-10),(x-6,y-29),(x+5,y-30),(x+8,y-10)],c); b=y-30
    q(d,[(x-7,b+14),(x-6,b+1),(x-3,b),(x-3,b+15)],cl); q(d,[(x+4,b),(x+6,b+1),(x+8,b+15),(x+4,b+15)],cd); d.ellipse([x-5+f,b-10,x+5+f,b+1],fill=sk); rc(d,x-5+f,b-11,x+4+f,b-7,lch(*hair)); d.line([(x+2*f,b+6),(x+11*f,b+8)],fill=sk,width=3)
    if hat: rc(d,x-8,b-10,x+9,b-8,lch(*hat)); rc(d,x-4,b-14,x+5,b-9,lch(*hat))
FK={}
def folk(im,who,anim,i,x,y,f=1):
    if who not in FOLK_: FOLK_[who]=(json.load(open(f'{HERE}/人物快照/sand_{who}.json')),Image.open(f'{HERE}/人物快照/sand_{who}.png').convert('RGBA'))
    j,s=FOLK_[who]; n=j['anims'][anim]['frames'][i]; w,h=j['frame']; ax,ay=j['anchor']; c=s.crop((n%j['cols']*w,n//j['cols']*h,n%j['cols']*w+w,n//j['cols']*h+h))
    if f<0: c=c.transpose(0); ax=w-1-ax
    im.alpha_composite(c,(round(x)-ax,round(y)+1-ay))
FOLK_={}
OCTO=Image.open(os.path.join(HERE,'../../art/characters/octo/octo.png')).convert('RGBA').crop((0,0,96,80))
def shadow(d,x0,x1,y,l=.60): rc(d,x0,y,x1,y+2,lch(l,.06,42))

# ---------------------------------------------------------------- 世界
def rough(pts,seed,a=2,step=9):
    r=R(seed); o=[]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=max(1,int(math.hypot(x1-x0,y1-y0)//step)); o+=[(x0+(x1-x0)*i/n+r.uniform(-a,a)*.4,y0+(y1-y0)*i/n+(r.uniform(-a,a) if i else 0)) for i in range(n)]
    return o+[pts[-1]]
def smoke(im,x,y,s,n=9,up=170,drift=150,al=70,wd=34):
    o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o); r=R(s)
    for i in range(n): t=i/n; a=x+drift*t**1.4+r.uniform(-6,6); b=y-up*t; w=6+t*wd; q(d,[(a-w,b+5),(a-w*.5,b-w*.35),(a+w*.4,b-w*.4),(a+w,b),(a+w*.5,b+w*.3),(a-w*.4,b+w*.3)],lch(.90,.012,70,int(al*(1-t*.75))))
    im.alpha_composite(o)
HOLE=[  # 地下空的地方：水洞、泥窖、旧土洞、老窑。脚下那条线和 镇子.under() 一样
 [(1846,1012),(1880,946),(1960,914),(2080,906),(2280,900),(2560,892),(3120,890),(3180,900),(3330,912),(3400,916),(3500,940),(3700,980),(3840,996),(3868,960),(3960,940),(4060,958),(4096,1000),(4500,1020),(4860,1036),(5240,1044),(5264,1092),(4400,1086),(4060,1070),(3840,1062),(3500,1018),(3400,975),(3180,968),(2560,966),(2280,972),(1960,976)]]
SHAFT=[(2790,LOW,Z.under(2790)),(3290,LOW,Z.under(3290)),(3990,762,1066)]
def scene(cut=False,people=False,bg=True):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); n=30
    ab=lambda C,z:(C*math.cos(math.radians(z)),C*math.sin(math.radians(z))); a0,b0=ab(.032,225),ab(.045,78)
    for i in range(n if bg else 0): k=i/(n-1); u,v=a0[0]+(b0[0]-a0[0])*k,a0[1]+(b0[1]-a0[1])*k; rc(d,0,250+560*i/n if i else 0,W,H,lch(.85+.09*k,math.hypot(u,v),math.degrees(math.atan2(v,u))))
    r=R(5)
    for i in range(46 if bg else 0): x,y,s=r.uniform(-100,W),r.uniform(20,430),r.uniform(70,260); rc(d,x,y,x+s,y+3,lch(.95,.02,75)); rc(d,x+s*.2,y-3,x+s*.7,y,lch(.96,.016,75))
    # 远处的平地：很低，很远
    if bg: q(d,rough([(0,800),(700,790),(1500,800),(2400,792),(3600,800),(4700,792),(5500,802),(6000,796)],1,1.5,24)+[(W,H),(0,H)],lch(.86,.045,62)); q(d,rough([(0,832),(900,826),(2000,834),(4300,830),(5200,824),(6000,832)],2,1.5,24)+[(W,H),(0,H)],lch(.81,.055,56))
    for x in(180,410,980,1290,5060,5480,5840): q(d,[(x,826),(x+3,808),(x+9,804),(x+14,812),(x+20,826)],lch(.72,.05,88))
    for pts,s in(([(1500,866),(1950,866),(1950,1030),(1590,1030)],14),([(5080,868),(5722,868),(5722,1220),(5080,1220)],15)):       # 河沟、土坑的后壁
        q(d,pts,lch(.70,.06,48)); x0,x1=pts[0][0],pts[1][0]; q(d,rough([(x0,866),(x1,866)],s,1)+[(x1,876),(x0,876)],lch(.82,.055,60)); y=pts[0][1]+34; r_=R(s)
        while y<pts[2][1]: q(d,rough([(x0,y),(x1,y+3)],int(y),3,20)+[(x1,y+13),(x0,y+10)],lch(r_.choice([.66,.735,.64]),.06,r_.choice([40,48,56]))); y+=r_.randint(26,48)
    # 山坡：三级台地，越靠后越淡
    q(d,rough([(2920,TOP+4),(2930,TOP),(3950,TOP),(4080,TOP+16),(4330,560),(4560,600),(4800,740),(4980,860),(4980,H),(2920,H)],7,2),lch(.79,.055,58)); q(d,rough([(2900,TOP+2),(3960,TOP+2)],8,1)+[(3990,TOP+12),(2900,TOP+12)],lch(.88,.05,70))
    for y,l in((520,.755),(575,.735),(625,.72)): q(d,rough([(2926,y),(4160+(y-500)*1.4,y+6)],y,3,20)+[(4180+(y-500)*1.4,y+16),(2926,y+12)],lch(l,.055,54))
    # 晒场上的东西
    hut=dict(id='peng',x=3610,w=112,h=64,r=20,roof='shed',f=1,base=TOP); house(d,hut,'mu','grey',cut)
    if not cut: rc(d,3622,TOP-54,3692,TOP-1,lch(.33,.03,40)); 
    props2(d,('peng',))
    stairs(d,3192,UP,3390,TOP,14,(.80,.05,64))
    # 后排：上街
    for hid,wl,tl,w2 in(('piao','hui','ochre','mu'),('bank','shi',None,None),('liang','zhuan','dark',None),('tuo','tu','rose',None),('shu','tu','red',None)):
        h=next(v for v in Z.HOUSES if v['id']==hid); house(d,h,wl,tl,cut,w2); inside(d,h) if cut else front(d,h)
    # 上街的台地（在下街房子后面）
    face=[(1880,UP+2),(2140,UP),(3560,UP),(3640,720),(3700,LOW),(3700,H),(2150,H),(2150,UP+40),(2130,UP+12),(1880,UP+10)]
    q(d,rough([(2150,UP),(3560,UP),(3640,740),(3720,LOW),(3720,H),(2150,H)],11,2),lch(.70,.065,50)); q(d,rough([(2150,UP),(3560,UP)],12,1)+[(3568,UP+10),(2150,UP+10)],lch(.84,.055,64))
    for y,l in((700,.675),(760,.655),(815,.64)): q(d,rough([(2152,y),(3620+(y-700)*.8,y+4)],y,3,20)+[(3630+(y-700)*.8,y+13),(2152,y+11)],lch(l,.065,46))
    r=R(21)
    for _ in range(60): x=r.uniform(2160,3600); y=r.uniform(UP+20,LOW-10); rc(d,x,y,x+r.randint(8,22),y+r.randint(3,6),lch(r.choice([.67,.73,.75]),.06,52))
    for x in(2166,2570,2850,3330): q(d,[(x,UP),(x+16,UP),(x+18,LOW),(x-2,LOW)],lch(.66,.05,48)); q(d,[(x,UP),(x+5,UP),(x+4,LOW),(x-2,LOW)],lch(.78,.05,60))                                # 撑住台地的石垛
    # 吊水的木台子
    for x in(1896,2060): rc(d,x,UP,x+6,860 if x>1950 else 940,lch(.52,.05,50)); rc(d,x,UP,x+1,860 if x>1950 else 940,lch(.66,.05,58))
    rc(d,1790,UP-1,2152,UP+5,lch(.64,.055,56)); rc(d,1790,UP-1,2152,UP,lch(.78,.055,66)); rc(d,1800,UP-46,1805,UP,lch(.52,.05,50)); rc(d,1772,UP-46,1840,UP-41,lch(.60,.055,54)); q(d,[(1804,UP-22),(1830,UP-42),(1834,UP-40),(1806,UP-16)],lch(.52,.05,50)); d.ellipse([1772,UP-44,1786,UP-30],fill=lch(.50,.04,50)); d.line([(1776,UP-36),(1776,985)],fill=lch(.46,.03,50),width=2); basket(d,1776,1000,20,16)
    ladder(d,1812,1012,UP)
    # 大台阶 + 晒场台阶 + 上街尾的坡
    stairs(d,3730,LOW-8,3560,UP,16,(.70,.055,54)); big_stairs(d)
    tree(d,2520,LOW,1.3)
    # 前排：下街
    for hid,wl,tl,w2 in(('che','zhuan','ochre','mu'),('gang','tu','rose',None),('mian','hui','red',None),('pi','tu',None,'zhuan'),('yan','zhuan','dark','hui'),('pu','tu','grey',None)):
        h=next(v for v in Z.HOUSES if v['id']==hid); house(d,h,wl,tl,cut,w2); inside(d,h) if cut else front(d,h)
    ROOFS(d)
    yard(d); kiln(d,im,cut)
    # 瓜棚
    for x in(5806,5866): rc(d,x,790,x+4,868,lch(.52,.05,50))
    rc(d,5796,788,5880,793,lch(.68,.055,60)); q(d,[(5786,752),(5838,730),(5892,752),(5886,758),(5838,738),(5792,758)],lch(.72,.07,78)); [rc(d,x,752,x+3,788,lch(.56,.05,52)) for x in(5800,5872)]; ladder(d,5890,868,790)
    # 地面这一层的实心土
    top=[(x,G(x)) for x in range(0,W+1,5)]; g=Image.new('RGBA',(W,H),(0,0,0,0)); e=ImageDraw.Draw(g)
    q(e,top+[(W,H),(0,H)],lch(.55,.075,36))
    for k,(o,l) in enumerate([(12,.53),(34,.48),(70,.44),(120,.40),(190,.365),(280,.335)]): q(e,[(x,y+o+4*math.sin(x/90+k)+2*math.sin(x/31+k*2)) for x,y in top]+[(W,H),(0,H)],lch(l,.068-.004*k,35-k*2))
    r=R(8)
    for _ in range(420): x=r.uniform(0,W); y=G(x)+r.uniform(18,260); rc(e,x,y,x+r.randint(8,26),y+r.randint(2,5),lch(.42+.10*r.random()*(1-(y-G(x))/300),.06,34))
    for h in HOLE: q(e,rough(h+[h[0]],31,2),(0,0,0,0))
    for x,a,b in SHAFT: rc(e,x-11,a,x+11,b,(0,0,0,0))
    for (x0,y0),(x1,y1) in zip(top,top[1:]):
        if not any(abs((x0+x1)/2-x)<12 for x,_,_ in SHAFT[:2]): e.line([(x0,y0+1),(x1,y1+1)],fill=lch(.80,.065,62) if x0<2150 or x0>3700 else lch(.75,.055,60),width=4)
    for a,b in((1990,3560),):
        r=R(77); x=a
        while x<b: w=r.randint(9,17); rc(e,x,G(x)-1,x+w,G(x)+3,lch(r.choice([.74,.78,.82]),.045,62)); x+=w+1                              # 镇里的街：碎瓦和石片铺的
    m=Image.new('L',(W,H),0); md=ImageDraw.Draw(m)
    for h in HOLE: md.polygon(h,fill=255); md.line(h+[h[0]],fill=255,width=15)
    for x,a,b in SHAFT: md.rectangle([x-12,a+1,x+12,b],fill=255)
    u=under(); ua=Image.new('RGBA',(W,H),(0,0,0,0)); ua.paste(u,(0,0),m); im.alpha_composite(ua); im.alpha_composite(g); d=ImageDraw.Draw(im)
    outside(d,im); props(d,('street','upper'),cut); props2(d,('street','upper','shai','plain','dock','guapeng'),cut)
    if people: PEOPLE(im,cut)
    return im
def under():                                       # 地下：洞壁、码着的泥、老窑里的家
    u=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(u); rc(d,1840,760,5250,1110,lch(.40,.05,36)); r=R(4)
    for _ in range(320): x=r.uniform(1850,5230); y=r.uniform(890,1090); rc(d,x,y,x+r.randint(14,46),y+r.randint(4,12),lch(r.choice([.375,.42,.44]),.05,38))
    d.line([(x,Z.under(x)+1) for x in range(1850,3500,10)],fill=lch(.58,.05,62),width=4); props(d,('under',)); props2(d,('under',))
    for x in(2566,2744,2836,3096,3160): rc(d,x,892,x+6,966,lch(.50,.05,48)); rc(d,x,892,x+1,966,lch(.62,.05,56)); rc(d,x-14,890,x+20,895,lch(.56,.05,50))
    for x,a,b in SHAFT: ladder(d,x,b,a+2)
    for x in(1990,2180,2330): d.line([(x,940),(x+30,936)],fill=lch(.55,.03,150),width=2)
    y=1064; rc(d,3872,950,4056,1064,lch(.58,.07,44)); [rc(d,3872+(k%2)*8+i*22,958+k*14,3872+(k%2)*8+i*22+20,969+k*14,lch(R(k*9+i).choice([.55,.60,.64,.50]),.07,42)) for k in range(7) for i in range(8)]           # 老窑：拱顶的砖墙，住着墩子
    q(d,[(3872,950),(3872,1000),(3892,968),(3930,950)],lch(.40,.05,36)); q(d,[(4056,950),(4056,1000),(4036,968),(4004,950)],lch(.40,.05,36)); rc(d,3884,y-10,3932,y-6,lch(.80,.03,75)); rc(d,3884,y-6,3932,y,lch(.52,.05,48)); jar(d,4042,y,14,18,3); table(d,4008,y,26); bowls(d,4012,y-13,2); rc(d,3944,1000,3972,1003,lch(.64,.05,58)); bowls(d,3946,1000,2,9,2); jar(d,3950,y,12,14,1); d.line([(3860,1066),(4070,1072)],fill=lch(.60,.05,60),width=4)
    for x in range(4180,4820,130): rc(d,x,1000,x+6,1094,lch(.50,.05,48)); rc(d,x-16,1012,x+22,1018,lch(.56,.05,50))
    return u
def kiln(d,im,cut):                                # 两条龙窑，顺着坡往上爬；后面那条在烧，前面那条凉了、门开着
    A=(3780,LOW-8); B=(4420,612)
    for dx,dy,k,hot in((46,-46,.05,True),(0,0,0,False)):
        a,b=(A[0]+dx,A[1]+dy),(B[0]+dx,B[1]+dy); n=8
        P=lambda t,h:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-h)
        q(d,[P(0,-4),P(0,46),P(.02,58),P(.98,58),P(1,48),P(1,-8)],lch(.62+k,.075,42)); q(d,[P(0,46),P(.02,58),P(.98,58),P(1,48),P(.98,52),P(.02,52)],lch(.76+k,.07,56))
        for i in range(n): t=i/n+.05; q(d,[P(t,50),P(t+.004,-2),P(t+.012,-2),P(t+.008,50)],lch(.55+k,.07,36)); c=P(t+.06,16); rc(d,c[0]-4,c[1]-4,c[0]+4,c[1]+4,lch(.30,.03,30) if not hot else lch(.74,.13,62))
        c=P(1,40); rc(d,c[0]-13,c[1]-74,c[0]+13,c[1]+30,lch(.58+k,.075,40)); rc(d,c[0]-13,c[1]-74,c[0]-6,c[1]+30,lch(.72+k,.07,54)); rc(d,c[0]-16,c[1]-78,c[0]+16,c[1]-72,lch(.68+k,.07,50))
        if hot: smoke(im,c[0],c[1]-80,3,18,250,330,170,44); d=ImageDraw.Draw(im)
        if not hot and cut: q(d,[P(.01,2),P(.01,40),P(.98,40),P(.98,2)],lch(.43,.05,36)); [rack(d,P(t,0)[0],P(t+.02,0)[1]+2,34,32,2,int(t*50)) for t in(.16,.30,.52,.70)]
    q(d,[(3768,LOW-8),(3768,LOW-54),(3780,LOW-68),(3808,LOW-68),(3818,LOW-54),(3818,LOW-14)],lch(.70,.07,52)); q(d,[(3776,LOW-8),(3776,LOW-44),(3784,LOW-54),(3800,LOW-54),(3808,LOW-44),(3808,LOW-10)],lch(.24,.03,30))
    # 窑棚：四根柱子一片瓦
    for x in(3606,3742): rc(d,x,LOW-74,x+5,LOW-6,lch(.52,.05,50)); rc(d,x,LOW-74,x+1,LOW-6,lch(.66,.05,58))
    rc(d,3590,LOW-96,3760,LOW-68,shade(TILE['dark'],.04)); courses(d,lambda u,v:(3590+u*170,LOW-96+28*v),(TILE['dark'][0]+.04,)+TILE['dark'][1:],5,4); rc(d,3590,LOW-70,3760,LOW-67,shade(TILE['dark'],-.10))
    y=LOW-6; rc(d,3618,y-12,3660,y-9,lch(.82,.03,75)); rc(d,3618,y-9,3660,y,lch(.52,.05,48)); 
def yard(d):                                       # 泥场：一圈踩烂的泥，晾坯的竹架
    y=LOW; rc(d,3052,y-3,3200,y,lch(.52,.055,36)); rc(d,3064,y-4,3180,y-2,lch(.61,.05,44))
    for x in(3006,3130,3254,3372): rc(d,x,y-120,x+4,y,lch(.60,.06,72)); rc(d,x,y-120,x+1,y,lch(.74,.06,80))
    rc(d,2995,y-120,3388,y-116,lch(.68,.06,76)); rc(d,2995,y-120,3388,y-119,lch(.82,.06,84))
def ROOFS(d):                                      # 屋顶上的零碎：能走的木板、梯子、烟囱
    y=LOW; rc(d,2118,y-88,2200,y-84,lch(.64,.055,58)); rc(d,2556,y-128,2586,y-124,lch(.64,.055,58)); q(d,[(2822,y-128),(2872,y-120),(2872,y-116),(2822,y-124)],lch(.64,.055,58)); ladder(d,2846,y-124,UP)
    q(d,[(2288,y-94),(2304,y-94),(2307,y-82),(2291,y-82)],lch(.30,.03,36)); rc(d,2314,y-89,2325,y-84,shade(TILE['red'],-.10))      # 面铺顶上缺的那一片瓦
    x=2340; rc(d,x,y-160,x+22,y-108,lch(.62,.075,42)); rc(d,x,y-160,x+7,y-108,lch(.75,.07,55)); rc(d,x-3,y-164,x+25,y-159,lch(.70,.07,50)); props(d,('roof',))
def outside(d,im):                                 # 桥、河沟、碎瓦坡、坑、瓜地、红土地
    y=LOW; rc(d,1486,856,1966,861,lch(.68,.055,60)); rc(d,1486,856,1966,857,lch(.82,.055,68)); [rc(d,x,861,x+5,G(x)+4,lch(.52,.05,48)) for x in(1566,1690,1880)]; [rc(d,x,836,x+2,856,lch(.58,.05,54)) for x in range(1496,1960,58)]; rc(d,1496,838,1960,839,lch(.66,.05,60))
    stairs(d,1846,1014,1946,866,12,(.70,.05,56))
    y=G(1290); rc(d,1288,y-84,1292,y,lch(.60,.02,280)); q(d,[(1292,y-84),(1322,y-84),(1322,y-62),(1307,y-70),(1292,y-62)],lch(.40,.10,300)); rc(d,1292,y-84,1322,y-81,lch(.93,.015,300))   # 一面旗：店里住着一个警察
    q(d,[(1650,1014),(1664,1010),(1760,1011),(1786,1016),(1770,1022),(1660,1021)],lch(.70,.035,215)); q(d,[(1668,1013),(1740,1013),(1730,1015),(1676,1015)],lch(.86,.02,200)); q(d,[(1630,1012),(1640,1003),(1654,1004),(1660,1013)],lch(.66,.03,60)); basket(d,1636,1003,18,12)
    r=R(41)                                       # 碎瓦坡：烧坏的都倒在这
    for _ in range(900): x=r.uniform(4590,5010); yy=G(x)+r.uniform(-6,34); rc(d,x,yy,x+r.randint(3,9),yy+r.randint(1,4),lch(r.choice([.50,.58,.66,.74]),r.choice([.05,.08,.10]),r.choice([30,40,52,66])))
    for x in(4660,4760,4880): jar(d,x,G(x)+3,18,16,x//20)
    [rc(d,x-7,G(x)-3,x+7,G(x)+1,lch(.70,.055,58)) for a,b in((5084,5130),(5200,5260),(5320,5372),(5494,5548),(5594,5646),(5660,5720)) for x in range(a,b,8)]; rc(d,5070,858,5724,862,lch(.66,.055,60)); rc(d,5070,858,5724,858,lch(.80,.055,68)); [rc(d,x,862,x+4,G(x)+3,lch(.50,.05,48)) for x in(5176,5340,5480,5620)]        # 坑沿的窄板
    for x0,x1,yy in((5134,5196,962),(5266,5316,1092),(5378,5490,1202)): [rc(d,x,yy-r.randint(4,9),x+r.randint(9,18),yy,lch(r.choice([.60,.66,.72]),.075,r.choice([36,46]))) for x in range(x0,x1-14,26)]
    q(d,[(5418,1195),(5456,1195),(5450,1178),(5422,1178)],lch(.56,.055,52)); d.ellipse([5426,1189,5440,1203],fill=lch(.40,.04,44)); q(d,[(5424,1178),(5448,1178),(5442,1168),(5430,1169)],lch(.64,.07,42))
    for x in range(5744,5990,30): yy=G(x)+2; d.line([(x-10,yy),(x+14,yy-2)],fill=lch(.58,.07,115),width=3); (d.ellipse([x-2,yy-10,x+11,yy+1],fill=lch(.50,.07,128)),d.ellipse([x,yy-9,x+5,yy-4],fill=lch(.64,.07,118))) if 0 else q(d,[(x-6,yy),(x-2,yy-6),(x+5,yy-5),(x+7,yy)],lch(.63,.07,112))
    for x in(90,190,520,640,1000,1400): yy=G(x)+2; q(d,[(x-7,yy),(x-4,yy-9),(x,yy-4),(x+3,yy-11),(x+8,yy)],lch(.68,.055,95))
    yy=G(800)+1; rc(d,700,yy-22,920,yy-17,lch(.68,.055,60)); [rc(d,a,yy-17,a+5,yy,lch(.50,.05,48)) for a in(706,780,850,910)]; [(rc(d,a,yy-84,a+2,yy-22,lch(.52,.05,50)),rc(d,a-10,yy-92,a+18,yy-78,lch(*c))) for a,c in((768,(.72,.09,34)),(850,(.90,.02,80)),(914,(.78,.09,84)))]      # 装车台：一堆货插一块牌子，写着去哪
    yy=G(980)+1; [d.ellipse([a,yy-26,a+26,yy],outline=lch(.46,.05,48),width=4) for a in(950,1006)]; rc(d,940,yy-34,1048,yy-24,lch(.64,.06,56)); d.line([(940,yy-30),(916,yy-4)],fill=lch(.52,.05,50),width=3)
    x,yy=330,G(330)+2; q(d,[(x-40,yy),(x+40,yy),(x+26,yy-10),(x-26,yy-10)],lch(.46,.03,50)); d.ellipse([x-34,yy-58,x+34,yy],fill=lch(.60,.03,75)); d.pieslice([x-34,yy-58,x+34,yy],110,250,fill=lch(.76,.035,80)); d.ellipse([x-12,yy-44,x+14,yy-20],fill=lch(.82,.05,85))
# ---------------------------------------------------------------- 每家门口 / 屋里
def prop(d,p,n):
    k,x,y,w,h=p['kind'],p['x'],p['y'],p['w'],p['h']; a=x-w/2; b=x+w/2-1
    if k=='jar': jar(d,x,y,w,h,(n*5+w)%4)
    elif k=='tiles': tiles(d,round(a),y,w,h+2,'dark' if p['at']=='yan' or '没铺' in p['id'] else 'rose' if '坯' in p['id'] else 'red',n)
    elif k=='basket': basket(d,x,y,w-3,h)
    elif k=='tub': rc(d,a,y-h,b,y,lch(.60,.05,56)); rc(d,a,y-h,b,y-h+3,lch(.88,.02,200)); rc(d,a,y-h//2,b,y-h//2+1,lch(.48,.04,50))
    elif k=='sack': 
        m=max(1,round(h/14))
        for i in range(m): e=i*2 if m>2 else i*3; t=y-(i+1)*h/m; q(d,[(a+e,y-i*h/m),(a+e+1,t+3),(a+e+7,t),(b-e-6,t),(b-e,t+4),(b-e-1,y-i*h/m)],lch(.80+.03*(i%2),.045,78)); rc(d,a+e+2,y-i*h/m-1,b-e-2,y-i*h/m,lch(.66,.045,70))
    elif k=='clay':
        m=h//15; [ (rc(d,a,y-(i+1)*15,b,y-i*15-2,lch(.56-.015*i,.055,40+i*3)),rc(d,a,y-(i+1)*15,b,y-(i+1)*15+2,lch(.66,.05,52)),rc(d,b-4,y-(i+1)*15+2,b,y-i*15-2,lch(.49,.05,34))) for i in range(m)]; rc(d,a,y-2,b,y,lch(.42,.04,34))
    elif k=='table': table(d,a,y,w-1,h); bowls(d,a+5,y-h,1,8,n%3) if h<24 else q(d,[(a+5,y-h),(a+8,y-h-8),(b-8,y-h-9),(b-4,y-h)],lch(.58,.055,38))
    elif k=='rack': rack(d,a+2,y,w-4,h,3 if h>40 else 2,n,p['at']=='roof')
    elif k=='wood': [(d.ellipse([a+i*7+(j%2)*3,y-8-j*6,a+i*7+7+(j%2)*3,y-1-j*6],fill=lch(.66-.05*((i+j)%2),.06,60))) for j in range(4) for i in range(4-(j%2))]
    elif k=='melon': d.ellipse([a,y-h,b,y+1],fill=lch(.50,.07,128)); d.ellipse([a+3,y-h+1,a+w*.45,y-h*.45],fill=lch(.64,.07,118)); rc(d,x-1,y-h-3,x+1,y-h,lch(.50,.06,100))
    elif k=='mud': q(d,[(a,y),(a+6,y-h*.7),(x-2,y-h),(b-6,y-h*.6),(b,y)],lch(.52,.055,36)); q(d,[(a,y),(a+6,y-h*.7),(x-2,y-h),(x-6,y-h*.4)],lch(.62,.05,44))
    elif k=='wheel': rc(d,a+6,y-8,b-6,y,lch(.52,.05,50)); rc(d,a,y-12,b,y-8,lch(.68,.04,56)); jar(d,x,y-12,14,h-12,1)
    elif k=='box': rc(d,a,y-h,b,y,lch(.56,.055,50)); rc(d,a,y-h,b,y-h+2,lch(.68,.05,58)); rc(d,x,y-h+3,x,y,lch(.44,.05,44))
def props2(d,at,cut=False): [prop(d,p,i) for i,p in enumerate(Z.PROPS2) if p['at'] in at and not(cut and Z.front2(p['x'],p['w'],p['at']))]
def props(d,at,cut=False): [prop(d,p,i) for i,p in enumerate(Z.PROPS) if p['at'] in at and not(cut and Z.front_of(p['x'],p['w'],p['at']))]
def D_(d,h,c,open_=False): door(d,h['x']+h['door'][0],h['base'],h['door'][1],Z.DOOR_H,c,open_)
DOORC=dict(che=(.54,.07,56),gang=(.56,.06,60),mian=(.62,.06,66),pi=(.54,.07,50),yan=(.50,.06,40),pu=(.50,.06,48),piao=(.66,.06,72),bank=(.48,.055,190),liang=(.52,.06,40),tuo=(.58,.05,56),shu=(.60,.07,44))
def front(d,h):
    i,x,y=h['id'],h['x'],h['base']; m=y-Z.FLOOR_H
    if i=='che': [window(d,x+a,y-112,22,24) for a in(24,72,120,168)]; rc(d,x+76,y-60,x+190,y-1,lch(.32,.035,38)); rc(d,x+72,y-64,x+194,y-59,lch(.50,.05,46)); ox(d,x+136,y-1,-1); q(d,[(x+74,y-1),(x+80,y-16),(x+104,y-20),(x+116,y-1)],lch(.80,.09,84))
    if i=='gang':
        rc(d,1958,y-34,1986,y,lch(.68,.055,56)); rc(d,1957,y-36,1987,y-32,lch(.80,.05,66)); r=R(2)
        for _ in range(12): a,b=r.uniform(1960,1978),r.uniform(y-29,y-5); q(d,[(a,b),(a+5,b-2),(a+6,b+3),(a+1,b+4)],lch(r.choice([.52,.58]),.10,36))      # 矮墙是拿旧陶片补的
        window(d,x+92,y-52,20,16)
    if i=='mian':
        rc(d,x+12,y-58,x+116,y-2,lch(.33,.035,38)); rc(d,x+12,y-27,x+116,y-24,lch(.70,.055,60)); rc(d,x+12,y-23,x+116,y-1,lch(.55,.05,52)); jar(d,x+100,y-27,14,13,2)
        for k in range(8): q(d,[(x+8+k*14,y-70),(x+22+k*14,y-70),(x+22+k*14,y-54),(x+8+k*14,y-54)],lch(.88,.03,80) if k%2 else lch(.62,.10,36))
        window(d,x+172,y-52,20,18)
    if i=='pi': rc(d,x+14,y-56,x+130,y-1,lch(.34,.035,38)); bench(d,x+58,y,46); prop(d,next(p for p in Z.PROPS if p['id']=='转盘'),1); window(d,x+190,y-50,24,20); [window(d,x+a,y-112,24,22,(.62,.05,150)) for a in(28,100,176)]
    if i=='yan': window(d,x+54,y-52,20,18); window(d,x+44,y-112,22,24); q(d,[(x+70,y-150),(x+82,y-143),(x+86,y-133),(x+74,y-139)],lch(.36,.035,36)); ladder(d,2980,y,y-129)
    if i=='pu': [window(d,x+a,y-48,16,14) for a in(64,98,130)]; [rc(d,x+66+k*10,y-5,x+73+k*10,y-1,lch(.40,.03,40)) for k in range(4)]; door(d,x+158,y,28,Z.DOOR_H,DOORC['pu'])
    if i=='piao': [window(d,x+a,y-50,20,16) for a in(58,118)]; [window(d,x+a,y-112,20,24) for a in(50,106)]; rc(d,x+36,m-3,x+146,m,lch(.58,.05,54)); [rc(d,a,m-18,a+1,m-3,lch(.66,.05,60)) for a in range(x+38,x+146,9)]; rc(d,x+36,m-20,x+146,m-18,lch(.72,.05,64))
    if i=='bank': rc(d,x+10,y-54,x+60,y-20,lch(.32,.03,40)); rc(d,x+6,y-21,x+64,y-17,lch(.66,.05,56)); [rc(d,a,y-54,a+1,y-21,lch(.60,.03,70)) for a in range(x+16,x+60,9)]; [window(d,x+a,y-112,20,24) for a in(16,66)]; jar(d,x+26,y-84,8,7,1); q(d,[(x+22,y-91),(x+26,y-97),(x+31,y-91)],lch(.56,.09,130))
    if i=='liang': [window(d,x+a,y-54,18,18) for a in(18,122)]; window(d,x+68,y-100,22,16)
    if i=='tuo': window(d,x+48,y-50,18,16)
    if i=='shu': window(d,x+58,y-52,20,18); window(d,x+98,y-52,20,18); d.line([(x+48,y),(x+54,y-56)],fill=lch(.55,.05,55),width=2)
    D_(d,h,DOORC[i],i=='liang'); top(d,h)
def top(d,h):                                      # 屋顶上的，里外都有
    i,x,y=h['id'],h['x'],h['base']
    if i=='bank': rc(d,x+94,y-172,x+96,y-128,lch(.55,.04,55)); q(d,[(x+96,y-172),(x+120,y-168),(x+116,y-162),(x+119,y-156),(x+96,y-159)],lch(.58,.07,190))
    if i=='shu': a=x+60; b=y-128; rc(d,a,b,a+34,b+22,lch(.66,.05,60)); rc(d,a-3,b-4,a+37,b,lch(.52,.06,40)); [rc(d,a+4+k*10,b+6,a+9+k*10,b+13,lch(.30,.03,40)) for k in range(3)]; [q(d,[(a+k,b-5),(a+k+3,b-10),(a+k+8,b-8),(a+k+11,b-5)],lch(.88,.015,80)) for k in(4,20)]
def bed(d,x,y,w=40,c=(.70,.07,40)): rc(d,x,y-8,x+w,y,lch(.48,.05,46)); rc(d,x,y-14,x+w,y-8,lch(*c)); rc(d,x,y-17,x+11,y-10,lch(.90,.02,80)); rc(d,x+w-2,y-22,x+w,y,lch(.44,.05,42))
def sh(d,x,y,w,s):
    rc(d,x,y,x+w,y+2,lch(.68,.055,60)); r=R(s); a=x+3
    while a<x+w-8: k=r.random(); (jar(d,a+4,y,9,r.choice([8,11,13]),r.randint(0,3)) if k<.6 else bowls(d,a,y,1,8,r.randint(0,2))) if k<.88 else None; a+=11
def inside(d,h):                                  # 床、架子、挂的东西画在这儿；能变的东西在 镇子.PROPS
    i,x,y=h['id'],h['x'],h['base']; m=y-Z.FLOOR_H
    if i=='che': ox(d,x+120,y,-1); q(d,[(x+150,y-1),(x+156,y-18),(x+190,y-20),(x+204,y-1)],lch(.80,.09,84)); [bed(d,x+12+k*66,m,42,(.66,.07,40+k*50)) for k in range(3)]; ladder(d,x+66,y,m)
    if i=='gang': rc(d,1958,y-34,1986,y,lch(.68,.055,56)); rc(d,1957,y-36,1987,y-32,lch(.80,.05,66)); bed(d,x+80,y,42,(.74,.06,74)); [sh(d,x+10,y-34-k*14,60,k) for k in range(2)]; rc(d,x+90,y-54,x+106,y-36,lch(.86,.03,78))
    if i=='mian': rc(d,x+8,y-27,x+54,y,lch(.60,.07,42)); rc(d,x+8,y-30,x+54,y-26,lch(.76,.06,56)); rc(d,x+22,y-16,x+36,y-2,lch(.28,.04,30)); rc(d,x+24,y-10,x+34,y-3,lch(.76,.14,58)); d.ellipse([x+16,y-42,x+46,y-26],fill=lch(.36,.03,50)); sh(d,x+64,y-52,46,4); bench(d,x+145,y,16); rc(d,x+168,y-76,x+171,y,lch(.60,.05,58)); bed(d,x+174,y,27,(.62,.08,30)); sh(d,x+176,y-44,24,9)
    if i=='pi': bench(d,x+58,y,46); sh(d,x+158,y-40,40,3); bed(d,x+12,m,48,(.66,.08,34)); bed(d,x+72,m,32,(.78,.07,84)); [rc(d,x+74+k*10,m-46+(k%2)*3,x+81+k*10,m-37+(k%2)*3,lch(.88,.03,80)) for k in range(3)]; table(d,x+160,m,34); jar(d,x+170,m-13,8,10,0)
    if i=='yan': [d.line([(x+44+k*9,y-52),(x+46+k*9,y-38)],fill=lch(.70,.03,70),width=2) for k in range(5)]; bed(d,x+62,m,44,(.60,.06,60)); ladder(d,2980,y,y-129)
    if i=='pu': [bed(d,x+12+k*42,y,36,c) for k,c in enumerate(((.62,.06,46),(.70,.05,70),(.58,.05,30)))]; [rc(d,x+16+k*42,y-50,x+26+k*42,y-37,lch(.76,.05,66+k*20)) for k in range(3)]; table(d,x+144,y,34); [rc(d,x+148+k*7,y-15,x+152+k*7,y-14,lch(.92,.02,80)) for k in range(3)]
    if i=='piao': table(d,x+48,y,38); q(d,[(x+52,y-14),(x+54,y-22),(x+78,y-22),(x+80,y-14)],lch(.90,.02,80)); bed(d,x+10,m,46,(.80,.05,60)); bed(d,x+74,m,48,(.56,.045,310)); d.line([(x+10,m-46),(x+140,m-46)],fill=lch(.45,.03,50)); [rc(d,x+a,m-46,x+a+13,m-46+b,lch(*c)) for a,b,c in((22,20,(.90,.02,80)),(42,16,(.74,.07,62)),(100,24,(.60,.045,320)))]
    if i=='bank': r=R(7); [rc(d,x+32+a,y-29-b,x+37+a,y-26-b,lch(r.choice([.52,.60,.66]),.10,38)) for a in range(0,22,5) for b in range(0,14-abs(a-10)//2,4)]; rc(d,x+60,y-29,x+64,y-27,lch(.80,.09,185)); rc(d,x+10,y-54,x+24,y-36,lch(.92,.015,85)); bed(d,x+10,m,40,(.62,.05,190)); table(d,x+56,m,24); jar(d,x+66,m-13,8,7,1); q(d,[(x+62,m-20),(x+66,m-27),(x+71,m-20)],lch(.60,.09,130))
    if i=='tuo': bed(d,x+8,y,42,(.66,.05,300)); rc(d,x+52,y-44,x+78,y-42,lch(.66,.05,58)); jar(d,x+58,y-44,10,10,0); jar(d,x+70,y-44,8,7,2)
    if i=='shu': bed(d,x+10,y,44,(.72,.06,90)); ladder(d,x+110,y,y-68); rc(d,x+16,y-54,x+48,y-34,lch(.84,.03,78))
    [ladder(d,lx,y0,y1) for r,n,lx,y0,y1 in Z.INSIDE_LADDERS if r==i and '泥窖' not in n]; props(d,(i,)); top(d,h)
HAIR=dict(b=(.34,.03,40),g=(.72,.012,80),r=(.46,.07,42))
def PEOPLE(im,cut):                                # 晌午，站位全在 镇子.NOON
    y=LOW; smoke(im,2351,y-164,9,7,70,70,60); d=ImageDraw.Draw(im)
    if cut: o=Image.new('RGBA',im.size,(0,0,0,0)); q(ImageDraw.Draw(o),[(2296,y-76),(2312,y-76),(2352,y-2),(2326,y-2)],lch(.95,.06,88,120)); im.alpha_composite(o); d=ImageDraw.Draw(im)      # 缺口漏下来的太阳
    C={'漂姐':((.56,.075,345),'b',None),'檐哥':((.62,.06,60),'r',None),'蒸姨':((.84,.035,80),'r',None),'大坑':((.60,.07,46),'b',None),'二坑':((.60,.05,52),'b',None),'小职员':((.55,.055,195),'b',(.40,.04,200)),'满姨':((.66,.08,34),'b',None),'墩子':((.56,.05,60),'b',None)}
    ROOMS=[h['id'] for h in Z.HOUSES]
    for n,s,a,x,yy,f,at,_ in Z.NOON:
        if at in ROOMS and not cut and n not in('大个','蒸姨','满姨'): continue
        if cut and Z.front_of(x,20,at): continue
        if n in('大坑','二坑'): bench(d,x-9,yy,18)
        if n=='蒸姨' and not cut: x+=8; fig(d,x,yy,f,a,C[n][0],HAIR[C[n][1]],C[n][2]); rc(d,2198,yy-27,2302,yy-24,lch(.70,.055,60)); rc(d,2198,yy-23,2302,yy-1,lch(.55,.05,52)); prop(d,next(p for p in Z.PROPS if p['id']=='面铺桌子'),2); continue
        if a=='ox': ox(d,x,yy,1)
        elif s: folk(im,s[5:],a,5 if a=='count' else 0,x,yy,f); d=ImageDraw.Draw(im)
        else: fig(d,x,yy-(10 if n=='满姨' else 0),f,a,C[n][0],HAIR[C[n][1]],C[n][2])
    rc(d,2864,y-14,2874,y-6,lch(.62,.06,66)); d.line([(3174,y-20),(3142,y-31)],fill=lch(.86,.025,210),width=2); folk(im,'pacer','walk',1,3560,TOP,1)
