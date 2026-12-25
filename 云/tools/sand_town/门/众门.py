"""其余的门，一扇一个样，跟这家的手艺走。python3 -B 众门.py [名字…]，出 前墙、洞影、门_0…（木门五格，帘子八格）"""
import sys; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H)); from 门画 import *
R=H.parents[3]; ART=R/'cloud_steam/art/newlook/areas'; OUT=R/'云/art/sand_town/门'
开=(0,.36,.58,.8,1)
铁=hexs('1f1412','35231f','4e3630','6b4c42','8d6a59','b8937a'); 石=hexs('4b2b25','66413a','80574b','9a6e5d','b48872','cda68c'); 皮=hexs('4a2a1e','6b4130','8c5b41','a97655','c59372','ddb591'); 草=hexs('3f2a1a','5c4027','7a5835','96734a','b39162','cfb084')
def 腾(a,X0,X1,Y0,Y1,l=4,r=4,t=3,取=(6,7)):
    """旧门抹掉，用两边的墙补"""
    b=a.copy(); n=max(1,取[0])
    for y in range(Y0-t,Y1+1):
        for x in range(X0-l,X1+r):
            右=x>(X0+X1)//2; q=(X1+r-1-x) if 右 else x-(X0-l); q=q%(2*n); q=q if q<n else 2*n-1-q      # 照镜子翻过来补，墙上的纹路接得上，不会出一排小点
            sx=X1+r+q if 右 else X0-l-1-q
            if 0<=sx<a.shape[1] and 0<=y<a.shape[0] and b[y,sx,3]==255: a[y,x]=b[y,sx]
def 影子(a,X0,X1,Y0,Y1,边,地=False):
    s=np.zeros_like(a); 地色=hexs('6e4632','8b5a3c','c08a58','e3b47c')
    for y in range(Y0,Y1):
        for x in range(X0,X1):
            d=min(y-Y0,(x-X0)*1.6,(X1-1-x)*2.2+1); s[y,x]=(*影,255 if d<1 else 215 if d<3 else 150 if d<6 else 96)
    光=((.30,.74,.05),(.08,.46,-.04),(.52,.98,.06),(.18,.40,.07),(.42,.90,-.05),(.10,.70,.03))[X0%6]      # 每家的光照进来的地方不一样
    if 地:                                               # 帘子底下露着的一截：屋里的地，和从那头照过来的一片光
        for x in range(X0+2,X1-1):
            for y in range(Y1-9,Y1-4): s[y,x]=(*影,max(40,s[y,x,3]-(y-Y1+10)*14))
            f=(x-X0)/(X1-X0)
            for y in range(Y1-4,Y1): 亮_=光[0]+光[2]*(Y1-y)<f<光[1]+光[2]*(Y1-y); s[y,x]=(*地色[(3 if y>Y1-3 else 2) if 亮_ else 1 if y>Y1-3 else 0],255)
    box(s,X0,Y0,X0+2,Y1,边); box(s,X0,Y0,X1,Y0+2,边); box(s,X0+2,Y0+2,X1,Y0+3,影); return s
def 五格(a,leaf,X0,X1,Y0,Y1):
    F=[]
    for k in 开: c=np.zeros_like(a); c[Y0+2:Y1,X0+2:X1]=转开(leaf,k); F.append(c)
    return F
def 块石(a,x0,y0,x1,y1,seed,亮=3):
    """一块块码起来的石头边框：高矮不一，上沿亮、下沿暗、角磕掉"""
    r=rnd(seed); y=y0
    while y<y1:
        h=min(int(r.integers(5,9)),y1-y); t=亮+int(r.integers(-1,1)); j=int(r.integers(0,2))
        box(a,x0-j,y,x1,y+h,石[t]); box(a,x0-j,y,x1,y+1,石[min(5,t+1)]); box(a,x0-j,y+h-1,x1,y+h,石[max(0,t-2)])
        if r.random()<.5: put(a,x1-1,y,石[max(0,t-1)])
        if r.random()<.5 and h>5: box(a,x0+1,y+3,x0+3,y+4,石[t-1])
        y+=h
def 银行(a):
    X0,X1,Y0,Y1=109,132,194,231; 腾(a,X0,X1,Y0,Y1,5,5,4); 块石(a,X0-5,Y0-1,X0,Y1,5,4); 块石(a,X1,Y0-1,X1+4,Y1,8,2)
    x=X0-6
    for i,w in enumerate((8,9,8,9)):                      # 石过梁：四块，当中两块是楔子
        box(a,x,Y0-6,x+w,Y0,石[3+(i%2)]); box(a,x,Y0-6,x+w,Y0-5,石[5]); box(a,x,Y0-1,x+w,Y0,石[1]); box(a,x+w-1,Y0-5,x+w,Y0,石[1]); x+=w
    box(a,X0-5,Y1,X1+5,Y1+2,石[3]); box(a,X0-5,Y1,X1+5,Y1+1,石[4]); box(a,X0+6,Y1,X1-6,Y1+1,石[5]); a[Y0:Y1,X0:X1]=0
    w,h=X1-X0-2,Y1-Y0-2; l=木板门(w,h,[7,7,7],21,横=())   # 三块厚板，四道铁箍，钉子头一排，两把锁
    for y in (3,12,21,30):
        box(l,0,y,w,y+3,铁[2]); box(l,0,y,w,y+1,铁[4]); box(l,0,y+3,w,y+4,木[0])
        for x in range(2,w,4): put(l,x,y+1,铁[5]); put(l,x+1,y+1,铁[0])
    for y in (16,25): box(l,w-7,y,w-2,y+5,铁[1]); box(l,w-7,y,w-2,y+1,铁[4]); put(l,w-5,y+2,铜[3]); put(l,w-5,y+3,铁[0]); put(l,w-6,y+2,铜[1])
    return X0,X1,Y0,Y1,l
