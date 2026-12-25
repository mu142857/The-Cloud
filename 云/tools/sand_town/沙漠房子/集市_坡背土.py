"""集市两道大坡背后的土（镇 6170～6800 的西坡、9300～9910 的东坡，就是大台阶背后那块三角）。
照游戏里的镜头算过：平地街面底下最多露七十来格，那儿的晒土够用，不画；只有这两块露到两三百格。
每边压两层看得出是什么的土（一层河卵石，一层裂成块的砂岩），各埋一样东西：西边塌了半边的旧铺面拱，东边一截老护墙。比台阶暗，其余留安静。
在 land/集桥.py 出的 main.png 上画，只动坡底下的土；画埋着的东西借 land/埋物.py，不改它。集桥.py 重跑后要再跑一遍这个。
另修三处硬伤：两道坡脚下土竖着一刀切断（坡脚）；水窖东头斜道的顶边和洞口（斜道）。land/窖土.py 重跑后也要再跑一遍这个。
  集市_坡背土.py     出 待审/集市/坡背土/<块>_main.png"""
import sys,os; from pathlib import Path; H=Path(__file__).resolve().parent; sys.dont_write_bytecode=True; sys.path[:0]=[str(H.parent/'land'),str(H.parent)]
from 集桥 import *; import 埋物 as M; from 埋物 import EARTH
原夹=CLOUD/'art/sand_town/逆光/集市'; 出夹=CLOUD/'art/sand_town/沙漠房子/待审/集市/坡背土'; BLK={b['id']:b['rect'] for b in J['blocks']}
E_=lambda B,m,l: L(B,m,np.maximum(l,.205),EARTH,0)
def 拼(名='main',夹=None):
    a=np.zeros((Y1-Y0,X1-X0,4),np.uint8)
    for k,(x,y,w,h) in BLK.items():
        p=(原夹/k/f'{名}.png') if 夹 is None else 夹/f'{k}_{名}.png'
        if not p.exists(): p=原夹/k/f'{名}.png'
        if p.exists(): q=np.array(Image.open(p).convert('RGBA')); t=max(y,Y0); a[t-Y0:y+h-Y0,x-X0:x-X0+w]=q[t-y:]
    return a
def 带(B,clip,线,厚_,seed,断=.0):
    """一层土的上下沿：线(X) 是上沿；厚薄慢慢变，有几处捏没了。返回（在不在、离上沿几格、这里多厚）"""
    X,Y=B.X,B.Y; y=线(X)+5*wave(X,190,seed)+2.4*wave(X,53,seed+1)+1.1*wave(X,13,seed+2); t=厚_*(.72+.5*bn(X,0*Y,120,9,seed+3))+1.6*bn(X,0*Y,17,9,seed+4); t=np.where(bn(X,0*Y,150,9,seed+5)<断-1,t*0,t); d=Y-y; return clip&(d>=0)&(d<t)&(t>3),d,t
def 融(B,clip,d,t,seed,深=16):
    """层底下的土压暗一线，往下散开：上头那层压着它。"""
    X,Y=B.X,B.Y; k=clip&(d>=t)&(d<t+深); lab=KG.rgb2lab(B.a[k][:,:3]); q=np.clip(1-(d[k]-t[k])/深,0,1); lab[:,0]=np.maximum(lab[:,0]-.045*np.floor(q*3.99)/3,.205); B.a[k,:3]=KG.lab2rgb(lab)
