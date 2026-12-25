"""堵着的路专用的画法：坯垛、滑板、木头断口、绳梯、塌土。每样东西先在自己的坐标里写成“这一点是什么颜色”，再按角度贴上去——歪着、躺着都是重新画的，不是把图转一下，所以边不会糊、线不会断。
坐标一律是镇坐标；颜色从暗到亮排成一条，v 是第几档（可以带小数，四舍五入）。"""
import numpy as np, math
from PIL import Image
色={'坯':[(56,31,27),(80,48,40),(104,66,53),(127,84,66),(148,101,79),(168,119,93),(189,140,110),(214,168,132),(240,200,160)],
   '木':[(38,21,17),(54,31,24),(73,44,32),(93,58,41),(115,75,52),(140,96,67),(170,124,88),(206,162,119)],
   '绳':[(48,31,23),(72,48,33),(98,69,45),(126,92,59),(156,119,78),(188,150,100),(220,186,134)],
   '土':[(40,16,13),(55,24,19),(72,34,26),(91,46,34),(111,60,44),(131,76,56),(153,95,71),(182,123,93),(214,158,121)],
   '砖':[(62,22,17),(88,34,25),(114,49,35),(138,66,47),(163,86,62),(194,118,88),(228,162,124)],
   '石':[(64,48,44),(88,70,63),(114,94,84),(140,119,106),(168,146,130),(198,176,156)],
   '草':[(46,42,24),(70,66,34),(98,92,48),(130,120,66),(164,150,92)],
   '光':[(196,112,70),(232,158,102),(252,206,146),(255,232,186)]}
色={k:np.array(v,np.uint8) for k,v in 色.items()}

def 噪(w,h,a,b,seed):
    """平滑的起伏，大约 -1～1；a、b 是一团多宽多高"""
    r=np.random.default_rng(seed); gw,gh=int(w/a)+3,int(h/b)+3; g=r.uniform(-1,1,(gh,gw)); y=np.arange(h)/b; x=np.arange(w)/a; yi,xi=y.astype(int),x.astype(int); fy,fx=(y-yi)[:,None],(x-xi)[None]; fy,fx=fy*fy*(3-2*fy),fx*fx*(3-2*fx)
    return (g[yi][:,xi]*(1-fy)+g[yi+1][:,xi]*fy)*(1-fx)+(g[yi][:,xi+1]*(1-fy)+g[yi+1][:,xi+1]*fy)*fx
def 乱(*q): return np.random.default_rng([abs(int(v))+7 for v in q])

class 纸:
    def __init__(s,x0,y0,x1,y1): s.x0,s.y0=x0,y0; s.w,s.h=x1-x0,y1-y0; s.a=np.zeros((s.h,s.w,4),np.uint8); s.Y,s.X=np.mgrid[y0:y1,x0:x1]
    def 上(s,m,k,v):
        v=np.clip(np.floor(np.broadcast_to(v,m.shape)+.5).astype(int),0,len(色[k])-1); s.a[m,:3]=色[k][v[m]]; s.a[m,3]=255
    def 调(s,m,d):
        """已经画上的，乘一下（影子、脏）"""
        m=m&(s.a[...,3]>0); s.a[m,:3]=np.clip(s.a[m,:3]*d,0,255)
    def 贴(s,件,x,y,角=0.,亮=0.):
        """件(u,h) → [(蒙版, 色名, 档)…]。u 往右、h 往上，(0,0) 贴在 (x,y)；角 = 往左倒多少度"""
        t=math.radians(角); dx,dy=s.X+.5-x,-(s.Y+.5-y); u=dx*math.cos(t)+dy*math.sin(t); h=-dx*math.sin(t)+dy*math.cos(t)
        for m,k,v in 件(u,h): s.上(m,k,np.asarray(v)+亮)
    def 线(s,点,k,v,粗=1,垂=0.):
        """逐格连着走，拐角补一格；v 可以是函数 v(第几格)。返回走过的格子"""
        q=[]
        for (ax,ay),(bx,by) in zip(点,点[1:]):
            n=int(max(abs(bx-ax),abs(by-ay))*3)+2
            for i in range(n): t=i/(n-1); q.append((int(math.floor(ax+(bx-ax)*t)),int(math.floor(ay+(by-ay)*t+垂*4*t*(1-t)))))
        out=[]
        for p in q:
            if out and p==out[-1]: continue
            if out and abs(p[0]-out[-1][0])+abs(p[1]-out[-1][1])==2: out.append((out[-1][0],p[1]))
            out.append(p)
        for i,(px,py) in enumerate(out):
            for d in range(粗):
                a,b=px+d-s.x0,py-s.y0
                if 0<=a<s.w and 0<=b<s.h: c=色[k][int(np.clip(round((v(i) if callable(v) else v)-d*1.2),0,len(色[k])-1))]; s.a[b,a]=(*c,255)
        return out
    def 图(s): return Image.fromarray(s.a.copy())
    def 裁(s):
        im=s.图(); b=im.getbbox() or (0,0,1,1); return im.crop(b),s.x0+b[0],s.y0+b[1]
    def 盖(s,o):
        m=o.a[...,3]>0; s.a[m]=o.a[m]

