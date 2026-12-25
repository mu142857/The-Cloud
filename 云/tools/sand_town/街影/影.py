"""集市街面、牲口市、木廊的长影子。地面和东西都从 cloud_steam/tools/town_map.py 现拼的整张里取（只读），不用另外登记摊子在哪。
死的（房子、棚、摊、柱、吊着的布）画成贴在地面上的图；人的由 scripts/sun.gd 现算，这里照着它的着色器仿一份，只为了看。
太阳照「人站到跟前那一刻」算，所以摊子和它旁边的人影子朝同一边。脚本：python3 -B 看.py；出图：python3 -B 出.py"""
import sys,json,math; from pathlib import Path
import numpy as np; from PIL import Image
R=Path(__file__).resolve().parents[4]; G=R/'cloud_steam'; O=R/'云/art/sand_town/街影'
时段={'noon':dict(压=2.1,斜=1.3,半=38.,浓=1.),'evening':dict(压=1.35,斜=1.6,半=44.,浓=.92)}
X1,X2=5240,10840                                                     # 集市从哪到哪（镇坐标）
def 开(x,y,段):
    """town_map 当模块用：一次一个镜头、一个时段"""
    for k in ('town_map','fresh','crowd_spots','swing'): sys.modules.pop(k,None)
    sys.argv=['town_map.py','屏',str(x),str(y),'--newlook','--时段',段]; p=str(G/'tools')
    if p not in sys.path: sys.path.insert(0,p)
    import town_map as T; return T
def 录(T):
    """跑一遍，记下：地面画完那一刻的样子、街上每件东西和每个人画在哪"""
    件,人,底=[],[],[]; 段=['后']; W0,P0,C0,L0=T.wides,T.put,T.crowd,T.locks; H0=T.hung
    def wides(im,s,o):
        if s==[['main',2]]: 底.append(im.copy()); 段[0]='屋'
        elif s==[['main',3]]: 段[0]='墙'
        elif s==[['main',5]]: W0(im,s,o); 段[0]='摊'; return
        elif s==[['main',7]]: 段[0]='人'; return W0(im,s,o)
        elif s==[['main',8]]: 段[0]='完'
        if s==[['main',3]]: 段[0]='屋'; W0(im,s,o); 段[0]='屋人'; return
        return W0(im,s,o)
    def put(im,t,x,y,add=False):
        if 段[0]=='屋人' and t.width>90: 件.append(('墙',t,int(x),int(y)))
        elif 段[0]=='摊' and not add: 件.append(('摊',t,int(x),int(y)))
        elif 段[0]=='人' and not add: 人.append((t,int(x),int(y)))
        return P0(im,t,x,y,add)
    def W5(im,s,o):                                                    # main 5 的棚架也是摊
        if s==[['main',5]]: 段[0]='摊'
        return wides(im,s,o) if s!=[['main',5]] else W0(im,s,o)
    T.wides,T.put=W5,put; im=T.whole(False); T.wides,T.put=W0,P0
    return 底[0],件,人,im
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
    a=np.array(底); H,W=a.shape[:2]; 亮=a[...,:3].mean(-1); 平=np.zeros((H,W),bool); 深=np.zeros((H,W),np.float32); 脚=np.full((H,W),-1,np.int32)
    for 名,P in 走线(T):
        if '楼' in 名: continue                                            # 二楼屋里
        xs=np.arange(math.ceil(P[0][0]),math.floor(P[-1][0])+1); ys=np.interp(xs,*zip(*P)).round().astype(int); u,v=xs-T.X0,ys-T.Y0; D=np.zeros(len(xs),int)
        for i,(x,y) in enumerate(zip(u,v)):
            c=亮[y+1:y+48,x]; q=np.flatnonzero(c[5:]<52); D[i]=5+q[0] if len(q) else 14
        k=15; D=np.array([int(np.median(D[max(i-k,0):i+k+1])) for i in range(len(D))])
        for x,y,d in zip(u,v,D):
            for j in range(0,d+1):
                yy=y+j
                if 亮[yy,x]<50 and j>1: continue
                平[yy,x]=True; 深[yy,x]=j; 脚[yy,x]=y
    return a,平,深,脚
def 日x(cam):
    """画着的太阳在屏幕上哪一列（sky.gd 的 sun）"""
    b=json.loads((G/'data/sky.json').read_text()); s=next((q for q in b['走法']['地上']['段'] if cam<q['到']),b['走法']['地上']['段'][-1]); return s['日'][0]-round((cam-s['起'])*b['图']['天']['速'][0])
def 噪(X,Y,gx,gy,sd):
    r=np.random.RandomState(sd).rand(997); f=lambda i,j: r[(i*131+j*7919)%997]; u,v=X/gx,Y/gy; i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a,b=a*a*(3-2*a),b*b*(3-2*b)
    return (f(i,j)*(1-a)+f(i+1,j)*a)*(1-b)+(f(i,j+1)*(1-a)+f(i+1,j+1)*a)*b-.5
