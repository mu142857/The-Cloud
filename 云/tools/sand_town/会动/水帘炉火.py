"""凉沟水帘台的落水（两张，1.2 秒和 1.7 秒，合起来不重样）、茶棚的炉火和茶壶的热气。出到 云/art/sand_town/会动/：<名字>.png（横排格子）+ 格子.json（位置是沟坐标，格式和 sand_lg.json 的 gou.anim 一样）。
落水照真的算：t0 时刻离开石沿的那一小段，t 秒后落了 g/2·t²，所以越往下越快、拉得越长、断得越开；一圈 12 或 17 格，头尾自己接上。python3 -B 水帘炉火.py"""
import json; from pathlib import Path
import numpy as np; from PIL import Image
R=Path(__file__).resolve().parents[4]; O=R/'云/art/sand_town/会动'; N=12; DT=.1; 圈=N*DT; G=340.
水=[(108,157,124),(151,203,150),(242,242,196)]
def 落(n,x,y0,y1,段,a,at,圈=圈,最亮=2):
    """一根水线：段 = [(什么时候离开石沿, 流了多久)]。a = 这一格的画布，at = 画布左上角"""
    t=n*DT; T=np.sqrt(2*(y1-y0)/G)
    for y in range(y0,y1):
        离=(t-np.sqrt(2*(y-y0+.5)/G))%圈
        for s,d in 段:
            u=(离-s)%圈
            if u<d:                                                  # u 小 = 先走的，就是下头那一端
                k=(y-y0)/(y1-y0); c=2 if u>d*.72 and k>.12 else 1 if k>.3 or u<d*.5 else 0
                if u<d*.18 and k>.3: c=0
                a[y-at[1],x-at[0]]=(*水[min(c,最亮)],255); break
    if any(((t-s)%圈)>圈-.32 for s,_ in 段): a[y0-at[1],x-at[0]]=(*水[1],255); a[y0-1-at[1],x-at[0]]=(*水[0],255)      # 快掉下来之前，石沿上攒着一颗
    return [((t-(s+T))%圈,d) for s,d in 段]                             # 每一段头到地上多久了
def 点(a,at,x,y,c):
    x,y=int(round(x))-at[0],int(round(y))-at[1]
    if 0<=y<a.shape[0] and 0<=x<a.shape[1]: a[y,x]=(*水[c],255)
def 溅(a,at,x,y,过,重):
    """落地：先一小撮往两边跳，再落回来，台面上的亮水往两边摊开、散掉"""
    if 过>.42: return
    for q,(vx,vy) in enumerate(((-19,-46),(15,-58),(27,-36),(-31,-30))[:1+2*重] if x%2 else ((17,-50),(-24,-33),(-13,-58))[:1+2*重]):
        X=x+vx*过; Y=y-1+vy*过+170*过*过
        if Y<y: 点(a,at,X,Y,2 if 过<.2 else 1)
    w=1+int(过*(17 if 重 else 10))
    for d in range(-w,w+1):
        if 过<.15 or abs(d)>w-2-重: 点(a,at,x+d,y,2 if 过<.25 else 1)
def 水帘(哪张):
    """一 = 12 格，有大的那根和落进罐子的；二 = 17 格。台面积水的亮处只画在一"""
    at=(1108,1914); W,H=120,118; F=[]; 台=2029; 罐口=2004; M=(12,17)[哪张]; 圈=M*DT
    根=([(1164,1922,台,[(0,.30),(.42,.10),(.60,.34),(1.02,.09)]),(1172,1921,台,[(.50,.05),(1.10,.06)]),(1189,1923,罐口,[(.05,.05),(.45,.04),(.80,.06)]),(1152,1916,台,[(.58,.035)])],
        [(1170,1925,台,[(.12,.07),(.36,.22),(.92,.08),(1.24,.20)]),(1160,1919,台,[(.34,.04),(.83,.05),(1.41,.04)]),(1181,1927,台,[(.72,.05),(1.55,.035)]),(1198,1931,台,[(.22,.04)]),(1206,1933,台,[(1.0,.035)])])[哪张]
    for n in range(M):
        a=np.zeros((H,W,4),np.uint8)
        for x,(c0,L) in ({1166:(1,6),1171:(1,4),1142:(1,3),1214:(1,3)} if 哪张==0 else {}).items():             # 台面上积着的水，亮处慢慢挪
            s=round(2.2*np.sin(2*np.pi*(n/M)+x)); [点(a,at,x+s+d,台+1,c0) for d in range(-L,L+1) if (d+x)%7]
        for x,y0,y1,段 in 根:
            for 过,d in 落(n,x,y0,y1,段,a,at,圈): 溅(a,at,x,y1,过,int(d>.15))
        F.append(a)
    return F,at
