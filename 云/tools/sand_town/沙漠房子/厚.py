"""细画用的：在 土.py 的「屋」上加厚度。光从左上来。墙有凸有凹，凸的往右下投影子；窗洞看得见墙厚；画完能拆成 屋身 / 室内 / 前墙 / 窗 / 挡光 几张。
坐标还是镇子坐标。画法说明见 _design/沙漠民居.md。"""
from 土 import *
from 房 import 抹白,白边
import 土 as _土                                                                    # 细画的木头和席子往红褐拉，暗的地方不许发绿
PAL[ID['木']]=_土._r((.15,.034,12),(.20,.042,20),(.27,.052,28),(.36,.056,35),(.46,.056,43),(.57,.054,52),(.69,.050,62),(.82,.042,72)); PAL[ID['席']]=_土._r((.18,.040,16),(.27,.054,25),(.38,.066,36),(.49,.072,47),(.61,.074,59),(.72,.074,71),(.83,.064,78),(.93,.044,84)); PAL[ID['米']]=_土._r((.18,.040,18),(.27,.052,26),(.38,.064,34),(.49,.072,42),(.60,.073,50),(.71,.066,60),(.81,.056,70),(.91,.040,80)); PAL[ID['粉']]=_土._r((.17,.045,20),(.25,.060,26),(.35,.070,30),(.46,.076,34),(.57,.075,39),(.68,.070,46),(.79,.060,56),(.90,.045,70)); PAL[ID['红']]=_土._r((.16,.050,20),(.23,.070,25),(.32,.088,30),(.42,.102,34),(.52,.106,38),(.62,.100,43),(.73,.085,51),(.86,.058,64)); PAL[ID['洞']]=_土._r((.135,.036,20),(.16,.042,22),(.19,.050,24),(.23,.060,27),(.31,.080,32),(.43,.105,38),(.60,.120,52),(.82,.095,72)); PAL[ID['叶']]=_土._r((.17,.030,50),(.23,.040,70),(.30,.050,90),(.38,.058,100),(.47,.066,104),(.57,.072,102),(.70,.072,98),(.86,.060,92))
class 厚(屋):
    def __init__(s,x0,y0,x1,y1,seed,base=.42,bounce=.20,reach=40,foot=400): super().__init__(x0,y0,x1,y1,foot,-900,seed=seed,bounce=bounce,reach=reach,base=base); s.W=np.zeros_like(s.M); s.框=[]
    # ---- 影子和面
    def 投(s,m,w=6,d=.10,k=.8,on=None):
        """m 往右下投一片影子，落在已经画好的墙上。先投影子，再画 m。"""
        o=np.zeros_like(m)
        for i in range(1,w+1): o|=shift(m,i,round(i*k),False)
        o&=~m; o=o if on is None else o&on; s.dv(o,-d); s.dv(o&shift(o,-2,-2,False),-d*.35); return o
    def 体(s,xl,xr,yt,yb,k,sh=0,dark=.10,**kw):
        """一块凸出来的墙。sh：往右投多宽的影子。右边三分之一背光，左边一条迎光，交界是歪的。"""
        if sh: q=s.box(xl+3,yt+3,xr-1,yb); s.投(q,sh,.13)
        m,T=s.墙(xl,xr,yt,yb,k,**kw); w=xr-xl; e=xr-min(w*.30,26)+s.ly(34)*16+s.ly(11)*5+(s.Y-yt)*.05
        s.dv(m&(s.X>e),-dark*.55); s.dv(m&(s.X>e+min(w*.14,11)),-dark*.45); s.dv(m&(s.X<xl+3+min(w*.05,5)+s.ly(18)*5),.055); return m,T
    def 檐影(s,x0,x1,y,n=5,d=.13):
        """屋檐、棚子、木板底下的影子：下沿不齐，越往下越淡。"""
        e=y+n+s.lx(15)*4+s.lx(5)*1.6; q=s.box(x0,y,x1,y+n+5)&s.M; s.dv(q&(s.Y<e[None]),-d); s.dv(q&(s.Y<e[None]-n*.5),-d*.4)
    def 平台(s,x0,x1,y,h=3,k='米',v=.10):
        """伸出墙面的一道窄台：顶上亮，底下一道影子。"""
        q=s.box(x0,y,x1,y+h-1); s.投(q,4,.12); s.put(q,k,s.lit()+v+(s.ns(8,2)-.5)*.10); s.dv(q&(s.Y>y+h-1.5),-.13); s.dv(q&(s.Y==y),.10); s.dv(q&(s.X>x1-1.5),-.08)
    # ---- 窗门：墙有多厚，从洞里看得出来
    def 窗(s,m,t=3,lit=.0,sill=True,k='粉',frame=None,bars=0,out=1):
        """厚墙上的洞。t 墙厚：上沿和左边墙厚是暗的，右边墙厚照得到光，窗台接着天光。里头才是窗。"""
        ys,xs=np.nonzero(m); y0,y1,x0,x1=ys.min()+s.y0,ys.max()+s.y0,xs.min()+s.x0,xs.max()+s.x0
        s.put(m,k,.30,True,True); r=m&~shift(m,-t,0,False); s.V[r]=.50; s.dv(r&(s.Y<y0+t+3),-.14); a=m&~shift(m,0,t,False)&(s.Y<(y0+y1)/2); s.V[a]=.17; l=m&~shift(m,max(t-2,1),0,False); s.V[l]=.20
        g=shift(m,max(t-2,1),t,False)&shift(m,-t,0,False)&m; g&=~s.box(x0,y1-1,x1,y1) if sill else True
        s.put(g,'洞',.14+lit+.10*(s.Y-y0)/max(y1-y0,1),True,True); s.W|=g; s.框.append([int(x0),int(y0),int(x1-x0+1),int(y1-y0+1)])
        if frame:
            f=g&~(shift(g,1,0,False)&shift(g,-1,0,False)&shift(g,0,1,False)); s.put(f,'木',.36); s.dv(f&~shift(g,-1,0,False),.12)
            cx=round((x0+x1+1-(t-max(t-2,1)))/2); q=g&(np.round(s.X)==cx); s.put(q,'木',.38); q=g&(np.round(s.Y)==round((y0+y1)/2)+1); s.put(q,'木',.35)
        for i in range(bars): x=round(x0+t+(x1-x0-2*t)*(i+1)/(bars+1)); q=g&(np.round(s.X)==x); s.put(q,'木',.33); s.dv(q&(s.Y>y1-6),.08)
        if sill: s.平台(x0-out,x1+out+1,y1,3,k='米',v=.13)
        return g
    def 过梁(s,x0,x1,y,h=3,v=.36):
        q=s.box(x0,y,x1,y+h-1)&~s.box(x0,y,x0,y); s.投(q,3,.12); s.put(q,'木',v+(s.ns(11,1.5)-.5)*.16); s.dv(q&(s.Y==y),.14); s.dv(q&(s.Y>y+h-1.5),-.08); s.dv(q&(s.X<x0+1.5),.05)
    def 木门(s,cx,yb,w,h,k='木',v=.40,ajar=0,seed=0,t=4,plank=5):
        """门退在墙里头。ajar：开了多宽一条缝，缝里是屋里的黑。"""
        g=np.random.RandomState(s.seed*61+seed); m=s.拱(cx,yb,w,h,rd=.20); s.put(m,'粉',.27,True,True); r=m&~shift(m,-t,0,False); s.V[r]=.50; s.dv(r&(s.Y<yb-h+9),-.16); s.V[m&~shift(m,0,t+1,False)]=.15; s.V[m&~shift(m,1,0,False)]=.18
        d=shift(m,1,t+1,False)&shift(m,-t,0,False)&m; x0,x1=cx-w/2+1,cx+w/2-t; n=max(3,round((x1-x0)/plank)); s.put(d,'洞',.09,True,True); x=x0+ajar
        for i in range(n):
            ww=(x1-x0-ajar)/n; q=d&(s.X>=x)&(s.X<x+ww); s.put(q,k,v+g.uniform(-.05,.06)+(s.ns(1.5,13)-.5)*.13+.10*np.exp(-(yb-s.Y)/12)); s.dv(q&(s.X<x+1),.06); s.dv(q&(s.X>=x+ww-1),-.11); x+=ww
        for y in(yb-h*.26,yb-h*.62): q=d&(np.abs(s.Y-round(y))<=1)&(s.X>=x0+ajar); s.dv(q,.08); s.dv(shift(q,0,1,False)&d&~q,-.09)
        s.dv(d&(s.Y<yb-h+t+7),-.08); q=s.box(x1-4,yb-h*.46,x1-3,yb-h*.46+3)&d; s.put(q,'釉',.62)
        q=s.box(cx-w/2-3,yb-2,cx+w/2+3,yb); s.put(q,'米',s.lit()+.06); s.dv(q&(s.Y==yb-2),.12); s.dv(q&(s.Y>yb-1),-.10); return d
    def 百叶(s,x,y0,y1,w=6,k='木',v=.44,dr=1,seed=0):
        """推开贴在墙上的木窗板：几块竖板，一头旧得翘起来，底下有影子。"""
        g=np.random.RandomState(s.seed*67+seed); q=s.poly([(x,y0+g.randint(0,2)),(x+w-1,y0),(x+w-1,y1),(x,y1+g.randint(0,2))]); s.投(q,3,.13); s.put(q,k,v+(s.ns(2,11)-.5)*.16); s.dv(q&(np.round(s.X)==x+w//2),-.12)
        for y in(y0+3,y1-3): s.dv(q&(np.round(s.Y)==y),.10); s.dv(q&(np.round(s.Y)==y+1),-.08)
        s.dv(q&(s.X<x+1),.08); s.dv(q&(s.X>x+w-2),-.07)
    # ---- 墙上长出来的东西
    def 水口(s,x,y,L=6,wet=26):
        """平顶排水的陶槽，朝外伸着，底下墙上冲出一道浅印。"""
        s.泪(x+1,y+4,wet,3,-.07); s.泪(x+3,y+5,wet*.6,1.6,.06); q=s.box(x-2,y,x+3,y+3); s.投(q,L,.15); s.put(q,'陶',.50); s.dv(q&(s.Y==y),.16); s.put(s.box(x-1,y+1,x+2,y+2),'洞',.10); s.dv(s.box(x+3,y,x+3,y+3),-.12)
    def 椽头(s,xs,y,r=2,L=5):
        for x in xs: q=s.ell(x+.5,y+.5,r,r); s.投(q,L,.12); s.put(q,'木',.45); s.dv(q&(s.Y<y),.12); s.dv(q&(s.X>x+1),-.10)
    def 露砖(s,x0,y0,x1,y1,n,seed=0,k='陶'):
        """泥皮掉了一块，露出里头的坏砖。掉的地方有一道边，砖只露几块。"""
        g=np.random.RandomState(s.seed*71+seed); X,Y=s.X,s.Y; w,hh=x1-x0,y1-y0; d=np.full(s.M.shape,9.)
        for i in range(4): cx,cy=x0+w*g.uniform(.2,.8),y0+hh*g.uniform(.15,.85); d=np.minimum(d,(np.abs(X-cx)/(w*g.uniform(.24,.42)))**1.7+(np.abs(Y-cy)/(hh*g.uniform(.20,.38)))**1.7)
        z=(d+(s.ns(6,4)-.5)*1.5+(s.ns(2.5,2)-.5)*.6<1)&s.M&~np.isin(s.K,[ID['洞'],ID['木'],ID['席']]); s.dv(z,-.045); s.dv(z&~shift(z,0,1,False),-.07); s.dv(z&~shift(z,1,0,False),-.04); s.dv(z&~shift(z,0,-1,False),.09); s.C|=z
        for j in range(int(hh/4)+1):                                 # 砖一层一层的，只露六成，缝不画
            x=x0-g.uniform(0,7)
            while x<x1:
                q_=g.randint(5,10); q=s.box(x,y0+j*4,x+q_-2,y0+j*4+2)&z; x+=q_
                if g.rand()<.6: s.K[q]=ID[k if g.rand()<.6 else '红']; s.dv(q,g.uniform(.03,.09)); s.dv(q&(Y>=y0+j*4+2),-.06)
    def 泥檐(s,x0,x1,y,n=6,seed=0,k='黄'):
        """穷人家的平顶：草泥一层层糊上去，边上厚厚一道，露着草梗，下沿不齐。y 是人踩的那一行。"""
        s.檐影(x0+3,x1-3,y+n,4,.12); e=y+n+s.lx(17)*4+s.lx(5)*2; q=(s.X>=x0+s.ly(3)*2)&(s.X<=x1+s.ly(3)*2)&(s.Y>=y)&(s.Y<=e[None]); s.put(q,k,s.lit()+.05+(s.ns(12,2)-.5)*.16); s.dv(q&(s.Y==y),.10); s.dv(q&~shift(q,0,-1,False),-.13); z=q&(s.ns(3,1.2)>.80); s.K[z]=ID['席']; s.dv(z,.08)
    def 撑墙(s,p,k,seed=0,base=None):
        """墙脚外头加的斜撑：p 是从上到下的外沿 [(x,y),…]，里侧贴着墙。"""
        q=s.poly(p); s.投(q,5,.10); s.put(q,k,s.lit(base)+(s.ns(4,40)-.5)*.10+(s.ns(13,3)-.5)*.07,False); xs=[a for a,_ in p]; w=max(xs)-min(xs); e=max(xs)-w*.45+s.ly(20)*6; s.dv(q&(s.X>e),-.09); s.dv(q&~shift(q,1,0,False),.07); s.dv(q&~shift(q,0,1,False),.10)
    def 土根(s,xl,xr,seed=0,n=9,yb=401):
        """墙脚：冲下来的土堆成高高低低的坡，压住墙脚那条直线，中间有石头、碎陶、草。"""
        g=np.random.RandomState(s.seed*73+seed); xs=s.X[0]; out_=np.clip(np.maximum(xl-xs,xs-xr),0,99); e=yb-np.clip((line1(s.w,19,s.seed*5+seed)-.40)*13,0,6)-np.clip(3.2-np.minimum(np.abs(xs-xl),np.abs(xs-xr))*.3,0,3)-out_*0+out_*.55; m=(s.Y>=e[None])&(s.Y<=yb)&(s.X>=xl-5-s.ly(5)*4)&(s.X<=xr+6+s.ly(5)*5); s.put(m,'黄',s.lit()-.07+(s.ns(9,2)-.5)*.18,False,True); s.dv(m&~shift(m,0,1,False),.08); s.dv(m&(s.Y>=yb),-.12)
        for i in range(n):
            x=g.uniform(xl-4,xr+4); w=g.randint(3,8); h=g.randint(2,5); q=((s.X-x)/(w/2+.3))**2+((s.Y-yb)/h)**2<=1; q&=s.Y<=yb; k=g.choice(['陶','红','米','灰']); b=.46+g.uniform(-.05,.05); s.put(q,k,b,True,True); s.dv(q&~shift(q,0,1,False),.16); s.dv(q&(s.X>x+w*.18),-.10)
    def 草(s,x,y,n=7,h=8,seed=0,dry=.35):
        g=np.random.RandomState(s.seed*79+seed)
        for i in range(n): dx=g.uniform(-6,6); L=g.uniform(h*.45,h); s.杆([(x+dx*.35,y),(x+dx*.7,y-L*.6),(x+dx*1.1,y-L)],'叶' if g.rand()>dry else '席',g.uniform(.30,.52))
    def 斜棚(s,x0,x1,y,h=7,drop=0,k='席',v=.50,seed=0,sh=12):
        """从墙上伸出来的席子棚，正面看是一条厚厚的帘子：上沿搭在横杆上，下沿一缕缕长短不齐，底下的墙一大片影子。"""
        s.檐影(x0+2,x1+1,y+h-2,sh,.15); s.檐影(x1+1,x1+4,y+h+1,max(sh-6,1),.08); xs=s.X[0]; f=y+(xs-x0)*drop/(x1-x0); low=f+h+s.lx(6)*5+s.lx(2.2)*3; m=(s.X>=x0)&(s.X<=x1)&(s.Y>=np.round(f)[None])&(s.Y<=low[None]); t=(s.Y-f[None])/h
        s.put(m,k,v+.16*(1-t)+(s.ns(1.7,16)-.5)*.22+(s.ns(13,9)-.5)*.16,True); s.dv(m&(s.X>x1-(x1-x0)*.25+s.ly(6)*6),-.09); q=m&(np.abs(t-.42+(s.lx(30)*.3)[None])<.09); s.dv(q,-.12); s.dv(m&~shift(m,0,-1,False),-.10); s.杆([(x0-2,round(f[int(max(x0-s.x0,0))])),(x1+2,round(f[int(min(x1-s.x0,s.w-1))]))],v=.42); return m
    def 瓦檐(s,x0,x1,y,sh=10,seed=0):
        """墙上伸出来的一溜瓦，正面看是一排瓦口，一片压一片，底下几根木头挑着。"""
        g=np.random.RandomState(s.seed*87+seed); s.檐影(x0+1,x1-2,y+5,sh,.15); x=x0+5
        while x<x1-3: q=s.poly([(x-1,y+5),(x+2,y+5),(x+2,y+8),(x,y+11),(x-1,y+9)]); s.投(q,3,.08); s.put(q,'木',.34); s.dv(q&(s.X<x),.10); x+=g.uniform(13,20)
        x=x0
        while x<x1:
            w=g.randint(6,9); dy=g.choice([0,0,0,1]); c=x+w/2; q=(s.X>=x)&(s.X<min(x+w,x1))&(s.Y>=y+dy)&(s.Y<=y+4+dy+np.round(1.6*(1-((s.X-c)/(w/2))**2))); s.put(q,g.choice(['陶','陶','陶','红','米']),s.lit()+.04+g.uniform(-.05,.06)); s.dv(q&(s.Y<=y+dy),.12); s.dv(q&(s.X>=x+w-1),-.13); s.dv(q&(s.X<x+1),.05); s.dv(q&~shift(q,0,-1,False),-.11); x+=w
    # ---- 拆开
    def 拆(s,rooms,口=(),rim=True):
        """rooms 房间框（镇子坐标，含边）。口：前墙上要透明的洞（遮罩）。返回 屋身、前墙、窗、挡光 四张，同一块画布。"""
        full=s.出(shade=True,rim=rim); full=np.array(full); r=np.zeros_like(s.M)
        for x0,y0,x1,y1 in rooms: r|=s.box(x0,y0,x1,y1)
        o=np.zeros_like(s.M)
        for m in 口: o|=m
        body=full.copy(); body[r]=0; front=full.copy(); front[~r]=0; front[o]=0; win=np.zeros_like(full); g=s.W&(s.K==ID['洞'])&r&~o; win[g]=(255,255,255,255); block=np.zeros_like(full); block[(full[...,3]>0)|o]=(255,255,255,255)
        return dict(屋身=body,前墙=front,窗=win,挡光=block,_整=np.where(o[...,None],0,full).astype(np.uint8))
# ---------------------------------------------------------------- 屋里
class 里(厚):
    """屋里：一间间画。底子很暗，光只从一处来。"""
    def __init__(s,rooms,seed,box,base=.20,k='粉',v0=.33,补=False,foot=400):
        super().__init__(*box,seed,base=base,bounce=.05,reach=22,foot=foot); s.rooms=rooms; s.补=补; X,Y=s.X,s.Y
        for x0,y0,x1,y1 in rooms:
            m=s.box(x0,y0,x1,y1); w=x1-x0; v=v0+(s.fb(70,34)-.5)*.17+(s.ns(13,2.6)-.5)*.085+(s.ns(5,40)-.5)*.055; e=np.minimum(X-x0,x1-X); v=v-.11*np.clip(1-(e+s.ly(14)*7)/15,0,1)-.13*np.clip(1-(Y-y0+(s.lx(20)*8)[None])/17,0,1)+.05*np.clip(1-(y1-Y)/26,0,1); s.put(m,k,np.floor(v*28)/28,False,True)
            for i in range(int(w*(y1-y0)/650)): cx,cy=s.r.uniform(x0+12,x1-12),s.r.uniform(y0+14,y1-6); z=(((X-cx)/s.r.uniform(7,16))**2+((Y-cy)/s.r.uniform(3,8))**2+(s.ns(8,5)-.5)*.8<1)&m; s.dv(z,s.r.choice([.035,-.03])); s.dv(z&~shift(z,0,-1,False),-.04)
    def 梁(s,x0,x1,y,step=17,seed=0):
        g=np.random.RandomState(s.seed*41+seed); q=s.box(x0,y,x1,y+3); s.put(q,'木',.22+(s.ns(14,1.5)-.5)*.09); s.dv(q&(s.Y>y+2),.05); x=x0+g.uniform(5,12)
        while x<x1-5: r=s.ell(x,y+5,2.4,2.4); s.put(r,'木',.27); s.dv(r&(s.X>x),-.05); s.dv(s.box(x-2,y+8,x+4,y+10)&~r,-.05); x+=step*g.uniform(.75,1.25)
    def 龛(s,cx,yb,w,h,items=(),t=3):
        """墙上挖进去的一格：上沿和左边暗，右边墙厚亮一点，里头搁东西。"""
        m=s.拱(cx,yb,w,h,rd=.3); s.dv(m,-.085); s.dv(m&~shift(m,0,t,False),-.05); s.dv(m&~shift(m,-t,0,False),.15); q=shift(m,0,1,False)&~m&(s.Y>yb); s.dv(q,.12); s.dv(shift(q,0,1,False),-.04); x=cx-w/2+3
        for a,b,k in items: s.罐子(x+a/2,yb,a,b,k,.34); x+=a+2
    def 吊板(s,x0,x1,y,yt,items,v=.36):
        """两根绳吊着的板，上面晾东西。"""
        for x in(x0+3,x1-3): s.杆([(x,yt),(x,y)],v=.27)
        q=s.box(x0,y,x1,y+1); s.put(q,'木',v); s.dv(q&(s.Y==y),.08); x=x0+5
        for a,b,k in items: s.罐子(x+a/2,y-1,a,b,k,v+.02,neck=.9); x+=a+3
    def 柱(s,x,y0,y1,w=6,v=.33):
        """没削直的树干，顶着梁，顶上一块垫木。"""
        c=x+s.ly(26)*4; m=(np.abs(s.X-c)<=w/2+s.ly(9)*1.2)&(s.Y>=y0)&(s.Y<=y1); s.投(m,4,.07); s.put(m,'木',v+(s.ns(1.6,20)-.5)*.12); s.dv(m&(s.X<c-w*.2),.07); s.dv(m&(s.X>c+w*.2),-.08); q=s.box(x-w,y0,x+w,y0+3); s.put(q,'木',v+.03); s.dv(q&(s.Y==y0+3),-.08)
    def 架(s,x0,x1,y,items,seed=0,v=.33):
        """一层板，上面摆东西。items：(宽,高,料) 依次摆。"""
        g=np.random.RandomState(s.seed*43+seed); s.dv(s.box(x0+1,y+2,x1+3,y+6),-.06); q=s.box(x0,y,x1,y+1); s.put(q,'木',v+.03); s.dv(q&(s.Y==y),.09); x=x0+3
        for w,h,k in items:
            if x+w>x1-1: break
            s.罐子(x+w/2,y-1,w,h,k,v+g.uniform(-.04,.05),g.uniform(.45,.8)); x+=w+g.randint(1,6)
        for x in(x0+4,x1-5): q=s.poly([(x,y+2),(x+3,y+2),(x,y+6)]); s.put(q,'木',v-.06)
    def 罐子(s,x,yb,w,h,k='陶',v=.33,neck=.6,ding=True):
        t=(yb+.5-s.Y)/h; hw=w/2*np.interp(t,[0,.15,.60,.84,.92,1],[.55,.74,1.,.78,neck,neck+.08]); m=(t>=0)&(t<=1)&(np.abs(s.X-x)<=hw); s.投(m,2,.06); s.put(m,k,v-.13*(s.X-x)/(w/2)+(s.ns(6,3)-.5)*.06,True,True); s.dv(m&~shift(m,0,1,False),.10); s.dv(m&(np.abs(t-.88)<.05),-.08)
        if ding and s.补 and w>7: s.line_((x-w*.2,yb-h*.7),(x+w*.12,yb-h*.25),m)
        return m
    def line_(s,a,b,m):                                                       # 补过的缝：一道浅色的釉
        q=s.line([a,((a[0]+b[0])/2+1.5,(a[1]+b[1])/2-1),b])&m; s.K[q]=ID['米']; s.dv(q,.17)
    def 铺(s,x0,x1,y,k='布红',seed=0,ft=400):
        """一张矮床：木架、卷起来的枕头、垂到边外的毯子。"""
        s.dv(s.box(x0+2,y+5,x1,ft)&s.M,-.09); q=s.box(x0,y+3,x1,y+5); s.put(q,'木',.32); s.dv(q&(s.Y==y+3),.08)
        for x in(x0+1,x1-3): z=s.box(x,y+4,x+2,ft); s.put(z,'木',.27)
        q=s.poly([(x0,y),(x0+9,y-2),(x1,y-1),(x1+1,y+3),(x0,y+3)]); s.put(q,'布麻',.36); p=s.ell(x0+6,y-2,6,3.2); s.put(p,'布麻',.34); s.dv(p&(s.Y>y-2),-.10)
        b=s.poly([(x0+14,y-3),(x1-5,y-2),(x1+1,y),(x1+1,y+5),(x1-6,y+9),(x1-15,y+6),(x0+19,y+7),(x0+13,y+3)]); s.put(b,k,.34+(s.ns(5,30)-.5)*.18); s.dv(b&(((s.X-x0)+(s.Y-y)*.6)%9<3),.13); s.dv(b&~shift(b,0,1,False),.10); s.dv(b&~shift(b,0,-1,False),-.08)
    def 光(s,p,y1,w,k=.52,dim=1.,bars=(),land=True,hit=.30):
        """天光从 (p[0]，p[1]) 那个口子斜着下来，每往下 1 往右 .52。照到的东西和墙亮起来，落地一片碎光斑。只记下来，出图时再加亮。"""
        c=p[0]+(s.Y-p[1])*k; yy=np.clip(s.Y,p[1],y1); d=np.hypot(s.X-(p[0]+(yy-p[1])*k),s.Y-yy)+s.ns(16,9)*9; w0=np.exp(-d/30)*(.35+.65*(yy-p[1])/max(y1-p[1],1)); s.dv(s.M&~s.C,np.floor(w0*dim*.13*30)/30); s.dv(s.M&s.C,np.floor(w0*dim*.09*30)/30)      # 光柱附近的墙和东西跟着亮一点，越近地越亮
        r=s.Y>=p[1]; z=(np.abs(s.X-c)<=w/2)&r&(s.Y<=y1)&s.M
        for a,b in bars: z&=~((s.X-c>=a)&(s.X-c<b))
        s.束=getattr(s,'束',[])+[(z,z&(np.abs(s.X-c+w*.12)<=w*.22),dim)]; q=z&s.C&(s.K!=ID['木']); s.dv(q,hit*dim); s.dv(z&~q,.05*dim); e=q&~shift(q,0,1,False); s.dv(e,.18*dim)
        if land: cx=p[0]+(y1-p[1])*k; f=(((s.X-cx)/(w*.95))**2+((s.Y-y1-.5)/3.4)**2+(s.ns(7,2)-.5)*.9<1)&(s.Y<=y1+1)&s.M; s.put(f,'布黄',.80,True,True); f2=f&(((s.X-cx)/(w*.55))**2+((s.Y-y1-.5)/2.3)**2<1); s.put(f2,'布白',.90,True,True)
    def 出里(s,dust=True):
        q=s.M&s.C&(s.K!=ID['洞'])&(s.V<.5); s.V[q]+=.035                                   # 光柱以外的东西也要看得清
        a=s.出(rim=False,shade=True).astype(int); g=np.random.RandomState(s.seed*17)
        for z,c,d in getattr(s,'束',[]):
            lum=a[...,:3].mean(-1); u=np.clip((235-lum)/150,0,1)*d; a[...,:3]+=(z*u)[...,None].repeat(3,2).__mul__(np.array([40,29,16])).astype(int); a[...,:3]+=((z&c)*u)[...,None].repeat(3,2).__mul__(np.array([26,19,10])).astype(int)
            ys,xs=np.nonzero(z)
            if dust and len(ys):
                for i in g.choice(len(ys),min(max(8,len(ys)//75),46),replace=False): a[ys[i],xs[i],:3]+=np.array([46,36,24])
        a[...,:3]=np.clip(a[...,:3],0,255); return a.astype(np.uint8)
