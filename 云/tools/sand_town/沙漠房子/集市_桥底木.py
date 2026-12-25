"""桥底下的木头：柱、斜撑、楼梯边梁、驴走的长坡。坐标和次序全从 land/集桥.py 的 woods、east 里听来（只 import，不改它），
在画好的 lower.png 上，把每根木头露着的格子认出来重画：顺着弯的木纹、受光的一条边、干裂、节疤；两头拿绳或铁箍扎住。
板子、梯子、走线都不碰。拆集市.py 重跑以后，再跑一遍这个。
  集市_桥底木.py      出 待审/集市/桥底木/：<块>_lower.png（对应 逆光/集市/）和 抠好的/<块>_lower.png（对应 踩上去会动/集市/抠好的/）"""
import sys,os; from pathlib import Path; H=Path(__file__).resolve().parent; sys.dont_write_bytecode=True; sys.path[:0]=[str(H.parent/'land'),str(H.parent)]
import 集桥 as Q; from 集桥 import *
原夹=CLOUD/'art/sand_town/逆光/集市'; 抠夹=CLOUD/'art/sand_town/踩上去会动/集市/抠好的'; 出夹=CLOUD/'art/sand_town/沙漠房子/待审/集市/桥底木'
BLK={b['id']:b['rect'] for b in J['blocks']}; 块=[k for k in BLK if (原夹/k/'lower.png').exists()]
麻=KG.ramp([(.20,.030,34),(.36,.046,50),(.52,.058,62),(.68,.062,72),(.84,.054,82),(.92,.046,86)],37); 铁=KG.ramp([(.20,.018,30),(.32,.022,34),(.46,.026,44),(.62,.034,58),(.80,.040,72),(.92,.040,80)],37)
def 听():
    O=[]; K=('post','brace','steps','deck','ramp','ladder'); old={k:getattr(Q,k) for k in K}
    try:
        for k in K: setattr(Q,k,lambda B,*a,k=k,**w:O.append((k,a,w)))
        b=Board(9000,Y0,2,2); Q.woods(b); Q.east(b)
    finally: [setattr(Q,k,f) for k,f in old.items()]
    return O
def 拼(路):
    a=np.zeros((Y1-Y0,X1-X0,4),np.uint8)
    for k in 块: x,y,w,h=BLK[k]; q=np.array(Image.open(路(k)).convert('RGBA')); t=max(y,Y0); a[t-Y0:y+h-Y0,x-X0:x-X0+w]=q[t-y:]
    return a
def 窗(k,a):
    if k=='post': return a[0]-9,a[1]-2,a[0]+10,a[2]+2
    if k=='brace': return min(a[0],a[2])-10,min(a[1],a[3])-10,max(a[0],a[2])+11,max(a[1],a[3])+11
    P=a[0]; return min(P[0][0],P[1][0])-4,min(P[0][1],P[1][1])-20,max(P[0][0],P[1][0])+5,max(P[0][1],P[1][1])+24
def 料(u,v,w,n,seed,l,大=False):
    """一根旧木头的明暗。u 顺着长，v 横着（朝光那边是负的），w 多粗，n 多长。"""
    r=np.random.default_rng(seed*7+3); 节=[]; x=r.uniform(12,30)
    while x<n-10 and w>=5: 节.append((x,r.uniform(-.16,.2)*w,r.uniform(2.,2.9) if w>=8 else 1.6,r.uniform(1.2,1.7) if w>=8 else 1.)); x+=r.uniform(38,95)
    g=v.copy()
    for a,b,p,q in 节: g=g+np.sign(v-b)*1.5*np.exp(-((u-a)/(p*2.2))**2)*np.exp(-np.abs(v-b)/3)*-1
    z=l+.030*np.clip((bn(u,g*1.,46,1.5,seed)-.12)*4,0,1)-.036*np.clip((-bn(u,g,38,1.3,seed+5)-.16)*4,0,1)+.022*bn(u,0*v,60,9,seed+8); t=v/w
    z=z+np.where(t<-.18,.045,np.where(t>.22,-.035,0)); z=np.where(v<-w/2+1.05,z+.125+.03*bn(u,0*v,34,9,seed+2),z)
    if 大: z=np.where(v>w/2-1.05,z+.015,z)
    for a,b,p,q in 节:
        e=((u-a)/p)**2+((v-b)/q)**2; z=np.where(e<2.6,l+.05,z); z=np.where(e<1,l-.075,z); z=np.where((e<1)&(v-b<-.2)&(np.abs(u-a)<.8),l-.01,z)
    x=r.uniform(6,24)
    while x<n-16:                                                                            # 干裂：细细一道，两头收尖，下沿翻一点亮
        L_=r.uniform(16,46) if w>=6 else r.uniform(9,20); b=r.uniform(-.18,.24)*w; q=(u>x)&(u<x+L_); c=v-b-.7*wave(u,41,seed+int(x)); z=np.where(q&(np.abs(c)<.55),z-.075,z); z=np.where(q&(c>=.55)&(c<1.5)&(w>=6),z+.028,z); x+=L_+r.uniform(26,80)
    return z
