# 废钱星球 · 第一段（空码头 → 第一栋钱砌的房子）的布局数据和分层色块。改布局只改这里，再跑 出图.py。
# 坐标 = 主层像素。整段 3360×440，屏幕 480×270，人站在屏幕 (200,203)。
import os, sys, math, random, json
import numpy as np
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); YUN=os.path.abspath(HERE+"/../../../..")
sys.path.insert(0,"/Users/jiamulin/Desktop/程序programs/AI Oscar")
from oscarkit.palette import oklab_to_srgb
W,H=3360,440; VW,VH=480,270; FOOT=(200,203)
# ---------------------------------------------------------------- 规则里的真数（cloud_steam/scripts）
RUN,JUMP,REACH,CURL=150,49,56,0.6              # player.gd / octo_mimic.gd / 蜷 0.6 秒内不能被看见
SIGHT,NEAR,TALL=84,14,60                        # patrol.gd：看多远（通用 112，第一段放短到 84）、贴多近背对着也发现、高低差多少就看不见
WALK=26; TURN,AFTER=.4,.2                       # 踱步的人
# ---------------------------------------------------------------- 地面（人走的线）
GROUND=[(0,352),(430,352),(480,350),(565,314),(600,314),(668,346),(960,342),(1440,339),(2000,334),(2170,254),(2210,254),(2370,333),
        (2480,330),(2880,322),(3360,312)]
def G(x):
    for (a,b),(c,d) in zip(GROUND,GROUND[1:]):
        if a<=x<=c: return b+(d-b)*(x-a)/(c-a)
    return GROUND[0][1] if x<0 else GROUND[-1][1]
def T(x): return 236-(x-600)*.012              # 钱渠的渠面（里面塞满碎钱，人踩着走）
RUNS=[(600,2130),(2242,2578),(2622,3360)]       # 钱渠三截；中间是塌口（2130~2242）和一个小缺口（2578~2622）
PIERS=[628,868,1000,1176,1288,1430,1560,1692,1840,1960,2070,2310,2490,2700,2806,2950,3110,3262]
HOLES=[930,1215,1625,1790,2420,2900]            # 渠底的破洞，漏一块太阳在地上
ROOFS=[(3008,3092,252),(3096,3130,284)]         # 从渠上下来的两级：屋顶、柴垛
# ---------------------------------------------------------------- 能变成的东西：名字, 中心 x, 宽, 高, 画法
PROPS=[('拴船桩',31,26,58,None),('陶罐',764,28,34,'jar'),('陶罐',812,30,36,'jar'),
       ('陶罐',1080,28,34,'jar'),('陶罐',1124,30,36,'jar'),
       ('钱垛',1530,44,46,'stack'),('钱垛',1752,46,42,'stack'),('钱垛',1880,42,48,'stack'),
       ('钱垛',2430,44,44,'stack'),('钱垛',2654,46,42,'stack'),('砖垛',2858,48,40,'brick'),
       ('陶罐',2934,28,34,'jar'),('柴垛',3226,46,36,'wood')]
# ---------------------------------------------------------------- 巡逻的人（kind 和 patrol.gd 一样：rest 打瞌睡 / pace 踱步 / guard 站岗）
A=dict(who='dozer',kind='rest',at=1250,facing=-1,sleep=7.0,stir=1.2,watch=2.5,react=1.2)
B=dict(who='pacer',kind='pace',lo=1620,hi=1800,pause=1.0,react=.8)
C=dict(who='pacer',kind='pace',lo=2530,hi=2735,pause=1.0,react=.8)
D=dict(who='dozer',kind='linked',at=2765,facing=-1,stir=.9,watch=2.5,react=.8,by=C)      # C 走到跟前他才惊醒
E=dict(who='sentry',kind='guard',at=3325,facing=-1)                                       # 只让你远远看见，第二段才用
def pace_at(p,t):
    """踱步的人在 t 秒：(x, 朝向, 睁着眼没有)。t=0 是刚从左头往右走。"""
    d=(p['hi']-p['lo'])/WALK; h=d+p['pause']+TURN+AFTER; t%=2*h; f=1
    if t>=h: t-=h; f=-1
    a,b=(p['lo'],p['hi']) if f>0 else (p['hi'],p['lo'])
    if t<d: return a+f*WALK*t,f,True
    if t<d+p['pause']: return b,f,True
    if t<d+p['pause']+TURN: return b,f,False
    return b,-f,True