def 卵石(B,clip,线,厚_,seed,l=.335):
    """老河床：圆石头大大小小挤在一层里，朝天的一边亮，底下压着黑缝；层边上有几颗散出去。"""
    X,Y=B.X,B.Y; m,d,t=带(B,clip,线,厚_,seed); 融(B,clip,d,t,seed); E_(B,m,.262+.012*(bn(X,Y,15,4,seed+6)>.1)); r=np.random.default_rng(seed); x=X.min()-6
    石=[]
    while x<X.max()+8:
        i=int(np.clip(x-X.min(),0,X.shape[1]-1)); top=float((Y-d)[0,i]); th=float(t[0,i])
        y=top+r.uniform(1,4)
        while y<top+th-1 and th>3: s=r.choice([2.4,3.4,4.6,6.4],p=[.34,.34,.22,.10]); 石.append((x+r.uniform(-3,3),y+s*.5,s*r.uniform(1.,1.45),s*r.uniform(.72,.95),r.uniform(-.3,.3))); y+=s*1.55+r.uniform(-.5,1.6)
        x+=r.uniform(6,10)
    石+=[(x+r.uniform(-20,20),y+r.uniform(10,22)*r.choice([-1,1]),a*.6,b*.6,c) for x,y,a,b,c in 石[::13]]
    r.shuffle(石)
    for cx,cy,a,b,c in 石:
        i0,i1=int(max(cx-a-3-X.min(),0)),int(max(cx+a+4-X.min(),0)); j0,j1=int(max(cy-b-3-Y.min(),0)),int(max(cy+b+4-Y.min(),0)); s=np.s_[j0:j1,i0:i1]; x,y=X[s]-cx,Y[s]-cy
        if x.size==0: continue
        u,v=x*math.cos(c)+y*math.sin(c),-x*math.sin(c)+y*math.cos(c); e=(np.abs(u)/a)**2.4+(np.abs(v)/b)**2.4; o=(e<1)&clip[s]; k=l+.030*(cellrand(int(cx*7),int(cy*5),seed)-.5)*2; q=np.where(v<-b*.35,k+.050,np.where(v>b*.45,k-.050,k))-.018*(u>a*.5); W=SimpleNamespace(X=X[s],Y=Y[s])
        z=np.zeros(X.shape,bool); z[s]=o; f=np.zeros(X.shape); f[s]=q; g=np.zeros(X.shape,bool); g[s]=(e<1.5)&(v>0)&clip[s]&~o; E_(B,g,.225); E_(B,z,f)
def 砂岩(B,clip,线,厚_,seed,l=.350):
    """一层硬砂岩：裂成一块一块，宽窄不一；上沿接到一线光，底下掏空了压着影子；有几块掉了，留下黑坑和滚下去的碎块。"""
    X,Y=B.X,B.Y; m,d,t=带(B,clip,线,厚_,seed); 融(B,clip,d,t,seed,20); r=np.random.default_rng(seed); e=[X.min()-20]
    while e[-1]<X.max()+30: e.append(e[-1]+r.choice([r.uniform(9,16),r.uniform(18,34),r.uniform(36,58)]))
    e=np.array(e); jx=X+.22*d+1.6*bn(X,Y,9,6,seed+7); i=np.clip(np.searchsorted(e,jx)-1,0,len(e)-2); f=jx-e[i]; w=e[i+1]-e[i]; 掉=cellrand(i,3,seed+8)>.86; dy=(cellrand(i,4,seed+9)-.5)*4; dd=d-dy; 底=t-dy*.4-5*(cellrand(i,5,seed+10)>.6)-2.5*np.clip(1-np.minimum(f,w-f)/4,0,1); m=clip&(dd>=0)&(dd<底)&(t>3); 半=np.floor(dd/np.maximum(t,1)*2.2+.35*cellrand(i,9,seed))
    q=l+(cellrand(i,1,seed+11)-.5)*.045+.016*(cellrand(i*3+半,2,seed+12)-.5)*2+.012*(bn(X,Y,23,3,seed+13)>.25)-.016*(bn(X,Y,19,2.4,seed+14)>.45); q=q+.055*(dd<1.3)+.022*((dd>=1.3)&(dd<3))-.030*(底-dd<3)-.020*(w-f<2.4)+.018*(f<1.6)
    q=np.where((np.mod(dd/np.maximum(t,1)*2.2+.35*cellrand(i,9,seed),1)*t/2.2<1)&(dd>4)&(bn(X,Y,31,9,seed+15)>-.1),q-.045,q); q=np.where((f<1)&(bn(X,Y,9,7,seed+16)>-.5),.235,q); E_(B,m&~掉,q); E_(B,m&掉,.232+.016*(dd>底*.6)+.014*(bn(X,Y,9,4,seed+17)>.2))
    for k in np.unique(i[掉&m]):
        a=float((e[k]+e[k+1])/2)
        if X.min()+30<a<X.max()-30: j=int(a-X.min()); M.rock(B,clip,a+r.uniform(-6,6),float((Y-d)[0,j]+t[0,j]+r.uniform(8,15)),r.uniform(13,20),r.uniform(9,13),seed+50+int(k),None,l-.02,1.,2,False,.4,False)