def 斜(B,a): x0,y0,x1,y1=a[:4]; n=math.hypot(x1-x0,y1-y0); u=((B.X-x0)*(x1-x0)+(B.Y-y0)*(y1-y0))/n; v=((B.Y-y0)*(x1-x0)-(B.X-x0)*(y1-y0))/n; return u,v if x1>x0 else -v,n
class 图:
    def __init__(s,A): s.A=A; s.可=A[...,3]==0; s.后=[]
    def 小(s,b): x0,y0,x1,y1=[int(round(q)) for q in b]; y1=min(y1,Y1); B=Board(x0,y0,x1-x0,y1-y0); return B,np.s_[y0-Y0:y1-Y0,x0-X0:x1-X0]
    def 换(s,k,a,w):
        B,q=s.小(窗(k,a)); getattr(Q,k)(B,*a,**w); m=(B.a[...,3]>0)&(s.A[q]==B.a).all(-1); X,Y=B.X,B.Y; C,_=s.小(窗(k,a))
        if k=='post': x,y0,y1,wd,sd=a[:5]; l=w.get('l',.345); c=x+.9*wave(Y,110,sd)+.4*wave(Y,23,sd+1); z=料(Y-y0,X-c+.5,wd,y1-y0,sd,l); z=z-.055*np.clip((Y-y1+13+4*wave(X,7,sd))/6,0,1)
        elif k=='brace': x0,y0,x1,y1,wd,sd=a[:6]; l=(a[6] if len(a)>6 else w.get('l',.33))+(.045 if wd>=8 else .01); u,v,n=斜(B,a); z=料(u,v,wd,n,sd,l,wd>=8)
        else:
            P=sorted(a[0]); sd=a[2] if k=='steps' else a[1]; g=np.interp(X,[P[0][0],P[1][0]],[P[0][1],P[1][1]]); f=math.atan2(P[1][1]-P[0][1],P[1][0]-P[0][0]); o,h=(6.5,8) if k=='steps' else (5,7); d=Y-g
            if k=='steps': st=np.broadcast_to(stair(P,B.xs,a[1],sd)[None],X.shape); m=m&(d>6)&(d<15)&~((Y-st>=0)&(Y-st<5))
            else: m=m&(d>=5)&(d<12)
            u=(X-P[0][0])*math.cos(f)+(Y-P[0][1])*math.sin(f); v=(d-o-h/2)*math.cos(f); z=料(u,v,(h+.6)*math.cos(f),math.hypot(P[1][0]-P[0][0],P[1][1]-P[0][1]),sd,.335)
            z=np.where(Y-g<o+1.6,np.maximum(z,.415),z) if k=='steps' else z
        L(C,m,z,WOOD,0); s.A[q]=np.where(m[...,None],C.a,s.A[q]); s.可[q]|=m
    def 横(s,x0,x1,y,h,波,幅,seed,l,亮):
        """柱子之间那根横木：集桥.py 里直接画的，没走 brace。"""
        def 旧(B):
            m=(B.X>x0)&(B.X<x1)&(np.abs(B.Y-y-幅*wave(B.X,波,seed if 亮 else 1112))<h); Q.timber(B,m,l,seed)
            if 亮: L(B,m&~np.roll(m,1,0),.46,WOOD,0)
        B,q=s.小((x0-4,y-8,x1+4,y+8)); 旧(B); m=(B.a[...,3]>0)&(s.A[q]==B.a).all(-1); C,_=s.小((x0-4,y-8,x1+4,y+8)); X=C.X; L(C,m,料(X-x0,C.Y-y-幅*wave(X,波,seed if 亮 else 1112),2*h,x1-x0,seed,l),WOOD,0); s.A[q]=np.where(m[...,None],C.a,s.A[q]); s.可[q]|=m
    def 盖(s,b,f,全=False):
        """最后一层：绳、铁箍、垫木。只盖在认得的木头和空处上，不压板子和梯子（全=True 才压）。"""
        B,q=s.小(b); f(B); m=(B.a[...,3]>0)&(s.可[q]|全); s.A[q]=np.where(m[...,None],B.a,s.A[q])
