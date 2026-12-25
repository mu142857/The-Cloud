"""全星球定住的火和灯，一支笔画：炉口的火舌、灯焰、火照出来的光一圈圈涨落。12 或 16 格一圈，每格 100 毫秒。
底图从 cloud_steam 现在装着的新画面里取（只读）。出 会动/火/：名字.png（横排格子）、火.json（写法和 sand_jing.json 的 wide 一样）。python3 -B 火.py"""
from 底 import *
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
    收(名,F,a,at,over=['main',1])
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
    A,at=屋('sand_huaishu','mian'); a=A[84:166,20:140]; o0=(at[0]+20,at[1]+84); c=(38,46); m=a[...,:3].astype(int); 光=(m[...,0]-m[...,2]>88)&(np.arange(82)[:,None]<56); 口=(m[...,0]>215)&(m[...,1]>150)&(np.arange(82)[:,None]>60); v=拍(N,5); X,Y,d=圈((82,120),(0,0),c,62,1.,8); F=[]
    for n in range(N): f=呼吸(a,c,v[n],光,.055); f[...,:3]=照(f,台阶(d)*(a[...,3]>0),v[n],力=.13); 炉膛(f,(0,0),口,n,N,3); F.append(f)
    收('面铺炉火',F,a,o0,over=['main',3])
    A,at=屋('sand_ji_s2','tang'); a=A[43:131,20:165]; o0=(at[0]+20,at[1]+43); m=a[...,:3].astype(int); 口=(m[...,0]>235)&(m[...,1]>185)&(np.arange(88)[:,None]>60)&(np.abs(np.arange(145)-68)<16); c=(68,78); v=拍(N,9); X,Y,d=圈((88,145),(0,0),c,70,1.,18); F=[]
    for n in range(N): f=a.copy(); f[...,:3]=照(a,台阶(d)*(a[...,3]>0),v[n],力=.16); 炉膛(f,(0,0),口,n,N,6); F.append(f)
    收('糖铺炉火',F,a,o0,over=['main',3],inside=True)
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
        收(f'窑里火眼{i+1}',F,a,(at[0]+x-42,at[1]+y-42),over=['main',3])
    A,at=屋('sand_qu_s2','gang'); x,y=187,352; a=A[y-30:y+5,x-30:x+30]; m=a[...,:3].astype(int); 口=(np.abs(np.arange(60)-30)<6)&(m[...,0]>100)&(m[...,0]-m[...,2]>60)&(np.arange(35)[:,None]>20); print('缸屋炉口',口.sum()); v=拍(N,31); X,Y,d=圈((35,60),(0,0),(30,30),26,1.,40); F=[]
    for n in range(N): f=a.copy(); f[...,:3]=照(a,台阶(d)*(a[...,3]>0),v[n],力=.24); 炉膛(f,(0,0),口,n,N,2,炭); F.append(f)
    收('缸屋小炉',F,a,(at[0]+x-30,at[1]+y-30),over=['main',3],inside=True)
    for 名,哪,(x,y),R,更 in (('淘家油灯','室内',(206,112),44,dict(over=['main',3],inside=True)),('淘家窗里的灯','前墙',(207,114),20,dict(over=['main',6],fades='sand_qu_x2/tao'))):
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