气=[(176,176,138),(214,211,180),(236,233,212),(255,253,246)]                 # 背着光的薄边、淡的、中间、嘴边最浓的
def 热气(底):
    """茶壶嘴吐的气，连着吐，一圈 16 格里浓两回、淡两回。每一小团照自己离开壶嘴多久走：先往右上冲，很快慢下来；
    往上越来越宽；拧一下以后从中间破开，分成三缕各拧各的，再一段段断掉，到草檐跟前散完。"""
    at=(1850,1166); W,H=56,50; M=16; 圈=M*DT; 嘴=(1864,1209); F=[]; Z=3; Y,X=np.mgrid[0:H*Z,0:W*Z]/Z; X=X+at[0]+.17; Y=Y+at[1]+.17; r=np.random.RandomState(11); 粒=r.rand(3,40); 命=1.75
    for n in range(M):
        D=np.zeros(X.shape)
        for s in np.arange(0,圈,.02):
            股=.64+.34*np.sin(2*np.pi*s/圈+.6)+.18*np.sin(4*np.pi*s/圈+2.2)                    # 这一刻壶里冒得多不多
            for 几 in range(3):
                老=n*DT-s+圈*几
                if not 0<=老<命: continue
                k=老/命; 高=5*(1-np.exp(-老/.12))+17*老; 中=嘴[0]+3.*(1-np.exp(-老/.25))+10.5*老**1.25+(.1+2.2*老)*np.sin(2*np.pi*s/.8-1.5*老); 开=np.clip((老-.42)/.75,0,1)**1.1
                for j in range(3):                                      # 三缕：破开以前叠在一起
                    x=中+(j-1)*5.2*开+开*1.9*np.sin(2*np.pi*(s/圈*2+j*.37)+2.6*老); y=嘴[1]-高+(-1.5,2.2,-3.5)[j]*开; w=.42+1.15*min(老,.55)*(1-.55*开)
                    断=1-np.clip((老-.70)/.5,0,1)*(粒[j,int(s/圈*20)%20]*1.7); v=股*max(断,0)*(1-k)**.8*(1+1.5*np.exp(-老/.22))*(1,.9,.75)[j]/(3-2*开)
                    D+=v*np.exp(-((X-x)**2+(Y-y)**2)/(2*w*w))/(.5+w)*.62
        D=D.reshape(H,Z,W,Z).mean((1,3)); a=np.zeros((H,W,4),np.uint8); y=np.arange(H)[:,None]+at[1]
        右=(np.roll(D,1,1)-D)>.04; 嘴边=np.clip((嘴[1]-y)/30,0,1)                    # 右边背着光的那一侧；越往上越难到最浓
        a[D>.13]=(*气[1],110); a[D>.24]=(*气[1],225); a[(D>.13)&(D<.40)&右]=(*气[0],170); a[D>.40+.18*嘴边]=(*气[2],245); a[D>.66+.75*嘴边]=(*气[3],255)
        a[np.broadcast_to(y>嘴[1],D.shape)]=0; 檐=(底[...,:3].astype(int).sum(-1)<330)&(y<嘴[1]-20); a[檐]=0      # 草檐前头一点不留
        F.append(a)
    return F,at