def 绳扎(x,y,w,圈,seed,斜度=.22,尾=1,叉=0):
    """绳子缠几圈：每圈两格厚，上格亮下格暗，圈和圈挨着，两边各鼓出来一格；打个结，垂一截尾巴。"""
    def f(B):
        X,Y=B.X,B.Y; r=np.random.default_rng(seed); e=X-x; k=(Y-y)-斜度*e-.05*e*e/w*2
        L(B,(np.abs(e)<w/2+.6)&(k>=-.4)&(k<圈*3-.2),.33,麻,0)
        for i in range(圈):
            o=(1.,1.4,1.)[(i+seed)%3]; t=k-i*3; m=(np.abs(e)<w/2+o)&(t>=0)&(t<2.2); L(B,m,np.where(t<1.1,.53,.445)-.05*(e>w*.22)+.03*(e<-w*.3),麻,0)
        for q in range(叉):                                                                 # 十字压绳：左右各一道斜着勒过去，后勒的压在先勒的上头
            g=(1 if (q+seed)%2 else -1); t=(Y-y-圈*1.5)-g*e*(圈*3-1.5)/(w+1); m=(np.abs(e)<w/2+1.2)&(np.abs(t)<1.7); L(B,m,np.where(t<-.4,.60,np.where(t<.8,.50,.36)),麻,0)
        if 尾: h=r.uniform(6,10); c=x+w*.30+.6*wave(Y,13,seed); t=Y-y-圈*3; L(B,(np.abs(X-c)<1.05)&(t>=-1)&(t<h),np.where(X<c,.51,.41),麻,0)
    return (x-w/2-8,y-6,x+w/2+9,y+圈*3+15),f
def 铁箍(a,at,宽=4,seed=0,钉=1):
    """横着箍在斜木头上的一道铁：两边各包出半格，朝光一头亮，中间一颗钉。"""
    x0,y0,x1,y1,w=a[:5]; n=math.hypot(x1-x0,y1-y0); cx,cy=x0+(x1-x0)*at/n,y0+(y1-y0)*at/n
    def f(B):
        u,v,_=斜(B,a); d=u-at; m=(np.abs(d)<宽/2)&(np.abs(v)<w/2+.9); L(B,m,.325-.05*(v>w*.15)+.03*bn(B.X,B.Y,4,4,seed),铁,0); L(B,m&(v<-w/2+1.1),.455,铁,0); L(B,m&(np.abs(d+np.sign(y1-y0)*(宽/2-.5))<.6)&(v<w*.2),.405,铁,0); e=m&(np.abs(d)>宽/2-1)&(v>=-w/2+1); L(B,e&(d*np.sign(y1-y0)>0),.27,铁,0)
        if 钉: L(B,np.hypot(d,v)<1.25,.24,铁,0); L(B,(np.hypot(d,v)<1.25)&(v<-.1),.47,铁,0)
    return (cx-w-6,cy-w-6,cx+w+7,cy+w+7),f
def 垫(x,y,w,h,seed,l=.40,钉=2):
    """钉在梁底或墙上的一块垫木：边角磨圆，两颗铁钉。"""
    def f(B):
        X,Y=B.X,B.Y; e=np.abs(X-x)-w/2-.6*wave(Y,5,seed); m=(e<0)&(Y>=y)&(Y<y+h)&~((e>-1.4)&((Y<y+1)|(Y>=y+h-1))); L(B,m,料(X-x+w/2,Y-y-h/2,h,w,seed,l),WOOD,0); L(B,m&(Y<y+1),l+.15,WOOD,0); L(B,m&(Y>=y+h-1),l-.09,WOOD,0); L(B,m&(X<x-w/2+1.2)&(Y>=y+1),l+.07,WOOD,0)
        for i in range(钉): c=x+(i-(钉-1)/2)*w*.56; L(B,np.hypot(X-c,Y-y-h/2)<1.15,.24,铁,0); L(B,(np.hypot(X-c,Y-y-h/2)<1.15)&(Y<y+h/2),.46,铁,0)
    return (x-w/2-4,y-3,x+w/2+5,y+h+3),f