def 敲鼓(a):
    X0,X1,Y0,Y1=46,72,100,153; 腾(a,X0,X1,Y0,Y1,3,5,0)
    for y in range(Y0,Y1):                                # 门框两根带树皮的圆木
        j=(0,0,1,1,0,1,0,0,0,1)[(y//4)%10]
        for i,c in enumerate((4,3,2)): put(a,X0-3+i-(j if i==0 else 0),y,木[c+(1 if (y//6)%3==0 and i else 0)])
        for i,c in enumerate((4,3,1)): put(a,X1+i,y,木[c])
    box(a,X0-5,Y1,X1+6,Y1+2,木[4]); box(a,X0-5,Y1,X1+6,Y1+1,木[5]); box(a,X0+6,Y1,X1-8,Y1+1,木[6]); a[Y0:Y1,X0:X1]=0
    w,h=X1-X0-2,Y1-Y0-2; l=木板门(w,h,[6,6,6,6],33,横=(.05,.88)); cx,cy,r=w/2-.5,h*.42,10.2
    for y in range(h):                                    # 门当中蒙一张旧鼓皮：当鼓敲，敲门就是敲鼓
        for x in range(w):
            d=np.hypot(x-cx,y-cy)
            if d<r+1.2: l[y,x]=(*(木[1] if d>=r else 皮[1] if d>r-1.3 and y>cy else 皮[4] if d>r-1.3 else 皮[3]),255)
            if d<r-1.3: 
                q=np.hypot(x-cx-1,y-cy+1); l[y,x]=(*皮[4 if q<3.2 else 3 if q<6.5 or (x*3+y*7)%11==0 else 2],255)
    for i in range(12):
        t=i*np.pi/6; px,py=int(round(cx+np.cos(t)*(r-.6))),int(round(cy+np.sin(t)*(r-.6))); put(l,px,py,铜[2 if np.sin(t)<.3 else 1])
    for y in range(int(h*.68),int(h*.68)+9): put(l,w-5,y,草[3 if y%2 else 2]); 
    box(l,w-6,int(h*.68)+9,w-3,int(h*.68)+11,草[4]); 铰链(l,int(h*.08),L=6); 铰链(l,int(h*.8),L=6)
    return X0,X1,Y0,Y1,l
def 车马店(a):
    X0,X1,Y0,Y1=74,99,190,232; 腾(a,X0,X1,Y0,Y1,5,4,0,取=(1,1))
    for y in range(Y0,Y1):
        for i,c in enumerate((4,3,2)): put(a,X0-3+i,y,木[c+((y//7)%4==0)]); put(a,X1+i,y,木[3-i if i<3 else 1])
        if Y1-22<y<Y1-10: put(a,X1,y,木[6 if (y%3) else 5])      # 门框上被牲口蹭亮、啃过
    for x in range(X0-5,X1+5):
        for i in range(4): put(a,x,Y0-4+i,木[5 if i==0 else 1 if i==3 else 4 if (x//6+i)%3 else 3])
    box(a,X0-5,Y1,X1+5,Y1+2,石[3]); box(a,X0-5,Y1,X1+5,Y1+1,石[5]); a[Y0:Y1,X0:X1]=0
    w,h=X1-X0-2,Y1-Y0-2; l=木板门(w,h,[5,4,5,5,4],41,横=(.04,.9)); m=round(h*.44)
    box(l,0,m,w,m+2,影); box(l,0,m+2,w,m+4,木[5]); box(l,0,m+2,w,m+3,木[6]); box(l,0,m-3,w,m,木[4]); box(l,0,m-3,w,m-2,木[5])      # 上下两截，中间一道缝
    for i in range(12):                                   # 下半截一根斜撑
        x=round(2+i*(w-5)/11); y=m+6+i; box(l,x,y,x+3,y+2,木[4]); put(l,x,y,木[5]); put(l,x+2,y+2,木[0])
    for i,(x,y) in enumerate(((0,0),(-1,1),(-2,2),(-2,3),(-2,4),(-1,5),(4,0),(5,1),(6,2),(6,3),(6,4),(5,5))): put(l,w-11+x,m-11+y,铁[4 if i<2 else 3]); put(l,w-11+x,m-10+y,铁[1]) if i in (5,11) else None      # 旧铁环弯的把手
    box(l,w-11,m-12,w-6,m-11,铁[4]); 铰链(l,4,L=8); 铰链(l,m-7,L=5); 铰链(l,m+7,L=8); 铰链(l,h-6,L=8); return X0,X1,Y0,Y1,l
def 客栈(a):
    X0,X1,Y0,Y1=69,94,148,201; 腾(a,X0,X1,Y0,Y1,3,5,0)
    for y in range(Y0,Y1):
        j=(0,1,1,0,0,0,1,0)[(y//5)%8]
        for i in range(3+j): put(a,X0-1-i,y,泥[3 if i<2+j else 4]); put(a,X1+i,y,泥[2 if i<2+j else 1])
    box(a,X0-5,Y1,X1+5,Y1+2,石[2]); box(a,X0-5,Y1,X1+5,Y1+1,石[4]); a[Y0:Y1,X0:X1]=0; F=[]; h=Y1-Y0-9
    for s,荡 in ((0,0),(.3,.5),(.7,1),(1,1),(.55,2.6),(.1,3.2),(0,-2.4),(0,1.2)):
        c=np.zeros_like(a); r=rnd(12)
        for i in range(9):                                # 九根草绳，粗细长短都不一样，底下打个结、散着穗
            u=(i+.5)/9; x0=X0+1+u*(X1-X0-2); L=h+int(r.integers(-4,3)); 晚=.7+.6*r.random(); 色=int(r.integers(2,4)); 往=(-1 if u<.5 else 1)*(1-abs(u-.5)*1.3)
            for y in range(L):
                t=y/L; x=x0+往*s*9*t**.9+荡*t**1.7*晚; yy=Y0+4+y-round(2*s*t*abs(往)); xi=int(round(x))
                if not X0<=xi<X1 or yy>=Y1: continue
                k=色+(1 if (y+i*2)%6<2 else 0)-(2 if t<.08 else 0)-(1 if i%3==1 else 0); put(c,xi,yy,草[max(0,k)])
                if xi+1<X1: put(c,xi+1,yy,草[max(0,k-1)])
                if y==L-5: put(c,xi,yy,草[4]); put(c,min(X1-1,xi+1),yy,草[3])
        for x in range(X0,X1): put(c,x,Y0+2,木[6]); put(c,x,Y0+3,木[3]); put(c,x,Y0+4,木[1]) if x%2 else None
        F.append(c)
    return X0,X1,Y0,Y1,F
def 木框(a,X0,X1,Y0,Y1,seed,粗=3,梁=4,亮=4,旧=0,伸=5):
    """木头门框：两根立柱、一根过梁，砍得不直；过梁两头伸进墙里"""
    r=rnd(seed); 弯=[int(v) for v in np.cumsum(r.integers(-1,2,12))%2]
    for y in range(Y0,Y1):
        j=弯[(y//6)%12]
        for i in range(粗): put(a,X0-粗+i-j,y,木[max(0,亮+1-i-旧)]); put(a,X1+i,y,木[max(0,亮-i-旧)])
        if j: put(a,X0-1,y,木[1])
    for x in range(X0-伸,X1+伸-1):
        d=弯[(x//7)%12] if abs(x-(X0+X1)/2)>5 else 0
        for i in range(梁): put(a,x,Y0-梁+i+(d if i==0 else 0),木[max(0,(亮+1 if i==d else 1 if i==梁-1 else 亮 if (x//5+i)%4 else 亮-1)-旧)])
def 泥框(a,X0,X1,Y0,Y1,色=泥,亮=3):
    for y in range(Y0,Y1):
        j=(0,0,1,1,0,1,0,0,0,1)[(y//4)%10]
        for i in range(3+j): put(a,X0-1-i,y,色[min(5,亮+(1 if i==2+j else 0))]); put(a,X1+i,y,色[max(0,亮-1-(1 if i==2+j else 0))])
def 槛(a,X0,X1,Y1,色,伸=5):
    """踩低了的门槛"""
    box(a,X0-伸,Y1,X1+伸,Y1+2,色[3]); box(a,X0-伸,Y1,X1+伸,Y1+1,色[4]); box(a,X0+5,Y1,X1-6,Y1+1,色[5]); box(a,X0-伸,Y1+1,X1+伸,Y1+2,色[1]); a[a[...,3]==0]=0
def 混(l,c,k,m=None):
    q=(l[...,3]>0) if m is None else m&(l[...,3]>0); l[q,:3]=(l[q][:,:3]*(1-k)+np.array(c)*k).round(); return l
def 开洞(a,X0,X1,Y0,Y1): a[Y0:Y1,X0:X1]=0; return X1-X0-2,Y1-Y0-2
def 缸婆(a):
    X0,X1,Y0,Y1=50,72,101,136; 腾(a,X0,X1,Y0,Y1,2,4,1); 泥框(a,X0,X1,Y0,Y1); 槛(a,X0,X1,Y1,瓦+瓦[2:],4)
    for i,y in enumerate((Y0+3,Y0+12,Y0+22)): box(a,X1+1,y,X1+4,y+3,瓦[1]); box(a,X1+1,y,X1+4,y+1,瓦[3])                     # 碎缸片糊进门框
    w,h=开洞(a,X0,X1,Y0,Y1); l=木板门(w,h,[7,6,7],51,横=(.08,.82)); cx,cy=w/2-1,h*.42
    for y in range(h):                                    # 烂掉的一块用缸盖补上，盖纽就是把手
        for x in range(w):
            d=np.hypot((x-cx),(y-cy)*1.04)
            if d<8.4: l[y,x]=(*(木[0] if d>7.6 else 瓦[0] if d>6.6 and y>cy else 瓦[3] if d>6.6 else 瓦[1] if 3.6<d<4.5 else 瓦[2]),255)
    box(l,int(cx)-1,int(cy)-2,int(cx)+3,int(cy)+2,瓦[3]); box(l,int(cx)-1,int(cy)+1,int(cx)+3,int(cy)+2,瓦[0]); put(l,int(cx),int(cy)-2,泥[5]); 铰链(l,4,L=5); 铰链(l,h-7,L=5); return X0,X1,Y0,Y1,l
def 漂姐(a):
    X0,X1,Y0,Y1=56,78,176,213; 腾(a,X0,X1,Y0,Y1,3,4,0); 木框(a,X0,X1,Y0,Y1,62,3,0,亮=4); 槛(a,X0,X1,Y1,石)
    w,h=开洞(a,X0,X1,Y0,Y1); l=混(木板门(w,h,[4,5,4,4,4],61),(190,160,136),.34)                                             # 天天泼水晒，木头洗白了
    Y=np.arange(h)[:,None]; X=np.arange(w)[None]; 混(l,(70,44,38),.42,(Y>h-8-((X*5)%7>3)*2)&(X>=0)); 把手(l,w-5,round(h*.46),'绳')
    for i,(x,y) in enumerate([(w-5,round(h*.46)+4+k) for k in range(8)]): put(l,x+(1 if i in(3,4,5) else 0),y,粉[5 if i<6 else 4]); put(l,x-1,y,粉[3]) if i>1 else None                              # 把手上系一条布头
    铰链(l,7); 铰链(l,h-10); return X0,X1,Y0,Y1,l
def 赶鸟(a):
    X0,X1,Y0,Y1=58,80,204,241; 腾(a,X0,X1,Y0,Y1,3,4,0); 木框(a,X0,X1,Y0,Y1,72,2,0,亮=3); 槛(a,X0,X1,Y1,木[1:])
    w,h=开洞(a,X0,X1,Y0,Y1); l=np.zeros((h,w,4),np.uint8); l[:]=(*木[0],255)                                               # 细枝条编的门：经条竖着，纬条一上一下
    for y in range(h):
        for x in range(w):
            c=x//3; r_=y//3; 上=(c+r_)%2==0; t=(3 if 上 else 2)+(1 if y%3==0 and 上 else 0)-(2 if y%3==2 else 0); l[y,x]=(*草[max(0,t)],255)
            if x%3==1 and not 上: l[y,x]=(*草[3],255)
    混(l,木[1],.25)
    for x0 in (0,w-3): box(l,x0,0,x0+3,h,木[4]); box(l,x0,0,x0+1,h,木[5]); box(l,x0+2,0,x0+3,h,木[1])
    for y0 in (0,h//2+3,h-3): box(l,0,y0,w,y0+3,木[4]); box(l,0,y0,w,y0+1,木[5]); box(l,0,y0+2,w,y0+3,木[1])
    for i,(x,c) in enumerate(((6,石[5]),(8,瓦[2]),(10,石[4]))): [put(l,x+(k>4)*(i-1),6+k,c if k<7 else 木[1]) for k in range(6+i%2*2)]                    # 门上插三根羽毛
    box(l,5,5,12,6,草[4]); 把手(l,w-5,h//2-2,'绳'); return X0,X1,Y0,Y1,l
def 通铺西(a):
    X0,X1,Y0,Y1=50,72,108,144; 腾(a,X0,X1,Y0,Y1,3,4,0); 木框(a,X0,X1,Y0,Y1,81,3,0,亮=3); 槛(a,X0,X1,Y1,石,4)
    w,h=开洞(a,X0,X1,Y0,Y1); l=木板门(w,h,[4,5,3,4,4],82,横=(.16,.7))
    for x0,y0,x1,y1,t in ((2,14,11,20,5),(9,26,17,31,4),(12,3,19,6,5)):                                                    # 踢破一回补一回，补的板都不一样
        box(l,x0,y0,x1,y1,木[t]); box(l,x0,y0,x1,y0+1,木[6]); box(l,x0,y1-1,x1,y1,木[2]); box(l,x0+2,y0+2,x1-2,y0+3,木[t-1]); [put(l,q,y0+2,木[0]) for q in (x0+1,x1-2)]; box(l,x0,y1,x1,y1+1,木[0])
    for i in range(9): put(l,w-4,18+i,草[4 if i%2 else 2])
    put(l,w-4,17,木[0]); 铰链(l,5); 铰链(l,h-9); return X0,X1,Y0,Y1,l
def 糖铺(a):
    X0,X1,Y0,Y1=29,53,70,121; 腾(a,X0,X1,Y0,Y1,2,5,0); 木框(a,X0,X1,Y0,Y1,91,3,0,亮=4); 槛(a,X0,X1,Y1,石)
    w,h=开洞(a,X0,X1,Y0,Y1); l=np.zeros((h,w,4),np.uint8); 枣=hexs('3a1512','5a231b','7a3426','974835','b2634a','cb8465'); l[:]=(*枣[2],255); r=rnd(92)
    for x in range(w): box(l,x,0,x+1,h,枣[2 if r.random()<.75 else 1])                                                     # 刷过枣红漆，四格心板；手碰的地方漆磨没了
    for x0,x1 in ((3,w//2-1),(w//2+1,w-3)):
        for y0,y1 in ((4,19),(24,h-5)):
            box(l,x0,y0,x1,y1,枣[1]); box(l,x0+1,y0+1,x1,y1,枣[3]); box(l,x0+1,y1-1,x1,y1,枣[4]); box(l,x0+2,y0+2,x1-1,y1-2,枣[2]); box(l,x0+2,y0+2,x1-1,y0+3,枣[1])
    for _ in range(26): x,y=int(r.integers(0,w)),int(h-1-abs(r.normal(0,7))); box(l,x,max(0,y),x+2,max(0,y)+1,木[4])
    for y in range(-6,7): 
        for x in range(-2,3): 
            if x*x/5+y*y/38<1: put(l,w-5+x,24+y,木[4+((x+y*2)%5==0)])
    混(l,(120,74,58),.22); box(l,0,0,w,1,枣[3]); 把手(l,w-5,23); 铰链(l,8,L=5); 铰链(l,h-11,L=5); return X0,X1,Y0,Y1,l
def 布庄(a):
    X0,X1,Y0,Y1=104,128,106,154; 腾(a,X0,X1,Y0,Y1,0,5,0); 木框(a,X0,X1,Y0,Y1,101,2,0,亮=4); 槛(a,X0,X1,Y1,石)
    w,h=开洞(a,X0,X1,Y0,Y1); l=混(木板门(w,h,[6,5,6,5],102,横=(.06,.86)),(170,120,96),.24); 布=(粉,hexs('6e4a22','8a6330','a87f45','c39b5f','d8b67c','e6cd9c'),hexs('4d3a22','675031','826a45','9c845c','b59f77','cdb893'),瓦+泥[4:])
    for i,(x,L) in enumerate(((2,19),(7,25),(12,16),(16,22))):                                                             # 门上钉一排布样
        c=布[i]
        for y in range(L):
            for q in range(4 if i<3 else 3): 
                if y==L-1 and (q+i)%2: continue
                put(l,x+q,7+y,c[min(5,(4 if q==0 else 3 if q<3 else 1)-(1 if (y+i*3)%9<2 else 0)-(1 if y<1 else 0))])
        put(l,x+1,7,木[0])
    把手(l,w-5,36,'闩'); return X0,X1,Y0,Y1,l
def 粮行(a):
    X0,X1,Y0,Y1=36,60,99,149; 腾(a,X0,X1,Y0,Y1,2,4,0); 木框(a,X0,X1,Y0,Y1,111,3,0,亮=4); 槛(a,X0,X1,Y1,木[1:])
    w,h=开洞(a,X0,X1,Y0,Y1); l=木板门(w,h,[8,7,7],112,横=(.12,.5)); y0=h-17                                                # 底下开一个放粮的小斗门，抽板往上提；门口撒着粮
    box(l,3,y0,w-3,y0+13,木[5]); box(l,4,y0+1,w-4,y0+12,木[1]); box(l,5,y0+1,w-5,y0+9,木[4]); box(l,5,y0+1,w-5,y0+2,木[5]); box(l,w//2-2,y0+3,w//2+2,y0+4,木[6]); box(l,w//2-2,y0+4,w//2+2,y0+5,木[1]); box(l,3,y0+12,w-3,y0+13,木[2])
    for x in range(5,w-5): put(l,x,y0+11,草[5 if x%3 else 4]); put(l,x,y0+10,草[4]) if 7<x<w-8 else None
    把手(l,w-5,round(h*.36),'环'); 铰链(l,round(h*.12),L=9); 铰链(l,round(h*.5),L=9); return X0,X1,Y0,Y1,l
def 写信(a):
    X0,X1,Y0,Y1=97,121,65,117; 腾(a,X0,X1,Y0,Y1,1,4,0,取=(3,3)); 木框(a,X0,X1,Y0,Y1,121,2,0,亮=4); 槛(a,X0,X1,Y1,木[1:])
    w,h=开洞(a,X0,X1,Y0,Y1); l=木板门(w,h,[5,6,5,6],122,横=(.07,.9)); 纸=hexs('8f7258','b79a7c','d3b999','e6d3b6')
    box(l,5,20,w-6,24,木[5]); box(l,6,21,w-7,23,影); box(l,5,23,w-6,24,木[2])                                              # 投信的缝，塞着没塞进去的一封
    for i in range(7): box(l,8+i,19-(i>3),9+i,22,纸[3 if i<5 else 2])
    for x,y,L,H_,t in ((3,8,6,7,2),(11,10,7,6,1),(4,28,7,5,1)): box(l,x,y,x+L,y+H_,纸[t]); box(l,x,y,x+L,y+1,纸[t+1]); box(l,x+L-1,y+1,x+L,y+H_,纸[0]); put(l,x+L-1,y+H_-1,木[1]); put(l,x+L//2,y,木[0])      # 钉着的纸条，边角卷了
    把手(l,w-5,30,'闩'); return X0,X1,Y0,Y1,l
def 淘渠(a):
    X0,X1,Y0,Y1=238,262,106,152; 腾(a,X0,X1,Y0,Y1,3,5,0,取=(2,2)); 木框(a,X0,X1,Y0,Y1,131,3,3,亮=3); 槛(a,X0,X1,Y1,木)
    w,h=开洞(a,X0,X1,Y0,Y1); l=木板门(w,h,[3,6,4,5,4],132,横=(.24,.6)); Y=np.arange(h)[:,None]; X=np.arange(w)[None]; r=rnd(133)
    混(l,(150,110,86),.16); 线=h-15-((X//4*3)%5>2)*1                                                                       # 从渠里捞上来的板子拼的；涨水泡到过这儿
    混(l,(46,40,26),.5,(Y>线)&(X>=0)); 混(l,(176,150,116),.45,(Y==线)&(X>=0))
    for x in range(0,w,1): 
        n=int(r.integers(0,3)); 
        if n and x%5!=0: box(l,x,0,x+1,n,(0,0,0),0)                                                                       # 板头参差不齐，上头透光
    把手(l,w-5,round(h*.44),'环'); 铰链(l,9); 铰链(l,h-20); return X0,X1,Y0,Y1,l
def 老瘪(a):
    X0,X1,Y0,Y1=95,123,58,117; l=a[Y0:Y1,X0:X1].copy(); w,h=X1-X0,Y1-Y0; b=l[...,3]==0; c=l[...,:3].astype(int)            # 飞船上拆的铁门：样子是对的，只加磨掉漆的边、铆钉，往旁边滑开
    r=rnd(141)
    for y in range(h):
        for x,t in ((0,36),(1,18),(w-1,-30)):
            if l[y,x,3]: l[y,x,:3]=np.clip(l[y,x,:3].astype(int)+t*(1 if r.random()<.8 else 0),0,255)
    for y in (3,h-5):
        for x in range(3,w-2,7): put(l,x,y,hexs('b07a62')[0]); put(l,x,y+1,hexs('351513')[0])
    for x in range(3,w-3):
        if r.random()<.45: k=int(r.integers(1,5)); box(l,x,h-k,x+1,h,瓦[1])
    for y in range(h//2+6,h//2+13): put(l,w-6,y,hexs('d09a7c')[0]) if y%4 else None                                       # 拉门把手磨亮
    F=[]; a[Y0+2:Y1,X0+2:X1-2]=0
    for k in (0,.3,.62,.9,1):
        q=np.zeros_like(a); d=round(k*(w-7)); im=l[2:,2:w-2]; n=im.shape[1]-d; q[Y0+2:Y1,X0+2:X0+2+n]=im[:,d:]; q[Y0+2:Y1,X0+2+n-1:X0+2+n]=(*hexs('9a5a47')[0],255); F.append(q)
    return X0+2,X1-2,Y0+2,Y1,F
动=((0,0),(.3,.5),(.68,1),(1,1),(.55,2.4),(.12,3),(0,-2.2),(0,1.2))
def 布帘(a,X0,X1,Y0,Y1,色,片,长,纹,seed=5,沉=1.,杆=木,齐=False):
    """片 = 几幅；长 = 离地几像素；纹(u,t,q,v,i) 返回 None 或颜色，u t 是布上的横竖 0～1，q 是第几像素，i 是第几幅；沉 = 布多重，越重荡得越小"""
    F=[]; W_=(X1-X0-2)/片; h=Y1-Y0-长-3
    for s,荡 in 动:
        c=np.zeros_like(a); 荡=荡/沉
        for i in range(片):
            r=rnd(seed+i); ph=r.random()*6; mid=(i+.5)/片; 往=-1 if mid<.5 else 1; 近=1-abs(mid-.5)*(1.2 if 片>2 else .0); x00=X0+1+i*W_
            for y in range(h+1):
                t=y/h; b=t**.8; ww=W_*(1-.62*s*b*近)+(0 if 片>2 else .6); 移=荡*t**1.6+(往*s*b*W_*(.62 if 片>2 else 0)*近) ; x0=x00+移+(W_-ww if 往>0 else 0); hem=h-1-(0 if 齐 else round(1.1*np.sin(i*2+ph)))-round(2*s*近)
                for x in range(int(round(ww))):
                    u=x/max(ww,1); f=np.sin(u*(4.2+W_*.45)+ph+t*1.1)+.45*np.sin(u*(8+W_)+ph*2-t*2.2); v=2.8+f*(.8+.9*s*b)*(.4+.5*t)*.8/沉**.4-(.9 if t<.08 else .4 if t<.15 else 0)-(.8 if u>.86 else 0)+(.7 if x==0 else 0)
                    if y>hem-(0 if 齐 else round(.8*np.sin(u*5+ph))): continue
                    k=int(np.clip(round(v),0,5)); col=纹(u,t,u*W_,v,i) or 色[k]
                    if y>=hem-1: col=色[max(0,k-1)]
                    xi=int(round(x0+x)); X0<=xi<X1 and put(c,xi,Y0+3+y,col)
        洞_=(c[...,3]==0)&(np.roll(c[...,3],1,1)>0)&(np.roll(c[...,3],-1,1)>0); c[洞_]=np.roll(c,1,1)[洞_]                     # 布撑开时漏掉的单个像素补上
        box(c,X0,Y0+1,X1,Y0+2,杆[5]); box(c,X0,Y0+2,X1,Y0+3,杆[2])
        for x in range(X0+2,X1-1,4): [put(c,x,Y0+1+q,色[3 if q<2 else 1]) for q in range(3)]
        F.append(c)
    return F
挡=lambda C,v,d=0:C[int(np.clip(round(v)+d,0,len(C)-1))]
def 驼叔(a):
    X0,X1,Y0,Y1=72,96,88,126; 腾(a,X0,X1,Y0,Y1,2,4,0); 泥框(a,X0,X1,Y0,Y1); 槛(a,X0,X1,Y1,石,4); 开洞(a,X0,X1,Y0,Y1); 毡=hexs('4a2f1f','674530','815b3f','9a7150','b28a66','c7a482'); 红=hexs('5b1f1a','7c3024','984330','b05c42')
    return X0,X1,Y0,Y1,布帘(a,X0,X1,Y0,Y1,毡,1,4,lambda u,t,q,v,i:挡(红,v,-1) if .70<t<.76 or .80<t<.83 else 挡(毡,v,1) if .76<=t<=.80 and int(q)%4<2 else 挡(毡,v,(-1 if np.sin(q*.55+t*7)+np.sin(q*.23-t*11)>.9 else 1 if np.sin(q*.4-t*9)+np.sin(q*.9+t*4)<-1.3 else 0)),seed=151,沉=2.2)      # 一整张驼毛毡，又厚又重
def 通铺东(a):
    X0,X1,Y0,Y1=189,211,109,144; 腾(a,X0,X1,Y0,Y1,1,3,0,取=(3,3)); 泥框(a,X0,X1,Y0,Y1); 槛(a,X0,X1,Y1,石,4); 开洞(a,X0,X1,Y0,Y1); 麻=hexs('5b4530','77603f','917a55','aa936c','c0ab85','d3c3a0'); 红=hexs('651f1a','842d22','a13f2e','b95a42')
    return X0,X1,Y0,Y1,布帘(a,X0,X1,Y0,Y1,麻,1,5,lambda u,t,q,v,i:挡(红,v,-1) if t<.05 or .24<t<.30 or .5<t<.56 or .76<t<.82 else 挡(麻,v,-1) if u>.62 and .60<t<.72 else None,seed=163)                                                  # 原来那块红条布，挂正了
def 茶馆(a):
    X0,X1,Y0,Y1=134,159,95,143; 腾(a,X0,X1,Y0,Y1,2,5,0); 泥框(a,X0,X1,Y0,Y1); 槛(a,X0,X1,Y1,石); 开洞(a,X0,X1,Y0,Y1); 茶=hexs('3d2414','573621','744b2f','8e6240','a87b55','c0966e')
    return X0,X1,Y0,Y1,布帘(a,X0,X1,Y0,Y1,茶,3,12,lambda u,t,q,v,i:挡(茶,v,-1) if t>.62+.07*np.sin(u*6+i*2) else 挡(茶,v,1) if t<.3 else None,seed=171,齐=True)                                                                      # 三幅短帘，茶汤染的，底下一截颜色深
def 菜铺(a):
    X0,X1,Y0,Y1=115,139,52,105; 腾(a,X0,X1,Y0,Y1,2,4,0,取=(3,3)); 泥框(a,X0,X1,Y0,Y1,木[1:],3); 槛(a,X0,X1,Y1,木[1:]); 开洞(a,X0,X1,Y0,Y1); 袋=hexs('4b3f2b','655840','7f7155','988a6b','afa284','c5ba9e')
    return X0,X1,Y0,Y1,布帘(a,X0,X1,Y0,Y1,袋,2,10,lambda u,t,q,v,i:挡(袋,v,-2) if abs(t-.47)<.012 or (.1<t<.4 and int(q)==7 and i==0) else 挡(hexs('3e4a22','55632f','6d7b3f'),v,-1) if t>.8 and (int(q)*3+int(t*50))%8<2 else 挡(袋,v,-1) if t>.86 else None,seed=181)      # 拆开的菜袋缝起来的，底边蹭着菜汁
def 药铺(a):
    X0,X1,Y0,Y1=41,67,45,97; 腾(a,X0,X1,Y0,Y1,1,4,0); 木框(a,X0,X1,Y0,Y1,191,3,0,亮=4); 槛(a,X0,X1,Y1,木[1:]); 开洞(a,X0,X1,Y0,Y1); 赭=hexs('3e1f1b','5a2f27','764236','905748','a96f5c','c08a74'); 草药=hexs('4a4722','66622f','857f45')
    F=布帘(a,X0,X1,Y0,Y1,赭,2,8,lambda u,t,q,v,i:挡(赭,v,-1) if .84<t<.93 else 挡(赭,v,1) if i==1 and .52<t<.66 and 3<=int(q)<9 else None,seed=193)
    for f,(s,荡) in zip(F,动):                            # 帘子前头倒挂着三把晒干的草药：扎口细，往下散开，每根长短不一
        r=rnd(77)
        for x0,n,L in ((X0+5,5,15),(X0+13,4,10),(X1-6,5,13)):
            for k in range(5): put(f,x0,Y0+3+k,草[3])
            box(f,x0-1,Y0+8,x0+2,Y0+9,草[4])
            for j in range(n):
                斜=(j-(n-1)/2)*.17+(r.random()-.5)*.08; l_=L+int(r.integers(-5,2)); c=草药[int(r.integers(0,3))]; 叶=int(r.integers(2,4))
                for y in range(l_):
                    x=int(round(x0+斜*y+荡*.5*(y+5)/L)); put(f,x,Y0+9+y,c if y>2 else 草[2])
                    if y>3 and y%叶==0: put(f,x+(1 if (y//叶+j)%2 else -1),Y0+9+y,草药[1])
    return X0,X1,Y0,Y1,F
_=ART
门={'银行':('sand_huaishu/houses/bank',银行),'敲鼓的家':('sand_ji_s3/houses/gu',敲鼓),'车马店':('sand_zhenxi/houses/che',车马店),'赶集客栈':('sand_ji_s3/houses/zhan',客栈),
    '缸婆家':('sand_huaishu/houses/gang',缸婆),'漂姐家':('sand_huaishu/houses/piao',漂姐),'赶鸟人家':('sand_huaishu/houses/shu',赶鸟),'通铺西门':('sand_yaopo/houses/pu',通铺西),'糖铺':('sand_ji_s2/houses/tang',糖铺),'布庄':('sand_ji_s2/houses/bu',布庄),
    '粮行':('sand_ji_s4/houses/liang2',粮行),'写信的':('sand_ji_x2/houses/xin',写信),'淘渠人家':('sand_qu_x2/houses/tao',淘渠),'老瘪的棚':('sand_ji_x3/houses/bie',老瘪),
    '驼叔家':('sand_huaishu/houses/tuo',驼叔),'通铺东门':('sand_yaopo/houses/pu',通铺东),'茶馆':('sand_ji_x4/houses/cha',茶馆),'菜铺':('sand_ji_s4/houses/cai',菜铺),'药铺':('sand_ji_x3/houses/yao',药铺)}
看={'缸婆家':(36,86,88,140),'漂姐家':(42,164,94,218),'赶鸟人家':(44,190,96,244),'通铺西门':(36,96,88,150),'糖铺':(16,60,68,126),'布庄':(90,96,142,160),'粮行':(22,90,74,154),'写信的':(84,56,136,122),'淘渠人家':(224,96,276,158),'老瘪的棚':(84,54,136,120),'驼叔家':(58,78,110,130),'通铺东门':(174,94,226,148),'茶馆':(120,86,172,148),'菜铺':(100,44,152,110),'药铺':(28,38,80,102)}
收={'布庄':.30,'敲鼓的家':.42,'赶集客栈':.18,'菜铺':.14,'茶馆':.14,'粮行':.12,'银行':.30,'缸婆家':.14,'糖铺':.08,'写信的':.10}      # 门、框、洞影往自家墙的颜色靠几成：后排那几栋墙淡，门照原色画会像贴上去的
if __name__=='__main__':
    for n in sys.argv[1:] or 门:
        a=np.array(Image.open(ART/门[n][0]/'前墙.png').convert('RGBA')); X0,X1,Y0,Y1,l=门[n][1](a); s=影子(a,X0,X1,Y0,Y1,泥[0],isinstance(l,list)); F=l if isinstance(l,list) else 五格(a,l,X0,X1,Y0,Y1); O=OUT/n; b=np.array(Image.open(ART/门[n][0]/'前墙.png').convert('RGBA')); a[(a[...,3]==0)&(b[...,3]==0)]=b[(a[...,3]==0)&(b[...,3]==0)]
        if n in 收:
            q=b[Y0:Y1,X1+6:X1+16].reshape(-1,4); 墙=np.median(q[q[:,3]>0][:,:3],axis=0); 改=(np.abs(a.astype(int)-b).sum(-1)>0)&(a[...,3]>0); 改[:Y0-7]=False; 改[:,:X0-6]=False; 改[:,X1+6:]=False
            混(a,墙,收[n],改); 混(s,墙,收[n]*.8); [混(f,墙,收[n]) for f in F]
        O.mkdir(parents=True,exist_ok=True)
        Image.fromarray(a).save(O/'前墙.png'); Image.fromarray(s).save(O/'洞影.png'); [Image.fromarray(f).save(O/f'门_{i}.png') for i,f in enumerate(F)]; print(n,(X0,X1,Y0,Y1),len(F))
