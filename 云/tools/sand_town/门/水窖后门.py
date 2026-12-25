"""水窖和暗渠之间那扇后门，嵌在两头各自的拱里。里 = 水窖这面（有闩），外 = 暗渠那面（从门缝漏光）。
出 云/art/sand_town/门/水窖后门/后门.png（一行里、一行外，每格 56×56，正中 28 列、脚底第 50 行）+ 后门.json。python3 -B 水窖后门.py"""
import sys,json; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent)); from 门画 import *
R=Path(__file__).resolve().parents[4]; O=R/'云/art/sand_town/门/水窖后门'; S=56; 中=28; 脚=50
深=hexs('130807','1f0f0c','2b1210','3a1c16'); 铁=hexs('24120f','43291f','6a4836','94694c'); 杠=hexs('2f1712','573424','7d5138','9c6c4a','c08d62'); 光=hexs('7a4526','b8783f','e2b070'); 湿=hexs('1a2220','2c3a34','43513f')
def 拱罩(w,h):
    m=np.zeros((h,w),bool); cx=(w-1)/2; r=w/2
    for y in range(h):
        for x in range(w): m[y,x]=(abs(x-cx)<r) if y>=r else ((x-cx)**2+(y-r)**2)**.5<r+.2
    return m
def 门扇(w,h,板,seed,外面):
    d=木板门(w,h,板,seed,磨=((.72,.55) if not 外面 else (.25,.5)),横=(.3,.74)); m=拱罩(w,h)
    f=d[...,:3].astype(float); f*=np.array([.78,.70,.66]) if 外面 else np.array([.9,.84,.80])
    for x in range(w):                                    # 泡过水：底下几行发黑，水线高高低低，上沿一条碱印子
        n=8+round(2*np.sin(x*.9)+np.sin(x*2.3))
        for y in range(h-n,h): f[y,x]=f[y,x]*.62+np.array(湿[1])*.2
        f[h-n,x]=f[h-n,x]*.6+np.array([150,118,92])*.4*(.8 if 外面 else 1)
    d[...,:3]=f.clip(0,255).round(); d[~m]=0
    for y in range(h):                                    # 拱边一圈是切斜的板头：上沿亮一线
        for x in range(w):
            if m[y,x] and (y==0 or not m[y-1,x]): d[y,x]=(*(木[5] if not 外面 else 木[3]),255)
    return d
def 贴(a,b,x,y): m=b[...,3]>0; a[y:y+b.shape[0],x:x+b.shape[1]][m]=b[m]
def 横杠(a,x0,y0,x1,y1,厚=4):
    """闩：一根方木。两头点连线，头上露年轮"""
    n=max(abs(x1-x0),abs(y1-y0))
    竖=abs(y1-y0)>abs(x1-x0)
    for i in range(n+1):
        x=round(x0+(x1-x0)*i/n); y=round(y0+(y1-y0)*i/n)
        for d in range(厚):
            c=杠[[4,3,2,0][d]] if not 竖 else 杠[[3,2,2,0][d]]
            if i in(0,n): c=杠[1 if d in(0,厚-1) else 4]
            elif (i*5+d)%13==0: c=杠[1]
            put(a,x+(d if 竖 else 0),y+(0 if 竖 else d),c)
