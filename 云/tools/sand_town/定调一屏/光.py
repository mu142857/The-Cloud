"""砂岩星球定稿的光和夹层，别的脚本直接调。用法见最下面，或者 art/sand_town/定调一屏/定调说明.md 第 9 节。
backlit(图, 脚底y, …)  把一张现成的图放进逆光里：墙是看得清的暖中间调，越靠地越亮，朝太阳的边勾亮，檐下压暗。
through(图)            布、旗子、叶子：太阳从背后透过来，比墙亮、比原来艳一点。
hazy(图, 多远)          隔着热气的远处房子。
clay(层, 遮罩, 明暗, 夹层号, 多远, …)  粘土山和剖面：六种夹层颜色 × 七档明暗。
bands(层, 种子, …)      夹层号：横着的一条条，跟着沟一起弯。
sat(图, k)             整张调彩度（章鱼别过这一道）。"""
from 底子 import *
AIR=np.array(lch(.915,.050,66))[None]            # 空气：晒白的杏子色。越远越往它靠
#        浅粉            橙              米              砖红            黄              灰玫瑰
STRATA=[(.815,.075,30),(.740,.112,50),(.915,.042,80),(.600,.120,33),(.850,.092,76),(.690,.085,27)]
RIM=lch(.955,.050,86); RIM2=lch(.86,.085,68); GLOW=lch(.80,.105,56)
NV=7
def table(air=0.,gain=1.,dark=.20,warm=1.5):
    """夹层颜色表 [夹层号, 明暗档]。暗处往深红褐走，不往紫走。warm 越小，暗处的黄和米越快变红褐（屋里、地下用 .5，不然在一片红里显绿）。"""
    T=np.zeros((len(STRATA),NV,3),np.uint8)
    for b,(L,C,h) in enumerate(STRATA):
        for i in range(NV):
            t=i/(NV-1); L0=dark+(L-.6)*.30; c=lch(np.array(L0+(min(L*gain,.965)-L0)*t),np.array((.046+.28*C)*(1-t)+C*1.04*t),np.array(h+(27-h)*(1-t)**warm)).reshape(3); T[b,i]=np.round(c*(1-air)+AIR.reshape(3)*air)
    return T
def bands(l,seed,th=(2,8),fold=5.,gully=0,big=1.):
    """每个像素是第几种夹层。横条宽窄不一，相邻两条颜色一定不同；gully 是沟的起伏，条子跟着沟弯。"""
    r=np.random.RandomState(seed); X,Y=l.grid(); w,h=X.shape[1],X.shape[0]; e=[0.]; k=[]; last=-1
    while e[-1]<h+160:
        n=r.choice(6,p=[.22,.20,.20,.13,.15,.10])
        if n==last: continue
        e.append(e[-1]+r.uniform(*th)*(.55 if n in(2,3) else 1.15)); k.append(n); last=n
    y=Y+60+(noise(w,h,150*big,60,seed+1)-.5)*fold*4+(noise(w,h,28*big,14,seed+2)-.5)*fold+gully; return np.array(k)[np.clip(np.searchsorted(e,y)-1,0,len(k)-1)]
def gullies(l,crest,seed,s=22):
    """雨水冲出来的沟：一道道尖尖的 V，越往下越宽、越岔开。返回（夹层跟着沟往下折多少，沟壁朝向：朝左 -1 … 朝右 +1）。"""
    X,Y=l.grid(); D=np.clip(Y-crest,0,200); w=l.w; xs=np.arange(w)+(line1(w,s*4,seed+4,2)-.5)*D*1.5+(noise(w,l.h,24,15,seed+3)-.5)*12
    q=line1(w,s,seed,2); q=np.abs((q-q.min())/(q.max()-q.min())*2-1); f=lambda d: np.interp(xs+d,np.arange(w),q); k=np.clip(D/26,0,1)
    return (.5-f(0))*k*15,np.clip((f(2)-f(-2))*s*.16,-1,1)*(.35+.65*k)
def clay(l,m,v,b,air=0.,gain=1.,dark=.20,cl=1,warm=1.5):
    T=table(air,gain,dark,warm); i=clean(tone(np.clip(v,0,.999),NV),cl,m); l.put(m,T[b,i]); return i
def edge(m,dx=0,dy=1): return m&~shift(m,dx,dy,False)
def sat(im,k):
    if k==1: return im
    o=im.copy(); lab=rgb2lab(im[...,:3]); lab[...,1:]*=k; o[...,:3]=lab2rgb(lab); return o
def long_(t,n=5):
    """朝天的边里，哪些是平的、够长的：左右 3 格、上下 1 格之内至少有 n 格也是边。斜边、草尖、豁口都不算。"""
    c=np.pad(t*1,((1,1),(3,3))); h,w=t.shape; u=sum(c[1+j:1+j+h,3+i:3+i+w] for i in range(-3,4) for j in(-1,0,1)); return u>=n