from types import SimpleNamespace
def 静(B,clip):
    """原来那几摊边缘很硬的糊斑收掉：大块的深浅只留三成，细纹不动。"""
    lab=KG.rgb2lab(B.a[...,:3]); l=np.where(clip,lab[...,0],0); w=clip.astype(float)
    def 糊(a,n):
        c=np.cumsum(np.pad(a,((n+1,n),(0,0))),0); a=(c[2*n+1:]-c[:-2*n-1]); c=np.cumsum(np.pad(a,((0,0),(n+1,n))),1); return c[:,2*n+1:]-c[:,:-2*n-1]
    for n in(5,): s=糊(l,n)/np.maximum(糊(w,n),1); 
    均=l[clip].mean(); lab[...,0]=np.where(clip,np.maximum(lab[...,0]-.7*(s-均),.205),lab[...,0]); B.a[clip,:3]=KG.lab2rgb(lab)[clip]
def 旧铺面(B,clip,cx,yb,w,h,seed):
    """塌了半边的旧铺面拱：形借 埋物.cell，砖提亮到看得出一块块，外圈那道硬黑边化进土里，塌下来的土接回旁边的土色。"""
    c=B.a.copy(); M.cell(B,clip,cx,yb,w,h,seed,None,1); X,Y=B.X,B.Y; u=(X-cx)/(w/2); yy=np.clip(yb-Y,0,None); R=(np.abs(u)**2.3+(yy/h)**2.3)**(1/2.3); T=9/(w/2); lab=KG.rgb2lab(B.a[...,:3]); 旧_=KG.rgb2lab(c[...,:3]); l=lab[...,0]; 砖=clip&(Y<yb)&(R>=1-.02)&(R<1+T*1.05)&(l>.235)&(u<.62+.1*bn(X,Y,15,11,seed+8)); l=np.where(砖,l+.062-.02*(u>.2),l)
    外=clip&(Y<yb)&(R>=1+T*1.05)&(R<1+T*1.75)&(l<.235); l=np.where(外,旧_[...,0]-.028*(R<1+T*1.35),l); 里_=clip&(Y<yb)&(R<1)&~砖; l=np.where(里_&(l>.243),l+.022,l); ht=h*np.interp(u,[.10,.30,.55,.80,1.2],[0,.16,.46,.98,1.35]); 高=ht-yy+2.5*bn(X,0*Y,13,9,seed+7); 土=clip&(u>.1)&(高>0)&(Y<yb+3)&(R<1+T*1.6)&(l<.262)&~砖; 界_=1+T*(.2+.9*bn(X,Y,13,9,seed+20)); 土2=土&(R<界_); 围=clip&(R>1.25)&(R<1.6)&(Y<yb); 中=np.median(旧_[围],0); l=np.where(土2,中[0]-.012+.034*(高<2.5)-.014*(高>14)-.010*(高>34)+.016*(bn(X,Y,11,5,seed+21)>.2)-.030*(bn(X+.8*Y,Y,17,3.4,seed+22)>.42),l); 化=土&~土2; l=np.where(化,旧_[...,0]-.010,l); 外|=化|土2
    空=clip&(Y<yb)&((1-R)*h>8)&~土; 露=np.zeros(X.shape,bool)
    for a,b,p_,q_ in ((-.02,.30,19,11),(.17,.62,17,10),(-.52,.40,9,13)): 露|=((X-cx-a*w/2)/p_)**2+((yy-b*h)/q_)**2+.5*bn(X,Y,11,7,seed+23)<1
    露&=空; 行=np.floor(yy/6); 列=np.mod(X+6*np.mod(行,2)+2*cellrand(行,1,seed),13); 缝=(np.mod(yy,6)<1)|(列<1); 砖色=.262+.022*(cellrand(np.floor((X+6*np.mod(行,2))/13),行,seed+25)-.5)
    l=np.where(空,.226+.012*(bn(X,Y,31,15,seed+24)>.1)-.012*(yy>h*.72),l); l=np.where(露,np.where(缝,.222,砖色),l); 沿=空&~露&np.roll(露,1,0); l=np.where(沿,.250,l); l=np.where(空&(yy<5),l-.012,l)
    架=clip&(np.abs(X-cx+w*.12)<w*.17)&(np.abs(yy-h*.60-.03*(X-cx))<1.6)&里_; l=np.where(架,np.where(yy>h*.60+.03*(X-cx),.345,.262),l); lab[...,0]=np.where(clip,l,lab[...,0]); q=外|砖|里_|土|空; 罐=[(cx-w*.19,8,11),(cx-w*.11,6,8)]; lab[...,1]=np.where(外,np.where(土2,中[1],旧_[...,1]),lab[...,1]); lab[...,2]=np.where(外,np.where(土2,中[2],旧_[...,2]),lab[...,2]); B.a[q,:3]=KG.lab2rgb(lab)[q]; [M.jar(B,clip,x,round(yb-h*.60-.03*(x-cx))-1,a,b,seed,-1,.300) for x,a,b in 罐]; [M.jar(B,clip&~土,cx+f*w/2,yb-1,a,b,seed,-1,.305) for f,a,b in ((-.60,13,19),(-.33,18,27),(-.02,11,14))]
