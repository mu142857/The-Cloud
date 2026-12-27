"""集市街面、牲口市、木廊的长影子。地面和东西都从 云/planets/tools/town_map.py 现拼的整张里取（只读），不用另外登记摊子在哪。
死的（房子、棚、摊、柱、吊着的布）画成贴在地面上的图；人的由 scripts/sun.gd 现算，这里照着它的着色器仿一份，只为了看。
太阳照「人站到跟前那一刻」算，所以摊子和它旁边的人影子朝同一边。脚本：python3 -B 看.py；出图：python3 -B 出.py"""
import sys,json,math; from pathlib import Path
import numpy as np; from PIL import Image,ImageFilter
R=Path(__file__).resolve().parents[4]; G=R/'云/planets'; O=R/'云/art/sand_town/街影'
时段={'noon':dict(压=2.1,斜=1.3,半=38.,浓=1.),'morning':dict(压=1.4,斜=1.55,半=43.,浓=1.),'evening':dict(压=1.35,斜=1.6,半=44.,浓=.92)}
毯子=[(6377,17),(7600,15),(8607,17),(9213,14)]                       # 搭在街沿上的旧毯子：中间在哪、半宽（镇坐标，照图量的）
桥=(6130,9950)                                                       # 街面这一段是石桥，两头是土路
是石=lambda x,y: (y<460)&(x>桥[0])&(x<桥[1])
X1,X2=5240,10840                                                     # 集市从哪到哪（镇坐标）
def 开(x,y,段):
    """town_map 当模块用：一次一个镜头、一个时段"""
    for k in ('town_map','fresh','crowd_spots','swing','hang_rest','hang_sim','hang_town'): sys.modules.pop(k,None)
    sys.argv=['town_map.py','屏',str(x),str(y),'--newlook','--时段',段]; p=str(G/'tools')
    if p not in sys.path: sys.path.insert(0,p)
    import town_map as T; T.J['wide']=[w for w in T.J['wide'] if not w['layer'].startswith('街影')]; return T      # 上一版已经挂进游戏的影子不算，不然影子上再叠影子
def 录(T):
    """跑一遍，记下：地面画完那一刻的样子、街上每件东西和每个人画在哪"""
    件,人,底=[],[],[]; 段=['后']; W0,P0=T.wides,T.put; 摆=[0]; import swing; Q0=swing.pose
    def pose(*a,**k): 摆[0]=1; return Q0(*a,**k)                    # 会晃的布：摆完紧接着就画，下一次 put 就是它
    def put(im,t,x,y,add=False):
        if 段[0]=='屋人' and t.width>90: 件.append(('墙',t,int(x),int(y)))
        elif 段[0]=='摊' and not add: 件.append(('布' if 摆[0] else '摊',t,int(x),int(y)))
        elif 段[0]=='人' and not add: 人.append((t,int(x),int(y)))
        摆[0]=0; return P0(im,t,x,y,add)
    def W5(im,s,o):                                                    # town_map 的 whole() 按这个次序画，走到哪一步就知道画的是什么
        k=s[0][1] if len(s)==1 and s[0][0]=='main' else None
        if k==2: 底.append(im.copy()); 段[0]='屋'
        if k==5: 段[0]='摊'
        if k==7: 段[0]='人'
        if k==8: 段[0]='完'
        W0(im,s,o)
        if k==3: 段[0]='屋人'
    T.wides,T.put,swing.pose=W5,put,pose; im=T.whole(False); T.wides,T.put,swing.pose=W0,P0,Q0
    for w in T.J['wide']:                                               # 鼓楼画在崖那一层，也是立在街上的墙
        if w['layer']=='鼓楼' and w.get('look')!='old': 件.append(('墙',Image.open(T.ROOT/w['pic'].removeprefix('res://planets/')).convert('RGBA'),w['at'][0]-T.X0,w['at'][1]-T.Y0)); break
    for w in T.J['wide']:                                               # 踩上去会沉的几样（破车架、草料包）从块图里拆出来单放了，照样有影子
        if w['layer'].startswith('踩_') and X1<w['at'][0]<X2: 件.append(('摊',Image.open(T.ROOT/w['pic'].removeprefix('res://planets/')).convert('RGBA'),w['at'][0]-T.X0,w['at'][1]-T.Y0))
    return 底[0],件,人,im
