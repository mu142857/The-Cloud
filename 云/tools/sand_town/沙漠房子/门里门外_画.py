"""外墙的开口里看进去的那一块，换成屋里同一格真有的东西（屋里.png + 屋里的小件）。只换看进去的格子，窗框、花盆、窗帘、糖条、茶壶这些长在外墙上的一格不动。
python3 -B -W ignore 门里门外_画.py          出到 art/sand_town/沙漠房子/待审/门里门外/areas/<块>/houses/<屋>/贴片_前墙.png。不开 Godot"""
import sys,os; from pathlib import Path; H=Path(__file__).resolve().parent; 游=H.parents[3]/'cloud_steam'; 审=H.parents[2]/'art/sand_town/沙漠房子/待审/门里门外/areas'
os.chdir(游); sys.path.insert(0,str(H.parent/'街影')); import numpy as np; from PIL import Image; import 屋里三段 as R
hx=lambda s:np.array([[int(c[i:i+2],16) for i in (0,2,4)] for c in s.split()],float)
def 图(k,f): b,h=k.split('/'); return np.array(Image.open(f'art/newlook/areas/{b}/houses/{h}/{f}.png').convert('RGBA'))
def 里(k,小=True):
    """屋里那张：没有光柱的底，加上屋里摆着的小件"""
    b,h=k.split('/'); p=Path(f'art/newlook/shafts/{b}_{h}.png'); a=Image.open(p).convert('RGB').convert('RGBA') if p.exists() else Image.fromarray(图(k,'室内'))
    for n,at in R.小件(k) if 小 else []: L=Image.new('RGBA',a.size); L.paste(Image.open(f'art/newlook/areas/{b}/props/{n}.png').convert('RGBA'),at); a.alpha_composite(L)
    return np.array(a)[...,:3].astype(float)