def 去草(B,z):
    """土面上原来那几棵草收掉，拿旁边十几格的土补上。"""
    lab=KG.rgb2lab(B.a[...,:3]); g=z&(lab[...,1]<.012)&(lab[...,2]>.03); g=M.grow(g,1)&z
    for k in (14,-14,23,-23): c=np.roll(B.a,k,1); o=g&~np.roll(g,k,1)&np.roll(z,k,1); B.a[o]=c[o]; g&=~o
def 草(B,clip,x,y,叶):
    """石缝里的一小丛：从一个根上分出几片，朝光的两片亮。"""
    from 集细 import 草色
    for k,(dx,dy) in enumerate(叶):
        n=max(abs(dx),abs(dy))
        for t in range(n+1):
            i,j=x+round(dx*(t/n)**1.5)-int(B.X[0,0]),y+round(dy*t/n)-int(B.Y[0,0])
            if clip[j,i]: B.a[j,i,:3]=草色[min(3+k%3+(t>n*.6),len(草色)-1)]
def 坡(A,x0,x1,西):
    y0,y1=840,1440; B=Board(x0,y0,x1-x0,y1-y0); s=np.s_[y0-Y0:y1-Y0,x0-X0:x1-X0]; B.a=A[s].copy(); X,Y=B.X,B.Y; g=ground(B.xs)[None]; room,_,_=cave(X,Y); d=Y-g; 界=np.where((B.xs>=A0)&(B.xs<A1)|(B.xs>A2)&(B.xs<=A3),24,96+6*wave(B.xs,40,31))[None]; 界=界+3*bn(X,Y,17,7,33)
    clip=(d>界)&~room&~cellar(X,Y)&(B.a[...,3]>0); 去草(B,(d>6)&(界<60)&~room&(B.a[...,3]>0)); 静(B,clip)
    if 西: 砂岩(B,clip,lambda X:1010+.10*(X-8130),19,4101); 卵石(B,clip,lambda X:1236+.05*(X-8130),21,4111); 旧铺面(B,clip,8338,1214,158,84,4121); 草(B,clip,8185,1026,((-4,4),(-2,7),(1,9),(3,5)))
    else: 砂岩(B,clip,lambda X:1292-.06*(X-11260),20,4201); 卵石(B,clip,lambda X:1040-.09*(X-11500),19,4211); M.wall(B,clip,11602,11768,1128,1216,4221,None,.325,3,3); 草(B,clip,11700,1172,((-5,-3),(-3,-6),(0,-8),(3,-5),(6,-2)))
    A[s]=B.a; return clip
