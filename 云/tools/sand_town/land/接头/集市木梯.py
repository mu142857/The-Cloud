"""集市桥底下所有木梯的接头（12-30 连接处）。直接改游戏里的 lower.png，原样存在 云/docs/连接处/旧图/集市暗渠凉沟/，每次从原样重画，跑几遍都一样。
谁压着谁：踏板压在三角垫木上，垫木坐在斜梁上，中间不留空；上头的梁端顶着楼板的梁，底下钉一块托木接住；落在楼板上的平着切，不许戳穿楼板；落地的踩一块垫板。
走线、踏板的高低、斜梁的木纹照旧（stair 同一个种子）。集市_桥底木.py、两种地二、台阶磨损 重跑以后要再跑这个。
  集市木梯.py        写回 planets/art/newlook/areas/<块>/lower.png"""
import sys,shutil; from scipy import ndimage as ndi; from pathlib import Path; H=Path(__file__).resolve().parents[1]; sys.dont_write_bytecode=True; sys.path[:0]=[str(H),str(H.parent),str(H.parent/'沙漠房子')]
from 集桥 import *; import 集市_桥底木 as 桥底; 料=桥底.料
图夹=CLOUD/'planets/art/newlook/areas'; 旧夹=CLOUD/'docs/连接处/旧图/集市暗渠凉沟'
块={b['id']:b['rect'] for b in J['blocks'] if (图夹/b['id']/'lower.png').exists()}
# (上头或左头, 右头, 级数, 种子, 左头怎么收, 右头怎么收)：梁 = 顶着楼板的梁，板 = 落在楼板上（楼板在前），侧 = 钉在楼板外侧、齐梁底切平（楼板在后），地 = 落地，街 = 挂在街沿的石头上
梯=[((9064,968),(9196,1098),15,1060,'梁','板'),((8680,1136),(8730,1098),6,1061,'梁','梁'),((9700,1028),(9760,1068),6,1062,'梁','梁'),((9518,1098),(9600,1028),10,1063,'梁','梁'),
    ((9040,1418.),(9200,1268),18,1064,'地','梁'),((9320,1268),(9518,1098),22,1065,'梁','梁'),((9330,751.6),(9600,1028),31,1066,'街','梁'),((10304,1068),(10360,1110),7,1922,'梁','梁'),
    ((10490,860),(10600,960),12,1923,'梁','梁'),((10720,1110),(10772,1130),5,1944,'梁','梁'),((11000,988),(11210,772.6),24,1969,'侧','街'),((11200,988),(11330,1130),16,1970,'梁','侧'),((10896,1268),(11050,1418),17,1971,'梁','地')]
绳=[(9096,1330,9130,1382),(9386,1180,9420,1230),(10926,1290,10962,1356),(10356,1117,10378,1142)]      # 柱上绑的绳和挂的绳圈压在梯子前头，不盖
磨={1064,1065}                                                                  # 这两段踏板上被磨花过，留着几粒冒头的，清掉
def 读(根):
    a=np.zeros((Y1-Y0,X1-X0,4),np.uint8)
    for k,(x,y,w,h) in 块.items(): q=np.array(Image.open(根(k)).convert('RGBA')); t=max(y,Y0); a[t-Y0:y+h-Y0,x-X0:x-X0+w]=q[t-y:][:Y1-t]
    return a