def 洞底(a,w,h,m,亮):
    """门后头：一圈比一圈暗，地上一线水光"""
    x0=中-w//2
    for y in range(h):
        for x in range(w):
            if not m[y,x]: continue
            d=min(x,w-1-x,y); c=深[3 if d<1 else 2 if d<3 else 1 if d<6 else 0]
            if 亮 and d>=2: q=1-abs(x-w*.45)/(w*.55)+(y/h-.55)*.7; c=窖[3 if q>.86 else 2 if q>.55 else 1 if q>.25 else 0]        # 看进去是水窖：井口下来的光打在水边，越靠下越亮
            a[脚-h+y,x0+x]=(*c,255)
    if 亮:
        for x in range(4,w-3):                            # 水边那道石沿，和后头一根柱子
            put(a,x0+x,脚-7,窖[4 if x%6 else 2])
        box(a,x0+w//2+3,脚-h+12,x0+w//2+6,脚-7,窖[1]); box(a,x0+w//2+3,脚-h+12,x0+w//2+4,脚-7,窖[3])
    for x,L,c in ((5,4,1),(11,6,2),(8,3,0)):
        for i in range(L):
            if x+i<w-2: put(a,x0+x+i,脚-1,湿[c] if not 亮 else 光[min(c,1)])
def 里(杠步,k):
    w,h=26,40; a=np.zeros((S,S,4),np.uint8); m=拱罩(w,h); x0=中-w//2; 洞底(a,w,h,m,False)
    d=门扇(w,h,(6,5,6,4,5),31,False)
    for y in (10,27):                                     # 两条长铁铰，尖头
        for x in range(0,13): put(d,x,y,铁[2]); put(d,x,y+1,铁[0]); 
        put(d,13,y,铁[1]); [put(d,x,y,铁[3]) for x in(2,7,11)]
    if 杠步>=4:                                           # 闩拿走以后，板上留一条没晒黑的浅印
        for x in range(2,w-2):
            if d[19,x,3] and x%7: d[19:21,x,:3]=np.minimum(d[19:21,x,:3]*1.12+6,255)
    贴(a,转开(d,k) if k else d,x0,脚-h)
    for x in (x0+4,x0+w-7):                               # 两个托闩的铁钩。门开了跟着门走
        if k==0:
            box(a,x,脚-18,x+3,脚-15,铁[1]); box(a,x,脚-18,x+3,脚-17,铁[3]); box(a,x,脚-24,x+1,脚-16,铁[2]); put(a,x+2,脚-15,铁[0])
    y=脚-21; L=x0-4; Rr=x0+w+3
    if 杠步==0: 横杠(a,L,y,Rr,y)
    elif 杠步==1: 横杠(a,L+1,y-4,Rr+1,y-3)
    elif 杠步==2: 横杠(a,L+9,y-8,Rr+4,y+8)
    elif 杠步==3: 横杠(a,x0+w-3,y-11,Rr+7-1,y+17)
    else: 横杠(a,x0+w+3,脚-33,x0+w+6,脚-1)              # 靠在右边墙上
    if 杠步==0:
        for x in (x0+4,x0+w-7): box(a,x,脚-22,x+1,脚-16,铁[3]); put(a,x+1,脚-17,铁[1])      # 钩子尖包在闩外头
        for sx in (L-1,Rr-1): box(a,sx,脚-23,sx+3,脚-22,石影[1]); box(a,sx,脚-17,sx+3,脚-16,石影[0])                       # 闩头插进石头里的槽
    return a
窖=hexs('2a120d','47221a','6d3a26','94582f','c08a4e'); 石影=hexs('2b1512','8a5f4b')
def 外(k):
    w,h=21,42; a=np.zeros((S,S,4),np.uint8); m=拱罩(w,h); x0=中-w//2; 洞底(a,w,h,m,k>0)
    d=门扇(w,h,(4,5,4,5,3),52,True)
    if k==0:
        for y in range(6,h-1):                            # 门缝漏光：一条不整齐的亮线，中间有一段被什么挡着
            if y not in range(20,26) and (y*7)%11: put(d,13,y,光[2 if 10<y<18 or y>30 else 1])
        for x in range(2,w-2):
            if x%5: put(d,x,h-1,光[1 if x%3 else 2])
        贴(a,d,x0,脚-h)
    else: 贴(a,转开(d,k,False),x0,脚-h)
    if 1:
        n=14 if k==0 else 14+round(k*12)                  # 门开得越大，地上那片光越宽
        for i,x in enumerate(range(中-n//2,中-n//2+n)): put(a,x,脚,光[(1 if k>.5 else 0) if i%4 else 1+(k>.5)])                # 门槛外头地上一线
    return a
if __name__=='__main__':
    O.mkdir(parents=True,exist_ok=True); K=(.3,.6,.85,1.); 行1=[里(i,0) for i in range(5)]+[里(4,k) for k in K]; 行2=[外(0)]+[外(k) for k in K]
    W=np.zeros((2*S,9*S,4),np.uint8)
    for j,r in enumerate((行1,行2)):
        for i,f in enumerate(r): W[j*S:j*S+S,i*S:i*S+S]=f
    Image.fromarray(W).save(O/'后门.png')
    (O/'后门.json').write_text(json.dumps(dict(_comment='云/tools/sand_town/门/水窖后门.py 出的。cell 每格多大，anchor 门槛正中在格里哪儿；in 里头那面、out 外头那面：y 第几行，bar 抽闩几格，push 推开几格（帧号）；shift 门槛比路口的点偏多少',cell=[S,S],anchor=[中,脚],**{'in':dict(y=0,shut=0,bar=[1,2,3,4],push=[5,6,7,8],shift=[2,0]),'out':dict(y=S,shut=0,push=[1,2,3,4],shift=[-20,0])}),ensure_ascii=False,indent=1)+'\n')
    A=R/'cloud_steam/art/newlook/areas'; V=Image.new('RGB',(9*204,2*230+4),(20,14,12))
    for j,(b,x,y,bg) in enumerate((('sand_ji_x2',744,774,(90,50,36)),('sand_qu_x1',990,430,(36,20,18)))):
        for i,f in enumerate((行1,行2)[j]):
            m=Image.open(A/b/'main.png').convert('RGBA').crop((x-34,y-56,x+34,y+20)); g=Image.new('RGBA',m.size,(*bg,255)); g.alpha_composite(m); g.alpha_composite(Image.fromarray(f),(34-中,56-脚)); V.paste(g.convert('RGB').resize((204,228),0),(i*204,j*232))
    big=Image.new('RGB',(5*376,440),(20,14,12))
    for i,(j,q) in enumerate(((0,0),(0,3),(0,7),(1,0),(1,3))):
        b,x,y,bg=(('sand_ji_x2',744,774,(90,50,36)),('sand_qu_x1',990,430,(36,20,18)))[j]; m=Image.open(A/b/'main.png').convert('RGBA').crop((x-23,y-50,x+23,y+5)); g=Image.new('RGBA',m.size,(*bg,255)); g.alpha_composite(m); g.alpha_composite(Image.fromarray((行1,行2)[j][q]).crop((中-23,脚-50,中+23,脚+5))); big.paste(g.convert('RGB').resize((368,440),0),(i*376,0))
    V2=Image.new('RGB',(1880,908),(20,14,12)); V2.paste(V); V2.paste(big,(0,466)); V=V2
    V.save(O/'两面.png')
