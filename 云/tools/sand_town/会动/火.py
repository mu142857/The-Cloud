"""全星球定住的火和灯，一支笔画：炉口的火舌、灯焰、火照出来的光一圈圈涨落。12 或 16 格一圈，每格 100 毫秒。
底图从 cloud_steam 现在装着的新画面里取（只读）。出 会动/火/：名字.png（横排格子）、火.json（写法和 sand_jing.json 的 wide 一样）。python3 -B 火.py"""
from 底 import *
import 糖锅
FO=O/'火'; 白,黄,橙,红,炭=(253,247,226),(250,214,136),(226,132,44),(168,72,22),(96,32,14)
def 屋(b,h,名='室内'):
    w=fresh.walk(b,True); q=next(q for q in w['houses'] if q['id']==h); return np.array(Image.open(G/f'art/newlook/areas/{b}/houses/{h}/{名}.png').convert('RGBA')),(块[b][0]+q['at'][0],块[b][1]+q['at'][1])
def 拍(N,sd,猛=1.):
    """火大火小，-1～1，头尾接上；三个不成倍数的快慢叠起来，看不出是一下一下的"""
    r=np.random.RandomState(sd); p=r.rand(4)*6.28; n=np.arange(N)/N; v=.55*np.sin(2*np.pi*n+p[0])+.38*np.sin(6*np.pi*n+p[1])+.30*np.sin(10*np.pi*n+p[2]); return np.clip(v*猛,-1,1)
def 圈(shape,at,c,R,扁=1.,sd=0):
    H,W=shape; Y,X=np.mgrid[0:H,0:W]; d=np.hypot(X+at[0]-c[0],(Y+at[1]-c[1])*扁)/R+.10*噪(sd+3,H,W,5,8); return X+at[0],Y+at[1],d
def 照(a,k,v,色=(255,150,60),力=.20):
    """k 0～1 一圈圈，v 火大小：大了往暖里推，小了压暗"""
    c=a[...,:3].astype(float); up=c+(np.array(色)*.30+c*1.05-c)*力*2.2*max(v,0)*k[...,None]*np.clip(c.max(-1,keepdims=True)/150,.25,1); dn=up*(1-力*.95*max(-v,0)*k[...,None]); return np.clip(dn,0,255).astype(np.uint8)
def 台阶(d): return np.floor(np.clip(1-d,0,1)*4+.5)/4
def 呼吸(a,c,v,罩,几=.05):
    """光圈的边往外推、往里收一两像素：只在火光那几块颜色里挪"""
    H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W]; s=1-几*v; y=np.clip(np.round(c[1]+(Y-c[1])*s).astype(int),0,H-1); x=np.clip(np.round(c[0]+(X-c[0])*s).astype(int),0,W-1); o=a.copy(); z=罩&罩[y,x]; o[z]=a[y,x][z]; return o