def 坡脚(A,边,往):
    """坡背后的土和河床底下的土在一条竖线上换了种。把河床那边的层一条一条插进坡里来：每层伸进来的长短不一样，头是尖的。往 = 坡在线的哪一边。"""
    x0,x1=(边-150,边+20) if 往<0 else (边-20,边+150); y0,y1=1395,1790; B=Board(x0,y0,x1-x0,y1-y0); s=np.s_[y0-Y0:y1-Y0,x0-X0:x1-X0]; B.a=A[s].copy(); 原=B.a.copy(); X,Y=B.X,B.Y; g=ground(B.xs)[None]; e=(X-边)*往; clip=(e>=0)&(Y-g>30)&(B.a[...,3]>0)
    顶=1450.; 收=np.clip(e/25,0,1); 源y=Y+收*(-.10*e+2.2*wave(X,41,4302)); 源y=np.clip(np.round(np.where(源y<顶,2*顶-源y,源y)),1395,Y1-1).astype(int); 源x=np.round(边-往*(1+e)).astype(int); q=A[源y-Y0,np.clip(源x-X0,0,A.shape[1]-1)]
    层=np.floor((Y+.12*e+3*wave(X,37,4303))/11); 片=(Y+.12*e+3*wave(X,37,4303))/11-层; 长=(26+96*cellrand(层,0*Y+往,4304)**1.3)*(1-np.abs(2*片-1)**2.2*.55); 插=clip&(e<长+7*bn(X,Y,11,3,4305))&(q[...,3]>0)&(KG.rgb2lab(q[...,:3].astype(np.uint8))[...,0]<.385); B.a[插]=q[插]
    头=clip&~插&(np.roll(插,2,0)|np.roll(插,1,0)); lab=KG.rgb2lab(B.a[...,:3]); lab[...,0]=np.where(头,np.maximum(lab[...,0]-.022,.205),lab[...,0])      # 每条底下压一线影
    混=np.clip(1-e/120,0,1)*插*0+np.clip(1-e/130,0,1)*(clip&~插); 目=KG.rgb2lab(q[...,:3].astype(np.uint8)); lab[...,1]+=(np.median(目[插][:,1])-lab[...,1])*np.round(混*5)/5*.7; lab[...,2]+=(np.median(目[插][:,2])-lab[...,2])*np.round(混*5)/5*.7; B.a[...,:3]=np.where(clip[...,None],KG.lab2rgb(lab),B.a[...,:3]); B.a[~clip]=原[~clip]; A[s]=B.a