def 过梁(x,y0,y1,seed):
    """从梁上兜过来的三道绳，往下接进绳扎里：斜木头是吊在梁上绑死的。"""
    def f(B):
        for i,dx in enumerate((-4.6,-1.6,1.4)): c=x+dx+.18*(B.Y-y0)*(1 if i==0 else -.2); m=(np.abs(B.X-c)<1.1)&(B.Y>=y0+(i==1))&(B.Y<y1); L(B,m,np.where(B.X<c,.52,.41)+.05*(B.Y<y0+1.5),麻,0)
    return (x-10,y0-2,x+10,y1+3),f
def 楔(x,y,seed):
    """垫木和斜木头之间打进去的一块木楔，一头厚一头薄，偏在一边。"""
    s=1 if seed%2 else -1
    def f(B): t=(B.X-x)*s; m=(t>4)&(t<15)&(B.Y>=y)&(B.Y<y+4.6-.36*(t-4)); L(B,m,.43-.05*(B.Y>y+2),WOOD,0); L(B,m&~np.roll(m,-1,0),.33,WOOD,0)
    return (x-18,y-1,x+19,y+7),f
def 座(x,y,seed):
    """嵌进石墙里的木座：斜撑脚就蹬在上头。露出来短短一截，上沿亮，底下一道压进石缝的影子。"""
    def f(B):
        X,Y=B.X,B.Y; e=np.abs(X-x)-5-.5*wave(Y,4,seed); d=Y-y+.10*(X-x)*(1 if seed%2 else -1); m=(e<0)&(d>=0)&(d<5)&~((e>-1.2)&((d<1)|(d>=4))); L(B,m,np.where(d<1,.53,np.where(d<3.2,.39,.32))+.02*bn(X,Y,9,1.3,seed),WOOD,0)
        q=(e<-.6)&(d>=5)&(d<6.2); L(B,q,.27,WOOD,0)
    return (x-8,y-3,x+9,y+9),f
def 石脚(x,y,seed):
    """木头脚底下塞的几块石头，挤住不让它往外滑。"""
    def f(B):
        r=np.random.default_rng(seed)
        for i,(dx,s) in enumerate(((-9,5.2),(9,6.),(-3,4.),(4,3.6))):
            a,b=x+dx+r.uniform(-1,1),y-s*.45; p=np.hypot((B.X-a)/s,(B.Y-b)/(s*.72))+.13*wave(np.arctan2(B.Y-b,B.X-a)*6,5,seed+i); m=p<1; L(B,m,.40+.05*(B.Y<b)-.06*(B.X>a+s*.35)+.02*bn(B.X,B.Y,4,4,seed+i),STONE,0); L(B,m&~np.roll(m,1,0),.55,STONE,0)
    return (x-20,y-13,x+21,y+6),f
# 高柱的下半截（第四轮 8）：原来一根细杆从地上直顶出屏幕。现在矮处绑一根帮柱，隔一段扎一道绳，脚边斜着顶一两根撑木，塞石头。
# (柱 x, 粗, 帮柱在哪边, 帮柱多高, [(撑脚离柱多远, 顶在多高)], 扎绳的高度, 挂什么)。高度都从地面往上量。横木一根不加：看着像能站，其实站不住
高柱=((8800,7,1,118,((38,74),),(24,63,107),''),(8918,6,-1,0,(),(128,),''),(9112,7,-1,96,(),(82,),'绳盘'),(9402,7,-1,132,((-41,88),),(22,71,121),'绳盘'),(9566,6,1,104,((-31,58),(43,97)),(41,92),''),(9668,7,-1,141,((-37,79),),(30,96,132),'草捆'),
    (9930,7,1,112,(),(30,70,103),''),(10060,6,-1,126,((-36,81),),(27,66,117),'草捆'),(10545,6,-1,0,(),(60,150),''),(10944,8,-1,124,((-44,91),),(26,72,114),'绳盘'),(11150,8,1,109,((41,76),),(33,99),''),(11258,6,-1,131,((-33,64),(29,99)),(48,120),''))
def 木段(a,l,大=False):
    x0,y0,x1,y1,w,sd=a
    def f(B): u,v,n=斜(B,a); m=(u>=0)&(u<=n)&(np.abs(v+.4*wave(u,37,sd))<w/2)&~(((u<1.2)|(u>n-1.2))&(np.abs(v)>w/2-1.2)); L(B,m,料(u,v,w,n,sd,l,大)-.05*np.clip((9-u)/9,0,1),WOOD,0)
    return (min(x0,x1)-w-3,min(y0,y1)-w-3,max(x0,x1)+w+4,max(y0,y1)+w+4),f