def period(p):
    if p['kind']=='pace': return 2*((p['hi']-p['lo'])/WALK+p['pause']+TURN+AFTER)
    if p['kind']=='linked': return period(p['by'])
    return p['sleep']+p['stir']+p['watch']
def look_at(p,t):
    if p['kind']=='pace': return pace_at(p,t)
    if p['kind']=='linked': u=t%period(p)-(p['by']['hi']-p['by']['lo'])/WALK; return p['at'],p['facing'],p['stir']<=u<p['stir']+p['watch']
    return p['at'],p['facing'],t%period(p)>=p['sleep']+p['stir']
def seen(p,t,x):
    gx,f,o=look_at(p,t); return o and (abs(x-gx)<NEAR or 0<(x-gx)*f<SIGHT)
def windows(ps,a,b,curl=True):
    """从 a 跑到 b 再蜷好，一直没人看见：一圈里有哪些出发时刻可以。返回 (一圈多长, 最长一段连着能走的秒数, 最多要等几秒)"""
    P=max(period(p) for p in ps); n=int(P*20); need=(b-a)/RUN+(CURL if curl else 0); ok=[]
    for i in range(n):
        t0=i/20; ok.append(not any(seen(p,t0+k/50,min(b,a+RUN*k/50)) for k in range(int(need*50)+1) for p in ps))
    if all(ok): return P,P,0
    r=lambda v: max(len(s) for s in ''.join('1' if (q==v) else '0' for q in ok+ok).split('0'))/20
    return P,r(True),r(False)
# ---------------------------------------------------------------- 颜色：oklch。红 = 钱；青绿只给上层的东西（旗、小职员、灯、税单、新钱）
def lch(L,C,h,a=255):
    r=math.radians(h); v=oklab_to_srgb(np.array([[L,C*math.cos(r),C*math.sin(r)]]))[0]
    return tuple(int(q) for q in v)+(a,)
SCROLL={'sky':0,'ridge':.06,'far':.18,'midfar':.38,'mid':.62,'aqueduct':1,'main':1,'front':1.4}
LRANGE={'sky':(.84,.96),'ridge':(.76,.92),'far':(.72,.89),'midfar':(.66,.86),'mid':(.58,.84),'aqueduct':(.46,.82),'main':(.34,.84),'front':(.32,.42)}
def size(n): k=SCROLL[n]; return math.ceil(480+(W-480)*k), math.ceil(270+(H-270)*k)
def camx(px): return min(max(px-FOOT[0],0),W-VW)
def camy(py): return min(max(round(py-FOOT[1]),0),H-VH)

