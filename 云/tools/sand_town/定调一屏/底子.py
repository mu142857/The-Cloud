"""定调一屏的公用画法。只用 numpy 和 Pillow，1 倍画，硬边，没有半透明。

约定：每张层图宽 = 480 + 960*速度。屏幕 x = 层x - 速度*(960/2 + 镜头偏移)，偏移 -480..480。
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[3]; OUT=ROOT/'art/sand_town/定调一屏'
W0,H=480,270

# ---------- 颜色（OKLCh）
def _lin(lab):
    lab=np.asarray(lab,float)
    M2=np.array([[1,.3963377774,.2158037573],[1,-.1055613458,-.0638541728],[1,-.0894841775,-1.2914855480]])
    M1=np.array([[4.0767416621,-3.3077115913,.2309699292],[-1.2684380046,2.6097574011,-.3413193965],[-.0041960863,-.7034186147,1.7076147010]])
    c=np.clip(((lab@M2.T)**3)@M1.T,0,1)
    return np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def lab2rgb(lab): return np.clip(np.round(_lin(lab)*255),0,255).astype(np.uint8)
def rgb2lab(rgb):
    c=np.asarray(rgb,float)/255; l=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]])
    M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]])
    return np.cbrt(l@M1.T)@M2.T
def lch(L,C,h): r=np.radians(h); return lab2rgb(np.stack([L*np.ones_like(r),C*np.cos(r),C*np.sin(r)],-1))
def ramp(stops,n):
    """stops=[(L,C,h),...] 从暗到亮，按 OKLCh 插成 n 档。"""
    s=np.array(stops,float); s[:,2]=np.degrees(np.unwrap(np.radians(s[:,2])))
    t=np.linspace(0,len(s)-1,n); i=np.clip(t.astype(int),0,len(s)-2); f=(t-i)[:,None]
    v=s[i]*(1-f)+s[i+1]*f; return lch(v[:,0],v[:,1],v[:,2])
def fade(pal,air,k):
    a=rgb2lab(np.array(pal,np.uint8)); b=rgb2lab(np.array(air,np.uint8)[None]); return lab2rgb(a*(1-k)+b*k)

# ---------- 噪声、形状
def noise(w,h,sx,sy,seed):
    r=np.random.RandomState(seed); gw,gh=int(w/sx)+3,int(h/sy)+3; g=r.rand(gh,gw)
    x=np.arange(w)/sx; y=np.arange(h)/sy; xi=x.astype(int); yi=y.astype(int); s=lambda t:t*t*(3-2*t)
    fx=s(x-xi)[None]; fy=s(y-yi)[:,None]
    a=g[np.ix_(yi,xi)];b=g[np.ix_(yi,xi+1)];c=g[np.ix_(yi+1,xi)];d=g[np.ix_(yi+1,xi+1)]
    return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy
def fbm(w,h,sx,sy,seed,o=3,g=.5):
    v=0;a=1;t=0
    for i in range(o): v=v+a*noise(w,h,max(sx/2**i,1.01),max(sy/2**i,1.01),seed+i*17); t+=a; a*=g
    return v/t
def line1(w,s,seed,o=3): return fbm(w,1,s,9,seed,o)[0]
def poly(w,h,pts):
    im=Image.new('1',(w,h)); ImageDraw.Draw(im).polygon([(float(x),float(y)) for x,y in pts],fill=1); return np.array(im)
def curve(xs,pts):
    """折线点之间用平滑过渡，返回每列的高度。"""
    p=np.array(pts,float); i=np.clip(np.searchsorted(p[:,0],xs,'right')-1,0,len(p)-2)
    t=np.clip((xs-p[i,0])/(p[i+1,0]-p[i,0]),0,1); t=t*t*(3-2*t); return p[i,1]*(1-t)+p[i+1,1]*t
def box(a,r):
    if r<1: return a
    p=np.pad(a.astype(float),r,'edge'); c=np.cumsum(np.pad(p,((1,0),(0,0))),0); p=(c[2*r+1:]-c[:-2*r-1])/(2*r+1)
    c=np.cumsum(np.pad(p,((0,0),(1,0))),1); return (c[:,2*r+1:]-c[:,:-2*r-1])/(2*r+1)
def shift(a,dx,dy,fill=0):
    o=np.full_like(a,fill); h,w=a.shape[:2]
    o[max(dy,0):h+min(dy,0),max(dx,0):w+min(dx,0)]=a[max(-dy,0):h+min(-dy,0),max(-dx,0):w+min(-dx,0)]; return o
def clean(idx,it=1,mask=None,need=3):
    """去孤点：周围八格里同色不到 need 格的，换成周围最多的那一档。"""
    a=idx.astype(int).copy(); n=a.max()+1
    for _ in range(it):
        cnt=np.zeros((n,)+a.shape,np.int16)
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                if dx or dy:
                    s=shift(a,dx,dy,-1)
                    for k in range(n): cnt[k]+=(s==k)
        same=np.take_along_axis(cnt,a[None],0)[0]; best=cnt.argmax(0); a=np.where(same<need,best,a)
    return a if mask is None else np.where(mask,a,idx)
def tone(v,n): return np.clip((v*n).astype(int),0,n-1)

# ---------- 画布
class Lay:
    def __init__(s,speed,h=H): s.v=speed; s.w=int(round(W0+960*speed)); s.h=h; s.a=np.zeros((h,s.w,4),np.uint8); s.off=480*speed
    def put(s,mask,rgb):
        """rgb：一个颜色，或整张 h,w,3。"""
        rgb=np.asarray(rgb,np.uint8); s.a[mask,3]=255; s.a[mask,:3]=rgb if rgb.ndim==1 else rgb[mask]
    def idx(s,mask,i,pal): s.put(mask,np.asarray(pal)[i])
    def paste(s,im,x,y,flip=False):
        im=np.asarray(im); im=im[:,::-1] if flip else im; h,w=im.shape[:2]; x=int(round(x+s.off)); y=int(y)
        x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,s.w),min(y+h,s.h)
        if x1<=x0 or y1<=y0: return
        c=im[y0-y:y1-y,x0-x:x1-x]; m=c[...,3]>127; s.a[y0:y1,x0:x1][m]=c[m]; s.a[y0:y1,x0:x1,3][m]=255
    def X(s): return np.arange(s.w)-s.off     # 每列对应的屏幕 x（镜头居中时）
    def grid(s): return np.meshgrid(s.X(),np.arange(s.h))
def flat(lays,dx=0):
    im=np.zeros((H,W0,3),np.uint8)
    for l in lays:
        o=int(round(l.v*(480+dx))); c=l.a[:H,o:o+W0]; m=c[...,3]>0
        if getattr(l,'add',False): im=np.where(m[...,None],np.minimum(255,im.astype(int)+c[...,:3]),im).astype(np.uint8)
        else: im[m]=c[m][:,:3]
    return im
def save(a,p,k=1):
    im=Image.fromarray(a); im=im.resize((im.width*k,im.height*k),0) if k>1 else im; Path(p).parent.mkdir(parents=True,exist_ok=True); im.save(p)
def load(p): return np.array(Image.open(ROOT/p).convert('RGBA'))
def lum(a): return np.asarray(a,float)[...,:3]@[.299,.587,.114]

# ---------- 旧图重新打光：不改形状，只按光换颜色
def relight(im,Lmap,tint=(0,0),chroma=1.0,rim=None,rimdir=(-1,-1),rimw=1,levels=None):
    """Lmap：把原来的 OKLab L 映射到新的（函数）。tint：加到 a,b 上。rim：朝光那一侧的边换成的颜色。"""
    o=im.copy(); m=im[...,3]>127; lab=rgb2lab(im[...,:3]); L=Lmap(lab[...,0])
    if levels: L=np.round(L*levels)/levels
    n=np.stack([L,lab[...,1]*chroma+tint[0],lab[...,2]*chroma+tint[1]],-1); o[...,:3]=lab2rgb(n)
    if rim is not None:
        e=np.zeros(m.shape,bool)
        for k in range(1,rimw+1):
            for d in((rimdir[0],0),(0,rimdir[1])):
                if d!=(0,0): e|=m&~shift(m,-d[0]*k,-d[1]*k,False)
        o[e,:3]=rim
    o[~m]=0; o[m,3]=255; return o

# ---------- 云：球堆球
def balls(seed,core,kids=7,up=.6,depth=2,k=.46):
    r=np.random.RandomState(seed); out=[]
    def rec(x,y,z,R,d):
        out.append((x,y,z,R,d))
        if d<depth:
            for i in range(kids):
                a=r.uniform(-np.pi,np.pi)
                if r.rand()<up: a=-np.pi/2+r.normal(0,.95)
                q=R*k*r.uniform(.65,1.15); D=R*r.uniform(.62,.95)
                rec(x+np.cos(a)*D,y+np.sin(a)*D*.9,z+R*r.uniform(.15,.55),q,d+1)
    for c in core: rec(c[0],c[1],c[2] if len(c)>3 else 0,c[-1],0)
    return out
def cloud(w,h,bs,light=(-.5,-.75,.45),warp=2.5,seed=1,mix=.5):
    """返回 (mask, 受光 0..1)。"""
    l=np.array(light,float); l/=np.linalg.norm(l); Z=np.full((h,w),-1e9); V=np.zeros((h,w)); ZB=Z.copy(); VB=V.copy()
    X,Y=np.meshgrid(np.arange(w),np.arange(h)); wx=(noise(w,h,7,6,seed)-.5)*2*warp+(noise(w,h,3,3,seed+1)-.5)*warp; wy=(noise(w,h,7,6,seed+2)-.5)*2*warp+(noise(w,h,3,3,seed+3)-.5)*warp
    X=X+wx;Y=Y+wy
    for x,y,z,R,d in bs:
        a,b,c,e=[int(v) for v in(max(x-R-11,0),min(x+R+12,w),max(y-R-11,0),min(y+R+12,h))]
        if b<=a or e<=c: continue
        s=np.s_[c:e,a:b]; dx=(X[s]-x)/R; dy=(Y[s]-y)/R; q=1-dx*dx-dy*dy; m=q>0; n=np.sqrt(np.maximum(q,0)); zz=z+n*R; v=.5+.5*(dx*l[0]+dy*l[1]+n*l[2])
        u=m&(zz>Z[s]); Z[s][u]=zz[u]; V[s][u]=v[u]
        if d==0: u=m&(zz>ZB[s]); ZB[s][u]=zz[u]; VB[s][u]=v[u]
    mask=Z>-1e8; VB=np.where(ZB>-1e8,VB,V); VB=box(VB,3); return mask,np.where(mask,V*(1-mix)+VB*mix,0),Z
def cumulus(w,h,top,base,seed=1,light=(.5,-.8,.35),R=(16,30),dens=1.0,kids=9,dark=26,warp=2.2,mix=.45):
    """平底的积云。top：每列云顶高度的函数；base：每列底边。球从底往上堆，底下一截沉进影子。"""
    r=np.random.RandomState(seed); core=[]; xs=np.arange(w)
    T=top(xs); B=base(xs); y=h+40
    for x in np.arange(-20,w+20,9/dens):
        i=int(np.clip(x,0,w-1)); t,b=T[i],B[i]
        if b-t<6: continue
        y=b-3
        while y>t+4:
            u=(b-y)/max(b-t,1); q=min(r.uniform(*R),(y-t)*1.0+5,(b-t)*.55+4); core.append((x+r.uniform(-7,7),y+q*.15+r.uniform(-3,3),r.uniform(0,26)-abs(u-.35)*20,q)); y-=q*r.uniform(.6,.95)
    m,v,Z=cloud(w,h,balls(seed+3,core,kids,.65,1,.42),light,warp,seed+5,0)
    Y=np.arange(h)[:,None]; bl=B[None]+ (noise(w,1,17,9,seed+8)[0]-.5)*7+(noise(w,1,5,9,seed+9)[0]-.5)*3
    m&=Y<bl
    zz=box(np.where(m,Z,Z[m].min()-10 if m.any() else 0),7); gy,gx=np.gradient(zz); l=np.array(light)/np.linalg.norm(light)
    f=(-gx*l[0]-gy*l[1]+l[2]*1.2)/np.sqrt(gx*gx+gy*gy+1.4); f=np.clip(.45+.55*f,0,1)
    v=v*(1-mix)+f*mix
    k=np.clip((bl-Y+ (fbm(w,h,30,12,seed+11)-.5)*22)/dark,0,1); v=v*(.18+.82*k**.8)
    # 缝里再压一点
    e=np.clip(box(Z,3)-Z,0,8)/8; return m,np.where(m,v-e*.16,0)

# ---------- 枝条、树
class Tone:
    """一张明暗图：T 0..1，M 遮罩。画完再上色。"""
    def __init__(s,w,h): s.w,s.h=w,h; s.T=np.zeros((h,w)); s.M=np.zeros((h,w),bool)
    def limb(s,pts,w0,w1,light=(-.7,-.7),lo=.08,hi=.95,bark=0,seed=0):
        p=np.array(pts,float); q=[]
        # Catmull-Rom 抹圆
        P=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
        for i in range(1,len(P)-2):
            n=max(int(np.hypot(*(P[i+1]-P[i]))*2),2)
            for t in np.linspace(0,1,n,endpoint=False):
                q.append(.5*((2*P[i])+(-P[i-1]+P[i+1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t*t+(-P[i-1]+3*P[i]-3*P[i+1]+P[i+2])*t**3))
        q=np.array(q+[p[-1]]); N=len(q); D=np.full((s.h,s.w),9.); V=np.zeros((s.h,s.w)); r0=np.random.RandomState(seed)
        for i,(x,y) in enumerate(q):
            R=max((w0+(w1-w0)*i/(N-1))/2,.72); a,b,c,d=max(int(x-R-1),0),min(int(x+R+3),s.w),max(int(y-R-1),0),min(int(y+R+3),s.h)
            if a>=b or c>=d: continue
            X,Y=np.meshgrid(np.arange(a,b),np.arange(c,d)); dx=(X-x)/R;dy=(Y-y)/R; e=dx*dx+dy*dy; S=np.s_[c:d,a:b]; u=(e<=1)&(e<D[S]); D[S][u]=e[u]; V[S][u]=(.5+.5*(dx*light[0]+dy*light[1]))[u]
        m=D<=1; v=lo+(hi-lo)*V
        if bark: v=v+(noise(s.w,s.h,2.2,14,seed+5)-.5)*bark
        s.T[m]=v[m]; s.M|=m; return m,q
def deadtree(k=1.0,seed=3,light=(-.75,-.6)):
    """大枯树，根部在 (170,250)。"""
    w,h=360,270; t=Tone(w,h); B=np.array([170,250]); r=np.random.RandomState(seed); f=lambda P:[tuple(B+np.array(p)*k) for p in P]
    twigs=[]
    def twig(x,y,a,L,wd,d):
        pts=[(x,y)]; n=4
        for i in range(n): a+=r.normal(0,.22); x+=np.cos(a)*L/n; y+=np.sin(a)*L/n; pts.append((x,y))
        twigs.append((pts,wd,max(wd*.45,1)))
        if d>0:
            for sgn in (1,-1):
                if r.rand()<.88: i=r.randint(1,n+1); twig(*pts[i],a+sgn*r.uniform(.45,.95),L*r.uniform(.5,.72),wd*.62,d-1)
    main=[([(0,0),(-4,-26),(4,-56),(-3,-84),(-20,-110)],21,11),([(-14,-100),(-24,-118),(-32,-138),(-62,-162),(-74,-196)],11,3.5),([(2,-76),(26,-100),(56,-112),(84,-138),(126,-146)],11,3),([(-20,-108),(-8,-140),(-15,-172),(2,-206)],7.5,2.5),
          ([(-3,-44),(-22,-58),(-36,-63)],8,4.5),([(56,-112),(66,-140),(58,-168)],5,2)]
    for i,(p,a,b) in enumerate(main[1:]):
        p=np.array(f(p)); 
        if i==3: continue
        for j in range(1,len(p)):
            d=p[j]-p[j-1]; a0=np.arctan2(d[1],d[0])
            for sgn in (1,-1):
                if r.rand()<.8: twig(p[j][0],p[j][1],a0+sgn*r.uniform(.35,.8),r.uniform(20,38)*k,3.0*k,2)
    for p,a,b in twigs: t.limb(p,a,b,light)
    for p,a,b in main[::-1]: t.limb(f(p),a*k,b*k,light,bark=.34,seed=int(a*10))
    # 板根
    for p,a,b in [([(3,-22),(10,-4),(22,3),(42,6)],11,3),([(-4,-24),(-10,-6),(-20,1),(-40,5)],12,3),([(0,-20),(-3,-4),(-7,4),(-17,8)],10,3),([(2,-18),(4,-2),(10,5),(20,8)],9,3)]: t.limb(f(p),a*k,b*k,light,bark=.3,seed=int(a+b))
    # 断枝的茬口、树洞
    x,y=(B+np.array([-38,-63])*k).astype(int); t.T[y-2:y+3,x-1:x+2]=.95
    X,Y=np.meshgrid(np.arange(w),np.arange(h)); cx,cy=B+np.array([1,-52])*k; e=((X-cx)/(3.6*k))**2+((Y-cy)/(6.5*k))**2; t.T[(e<1)]=.0; t.T[(e>=1)&(e<1.9)&(X<cx+1)&t.M]=.9
    return t

# ---------- 旋坯出来的罐子（可以歪着、可以破）
def pot(w,h,prof,cx,cy,ang=0,light=(-.7,-.45,.55),rings=.12,brk=None,seed=1,mouth=True):
    """prof=[(高 0..1, 半径像素)...] 从口到底；高度总长 = prof 最后的第三个约定用 h0。返回 Tone 和罐内遮罩。"""
    ph=prof['h']; P=prof['r']; t=Tone(w,h); X,Y=np.meshgrid(np.arange(w)-cx,np.arange(h)-cy); c,s=np.cos(ang),np.sin(ang)
    U=X*c+Y*s; V=-X*s+Y*c; v=V/ph; R=np.interp(v,[p[0] for p in P],[p[1] for p in P]); 
    # 半径曲线抹圆
    tt=np.linspace(0,1,201); rr=curve(tt,[(p[0],p[1]) for p in P]); R=np.interp(np.clip(v,0,1),tt,rr); dR=np.interp(np.clip(v,0,1),tt,np.gradient(rr,tt))/ph
    m=(v>=0)&(v<=1)&(np.abs(U)<=R); u=np.clip(U/np.maximum(R,1),-1,1); nx=u; nz=np.sqrt(1-u*u); ny=-dR*.8
    n=np.sqrt(nx*nx+nz*nz+ny*ny); Nx=(nx*c-ny*s*-1*-1)/n; L=np.array(light)/np.linalg.norm(light)
    wx=nx*c-ny*s; wy=nx*s+ny*c; val=(wx*L[0]+wy*L[1]+nz*L[2])/n
    val=.42+.52*val+(noise(w,h,26,3,seed)-.5)*0+np.where(m,(np.interp(np.clip(v,0,1),tt,line1(201,5,seed,2))-.5)*rings,0)+(fbm(w,h,16,12,seed+2)-.5)*.16
    if brk is not None:
        b=brk(U,V); m&=~b
        edge=m&(shift(b,0,1,False)|shift(b,1,0,False)|shift(b,-1,0,False)|shift(b,0,2,False)); val[edge]=.98
    t.M=m; t.T=np.clip(val,0,1); t.U,t.V=U,V; return t
def tuft(t,x,y,n,hh,spread,seed,light=.75,w0=2.6):
    """草：一片片往上收尖的叶子，从后往前叠。"""
    r=np.random.RandomState(seed)
    for i in range(n):
        a=r.normal(0,.42); L=hh*r.uniform(.55,1.1); x0=x+r.uniform(-spread,spread); b=a*1.5+r.normal(0,.2)
        t.limb([(x0,y),(x0+np.sin(a)*L*.5,y-L*.55),(x0+np.sin(a)*L*.5+np.sin(b)*L*.5,y-L*.55-np.cos(b)*L*.45)],w0,1,lo=.1+.35*i/n,hi=light*(.55+.45*i/n))
def cracks(w,h,sx,sy,seed,thr=.9,warp=3):
    """干裂的泥：Voronoi。返回 (缝, 每块的随机数, 离缝多远)。"""
    r=np.random.RandomState(seed); nx,ny=int(w/sx)+3,int(h/sy)+3; gx=(np.arange(nx)[None]-1+r.uniform(.1,.9,(ny,nx)))*sx; gy=(np.arange(ny)[:,None]-1+r.uniform(.1,.9,(ny,nx)))*sy; val=r.rand(ny,nx)
    X,Y=np.meshgrid(np.arange(w)*1.,np.arange(h)*1.); X+=(noise(w,h,9,4,seed+1)-.5)*2*warp; Y+=(noise(w,h,9,4,seed+2)-.5)*warp*sy/sx*2
    ix=(X/sx).astype(int)+1; iy=(Y/sy).astype(int)+1; d1=np.full((h,w),1e9);d2=d1.copy();v=np.zeros((h,w))
    for a in(-1,0,1):
        for b in(-1,0,1):
            i=np.clip(iy+a,0,ny-1);j=np.clip(ix+b,0,nx-1); d=np.hypot((X-gx[i,j])/sx,(Y-gy[i,j])/sy)*sx; c=d<d1; d2=np.where(c,d1,np.minimum(d2,d)); v=np.where(c,val[i,j],v); d1=np.where(c,d,d1)
    return (d2-d1)<thr*2, v, d2-d1

def walk(world):
    """能走的线（世界坐标，照 sand_zhenxi/walk.json，不动），换成屏幕 y：飞船脚下 = 224。"""
    return np.interp(world,[-300,8,260,330,620,1100,1240,1480],[415,411.8,406,405.2,402,408,405.2,400.4])-405.2+224
def persp(w,h,y0,sx,sy,seed,g=.045,o=3):
    """平地的纹理：越靠近镜头越大、越长。"""
    n=fbm(w+80,220,sx,sy,seed,o); y=np.arange(h)-y0; X,Y=np.meshgrid(np.arange(w),y); s=1/(1+np.maximum(Y,0)*g)
    return n[np.clip((Y*np.sqrt(s)*1.0).astype(int),0,219)%220, X+ ((Y*3)%7*0)]
def land(l,crest,lit,PL,PS,seed=1,base=.5,sx=60,sy=4,amp=.7,slope=2.0,down=.0,edge=.22,bottom=H,cl=1,extra=None):
    """一层地：crest 每列的顶。lit：同样大小的 0/1，晒到没有。PL、PS：晒到的和影子里的色阶。"""
    w=l.w; Y=np.arange(l.h)[:,None]; c=crest[None]; m=(Y>=c)&(Y<bottom); d=Y-c
    n=(fbm(w,l.h,sx,sy,seed)-.5)*amp; g=np.gradient(box(crest[None],4)[0]); v=base+n-g[None]*slope*np.exp(-d/18)-d*down+np.where(d<1.5,edge,np.where(d<3,edge*.45,0))
    if extra is not None: v=v+extra
    n1,n2=len(PL),len(PS); i1=clean(tone(np.clip(v,0,.999),n1),cl); i2=clean(tone(np.clip(v,0,.999),n2),cl)
    l.idx(m&lit,i1,PL); l.idx(m&~lit,i2,PS); return m,v
def mesa(l,x0,x1,foot,top,seed,cliff=.55,light=-1,steps=3):
    """平顶山：上半截直崖带竖沟，下半截碎石坡。返回遮罩和明暗。"""
    r=np.random.RandomState(seed); w,h=l.w,l.h; X,Y=l.grid(); u=(X[0]-x0)/(x1-x0); ins=.16; hh=foot-top
    t=np.full(w,float(foot)+9); inside=(u>ins)&(u<1-ins); pr=np.zeros(w); a=ins
    while a<1-ins: b=a+r.uniform(.08,.24); pr[(u>=a)&(u<b)]=r.uniform(0,.13)**1.0; a=b
    pr+= .22*np.clip((ins+.07-u)/.07,0,1)*(r.rand()<.8)+.34*np.clip((u-(1-ins-.09))/.09,0,1).round()
    t=np.where(inside,top+pr*hh+(noise(w,1,5,9,seed)[0]-.5)*2.4,t); yc=top+hh*cliff
    sl=np.where(u<=.5,(ins-u)/ins,(u-1+ins)/ins); tal=yc+np.clip(sl,0,1)**.8*(foot-yc)+(noise(w,1,6,9,seed+1)[0]-.5)*3; t=np.where(inside,t,np.where((u>0)&(u<1),tal,foot+9))
    m=(Y>=t[None])&(Y<foot+1)
    f=line1(w,max((x1-x0)/9,4),seed+2,3); g=np.gradient(box(f[None],1)[0]); g/=max(np.abs(g).max(),1e-6)
    yb=yc+(noise(w,1,11,9,seed+3)[0]-.5)*hh*.14; cl=Y<yb[None]
    v=np.where(cl,.62+light*g[None]*-.42*1.0+(noise(w,h,3.5,20,seed+4)-.5)*.3-np.exp(-(Y-t[None])/2.)*-.18,.42-(Y-yb[None])/max(hh,1)*.1+(fbm(w,h,9,5,seed+6)-.5)*.5+light*(u[None]-.5)*.35)
    st=np.abs(((Y-top+ (noise(w,1,30,9,seed+7)[0]-.5)*3)/hh*7)%1-.5)<.1; v=v-st*.1*cl-np.where(np.abs(Y-yb[None])<1.2,.22,0)+light*(u[None]-.5)*.3
    return m,np.clip(v,0,.999)
def jar(l,cx,cy,H0,belly,ang,PAL,seed=1,hole=None,lo=0,gain=1.0,sun=None,light=(-.7,-.45,.55),bands=((.27,.31),(.35,.365)),n=None):
    """一只看得出是什么的大陶缸：卷口、短颈、圆肚、两道白泥圈；hole=(u,v,ru,rv) 是肚子上破的洞，洞里是黑的，断口亮。"""
    b=belly; prof=dict(h=H0,r=[(0,b*.60),(.045,b*.64),(.085,b*.50),(.13,b*.47),(.2,b*.66),(.42,b),(.62,b*.93),(1,b*.46)])
    q=pot(l.w,l.h,prof,l.off+cx,cy,ang,light,rings=.16,seed=seed); T=q.T*gain+lo; v=q.V/H0; U=q.U
    T=T-np.where(np.abs(v-.095)<.018,.18,0)+np.where(v<.022,.12,0)
    for a,c in bands: T=T+np.where((v>a+np.sin(U/9)*.004)&(v<c+np.sin(U/7)*.004),.16,0)
    n=n or len(PAL); i=clean(tone(np.clip(T,0,.999),n),1,q.M); l.idx(q.M,i,PAL)
    if hole:
        hu,hv,ru,rv=hole; a=np.arctan2((v-hv)/rv,(U-hu)/ru); rr=np.random.RandomState(seed).uniform(.62,1.25,9); jag=np.interp((a+np.pi)/(2*np.pi)*9,np.arange(10),np.append(rr,rr[0]))
        e=((U-hu)/ru)**2+((v-hv)/rv)**2; h=(e<jag**2)&q.M; l.put(h,PAL[0]); inn=h&~shift(h,-2,-2,False)&~shift(h,-1,-1,False); l.put(inn,PAL[min(1,n-1)])
        ed=(shift(h,0,-1,False)|shift(h,-1,0,False)|shift(h,1,0,False))&q.M&~h; l.put(ed&(shift(h,0,-1,False)|shift(h,-1,0,False)),PAL[max(n-2,0)])
        # 从洞边裂开的一道缝
        for s0,dx,dy in((1,.9,.55),(-1,.35,-1)):
            x,y=hu+ru*s0*.7,hv*H0; c,s=np.cos(ang),np.sin(ang)
            for k in range(int(belly*.5)):
                x+=dx*(1 if s0>0 else -1); y+=dy*.7+np.sin(k*.9+seed)*.8; px=int(l.off+cx+x*c-y*s); py=int(cy+x*s+y*c)
                if 0<=px<l.w and 0<=py<l.h and q.M[py,px]: l.a[py,px,:3]=PAL[max(1,int(i[py,px])-1)]
    if sun is not None:
        e=(q.M&~shift(q.M,0,1,False)&(v<.03))|(q.M&~shift(q.M,1,0,False)&(v<.5)); l.put(e,sun)
    return q
def par(fs,n=4):
    """几层一起画。"""
    from multiprocessing import get_context
    with get_context('fork').Pool(n) as p: r=[p.apply_async(f) for f in fs]; return [x.get() for x in r]
STEAM=ROOT.parent/'cloud_steam/art/areas/sand_zhenxi'
def platform(jars=True,flags=True):
    """装车台、牛车、旗子和台上的货，拼成一张。左上角 = 世界 (680,280)。"""
    f=lambda n: np.array(Image.open(STEAM/n).convert('RGBA'))
    a=f('lower.png')[280:430,680:1062].copy()
    if not flags: a[:102,:258]=0
    if jars:
        for n,x,y in [('瓦垛',710,342),('罐一',777,352),('罐二',805,356),('罐三',833,352),('盐袋',861,352),('面袋',891,348)]:
            p=f(f'props/装车台的{n}.png'); h,w=p.shape[:2]; m=p[...,3]>127; s=a[y-280:y-280+h,x-680:x-680+w]; s[m]=p[m]
    return a
def hoodoo(l,cx,foot,top,rw,seed,light=-1,lean=0):
    """风蚀石柱：硬层鼓出来、软层凹进去，顶上压一块帽石。返回遮罩、明暗。"""
    r=np.random.RandomState(seed); X,Y=l.grid(); h=foot-top; v=(np.arange(l.h)-top)/h; R=np.zeros(l.h); C=cx+lean*(1-v)*h+ (noise(l.h,1,40,9,seed+1)[0]-.5)*9
    ks=[(0,.52),(.03,.86),(.10,1.0),(.15,.92),(.19,.5),(.27,.52),(.33,.72),(.40,.62),(.47,.8),(.55,.7),(.63,.92),(.72,.86),(.83,1.06),(.93,1.3),(1,1.75)]
    ks=[(a+(r.uniform(-.018,.018) if 0<a<1 else 0),b*r.uniform(.92,1.08)) for a,b in ks]; R=curve(np.clip(v,0,1),ks)*rw
    eL=(noise(l.h,1,6,9,seed+2)[0]-.5)*5+(noise(l.h,1,2,9,seed+3)[0]-.5)*2; eR=(noise(l.h,1,6,9,seed+4)[0]-.5)*5+(noise(l.h,1,2,9,seed+5)[0]-.5)*2
    u=(X-C[:,None])/np.maximum(R,1)[:,None]; m=(X>(C-R+eL)[:,None])&(X<(C+R+eR)[:,None])&(Y>=top)&(Y<=foot)
    un=u+(noise(l.w,l.h,5,16,seed+6)-.5)*.75
    t=.50+light*un*.36-np.clip(un*-light*-1-.55,0,1)*.0+(fbm(l.w,l.h,9,4,seed+7)-.5)*.3
    yy=Y+un*un*2.5; g=np.gradient(np.interp(np.clip(yy,0,l.h-1),np.arange(l.h),R),axis=0); t=t-np.clip(g,-1.2,1.2)*-.16
    st=np.interp((yy-top)/h*26,np.arange(40),r.rand(40)); t=t+(st-.5)*.16
    c=np.abs((X-C[:,None])-(noise(l.h,1,9,9,seed+9)[0][:,None]-.5)*rw*1.1)<.6; t=t-(c&(v[:,None]>.3)&(noise(l.w,l.h,60,18,seed+10)>.5))*.22
    return m,np.clip(t-np.where((Y-top)<1.5,-.18,0),0,.999)
def paving(l,x0,x1,y0,h,seed):
    """露出来的一小片旧路：扁扁的石板，边上慢慢被土盖住。返回（石板，缝，每块深浅）。"""
    X,Y=l.grid(); ck,cv,cd=cracks(l.w,l.h,19,7,seed,.8,4); cx,cy=(x0+x1)/2,y0+h/2
    e=((X-cx)/((x1-x0)/2))**2+((Y-cy)/(h/2))**2+(cv-.5)*.75; z=e<1; return z&~ck,z&ck,cv
def despeck(m,need=3):
    s=sum(shift(m,a,b,False).astype(int) for a in(-1,0,1) for b in(-1,0,1) if a or b); return m&(s>=need)
def house():
    """车马店（世界 1050,233 起）。"""
    f=lambda n: np.array(Image.open(STEAM/f'houses/che/{n}.png').convert('RGBA')); a=f('屋身').copy(); b=f('前墙'); m=b[...,3]>127; a[m]=b[m]; return a