def 绳盘(x,y,sd):
    """挂在木橛上的一盘旧绳，三圈，垂得一头长。"""
    def f(B):
        X,Y=B.X,B.Y
        for i,(rx,ry) in enumerate(((6.4,11.5),(5.,9.6),(3.6,7.6))): c=y+ry; d=np.hypot((X-x-.6*i)/rx,(Y-c)/ry); m=np.abs(d-1)*min(rx,ry)<1.05; L(B,m,.50-.07*i-.09*(X>x+1)*(Y>c)+.05*(Y<y+3),麻,0)
        m=(np.abs(X-x)<2.1)&(Y>=y+3)&(Y<y+9); L(B,m,np.where((Y-y).astype(int)%2==0,.55,.42),麻,0); m=(np.abs(X-x)<=1.5)&(Y>=y-1)&(Y<y+2); L(B,m,np.where(Y<y,.52,.30),WOOD,0)
    return (x-12,y-4,x+13,y+30),f
def 草捆(x,y,sd):
    """一捆草料绑在柱上，牲口够不着；中间勒一道，两头散开。"""
    def f(B):
        X,Y=B.X,B.Y; t=(Y-y)/27; w=5.2+4.6*np.abs(t-.46)**1.2*2+.9*wave(X,3,sd); c=x+1.4*(t-.5)*3; m=(t>=.04*np.abs(wave(X,3,sd+1)))&(t<=1-.16*np.abs(wave(X,2.6,sd+2)))&(np.abs(X-c)<w); z=.44+.06*wave(X+(Y-y)*.12*np.sign(X-c),2.7,sd+3)-.07*(X>c+w*.35)+.07*(X<c-w*.55)-.05*(t>.8); L(B,m,z,麻,0)
        q=m&(np.abs(t-.46)<.075); L(B,q,np.where(t<.46,.60,.36),麻,0)
    return (x-15,y-3,x+16,y+32),f
def 立柱(G):
    for i,(x,w,边,高,撑们,扎,物) in enumerate(高柱):
        sd=2100+i*17; g=lambda q: float(ground(np.array([float(q)]))[0]); f=g(x)
        for j,(dx,h) in enumerate(撑们): G.盖(*木段((x+dx,g(x+dx)+1,x+(2 if dx>0 else -2),f-h,5,sd+j),.33)); G.盖(*石脚(x+dx,g(x+dx)+1,sd+j)); G.盖(*绳扎(x,f-h-3,w+3,3,sd+j,-.22 if dx>0 else .22,j%2,1))
        if 高: c=x+边*(w/2+1.6); G.盖(*木段((c+边*.8,g(c)+1,c,f-高,4,sd+5),.315)); G.盖(*石脚(x-边*3,f+1,sd+6))
        for j,h in enumerate(扎): G.盖(*绳扎(x+(边*2.2 if h<高 else 0),f-h,w+(5 if h<高 else 1),(3,2,4)[(i+j)%3],sd+8+j,.08*(1 if j%2 else -1),(i+j)%2))
        if 物: G.盖(*{'绳盘':绳盘,'草捆':草捆}[物](x+边*2.,f-(扎[-1]-16 if 物=='绳盘' else 高-20),sd))