# ---------------------------------------------------------------- 坯：没烧过的瓦和砖，灰粉色，比烧好的浅
def 瓦垛(seed,宽=28,高=24,层=3.3):
    """一摞摞扣着的筒瓦，头朝外：一道道弧叠着。三摞宽窄不一样，顶上高低不齐，拦腰一道草绳"""
    r=乱(seed,1); 边=[-宽/2]; 
    for f in r.uniform(.29,.37,2): 边.append(边[-1]+宽*f)
    边.append(宽/2); 顶=[高+r.uniform(-4,1.5) for _ in range(3)]; 档=r.uniform(-.7,.7,(3,14)); 缩=r.uniform(0,1.3,(3,14)); 腰=高*r.uniform(.40,.52)
    def f(u,h):
        out=[]; 全=np.zeros(u.shape,bool)
        out.append(((abs(u)<宽/2-1.5)&(h>.5)&(h<min(顶)-5),'坯',0.4))
        for i in range(3):
            a,b=边[i]+.3,边[i+1]-.3; c,R=(a+b)/2,(b-a)/2; z=(u-c)/R; 弧=h+3.0*z*z; n=np.clip(np.floor(弧/层),0,13).astype(int); g=弧/层-n
            m=(abs(z)<1-缩[i][n]/R*.6)&(h>0)&(弧<顶[i]); 
            v=4.6+档[i][n]*.8-(z>.35)*1.0-(z>.72)*.8+(z<-.55)*.5+(g>.62)*1.1-(g<.3)*2.4-(h<5)*.7
            尽=弧>顶[i]-1.15; v=np.where(尽,7.2,v); out.append((m,'坯',v)); 全|=m
        w=.9*np.cos(u/宽*3.1); m=全&(abs(h-腰-w)<1.05); out.append((m,'绳',np.where(h-腰-w>0,4.2,2.2)+(u<-宽*.2)*.6))
        return out
    return f
def 砖垛(seed,宽=27,高=24):
    """晾着的砖坯：一层顺着、一层顶着，中间留缝走风；有两块歪出来"""
    r=乱(seed,2); 层=[]; y=0.
    while y<高-3:
        t=r.uniform(4.6,5.6); k=[3,2,3,2][len(层)%4]; x=-宽/2+r.uniform(0,1.6); L=[]
        for i in range(k): w=宽/k-r.uniform(1.0,2.0); L.append((x+r.uniform(-.7,.7),w,r.uniform(-.8,.8),r.uniform(-.05,.05))); x+=宽/k
        if len(层)>=3 and r.random()<.7: L.pop(int(r.integers(len(L))))
        层.append((y,t,L)); y+=t
    def f(u,h):
        out=[((abs(u)<宽/2-2)&(h>0)&(h<层[3][0] if len(层)>3 else h<高-6),'坯',.6)]
        for y,t,L in 层:
            for x,w,d,s in L:
                a,b=u-x,h-y-s*(u-x); 角=.9*((a<1)|(a>w-1))*((b>t-1.2)); m=(a>=0)&(a<w)&(b>=0)&(b<t-.2)&(角==0); v=4.3+d+(b>t-1.35)*2.0-(b<1.2)*1.5-(a>w-1.6)*1.3+(a<1.2)*.5
                out.append((m,'坯',v))
        return out
    return f
