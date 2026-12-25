"""房子正面抠掉灯笼、布、菜以后，补后头的墙（sand-touch 抠的：待审/吊着的洞/<屋>_<图>.png 和 _洞.png）。只动白的地方。
python3 -B 补吊洞.py      写 待审/吊着的洞/补好/ 同名九张；写之前自己核一遍，白的以外差一格就停"""
from pathlib import Path; import numpy as np; from PIL import Image
from 外墙加厚 import 成,进,出
夹=成.parent/'待审/吊着的洞'; hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)]+[255],np.uint8)
def 开(n):
    a=np.array(Image.open(夹/(n+'.png')).convert('RGBA')); w=np.array(Image.open(夹/(n+'_洞.png')).convert('RGB')).min(-1)>200; return a,w,a.copy()
def 存(n,a,w,原):
    同=(a==原).all(-1)|((a[...,3]==0)&(原[...,3]==0)); assert not (~同&~w).any(),n; a[~w]=原[~w]; (夹/'补好').mkdir(exist_ok=True); Image.fromarray(a).save(夹/'补好'/(n+'.png')); print(n,'白',w.sum(),'补',(w&(a[...,3]>0)).sum(),'空着',(w&(a[...,3]==0)).sum())
def 横接(a,m,seed,抖=.012):                                         # 一行一行从两头接过去：左右两边的颜色在中间换手，换手的地方行行错开；再抹几道横的泥
    r=np.random.default_rng(seed); 源=a.copy(); 错=np.repeat(r.uniform(-.16,.16,a.shape[0]//2+1),2); 泥=np.repeat(r.integers(0,9,a.shape[0]//2+1),2); H,W=m.shape
    for y in range(H):
        x=np.nonzero(m[y])[0]
        for run in np.split(x,np.nonzero(np.diff(x)>1)[0]+1) if len(x) else []:
            p,q=run[0]-1,run[-1]+1; 有=lambda i:0<=i<W and 源[y,i,3]>0; l=源[y,p] if 有(p) else 源[y,q]; h=源[y,q] if 有(q) else 源[y,p]
            if l[3]==0: continue
            L,R=进(l[:3]),进(h[:3]); t=(run-p)/(q-p)+错[y]; t=np.round(np.clip(t,0,1)*3)/3; o=L*(1-t[:,None])+R*t[:,None]
            if len(run)>6: o[:,0]+=np.where((run//7+泥[y])%5==0,抖,0)-np.where((run//9+泥[y])%4==0,抖,0)
            a[y,run,:3]=出(o); a[y,run,3]=255
def 盒(w,x0,y0,x1,y1): Y,X=np.mgrid[:w.shape[0],:w.shape[1]]; return w&(X>=x0)&(X<x1)&(Y>=y0)&(Y<y1)
def 涂(a,m,c): a[m]=hx(c)
def 深浅(a,m,d): a[m,:3]=出(进(a[m][:,:3])+np.array([d,0,0]))
def 杆(a,w,列,底,顶,掺=None):                                       # 露着的那截木杆往上接：列=[每行左边那格]，颜色照底下那截
    for y in range(底-1,顶-1,-1):
        for x in 列(y) if callable(列) else 列:
            if w[y,x]: a[y,x]=a[y+1,x] if a[y+1,x,3] else a[底,x]
def 布庄():
    a,w,o=开('bu_前墙'); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; 横接(a,盒(w,0,0,200,110),3)                        # 阳台的底、托木下的影、墙
    右=np.where(Y<112,90,90); 横=盒(w,0,110,200,114); 楣=横&(X<90)
    for y in range(110,114):                                                                                       # 窗楣伸过窗洞右边五格收头
        涂(a,楣&(Y==y),('785343','6f4b3d','6f4b3d','654438')[y-110])
    涂(a,楣&(X==89)&(Y<113),'654438')
    边=85-np.select([Y<116,Y<118],[3,1],0); 窗=盒(w,0,114,86,140)&(X<边+0); 墙=w&(Y>=110)&~楣&~窗; b=a.copy(); 
    for y in range(110,133):                                                                                       # 窗右边的墙：从门框那头往左接
        x=np.nonzero(墙[y])[0]
        if len(x): q=x[-1]+1; c=进(a[y,q,:3]) if q<a.shape[1] else 0; g=进(hx('8b5d48')[:3]); t=np.round(np.clip((q-x)/9+(.25 if (y//2)%3==0 else 0),0,1)*3)/3; a[y,x,:3]=出(np.round((c*(1-t[:,None])+g*t[:,None])/np.array([.012,.004,.004]))*np.array([.012,.004,.004])); a[y,x,3]=255
    深浅(a,墙&(Y<116)&(X<94),-.035); 深浅(a,墙&(Y>=116)&(Y<118)&(X<92),-.02); 深浅(a,墙&(X<87)&(Y>=116),.02); 深浅(a,墙&(Y>=121)&(Y<123)&(X>89)&(X<96),.012); 深浅(a,墙&(Y>=126)&(Y<128)&(X<93),-.012)
    涂(a,窗,'4f342b'); 涂(a,窗&(X>=81-(Y<120)*1),'472e26')
    涂(a,窗&(Y==131)&(X>=71)&(X<77),'875848'); 涂(a,窗&(Y==132)&(X>=69)&(X<79),'7b4f40'); 涂(a,窗&(Y==132)&((X<71)|(X>=77)),'875848')                                                                # 最右一卷布的顶
    m=盒(w,0,133,200,140); 源=a.copy()
    for y,x in zip(*np.nonzero(m)): 涂(a,(Y==y)&(X==x),'6e4739' if 68<=x<80 else '4f342b' if x<85 else '845944')
    存('bu_前墙',a,w,o)
def 菜铺():
    a,w,o=开('cai_前墙'); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; 左=43.9+(Y-39)*.37; 右=49.3+(Y-39)*.41                            # 窗里那道斜下来的光，别断在菜后头
    涂(a,w,'230c0b'); 光=w&(X>=左)&(X<右); a[光]=o[56,int(np.ceil(左[56,0]))+3]; a[w&(Y==43)]=o[43,44]; 存('cai_前墙',a,w,o)
def 粮行水铺():
    a,w,o=开('liang_前墙'); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; 灯=w&(Y>=177); 横接(a,w&~灯,7,0); 移=lambda x,y:np.pad(灯,((y,0),(x,0)))[:灯.shape[0],:灯.shape[1]]
    影=移(3,3)&(X>172)|移(5,6); 暗=o[190,180]; 亮墙=o[181,161]; 墙色=o[195,166]                                              # 灯笼落在墙上的影，被它挡住的半边补全
    a[灯]=墙色; a[灯&(Y>=179)&(Y<185)&(X<176-((Y//2)*5%4))]=亮墙; a[灯&影]=暗; 存('liang_前墙',a,w,o)
def 通铺():
    a,w,o=开('pu_前墙'); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; 墙=w; 行=(Y+(X//23)*2)//3; 错=X+(行*7%5)
    涂(a,墙,'a47050'); 涂(a,墙&(错%31<9)&(行%3==1),'946145'); 涂(a,墙&(错%37<8)&(行%4==2)&(X<140),'b2815d'); 涂(a,墙&(错>=158)&(X>150),'946145'); 涂(a,墙&(错>=162)&(X>150),'85513b')      # 布边留下几格布色，不能从那儿取色，直接用墙自己的几档
    绳=[(x,90) for x in range(122,146)]+[(x,87) for x in range(156,160)]                      # 晾绳：两块布中间露着一格原来的绳，在第 90 行，顺着它接
    for x,y in 绳:
        if w[y,x]: 涂(a,(X==x)&(Y==y),'45231d')
    存('pu_前墙',a,w,o)
def 通铺的席():                                                            # 白布后头的席子接成一条：左边破口，往右慢慢低一格，和右半截接上
    a,w,o=开('pu_屋身'); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; r=np.random.default_rng(4); 列=np.arange(a.shape[1])
    顶=np.where(列<132,24,np.where(列<141,25,26)); 底=np.interp(列,[125,127,129,134,149],[27,29,31,31,32]).round().astype(int); m=w&(X>=125)&(Y>=顶)&(Y<=底)
    涂(a,m,'a8835f'); 段=np.repeat(r.random(90)<.42,3)[:a.shape[1]]; 深=np.zeros_like(m)
    for x in 列[:len(段)][段]: y0=顶[x]+r.integers(0,4); 深[y0:底[x]+1,x]=True
    涂(a,m&深,'9a7453'); 涂(a,m&(Y==底),'8a6548'); 涂(a,m&(Y==底)&(X%11<3),'7a563e'); return a
def 立杆(n,杆们,顶色=None,先=None):
    """杆们：[(列, 从哪行往上, 到哪行)]。白的地方才画，颜色跟露着的那截一样，最上头一格亮一点"""
    a,w,o=开(n); a=a if 先 is None else 先
    for 列,底,顶 in 杆们:
        for x in 列:
            ys=[y for y in range(底,顶-1,-1) if w[y,x]]; c=next(o[y,x] for y in range(底,底+12) if o[y,x,3]>0 and not w[y,x]) if o[底:底+12,x,3].any() else hx('45231d')
            for y in ys: a[y,x]=c
            if ys and 顶色 and not (ys[-1]>0 and o[ys[-1]-1,x,3]): a[ys[-1],x]=hx(顶色)
    存(n,a,w,o)
def 瓦匠():
    a,w,o=开('yan_前墙'); a_=a
    for y,x in zip(*np.nonzero(w)):                                                                                # 只补绳子穿过拱影的那一列，窗洞空着
        if o[y,x-1,3] and o[y,x+1,3] : a[y,x]=o[y,x-1]
    存('yan_前墙',a,w,o)
if __name__=='__main__':
    布庄(); 菜铺(); 粮行水铺(); 瓦匠(); 通铺()
    立杆('shu_屋身',[((96,97),125,102)],'8a6548'); 立杆('mian_屋身',[((73,74),52,30),((111,112),52,30),((143,144),51,30)],'5d3529'); 立杆('pi_屋身',[((53,54),34,20),((81,82),33,20),((103,104),32,20)],'5d3529')
    立杆('pu_屋身',[((91,),42,30),((113,),39,30),((128,129),34,32)],None,通铺的席())