def 画(A):
    O=听(); G=图(A); 柱={}
    for k,a,w in O:
        if k=='post': 柱.setdefault(a[0],[]).append(a)
    板=[a[0] for k,a,w in O if k=='deck']
    for k,a,w in O:
        if k in('post','brace','steps','ramp'): G.换(k,a,w)
    a=(9785,1283,9812,1257,4,1084); B,q=G.小((9776,1257,9816,1287)); G.A[q]=0; G.可[q]=True; u,v,n=斜(B,a); m=(u>0)&(u<n)&(np.abs(v+.5*wave(u,30,1084))<2); L(B,m,料(u,v,4,n,1084,.34),WOOD,0); G.A[q]=B.a; G.盖(*座(9783,1281,1084)); G.盖(*垫(9811,1256,11,5,1084,.35,0),True)
    G.横(10940,11154,1244,2.6,60,.8,1963,.32,True); G.横(8860,9006,1386,1.6,50,.5,1113,.34,False)
    for x,y,w,sd in ((10944,1239,10,71),(11150,1240,10,74)): G.盖(*绳扎(x,y,w,3,sd,.06*(1 if sd%2 else -1),sd%2,1))
    for x,sd in ((8862,81),(8932,82),(9004,84)): G.盖(*绳扎(x,1383,7,2,sd,.1,sd%2))
    for k,a,w in O:
        if k=='brace':
            x0,y0,x1,y1,wd,sd=a[:6]; n=math.hypot(x1-x0,y1-y0)
            if x0==9925 or x0==9812: continue                                                 # 井上的摇把；补线头.py 接过的那根另算
            if wd>=8:                                                                         # 撑墙的两根大斜木：顶着垫木，过木板路的地方绑死，脚底塞石头
                G.盖(*垫(x1,y1-5,27,7,sd,.37,0),True); G.盖(*楔(x1,y1+2,sd),True); G.盖(*铁箍(a,n-12,5,sd)); G.盖(*铁箍(a,n*.44,4,sd+1)); G.盖(*铁箍(a,18,5,sd+2)); G.盖(*石脚(x0,min(y0,float(ground(np.array([float(x0)]))[0]))+1,sd))
                for P in 板:
                    for p,q in zip(P,P[1:]):
                        for y in (np.interp(np.arange(p[0],q[0]+1),[p[0],q[0]],[p[1],q[1]])[:1]):
                            x=x0+(x1-x0)*(y0-y-9)/(y0-y1)
                            if p[0]<=x<=q[0] and y1+20<y<y0-20: G.盖(*绳扎(x-1.5*(x1-x0)/(y0-y1)*8,y+9,wd+1,4,sd+7,.12*(1 if x1<x0 else -1))); G.盖(*过梁(x,y+4,y+12,sd),True)
                continue
            靠=[p for p in 柱.get(x0,[]) if p[1]<=y0<=p[2]]
            if 靠:                                                                             # 一根柱上左右两根斜撑，只绑一道
                双=[b for q,b,_ in O if q=='brace' and b[0]==x0 and abs(b[1]-y0)<14]
                if 双[0] is a: 正=len(双)>1; G.盖(*绳扎(x0+(0 if 正 else 1. if x1>x0 else -1.),min(b[1] for b in 双)-6+(sd%3)-1,靠[0][3]+(3 if 正 else 2),4 if 正 and sd%2 or wd>4 else 3,sd,.0 if 正 else .2 if x1>x0 else -.2,sd%3!=0,(1+sd%2) if 正 else sd%2))
            else: G.盖(*座(x0+(2 if x1<x0 else -2),y0-2,sd))
            if [p for p in 柱.get(x1,[]) if p[1]<=y1<=p[2]]: G.盖(*绳扎(x1,y1-1,8,3,sd+4,-.2))
            else: G.盖(*垫(x1+(1 if x1>x0 else -1),y1-1,11,5,sd,.35,0),True)
        if k in('steps','ramp'):
            P=sorted(a[0]); sd=a[2] if k=='steps' else a[1]; o=10.5 if k=='steps' else 8.5; q=(P[0][0],P[0][1]+o,P[1][0],P[1][1]+o,7); n=math.hypot(q[2]-q[0],q[3]-q[1])
            for t in [6 if k=='steps' or P[0][1]<P[1][1] else 22,n-6]+([n*.36,n*.68] if n>150 else [n*.52] if n>90 else []): G.盖(*铁箍(q,t,3,sd+int(t),0))
    
    if '高柱' in sys.argv: 立柱(G)
    return G.A
def 主():
    global 出夹
    if '高柱' in sys.argv: 出夹=出夹.parent/'桥底木_高柱'
    for 名,路,到 in (('',lambda k:原夹/k/'lower.png',出夹),('抠好的',lambda k:抠夹/f'{k}_lower.png',出夹/'抠好的')):
        到.mkdir(parents=True,exist_ok=True); 旧=拼(路); A=画(旧.copy()); print(名 or '原稿','换了',int((A!=旧).any(-1).sum()),'格，多出来',int(((A[...,3]>0)&(旧[...,3]==0)).sum()),'半透明',int(((A[...,3]>0)&(A[...,3]<255)).sum()))
        for k in 块:
            x,y,w,h=BLK[k]; f=np.array(Image.open(路(k)).convert('RGBA')); t=max(y,Y0); f[t-y:]=A[t-Y0:y+h-Y0,x-X0:x-X0+w]; Image.fromarray(f).save(到/f'{k}_lower.png',optimize=True)
if __name__=='__main__': 主()