def 斜道(A):
    """水窖上来的斜道：顶边原来是一条直线切进沙里。改成砌的：从拱圈接着往上，一块一块的石头顺着坡砌到地面，出口那块最大；石头底下压影子，道里的墙有石头层，越靠口越亮。"""
    x0,x1,y0,y1=10326,10570,1424,1600; B=Board(x0,y0,x1-x0,y1-y0); s=np.s_[y0-Y0:y1-Y0,x0-X0:x1-X0]; B.a=A[s].copy(); X,Y=B.X,B.Y; room,_,cf=cave(X,Y); xs=B.xs; rf=at(PIT,xs)-66+2.5*wave(xs,40,1822)+1.2*wave(xs,9,1823); bed=np.round(at(BED,xs)); 有=B.a[...,3]>0
    口左=10506; 斜=(rf[1:]-rf[:-1]).mean(); n=1/math.sqrt(1+斜*斜); t=(X-10366)*n+(Y-np.interp(10366,xs,rf))*斜*n; d=(Y-rf[None])*n                              # t 顺着坡，d 离顶边多远（往里为正）
    t=t+400; 切=[0.]; r_=np.random.default_rng(44)
    while 切[-1]<900: 切.append(切[-1]+r_.choice([r_.uniform(12,16),r_.uniform(18,25)]))
    切=np.array(切); k=np.clip(np.searchsorted(切,t)-1,0,len(切)-2); w=t-切[k]; 宽=切[k+1]-切[k]; 厚=9.5+1.0*(cellrand(k,1,4401)-.5)*2; 凸=.7*(cellrand(k,2,4401)-.5)*2; 石=有&(X>10364)&(X<口左+7)&(d<2.5+凸)&(d>-厚+凸)&(Y>=bed[None]-0)&~((cellrand(k,3,4401)>.90)&(d<-3)); 缝=(w<1.1)
    角=(np.minimum(w,宽-w)<1.5)&(np.minimum(d+厚-凸,2.5+凸-d)<1.2); 石&=~角
    里=room&(Y>rf[None]+2)&(X>10364)&有; 口亮=np.clip((X-10410)/110,0,1)*np.clip(1-(Y-bed[None])/90,0,1)
    # 墙：石头一层层平着砌，只露几片，别处抹着泥；墙脚沿着台阶磨得光一点
    行=np.floor((Y+1.5*wave(X,53,4402))/12); fy=np.mod(Y+1.5*wave(X,53,4402),12); u=X+19*cellrand(行,0,4403); 列=np.floor(u/23); fx=np.mod(u,23); 露=bn(X,Y,57,31,4404)+.35*bn(X,Y,13,9,4405)>.02; lab=KG.rgb2lab(B.a[...,:3]); 下=cf[None]-Y
    dl=np.where(露,.024*(cellrand(列,行,4406)-.5)*2+.018*(fy<2)-.036*((fy>11)|(fx<1)),.008*(bn(X,Y,19,7,4407)>.3))+.075*np.floor(口亮*5)/5-.050*np.clip(1-(d-2)/9,0,1)-.018*((下<6)&(下>=0)); 台=KG.rgb2lab(B.a[...,:3])[...,0]>.50; q=里&~台&(Y<cf[None]); lab[...,0]=np.where(q,np.clip(lab[...,0]+dl,.215,.58),lab[...,0]); lab[...,2]=np.where(q,lab[...,2]+.012*口亮,lab[...,2])
    B.a[q,:3]=KG.lab2rgb(lab)[q]
    晒=np.clip((bed[None]+34-Y)/30,0,1); l=.335+.055*(cellrand(k,4,4401)-.5)+.040*(d<-厚+凸+2)+.20*np.floor(晒*4)/4-.045*(d>0)-.03*(w>宽-2)+.02*(w<3)*(w>1.1)+.012*(bn(X,Y,9,5,4408)>.3); l=np.where(缝,l-.075,l); L(B,石,np.clip(l,.215,.74),STONE,0)
    影=有&~石&~里&(np.roll(np.roll(石,2,0),2,1)|np.roll(石,1,1)|np.roll(石,1,0)); lab=KG.rgb2lab(B.a[...,:3]); lab[...,0]-=.04; B.a[影,:3]=KG.lab2rgb(lab)[影]
    A[s]=B.a
