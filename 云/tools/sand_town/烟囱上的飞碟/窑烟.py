"""坡顶那团烟：64×48 一团，8 格从小到大再散开，两排两种样子（上排往上拱，下排贴着地滚）。→ 云/art/sand_town/烟囱上的飞碟/窑烟.png（512×96）
画法：一堆球拼成一团，球自己绕着转、越长越大；受光从左上来（坡顶上太阳在门洞左边，早中晚都是），所以这张图不许左右翻。
颜色是原色，游戏里只乘时段的颜色。python3 -B 窑烟.py（几秒）"""
import numpy as np; from PIL import Image; from pathlib import Path
O=Path(__file__).resolve().parents[3]/'art/sand_town/烟囱上的飞碟'; W,H,N=64,48,8
色=np.array([(88,38,28),(122,60,42),(166,98,68),(206,146,104),(236,190,142),(252,226,184)],float)      # 底下暗红褐 → 朝太阳的米黄
def 哈(i,j,k): v=np.sin(i*127.1+j*311.7+k*74.7)*43758.5453; return v-np.floor(v)
def 噪(x,y,k):
    i,j=np.floor(x),np.floor(y); f,g=x-i,y-j; f,g=f*f*(3-2*f),g*g*(3-2*g); return (哈(i,j,k)*(1-f)+哈(i+1,j,k)*f)*(1-g)+(哈(i,j+1,k)*(1-f)+哈(i+1,j+1,k)*f)*g-.5
def 团(种,n,籽=None):
    r=np.random.RandomState((4,1)[种] if 籽 is None else 籽); k=n/(N-1); 长=[.42,.60,.76,.88,.97,1.04,1.10,1.14][n]; 宽,高=((18.5,12.),(21,7.6))[种]; Y,X=np.mgrid[0:H,0:W].astype(float); X-=31.5; Y-=25 if 种==0 else 29
    # 从后往前一个个圆包叠：上头的在后，底下的在前；每个包自己有亮面和暗面，边上啃掉一点，跟着时间转
    体=np.zeros((H,W),bool); v=np.zeros((H,W)); 包=[]; 转=r.rand(); 个=(6,7)[种]
    for i in range(个):
        a0=2*np.pi*((i*.618+转)%1); d=np.sqrt((i+.4)/个)*(.92+.16*r.rand()); R0=(12.2-4.2*d+2.4*r.rand())*((1.,.80)[种]); 相=r.rand()*9
        a=a0+(np.cos(a0)*.55+(r.rand()-.5)*.8)*k*(1 if 种==0 else .7)      # 左边的往左翻、右边的往右翻
        包.append((np.sin(a)*d*高*长*(1. if np.sin(a)<0 else .72)-(4.*k if 种==0 else 1.5*k),np.cos(a)*d*宽*长,R0*长*(1+.10*np.sin(相+k*5)),相))
    for cy,cx,R,相 in sorted(包):
        dx,dy=X-cx,(Y-cy)*1.10; 角=np.arctan2(dy,dx); 毛=.7*np.sin(3*角+相+k*3)+.55*np.sin(5*角+相*2-k*4)+噪(X/3.2,Y/2.8,相)*1.2
        q=np.hypot(dx,dy)-毛*(R/8)**.5; 在=q<R; h=np.sqrt(np.maximum(1-(q/R)**2,0)); 光=1.25-np.hypot(dx+.46*R,dy+.86*R)/R*.98
        v=np.where(在,2.75+光*1.85-cy/(高*长+3)*1.5-cx/(宽*长+6)*.30,v); 体|=在
    级=np.clip(np.floor(v+噪(X/3.5,Y/2.5,种+7)*.10),0,5).astype(int)
    # 散：先从边上和下风头撕开，后面几格里头也破洞
    边=np.zeros((H,W)); 核=体.copy()
    for e in range(1,7):
        p=np.pad(核,1); 核=p[1:-1,1:-1]&p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]; 边=np.where(核,e,边)
    散=max(0,(n-1.5)/5.5); 撕=噪(X/5.5+k*2.2,Y/3.2,种+11)*1.15+噪(X/2.4,Y/1.9+k,种+13)*.45
    体=体&(边/6*.75+撕+.62>散*1.16+.10*(边<1))
    for _ in range(2):                                                      # 单个的点不要，至少连着两格
        p=np.pad(体,1).astype(int); 邻=p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]; 体=体&(邻>=1+(_==0))
    浓=[1.,1.,1.,.94,.82,.66,.48,.30][n]; 薄=体&(边/6+撕*.5<.12+.30*散); a=np.where(薄,浓*.62,浓)
    级=np.where(薄&(级<4),级+1,级); o=np.zeros((H,W,4)); o[...,:3]=色[级]; o[...,3]=np.where(体,np.round(a*16)/16,0)*255; o[~体]=0
    return o.astype(np.uint8)
def 出():
    s=np.concatenate([np.concatenate([团(j,n) for n in range(N)],1) for j in (0,1)],0); assert not s[[0,H-1,H,2*H-1]][...,3].any(),'碰到上下边了'
    for n in range(N): assert not s[:,[n*W,n*W+W-1],3].any(),f'第 {n} 格碰到左右边了'
    im=Image.fromarray(s); im.save(O/'窑烟.png',optimize=True); return im
if __name__=='__main__':
    im=出(); b=Image.new('RGBA',im.size,(233,190,150,255)); b.alpha_composite(im); b.convert('RGB').crop((0,0,W*N//1,H*2)).resize((W*N*4,H*8),0).save(O/'看图_窑烟_八格.png')