def 是(a,色): return (np.abs(a[...,None,:3].astype(float)-hx(色)[None,None])<1.5).all(-1).any(-1)
def 框(a,x0,y0,x1,y1): m=np.zeros(a.shape[:2],bool); m[y0:y1,x0:x1]=1; return m
出={}
def 换(k,m,色): p=出.setdefault(k,np.zeros_like(图(k,'前墙'))); p[m,:3]=np.round(np.clip(色[m] if 色.ndim==3 else 色,0,255)); p[m,3]=255
# 茶馆：三口大拱。左边那口从街上就看得见说书的布垂在里头，当中的天和屋里同一片，右边那口后头是放了半截的席子。栏杆、茶壶、吊灯、扎起来的帘子不动
k='sand_ji_x4/cha'; a=图(k,'前墙'); b=里(k,False)      # 桌子长凳不画：太低，和栏杆叠在一起就糊了
m=框(a,56,22,72,32)&(b[...,0]-b[...,2]>90); b[m]=b[34,50]; m=框(a,142,60,154,69)&(b.mean(-1)<110); b[m]=b[66,138]      # 布上那个日头只露得出一条边，不要；后窗台的杯子和前窗台的一样，叠成双的，也不要
天=是(a,'d59a88 dfa892 f7dea6 f3d394 e7b39b f8e6b9'); 帘=框(a,183,30,205,64)&~是(a,'dfa892'); 帘[:,:187]&=True
换(k,天&(框(a,39,27,82,69)|框(a,107,22,158,69)),b); m=天&框(a,183,28,224,69)&~帘; 换(k,m,b)
# 药铺：当中那扇窗后头是药柜，一格格抽屉
k='sand_ji_x3/yao'; a=图(k,'前墙'); b=里(k); 换(k,是(a,'301513 2c1411 1d0504 220807 351916')&框(a,116,50,133,69),b*.86)
# 车马店：楼上左边那扇，后头正对着一扇关着、漏一道光的窗。原来画的架子和罐子屋里没有
k='sand_zhenxi/che'; a=图(k,'前墙'); b=里(k); q=b*.8; q[b[...,0]>180]=b[b[...,0]>180]*.94
换(k,框(a,137,126,152,146)&~是(a,'381311 461d19 85513b 955f4f 542921 643529 65342c c6877a d29585 b87970'),q)
# 客栈：左边和右边两扇拱窗，后头的窗上着板
k='sand_ji_s3/zhan'; a=图(k,'前墙'); b=里(k); 窗边='6f4338 a3694e 65392f 4d2821 784639 7e4b3e 76463a 925e4d 5a3229 5f3d33 60342a 915944 48241d 6e4434 7b4c3e 4e281d'
换(k,(框(a,18,96,27,115)|框(a,142,101,149,113))&~是(a,窗边),b*.78)
# 老瘪的棚：船舷窗的玻璃和屋里那块是同一块
k='sand_ji_x3/bie'; a=图(k,'前墙'); b=里(k); m=是(a,'f8e7bb f7dfa6 f3d393 dda590 eec87f fbf0ce c7897b ba7c72 e6b29a e7ba6e d39786')&框(a,46,52,69,75); 换(k,m,b)
# 糖铺：熬糖口里原来是一大块金色圆饼，屋里是灶台上一口长锅。换成那口锅、后头的烟道，锅面映上去一圈暖光。糖条还挂在口子上
k='sand_ji_s2/tang'; a=图(k,'前墙'); b=里(k); 口=框(a,71,66,118,102)&~是(a,'9a6554 5e3128 a87460 8b5747 7d4a3c')
金=是(a,'e7bb6f eec880 e0ad5f f3d394 d6a052 f7dea6 cc9246 f8e7ba bf843d b07536'); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; 饼=np.zeros(a.shape[:2],bool)
环=np.hypot((X-95)/23.,(Y-103)/15.5); 饼=金&(Y>=88)&(环<=1.06); 条=金&~饼
for r in np.arange(0,1.1,.06):
    z=饼&(环>=r)&(环<r+.06)
    if z.sum()<6: continue
    c,n=np.unique(a[z][:,:3],axis=0,return_counts=True); 常=c[n>=n.max()*.3]; 条|=z&~(np.abs(a[...,None,:3].astype(int)-常[None,None].astype(int)).max(-1)<2).any(-1)
条&=Y<96
def 连(m):
    # 只留成条的，散着的几格不要
    出_=np.zeros_like(m); 剩=set(zip(*np.nonzero(m)))
    while 剩:
        堆=[剩.pop()]; 块=[]
        while 堆:
            y,x=堆.pop(); 块.append((y,x))
            for d in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                q=(y+d[0],x+d[1])
                if q in 剩: 剩.remove(q); 堆.append(q)
        if len(块)>=30: 出_[tuple(np.array(块).T)]=1
    return 出_
条=连(条); 条&=~(框(a,94,90,97,92)|框(a,102,91,104,93)); 条|=是(a,'3a1e1a')&(Y<78)
if '--看' in sys.argv: Image.fromarray((条*255).astype(np.uint8)).crop((60,55,130,112)).resize((560,456),0).save(sys.argv[-1])
光=np.hypot((X-89)/34.,(Y-97)/24.); g=np.where(光<.42,1.34,np.where(光<.7,1.18,np.where(光<1,1.05,.9)))[...,None]; g=g*np.where(Y<73,.62,np.where(Y<77,.8,1))[...,None]; c=b*np.where(b[...,:1]>170,1,g*np.array([1.06,1,.9])); 换(k,口&~条,c)
for k,p in 出.items():
    b_,h=k.split('/'); a=图(k,'前墙'); p[a[...,3]<255]=0; p[(p==a).all(-1)]=0; d=审/b_/'houses'/h; d.mkdir(parents=True,exist_ok=True); Image.fromarray(p).save(d/'贴片_前墙.png'); print(k,int((p[...,3]>0).sum()),'格',Image.fromarray(p).getbbox())