def 炉膛(o,at,口,n,N,sd,底色=红):
    """口 = 炉口里头那些像素。左中右几条火舌，高低不一，底下是炭"""
    ys,xs=np.nonzero(口); y1=ys.max()+1; x0,x1=xs.min(),xs.max()+1; h=y1-ys.min(); w=x1-x0; r=np.random.RandomState(sd); Y,X=np.mgrid[0:o.shape[0],0:o.shape[1]]; o[口,:3]=底色; 上=y1-Y-.5; t=n/N*2*np.pi
    条=[(x0+w*(i+.5)/k_,r.rand(3)*6.28,(.62,.95,.7,.85)[(i+sd)%4]) for k_ in [max(2,round(w/4.2))] for i in range(k_)]
    for 层_,(色_,hh,ww) in enumerate(((橙,1.,1.),(黄,.74,.78),(白,.46,.55))):
        for cx,p,大 in 条:
            高=h*hh*大*(.86+.17*np.sin(2*t+p[0])+.13*np.sin(3*t+p[1])); u=上/max(高,1); 偏=cx+.09*上*np.sin(2*t+p[2]); o[口&(u<=1)&(np.abs(X-偏)<=(w/len(条)*.72*ww)*np.clip(1.15-u,0,1)**.7),:3]=色_
    for i,x in enumerate(range(x0,x1,3)): 
        if 口[y1-1,x]: o[y1-1,x,:3]=黄 if (n//2+i)%3 else 橙
def 柴火(o,口,n,N,sd,v,歪=1,亮=0.):
    """炉口里的火：三条大火舌，中间那条最大、往一边歪，左右各一条矮的，各烧各的拍子；底下是两根烧着的柴，不平。v = 火大小，和墙上的光用同一个数"""
    ys,xs=np.nonzero(口); y1=ys.max()+1; x0,x1=xs.min(),xs.max()+1; h=y1-ys.min(); w=x1-x0; Y,X=np.mgrid[0:o.shape[0],0:o.shape[1]]; X=X+.5; 上=y1-Y-.5; r=np.random.RandomState(sd).rand(3,3)*6.28; t=n/N*2*np.pi; cx=(x0+x1)/2
    u=上/h; o[口,:3]=np.where((u<.45)[...,None],(150,58,20),np.where((u<.78)[...,None],(116,40,17),(84,29,15)))[口]
    热=np.zeros(u.shape)
    for i,(dx,hh,ww,lean) in enumerate(((-.30,.52,.21,-.05),(.33,.60,.19,.10),(.02,.96,.30,.17))):
        高=h*hh*(1+.17*v+.13*np.sin(2*t+r[i,0])+.11*np.sin(3*t+r[i,1])); k=np.clip((上-1)/max(高,1),0,9); 心=cx+歪*(dx*w+lean*w*k**1.4)+(.05*w+.6)*k**1.3*np.sin(2*t+r[i,2]-2.2*k); 半=w*ww*np.where(k<.25,.80+.8*k,np.clip(1-(np.maximum(k-.25,0)/.75)**1.25,0,1))
        热=np.maximum(热,np.where((k<1)&(半>.3),np.clip(1-np.abs(X-心)/np.maximum(半,.6),0,1)*(1.08-.72*k)+.16,0))
    for 阈,色_ in ((.17,(206,104,30)),(.34,橙),(.52,黄),(.80-.08*亮,白)): o[口&(热>阈),:3]=色_
    o[口&(上<1),:3]=(120,44,20)
    for j,(a_,b_,抬) in enumerate(((x0+1,x0+w*.62,1),(x0+w*.42,x1-1,2))):                    # 两根柴，一根斜搭在另一根上
        for x in range(int(a_),int(np.ceil(b_))):
            y=y1-抬-(1 if j and x>x0+w*.72 else 0); 红热=(n//2+x*5+j*3)%9
            if 0<=x<o.shape[1] and 口[min(y,y1-1),x]: o[y,x,:3]=(228,120,44) if 红热<2 else (150,54,20) if 红热<5 else (70,26,16)
            if y+1<y1 and 口[y+1,x]: o[y+1,x,:3]=(52,20,14) if 红热%4 else (188,80,28)
def 碎(H,W,sd,a=9,b=3): return .62*噪(sd,H,W,b,a)+.38*噪(sd+7,H,W,max(1,b//2),max(2,a//2))
def 焰(o,at,c,h,v,n,N,sd,底):
    """一朵小灯焰：先把原来那朵抠掉（拿旁边的补），再画。尖儿会偏，会一高一低"""
    x0,y0=c[0]-at[0],c[1]-at[1]; r=np.random.RandomState(sd).rand(2)*6.28; H=max(3,h+(1 if v>.35 else -1 if v<-.55 else 0)); t=n/N*2*np.pi; s=np.sin(2*t+r[0])+.6*np.sin(3*t+r[1])
    for j in range(H):
        u=j/(H-1); dx=int(round(.9*u*u*s)); ww=0 if u>.55 or h<5 and u>.3 else 1
        for d in range(-ww,ww+1): o[y0-j,x0+dx+d]=(*((白 if d==0 and u<.75 else 黄) if u<.9 else 橙),255)
出=[]
def 收(名,F,a,at,**k):
    F=[np.where((f!=a).any(-1)[...,None],f,0) for f in F]; 变=np.array([f[...,3]>0 for f in F]).any(0); G_=[]
    for f in F: G_.append(np.where(变[...,None],np.where((f[...,3]>0)[...,None],f,a),0).astype(np.uint8))      # 只留会变的像素
    e=存(名,G_,at,FO,layer='火',look='new',sway=list(range(len(F))),**k); 出.append(e); return e
def 两份(名,F,a,at,c,R,v,力=1.,**k):
    """白天一份、傍晚一份：傍晚四周暗下去，火不跟着暗，光圈更大更亮，和火一起涨落"""
    收(名,F,a,at,**时(False),**k); H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W]; 乱=碎(H,W,61+int(c[0]),7,3); b=压晚(a); G_=[]
    for f,q in zip(F,v):
        热=(f[...,0]>205)&(f[...,0].astype(int)-f[...,2]>70)|(f[...,:3].astype(int).sum(-1)>640)&(np.hypot(X-c[0],Y-c[1])<12); r=np.hypot(X-c[0],Y-c[1])/(R*(1+.08*q))-.10*乱; g=np.floor(np.clip(1.05-r,0,1)*5+.5)/5*力*(1+.25*q)
        o=b.copy(); o[...,:3]=np.clip(b[...,:3]+np.clip(f[...,:3].astype(int)-a[...,:3],0,255)*1.3+b[...,:3]*.35*g[...,None]+np.array((84,32,4))*g[...,None],0,255); o[热]=f[热]; o[a[...,3]==0]=0; G_.append(o)
    收(名+'_晚',G_,b,at,**时(True),**k)
def 矿灯(名,c,扁,sd):
    """灯焰一张，墙上地上的光另一张加亮的：最小的时候什么都不加，就是现在的样子"""
    N=16; at=(c[0]-46,c[1]-30); a=取(*at,92,80); v=拍(N,sd,.9); 光,F=[],[]
    X,Y,d=圈((80,92),at,c,36,1.,sd); _,_,g=圈((80,92),at,(c[0],c[1]+42),30,3.6,sd+1)
    核=(a[...,:3].astype(int).sum(-1)>640)&(np.abs(X-c[0])<=3)&(np.abs(Y-c[1]+1)<=6); 净=a.copy()
    for y,x in zip(*np.nonzero(核)): 净[y,x]=a[y,c[0]-at[0]+(5 if x>=c[0]-at[0] else -5)]
    脚=np.nonzero(核.any(1))[0].max()+at[1]; 高=int(核.any(1).sum())
    for n in range(N):
        f=净.copy(); 焰(f,at,(c[0],脚),高,v[n],n,N,sd,净); F.append(f)
        k=np.maximum(台阶(d),台阶(g)*(Y>c[1]+30)); w=(np.floor(np.clip(v[n]*.5+.5,0,1)*5+.5)/5); L=np.zeros((80,92,4),np.uint8); L[...,:3]=np.round(np.array((40,21,8))*(k*w)[...,None]); L[...,3]=np.where(L[...,:3].any(-1),255,0); 光.append(L)
    收(名,F,a,at,over=['main',1]); e=存(名+'_光',光,at,FO,layer='火',look='new',add=True,over=['main',2],sway=list(range(N))); 出.append(e)
def 火眼(名,c,sd):
    N=12; at=(c[0]-14,c[1]-14); a=取(*at,28,28); v=拍(N,sd,1.1); X,Y,d=圈((28,28),at,c,11,1.,sd); m=a[...,:3].astype(int); 眼=(m[...,0]>185)&(m[...,2]<110); F=[]
    for n in range(N): f=a.copy(); f[...,:3]=照(a,台阶(d),v[n],力=.42); 亮=np.hypot(X-c[0]-.6*np.sin(n/N*6.28),Y-c[1]-1)<1.5+.9*v[n]; f[眼&亮,:3]=黄; f[眼&~亮,:3]=np.where(v[n]>-.4,橙,(196,92,24)); F.append(f)
    A=取(c[0]-24,c[1]-24,48,48); G_=[]                                       # 傍晚的光圈大，四周多取一圈墙
    挡=np.zeros((48,48),bool)                                                  # 窑前头的矮墙、门洞是房子自己的图，光不许画上去
    for 哪 in ('屋身','前墙','前景'):
        if (G/f'art/newlook/areas/sand_yaopo/houses/yao/{哪}.png').exists():
            q,p=屋('sand_yaopo','yao',哪); l=Image.new('RGBA',(48,48)); l.paste(Image.fromarray(q),(p[0]-c[0]+24,p[1]-c[1]+24)); 挡|=np.array(l)[...,3]>0
    A[挡]=0
    for f in F: g=A.copy(); g[10:38,10:38]=f; g[挡]=0; G_.append(g)
    收(名,F,a,at,over=['main',1],**时(False)); n_=len(出); 两份(名,G_,A,(c[0]-24,c[1]-24),(24,24),21,v,1.,over=['main',1]); del 出[n_]   # 白天的还用原来那张小的
    收(名,F,a,at,over=['main',1],**时(False)); 出.pop()
面级=[(81,38,30),(104,49,32),(126,60,33),(151,73,34),(172,90,35),(192,108,38),(212,131,50),(230,160,78)]
晚色=np.array((1.,.80,.66))
def 压晚(a): o=a.copy(); o[...,:3]=np.round(a[...,:3]*晚色); return o      # 傍晚地上的东西乘的颜色（air_new.json 的 亮），这几张自己乘好，挂的时候写 dusk [1,1,1]
def 面铺(出,晚=False):
    """墙上那圈光重铺：原来是四个平平的同心圈，碰到台面一刀切断。现在一笔一笔横着碎开，台面沿上、台子正面也接到"""
    N=12; A,at=屋('sand_huaishu','mian'); X0,Y0,X1,Y1=20,84,158,166; a=A[Y0:Y1,X0:X1]; H,W=a.shape[:2]; Y,X=np.mgrid[Y0:Y1,X0:X1]; m=a[...,:3].astype(int); 口=(m[...,0]>215)&(m[...,1]>150)&(Y>150)
    笼=(np.abs(X-58)<=(Y-112)*1.6+1)&(Y>=113)&(Y<121)|(X>=47)&(X<=68)&(Y>=121)&(Y<135)|(X>=42)&(X<=73)&(Y>=134)&(Y<139)
    圈色=(m[...,0]-m[...,2]>72)&(Y<140)&~((X>100)&(m[...,1]>72)); 底暗=(m[...,0]<96)&(Y<139)&(Y>92)&(X<142)&~((X>100)&(np.abs(Y-95)<3)); 墙=(圈色|底暗)&~笼&(a[...,3]>0); 墙&=~((np.abs(X-58)<3)&(Y<115)&(Y>112))
    布=(X>=84)&(Y>=88)&(Y<139)&(m[...,1]>78)&(m[...,0]-m[...,2]<95)&(a[...,3]>0)&~墙; 左=np.roll(布,1,1); 左[:,0]=False; 布边=布&~左; 布面=布&左&~np.roll(布边,1,1)&np.roll(布边,2,1)|布&np.roll(布边,1,1)
    乱=碎(H,W,31,11,3); 细=碎(H,W,77,5,2); v=拍(N,5); F=[]; 力=1.30 if 晚 else 1.
    if 晚: a=压晚(a); 级色=np.array([np.array(c)*(晚色+(1-晚色)*min(1,i/3.5)) for i,c in enumerate(面级)])
    else: 级色=np.array(面级)
    for n in range(N):
        s_=力*(1+.085*v[n]); f=a.copy(); r=np.hypot((X-57)/(50*s_),(Y-133)/(35*s_)); 级=np.clip(7.4*(1-r)+.75*乱+.28*细+.30*v[n],0,6.6); q=np.round(级).astype(int); f[墙,:3]=级色[q][墙]; 外=墙&(级<.8); f[外&圈色,:3]=级色[0]; f[外&~圈色]=a[外&~圈色]
        台=(Y>=139)&(a[...,3]>0)&~口; k=np.clip(1.12-np.abs(X-57)/(40*s_)-(Y-139)/9+.20*乱,0,1); k2=np.clip(1.05-np.hypot(X-57,(Y-164)*1.15)/(21*s_)+.18*乱,0,1); k=np.floor(np.maximum(k*(Y<148),k2)*4+.5)/4*(.85+.25*v[n])*(1.15 if 晚 else 1); f[台,:3]=np.clip(a[台,:3]*(1-.55*k[台][:,None])+np.array((196,96,36))*.55*k[台][:,None],0,255)
        沿=台&(Y==139)&(np.abs(X-57)<(34+5*v[n])*力)&(乱>-.5); f[沿,:3]=np.where((np.abs(X-57)<17*s_)[...,None],(226,148,70),(178,92,42))[沿]
        # 右边挂着的布条：朝火那一侧一条暖边，越远越淡，跟着火涨落；下半截离火近，暖得多
        近=np.clip(1.15-np.hypot(X-57,(Y-133)*.8)/(74*s_),0,1)*(1.15 if 晚 else 1); 近=np.floor(近*5+.5)/5; f[布边,:3]=np.clip(a[布边,:3]*(1-.75*近[布边][:,None])+np.array((244,164,84))*.75*近[布边][:,None],0,255); f[布面,:3]=np.clip(a[布面,:3]+np.array((40,16,2))*(近*(1+.5*v[n]))[布面][:,None],0,255)
        if n%1==0: 笼光=笼&(X<49)&(m[...,0]>200); f[笼光,:3]=np.clip(a[笼光,:3]*(1+.10*v[n]),0,255)
        柴火(f,口,n,N,3,v[n],1,晚); F.append(f)
    收('面铺炉火'+('_晚' if 晚 else ''),F,a,(at[0]+X0,at[1]+Y0),over=['main',2],**时(晚))
def 时(晚): return dict(when=['evening'],dusk=[1,1,1]) if 晚 else dict(when=['morning','noon','afternoon'])
金级=[(112,62,42),(134,77,46),(156,94,50),(178,113,56),(198,134,66),(216,157,82),(230,181,106),(240,203,138)]
def 金光(f,X,Y,v,晚):
    """熬糖口里那团金光，圆心和门外同一处（95,103，屋里图的坐标）。画法和面铺那面墙一样：一笔一笔横着碎开，一级一级落回墙色，没有边。锅和灶在它前头"""
    H,W=X.shape; 乱=碎(H,W,37,11,3); 细=碎(H,W,83,5,2); 灶=(X<107)&(Y>=103)|(X>=71)&(X<107)&(Y>=101)|(X<113)&(Y>=103)&(Y<105); 后=(f[...,3]>0)&~灶; s_=(1.12 if 晚 else 1.)*(1+.07*v)
    if not 晚: 后&=Y<104                                                                              # 白天只留灶口上头一片
    r=np.hypot((X-95)/(46*s_),(Y-103)/(np.where(Y<103,37,30)*s_)) if 晚 else np.hypot((X-91)/(33*s_),(Y-103)/(25*s_)); 级=8.2*(1-r)+1.0*乱+.4*细+.28*v; q=np.clip(np.round(级),0,7).astype(int)
    色_=np.array([np.array(c)*(晚色+(1-晚色)*min(.55,i/9)) if 晚 else np.array(c) for i,c in enumerate(金级)])[q].astype(float); 亮=f[...,:3].astype(float)
    画=后&(级>.5)&(色_@[.3,.55,.15]>亮@[.3,.55,.15]); 混=np.clip((级-.5)/2.2,0,1)[...,None]; 混=np.floor(混*4+.99)/4      # 最外两级让墙自己的砖纹透出来
    f[画,:3]=np.clip(亮+(色_-亮)*混,0,255)[画]
    缝=(f[...,3]>0)&(Y>=105)&(X>=107)&(X<109+((Y//3)%2)+(Y>118)); f[缝,:3]=(f[缝,:3]*0+np.where((X<108)[...,None],(62,30,26),(84,42,32))[缝]*(晚色 if 晚 else 1)).astype(np.uint8)      # 灶立在墙前头：右边一道影子
def 糖铺(出,晚=False):
    N=16; A,at=屋('sand_ji_s2','tang'); X0,Y0,X1,Y1=8,40,172,131; a=A[Y0:Y1,X0:X1]; H,W=a.shape[:2]; Y,X=np.mgrid[Y0:Y1,X0:X1]; m=a[...,:3].astype(int); 口=(m[...,0]>235)&(m[...,1]>185)&(Y>103)&(np.abs(X-88)<16); v=拍(N,9); F=[]; a=压晚(a) if 晚 else a; 乱=碎(H,W,51,11,3); R=66*(1.38 if 晚 else 1)
    for n in range(N):
        s_=1+.10*v[n]; r=np.hypot(X-88,(Y-122)*1.06)/(R*s_)-.09*乱; k=np.floor(np.clip(1-r,0,1)*5+.5)/5*(a[...,3]>0); 力=(.58 if 晚 else .34)*(1+.42*v[n]); c=a[...,:3].astype(float); g=c*(1+.40*力*k[...,None])+np.array((104,42,6))*力*k[...,None]*np.clip(c.max(-1,keepdims=True)/120,.35,1.1); f=a.copy(); f[...,:3]=np.clip(g,0,255); 金光(f,X,Y,v[n],晚); 柴火(f,口,n,N,6,v[n],-1,晚); F.append(f)
    收('糖铺炉火'+('_晚' if 晚 else ''),F,a,(at[0]+X0,at[1]+Y0),over=['main',2],inside=True,**时(晚))
def 糖灶(出,晚=False):
    """糖锅底下那座灶：炉口原来是一块平黄的长方形。火照亮口沿、锅底、灶脚；糖面鼓泡，冒一缕细汽"""
    N=16; b='sand_ji_s2'; p=next(p for p in fresh.walk(b,True)['props'] if p['id']=='糖锅'); im=糖锅.画(); 顶=22; a=np.zeros((顶+30,44,4),np.uint8); a[顶:,5:39]=im; H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W]; m=a[...,:3].astype(int); 实=a[...,3]>0
    口=实&(Y>=顶+18)&((m.sum(-1)<60)|(m[...,0]>220)); a0=a.copy(); a=压晚(a) if 晚 else a; v=拍(N,9); 乱=碎(H,W,5,7,2); F=[]
    for n in range(N):
        f=a.copy(); 距=np.hypot(X-21.5,(Y-(顶+25))*1.1)/((27 if 晚 else 19)*(1+.10*v[n]))-.08*乱; k=np.floor(np.clip(1.12-距,0,1)*5+.5)/5*(.95 if 晚 else .62)*(1+.28*v[n]); z=实&~口; g=np.clip(a[...,:3]*(1+.42*k[...,None])+np.array((96,40,8))*k[...,None]*np.where(Y>顶+10,1,np.where(Y>顶+2,.35,.25))[...,None],0,255); f[z,:3]=g[z]
        底=实&(Y==顶+10)&(np.abs(X-21.5)<8+2*v[n]+2*乱); f[底,:3]=np.where((np.abs(X-21.5)<4)[...,None],(188,96,46),(128,62,38))[底]      # 锅底缝里透出来的火
        柴火(f,口,n,N,8,v[n],-1,晚)
        面=实&(Y<顶+2)&(m[...,0]>200); f[面,:3]=np.clip(a[面,:3].astype(int)*(1.10 if 晚 else 1),0,255)
        for i,(x,t0) in enumerate(((12,0),(17,6),(23,11),(28,3),(15,9),(26,14))):               # 糖泡：鼓起来，破了
            q=(n-t0)%N
            if q<4: f[顶-(q in(1,2)),x,:]=(255,240,190,255); f[顶,x+1,:3]=(250,222,150)
            if q==3: f[顶,x-1,:3]=(214,152,72)
        D=汽(n,N,H,W,((17.,顶-.5,.5,.8,1.8),(26.,顶-.5,3.1,.5,1.2)),1.15); 上头=np.clip((顶-Y)/18,0,1)
        for 阈,色_,力 in ((.13,(196,160,132),80),(.24,(214,184,156),140),(.42+.2*上头,(236,212,184),190),(.7+.7*上头,(250,234,208),225)): z=(D>阈)&(Y<顶-1); f[z]=(*(int(c*q) for c,q in zip(色_,(1.,.88,.78) if 晚 else (1,1,1))),力)
        F.append(f)
    收('糖锅的灶'+('_晚' if 晚 else ''),F,a,(块[b][0]+p['at'][0]-5,块[b][1]+p['at'][1]-顶),over=['main',3],inside=True,**时(晚))
def 灶炭(出):
    b='sand_qu_x2'; p=next(p for p in fresh.walk(b,True)['props'] if p['id']=='淘家的灶'); a=np.array(Image.open(G/f'art/newlook/areas/{b}/props/淘家的灶.png').convert('RGBA')); N=16; H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W]; m=a[...,:3].astype(int); 膛=(X>=8)&(X<20)&(Y>=13)&(Y<27); v=拍(N,41); F=[]
    点_=[(10,25),(12,24),(13,25),(14,25),(15,24),(17,25),(11,26),(16,26)]
    for n in range(N):
        f=a.copy(); r=np.hypot(X-13.5,(Y-25)*1.1); k=np.floor(np.clip(1-r/(9+2*v[n]),0,1)*3+.5)/3; f[膛,:3]=np.clip(a[膛,:3]+np.array((58,18,6))*k[膛][:,None]*(1+.3*v[n]),0,255); 圈_=(m[...,0]-m[...,2]>50)&(X>5)&(X<23)&(Y>16)&(Y<27); f[圈_,:3]=np.clip(a[圈_,:3]*(1.12+.10*v[n]),0,255)
        for i,(x,y) in enumerate(点_): q=np.sin(2*np.pi*(n/N)*(1+i%2)+i*1.9); f[y,x,:3]=(236,140,58) if q>.55 else (196,82,34) if q>-.2 else (128,46,28)
        F.append(f)
    收('淘家灶里的炭',F,a,(块[b][0]+p['at'][0],块[b][1]+p['at'][1]),over=['main',3],inside=True)
def 主():
    for i,(x,y) in enumerate(((1671,538),(2361,584),(2716,598))): 矿灯(f'矿道油灯{i+1}',(x,y),1,21+i*9)
    a=取(2010,100,360,160); m=a[...,:3].astype(int); 眼=(m[...,0]>215)&(m[...,1]>95)&(m[...,2]<90); 眼&=np.arange(160)[:,None]<150; ys,xs=np.nonzero(眼); 组=[]
    for x,y in zip(xs,ys):
        for g in 组:
            if abs(g[0][0]-x)<12 and abs(g[0][1]-y)<12: g.append((x,y)); break
        else: 组.append([(x,y)])
    组=[g for g in 组 if len(g)>3]; print('火眼',[(len(g),int(np.mean([q[0] for q in g]))+2010,int(np.mean([q[1] for q in g]))+100) for g in 组])
    for i,g in enumerate(组): 火眼(f'龙窑火眼{i+1}',(int(round(np.mean([q[0] for q in g])))+2010,int(round(np.mean([q[1] for q in g])))+100),50+i*5)
    # 屋里
    N=12
    for 晚 in (False,True): 面铺(出,晚); 糖铺(出,晚); 糖灶(出,晚)
    灶炭(出)
    A,at=屋('sand_yaopo','yao')
    for i,(x,y) in enumerate(((206,206),(478,105))):
        a=A[y-42:y+38,x-42:x+42]; m=a[...,:3].astype(int); 口=(m[...,0]>240)&(m[...,1]>205)&(np.abs(np.arange(84)-42)<9)&(np.abs(np.arange(80)-42)<10)[:,None]; v=拍(N,60+i*4,.9); X,Y,d=圈((80,84),(0,0),(42,42),38,1.,30+i); F=[]
        ys,xs=np.nonzero(口); 列=range(xs.min(),xs.max()+1); 洞=口.copy()
        for q in 列:                                                     # 洞口里头：从亮的往上，一直到砖圈
            for p in range(ys.max(),ys.min()-9,-1):
                if p>ys.min()-1 or m[p,q].sum()<330 or 口[p,q]: 洞[p,q]=True
                else: break
        ys=np.nonzero(洞.any(1))[0]; 底_=ys.max()+1; h=len(ys); Yy,Xx=np.mgrid[0:80,0:84]
        for n in range(N):
            f=a.copy(); f[...,:3]=照(a,台阶(d)*(a[...,3]>0),v[n],(255,130,50),.20); t=n/N*6.283; f[洞,:3]=(150,58,24); 上=底_-Yy-.5
            for 色_,k in ((橙,.92),(黄,.70),(白,.46)): 高=h*k+1.3*np.sin(Xx*1.25+2*t)+.9*np.sin(Xx*.7-t+i)+.9*v[n]; f[洞&(上<高),:3]=色_
            F.append(f)      # 窑里是白热的，只有上沿在抖
        两份(f'窑里火眼{i+1}',F,a,(at[0]+x-42,at[1]+y-42),(42,42),40,v,.7,over=['main',2])
    A,at=屋('sand_qu_s2','gang'); x,y=187,352; a=A[y-30:y+5,x-30:x+30]; m=a[...,:3].astype(int); 口=(np.abs(np.arange(60)-30)<6)&(m[...,0]>100)&(m[...,0]-m[...,2]>60)&(np.arange(35)[:,None]>20); print('缸屋炉口',口.sum()); v=拍(N,31); X,Y,d=圈((35,60),(0,0),(30,30),26,1.,40); F=[]
    for n in range(N): f=a.copy(); f[...,:3]=照(a,台阶(d)*(a[...,3]>0),v[n],力=.24); 炉膛(f,(0,0),口,n,N,2,炭); F.append(f)
    收('缸屋小炉',F,a,(at[0]+x-30,at[1]+y-30),over=['main',2],inside=True)
    for 名,哪,(x,y),R,更 in (('淘家油灯','室内',(206,112),44,dict(over=['main',2],inside=True)),('淘家窗里的灯','前墙',(207,114),20,dict(over=['main',6],fades='sand_qu_x2/tao'))):
        A,at=屋('sand_qu_x2','tao',哪); a=A[y-46:y+44,x-50:x+50]; m=a[...,:3].astype(int); 芯=(m.sum(-1)>590)&(np.abs(np.arange(100)-50)<6)&(np.abs(np.arange(90)-44)<13)[:,None]; ys,xs=np.nonzero(芯); print(名,len(xs),xs.min(),xs.max(),ys.min(),ys.max()); N_=16; v=拍(N_,77 if R>30 else 78); X,Y,d=圈((90,100),(0,0),(int(xs.mean()),int(ys.mean())),R,1.,55); 净=a.copy(); F=[]
        for q,p in zip(ys,xs): 净[q,p]=a[max(ys.min()-2,0),int(round(xs.mean()))]
        x_,y_=int(round(xs.mean())),int(ys.max()); h=int(ys.max()-ys.min()+1); 宽=(xs.max()-xs.min())/2
        for n in range(N_):
            f=净.copy(); f[...,:3]=照(净,台阶(d)*(a[...,3]>0),v[n],力=.20); t=n/N_*6.283; H_=h+1.2*v[n]; Yy,Xx=np.mgrid[0:90,0:100]; u=(y_+.5-Yy)/H_; 偏=x_+1.5*np.clip(u,0,1)**2*(np.sin(2*t)+.5*np.sin(3*t+1)); w_=宽*np.clip(1.08-u,0,1)**.8+.35
            for 色_,s,k in ((橙,1.,1.),(黄,.92,.9),(白,.74,.62)): f[(u>=0)&(u<=s)&(np.abs(Xx-偏)<=w_*k)&((a[...,3]>0)),:3]=色_
            if 哪=='前墙': 栅=(m.sum(-1)<110); f[栅]=a[栅]
            F.append(f)
        收(名,F,a,(at[0]+x-50,at[1]+y-46),**更)
    (FO/'火.json').write_text(json.dumps(出,ensure_ascii=False,indent=1)+'\n'); return 出
if __name__=='__main__':
    for e in 主(): print(e['pic'],e['at'],e['size'],e['cells'])
