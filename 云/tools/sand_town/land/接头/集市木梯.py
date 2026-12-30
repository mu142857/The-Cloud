"""集市桥底下所有木梯的接头（12-30 连接处）。直接改游戏里的 lower.png，原样存在 云/docs/连接处/旧图/集市暗渠凉沟/，每次从原样重画，跑几遍都一样。
谁压着谁：踏板压在三角垫木上，垫木坐在斜梁上，中间不留空；上头的梁端顶着楼板的梁，底下钉一块托木接住；落在楼板上的平着切，不许戳穿楼板；落地的踩一块垫板。
走线、踏板的高低、斜梁的木纹照旧（stair 同一个种子）。集市_桥底木.py、两种地二、台阶磨损 重跑以后要再跑这个。
  集市木梯.py        写回 planets/art/newlook/areas/<块>/lower.png"""
import sys,shutil; from pathlib import Path; H=Path(__file__).resolve().parents[1]; sys.dont_write_bytecode=True; sys.path[:0]=[str(H),str(H.parent),str(H.parent/'沙漠房子')]
from 集桥 import *; import 集市_桥底木 as 桥底; 料=桥底.料
图夹=CLOUD/'planets/art/newlook/areas'; 旧夹=CLOUD/'docs/连接处/旧图/集市暗渠凉沟'
块={b['id']:b['rect'] for b in J['blocks'] if (图夹/b['id']/'lower.png').exists()}
# (上头或左头, 右头, 级数, 种子, 左头怎么收, 右头怎么收)：梁 = 顶着楼板的梁，板 = 落在楼板上，地 = 落地，街 = 挂在街沿的石头上
梯=[((9064,968),(9196,1098),15,1060,'梁','板'),((8680,1136),(8730,1098),6,1061,'梁','梁'),((9700,1028),(9760,1068),6,1062,'梁','梁'),((9518,1098),(9600,1028),10,1063,'梁','梁'),
    ((9040,1418.),(9200,1268),18,1064,'地','梁'),((9320,1268),(9518,1098),22,1065,'梁','梁'),((9330,751.6),(9600,1028),31,1066,'街','梁'),((10304,1068),(10360,1110),7,1922,'梁','梁'),
    ((10490,860),(10600,960),12,1923,'梁','梁'),((10720,1110),(10772,1130),5,1944,'梁','梁'),((11000,988),(11210,772.6),24,1969,'板','街'),((11200,988),(11330,1130),16,1970,'梁','板'),((10896,1268),(11050,1418),17,1971,'梁','地')]
绳=[(9096,1330,9130,1382),(9386,1180,9420,1230),(10926,1290,10962,1356)]      # 柱上绑的绳和挂的绳圈压在梯子前头，不盖
磨={1064,1065}                                                                  # 这两段踏板上被磨花过，留着几粒冒头的，清掉
def 读(根):
    a=np.zeros((Y1-Y0,X1-X0,4),np.uint8)
    for k,(x,y,w,h) in 块.items(): q=np.array(Image.open(根(k)).convert('RGBA')); t=max(y,Y0); a[t-Y0:y+h-Y0,x-X0:x-X0+w]=q[t-y:][:Y1-t]
    return a