def lift_(c): return lab2rgb(rgb2lab(c)*.80+rgb2lab(np.array(GLOW)[None])*.20)
def leaf(im):
    """叶子：周围一片都是绿的。"""
    l=rgb2lab(im[...,:3]); g=((l[...,1]<.002)&(l[...,2]>.02)&(im[...,3]>127))*1.; h,w=g.shape; c=np.pad(g,2); return (im[...,3]>127)&(sum(c[2+j:2+j+h,2+i:2+i+w] for i in range(-2,3) for j in range(-2,3))/25>.45)
def backlit(im,foot,sunx=None,x0=0,shade=None,bounce=1.,rim=True,reach=95,rimh=None,soft=False,base=.185):
    """im：RGBA。foot：图里脚底那一行。sunx、x0：太阳的屏幕 x、图左上角的屏幕 x，用来决定哪一侧勾亮。
    shade：檐下、阳台底下的遮罩（和图一样大）。bounce：地面反光有多强，0～1。rimh：只在这一行以上勾侧边。base：墙最暗处的底，调低就更暗。soft：草、树冠这种碎东西，边勾淡一点。
    不到 3 格厚的（碎草、叶尖）和叶子不勾白，只提亮两成。多矮的图都能用。"""
    if im.shape[0]<20:                                      # 要看头顶 16 格，矮图上下垫空行
        p=((20,20),(0,0)); return backlit(np.pad(im,p+((0,0),)),foot+20,sunx,x0,None if shade is None else np.pad(shade,p),bounce,rim,reach,None if rimh is None else rimh+20,soft,base)[20:-20]
    o=im.copy(); m=im[...,3]>127; h,w=m.shape; lab=rgb2lab(im[...,:3]); L=lab[...,0]; up=np.clip((foot-np.arange(h))/reach,0,1)[:,None]
    b=bounce*(1-up)**1.3; N=base+(L-.30)*.76+.085*b; a=lab[...,1]*.95+.018+.004*b; c=lab[...,2]*.98+.016+.014*b
    if shade is not None: s=shade&m; N=np.where(s,.125+(L-.30)*.42+.03*b,N); a=np.where(s,a+.004,a); c=np.where(s,c*.8,c)
    o[...,:3]=lab2rgb(np.stack([np.clip(N,.13,.93),a,c],-1)); o[~m]=0; o[m,3]=255
    if rim:
        t=edge(m,0,1); cov=np.zeros_like(m)
        for i in range(2,17): cov|=shift(m,0,i,False)      # 头顶 16 格里有东西挡着，晒不到
        thin=np.zeros_like(m) if soft else t&(~shift(m,0,-2,False)|leaf(im)); flat_=t&long_(t)&~cov&~thin; weak=t&~flat_&~cov; o[weak,:3]=lift_(o[weak,:3]); t=flat_; o[t,:3]=GLOW if soft else RIM; t2=shift(t,0,1,False)&m&~t; o[t2,:3]=lab2rgb(rgb2lab(o[t2,:3])*.45+rgb2lab(np.array(RIM2)[None])*.55) if not soft else o[t2,:3]
        if sunx is not None:
            X=np.arange(w)+x0; s=(edge(m,-1,0)&(X<sunx))|(edge(m,1,0)&(X>sunx))
            if rimh is not None: s[rimh:]=False
            u=np.zeros_like(s); c=np.pad(s*1,((4,4),(0,0)))
            for i in range(-3,4): u=u+c[4+i:c.shape[0]-4+i]
            ok=s&(u>=5); s&=~t&~weak; s&=~np.where(X[None]<sunx,sum(shift(m,-i,0,False)*1 for i in range(2,9))>0,sum(shift(m,i,0,False)*1 for i in range(2,9))>0); o[s&ok,:3]=RIM2; o[s&~ok,:3]=lift_(o[s&~ok,:3])
    return o
def through(im,k=1.):
    o=im.copy(); m=im[...,3]>127; lab=rgb2lab(im[...,:3]); L=lab[...,0]; o[...,:3]=lab2rgb(np.stack([np.clip(.10+L*.92,0,.95),lab[...,1]*1.12*k+.012,lab[...,2]*1.12*k+.028],-1)); o[~m]=0; o[m,3]=255; return o
def hazy(im,air,flat_=.55,mid=.50,rim=True):
    """隔着热气的房子：明暗压平，蓝绿往暖里拉，再往空气色靠；朝天的边勾一条淡的亮。"""
    o=im.copy(); m=im[...,3]>127; lab=rgb2lab(im[...,:3]); L=mid+(lab[...,0]-.62)*flat_; c=lab2rgb(np.stack([np.clip(L,.18,.9),lab[...,1]*.8+.020,np.maximum(lab[...,2],-.005)*.8+.024],-1)); c=c*(1-air)+AIR*air
    if rim: t=edge(m,0,1); c[t]=np.array(GLOW)*(1-air)+AIR.reshape(3)*air
    o[...,:3]=np.round(c).astype(np.uint8); o[~m]=0; o[m,3]=255; return o