def 立瓦(seed,宽=28,高=23):
    """立着码的平瓦，一片挨一片，两层，中间垫一条木板；片片斜得不一样"""
    r=乱(seed,3); 半=高*.5; 片=[]
    for j in range(2):
        x=-宽/2; 斜=r.uniform(-.16,-.05) if j==0 else r.uniform(.04,.15)
        while x<宽/2-2: w=r.uniform(2.5,3.8); 片.append((j,x,w,半-1.4+r.uniform(-1.8,.4),斜+r.uniform(-.05,.05),r.uniform(-.9,.7))); x+=w
    def f(u,h):
        out=[((abs(u)<宽/2-1)&(h>0)&(h<高-4),'坯',.8)]
        for j,x,w,H,s,d in 片:
            b=h-j*(半+.6); a=u-x-s*b; m=(a>=0)&(a<w)&(b>=0)&(b<H); v=4.2+d+(a<1.1)*1.4-(a>w-1)*1.7+(b>H-1.2)*1.4-(b<1.6)*1.; out.append((m,'坯',v))
        b=h-半+.9; out.append(((abs(u)<宽/2+1)&(b>=0)&(b<1.9),'木',np.where(b>.9,5.,2.6))); return out
    return f
def 一片(seed,破=False):
    """掉单的一片瓦：弧的，或者破成一半"""
    r=乱(seed,4); W=r.uniform(8,10); T=2.6; 半=r.uniform(-.2,.3)
    def f(u,h):
        z=u/(W/2); 弧=h+2.6*z*z; m=(abs(z)<1)&(弧>1.2)&(弧<1.2+T)
        if 破: m&=(z+.25*np.sin(h*2.1))<半
        return [(m,'坯',5.0+(弧>T+.2)*1.8-(弧<2.0)*2.0-(z>.4)*1.0)]
    return f
def 碎块(seed,大=5.):
    r=乱(seed,5); P=[(a,大*.5*r.uniform(.65,1.15)) for a in np.sort(r.uniform(0,math.tau,6))]
    def f(u,h):
        t=np.arctan2(h-大*.38,u)%math.tau; R=np.interp(t,[p[0] for p in P]+[P[0][0]+math.tau],[p[1] for p in P]+[P[0][1]]); m=(np.hypot(u,(h-大*.38)*1.25)<=R)&(h>=0)
        return [(m,'坯',4.2+(h>大*.5)*1.9-(h<大*.2)*1.6-(u>大*.18)*.9)]
    return f

