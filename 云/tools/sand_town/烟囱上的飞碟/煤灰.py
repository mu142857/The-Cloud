"""坐在烟囱上的那只飞碟身上蹭的煤灰：124×86 一格，竖着 7 格，和 drone/机身.png 的 7 行（歪 -6～6 度）一格对齐，画在机身后面、眼皮前面。→ 云/art/sand_town/烟囱上的飞碟/煤灰.png（124×602）
圈底下最黑，往两边翅膀上淡下去，圆顶落一层薄的。花纹长在机身上，歪了跟着转。眼睛、眼皮、边上那圈太阳光不盖。python3 -B 煤灰.py（几秒）"""
import numpy as np; from PIL import Image; from pathlib import Path
R=Path(__file__).resolve().parents[4]; O=R/'云/art/sand_town/烟囱上的飞碟'; D=R/'cloud_steam/art/newlook/drone'; W,H=124,86; 歪=(-6,-4,-2,0,2,4,6); 绕=(62,40)
身=np.array(Image.open(D/'机身.png').convert('RGBA')).astype(float); 皮=np.array(Image.open(D/'眼皮.png').convert('RGBA'))
def 哈(i,j,k): v=np.sin(i*127.1+j*311.7+k*74.7)*43758.5453; return v-np.floor(v)
def 噪(x,y,k):
    i,j=np.floor(x),np.floor(y); f,g=x-i,y-j; f,g=f*f*(3-2*f),g*g*(3-2*g); return (哈(i,j,k)*(1-f)+哈(i+1,j,k)*f)*(1-g)+(哈(i,j+1,k)*(1-f)+哈(i+1,j+1,k)*f)*g-.5
def 格(行):
    a=np.stack([身[行*H:行*H+H,c*W:c*W+W] for c in range(4)]); 实=(a[...,3]>200).all(0); 稳=np.abs(a-a[:1]).max((0,-1))<40; 亮=a[0,...,:3].mean(-1)
    p=np.pad(实,1); 沿=实&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:])                 # 最外一圈
    光边=沿&(亮>95); 眼=(皮[行*H:行*H+H].reshape(H,5,W,4)[...,3]>0).any(1); Y,X=np.mgrid[0:H,0:W].astype(float)
    眼|=np.hypot(X-62,Y-56)<11.5; t=np.deg2rad(歪[行]); dx,dy=X-绕[0],Y-绕[1]; x,y=np.cos(t)*dx+np.sin(t)*dy,-np.sin(t)*dx+np.cos(t)*dy      # 机身自己的坐标，歪了花纹不散
    d=np.hypot(x,y-16); 圈=np.clip((y-14)/14,0,1)*np.clip(1-np.abs(d-15)/7,0,1)*1.5+(d<21)*(y>6)*.35                                     # 圈：底下一圈
    翅=(d>=17)*(y>-4)*np.clip(1-(np.abs(x)-10)/36,0,1)*np.clip(.35+(y+4)/16,0,1)*1.2                                                    # 翅膀底：往外淡
    顶=(y<=-4)*np.clip(1-np.abs(x-3)/27,0,1)*.62                                                                                       # 圆顶：薄薄一层
    流=.45*(噪(x/2.2,y/9,3)>.18)*(y>-4)*(d>=17)                                                                                         # 往下淌的几道
    k=圈+翅+顶+流*np.clip(1-np.abs(x)/44,0,1)+噪(x/5,y/3.5,1)*.62+噪(x/2.1,y/1.8,2)*.30; k[(np.abs(x)>47)|~实|眼|光边|~稳]=0
    o=np.zeros((H,W,4),np.uint8)
    for 门,c,浓 in ((.30,(58,38,32),.42),(.58,(42,26,23),.62),(.88,(28,16,15),.80),(1.18,(19,10,10),.90)): o[k>门]=(*c,int(浓*255))
    浮=(y<=-4)&(k>.34)&(np.roll(k,1,0)<=.34)&实&~眼&~光边&稳; o[浮]=(104,78,64,170)                                                    # 圆顶上落住的灰，见光的那一线
    m=o[...,3]>0; p=np.pad(m,1).astype(int); o[m&(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]==0)]=0; assert not (o[...,3][眼]>0).any(); return o
if __name__=='__main__':
    s=np.concatenate([格(i) for i in range(7)]); Image.fromarray(s).save(O/'煤灰.png',optimize=True); V=Image.new('RGB',(4*372,2*258),(233,190,150)); 皮图=Image.open(D/'眼皮.png').convert('RGBA'); 眼图=Image.open(D/'眼.png').convert('RGBA')
    for i,(行,脏,lid) in enumerate(((3,0,4),(3,1,4),(3,1,1),(0,1,1),(6,1,4),(5,1,2),(1,1,4),(2,1,0))):
        b=Image.new('RGBA',(W,H),(233,190,150,255))
        for 图,x in ((眼图,2*W),(Image.open(D/'机身.png').convert('RGBA'),0),(Image.fromarray(s) if 脏 else None,0),(皮图,lid*W)):
            if 图 is not None: b.alpha_composite(图.crop((x,0 if 图 is 眼图 else 行*H,x+W,H if 图 is 眼图 else 行*H+H)))
        V.paste(b.convert('RGB').resize((372,258),0),(i%4*372,i//4*258))
    V.save(O/'看图_煤灰.png')