def 斜(x,段):
    q=时段[段]; rel=240-np.array([日x(v-240) for v in np.atleast_1d(x)],float); return q['斜']*rel/(np.abs(rel)+q['半'])
def 死影(T,a,平,深,脚,件,段):
    """返回每个像素暗几档：0 / 1（房子、棚底下）/ 2（柱子、货、摊腿）"""
    H,W=平.shape; q=时段[段]; 实=np.zeros((H,W),bool); 顶=np.zeros((H,W),bool)
    for 类,t,x,y in 件:
        m=np.array(t)[...,3]>127; h,w=m.shape; y0,x0=max(y,0),max(x,0); y1,x1=min(y+h,H),min(x+w,W)
        if y1<=y0 or x1<=x0: continue
        (顶 if 类=='墙' else 实)[y0:y1,x0:x1]|=m[y0-y:y1-y,x0-x:x1-x]
    ys,xs=np.nonzero(平); e=深[ys,xs]; f=脚[ys,xs]; 列=np.arange(W); 斜_=斜(列[::1]+T.X0,段)[xs]; wx=xs+T.X0
    晃=噪(wx,e*1.,13.,3.4,41); 从=xs-斜_*e+晃*(1.2+.35*e)
    def 取(M,x,y): x=np.clip(np.round(x).astype(int),0,W-1); y=np.clip(np.round(y).astype(int),0,H-1); return M[y,x]
    v=np.zeros(len(xs))
    for i in (-1,0,1):
        for j in (-1,0,1): v+=取(实,从+i*(1+.06*e),f-3-e*q['压']+j*1.5)
    硬=v/9+晃*(.18+.012*e)>.45
    罩=np.zeros(len(xs))
    for h in range(26,112,3): 罩=np.maximum(罩,取(实,从,f-h)&取(实,从-9,f-h)&取(实,从+9,f-h))          # 头顶上横着一片的才算棚
    墙=取(顶,从,f-14)|取(顶,从,f-30)
    破=噪(wx,e*1.,23.,4.2,77)+.6*噪(wx,e*1.,7.,2.2,78); 软=((罩>0)|墙)&(破>-.62)
    S=np.zeros((H,W),np.uint8); S[ys,xs]=np.where(硬,2,np.where(软,1,0)); return S
def 收碎(S,平):
    """一两个像素的碎点、碎洞收掉"""
    for _ in range(2):
        n=sum((np.roll(S,d,ax)==S).astype(int) for d,ax in ((1,0),(-1,0),(1,1),(-1,1))); 邻=np.maximum(np.roll(S,1,1),np.roll(S,-1,1)); 低=np.minimum(np.roll(S,1,1),np.roll(S,-1,1)); S=np.where((n<=1)&平,np.where(S>0,低,邻),S).astype(np.uint8)
    return S*平
档=((118.,.38),(90.,.34))
def 压(a,S):
    """暗一档、两档：亮的往下收到那一档的亮度，本来就暗的几乎不动，所以不会越叠越黑"""
    o=a.astype(float).copy(); L=np.maximum(o[...,:3].mean(-1),1)
    for n,(T_,k) in enumerate(档,1):
        z=S==n; l=np.where(L>T_,T_+(L-T_)*k,L*.97); f=(l/L)[...,None]*np.array((1.05,.985,.95)); o[z,:3]=(o[...,:3]*f)[z]
    return np.clip(np.round(o),0,255).astype(np.uint8)
细=np.array((0x8a,0x34,0x18),float); 墨=np.array((0x29,0x0c,0x13),float)
def 人影(im,T,cam,平,S,人,段,浓):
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
    A*=平*(1-.5*S)*q['浓']*浓; A=np.floor(A*6+.5)/6; o=im.astype(float); c=细+(墨-细)*(A*A)[...,None]; k=np.where(A>0,A,1)**.7*.88*(A>0); o[...,:3]=o[...,:3]*(1-k[...,None])+c*k[...,None]; return np.clip(np.round(o),0,255).astype(np.uint8)
def 画(T,cam,段,开影=True,浓=.6,数=None):
    """一整屏：先录，再画一遍，把影子插在地面和东西之间"""
    底,件,人,原=录(T); 裁=(cam[0]-T.X0,cam[1]-T.Y0,cam[0]-T.X0+480,cam[1]-T.Y0+270)
    if not 开影: return 原.crop(裁)
    a,平,深,脚=地面(T,底); S=收碎(死影(T,a,平,深,脚,件,段),平); W0=T.wides
    if 数 is not None: 数.update(S=S,平=平)
    def wides(im,s,o):
        if s==[['main',2]]:
            b=np.array(im); c=压(b,S); c=人影(c,T,cam,平,S,人,段,浓); im.paste(Image.fromarray(c))
        return W0(im,s,o)
    T.wides=wides; im=T.whole(False); T.wides=W0; return im.crop(裁)