def 护坡(A):
    """东口路边那道平土坎（第四轮 21）：早先砌过一截护坡石，从桥头一直护到车马门底下，后来往东越塌越矮，散下来几块半埋在土里。只画在背阴的土上，晒着的那层不碰。"""
    import 桥石
    x0,x1,y0,y1=11868,12150,880,968; B=Board(x0,y0,x1-x0,y1-y0); s=np.s_[y0-Y0:y1-Y0,x0-X0:x1-X0]; B.a=A[s].copy(); X,Y=B.X,B.Y; lab=KG.rgb2lab(B.a[...,:3]); 暗=(B.a[...,3]>0)&(lab[...,0]<.36)&~((lab[...,1]<0))&~((X<11918)&(Y<896)); xs=B.xs
    顶=np.array([Y[:,0][c.argmax()] if c.any() else y0 for c in (暗&np.roll(暗,-3,0)).T],float); 顶=np.maximum(np.array([np.median(顶[max(0,i-3):i+4]) for i in range(len(顶))]),y0); 高=np.interp(xs,[11868,11884,11930,11962,11990,12014,12040,12066],[30,36,38,42,27,29,13,0]); 底=顶+高+3*wave(xs,23,771)
    比=1.45; XX,YY=X*比,(Y+1.2*wave(X,47,770)-880)*比+1372; M=桥石.大(XX,YY,gap=(1.,2.8),rad=(3.,7.),rough=1.3); mx,my=M.cx/比,(M.cy-1372)/比+880; 心=np.interp(mx,xs,底)-my; 在=(心>2-5*(M.R(71)-.5))&~((M.R(73)>.80)&(mx>11950))&(mx<12062); z=暗&在&(M.d>0); 缝=暗&在&~z
    l=.335-.030*np.clip((Y-顶[None])/40,0,1)+桥石.石光(M,XX,YY,np.full(X.shape,.6),1.)+.03*(Y-顶[None]<2.5); E=lab[...,0]
    lab[...,0]=np.where(缝,np.maximum(E-.040,.205),E); 影=暗&~z&~缝&(np.roll(z,2,0)|np.roll(z,1,0)|np.roll(np.roll(z,2,0),-2,1)); lab[...,0]=np.where(影,np.maximum(lab[...,0]-.032,.205),lab[...,0]); B.a[...,:3]=np.where((缝|影)[...,None],KG.lab2rgb(lab),B.a[...,:3]); L(B,z,np.clip(l,.225,.46),STONE,0)
    r=np.random.default_rng(77)
    for x,d,a,b,c in((12001,12,9,5.5,.35),(12030,9,7,4.6,-.3),(12049,17,10,6,.18),(12078,7,6,4,-.5),(12093,14,8,5,.12),(12121,10,5,3.4,.4)):                                                  # 滚下来的几块，下半截埋在土里
        y=float(np.interp(x,xs,底))+d*.6; u=(X-x)*math.cos(c)+(Y-y)*math.sin(c); v=-(X-x)*math.sin(c)+(Y-y)*math.cos(c); q=(np.abs(u)<=a-(np.abs(v)>b-1.5)*1.5)&(v>=-b)&(v<=b*.35+.9*wave(X,5,int(x)))&暗; L(B,q,.325+.045*(v<-b+1.6)-.035*(u>a*.45)-.03*(v>0)+.014*(bn(X,Y,7,4,int(x))>.2),STONE,0); g=暗&~q&np.roll(q,2,0); lb=KG.rgb2lab(B.a[...,:3]); lb[...,0]=np.maximum(lb[...,0]-.03,.205); B.a[g,:3]=KG.lab2rgb(lb)[g]
    A[s]=B.a
def 硬伤(A): 坡脚(A,A1,-1); 坡脚(A,A2,1); 斜道(A)
def 主():
    A=拼(); 旧=A.copy(); 坡(A,8060,8790,True); 坡(A,11232,11990,False); 硬伤(A)
    if '东口' in sys.argv: 护坡(A); global 出夹; 出夹=出夹.parent/'坡背土_东口'
    出夹.mkdir(parents=True,exist_ok=True); print('换了',int((A!=旧).any(-1).sum()),'轮廓变了',int((A[...,3]!=旧[...,3]).sum()))
    for k,(x,y,w,h) in BLK.items():
        p=原夹/k/'main.png'
        if not p.exists(): continue
        t=max(y,Y0); q=A[t-Y0:y+h-Y0,x-X0:x-X0+w]
        if (q!=旧[t-Y0:y+h-Y0,x-X0:x-X0+w]).any(-1).sum()>50: f=np.array(Image.open(p).convert('RGBA')); f[t-y:]=q; Image.fromarray(f).save(出夹/f'{k}_main.png',optimize=True); print(k)
if __name__=='__main__': 主()