灯=[(144,57,6),(196,104,22),(232,158,62),(253,238,193)]
def 炉火(底):
    """底 = 茶棚现在的样子（沟坐标 at 开始的一块），只改炉膛里头、炉口一圈、木板上那摊光"""
    at=(1828,1212); W,H=48,44; F=[]; cx,cy=1846,1243
    Y,X=np.mgrid[0:H,0:W]; X=X+at[0]; Y=Y+at[1]; 膛=(((X-cx)/6)**2+((Y-cy)/6)**2<1)&(Y<1249); 圈_=(((X-cx)/7.4)**2+((Y-cy)/7.4)**2<1)&(Y<1249)&~膛
    波=lambda n,k,p: np.sin(2*np.pi*(k*n/N)+p)
    for n in range(N):
        亮=.5+.24*波(n,2,.4)+.17*波(n,3,1.9)+.12*波(n,5,.2); a=np.zeros((H,W,4),np.uint8)
        a[膛]=(*((112,41,8) if 亮<.36 else (128,49,7) if 亮<.62 else 灯[0]),255)
        for dx,h0,w,p in ((-3,5.2,1.6,0),(0,8.2,2.2,2.1),(3,5.8,1.5,4.0)):
            h=h0+1.9*波(n,2,p)+1.1*波(n,3,p*1.7); 上=1249-Y; 偏=dx+(.10*上)*波(n,2,p+1.)*1.4; u=上/max(h,1); z=膛&(u>0)&(u<=1)&(np.abs(X-cx-偏)<=w*np.clip(1.25-u,0,1)**.8)
            a[z]=(*灯[1],255); z2=z&(u<.72)&(np.abs(X-cx-偏)<=w*.75*np.clip(1.1-u,0,1)); a[z2]=(*灯[2],255); z3=z2&(u<(.46 if dx else .55)); a[z3]=(*灯[3],255)
        for m in(2,5,8): x=cx-5+m+(n+m)//5%2; a[1248-at[1],x-at[0]]=(*灯[2 if (n+m)%4 else 1],255)      # 炭，轮着红
        def 染(z,色,k):                                                   # 火光照上去：往暖里推，分三档，不发蒙
            q=底[z][:,:3].astype(float); a[z]=np.concatenate([np.clip(q+(np.array(色)-q)*k[z][:,None],0,255),np.full((z.sum(),1),255)],1).astype(np.uint8)
        档=lambda v: np.floor(np.clip(v,0,1)*5+.5)/5
        染(圈_,(214,112,44),档(np.full(X.shape,.25+.5*亮)))
        r=np.abs(X-cx)/(9+7*亮)+(Y-1250)/14; 地=(Y>=1250)&(Y<1256)&(r<1)&(底[...,3]>0); 染(地,(236,146,60),档((1-r)*(.35+.55*亮)))
        壶=(Y>=1217)&(Y<1223)&(X>1838)&(X<1856)&(底[...,3]>0)&(底[...,:3].sum(-1)<230); 染(壶,(150,74,34),档((Y-1215)/8*(.18+.70*亮)))                  # 茶壶底下
        罐边=np.where(壶,9,(底[...,:3].sum(-1)<230)&(X>=1862)); 左=np.cumsum(罐边==1,1); 罐=(罐边==1)&(Y>1226)&(Y<1251)&(左<=(2+2.4*亮)*np.clip(1.1-np.abs(Y-1243)/17,0,1)); 染(罐,(146,70,32),档(np.clip(1-左/6,0,1)*(.30+.80*亮)))      # 大罐朝炉子那侧
        F.append(a)
    return F,at
def 存(n,F,at,**k):
    F=np.array(F); ys,xs=np.where(F[...,3].any(0)); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; F=F[:,y0:y1,x0:x1]; Image.fromarray(np.concatenate(list(F),1)).save(O/f'{n}.png',optimize=True); Image.fromarray(np.concatenate(list(F),0)).save(O/f'{n}_竖.png',optimize=True)      # 竖的给游戏用
    return dict(n=n,size=[int(x1-x0),int(y1-y0)],cells=len(F),at=[int(at[0]+x0),int(at[1]+y0)],ms=100,**k)
if __name__=='__main__':
    O.mkdir(exist_ok=True); 底=np.array(Image.open(O/'底_茶棚.png').convert('RGBA'))
    J=[]
    for i,n in enumerate(('水帘_一','水帘_二')): F,at=水帘(i); J.append(存(n,F,at,z=['main',1]))
    F,at=热气(底[1166-1060:1216-1060,1850-1610:1906-1610]); J.append(存('热气_茶壶',F,at,跟着='茶棚')); F,at=炉火(底[1212-1060:1256-1060,1828-1610:1876-1610]); J.append(存('炉火_茶棚',F,at,跟着='茶棚'))
    H=R/'云/art/sand_town/凉沟/半腰/6b_气和水.png'; a=np.array(Image.open(H).convert('RGBA')); a[880:,50:240]=0; a[130:176,840:870]=0; print('6b 剩下',(a[...,3]>0).sum()); Image.fromarray(a).save(O/'6b_没有水和气.png',optimize=True)      # 定住的水帘和热气都抠掉
    (O/'格子.json').write_text(json.dumps(J,ensure_ascii=False,indent=1)+'\n'); print(J)