def 已有影(T,a,平):
    """石墩、柱子早就画在地上的影子：土里头又暗又不红的那几片"""
    R_,B_=a[...,0].astype(float),a[...,2].astype(float); m=平&~格石(T,平.shape)&(a[...,:3].mean(-1)<118)&((R_-B_)<R_*.46); q=Image.fromarray(m)
    q=q.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(5)); k=np.array(q)&平; 灰=平&~格石(T,平.shape)&((R_-B_)<R_*.50)&(a[...,:3].mean(-1)<150)
    近=np.array(Image.fromarray(k).filter(ImageFilter.MaxFilter(7))); return k|近&灰
def 数框(q,n):
    """每个像素周围 n×n 里有几格是真的"""
    r=n//2; c=np.pad(np.pad(q.astype(np.int32),r).cumsum(0).cumsum(1),((1,0),(1,0))); return c[n:,n:]-c[:-n,n:]-c[n:,:-n]+c[:-n,:-n]
涨=lambda q,n: 数框(q,n)>0
缩=lambda q,n: 数框(~q,n)==0
def 分宽窄(已,平,亮):
    """晒着的地上细细一条的是柱子的影子，换成新颜色；宽的是石墩的、夹在石墩影子里的小灰块，只往暖里带，明暗不动"""
    补=缩(涨(已,15),15); 宽=涨(缩(补,17),25)&补; 宽=缩(涨(宽,31),31)&平; 旁=平&~已; n=np.maximum(数框(旁,41),1)
    r=20; c=np.pad(np.pad(np.where(旁,亮,0).astype(np.float64),r).cumsum(0).cumsum(1),((1,0),(1,0))); 周=(c[41:,41:]-c[:-41,41:]-c[41:,:-41]+c[:-41,:-41])/n
    return 已&~宽&(周>=115),宽|已&(周<115)