def 托(B,x,y,w,h,sd,l=.36):
    """托木：钉在梁底，一头接住斜梁。上亮下暗，角磨掉一格，一颗钉。"""
    X,Y=B.X,B.Y; m=(X>=x)&(X<x+w)&(Y>=y)&(Y<y+h)&~(((X<x+1)|(X>=x+w-1))&(Y>=y+h-1)); L(B,m,料(X-x,Y-y-h/2,h,w,sd,l),WOOD,0); L(B,m&(X<x+1),l+.09,WOOD,0); L(B,m&(Y<y+1),l+.10,WOOD,0); L(B,m&(Y>=y+h-1),l-.08,WOOD,0); L(B,(np.abs(X-x-w//2)<1)&(Y>=y+h//2-1)&(Y<y+h//2+1)&m,.24,WOOD,0)
def 一段(A,q):
    a,b,n,sd,左,右=q; x0,x1=a[0],b[0]; 下右=b[1]>a[1]; top,bot=min(a[1],b[1]),max(a[1],b[1]); bx0,by0,bx1,by1=int(x0)-16,int(top)-10,int(x1)+18,int(bot)+24
    s=np.s_[by0-Y0:by1-Y0,bx0-X0:bx1-X0]; new=lambda: Board(bx0,by0,bx1-bx0,by1-by0); O=new(); X,Y=O.X,O.Y; steps(O,[a,b],n,sd); 旧=O.a[...,3]>0; now=A[s].copy()
    守=np.zeros(X.shape,bool)
    for u,v,w,h in 绳: 守|=(X>=u)&(X<w)&(Y>=v)&(Y<h)&(now[...,3]>0)&~旧
    g=np.interp(X,[x0,x1],[a[1],b[1]]); st=np.broadcast_to(stair([a,b],O.xs,n,sd)[None],X.shape); i=(X>=x0)&(X<x1); f=math.atan2(b[1]-a[1],x1-x0)
    # 先把旧的梯子（连两头的铁箍、戳穿楼板的尖）清干净
    箍=(X>=x0-2)&(X<x1+2)&(Y>g+4)&(Y<g+18)&(now[...,3]>0); 空=旧|箍&((X<x0+14)|(X>x1-14)|旧)
    if sd in 磨: 空|=i&(Y>=st-4)&(Y<st+7)&~旧
    空|=(np.abs(Y-g-10.5)<9)&i&(now[...,3]>0)&~守 if sd in 磨 else 空
    空&=~守; now[空]=0
    B=new(); 梁=i&(Y>g+6)&(Y<g+15)
    u=(X-x0)*math.cos(f)+(Y-a[1])*math.sin(f); v=(Y-g-10.5)*math.cos(f); 长=math.hypot(x1-x0,b[1]-a[1]); L(B,梁,料(u,v,8.6*math.cos(f),长,sd,.335),WOOD,0); L(B,梁&~np.roll(梁,1,0),.46,WOOD,0)
    # 垫木：每级底下一块三角，上平下斜，整级都坐实
    k=np.cumsum(np.pad(np.diff(st[0]),(1,0))!=0); 垫=i&(Y>=st+3)&(Y<=g+6.5); L(B,垫,.315+.03*(cellrand(k,8,sd)[None]-.5),WOOD,0); L(B,垫&(Y<st+4),.265,WOOD,0)
    头=np.zeros(X.shape,bool)
    for q_ in np.unique(k[(O.xs>=x0)&(O.xs<x1)]):
        c=O.xs[(k==q_)&(O.xs>=x0)&(O.xs<x1)]; e=c.max() if 下右 else c.min(); 头|=(X==e); 
    L(B,垫&头,.39,WOOD,0)                                                        # 朝外那一面接到一点光
    板=i&(Y>=st)&(Y<st+3); cr=cellrand(k,5,sd)[None]; L(B,板,np.where(Y<st+1,.76-.08*(cr<.25),.42+.08*(cellrand(k,6,sd)[None]-.5)),WOOD,0)
    if 长>90:                                                                    # 长的中间箍两道铁，箍在斜梁上，不压踏板
        for t in ((.36,.68) if 长>150 else (.52,)):
            w=(x0,a[1]+10.5,x1,b[1]+10.5,7); C=new(); 桥底.铁箍(w,长*t,3,sd,0)[1](C); m=(C.a[...,3]>0)&(Y>=st+3); B.a[m]=C.a[m]
    切=np.zeros(X.shape,bool); T=[]
    for 端,(xe,ye),向 in ((左,a,-1),(右,b,1)):
        ye=round(ye)
        if 端=='板': 切|=(Y>=ye)&(np.abs(X-xe)<26)
        if 端=='地': gy=np.round(ground(O.xs))[None]+1; 切|=(Y>=gy)&(np.abs(X-xe)<34)
        if 端=='梁':
            x=xe-9 if 向==1 and False else (xe-9 if (向==-1) else xe-4); T.append((x,ye+9,13,8))      # 楼板在梯子外头那一侧：托木一半钉在楼板梁底，一半接住斜梁
            T.append((xe-3 if 向==-1 else xe-1,ye+4,4,6))
        if 端=='街': T.append((xe-4 if 向==-1 else xe-5,ye+8,9,12))
    B.a[切]=0
    for j,(x,y,w,h) in enumerate(T):
        C=new(); 托(C,x,y,w,h,sd+40+j,.36 if h>6 else .30); m=(C.a[...,3]>0)&~板; B.a[m]=C.a[m]
    if '地' in (左,右):                                                          # 落地：斜梁脚底下垫一块扁木，压在地面上
        xe,ye=(a if 左=='地' else b); xc=xe+(9 if 左=='地' else -9); gy=int(round(ground(np.array([float(xc)]))[0]))+1; 托(B,xc-11,gy-3,19,4,sd+60,.40)
    m=(B.a[...,3]>0)&~守; now[m]=B.a[m]; A[s]=now
def 主():
    旧夹.mkdir(parents=True,exist_ok=True)
    for k in 块:
        o=旧夹/f'{k}_lower.png'
        if not o.exists(): shutil.copy2(图夹/k/'lower.png',o)
    A=读(lambda k:旧夹/f'{k}_lower.png'); 旧=A.copy(); [一段(A,q) for q in 梯]
    for k,(x,y,w,h) in 块.items():
        f=np.array(Image.open(旧夹/f'{k}_lower.png').convert('RGBA')); t=max(y,Y0); e=min(y+h,Y1); f[t-y:e-y]=A[t-Y0:e-Y0,x-X0:x-X0+w]
        if (f!=np.array(Image.open(图夹/k/'lower.png').convert('RGBA'))).any(): Image.fromarray(f).save(图夹/k/'lower.png',optimize=True); print(k)
    print('改了',int((A!=旧).any(-1).sum()),'格')
if __name__=='__main__': 主()