# ---------------------------------------------------------------- 木头
def 木杆(长,粗,seed,头=None,脚=None,v=3.6):
    """一根坑木：劈出来的，中间略鼓；头 / 脚 = '断'：几条长短不一的木茬，里头是新鲜的浅色，边上还挂着皮"""
    r=乱(seed,6); 茬=[r.uniform(1,4)+(7.5 if i==seed%3+1 else 0)+(3 if i==(seed%3+3)%5 else 0) for i in range(5)]; 弯=r.uniform(-.9,.9); 节=(r.uniform(.3,.7)*长,r.uniform(-.8,.8)); 纹=r.uniform(-.8,.8,40)
    def f(u,h):
        a=u-弯*np.sin(np.clip(h/长,0,1)*math.pi); R=粗/2+.35*np.sin(h/9.+seed); m=(abs(a)<R)&(h>=0)&(h<长); z=a/R; i=np.clip(((z+1)/2*5).astype(int),0,4); 缺=np.array(茬)[i]; 芯=np.zeros(m.shape,bool)
        缺=缺*(1-.55*abs((z+1)/2*5%1-.5)*2+.0)
        if 头=='断': 芯|=m&(h>长-13)&(h>长-缺-2.4); m&=h<长-缺+1.5
        if 脚=='断': 芯|=m&(h<13)&(h<缺+3.2); m&=h>缺-1.5
        芯&=m; 丝=纹[np.clip(((z+1)*3.2+h/23.).astype(int)%40,0,39)]
        w=v+(z<-.4)*1.3-(z>.25)*1.2-(z>.68)*1.0+丝*.28; 眼=np.hypot(a-节[1],(h-节[0])*.6)
        w=np.where(眼<1.1,1.2,np.where(眼<1.9,v+.9,w)); 裂=(abs(z-.05-.12*np.sin(h/9.))<.55/R)&(h>长*.5)&(h<长*.84); w=np.where(裂,1.,w)
        return [(m,'木',w),(芯,'木',v+2.2-(z>.2)*1.2-(i%2)*.8)]
    return f
def 板(长,厚,seed,v=3.8):
    """横着看的一块厚板，(0,0) 在左头底下。面上一道亮，几处磨秃、几道长木纹"""
    r=乱(seed,7); q=[(r.uniform(0,长),r.uniform(8,24),r.uniform(.8,厚-1.4)) for _ in range(max(2,int(长/26)))]; 秃=噪(int(长)+8,1,13,1,seed+3)[0]
    def f(u,h):
        n=np.clip(u.astype(int),0,int(长)); m=(u>=0)&(u<长)&(h>=0)&(h<厚-(秃[n]>.72)*.9); w=v-(h<1.1)*1.7+(h>厚-1.2)*(2.0+秃[n]*.9)+秃[n]*.5
        for x,l,y in q: w=np.where((u>x)&(u<x+l)&(abs(h-y)<.5),w-1.1,w)
        w=np.where((u<1.2)|(u>长-1.2),w-.8,w); return [(m,'木',w)]
    return f

# ---------------------------------------------------------------- 扬起来的灰
def 灰(拍,seed,宽=26,亮=False):
    """一团贴地翻起来的灰，四拍：冲出来、翻开、散、只剩几缕。一鼓一鼓的，后头高前头矮，每一鼓上亮下暗；越往后越薄，中间透出窟窿"""
    r=乱(seed,8); n=9; 大=[.6,.95,1.15,1.2][拍]; 胀=[.8,1.,.95,.7][拍]; b=5.4 if 亮 else 4.2; 抬=[0,1.,3.5,7.][拍]; 包=[]
    for i in range(n):
        前=i/(n-1); x=r.uniform(-.5,.5)*宽*大; R=宽*r.uniform(.10,.17)*胀*(1.15-.4*前); 包.append((x,抬*r.uniform(.6,1.3)+(1-前)*宽*.20*大*(1-abs(x)/(宽*大)*1.2)+R*.5,R,r.uniform(-.5,.5),r.uniform(0,6)))
    def f(u,h):
        out=[]
        for i,(x,y,R,d,q) in enumerate(包):
            if 拍==3 and i%2: continue
            a,c=(u-x)/(R*1.35),(h-y)/R; t=np.arctan2(c,a); e=1+.13*np.sin(3*t+q)+.08*np.sin(5*t-q); m=(a*a+c*c<e*e)&(h>=0)
            if 拍>=2: m&=(np.sin(u/2.3+q)+np.sin(h/1.6+u/5+q))>(-.7 if 拍==2 else -.1)
            z=c-a*.35; out.append((m,'坯',b+d+(z>.35)*.9-(z<-.35)*1.1))
        return out
    return f