def 块里的(T,形):
    """画死在块图里的棚子、柱子、木台阶也有影子。大片的石墩、墙不算（它们的影子地上早画了）"""
    M=np.zeros(形,bool)
    for b in T.B:
        if not b['id'].startswith('sand_ji'): continue
        for l in b['w']['layers']:
            if l['name'] not in ('upper','lower','main'): continue
            f=b['d']/(l['name']+'.png'); q=T.ROOT/'art/newlook'/f.relative_to(T.ROOT/'art'); f=q if q.exists() else f
            if not f.exists(): continue
            m=np.array(Image.open(f).convert('RGBA'))[...,3]>127; u=Image.fromarray(m); 
            小=u.resize((m.shape[1]//4,m.shape[0]//4),0); 芯=小.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(13)).resize((m.shape[1],m.shape[0]),0); m&=~np.array(芯)
            x,y=b['x']+round(l.get('at',(0,0))[0])-T.X0,b['y']+round(l.get('at',(0,0))[1])-T.Y0; h,w=m.shape; M[max(y,0):y+h,x:x+w]|=m[max(-y,0):][:形[0]-max(y,0),:形[1]-x]
    return M
def 走线(T,楼梯=False):
    """每一列人的脚在哪一行：街面、下层的土地、木廊。返回几条 (名, x 起, 每列的 y)"""
    L=[]
    for b in T.B:
        if not b['id'].startswith('sand_ji'): continue
        楼=[(h['at'][0]+b['x'],h['at'][1]+b['y']) for h in b['w'].get('houses',[])]
        for p in b['w']['paths']:
            if p['kind']=='walk' or p['kind']=='platform' and ('廊' in p['a']+p['b']): L.append((p['a']+'→'+p['b'],[(b['x']+q[0],b['y']+q[1]) for q in p['points']]))
    return L
def 地面(T,底):
    """能铺影子的地方：从脚底往下，一直到压着的那道暗缝。返回 每列的脚 (层, x)、平地遮罩、离脚几行"""
    a=np.array(底); H,W=a.shape[:2]; 亮=a[...,:3].mean(-1); 平=np.zeros((H,W),bool); 深=np.zeros((H,W),np.float32); 脚=np.full((H,W),-1,np.int32); 厚=np.zeros((H,W),np.int32)
    井=[(b['x']+p['points'][0][0],min(q[1] for q in p['points'])+b['y'],max(q[1] for q in p['points'])+b['y']) for b in T.B if b['id'].startswith('sand_ji') for p in b['w']['paths'] if p['kind']=='ladder']
    点={b['id']+'/'+p[k]:(p['points'][i][0]+b['x'],p['points'][i][1]+b['y']) for b in T.B for p in b['w']['paths'] for k,i in (('a',0),('b',-1))}      # 上下两块之间的梯子记在 sand.json
    井+=[(点[j['a']][0],min(点[j['a']][1],点[j['b']][1]),max(点[j['a']][1],点[j['b']][1])) for j in json.loads((G/'data/maps/sand.json').read_text())['bridges'] if j['kind']=='ladder' and j['a'] in 点 and j['b'] in 点]
    for 名,P in 走线(T):
        if '二楼' in 名 or P[0][1]>1050 or P[0][1]>500 and P[0][0]>10000: continue      # 二楼屋里、水窖和菜窖：晒不到太阳
        xs=np.arange(math.ceil(P[0][0]),math.floor(P[-1][0])+1); ys=np.interp(xs,*zip(*P)).round().astype(int); u,v=xs-T.X0,ys-T.Y0; D=np.zeros(len(xs),int)
        for i,(x,y) in enumerate(zip(u,v)):
            c=亮[y+1:y+54,x]<(52 if 是石(xs[i],ys[i]) else 60); c=c[:-4]&c[1:-3]&c[2:-2]&(是石(xs[i],ys[i])|c[3:-1]&c[4:]); q=np.flatnonzero(c[5:]); D[i]=5+q[0] if len(q) else 14 if 是石(xs[i],ys[i]) else 46
        if P[0][1]<430: D=np.where((xs>桥[0])&(xs<桥[1]),np.minimum(D,16),D)                                  # 街沿：搭着毯子的地方没有那道暗缝，封个顶
        if 460<P[0][1]<760: D=np.minimum(D,5)                              # 木廊：一层板子，底下是空的
        k=15; D=np.array([np.median(D[max(i-k,0):i+k+1]) for i in range(len(D))]); D=np.array([D[max(i-6,0):i+7].mean() for i in range(len(D))]).round().astype(int)
        绿=np.array([P[0][1]<430 and any(abs(x+T.X0-q)<=w+1 for q,w in 毯子) for x in u])      # 搭在街沿上的旧毯子：自己盖着石头，整列让开
        for x,y,d,g in zip(u,v,D,绿):
            if g or not 是石(x+T.X0,y+T.Y0) and any(abs(x+T.X0-q)<=17 and abs(y+T.Y0-t)<20 and d_>t+40 for q,t,d_ in 井): continue      # 毯子；往下的井口
            for j in range(0,d+1):
                yy=y+j
                if 亮[yy,x]<50 and j>1: continue
                平[yy,x]=True; 深[yy,x]=j; 脚[yy,x]=y; 厚[yy,x]=d
    return a,平,深,(脚,厚)
def 日x(cam):
    """画着的太阳在屏幕上哪一列（sky.gd 的 sun）"""
    b=json.loads((G/'data/sky.json').read_text()); s=next((q for q in b['走法']['地上']['段'] if cam<q['到']),b['走法']['地上']['段'][-1]); return s['日'][0]-round((cam-s['起'])*b['图']['天']['速'][0])
def 噪(X,Y,gx,gy,sd):
    r=np.random.RandomState(sd).rand(997); f=lambda i,j: r[(i*131+j*7919)%997]; u,v=X/gx,Y/gy; i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a,b=a*a*(3-2*a),b*b*(3-2*b)
    return (f(i,j)*(1-a)+f(i+1,j)*a)*(1-b)+(f(i,j+1)*(1-a)+f(i+1,j+1)*a)*b-.5
def 斜(x,段):
    q=时段[段]; rel=240-np.array([日x(v-240) for v in np.atleast_1d(x)],float); return q['斜']*rel/(np.abs(rel)+q['半'])
def 矮影(形,斜_,步=1.25,最短=18,种=61):
    """矮东西（高不到 38 格）的影子。照 压 算只剩十来格，太阳又差不多在正后方，就成了扣在脚下的倒影。所以单独拉长、斜够，越远越窄越碎。
    形：轮廓，最下一行贴地。返回 (影, 离脚几成, 左边补了几列)，影的第一行是脚下第一行"""
    形=形.copy(); 形[-1]=形[-3:].any(0)      # 脚底高低差一两行的，补平，不然贴脚漏一道亮边
    h,w=形.shape; E=max(int(h*步),最短); 斜_=math.copysign(max(abs(斜_),1.05),斜_); 边=int(abs(斜_)*E)+6; e,x=np.mgrid[:E,:w+边*2]; f=e/(E-1); 心=w/2; 收=1-.42*f**1.3
    n=噪(x+种*7,e*1.,9.,2.6,种); 从=(x-边-斜_*e+n*(1+5*f)-心)/收+心; 行=np.clip(np.round(h-1-f*(h-2)).astype(int),0,h-1); 列=np.round(从).astype(int)
    v=(列>=0)&(列<w)&形[行,np.clip(列,0,w-1)]; return v&(噪(x-e*斜_+种,e*1.,7.,1.8,种+1)>-.62+.62*np.clip((f-.45)/.55,0,1)),f,边
def 矮的(摊,平,深,脚):
    """从街上的单件里把单独立着、不到 38 格高的挑出来：[(轮廓, 左, 脚)]。摊：只有单件，不算画死在块图里的（柱子会把它连走）"""
    from scipy.ndimage import label,find_objects
    带=np.zeros_like(摊); ys,xs=np.nonzero(平&(深==0)); f=脚[ys,xs]
    for k in range(0,64): 带[np.clip(f-k,0,摊.shape[0]-1),xs]=True
    out=[]; 号,_=label(摊&带)
    for i,(sy,sx) in enumerate(find_objects(号),1):
        m=号[sy,sx]==i; w=m.shape[1]; 列=xs[(xs>=sx.start)&(xs<sx.stop)&(np.abs(f-sy.stop)<12)]
        if w<14 or w>70 or len(列)<w*.8: continue
        脚_=int(np.median(脚[ys,xs][(xs>=sx.start)&(xs<sx.stop)&(np.abs(f-sy.stop)<12)])); 高=脚_-sy.start
        if not 9<=高<38 or m[-min(5,len(m)):].any(0).mean()<.6: continue
        out.append((m[:高+1] if 高+1<=len(m) else np.pad(m,((0,高+1-len(m)),(0,0)),'edge'),sx.start,脚_))
    return out
def 死影(T,a,平,深,脚厚,件,段):
    """返回每个像素暗几档：0 / 1（房子、棚底下）/ 2（柱子、货、摊腿）"""
    脚,厚=脚厚; H,W=平.shape; q=时段[段]; 实=块里的(T,(H,W)); 顶=np.zeros((H,W),bool); 布=顶.copy(); 单=顶.copy()
    for 类,t,x,y in 件:
        m=np.array(t)[...,3]>127; h,w=m.shape; y0,x0=max(y,0),max(x,0); y1,x1=min(y+h,H),min(x+w,W)
        if y1<=y0 or x1<=x0: continue
        (顶 if 类=='墙' else 实)[y0:y1,x0:x1]|=m[y0-y:y1-y,x0-x:x1-x]
        if 类=='布': 布[y0:y1,x0:x1]|=m[y0-y:y1-y,x0-x:x1-x]
        if 类=='摊': 单[y0:y1,x0:x1]|=m[y0-y:y1-y,x0-x:x1-x]
    土=平&~是石(np.arange(W)[None]+T.X0,np.arange(H)[:,None]+T.Y0); 矮=矮的(单,土,深,脚)
    for 类,t,x,y in 件:                                                # 自己矮、却挨着高东西（牌坊边的石头）：连在一起认不出来，单独再认一遍
        if 类!='摊' or t.width>80 or t.height>60 or x<0 or y<0 or x+t.width>W or y+t.height>H: continue
        M=np.zeros((H,W),bool); M[y:y+t.height,x:x+t.width]=np.array(t)[...,3]>127
        for m,x0,f0 in 矮的(M,土,深,脚):
            if not any(x0<u+n.shape[1] and u<x0+m.shape[1] and abs(f0-v)<40 for n,u,v in 矮): 矮.append((m,x0,f0)); print('挨着高东西的',(x0+T.X0,f0+T.Y0))
    for m,x0,f0 in 矮: 实[f0-len(m)+1:f0+1,x0:x0+m.shape[1]]&=~m      # 它自己那一截倒影不要了
    ys,xs=np.nonzero(平); e=深[ys,xs]; f=脚[ys,xs]; 列=np.arange(W); 斜_=斜(列[::1]+T.X0,段)[xs]; wx=xs+T.X0
    晃=噪(wx,e*1.,13.,3.4,41); 从=xs-斜_*e+晃*(1.2+.35*e)
    def 取(M,x,y): x=np.clip(np.round(x).astype(int),0,W-1); y=np.clip(np.round(y).astype(int),0,H-1); return M[y,x]
    v=np.zeros(len(xs))
    for i in (-1,0,1):
        for j in (-1,0,1): v+=取(实,从+i*(1+.06*e),f-3-e*q['压']+j*1.5)
    薄=是石(wx,ys+T.Y0)|(厚[ys,xs]<9)                       # 街面只有十来格高：货堆只在脚边压一道，柱子才拖到底
    窄=~(取(实,从-6,f-3-e*q['压'])|取(实,从+6,f-3-e*q['压'])); 硬=(v/9+晃*(.18+.012*e)>.45)&(~薄|窄|(e<2.4+3*晃))
    罩=np.zeros(len(xs))
    for h in range(26,112,3): 罩=np.maximum(罩,取(实,从,f-h)&取(实,从-9,f-h)&取(实,从+9,f-h))          # 头顶上横着一片的才算棚
    墙=取(顶,从,f-14)|取(顶,从,f-30)
    边=np.zeros(len(xs))                                                # 离棚子边多远：越靠边越碎，漏进来一块块太阳
    for g in (6,14,24):
        边+=np.any([取(实,从-g,f-h)&取(实,从+g,f-h) for h in range(26,112,6)],0)|(取(顶,从-g,f-22)&取(顶,从+g,f-22))
    破=噪(wx-e*1.2,e*1.,19.,5.,77)+.7*噪(wx-e*1.2,e*1.,7.,2.6,78); 软=((罩>0)|墙)&(破>np.choose(边.astype(int),(.12,-.16,-.42,-.70))+np.where(薄,.26,0))
    global 布影; 布影=np.zeros((H,W),bool); 布影[ys,xs]=np.any([取(布,从,f-h) for h in range(20,112,3)],0)&~(硬&窄)&~墙      # 布落下来的影子，跟着风挪；柱子、房子的不动
    global 棚图; 棚图=np.zeros((H,W),bool); z=(((罩>0)|墙)&(e==0)); X_,F_,墙_=xs[z],f[z],墙[z]; 顶高=np.where(墙_,30,0); 末=np.where(墙_,30,112); 完=np.zeros(len(X_),bool)      # 棚顶在脚上头几格：站到顶上去的人不算在棚底下
    for h in range(26,251):
        有=np.where(墙_,取(顶,X_,F_-h),取(实,X_,F_-h)&取(实,X_-9,F_-h)&取(实,X_+9,F_-h)); 顶高=np.where(有&~完,h,顶高); 末=np.where(有&~完,h+10,末); 完|=h>末
    for x_,f_,h in zip(X_,F_,顶高): 棚图[max(f_-h,0):f_+3,x_]=h>0
    S=np.zeros((H,W),np.uint8); S[ys,xs]=np.where(硬,2,np.where(软,1,0))
    for m,x0,f0 in 矮:
        s,_,边=矮影(m,float(斜(x0+m.shape[1]/2+T.X0,段)[0]),种=61+x0%30)
        print('矮',段,(x0+T.X0,f0+T.Y0),'宽高',m.shape[::-1])
        for e in range(len(s)):
            y=f0+1+e; c=np.nonzero(s[e])[0]+x0-边; c=c[(c>=0)&(c<W)]
            if y<H: c=c[平[y,c]&(脚[y,c]>f0-12)]; S[y,c]=2
    return S
def 填满(S,平):
    """人影到哪儿停：有影子的地方连同漏在里头的小块太阳。小洞里不落人影，不然像一滴一滴的"""
    m=np.pad(S>0,9); f=lambda q,n,o: np.array(Image.fromarray(q).filter(o(n))); m=f(f(m,9,ImageFilter.MaxFilter),9,ImageFilter.MinFilter)[9:-9,9:-9]; return m&平
def 收碎(S,平):
    """一两个像素的碎点、碎洞收掉"""
    for _ in range(2):
        n=sum((np.roll(S,d,ax)==S).astype(int) for d,ax in ((1,0),(-1,0),(1,1),(-1,1))); 邻=np.maximum(np.roll(S,1,1),np.roll(S,-1,1)); 低=np.minimum(np.roll(S,1,1),np.roll(S,-1,1)); S=np.where((n<=1)&平,np.where(S>0,低,邻),S).astype(np.uint8)
    return S*平
档=((118.,.36),(86.,.30)); 石档=((86.,.30),(60.,.26))
坡=np.array([(30,40,17,15),(52,76,37,28),(76,110,61,43),(98,138,82,57),(122,164,108,76),(150,194,141,102)],float)      # 影子里的石头和土：深褐到暖褐，不发灰不发青，也不锈
土坡=np.array([(30,38,18,14),(52,80,36,24),(76,116,58,36),(98,146,78,48),(122,176,104,64),(150,204,136,92)],float)      # 土地上的更暖
def 压(a,S,深,石,已):
    """暗一档、两档：亮的往下收到那一档，本来就暗的几乎不动，所以叠几层都不会更黑。颜色往暖里收。街沿最上头那一线朝天，留得亮一点"""
    o=a.astype(float).copy(); L=np.maximum(o[...,:3].mean(-1),1); 沿=30*(深<1)+14*(深==1); 动=np.zeros(S.shape,bool)
    for n in (1,2):
        T_=np.where(石,石档[n-1][0],档[n-1][0]); k=档[n-1][1]; t=T_+沿; z=(S==n)&((L>t*.97)|已); 动|=z; l=np.where(L>t,t+(L-t)*k,L*.97)[z]; 暖=np.where(石[z][:,None],*[np.stack([np.interp(l,q[:,0],q[:,i]) for i in (1,2,3)],-1) for q in (坡,土坡)]); 原=o[z,:3]*(l/L[z])[:,None]; w=np.where(已[z],.0,.3)[:,None]; o[z,:3]=原*w+暖*(1-w)      # 旧的灰影子整个换成新影子的颜色
    o[~动]=0; return np.clip(np.round(o),0,255).astype(np.uint8)                         # 只留有影子的地方，不透明；傍晚的颜色由游戏去染
细=np.array((0x8a,0x34,0x18),float); 墨=np.array((0x29,0x0c,0x13),float); 石细=np.array((0x7c,0x4c,0x36),float); 石墨=np.array((0x2c,0x16,0x12),float)      # 石头街上的人影少一点红
def 人影(im,T,cam,平,遮,人,段,浓=.6):
    """仿 sun_shadow.gdshader：每个人一片。同一处只留最浓的那个，不叠"""
    q=时段[段]; H,W=平.shape; 日=cam[0]+日x(cam[0])-T.X0; A=np.zeros((H,W)); 
    for t,x,y in 人:
        if not (cam[0]-T.X0-120<x<cam[0]-T.X0+500 and cam[1]-T.Y0-90<y<cam[1]-T.Y0+280): continue
        m=np.array(t)[...,3]>127
        if not m.any(): continue
        ch,cw=m.shape; py=y+int(np.nonzero(m.any(1))[0].max()); xs_=np.nonzero(m.any(0))[0]; cz=(xs_.min()+xs_.max())/2; px=x+cz; cwf=py-y+1
        ex=np.arange(0,int((cwf-3)/q['压'])+1); X=np.arange(max(int(px-110),0),min(int(px+110),W))
        E,XX=np.meshgrid(ex,X,indexing='ij'); rel=XX-round(日); away=np.abs(rel); b=q['半']+q['斜']*E-away; frm=np.sign(rel)*.5*(-b+np.sqrt(b*b+4*away*q['半']))-rel+(XX-px); ox=cz+frm; oy=cwf-3-E*q['压']; cl=np.clip((E-.5)/5,0,1); v=np.zeros(E.shape)
        for i in range(-2,3):
            for j in range(-2,3):
                u=np.floor(ox+.5+i*(1+1.3*cl)).astype(int); w=np.floor(oy+.5+j*(1+1.3*cl)).astype(int); z=(u>=0)&(u<cw)&(w>=0)&(w<ch); v+=np.where(z,m[np.clip(w,0,ch-1),np.clip(u,0,cw-1)],0)
        f=np.clip(E*q['压']/(cwf-3),0,1); n=噪(XX+T.X0,E*1.,13.,3.4,9)*(.22+f*.30); g=np.clip((v/25-.10*np.exp(-E/1.2)-.42+n)/(.10+f*.45)+.5,0,1)*(1-.62*np.clip((f-.25)/.75,0,1)); Yp=py+E+1; ok=(Yp>=0)&(Yp<H); A[Yp[ok],XX[ok]]=np.maximum(A[Yp[ok],XX[ok]],g[ok])
    A*=平*~遮*q['浓']*浓; A=np.floor(A*6+.5)/6; o=im.astype(float); 石=格石(T,(H,W))[...,None]; c=np.where(石,石细+(石墨-石细)*(A*A)[...,None],细+(墨-细)*(A*A)[...,None]); k=np.where(A>0,A,1)**.7*.88*(A>0); o[...,:3]=o[...,:3]*(1-k[...,None])+c*k[...,None]; return np.clip(np.round(o),0,255).astype(np.uint8)
def 格石(T,形): Y,X=np.ogrid[:形[0],:形[1]]; return 是石(X+T.X0,Y+T.Y0)
def 记布(P,a,S,平,T):
    """布的影子记成透明度 250，边外再画三格记成 4。scripts/air.gdshader 的 shade 照风左右挪这条边，地上的纹路不动；别处看都和不晃一样"""
    k=布影&(S>0)&(P[...,3]>0); 近=S*k
    for _ in range(3): 近=np.where(近>0,近,np.maximum(np.roll(近,1,1),np.roll(近,-1,1)))
    边=(近>0)&~k&平&(P[...,3]==0)&(a[...,3]>0); Q=压(a,np.where(边,近,0).astype(np.uint8),0*S+9.,格石(T,S.shape),np.zeros_like(k)); 空=边&(Q[...,3]==0); Q[空]=a[空]; P[边,:3]=Q[边,:3]; P[边,3]=4; P[k,3]=250; return P
def 算(cam,段):
    """→ (白天颜色的影子图, 分档, 平地, 原来就画着的影子)。地面一律取白天的，东西取那个时段的"""
    T=开(*cam,'noon'); 底,件,人,_=录(T); a,平,深,脚=地面(T,底)
    if 段!='noon': T=开(*cam,段); _,件,人,_=录(T)
    S=收碎(死影(T,a,平,深,脚,件,段),平); 已=已有影(T,a,平); 细,宽=分宽窄(已,平,a[...,:3].mean(-1)); 细&=~涨(宽,23); S[宽]=0; S[细]=2; P=压(a,S,深,格石(T,S.shape),细); 宽&=a[...,3]>0; l=a[...,:3].mean(-1)[宽]; 暖=np.stack([np.interp(l,土坡[:,0],土坡[:,i]) for i in (1,2,3)],-1); 暖*=(l/np.maximum(暖.mean(-1),1))[:,None]; P[宽,:3]=np.clip(np.round(a[宽,:3]*.25+暖*.75),0,255); P[宽,3]=255; return T,记布(P,a,S,平,T),S,平,(已|宽)&平
def 拼(段,屏):
    """照 影.json 的挂法摆好，人影也铺上，裁几屏出来：[(没有影子, 有影子)]。一次拼整条街，屏 = [(x, y)]；人影照每一屏自己的太阳算"""
    T=开(*屏[0],段); _,_,人,原=录(T); H,W=原.height,原.width; 平=np.zeros((H,W),bool); 遮=平.copy(); 块={b['id']:b for b in T.B}
    for f in O.glob('平_*.png'):
        b=块[f.stem[2:]]; x,y=b['x']-T.X0,b['y']-T.Y0
        for M,n in ((平,f.name),(遮,'遮'+f.name[1:])): m=np.array(Image.open(O/n))[...,3]>0; M[y:y+m.shape[0],x:x+m.shape[1]]|=m
    条=[q for q in json.loads((O/'影.json').read_text()) if 段 in q['when']]; out=[]; W0=T.wides; C0=T.CAM
    for cam in 屏:
        T.CAM=T.SHOT=list(cam) if isinstance(C0,list) else tuple(cam)
        def wides(im,s,o):
            if s==[['main',2]] and not 做[0]:
                做[0]=1
                for q in 条: t=Image.open(R/q['pic']).convert('RGBA'); T.put(im,T.world(t,*q['at']) if T.TINT else t,q['at'][0]-T.X0,q['at'][1]-T.Y0)
                X,Y=cam[0]-T.X0,cam[1]-T.Y0; im.paste(Image.fromarray(人影(np.array(im),T,cam,平,遮,人,段)))
            return W0(im,s,o)
        裁=(cam[0]-T.X0,cam[1]-T.Y0,cam[0]-T.X0+480,cam[1]-T.Y0+270); 前=T.whole(False).crop(裁); 做=[0]; T.wides=wides; 后=T.whole(False).crop(裁); T.wides=W0; out.append((前.convert('RGB'),后.convert('RGB')))
    return out
