"""三处原来没画入口的路口：车马店口（店底下穿出去的过道）、上西口（那一头的土门楼）、暗渠里的窖水路口（崖上一个砖洞）。
出到 云/art/sand_town/门/路口/：名字.png 一小块，位置在 位置.json（贴在哪张图的哪儿）。python3 -B 路口画.py"""
import sys,json; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent)); from 门画 import *
R=Path(__file__).resolve().parents[4]; O=R/'云/art/sand_town/门/路口'
泥砖=hexs('3a1a16','56281f','74402f','8f563e','ab7050','c89069','e2b487')
暗砖=hexs('160908','23100d','361914','49251d','5e342a','744638')
def 边距(w,h,x,y,g):
    cx=(w-1)/2; r=w/2-g; top=g+r
    return r-abs(x-cx) if y>=top else r-np.hypot(x-cx,y-top)
def 拱门(w,h,砖,圈,seed,远=None,深=(20,9,8)):
    """一圈竖着码的砖，里头暗一圈比一圈深；远 = 过道那头看见的一小片天和地（没有就是黑的）"""
    a=np.zeros((h,w,4),np.uint8); r=rnd(seed); 高低=r.integers(-1,2,80); cx=(w-1)/2; R0=w/2
    for y in range(h):
        for x in range(w):
            d=边距(w,h,x,y,0)
            if d<0: continue
            右=x>cx
            if y>=R0: k=(y-R0)+(2 if 右 else 0); i=int(k//4)+(40 if 右 else 20); f=k%4
            else: k=(np.degrees(np.arctan2(y-R0,x-cx))+180)/20; i=int(k); f=(k-i)*R0*.35
            if d<圈: t=3+高低[i%80]*.7+(.7 if y<R0 and x<cx else 0)-(1.7 if f<1 else 0)-(1 if d>圈-1 else 0); c=砖[int(np.clip(round(t),0,len(砖)-1))]
            elif d<圈+1.5: c=砖[0]
            elif d<圈+4: t=1.1+高低[(i*3)%80]*.6; c=砖[int(np.clip(round(t),0,2))]
            else: c=深
            a[y,x]=(*c,255)
    if 远:
        天,远山,地,亮地=远; g=圈+4.6; W2=w/2-g
        for y in range(h):
            for x in range(w):
                yy=y-3; d=边距(w,h,x,yy,g)
                if d>=1.2 and yy<h-9: a[y,x]=(*(天 if yy<h*.60 else 远山 if yy<h*.68 else 地),255)
        for y in range(h-7,h):                              # 那头的光顺着过道的地爬过来，越近越窄越淡
            for x in range(w):
                if abs(x-cx+ (y-h+7)*.5)<W2-1-(y-h+7)*.35 and a[y,x,3]: a[y,x]=(*(亮地 if y<h-4 else 地),255) if y<h-2 else (*砖[2],255)
    return a
def 铃(a,x0,x1,y,n,seed):
    """一串驼铃，两头钉在墙上，中间垂下来。两处路口挂的是一样的：看见铃就知道是同一条路"""
    r=rnd(seed); 绳=hexs('4a2a20')[0]
    for x in range(x0,x1+1):
        t=(x-x0)/(x1-x0); yy=round(y+4*4*t*(1-t)*.9); put(a,x,yy,绳)
    for i in range(n):
        x=round(x0+(x1-x0)*(i+1)/(n+1)); t=(x-x0)/(x1-x0); yy=round(y+4*4*t*(1-t)*.9)+1; b=3+(i%2)
        put(a,x,yy,绳); box(a,x-1,yy+1,x+2,yy+b,铜[1]); put(a,x-1,yy+1,铜[2]); put(a,x,yy+1,铜[2]); box(a,x-1,yy+b,x+2,yy+b+1,铜[0]); put(a,x,yy+b+1,木[0])
    for x in (x0,x1): put(a,x,y-1,木[5]); put(a,x,y,木[0])
def 过道光(g,w,h):
    """车马店口：过道拐了个弯，看不见那头的天。里头一档一档暗下去，太阳从右后头斜着进来，在门槛上落一小块，左边墙脚沾一点"""
    暗=hexs('140908','1d0d0a','2a120e','381812','4a2219')
    for y in range(h):
        for x in range(w):
            d=边距(w,h,x,y,0)
            if d<4.1: continue
            t=3.4-(d-4.1)*.55-(1.5 if y<12 else .8 if y<18 else 0)-(.9 if x>11 else 0)+(.9 if y>26 and x<8 else 0)+(.5 if (y//5+x//4)%3==0 else 0)
            g[y,x]=(*暗[int(np.clip(round(t),0,4))],255)
    光=hexs('5e2f20','94583a','c98f62','ecc290')
    for y,a,b in ((h-8,12,14),(h-7,11,14),(h-6,10,14),(h-5,9,13),(h-4,8,13),(h-3,7,12),(h-2,6,12),(h-1,5,11)):      # 越近越宽，往左下斜；边上一格半明半暗
        for x in range(a,b+1):
            if 边距(w,h,x,y,0)<3.2: continue
            k=0 if x in (a,b) else 1 if y<h-6 else 3 if y>h-4 and a+1<x<b-1 else 2; g[y,x]=(*光[k],255)
    for y,k in ((h-9,0),(h-8,0),(h-7,1),(h-6,1),(h-5,1)): g[y,4]=(*光[k],255)                     # 左墙脚沾的光
    return g
def 车马店口():
    """贴在车马店前墙最右边那截墙上。墙上 X238–262，地面 236"""
    w,h=19,40; a=np.zeros((60,30,4),np.uint8); g=过道光(拱门(w,h,泥砖[1:],2.6,5),w,h); ox,oy=5,20; m=g[...,3]>0; a[oy:oy+h,ox:ox+w][m]=g[m]
    box(a,ox-1,59,ox+w+1,60,泥砖[4]); box(a,ox+3,59,ox+12,60,泥砖[6]); 铃(a,4,24,12,4,3); return a,[235,177]
def 窖水路口():
    """暗渠里：崖上一个砖洞，洞口湿的"""
    w,h=29,46; g=拱门(w,h,暗砖,3.4,8,深=(13,6,5)); 水=hexs('1a2220','2c3a34','4d5c4c')
    for x in range(4,w-4): g[h-1,x]=(*水[0],255)
    for x,L,c in ((6,5,1),(13,7,2),(21,3,1)): box(g,x,h-1,x+L,h,水[c])
    box(g,10,h-2,15,h-1,水[1])
    for x,L in ((8,9),(11,5),(20,11)):
        y0=next(y for y in range(h) if 边距(w,h,x,y,0)>=0)
        for i in range(L): put(g,x+(1 if i>5 else 0),y0+i,暗砖[4 if i<L//2 else 3])
    return g,[976,384]
def 上西口():
    """那一头：土坯门楼，塌了半边肩膀，门洞穿到镇里去。逆着光，所以墙是暗的，只有上沿和左肩沾着亮"""
    W,H=58,70; a=np.zeros((H,W,4),np.uint8); r=rnd(12); cx=27
    顶=np.array([26]*5+[14]*4+[9]*4+[8]*22+[10]*5+[15]*4+[24]*4+[33]*4+[41]*3+[52]*3); 顶=顶+np.repeat(r.integers(0,3,20),3)[:W]
    左=lambda y:max(0,round(2-y*.03)); 右=lambda y:W-1
    n1=r.integers(-1,2,(20,16))
    for x in range(W):
        for y in range(顶[x],H):
            if x<左(y): continue
            行=(y-8)//6; 错=(行%2)*4; 列=(x+错)//9; t=2.2+n1[行%20,列%16]*.55-(.5 if (y-8)%6==5 or (x+错)%9==8 else 0)*(1 if (行*7+列*5)%3 else 0)
            t+=-.7 if x>cx+13 else .5 if x<8 else 0; t-=.8 if y>H-7 else 0
            e=y-顶[x]
            if e==0: c=泥砖[6]
            elif e==1: c=泥砖[4 if (x*3)%7 else 5]
            else: c=泥砖[int(np.clip(round(t),0,4))]
            a[y,x]=(*c,255)
    for y in range(28,H): put(a,左(y),y,泥砖[5 if y%5 else 4])
    for i,(x,L) in enumerate(((9,5),(20,4),(32,5),(41,4))):   # 露头的木椽，一根根从墙里伸出来，底下一点影子
        box(a,x,14,x+3,17,木[2]); box(a,x,14,x+3,15,木[5]); box(a,x,17,x+3,17+L-1,泥砖[1])
    g=拱门(25,43,泥砖,3,21,深=(30,13,11)); m=g[...,3]>0; ox,oy=cx-12,H-43; a[oy:oy+43,ox:ox+25][m]=g[m]
    for y in range(H-5,H):                                    # 外头的光照进门洞一小截
        for x in range(ox+4,ox+21):
            if x-ox>4+(H-y)*1.2: a[y,x]=(*泥砖[3 if y>H-3 else 2],255)
    box(a,ox-1,H-1,ox+26,H,泥砖[4]); 铃(a,ox-2,ox+26,H-51,5,3)
    for x,y in ((50,H-3),(53,H-2),(47,H-2),(55,H-4)): box(a,x,y,x+3,H,泥砖[3]); box(a,x,y,x+3,y+1,泥砖[5])                       # 塌下来的土坯堆在脚下
    return a,[1,363]
贴={'车马店口':(车马店口,'sand_zhenxi/houses/che/前墙.png'),'窖水路口':(窖水路口,'sand_qu_x1/main.png'),'上西口':(上西口,'sand_qu_s1/main.png')}
if __name__=='__main__':
    O.mkdir(parents=True,exist_ok=True); J={}; W=Image.new('RGB',(3*484,484),(20,14,12))
    for i,(n,(f,p)) in enumerate(贴.items()):
        a,at=f(); Image.fromarray(a).save(O/f'{n}.png'); J[n]={'图':p,'at':at}
        m=Image.open(R/'cloud_steam/art/newlook/areas'/p).convert('RGBA'); b=Image.new('RGBA',m.size,(236,196,150,255) if n!='窖水路口' else (34,20,18,255)); b.alpha_composite(m); b.alpha_composite(Image.fromarray(a),tuple(at)); x=at[0]+a.shape[1]//2; y=at[1]+a.shape[0]
        W.paste(b.crop((x-60,y-90,x+60,y+30)).convert('RGB').resize((480,480),0),(i*484,0))
    (O/'位置.json').write_text(json.dumps(J,ensure_ascii=False,indent=1)+'\n'); W.save(O/'三处.png')
