"""画泥房子。坐标全用镇子坐标（槐树下那块左上角是 0,0）。直接按逆光画：太阳在房子后头，墙是看得清的暗中间调，越靠地越亮，朝天的边勾亮。
h=屋(x0,y0,x1,y1,地面y,太阳x)；h.墙(...) 之类往上加；h.出() → RGBA。每个像素先记「什么料、多亮」，最后一起上色，所以后加的东西只要改亮度，料不会乱。"""
import sys; from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'定调一屏'))
from 光 import *
NN=16
def _r(*s): return ramp(s,NN)
MAT=dict(
 粉=_r((.17,.045,8),(.25,.060,18),(.35,.070,26),(.46,.076,32),(.57,.075,38),(.68,.070,46),(.79,.060,56),(.90,.045,70)),
 黄=_r((.17,.040,14),(.25,.055,24),(.35,.068,33),(.46,.076,42),(.57,.080,51),(.68,.078,60),(.79,.066,69),(.90,.048,78)),
 红=_r((.16,.050,8),(.23,.070,20),(.32,.088,28),(.42,.102,33),(.52,.106,37),(.62,.100,43),(.73,.085,51),(.86,.058,64)),
 米=_r((.18,.034,14),(.27,.045,24),(.38,.052,34),(.49,.056,44),(.60,.056,54),(.71,.054,64),(.81,.048,74),(.91,.036,82)),
 灰=_r((.21,.036,18),(.33,.044,34),(.46,.048,48),(.58,.050,58),(.69,.050,66),(.79,.046,73),(.88,.038,80),(.95,.026,88)),     # 白灰
 木=_r((.15,.030,14),(.20,.036,26),(.27,.043,36),(.36,.048,45),(.46,.050,53),(.57,.050,61),(.69,.048,68),(.82,.042,76)),
 陶=_r((.17,.055,14),(.26,.080,24),(.36,.102,32),(.47,.116,38),(.58,.116,44),(.68,.102,51),(.79,.080,60),(.90,.055,72)),
 席=_r((.18,.036,20),(.27,.050,30),(.38,.062,42),(.49,.070,54),(.61,.074,65),(.72,.074,75),(.83,.064,80),(.93,.044,86)),
 洞=_r((.135,.036,356),(.16,.042,6),(.19,.050,14),(.23,.060,22),(.31,.080,30),(.43,.105,38),(.60,.120,52),(.82,.095,72)),     # 屋里：越亮越靠近火
 釉=_r((.18,.040,20),(.26,.055,40),(.35,.065,60),(.45,.072,75),(.56,.078,82),(.68,.080,86),(.80,.070,88),(.92,.045,90)),
 叶=_r((.17,.030,70),(.23,.042,95),(.30,.055,108),(.38,.066,112),(.47,.074,112),(.57,.078,108),(.70,.075,102),(.86,.060,95)),
 布白=_r((.40,.040,30),(.55,.045,45),(.68,.045,58),(.78,.042,68),(.86,.040,76),(.91,.036,82),(.95,.030,88),(.98,.018,95)),
 布红=_r((.24,.080,18),(.34,.110,25),(.44,.135,30),(.53,.145,34),(.62,.140,40),(.71,.122,46),(.80,.098,54),(.90,.060,68)),
 布黄=_r((.32,.060,40),(.44,.085,52),(.56,.105,62),(.67,.118,70),(.76,.118,76),(.84,.105,82),(.91,.080,88),(.96,.045,94)),
 布粉=_r((.34,.050,12),(.45,.065,18),(.56,.078,24),(.66,.082,30),(.75,.076,38),(.83,.066,48),(.90,.050,60),(.96,.030,76)),
 布麻=_r((.28,.036,34),(.39,.050,46),(.50,.062,56),(.61,.068,64),(.71,.068,70),(.80,.062,76),(.88,.050,82),(.95,.032,90)),
 布灰=_r((.28,.022,350),(.38,.026,350),(.48,.030,355),(.58,.032,5),(.68,.032,20),(.77,.032,40),(.86,.030,60),(.94,.022,78)),
)
KEY=list(MAT); PAL=np.stack([MAT[k] for k in KEY]); ID={k:i for i,k in enumerate(KEY)}
class 屋:
    def __init__(s,x0,y0,x1,y1,foot,sunx=441,seed=1,bounce=.24,reach=46,base=.40):
        s.x0,s.y0,s.w,s.h=int(x0),int(y0),int(x1-x0),int(y1-y0); s.X,s.Y=np.meshgrid(np.arange(s.w)+s.x0+0.,np.arange(s.h)+s.y0+0.); s.foot,s.sunx,s.seed=foot,sunx,seed
        s.V=np.zeros((s.h,s.w)); s.K=np.zeros((s.h,s.w),int); s.M=np.zeros((s.h,s.w),bool); s.C=s.M.copy(); s.N=s.M.copy(); s.r=np.random.RandomState(seed); s.b0,s.bk,s.rh=base,bounce,reach; s.n=0
    # ---- 基本
    def ns(s,sx,sy,o=0): s.n+=1; return noise(s.w,s.h,sx,sy,s.seed*131+s.n*7+o)
    def fb(s,sx,sy): s.n+=1; return fbm(s.w,s.h,sx,sy,s.seed*131+s.n*7,3)
    def lx(s,k,o=2): s.n+=1; return line1(s.w,k,s.seed*131+s.n*7,o)-.5                # 沿 x 的起伏
    def ly(s,k,o=2): s.n+=1; return (line1(s.h,k,s.seed*131+s.n*7,o)-.5)[:,None]
    def put(s,m,k,v,crisp=True,norim=False): s.K[m]=ID[k]; s.V[m]=v[m] if np.ndim(v) else v; s.M|=m; s.C[m]=crisp; s.N[m]=norim
    def dv(s,m,d): m=m&s.M; s.V[m]+=d[m] if np.ndim(d) else d
    def cut(s,m): s.M&=~m; s.C&=~m; s.N&=~m
    def box(s,x0,y0,x1,y1): return (s.X>=x0)&(s.X<=x1)&(s.Y>=y0)&(s.Y<=y1)
    def poly(s,p): return poly(s.w,s.h,[(x-s.x0,y-s.y0) for x,y in p])
    def ell(s,cx,cy,rx,ry): return ((s.X-cx)/rx)**2+((s.Y-cy)/ry)**2<=1
    def line(s,p,w=1):
        im=Image.new('1',(s.w,s.h)); ImageDraw.Draw(im).line([(round(x-s.x0),round(y-s.y0)) for x,y in p],fill=1,width=w); return np.array(im)
    def lit(s,base=None): return (s.b0 if base is None else base)+s.bk*np.exp(-np.clip(s.foot-s.Y,0,999)/s.rh)
    # ---- 墙
    def 墙(s,xl,xr,yt,yb,k='粉',base=None,bat=(4,4),horn=(0,0),wob=1.5,rnd=4,tex=1.,patch=.10,lifts=(),top=None,肚=0):
        """一块泥墙。bat：往上两边各收多少；horn：两个角上捏起来多高；top：墙头的折线 [(x,y),…]，不给就是平的（手捏的那种平）。lifts：一层层夯上去的接缝在哪几行。"""
        X,Y=s.X,s.Y; t=np.clip((yb-Y)/max(yb-yt,1),0,1.4)
        L=xl+bat[0]*t**1.15+s.ly(26)*wob*2+s.ly(7)*wob*.8; R=xr-bat[1]*t**1.15+s.ly(24)*wob*2+s.ly(7)*wob*.8; a,b=xl+bat[0],xr-bat[1]; xs=X[0]
        T=(np.interp(xs,*zip(*top)) if top else np.full(s.w,float(yt)))+s.lx(30)*wob*2.2+s.lx(8)*wob*.9
        if 肚: q_=肚*np.sin(np.pi*np.clip(t,0,1))**1.3; L=L-q_*(1+s.ly(30)); R=R+q_*(1+s.ly(30))
        for x,hh,sg in((a,horn[0],1),(b,horn[1],-1)): d=(xs-x)*sg; T=T-hh*np.exp(-(np.clip(d-2,0,99)/4.5)**1.5)+np.where(d<rnd,(1-np.clip(d,0,rnd)/rnd)**2*rnd*(.8 if hh else 1),0)
        m=(X>=L)&(X<=R)&(Y>=T[None])&(Y<=yb); v=s.lit(base)
        dt=np.clip((Y-T[None])/46,0,1)
        v=v+(s.fb(80,44)-.5)*.17*tex+(s.ns(4.2,60)-.5)*.13*tex*(1-dt)+(s.ns(15,2.6)-.5)*.055*tex+.045*(1-dt)-.02
        for i in range(int((xr-xl)*(yb-yt)/3600*patch/.10)):                                             # 后抹的一块泥：匀一点、浅一点，下边有一道厚棱
            cx,cy=s.r.uniform(xl+8,xr-8),s.r.uniform(yt+12,yb-12); rx,ry=s.r.uniform(7,17),s.r.uniform(5,12); d=((np.abs(X-cx)/rx)**2.6+(np.abs(Y-cy)/ry)**2.6)+(s.ns(9,7)-.5)*.7; z=d<1; g=s.r.choice([.055,.05,-.04]); v=np.where(z,v*.5+.5*np.median(v[m&z]) if (m&z).any() else v,v)+np.where(z,g,0)-np.where(z&~shift(z,0,-1,False),.05,0)+np.where(z&~shift(z,0,1,False),.03,0)
        for y in lifts:                                                                            # 一截一截夯上去的
            c=y+s.lx(40)*5+s.lx(9)*1.6; g=s.lx(22); v=v-np.where((np.abs(Y-c[None])<.7)&(g>-.16)[None],.07,0)+np.where((Y-c[None]>.7)&(Y-c[None]<1.8)&(g>-.10)[None],.045,0)
        for i in range(int((xr-xl)*(yb-yt)/620*tex)):                                                  # 手抹的弧印
            cx,cy=s.r.uniform(xl,xr),s.r.uniform(yt+6,yb-6); rr=s.r.uniform(7,15); a0=s.r.uniform(3.4,4.6); A=np.arctan2(Y-cy,X-cx)%(2*np.pi); D_=np.hypot(X-cx,(Y-cy)*1.3); v=v+np.where((np.abs(D_-rr)<.6)&(A>a0)&(A<a0+s.r.uniform(.8,1.5)),s.r.choice([-.045,.045,.05]),0)
        for i in range(int((xr-xl)*(yb-yt)/520*tex)):                                                  # 泥里掺的碎陶片，露一点头
            cx,cy=round(s.r.uniform(xl+6,xr-6)),round(s.r.uniform(yt+6,yb-6)); w=s.r.randint(1,4); z=(Y==cy)&(X>=cx)&(X<cx+w); v=v+np.where(z,s.r.choice([.085,.06,-.06]),0); v=v+np.where((Y==cy+1)&(X>=cx)&(X<cx+w),-.035,0); s.shard=getattr(s,'shard',[])+[z]
        near=np.clip(1-np.minimum(X-L,R-X)/5,0,1); lf=(X-L)<(R-X); sg=np.where(lf,s.sunx<(xl+xr)/2,s.sunx>=(xl+xr)/2); v=v+near*np.where(sg,.12,-.05)
        s.put(m,k,v,False)
        for z in getattr(s,'shard',[]): z=z&m; s.K[z]=ID['陶']; s.C|=z
        s.shard=[]; s.dv(m&~shift(m,0,1,False),.16); s.dv(m&(Y<T[None]+4.5)&(Y>T[None]+1),.03)
        return m,T
    def 脚(s,xl,xr,yb,h=9,k='红',dv_=-.03,stone=True):
        """墙脚：泥掉了，露出里头的坏砖和陶片；底下一线潮气。"""
        c=yb-h*(.35+1.5*np.clip(line1(s.w,17,s.seed*7+3)-.28,0,1)); m=s.box(xl,yb-h*2,xr,yb)&(s.Y>c[None])&s.M; s.K[m]=ID[k]; s.V[m]+=dv_
        if stone:
            for i in range(int((xr-xl)/5)):
                x=s.r.uniform(xl+2,xr-3); y=yb-s.r.uniform(0,h*.9); w=s.r.randint(3,7); q=s.box(x,y-1,x+w,y+.9)&m; s.dv(q,s.r.choice([.09,.05,-.06])); s.dv(q&~shift(q,0,1,False),.05)
        s.dv(m&~shift(m,0,1,False),-.10); s.dv(s.box(xl,yb-1,xr,yb),-.08)
    def 裂(s,x,y,n,sd=0,dx=0.):
        r=np.random.RandomState(s.seed*31+sd); p=[(x,y)]
        while p[-1][1]<y+n: p.append((p[-1][0]+r.uniform(-2.6,2.6)+dx,p[-1][1]+r.uniform(2,5)))
        m=s.line(p)&s.M; s.dv(m,-.13); s.C|=m; s.dv(shift(m,1,0,False)&~m,.05)
        if n>16: q=p[len(p)//2]; m=s.line([q,(q[0]+r.choice([-1,1])*r.uniform(3,6),q[1]+4),(q[0]+r.choice([-1,1])*6,q[1]+9)])&s.M; s.dv(m,-.10); s.C|=m
    def 泪(s,x,y,n,w=2,d=.12,k=None):
        """从墙头流下来的一道：白灰淌的，或者雨水冲的。"""
        t=(s.Y-y)/n; c=x+s.ly(12)*3; m=(t>=0)&(t<=1)&(np.abs(s.X-c)<w*(1-t*.75)/1.2)&s.M; s.dv(m,d*(1-t*.5))
        if k: s.K[m]=ID[k]
    def 椽(s,xs,y,r=1.6,out=0):
        """墙里伸出来的木头，正面看是一个个圆头，下面拖一小截影子。"""
        for x in xs:
            m=s.ell(x,y,r,r); s.dv(s.box(x-r,y+r,x+r,y+r+3)&s.M,-.09); s.put(m,'木',.44); s.dv(m&~shift(m,0,1,False),.16); s.dv(s.ell(x+.3,y+.5,.6,.6),-.16)
    def 浮(s,m,d=.05,side=.08,drop=3,top=.09):
        """墙上鼓出来的一块（塔身、门框、扶壁）：朝天的边亮，朝太阳那侧亮，另一侧和下面有影子。"""
        m=m&s.M; s.dv(m,d); sd=s.sunx>(s.X[m].mean() if m.any() else 0); r=m&~shift(m,-1,0,False); l=m&~shift(m,1,0,False); s.dv(m&~shift(m,0,1,False),top); s.dv(r,side if sd else -side); s.dv(l,-side if sd else side); s.C|=(r|l)
        o=np.zeros_like(m); [o.__ior__(shift(m,(-1 if sd else 1)*i,min(i,2),False)) for i in range(1,drop+1)]; q=o&~m; s.dv(q,-.09); return m
    def 镂(s,x0,x1,y0,y1,k=None,step=8):
        """斜砖摆出来的镂空矮墙：连着的人字，风能过。"""
        b=s.box(x0,y0,x1,y1); t=(s.X-x0)%step; h=y1-y0-2; q=b&(np.abs(np.abs(t-step/2)*h*2/step-(s.Y-y0-1))>1.3)&(s.Y>y0+1)&(s.Y<y1-1); f=b&~q; s.put(b,k or '米',s.lit()+.05); s.dv(f&~shift(f,0,1,False),.08); return q
    def 齿(s,x0,x1,y,w=9,h=5,k='粉',base=None):
        """墙头一齿一齿，每个都是手捏的，三级台阶磨圆了。雨水从齿间走。"""
        n=max(1,round((x1-x0)/w)); w=(x1-x0)/n
        for i in range(n):
            c=x0+w*(i+.5)+s.r.uniform(-.5,.5); hh=h+s.r.uniform(-1.2,1); t=np.abs(s.X-c)/(w/2); m=(s.Y>y-hh*np.interp(t,[0,.24,.30,.55,.62,.86],[1,.96,.62,.58,.22,0]))&(s.Y<=y+1)&(t<.86); s.put(m,k,s.lit(base)+.05,False)
    # ---- 窗和门
    def 洞(s,m,depth=1.,k='洞',v=.15,sill=True,lintel=0,wood=.34,reveal=True):
        """在墙上挖一个洞。厚墙：上边和左右有一圈暗的墙厚，窗台接住天光。"""
        ys,xs=np.nonzero(m); 
        if not len(ys): return
        y0,y1,x0,x1=ys.min()+s.y0,ys.max()+s.y0,xs.min()+s.x0,xs.max()+s.x0; o=m.copy(); t=(s.Y-y0)/max(y1-y0,1)
        s.put(m,k,v+.13*t,True,True)
        if reveal and x1-x0>5:
            a=m&~shift(m,0,1,False); b=m&~shift(m,-1,0,False); c=m&~shift(m,1,0,False); sd=s.sunx>(x0+x1)/2; s.K[(b|c)]=ID['红']; s.V[b]=.36 if not sd else .24; s.V[c]=.36 if sd else .24; s.V[a]=.11
        if sill: q=shift(o,0,1,False)&~o&(s.Y>y1); s.dv(q,.20); s.dv(shift(q,0,1,False),-.08)
        if lintel:
            q=s.box(x0-lintel,y0-3,x1+lintel,y0-1); q&=~(s.box(x0-lintel,y0-3,x0-lintel,y0-3)|s.box(x1+lintel,y0-3,x1+lintel,y0-3)); s.put(q,'木',wood+(s.ns(9,1.4)-.5)*.18); s.dv(q&~shift(q,0,1,False),.13); s.dv(shift(q,0,1,False)&~q&~o,-.10)
        return o
    def 拱(s,cx,yb,w,h,sharp=0,flare=None,rd=None):
        """镇上门窗的样子：下宽上窄，两个肩膀用手抹圆。不是拱，也不尖。"""
        rd=(.22 if w<17 else .34) if rd is None else rd; flare=(0 if w<26 else .06) if flare is None else flare; t=np.clip((yb-s.Y)/h,0,1); r=w/2*(1+flare*.5-flare*t); q=max(w*rd,1.5); top=yb-h; d=np.clip(np.abs(s.X-cx)-(r-q),0,q); return (np.abs(s.X-cx)<=r)&(s.Y>top+q-np.sqrt(np.maximum(q*q-d*d,0))-.5)&(s.Y<=yb)
    def 圈(s,m,w=2,d=.20,k='灰',drip=0,under=True):
        """洞外头抹一圈白灰，手抹的，宽窄不一。"""
        a=m.copy(); n=s.ns(6,6); 
        for i in range(w): b=a|shift(a,1,0,False)|shift(a,-1,0,False)|shift(a,0,-1,False)|(shift(a,0,1,False) if under else a); a=b if i<w-1 else a|(b&(n>.30))
        q=a&~m&s.M; s.K[q]=ID[k]; s.V[q]=s.lit()[q]+d+(s.ns(8,5)[q]-.5)*.12; s.C[q]=True; s.dv(shift(q,0,1,False)&~q&~m,-.07)
        if drip:
            ys,xs=np.nonzero(q); y1=ys.max()+s.y0
            for i in range(drip): s.泪(s.r.uniform(xs.min(),xs.max())+s.x0,y1+1,s.r.uniform(5,15),1.4,.10,k)
        return q
    def 三角(s,x,y,n=3,w=4,h=4,gap=(7,7),v=.08):
        """一垛小三角洞：最下面 n 个，一排少一个。"""
        for i in range(n):
            for j in range(n-i):
                cx=x+(j-(n-i-1)/2)*gap[0]+s.r.uniform(-.6,.6); cy=y-i*gap[1]; cx=round(cx); cy=round(cy); m=(s.Y<=cy)&(s.Y>cy-h)&(np.abs(s.X-cx)<=np.floor((s.Y-(cy-h)-.5)*w/h/2+.25)); s.put(m,'洞',v,True,True); s.dv(shift(m,0,1,False)&~m,.13)
    def 罐(s,x,y,r=4,v=.0,broke=False):
        """砌在墙里的罐子，口朝外。"""
        o=s.ell(x,y,r,r*.95); i=s.ell(x,y+.2,r-1.5,r*.95-1.5); b=s.lit()+v
        s.dv(s.ell(x,y+1.4,r+.8,r+.6)&~o,-.10); s.put(o,'陶',b+.05); s.dv(o&(s.Y<y-r*.4),.12); s.dv(o&(s.Y>y+r*.5),-.04)
        if broke: s.put(i,'粉',b-.10); s.dv(i&(s.Y<y),-.08)
        else: s.put(i,'洞',.05,True,True); s.dv(i&(s.Y>y+r*.25),.10)
    def 罐堆(s,x0,y0,x1,y1,n,seed=0,r=(3,5.2)):
        g=np.random.RandomState(s.seed*77+seed); P=[]; k=0
        while len(P)<n and k<900:
            k+=1; q=g.uniform(*r); x,y=g.uniform(x0+q,x1-q),g.uniform(y0+q,y1-q)
            if all(np.hypot(x-a,y-b)>q+c+.6 for a,b,c in P): P.append((x,y,q))
        for x,y,q in P: s.罐(round(x),round(y),round(q*2)/2,g.uniform(-.05,.05),g.rand()<.16)
    def 门(s,cx,yb,w,h,arch=False,k='木',v=.40,lime=0,planks=4,studs=False,ajar=False):
        m=s.拱(cx,yb,w,h) if arch else s.box(cx-w/2+.5,yb-h,cx+w/2-.5,yb)
        s.洞(m,sill=False,lintel=0 if arch else 3)
        if lime: s.圈(m,lime,under=False)
        d=m&shift(m,0,2,False)&shift(m,1,0,False)&shift(m,-1,0,False)
        if ajar: d&=s.X>cx-w*.12
        t=(yb-s.Y)/h; g=s.ns(1.6,14); s.put(d,k,v+.16*np.exp(-(yb-s.Y)/14)-t*.10+(g-.5)*.12)
        for i in range(1,planks): x=round(cx-w/2+w*i/planks); s.dv(d&(np.round(s.X)==x),-.11)
        s.dv(d&(np.round(s.X)==round(cx)),-.08)
        for y in(yb-h*.24,yb-h*.66): q=d&(np.abs(s.Y-round(y))<=1); s.dv(q,.07); s.dv(shift(q,0,1,False)&d&~q,-.08)
        q=s.box(cx+2,yb-h*.45,cx+3,yb-h*.45+2)&d; s.put(q,'釉',.70)
        s.dv(d&(s.Y<yb-h+7),-.09); q=s.box(cx-w/2-2,yb-1,cx+w/2+2,yb); s.put(q&s.M,'米',.70); return m
    def 格窗(s,cx,y0,w,h,k='木',v=.33,arch=2,back=.12,deep=0,glow=0.):
        """窄高的木格窗：上半两个小拱，下半是密格子。竖条都是连着的。"""
        m=s.box(cx-w/2+.5,y0,cx+w/2-.5,y0+h); s.洞(m,v=back,sill=True,lintel=0)
        if glow: s.V[m]+=glow
        fr=m&~(s.box(cx-w/2+2,y0+1,cx+w/2-2,y0+h-1)); s.put(fr,k,v+.07); ym=round(y0+h*.52); s.put(m&(np.abs(s.Y-ym)<1),k,v+.10)
        n=arch; ww=(w-2)/n
        for i in range(n):
            x=cx-w/2+1+ww*(i+.5); a=s.box(x-ww/2,y0+1,x+ww/2,ym-1)&~s.拱(x,ym-1,ww-1.4,ym-y0-3); s.put(a&m,k,v)
        lo=m&(s.Y>ym)&(s.Y<y0+h); xi=np.round(s.X-(cx-w/2)).astype(int); s.put(lo&(xi%3==1),k,v-.02); s.put(lo&(np.round(s.Y)==round((ym+y0+h)/2)),k,v+.02); return m
    def 凸窗(s,xl,xr,y0,y1,k='木',v=.34,tiers=(.0,.40,.74,1.),glow=.0,roof=4,seed=0):
        """挂在墙外的大木格窗：上面小檐，中间两排格子，底下木板裙，靠托脚撑着。"""
        W,Hh=xr-xl,y1-y0; s.dv(s.box(xl-1,y1,xr+5,y1+9)&s.M,-.12); s.dv(s.box(xr,y0,xr+4,y1)&s.M,-.09); s.dv(s.box(xl-3,y0-1,xl-1,y1)&s.M,-.05)
        for x in(xl+4,(xl+xr)/2,xr-4):                          # 托脚：墙里伸出来的木头，加一根斜撑
            q=s.poly([(x-2,y1),(x+2,y1),(x+2,y1+4),(x+1,y1+9),(x-1,y1+9),(x-2,y1+4)]); s.put(q,k,v-.10); s.dv(q&~shift(q,1,0,False),.08)
        b=s.box(xl,y0,xr,y1); s.put(b,k,v+.03+(s.ns(2,12)-.5)*.06)
        ys=[y0+Hh*t for t in tiers]; nc=max(2,round(W/13)); cw=(W-2)/nc
        for r in range(len(ys)-1):
            for c in range(nc):
                x0,x1=round(xl+1+cw*c)+1,round(xl+1+cw*(c+1))-1; a,d=round(ys[r])+2,round(ys[r+1])-2; p=s.box(x0,a,x1,d); xi=np.round(s.X-x0).astype(int); yi=np.round(s.Y-a).astype(int)
                if r==len(ys)-2:                              # 裙板：一块实木，中间凹一格
                    s.put(p,k,v+.05); q=s.box(x0+1,a+1,x1-1,d-1); s.put(q,k,v-.05); s.dv(q&~shift(q,0,1,False),-.06); s.dv(q&~shift(q,0,-1,False),.10); continue
                s.put(p,'洞',.10+glow+(.10*r)); 
                if r==0: q=p&~s.拱((x0+x1)/2,d,x1-x0+1,d-a+1); s.put(q,k,v+.03); g=((xi+yi)%4==0); s.put(p&~q&(np.round(s.Y)==round(a+(d-a)*.55)),k,v); s.put(p&~q&(np.round(s.X)==round((x0+x1)/2)),k,v)
                else: s.put(p&((xi+yi)%4==0),k,v+.02); s.put(p&((xi-yi)%4==0),k,v-.03)
        for y in ys[:-1]: q=s.box(xl,round(y),xr,round(y)+1); s.put(q,k,v+.11); s.dv(shift(q,0,1,False)&~q&b,-.05)
        q=s.box(xl-1,y1-1,xr+1,y1); s.put(q,k,v+.12); q=s.box(xl,y0,xl,y1)|s.box(xr,y0,xr,y1); s.dv(q,.10)
        q=s.poly([(xl-3,y0-1),(xl,y0-roof),(xr,y0-roof),(xr+3,y0-1)]); s.put(q,k,v+.10); s.dv(q&~shift(q,0,1,False),.18); s.dv(shift(q,0,1,False)&~q&b,-.14); s.dv(shift(q,0,2,False)&~q&b,-.10); return b
    # ---- 陶长在房子上
    def 罐排(s,x0,x1,y,rows=2,r=4,hole=.14,k='陶',v=.02,seed=0):
        """罐子一层层横着砌进墙里，罐底朝外，错缝。多半看见圆底，偶尔一只是口。y：最下面一层的中线。"""
        g=np.random.RandomState(s.seed*91+seed)
        for j in range(rows):
            x=x0+r+(j%2)*r; yy=y-j*(r*1.78); 
            while x<=x1-r+.5:
                rr=r-g.choice([0,0,.5]); cx=round(x+g.uniform(-.4,.4)); cy=round(yy+g.uniform(-.5,.5)); o=s.ell(cx,cy,rr,rr-.2); b=s.lit()+v+g.uniform(-.06,.06); kk=k if g.rand()<.8 else g.choice(['红','米','粉']); x+=r*2+.6
                if g.rand()<.05: continue
                d=((s.X-cx)*(.5 if s.sunx>cx else -.5)-(s.Y-cy)*.9)/rr; s.dv(s.ell(cx,cy+1,rr+.8,rr+.5)&~o,-.09); s.put(o,kk,b+.02+.10*d); s.dv(s.ell(cx,cy,rr*.45,rr*.45),-.07)
                if r>=4.4 and g.rand()<hole: i=s.ell(cx,cy,rr-1.7,rr-1.7); s.put(i,'洞',.20,True,True); s.dv(i&(s.Y>cy),.12)
    def 罐墙头(s,x0,x1,y,w=10,h=11,k='陶',seed=0,v=.02):
        """墙头坐着一排罐子当矮墙，高矮胖瘦不一，口朝天。"""
        g=np.random.RandomState(s.seed*93+seed); x=x0+w/2
        while x<x1-w*.3:
            ww=w*g.uniform(.78,1.12); hh=h*g.uniform(.72,1.18); s.缸(round(x),y+2,round(ww),round(hh),k if g.rand()<.72 else g.choice(['红','米','粉']),v+g.uniform(-.05,.05),g.uniform(.5,.72)); x+=ww*.94
        q=s.box(x0,y+1,x1,y+3)&s.M; s.K[q]=ID['粉'] if False else s.K[q]
    def 釉头(s,xl,xr,y,h=6,k='釉',seed=0):
        """墙头压一道上了釉的大瓦，釉在窑里往下流，流到哪算哪。"""
        g=np.random.RandomState(s.seed*95+seed); m=s.box(xl,y,xr,y+h); w=g.uniform(7,10); n=max(1,round((xr-xl)/w)); w=(xr-xl)/n
        for i in range(n):
            a=xl+w*i; q=s.box(a,y,a+w-.5,y+h)&s.M; b=s.lit()+g.uniform(.02,.12); s.put(q,k,b+.10-(s.Y-y)/h*.10); s.dv(q&(np.abs(s.X-(a+w*.30))<.8),.16); s.dv(q&(s.X>a+w-1.4),-.12)
            for _ in range(g.randint(1,3)): c=g.uniform(a+1.5,a+w-1.5); L=g.uniform(3,11); d=(np.abs(s.X-c)<1.6-.5*(s.Y-y-h)/L)&(s.Y>y+h)&(s.Y<y+h+L)&s.M; s.K[d]=ID[k]; s.dv(d,.03); s.C|=d; e=(np.abs(s.X-c)<1.2)&(np.abs(s.Y-(y+h+L))<1.2)&s.M; s.K[e]=ID[k]; s.dv(e,.14); s.C|=e
        s.dv(s.box(xl,y+h+1,xr,y+h+1)&(s.K!=ID[k]),-.10)
    def 坯垛(s,x0,x1,y,rows,seed=0,k='米'):
        """晾到半干的瓦坯，一层横一层错着码，还没烧，所以是灰粉的土色。y：最下面一层的底。最上面盖一张草席。"""
        g=np.random.RandomState(s.seed*83+seed); 
        for j in range(rows):
            b=y-j*4; x=x0+(j%2)*2+g.uniform(0,1.5)
            while x<x1-3: w=min(g.randint(6,9),x1-(j%2)*2-x); q=s.box(x,b-3,x+w-1,b); s.put(q,k if g.rand()<.75 else '粉',s.lit()+g.uniform(-.05,.05)); s.dv(q&(s.Y>b-1),-.12); s.dv(q&(s.Y<b-2),.07); s.dv(q&(s.X>x+w-2),-.08); x+=w+(g.rand()<.3)
        t=y-rows*4; q=s.poly([(x0-2,t),(x1+2,t),(x1+3,t+3),(x1-4,t+4),(x0+6,t+3),(x0-2,t+5)]); s.put(q,'席',s.lit()+.06+(s.ns(2,6)-.5)*.16); return q
    def 跳板(s,x0,y0,x1,y1,seed=0):
        """一块搭着的厚木板，两头搁实。(x0,y0)-(x1,y1) 是踩的那条线。"""
        f=y0+(s.X-x0)*(y1-y0)/(x1-x0); q=(s.X>=x0)&(s.X<=x1)&(s.Y>=np.round(f))&(s.Y<=np.round(f)+2); s.put(q,'木',s.lit()+.04+(s.ns(9,2)-.5)*.14); s.dv(q&(s.Y>=np.round(f)+2),-.10); return q
    def 铺瓦(s,xl,xr,y,seed=0):
        """平顶上铺一层瓦挡太阳，底下垫碎罐子，留着缝走风。y：瓦面，人踩的那一行。墙头要让出 7 格。"""
        g=np.random.RandomState(s.seed*99+seed); x=xl+2
        while x<xr-2:                                          # 垫着的碎罐：矮，暗，躲在瓦底下，隔几格漏一道光
            w=int(g.choice([5,8,13,19,26])); q=s.box(x,y+4,min(x+w,xr-1),y+7); s.put(q,g.choice(['陶','红','粉']),.30+g.uniform(-.03,.05)); s.dv(q&(s.X>x+w-1.5),-.08); x+=w+int(g.choice([2,4,7,11]))
        x=xl
        while x<xr:                                            # 瓦边：长瓦横着排，一片搭着一片，个别翘起来
            w=min(g.randint(11,18),xr-x); w=w if xr-x-w>4 else xr-x; up=g.rand()<.22; e=np.clip((s.X-(x+w-4))/4,0,1)*(1 if up else 0); q=(s.X>=x)&(s.X<x+w)&(s.Y>=y-np.round(e))&(s.Y<=y+3); b=s.lit()+.05+g.uniform(-.04,.06); s.put(q,g.choice(['陶','陶','陶','陶','红','米']),b); s.dv(q&(s.Y>=y+3),-.13); s.dv(q&(s.X>=x+w-1)&(s.Y>y),-.12); s.dv(q&(s.Y==y+1),.05); x+=w
    def 补丁布(s,p,seed=0,v=.46,base='布麻',pats=('布粉','布红','布黄','布白','布粉'),n=7):
        """棚布：一大块旧布，破了就缝一块别的上去。"""
        m=s.布(p,base,v,7); g=np.random.RandomState(s.seed*97+seed); xs=[q[0] for q in p]; ys=[q[1] for q in p]
        for i in range(n): w,h=g.uniform(9,22),g.uniform(7,15); x,y=g.uniform(min(xs),max(xs)-w),g.uniform(min(ys)-2,max(ys)-5); q=m&s.poly([(x,y),(x+w,y+g.uniform(-1.5,1.5)),(x+w+g.uniform(-1,1),y+h),(x,y+h)]); s.K[q]=ID[g.choice(list(pats))]; s.dv(q,g.uniform(-.06,.06)); e=q&~(shift(q,1,0,False)&shift(q,0,1,False)); s.dv(e,-.08)
        return m
    # ---- 屋顶上的
    def 风塔(s,cx,yb,w,yt,head=.40,slots=2,k='粉',base=None,cap=3,see=True,poles=2,neck=True,lip='陶',bat=2.5,seed=0,scoop=0):
        """方塔：下半光身子，上头几道竖长的口子，看得穿；口沿是烧陶的，顶上压一块平帽。scoop：不开口，朝左 -1 或右 1 斜着张一个大口。"""
        hh=yb-yt; m,T=s.墙(cx-w/2,cx+w/2,yt,yb,k,base,(bat,bat),(0,0),.7,1,.8,.06); yh=round(yt+hh*head); s.last=m
        for i in range(poles):                                 # 横插的木棍，两头伸出来
            y=round(yt+hh*(head+.12)+i*9); q=s.box(cx-w/2-3+i,y,cx+w/2+4-i,y); q&=~m|(np.abs(s.X-cx)>w/2-bat-1); s.put(q,'木',.34,True,True)
        if scoop:
            q=s.poly([(cx+scoop*(w/2-1),yt-1),(cx+scoop*(w/2+5),yt+2),(cx+scoop*(w/2+3),yh+2),(cx+scoop*(w/2-3),yh+7),(cx-scoop*(w/2-2),yt+3)]); s.put(q,k,s.lit(base)+.06+(s.ns(8,6)-.5)*.1,False); i=s.poly([(cx+scoop*(w/2),yt+3),(cx+scoop*(w/2+4),yt+4),(cx+scoop*(w/2+2),yh),(cx+scoop*(w/2-2),yh+2)]); s.put(i,'洞',.12)
        else:
            iw=w-2*bat-3; sw=iw/slots; a,b=yt+5,yh
            for i in range(slots):
                x=cx-iw/2+sw*(i+.5); q=s.拱(x,b,max(sw-2,2),b-a,0,0,.2); 
                if lip: r=(shift(q,1,0,False)|shift(q,-1,0,False)|shift(q,0,-1,False)|shift(q,0,1,False)|shift(q,1,1,False)|shift(q,-1,1,False))&~q&s.M; s.put(r,lip,s.lit(base)+.12)
                if see: s.cut(q); z=q&(s.Y>b-(b-a)*.30); s.put(z,'洞',.24,True,True); s.dv(z&~shift(z,0,1,False),.40)      # 里头斜着的隔板，挡住下半截
                else: s.put(q,'洞',.09,True,True)
        q=s.box(cx-w/2+bat-2,yt-1,cx+w/2-bat+2,yt+cap-1); s.put(q,k,s.lit(base)+.05); s.dv(s.box(cx-w/2+bat-1,yt+cap,cx+w/2-bat+1,yt+cap)&s.M,-.12)
        if neck: q=s.box(cx-w/2+1,yh+3,cx+w/2-1,yh+4)&s.M; s.dv(q,.08); s.dv(shift(q,0,2,False)&~q&s.M,-.08)
        return m
    def 陶管(s,x,yb,h,w=5,bend=0,v=0.,k='陶'):
        """墙头插的陶管。bend：-1/1 弯头朝左/右张着口；0 直的，口上一圈厚边。"""
        yt=yb-h; b=s.lit()+v; m=s.box(x-w/2+.5,yt,x+w/2-.5,yb); t=(s.X-x)/(w/2); sd=1 if s.sunx>x else -1; vv=b+.10*t*sd; s.put(m,k,vv)
        for y in range(int(yb-9),int(yt+4),-9): q=s.box(x-w/2,y,x+w/2,y+1); s.put(q,k,vv+.08); s.dv(shift(q,0,2,False)&m&~q,-.08)
        if bend: q=s.poly([(x-w/2,yt+3),(x-w/2,yt-1),(x,yt-4),(x+bend*(w/2+4),yt-5),(x+bend*(w/2+4),yt+2),(x+w/2,yt+4)] if bend>0 else [(x+w/2,yt+3),(x+w/2,yt-1),(x,yt-4),(x-w/2-4,yt-5),(x-w/2-4,yt+2),(x-w/2,yt+4)]); s.put(q,k,b+.06); i=s.box(*(sorted((x+bend*(w/2+3),x+bend*(w/2+5)))[0],yt-5,sorted((x+bend*(w/2+3),x+bend*(w/2+5)))[1],yt+2)); s.put(i,k,b+.20); s.put(s.box(x+bend*(w/2+4)-.5,yt-3,x+bend*(w/2+4)+.5,yt),'洞',.06)
        else: q=s.box(x-w/2-1,yt-2,x+w/2+1,yt+0); s.put(q,k,b+.12); s.dv(shift(q,0,1,False)&m&~q,-.12)
        s.dv(s.box(x-w/2,yb,x+w/2+1,yb+1)&s.M,-.10)
    def 拱顶(s,cx,yb,rx,ry,k='米',base=None,hole=True):
        m=(((s.X-cx)/rx)**2+((yb-s.Y)/ry)**2<=1)&(s.Y<=yb); sd=1 if s.sunx>cx else -1; v=s.lit(base)+.10*sd*(s.X-cx)/rx+.08*(yb-s.Y)/ry+(s.fb(16,8)-.5)*.14; s.put(m,k,v,False)
        if hole: q=s.box(cx-2,yb-ry-3,cx+2,yb-ry+1); s.put(q,'陶',.55)
        return m
    def 缸(s,x,yb,w,h,k='陶',v=.0,neck=.62):
        """水缸：肩宽底窄，口上一圈边。"""
        t=(yb-s.Y)/h; hw=w/2*np.interp(t,[0,.15,.62,.84,.92,1],[.55,.72,1.,.80,neck,neck+.08]); m=(t>=0)&(t<=1)&(np.abs(s.X-x)<=hw); sd=1 if s.sunx>x else -1
        s.put(m,k,s.lit()+v+.14*sd*(s.X-x)/(w/2)+(s.ns(7,3)-.5)*.10); s.dv(m&(t>.90),.10); s.dv(m&(np.abs(t-.86)<.04),-.12); return m
    def 布(s,p,k='布白',v=.72,fold=5,strip=None,hem=True):
        """透着光的布。p：多边形；strip=(料,宽,间)：横条或竖条。"""
        m=s.poly(p); xs=np.nonzero(m.any(0))[0]; s.put(m,k,v+(s.ns(fold,40)-.5)*.42+(s.ns(fold*3,14)-.5)*.14,True,True)
        if strip: kk,ww,gg,ax=strip; q=m&(((s.X-min(q_[0] for q_ in p) if ax=='x' else s.Y-min(q_[1] for q_ in p))%(ww+gg))<ww); s.K[q]=ID[kk]; s.V[q]-=.10
        if hem: s.dv(m&~shift(m,0,-1,False),-.12)
        return m
    def 棚(s,p,k='席',v=.62,rib=7,sag=0,edge_=True):
        """草席棚：竖着的一根根苇子，边上毛。"""
        m=s.poly(p); m&=~((s.ns(1.4,30)>.72)&~shift(m,0,-2,False)); s.put(m,k,v+(s.ns(1.6,22)-.5)*.24+(s.ns(16,8)-.5)*.14,True,True); x0=min(q[0] for q in p); s.dv(m&(np.abs((s.X-x0)%rib)<.6),-.14); return m
    def 杆(s,p,k='木',v=.32,w=1): m=s.line(p,w); s.put(m,k,v,True,True); return m
    def 叶(s,x,y,rx,ry,k='叶',v=.42,seed=0,dens=.46):
        g=np.random.RandomState(s.seed*13+seed); n=noise(s.w,s.h,3.2,2.6,s.seed*13+seed); m=(((s.X-x)/rx)**2+((s.Y-y)/ry)**2+(n-.5)*1.3<=1); s.put(m,k,v+(noise(s.w,s.h,2.4,2,s.seed+seed+9)-.5)*.34+(y-s.Y)/ry*.10,True,True); return m
    # ---- 上色
    def 出(s,rim=True,shade=False):
        i=tone(np.clip(s.V,0,.999),NN); f=i.copy(); g=s.M&~s.C
        for _ in range(2):
            for dx,dy in((1,0),(-1,0),(0,1),(0,-1)): z=~g&shift(g,dx,dy,False); f[z]=shift(f,dx,dy)[z]; g|=z
        i=np.where(s.M&~s.C,clean(f,2),i); o=np.zeros((s.h,s.w,4),np.uint8); o[...,:3]=PAL[s.K,i]; o[...,3]=255; o[~s.M]=0
        if rim:
            m=s.M; t=m&~shift(m,0,1,False); cov=np.zeros_like(m)
            for d in range(2,17): cov|=shift(m,0,d,False)
            thin=t&~shift(m,0,-2,False); fl=t&long_(t)&~cov&~thin&~s.N; wk=t&~fl&~cov&~s.N; o[wk,:3]=lift_(o[wk,:3]); o[fl,:3]=RIM2 if shade else RIM; t2=shift(fl,0,1,False)&m&~fl; o[t2,:3]=lab2rgb(rgb2lab(o[t2,:3])*(.75 if shade else .45)+rgb2lab(np.array(RIM2)[None])*(.25 if shade else .55))
        return o
    @property
    def at(s): return s.x0,s.y0
    def img(s,**k): return s.出(**k),s.x0,s.y0