def 托(B,x,y,w,h,sd,l=.36,钉=True):
    """托木：钉在梁底，一头接住斜梁。上亮下暗，角磨掉一格，一颗钉。"""
    X,Y=B.X,B.Y; m=(X>=x)&(X<x+w)&(Y>=y)&(Y<y+h)&~(((X<x+1)|(X>=x+w-1))&(Y>=y+h-1)); L(B,m,料(X-x,Y-y-h/2,h,w,sd,l),WOOD,0); L(B,m&(Y>=y+h-1),l-.08,WOOD,0)
    if 钉: L(B,m&(X<x+1),l+.09,WOOD,0); L(B,m&(Y<y+1),l+.10,WOOD,0); L(B,(np.abs(X-x-w//2)<1)&(Y>=y+h//2-1)&(Y<y+h//2+1)&m,.24,WOOD,0)
def 框(q): a,b=q[:2]; x0,x1=int(a[0])-16,int(b[0])+18; y0,y1=int(min(a[1],b[1]))-10,int(max(a[1],b[1]))+24; return np.s_[y0-Y0:y1-Y0,x0-X0:x1-X0],lambda: Board(x0,y0,x1-x0,y1-y0)
def 护(X,Y,now,旧):
    守=np.zeros(X.shape,bool)
    for u,v,w,h in 绳: 守|=(X>=u)&(X<w)&(Y>=v)&(Y<h)&(now[...,3]>0)&~旧
    return 守
def 清(A,q,动):
    """旧的梯子连两头的铁箍、戳穿楼板的尖，先全清干净"""
    a,b,n,sd=q[:4]; x0,x1=a[0],b[0]; s,new=框(q); O=new(); X,Y=O.X,O.Y; steps(O,[a,b],n,sd); 旧=O.a[...,3]>0; now=A[s]; g=np.interp(X,[x0,x1],[a[1],b[1]]); st=stair([a,b],O.xs,n,sd)[None]; i=(X>=x0)&(X<x1)
    空=旧|(X>=x0-2)&(X<x1+2)&(Y>g+4)&(Y<g+18)&(now[...,3]>0)&((X<x0+14)|(X>x1-14))
    if sd in 磨: 空|=i&(Y>=st-4)&(Y<g+18)&(now[...,3]>0)
    空&=~护(X,Y,now,旧); now[空]=0; 动[s]|=空
def 画(A,q,动):
    a,b,n,sd,左,右=q; x0,x1=a[0],b[0]; 下右=b[1]>a[1]; s,new=框(q); O=new(); X,Y=O.X,O.Y; steps(O,[a,b],n,sd); now=A[s]; 守=护(X,Y,now,O.a[...,3]>0)
    g=np.interp(X,[x0,x1],[a[1],b[1]]); st=np.broadcast_to(stair([a,b],O.xs,n,sd)[None],X.shape); i=(X>=x0)&(X<x1); f=math.atan2(b[1]-a[1],x1-x0)
    B=new(); 梁=i&(Y>g+6)&(Y<g+15)
    u=(X-x0)*math.cos(f)+(Y-a[1])*math.sin(f); v=(Y-g-10.5)*math.cos(f); 长=math.hypot(x1-x0,b[1]-a[1]); L(B,梁,料(u,v,8.6*math.cos(f),长,sd,.335),WOOD,0); L(B,梁&~np.roll(梁,1,0),.46,WOOD,0)
    # 垫木：每级底下一块三角，上平下斜，整级都坐实
    k=np.cumsum(np.pad(np.diff(st[0]),(1,0))!=0); 垫=i&(Y>=st+3)&(Y<=g+6.5); L(B,垫,.315+.03*(cellrand(k,8,sd)[None]-.5),WOOD,0); L(B,垫&(Y<st+4),.265,WOOD,0)
    头=np.zeros(X.shape,bool)
    for q_ in np.unique(k[(O.xs>=x0)&(O.xs<x1)]):
        c=O.xs[(k==q_)&(O.xs>=x0)&(O.xs<x1)]; 头|=X==(c.max() if 下右 else c.min())
    L(B,垫&头,.39,WOOD,0)                                                        # 朝外那一面接到一点光
    板=i&(Y>=st)&(Y<st+3); cr=cellrand(k,5,sd)[None]; L(B,板,np.where(Y<st+1,.76-.08*(cr<.25),.42+.08*(cellrand(k,6,sd)[None]-.5)),WOOD,0)
    if 长>90:                                                                    # 长的中间箍两道铁，箍在斜梁上，不压踏板
        for t in ((.36,.68) if 长>150 else (.52,)):
            w=(x0,a[1]+10.5,x1,b[1]+10.5,7); C=new(); 桥底.铁箍(w,长*t,3,sd,0)[1](C); m=(C.a[...,3]>0)&(Y>=st+3); B.a[m]=C.a[m]
    切=np.zeros(X.shape,bool); T=[]
    for 端,(xe,ye),向 in ((左,a,-1),(右,b,1)):
        ye=round(ye)
        if 端=='板': 切|=(Y>=ye)&(np.abs(X-xe)<26)
        if 端=='侧': 切|=(Y>=ye+9)&(np.abs(X-xe)<26)
        if 端=='地': gy=np.round(ground(O.xs))[None]+1; 切|=(Y>=gy)&(np.abs(X-xe)<34)
        if 端=='梁': T.append((xe-3,ye+4,7,6)); T.append((xe-9 if 向==-1 else xe-4,ye+9,13,8))      # 楼板在梯子外头那一侧：托木一半钉在楼板梁底，一半接住斜梁
        if 端=='街': T.append((xe-4 if 向==-1 else xe-5,ye+8,9,12))
    B.a[切]=0
    for j,(x,y,w,h) in enumerate(T): C=new(); 托(C,x,y,w,h,sd+40+j,.36 if h>6 else .30,h>6); m=(C.a[...,3]>0)&~板; B.a[m]=C.a[m]
    if '地' in (左,右):                                                          # 落地：斜梁脚底下垫一块扁木，压在地面上
        xe,ye=(a if 左=='地' else b); xc=xe+(9 if 左=='地' else -9); gy=int(round(ground(np.array([float(xc)]))[0]))+1; 托(B,xc-11,gy-3,19,4,sd+60,.40)
    m=(B.a[...,3]>0)&~守; now[m]=B.a[m]; 动[s]|=m
def 梁回(A,动):
    """楼板的梁在梯子前头：被梯子占过的地方照原样补回来。最上面 5 格板面归 hang.gd 画，不补"""
    for kd,a,w in 桥底.听():
        if kd!='deck': continue
        P=a[0]; x0,x1=int(P[0][0])-6,int(P[-1][0])+7; y0,y1=int(min(p[1] for p in P))-2,int(max(p[1] for p in P))+18
        if len(P)>2 and P[-1][1]!=P[0][1] or y1>Y1: continue
        s=np.s_[y0-Y0:y1-Y0,x0-X0:x1-X0]
        if not 动[s].any(): continue
        B=Board(x0,y0,x1-x0,y1-y0); deck(B,*a,**w); d=B.Y-np.interp(B.X,[p[0] for p in P],[p[1] for p in P]); m=(B.a[...,3]>0)&(d>=5)&(d<9)&动[s]
        if any(q[4+j]=='侧' and x0<=q[j][0]<=x1 and abs(q[j][1]-P[0][1])<20 for q in 梯 for j in (0,1)): m&=A[s][...,3]==0
        for r in np.unique(np.nonzero(m)[0]):                                    # 梁底露出来的横梁头不补：补半个更难看，那几格照同一行的梁色
            c=B.a[r][(B.a[r,:,3]>0)&(d[r]>=5)&(d[r]<9)]; v=c[:,:3].astype(int).sum(1); mid=c[np.argsort(v)[len(v)//2]]; far=m[r]&(np.abs(B.a[r,:,:3].astype(int).sum(1)-int(mid[:3].astype(int).sum()))>40); B.a[r][far]=mid
        A[s][m]=B.a[m]
def 零碎(A,M,动):
    """别的接头，一处一行。坐标是集市的（槐树坐标加 1960、460）"""
    def 改(m,v): A[m]=v[m]; n=m&(M[...,3]>0); M[n]=v[n]; 动[m]=True
    for x0,x1,y0,y1 in ((11504,11508,1223,1229),(11401,11405,1301,1304)):        # 缝补摊底下两根柱子：一半踩在上一级、一半悬着，往下接到下一级
        s=np.s_[y0-Y0:y1-Y0,x0-X0:x1-X0]; v=A.copy(); v[s]=A[y0-Y0-3:y0-Y0-2,x0-X0:x1-X0]; m=np.zeros(A.shape[:2],bool); m[s]=A[s][...,3]==0; 改(m,v)
    B=Board(8518,1130,40,40); 托(B,8529,1140,9,6,3101,.31,False); 托(B,8526,1145,15,8,3102); v=A.copy(); m=np.zeros(A.shape[:2],bool); s=np.s_[1130-Y0:1170-Y0,8518-X0:8558-X0]; m[s]=(B.a[...,3]>0)&(A[s][...,3]==0); v[s]=B.a; 改(m,v)      # 坡中台：斜板和平板的梁中间空着一截，垫木接住两头
def 坡头(A,M):
    """木廊三右头：长坡的亮边一直画到楼板正面上，把前沿切了一道。坡收在楼板底下，正面照旁边的板补平"""
    行={1111:'947357',1112:'5c4132',1113:'5c4132',1114:'5c4132',1115:'3e271f',1116:'3e271f',1117:'3e271f',1118:'3e271f'}
    for Y,c in 行.items():
        for X in range(10705,10719):
            v=(int(c[:2],16),int(c[2:4],16),int(c[4:],16),255)
            if X<10708 and Y in (1112,1113,1114): v=A[Y-Y0,10700-X0]
            elif X==10708: v=(0x3e,0x27,0x1f,255)
            A[Y-Y0,X-X0]=v; M[Y-Y0,X-X0]=v
def 楼板补(A,M,旧M,S,动):
    """旧梯头拿掉以后，楼板厚度里露出来的该是楼板，不是后面的墙：照同一行最近的、没动过的楼板颜色补。缝补摊楼板左头那个透墙的洞是老毛病，一起补"""
    import json
    for t in json.load(open(CLOUD/'planets/art/newlook/踩上去会动/集市/件.json'))['things']:
        if t.get('type')!='deck': continue
        x0,x1,y=t['x0']-X0,t['x1']-X0,t['y']-Y0; n=0
        if x0<0 or y<0 or x1>M.shape[1] or y+9>M.shape[0]: continue
        for r in range(y+3,y+9):                                                 # 上面三格是板面的亮边，不动
            码=旧M[r,x0:x1,:3].astype(int)@(65536,256,1); 实=旧M[r,x0:x1,3]>200; 色,数=np.unique(码[实],return_counts=True); 常=色[数>=max(6,实.sum()*.08)]          # 这一行占得多的几种颜色就是楼板
            是=np.isin(码,常)&实; 木=np.zeros(M.shape[1],bool); 木[x0:x1]=是&~动[r,x0:x1]
            今=np.isin(M[r,x0:x1,:3].astype(int)@(65536,256,1),常); 补=np.zeros(M.shape[1],bool); 补[x0:x1]=动[r,x0:x1]&(M[r,x0:x1]==S[r,x0:x1]).all(-1)&~今
            if t['name']=='缝补摊': 补[x0:x0+6]|=~今[:6]&~动[r,x0:x0+6]
            if t['name']=='木廊一': 段=np.s_[9180-X0:9204-X0]; 补[段]|=动[r,段]&~今[9180-X0-x0:9204-X0-x0]        # 梁底补浅了的一短横
            if not 木.any(): continue
            源=np.nonzero(木)[0]
            for c in np.nonzero(补)[0]:
                k=源[np.abs(源-c).argmin()]
                if abs(k-c)>24: continue
                A[r,c]=旧M[r,k]; 动[r,c]=True; n+=1
                if M[r,c,3]: M[r,c]=旧M[r,k]
        if n: print('楼板补',t['name'],n)
def 补眼(M):
    """石阶和压边石中间漏天光的小眼（四格以内、四面都是实的），照左边那一格补"""
    l,k=ndi.label(M[...,3]==0); z=np.bincount(l.ravel()); 小=(z<=4)[l]&(l>0); 小[:,:11260-X0]=False; n=int(小.sum())
    for _ in range(4): 左=np.roll(M,1,1); m=小&(左[...,3]>0); M[m]=左[m]; 小&=~m
    print('补眼',n)
def 石墙(k):
    """没有木头的那张 main：坡背土 压在 逆光/集市 前头，和 jishi_art.py 的 pic() 一样"""
    r=[CLOUD/f'art/sand_town/{n}' for n in (f'沙漠房子/待审/集市/坡背土_东口/{k}_main.png',f'沙漠房子/待审/集市/坡背土/{k}_main.png',f'逆光/集市/{k}/main.png')]; return next(p for p in r if p.exists())
def 原(f):
    """第一次动之前的那份"""
    o=旧夹/(f.parent.name+'_'+f.name)
    if not o.exists(): shutil.copy2(f,o)
    return np.array(Image.open(o).convert('RGBA'))
def 存(f,a):
    if (a!=np.array(Image.open(f).convert('RGBA'))).any(): Image.fromarray(a).save(f,optimize=True); print(f.name)
def 影子(旧M,M,动):
    """街影是连着底下的颜色一起烘的：动过的格子照原来的明暗比例换成新颜色，不整套重烘"""
    for w in json.loads((CLOUD/'planets/data/maps/sand_jing.json').read_text())['wide']:
        if '街影' not in w.get('layer',''): continue
        x,y=w['at'][0]+1960-X0,w['at'][1]+460-Y0; W,Hh=w['size']
        if x<0 or y<0 or x+W>X1-X0 or y+Hh>Y1-Y0 or not 动[y:y+Hh,x:x+W].any(): continue
        f=CLOUD/w['pic'].replace('res://',''); a=原(f); s=np.s_[y:y+Hh,x:x+W]; m=动[s]&(a[...,3]>60)&(旧M[s][...,3]>0)&(旧M[s][...,:3]!=M[s][...,:3]).any(-1)
        k=(a[...,:3].astype(float)+1)/(旧M[s][...,:3]+1.); 好=~动[s]&(旧M[s][...,3]>0)      # 明暗照最近的、没动过的那一格；那一格没影子，这里也不该有
        r,c=ndi.distance_transform_edt(~好,return_distances=False,return_indices=True); 晒=a[...,3][r,c]<=60; k=k[r,c]; a[m,:3]=np.clip(M[s][...,:3]*k,0,255).round()[m]; a[m&晒]=0
        for q in 梯:                                                              # 落地的那两处：地上那一小截是旧铁箍的影子，直接拿掉
            for 端,(xe,ye) in ((q[4],q[0]),(q[5],q[1])):
                if 端=='地': X=np.arange(x,x+W)[None]+X0; a[动[s]&(np.abs(X-xe)<30)&(np.arange(y,y+Hh)[:,None]+Y0>ye-24)]=0
        存(f,a)
def 茶馆墙():
    """露台那架梯子的尖戳进墙里，墙上照着它抠了个洞。尖没有了，洞从底下一格往上接着补满"""
    for n in ('前墙','室内'):
        f=图夹/'sand_ji_x4/houses/cha'/f'{n}.png'; a=原(f); x,y=9040-8867-2,537-526
        for c in range(x,x+14):
            r=y
            while r<y+9 and a[r,c,3]==0: r+=1
            if r>y: a[y:r,c]=a[r,c]
        存(f,a)
def 板面(旧M,M):
    """踩上去会沉的板面是从旧底图上切下来的一条，带着旧梯头：底图换过的格子，板面上跟着换，不然板子一沉旧的就露出来"""
    import json
    夹=CLOUD/'planets/art/newlook/踩上去会动/集市'; f=夹/'图.png'; o=旧夹/'踩上去会动_集市_图.png'
    if not o.exists(): shutil.copy2(f,o)
    a=np.array(Image.open(o).convert('RGBA'))
    for t in json.load(open(夹/'件.json'))['things']:
        if t.get('type')!='deck': continue
        u,v,w,h=t['deck']; y=t['y']-t.get('deck_top',0)-Y0; x=t['x0']-X0
        if x<0 or y<0 or x+w>M.shape[1] or y+h>M.shape[0]: continue
        d=a[v:v+h,u:u+w]; 前,后=旧M[y:y+h,x:x+w],M[y:y+h,x:x+w]; m=(d==前).all(-1)&(前!=后).any(-1)&(后[...,3]>0)&(d[...,3]>0)
        if m.any(): d[m]=后[m]; print('板面',t['name'],int(m.sum()))
    if (a!=np.array(Image.open(f).convert('RGBA'))).any(): Image.fromarray(a).save(f,optimize=True); print('踩上去会动/集市/图.png')
def 主():
    旧夹.mkdir(parents=True,exist_ok=True)
    for k in 块:
        for n in ('lower','main'):
            o=旧夹/f'{k}_{n}.png'
            if not o.exists(): shutil.copy2(图夹/k/f'{n}.png',o)
    A=读(lambda k:旧夹/f'{k}_lower.png'); 旧=A.copy(); M=读(lambda k:旧夹/f'{k}_main.png'); 旧M=M.copy(); S=读(石墙); 动=np.zeros(A.shape[:2],bool)
    [清(A,q,动) for q in 梯]; [画(A,q,动) for q in 梯]; 梁回(A,动)
    实=M[...,3]>0; m=动&实; n=m&(A[...,3]>0); M[n]=A[n]; n=m&(A[...,3]==0)&(S[...,3]>0); M[n]=S[n]; print('露出来又没有石墙可补的格',int((m&(A[...,3]==0)&(S[...,3]==0)).sum()))
    楼板补(A,M,旧M,S,动); 零碎(A,M,动); 坡头(A,M); 补眼(M)
    for k,(x,y,w,h) in 块.items():
        for n,C in (('lower',A),('main',M)):
            f=np.array(Image.open(旧夹/f'{k}_{n}.png').convert('RGBA')); t=max(y,Y0); e=min(y+h,Y1); f[t-y:e-y]=C[t-Y0:e-Y0,x-X0:x-X0+w]
            if (f!=np.array(Image.open(图夹/k/f'{n}.png').convert('RGBA'))).any(): Image.fromarray(f).save(图夹/k/f'{n}.png',optimize=True); print(k,n)
    影子(旧M,M,动); 板面(旧M,M); 茶馆墙()
    print('改了',int((A!=旧).any(-1).sum()),'格')
if __name__=='__main__': 主()