def layer(n): s=size(n); im=Image.new('RGBA',s,(0,0,0,0)); return im,ImageDraw.Draw(im)
def rough(pts,seed,amp=2.0,step=7):
    r=random.Random(seed); o=[]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        n=max(1,int(math.hypot(c-a,d-b)//step))
        for i in range(n): t=i/n; o.append((a+(c-a)*t+r.uniform(-amp,amp)*.5,b+(d-b)*t+r.uniform(-amp,amp)))
    return o+[pts[-1]]
def heap(d,x0,x1,base,top,L,C,h,seed,flat=.12):
    m=(x0+x1)/2; f=(x1-x0)*flat
    p=[(x0,base),(x0+(m-f-x0)*.55,base-(base-top)*.42),(m-f,top),(m+f,top+2),(x1-(x1-m-f)*.5,base-(base-top)*.5),(x1,base)]
    d.polygon(rough(p,seed,2.2),fill=lch(L,C,h))
    q=[(m-f*.2,top+2),(m-f,top),(x0+(m-f-x0)*.55,base-(base-top)*.42),(x0,base),(x0+(m-x0)*.35,base),(m-f*.9,base-(base-top)*.55)]
    d.polygon(rough(q,seed+1,1.6),fill=lch(L+.05,C,h+8))          # 光从左上来，左坡亮一档
def stack(d,cx,base,w,h,L,seed,C=.085,hh=34,bh=5):
    r=random.Random(seed); y=base; i=0
    while y>base-h+2:
        j=r.randint(-1,1); a,b=cx-w/2+j,cx+w/2+j; t=y-bh; f=(i%3-1)*.018
        d.rectangle([a,t,b,y-1],fill=lch(L+f,C,hh)); d.rectangle([a,t,a+7,y-1],fill=lch(L+f+.10,C,hh+14)); d.rectangle([b-9,t,b,y-1],fill=lch(L+f-.07,C,hh-10))
        y-=bh; i+=1
    d.rectangle([cx-w/2,y,cx+w/2,y+1],fill=lch(min(L+.16,.76),C*.8,hh+22))
def jar(d,cx,base,w,h,L=.50):
    a,b=cx-w/2,cx+w/2; t=base-h
    d.polygon([(a+7,t+5),(b-7,t+5),(b,t+h*.42),(b-2,base-9),(b-7,base),(a+7,base),(a+2,base-9),(a,t+h*.42)],fill=lch(L,.075,38))
    d.polygon([(b-11,t+5),(b-7,t+5),(b,t+h*.42),(b-2,base-9),(b-7,base),(b-10,base),(b-7,base-12),(b-6,t+h*.45)],fill=lch(L-.09,.07,24))
    d.polygon([(a+7,t+7),(a+11,t+7),(a+6,t+h*.45),(a+8,base-8),(a+11,base),(a+7,base),(a+2,base-9),(a,t+h*.42)],fill=lch(L+.13,.075,52))
    d.rectangle([a+4,t,b-4,t+4],fill=lch(L+.08,.075,46))
def prop(d,p,base=None,L=.50):
    n,x,w,h,k=p; y=round(G(x)) if base is None else base
    if k=='jar': jar(d,x,y,w,h,L)
    elif k=='stack': stack(d,x,y,w,h,L,x)
    elif k=='brick': stack(d,x,y,w,h,L+.05,x,.055,44,bh=8)
    elif k=='wood': stack(d,x,y,w,h,L-.04,x,.045,42,bh=7)

# ---------------------------------------------------------------- 大天平：废钱山翘在天上，一枚新钱把另一头压在地上
def scale(d,cx,base,s,L,C=.035,h=40,coin=True):
    P=lambda x,y:(cx+x*s,base-y*s)
    d.polygon([P(-46,0),P(-20,60),P(-9,560),P(9,560),P(20,60),P(46,0)],fill=lch(L,C,h))
    d.polygon([P(-20,0),P(-46,0),P(-20,60),P(-9,560),P(-2,560),P(-7,60)],fill=lch(L+.07,C,h+16))
    a,b=P(-420,330),P(420,790)                                      # 左低右高的梁
    d.polygon([(a[0],a[1]-9*s),(b[0],b[1]-9*s),(b[0],b[1]+9*s),P(14,540),P(-14,540),(a[0],a[1]+9*s)],fill=lch(L-.015,C,h))
    d.ellipse([*P(-22,582),*P(22,538)],fill=lch(L-.03,C,h))
    ww=max(1,round(5*s))
    for sx,yy,py in((-420,330,24),(420,790,585)):
        for q in(-120,120): d.line([P(sx,yy),P(sx+q,py)],fill=lch(L,C,h),width=ww)
        d.polygon([P(sx-135,py+6),P(sx+135,py+6),P(sx+95,py-26),P(sx-95,py-26)],fill=lch(L-.02,C,h))
    d.polygon([P(292,590),P(330,650),P(385,712),P(440,722),P(500,672),P(548,590)],fill=lch(L-.02,.075,32))
    d.polygon([P(440,722),P(385,712),P(330,650),P(292,590),P(335,590),P(400,668)],fill=lch(L+.06,.075,46))
    if coin: d.ellipse([*P(-448,92),*P(-392,30)],fill=lch(L+.02,.07,185))

# ---------------------------------------------------------------- 白天的天：上面淡淡的灰青，越往下越暖、越亮，几条扁云
def daysky(w,h):
    im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); n=14
    ab=lambda C,q:(C*math.cos(math.radians(q)),C*math.sin(math.radians(q))); a,b=ab(.032,225),ab(.045,78)
    for i in range(n):
        k=i/(n-1); u,v=a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k
        d.rectangle([0,h*.8*i/n,w,h],fill=lch(.85+.09*k,math.hypot(u,v),math.degrees(math.atan2(v,u))))
    r=random.Random(12)
    for i in range(13):
        y=h*(.08+.045*i)+r.uniform(-3,3); x=r.uniform(-60,w); s=r.uniform(50,190)
        d.rectangle([x,y,x+s,y+2],fill=lch(.945,.02,75)); d.rectangle([x+s*.15,y-2,x+s*.7,y],fill=lch(.955,.018,75)); d.rectangle([x+s*.3,y+3,x+s*1.1,y+3],fill=lch(.90,.025,60))
    return im
# ---------------------------------------------------------------- 各层
def build():
    L={}
    L['sky']=daysky(480,270)
    # 远山 + 大天平 .06
    im,d=layer('ridge'); w,h=im.size; base=206
    d.rectangle([0,base,w,h],fill=lch(.905,.035,66))
    for i,(a,b,t) in enumerate([(-40,190,186),(150,330,192),(470,700,184)]): d.polygon(rough([(a,base+2),(a+40,t),(b-40,t+2),(b,base+2)],70+i,1),fill=lch(.86,.03,45))
    scale(d,334,base+3,.222,.77)
    L['ridge']=im
    # 远 .18：平地上一座座旧钱山，和另一条通向天平的钱渠
    im,d=layer('far'); w,h=im.size; base=222
    d.rectangle([0,base,w,h],fill=lch(.875,.04,62))
    y=lambda x:198-(x)*.004
    for x in range(-10,w,26): d.rectangle([x,y(x),x+4,base],fill=lch(.80,.035,46))
    d.polygon([(0,y(0)-4),(w,y(w)-4),(w,y(w)+3),(0,y(0)+3)],fill=lch(.79,.035,44))
    for i,(a,b,t) in enumerate([(40,150,200),(420,560,196),(600,690,204),(640,840,186),(860,980,196)]): heap(d,a,b,base+3,t,.79,.05,42,90+i)
    L['far']=im
    # 中远 .38
    im,d=layer('midfar'); w,h=im.size; base=lambda x:248-x*.006
    d.polygon([(0,base(0)),(w,base(w)),(w,h),(0,h)],fill=lch(.84,.045,58))
    for i,(a,b,t) in enumerate([(250,420,212),(560,700,220),(730,960,196),(980,1100,214),(1180,1330,206),(1370,1560,200)]): heap(d,a,b,base(a)+3,t,.735,.062,40,120+i)
    fx=1125; yb=base(fx); d.rectangle([fx,yb-164,fx+2,yb],fill=lch(.66,.03,60)); d.polygon([(fx+3,yb-163),(fx+36,yb-158),(fx+31,yb-150),(fx+35,yb-142),(fx+3,yb-146)],fill=lch(.68,.07,185))
    L['midfar']=im
    # 中 .62：一排排钱垛；右头开始有房子
    im,d=layer('mid'); w,h=im.size; base=lambda x:300-x*.012
    d.polygon(rough([(0,base(0)),(w,base(w))],5,1.2,16)+[(w,h),(0,h)],fill=lch(.80,.05,54))
    r=random.Random(9); x=800
    while x<1560:
        n=1 if x<900 else 2 if x<1050 else 3
        ww=r.randint(22,38); hh=r.randint(16,24)+n*r.randint(7,12); stack(d,x,base(x)+4,ww,hh,.68,x,.065,40); x+=ww+r.choice([10,16,46,70 if x<1050 else 30])
    heap(d,40,190,base(40)+4,262,.69,.065,40,140); heap(d,420,640,base(420)+4,250,.69,.065,40,141)
    for i,(hx,hw,hhh) in enumerate([(1590,60,50),(1670,54,40),(1745,88,92),(1860,64,56),(1945,80,74),(2050,60,50),(2130,110,96)]):       # 镇子的影子
        yb=base(hx)+4; d.polygon(rough([(hx,yb),(hx+3,yb-hhh),(hx+hw-4,yb-hhh+5),(hx+hw,yb)],160+i,1),fill=lch(.68,.06,40)); d.rectangle([hx+4,yb-hhh+4,hx+12,yb],fill=lch(.77,.055,54)); d.rectangle([hx+hw*.35,yb-hhh*.6,hx+hw*.35+7,yb-hhh*.6+9],fill=lch(.59,.04,24))
    L['mid']=im
    # 钱渠 1.0（单独一层，在主层后面：不能和能变的东西连在一起）
    im,d=layer('aqueduct')
    for x in PIERS:
        g=G(x)+6; t=T(x)+26
        d.polygon([(x-13,t),(x+13,t),(x+16,g),(x-16,g)],fill=lch(.60,.05,38)); d.polygon([(x-6,t),(x-13,t),(x-16,g),(x-8,g)],fill=lch(.74,.055,56)); d.polygon([(x+13,t),(x+7,t),(x+9,g),(x+16,g)],fill=lch(.53,.045,26))
        for k in range(6): a=int(g-52+k*8); e=lambda y:13+3*(y-t)/(g-t); d.polygon([(x-e(a),a),(x+e(a),a),(x+e(a+8),a+8),(x-e(a+8),a+8)],fill=lch(.63+k*.022,.05,42+k*4))   # 墩脚落灰，发亮：人走过时看得清
        for s in(-1,1): d.polygon([(x+s*12,t+24),(x+s*12,t-2),(x+s*46,t-2),(x+s*26,t+5)],fill=lch(.55,.05,34))
    for i,(a,b) in enumerate(RUNS):
        top=[(x,T(x)) for x in [*range(a,b,10),b]]; bot=[(x,T(x)+28) for x in [*range(b,a,-10),a]]
        d.polygon(top+bot,fill=lch(.62,.055,40)); d.line([(x,y+1) for x,y in top],fill=lch(.80,.06,64),width=3); d.line([(x,y-1) for x,y in bot],fill=lch(.50,.045,24),width=3)
        r=random.Random(a); x=a+6
        while x<b-8:
            ww=r.randint(4,13); d.rectangle([x,T(x)-r.choice([0,1,1,2,4]),x+ww,T(x)+1],fill=lch(r.choice([.60,.64,.68,.73]),.095,r.choice([32,38,44]))); x+=ww+r.choice([1,1,2,9])
    for x in HOLES: d.polygon([(x-9,T(x)-6),(x+9,T(x)-6),(x+7,T(x)+29),(x-5,T(x)+29)],fill=(0,0,0,0))
    d.polygon(rough([(622,233),(604,233),(594,242),(588,262),(577,286),(556,308),(520,332),(676,346),(652,322),(638,296),(630,266)],41,1),fill=lch(.62,.095,40))        # 渠口冻住的一股钱
    for a,b,s in((2130,1,3),(2242,-1,4)): d.polygon(rough([(a,T(a)+3),(a+b*7,T(a)+4),(a+b*4,T(a)+12),(a+b*13,T(a)+17),(a+b*6,T(a)+27),(a,T(a)+27)],s,1),fill=lch(.58,.055,38))
    L['aqueduct']=im
    # 主层
    im,d=layer('main'); pts=[(x,G(x)) for x in range(0,W+1,4)]
    d.polygon(pts+[(W,H),(0,H)],fill=lch(.56,.075,36))
    for k,(o,l) in enumerate([(9,.55),(20,.49),(38,.44),(62,.39),(88,.35)]): d.polygon([(x,y+o+3*math.sin(x/70+k)+2*math.sin(x/23+k*2)) for x,y in pts]+[(W,H),(0,H)],fill=lch(l,.06-.004*k,28-k*3))
    d.line([(x,y+1) for x,y in pts],fill=lch(.80,.065,62),width=4)
    shade=lambda a,b,l,o=0: d.line([(x,G(x)+1+o) for x in range(int(a),int(b)+1,2)],fill=l,width=4)
    for a,b in RUNS: shade(a+40,min(W,b+40),lch(.71,.06,52))                                          # 渠的影子，落在地上
    for x in HOLES: shade(x+26,x+54,lch(.84,.06,74))                                                  # 破洞漏下的一块太阳
    for p in (B,C): shade(p['lo']-8,p['hi']+8,lch(.77,.045,66),1)                                      # 踱步的人踩出来的一条光滑小路，没有碎片
    r=random.Random(3); path=lambda x: any(p['lo']-10<x<p['hi']+10 for p in (B,C))
    dens=lambda x:0 if path(x) else .10 if x<430 else .95 if x<690 else .16 if x<1300 else .4 if x<1980 else 1 if x<2380 else .45 if x<2900 else .3
    for x in range(0,W,3):
        for _ in range(3 if dens(x)>.9 else 1):
            if r.random()<dens(x): yy=G(x)+r.uniform(0,34 if dens(x)>.9 else 5); d.rectangle([x,yy,x+r.randint(2,6),yy+2],fill=lch(r.choice([.56,.62,.68,.74]),.10,r.choice([34,40,48])))
    for n,x,w_,h_,k in PROPS: shade(x+w_/2,min(W,x+w_/2+h_*1.3),lch(.55,.06,38),1)                       # 斜阳：影子又长又朝右
    d.rectangle([24,300,38,356],fill=lch(.50,.04,34)); d.rectangle([24,300,28,356],fill=lch(.66,.05,54)); d.rectangle([18,294,44,302],fill=lch(.60,.045,42))     # 拴船桩
    for p in PROPS: prop(d,p)
    # 第一栋钱砌的房子（渠底下，挨着墩子）
    hx0,hx1=3004,3094; gy=G(3050)
    for j,yy in enumerate(range(int(gy),252,-8)):
        d.rectangle([hx0,yy-8,hx1,yy-1],fill=lch(.68+(j%3)*.016,.065,46)); d.rectangle([hx0,yy-8,hx0+9,yy-1],fill=lch(.79,.065,58)); d.rectangle([hx1-10,yy-8,hx1,yy-1],fill=lch(.60,.065,34))
    d.rectangle([hx0-5,250,hx1+5,256],fill=lch(.83,.06,64)); d.rectangle([3034,276,3056,gy],fill=lch(.40,.05,24))
    stack(d,3113,round(G(3113)),34,32,.50,77,.045,42,bh=7)
    L['main']=im
    # 前景 1.4
    im,d=layer('front'); w,h=im.size
    for i,(a,b,t) in enumerate([(120,330,452),(1500,1660,448),(2330,2540,440),(3400,3570,424),(4330,4560,398)]): heap(d,a,b,h+4,t,.35,.05,28,200+i)
    L['front']=im
    return L

OCTO=Image.open(os.path.join(YUN,'art/characters/octo/octo.png')).convert('RGBA').crop((0,0,96,80))
FOLK={}
def folk(who,anim,i=0,f=1):
    """人物快照/ 里的一帧（从 云/art/characters/sand_* 拷来的，只给这几张图用），按朝向翻好。返回 (图, 脚底在图里的 x, y, 眼睛离脚底多远或 None)"""
    if who not in FOLK:
        q=os.path.join(HERE,'人物快照',f'sand_{who}'); FOLK[who]=(json.load(open(q+'.json')),Image.open(q+'.png').convert('RGBA'))
    j,s=FOLK[who]; n=j['anims'][anim]['frames'][i]; w,h=j['frame']; ax,ay=j['anchor']; im=s.crop((n%j['cols']*w,n//j['cols']*h,n%j['cols']*w+w,n//j['cols']*h+h)); e=j['eyes'][n]
    v=j['anims'][anim].get('look',1); v=v[i] if isinstance(v,list) else v; e=e and (e[0]-ax,e[1]-ay,e[3] if len(e)>3 else v or 1)
    if f<0: im=im.transpose(0); return im,w-1-ax,ay,e and (-e[0],e[1],-e[2])
    return im,ax,ay,e
MARK={'!':['##','##','##','##','..','##'],'?':['.###.','#...#','...#.','..#..','.....','..#..'],'z':['####','..#.','.#..','####'],'…':['##.##.##','##.##.##']}

def view(L,px,py=None,octo='octo',men=(),cx=None,face=1,ship=False,cy=None,dots=True):
    """拼出游戏里的一屏（1 倍）。men=[(谁,动作,第几帧,x,朝向,头上的记号), …]。octo=('jar',…) 就是变成的东西。"""
    py=G(px) if py is None else py; cx=camx(px) if cx is None else cx; cy=camy(py) if cy is None else cy
    im=Image.new('RGBA',(VW,VH))
    def put(n):
        k=SCROLL[n]; im.alpha_composite(L[n],(0,0),(round(cx*k),round(cy*k),round(cx*k)+VW,round(cy*k)+VH)) if n!='sky' else im.alpha_composite(L[n])
    def over(f):
        o=Image.new('RGBA',(VW,VH),(0,0,0,0)); f(ImageDraw.Draw(o)); im.alpha_composite(o)
    X=lambda x:x-cx; Y=lambda y:y-cy
    put('sky'); put('ridge')
    over(lambda d:[d.rectangle([0,q,VW,VH],fill=lch(.95,.03,78,30)) for q in range(150,215,13)])
    put('far'); over(lambda d:[d.rectangle([0,Y(q),VW,VH],fill=lch(.94,.035,74,26)) for q in range(262,320,16) if Y(q)<VH])
    put('midfar'); put('mid')
    over(lambda d:[d.rectangle([0,Y(q),VW,VH],fill=lch(.93,.04,70,34)) for q in range(282,340,12) if Y(q)<VH])              # 人身后那一条尘雾，最亮
    put('aqueduct')
    if ship:
        def s(d):
            x,y=X(150),Y(352); d.ellipse([x-34,y-54,x+34,y+4],fill=lch(.58,.03,75)); d.pieslice([x-34,y-54,x+34,y+4],110,250,fill=lch(.74,.04,78)); d.ellipse([x-12,y-42,x+14,y-18],fill=lch(.80,.06,85)); d.polygon([(x-40,y+4),(x+40,y+4),(x+26,y-8),(x-26,y-8)],fill=lch(.44,.03,50))
        over(s)
    put('main')
    gs=lambda x,w,h: over(lambda d:d.line([(X(q),Y(G(q))+1) for q in range(int(x+w/2),int(x+w/2+h*1.3),2)],fill=lch(.55,.06,38),width=5))
    for who,anim,i,x,f,mk in men:
        im2,ax,ay,e=folk(who,anim,i,f); gs(x,14,im2.getbbox()[3]-im2.getbbox()[1]);
        o=Image.new('RGBA',(VW,VH),(0,0,0,0)); o.paste(im2,(round(X(x))-ax,round(Y(G(x)))+1-ay)); im.alpha_composite(o)
        def deco(d):
            if e and dots and who in('dozer','pacer','sentry'):                      # 视线：三串点，和 patrol.gd 画的一样
                for up in(-.16,.06,.30):
                    for q in range(8,SIGHT-abs(e[0]),6):
                        a,b=round(X(x)+e[0]+q*e[2]),round(Y(G(x))+1+e[1]+q*up)
                        if b<Y(G(x+q*e[2]))-1: d.rectangle([a,b,a+1,b],fill=(74,44,66,round(190-90*q/SIGHT)))
            if mk:
                m=MARK[mk]; a0=round(X(x)+(e[0]*.6 if e else 4*f))-len(m[0])//2; b0=round(Y(G(x)))-ay+im2.getbbox()[1]-5-len(m)
                for pas in(0,1):
                    for v,row in enumerate(m):
                        for u,c_ in enumerate(row):
                            if c_=='#': d.rectangle([a0+u-1,b0+v-1,a0+u+1,b0+v+1] if not pas else [a0+u,b0+v,a0+u,b0+v],fill=(250,232,208,255) if not pas else (74,44,66,255))
        over(deco)
    if octo=='octo':
        gs(px,30,46)
        o=OCTO if face>0 else OCTO.transpose(0); a,b=round(X(px))-48,round(Y(py))-60; t=Image.new('RGBA',(VW,VH),(0,0,0,0)); t.paste(o,(a,b)); im.alpha_composite(t)
    elif octo:
        def m(d):
            prop(d,('',X(px),octo[1],octo[2],octo[0]),round(Y(py)),.50)
            q=round(Y(py))-octo[2]*.55; d.rectangle([X(px)-6,q,X(px)-3,q+3],fill=lch(.93,.08,85)); d.rectangle([X(px)+3,q,X(px)+6,q+3],fill=lch(.93,.08,85))
        gs(px,octo[1],octo[2]); over(m)
    put('front')
    return im.convert('RGB')

# ---------------------------------------------------------------- 七屏各抓一个瞬间
JAR,STK=('jar',28,34),('stack',46,42)
WATCHED=[('sentry','watch',0,3325,-1,None),('kid','toss',4,3165,-1,None)]
SHOTS=[dict(px=235,ship=True),dict(px=640,men=[('porter','walk',2,856,-1,None)]),
       dict(px=1036,octo=JAR,men=[('dozer','watch',2,1250,-1,None)]),
       dict(px=1704,octo=STK,men=[('pacer','walk',1,1790,-1,None)]),
       dict(px=2190,men=[('counter','count',5,1978,1,None)]),
       dict(px=2606,octo=STK,men=[('pacer','watch',2,2727,1,None),('dozer','watch',2,2768,-1,'!')]),
       dict(px=3075,men=WATCHED)]
SCREENS=['空码头','渠口的钱','打瞌睡的','踱步的','塌口','两个连着','第一栋钱房子']
LEGS=[('A 打瞌睡：罐子 → 他身后',[A],1036,1290,False),('B 踱步：第一垛 → 中间那垛',[B],1485,1704,True),('B 踱步：中间那垛 → 他身后那垛',[B],1704,1835,True),
      ('C+D 连着：坡脚那垛 → 中间那垛',[C,D],2385,2606,True),('C+D 连着：中间那垛 → 瞌睡的身后',[C,D],2606,2800,False)]
def gaps():
    iv=sorted((max(0,x-w/2-REACH),min(W,x+w/2+REACH)) for _,x,w,_,_ in PROPS); m=[]
    for a,b in iv:
        if m and a<=m[-1][1]: m[-1][1]=max(b,m[-1][1])
        else: m.append([a,b])
    return m
if __name__=='__main__':
    sl=[(math.degrees(math.atan2(abs(d-b),c-a)),a) for (a,b),(c,d) in zip(GROUND,GROUND[1:])]; print('最陡',max(sl))
    print('塌口上渠要跳',G(2170)-T(2130),G(2210)-T(2242),'屋顶上渠',252-T(3050),'柴垛上屋顶',284-252,'地上柴垛',G(3113)-284)
    print('渠底净空',min(G(x)-T(x)-28 for a,b in RUNS for x in range(a+30,b-30) if not 1980<x<2390))
    print('渠上和下面的人差多高',min(G(x)-T(x) for x in range(2400,2900)),'坡上从哪起他看不见你',[x for x in range(2210,2371) if G(2530)-G(x)>TALL][-1])
    c=gaps(); print('能变的地段',[[round(q) for q in v] for v in c]); print('空档',[round(b[0]-a[1]) for a,b in zip(c,c[1:])])
    for n in SCROLL: print(n,size(n),LRANGE[n])
    for n,ps,a,b,cu in LEGS:
        P,w,z=windows(ps,a,b,cu); print(f'{n}：要 {(b-a)/RUN+(CURL if cu else 0):.1f} 秒；一圈 {P:.1f} 秒里连着有 {w:.1f} 秒随时能走，最多等 {z:.1f} 秒')
    print('一路跑到底',round(W/RUN),'秒；他们追的速度 60~74，你跑 150')
