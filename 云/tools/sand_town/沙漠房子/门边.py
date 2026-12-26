"""每扇木门自己的门边：推开以后看得见的那一条，从这扇门身上来。横档、铁箍、编条、布在哪一行，门边那一行就露出它的头；拉手、绳圈照样挂在外头。
一条门边 = (图 h×宽×4, 厚)：前 厚 列是门板的厚，后头几列是伸出来的东西。新门.py 的 转() 拿它当门扇的外沿。另有各家的合页：打铁的只有车马店、粮行、写信的"""
import sys; from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'门')]
from 门画 import *; import 众门
铁=hexs('241613','3a2622','533a33','71544a','92705f','b8937a'); 草=众门.草; 皮=众门.皮; 绳=hexs('4c2f22','7a5338','a67a52','c89d70'); 革=hexs('38221a','543627','6c4835','856049'); 铺=9
def 度(c,k): return tuple(int(np.clip(v*k,0,255)) for v in c)
def 木条(h,厚,色=木,底=4,seed=0,起=0,止=None,g=None):
    """一条木头的侧面：迎光的棱亮、里侧暗，木纹顺着长、慢慢歪，没有一格一格的刻痕"""
    g=np.zeros((h,铺,4),np.uint8) if g is None else g; r=rnd(seed); a,b,c=r.random(3)*6; 止=h if 止 is None else 止
    for y in range(起,止):
        for x in range(厚):
            v=底+(1.1 if x==0 else -1.2 if x==厚-1 else 0)+.75*np.sin(y*.09+x*1.9+a)+.45*np.sin(y*.23+x*.8+b)-(.9 if 0<x<厚-1 and np.sin(y*.055+x*2.6+c)>.93 else 0)
            put(g,x,y,色[int(np.clip(round(v),0,len(色)-1))])
    return g
def 横头(g,厚,y,n,出=1,色=木,底=5):
    """钉在门面上的横档，头伸到门边外头：锯开的一头，比长边亮"""
    for j in range(n):
        for x in range(厚-1,厚+出): put(g,x,y+j,色[int(np.clip(底+(1 if j==0 else 0)-(2 if j==n-1 else 0)-(1 if x==厚+出-1 and j else 0),0,len(色)-1))])
    [put(g,x,y+n,色[1]) for x in range(厚-1,厚)]
def 圈(g,x,y,L,出=2,尾=0,色=绳):
    """绳圈挂在门面上，侧着看是垂下来的一弯，两头都在门上；尾 = 绳头多垂几格"""
    put(g,x-1,y,木[0]); put(g,x-1,y+L,木[1])
    for j in range(L+1):
        t=j/L; o=round(出*np.sin(np.pi*t**.75)); put(g,x-1+o,y+j,色[3 if t<.45 else 2]); o>0 and put(g,x-2+o,y+j,色[1] if t>.3 else 色[2])
    for j in range(尾): put(g,x-1+(1 if j>尾//2 else 0),y+L+1+j,色[2 if j<尾-1 else 1])
# ---------------------------------------------------------------- 十二条
def 瓦匠家(h):
    """两块厚板对拼，手高的地方糊着一坨干泥，瓦当拉手翘在外头，底下是踢脚的旧瓦"""
    g=木条(h,4,seed=1); 泥色=hexs('8a6450','a87f68','c49e82','d6b496'); [put(g,2,y,木[2 if (y//9)%3 else 1]) for y in range(1,h-9)]
    横头(g,4,6,3); m=round(h*.43)
    for y in range(m-5,m+9): k=np.sin(np.pi*(y-m+5.5)/14); n=round(3.2*k); [put(g,x,y,泥色[3 if x==0 and y<m else 2 if x<n-1 else 1]) for x in range(n)]
    for j,o in enumerate((1,3,3,2)): [put(g,x,m-2+j,瓦[(3,2,1,0)[j]]) for x in range(3,4+o)]                              # 瓦当侧着看是厚厚一片，下沿往里收
    for y in range(h-10,h-1): [put(g,x,y,瓦[(3 if y==h-10 else 2 if x<4 else 1)]) for x in range(1,5)]
    [put(g,0,y,木[3]) for y in range(h-10,h-1)]; [put(g,4,y,瓦[0]) for y in range(h-4,h-1)]; return g,4
def 银行(h):
    """最厚的一扇，两层板夹在一起；铁箍包过来，锁舌伸着，小窗的窗沿探出来"""
    g=木条(h,5,底=3,seed=2); [put(g,2,y,木[1]) for y in range(h)]; [put(g,3,y,木[3]) for y in range(h) if np.sin(y*.21)>-.4]
    for y,n in ((3,4),(h-7,5)):
        for j in range(n): [put(g,x,y+j,铁[4 if j==0 else 1 if j==n-1 else 3 if x==0 else 2]) for x in range(6)]
        put(g,3,y+1,铁[5]); put(g,3,y+2,铁[1])
    for x in range(4,8): put(g,x,17,hexs('c9a274')[0]); put(g,x,18,木[4]); put(g,x,19,木[1]) if x<7 else None
    m=h-13; [put(g,x,m+j,铁[4 if j==0 else 2 if j<5 else 0]) for j in range(6) for x in range(1,5)]; [put(g,x,m+2+j,铁[5 if j==0 else 3]) for j in range(2) for x in range(4,8)]; [put(g,x,m+4,铁[0]) for x in range(5,8)]; return g,5
def 敲鼓的家(h):
    """箍鼓身剩下的弧板，侧着看就是鼓肚子那道弯；绳箍一道道绕过来，当中鼓皮鼓出一片"""
    g=np.zeros((h,铺,4),np.uint8); cy=round(h*.42)
    肚=[2.6+2.3*np.sin(np.pi*(y+1)/(h+1)) for y in range(h)]
    for y in range(h):
        n=round(肚[y])
        for x in range(n): v=4+(1 if x==0 else -1.6 if x==n-1 else 0)+.6*np.sin(y*.11+x*1.7); put(g,x,y,木[int(np.clip(round(v),0,6))])
    for y in range(cy-9,cy+10):
        q=np.sqrt(max(0,1-((y-cy)/9.6)**2)); n=round(肚[y]); o=round(2.3*q**2.2); [put(g,n-1+x,y,草[4] if abs(y-cy)>=8 else 皮[4 if y<cy-1 else 3 if y<cy+5 else 2]) for x in range(o+1)]; put(g,n-2,y,木[1])
    for y0 in (4,h-11):
        for j in range(4): n=round(肚[y0+j]); [put(g,x,y0+j,草[(4 if j==0 else 3 if j<3 else 1)-(1 if (x+j)%4==0 and j<3 else 0)]) for x in range(n+1)]
        put(g,round(肚[y0+4]),y0+4,草[2]); put(g,round(肚[y0+5]),y0+5,草[1])
    return g,4
def 车马店(h):
    """下半扇：啃秃的上沿、两道横档的头、垂着的弯钩。最粗的板子"""
    m=17; g=木条(h,5,seed=4,起=m); 白=hexs('bd9168','a2775a')
    for x,n in enumerate((3,2,1,0,1)): g[m:m+n,x]=0; put(g,x,m+n,白[0]); put(g,x,m+n+1,白[0 if x<3 else 1]); put(g,x,m+n+2,白[1])
    横头(g,5,m+6,3); 横头(g,5,h-6,3)
    for x,y,c in ((5,0,5),(6,0,4),(7,1,4),(7,2,3),(7,3,3),(6,4,4),(5,4,2)): put(g,x,m+11+y,铁[c])
    for y in range(h-3,h): put(g,0,y,木[3]); put(g,4,y,木[1])
    return g,5
def 车马上(h):
    """上半扇白天扣在里头，薄一半，只露一道窄边和一截扣绳"""
    g=木条(h,2,底=3,seed=14); 圈(g,2,h//2,4,1); return g,2
def 漂姐家(h):
    """水泡过的白木头，薄；下头一截泡胀了，又黑又宽，缝里塞着粉布条"""
    白=hexs('3a2420','573c31','6f5143','856452','987661','ac8a72','c09f83'); g=木条(h,3,白,4,seed=5); m=h-14; [put(g,1,y,白[1]) for y in range(m,m+3)]
    for y in range(3,m):                                                  # 百叶的榫头：只有歪下来的那片和它下头一片露头
        if 10<=y<13: put(g,3,y,白[5 if y==10 else 3])
    for y in range(h-9,h):
        k=(y-h+10)/9; n=3+round(1.6*k); [put(g,x,y,度(白[3 if x==0 else 2 if x<n-1 else 1],1-.25*k)) for x in range(n)]
    for j in range(9): put(g,3+(1 if j in (2,3,4,7) else 0),m+1+j,粉[5 if j<4 else 4 if j<7 else 3]); j<5 and put(g,2+(1 if j in (2,3) else 0),m+1+j,粉[3])
    return g,3
def 赶鸟人家(h):
    """编的门没什么厚：一根竖桩，柳条头长长短短支棱出来；最上头那根横杆探得最远，鸟站的，挂着白"""
    g=np.zeros((h,铺,4),np.uint8); 白=hexs('c9b79c','ab957b'); r=rnd(6)
    for y in range(h): put(g,0,y,木[5 if np.sin(y*.17)>-.5 else 4]); put(g,1,y,木[3 if np.sin(y*.31+1)>-.2 else 2])
    for y,L,t in ((3,1,3),(4,2,2),(17,3,5),(18,1,3),(27,1,2),(28,2,3),(29,1,2)):
        for x in range(L): put(g,2+x,y+(1 if x==2 else 0),草[t if x<L-1 or L==1 else max(1,t-1)]); 
        put(g,1,y,草[t]); L>1 and put(g,2,y+1,木[1])
    for x in range(1,8): put(g,x,8,木[6]); put(g,x,9,木[4]); x<7 and put(g,x,10,木[2])
    for x,L in ((4,5),(6,3)): [put(g,x,8+j,白[0 if j<L-2 else 1]) for j in range(L)]
    for y in range(h-3,h): put(g,2,y,木[3])
    return g,2
def 通铺西门(h):
    """车厢板横着钉的，侧看是五块板子的头，厚薄不一，错着；底下短一截，绳圈拖着个长尾巴"""
    n=h-6; g=np.zeros((h,铺,4),np.uint8); y=2; r=rnd(7)
    for i,(b,厚,t) in enumerate(((6,3,4),(7,4,5),(5,2,3),(7,4,4),(n-27,3,3))):
        for j in range(b):
            for x in range(厚): v=t+(1 if j==0 else -2 if j==b-1 else 0)-(1 if x==厚-1 else 0)+(.7 if np.hypot(x-1,(j-b/2)*.8)<1.2 else 0); put(g,x,y+j,木[int(np.clip(round(v),0,6))])
        y+=b
    for x in (0,): [put(g,x,q,木[5]) for q in range(1,n+1)]
    put(g,1,n,木[2]); put(g,0,n+1,木[3]); 圈(g,4,round(h*.44)-3,6,3,尾=5); return g,4
def 糖铺(h):
    """上半截只是个绷纱的薄框，下半截才是门板；腰上那根横木让小手磨掉了漆，门脚也踢光了"""
    枣=hexs('32150f','4b2119','672f24','803f31','985441','b06e56','b06e56'); m=26; g=木条(h,2,枣,3,seed=8,止=m); 木条(h,4,枣,4,seed=9,起=m,g=g)
    for j in range(5): [put(g,x,m+j,(枣[5] if j==0 else 枣[1] if j==4 else hexs('b98a62')[0] if x>3 else 木[5])) for x in range(5)]
    for j,o in enumerate((1,2,2,1,1)): put(g,1+o,5+j,hexs('8a6a58')[0] if j<3 else 枣[1])                      # 纱角卷下来的那一点
    for x,n in enumerate((8,6,5,7)): [put(g,x,y,木[5 if x==0 else 4 if x<3 else 3]) for y in range(h-n,h)]
    for x,y,L in ((1,m+9,4),(2,m+13,3)): [put(g,x,y+j,木[4]) for j in range(L)]                                 # 磕掉的漆
    return g,4
def 布庄(h):
    """絮了棉花包起来的门：三截布一截截鼓着，木条压着的地方勒进去；布边折过来缝了一道"""
    褐=hexs('46302a','5c4037','755346','8d6858','a58070','b99684'); 赭=hexs('4e3823','66492e','80603d','99774f','b08e64','c4a67d'); 灰=hexs('3d3a2c','524d3b','6a634d','827a62','9a9179','b0a78e'); g=np.zeros((h,铺,4),np.uint8)
    for y0,y1,c,胖 in ((0,15,赭,2.0),(18,32,褐,2.9),(35,h,灰,1.8)):
        for y in range(y0,y1):
            t=(y-y0+.5)/(y1-y0); q=np.sin(np.pi*t)**.6; n=3+round(胖*q); 
            for x in range(n): v=1.2+3*q*(1-.62*(x/n)**1.5)+1.1*(.45-t)-(1.2 if x==1 else 0); put(g,x,y,c[int(np.clip(round(v),0,5))])
    for y in (15,32): [put(g,x,y+j,木[(6,4,1)[j]-(1 if x==3 else 0)]) for j in range(3) for x in range(4)]
    圈(g,5,22,6,2); return g,3
def 粮行左(h):
    """对开的左边这扇：合缝那里裁了一道台阶；麻袋蹭的那段棱磨圆了，铁环垂着"""
    g=木条(h,4,seed=10); [put(g,2,y,木[1]) for y in range(h)]; [put(g,3,y,木[4 if np.sin(y*.13)>-.6 else 3]) for y in range(h)]; 亮=hexs('c8a07a','b48a66'); c=h*.31
    for y in range(int(c-6),int(c+7)): d=abs(y-c)/6.5; put(g,0,y,亮[0 if d<.6 else 1]); d<.75 and put(g,1,y,亮[1]); d<.7 and g[y].__setitem__(3,0)
    for y in (4,h//2+3,h-8): 横头(g,4,y,3)
    m=round(h*.47)-3; [put(g,x,m+j,铁[2+(j==0)*2]) for j in range(2) for x in (4,5)]
    for x,y in ((5,2),(6,3),(6,4),(6,5),(6,6),(5,7),(4,7)): put(g,x,m+y,铁[5 if y in (5,6) else 3])
    return g,4
def 粮行右(h):
    """右边这扇压在左边那扇外头，薄一点；底下猫洞的边上磨秃了一块"""
    g=木条(h,3,seed=11); 亮=hexs('c8a07a','b48a66'); c=h*.31
    for y in range(int(c-5),int(c+6)): d=abs(y-c)/5.5; put(g,0,y,亮[0 if d<.5 else 1])
    for y in (4,h//2+3,h-8): 横头(g,3,y,3)
    [put(g,x,round(h*.47)+j,铁[4 if j==0 else 2]) for j in range(5) for x in range(1,4)]; put(g,2,round(h*.47)+2,铁[0]); return g,3
def 写信的(h):
    """糊纸的上半截薄，纸边翘着；下半截门板厚，塞着没人取的信，铜拉手贴着边"""
    纸=hexs('7d5c45','9d7857','b9946a','cdab7c','dcc094'); m=26; g=木条(h,2,seed=12,止=m); 木条(h,4,seed=13,起=m,g=g)
    for y,o,t in ((9,1,4),(10,2,4),(11,1,2),(12,1,1),(21,1,2)): [put(g,1+x,y,纸[t if x==o else max(0,t-1)]) for x in range(0,o+1)]
    横头(g,4,m,3)
    for j in range(6): [put(g,4+x,m+9+j,纸[4 if j==0 else 3 if x<2-(j>3) else 1]) for x in range(3 if j<4 else 2)]        # 信角，两封叠着
    [put(g,x,m+15,纸[0]) for x in (4,5)]; [put(g,4,m+4+q,铜[3 if q<2 else 2]) for q in range(4)]; put(g,5,m+5,铜[2]); put(g,5,m+6,铜[1])
    [put(g,x,y,木[2 if x else 4]) for y in range(h-5,h) for x in range(4)]; [put(g,x,h-5,木[5]) for x in range(4)]; return g,4
def 淘渠人家(h):
    """捞来的船板：顶上是船帮的斜口，当中一道捻缝的黑麻，水从底下洇上来，长了一点苔，船钉冒着头"""
    g=木条(h,4,底=5,seed=15); 湿=np.array((46,38,30)); 苔=hexs('4a4a2a','62603a')
    for x,n in enumerate((0,1,2,4)): g[:n,x]=0; put(g,x,n,木[5])
    for y in range(4,h): put(g,2,y,木[3 if np.sin(y*.13+2)>-.3 else 2])
    for x in range(4):
        根=h-(24,21,18,15)[x]
        for y in range(max(0,根-5),h): k=.2 if y<根 else .44 if y<根+5 else .6; g[y,x,:3]=(g[y,x,:3]*(1-k)+湿*k).round()
    for y in range(h-17,h-9): put(g,4,y,苔[1 if y<h-13 else 0]) if (y*3)%8<6 else None; put(g,3,y,苔[0])
    横头(g,4,11,3); 圈(g,4,17,5,3,尾=2); [put(g,x,6,铁[4-x+3 if x<5 else 3]) for x in (4,)]; put(g,4,7,铁[1]); return g,4
边={'瓦匠家':(瓦匠家,),'银行':(银行,),'敲鼓的家':(敲鼓的家,),'漂姐家':(漂姐家,),'赶鸟人家':(赶鸟人家,),'通铺西门':(通铺西门,),'糖铺':(糖铺,),'布庄':(布庄,),'粮行':(粮行左,粮行右),'写信的':(写信的,),'淘渠人家':(淘渠人家,),'车马店':(车马店,)}
# ---------------------------------------------------------------- 合页
def 门轴(a,窝=瓦,上=0):
    """没有合页：门边那根圆木就是轴，上下两头削尖了插在窝里"""
    h=a.shape[0]
    for y in range(上,h-1): [put(a,x,y,木[max(0,(5,4,3,1)[x]-(1 if np.sin(y*.19+x)>.8 else 0))]) for x in range(4)]
    for y0,头 in ((上,1),(h-5,0)):
        for j in range(4): [put(a,x,y0+j,窝[(3 if j==0 else 2 if j<3 else 1)-(1 if x==4 else 0)]) for x in range(5) if not (x==4 and j==(3 if 头 else 0))]
        put(a,1,y0+(3 if 头 else 0),木[0]); put(a,2,y0+(3 if 头 else 0),木[0])
def 合页(a,y,样,变=0):
    """不是打铁的那几家怎么把门吊住的。y = 当中那一行"""
    if 样=='皮':                                                        # 一条旧皮带，钉子压出坑，尾巴剪成尖
        L=7 if 变==0 else 6
        for x in range(L):
            for j in ((0,) if x==L-1 else (-1,0,1)): put(a,x,y+j,革[3 if j<0 else 2 if j==0 else 1])
            if x<L-1 and a[y+2,x,3]: a[y+2,x,:3]=(a[y+2,x,:3]*.68).round()
        put(a,1,y,革[0]); put(a,L-3,y+变,革[0])
    elif 样=='绑':                                                      # 细绳从两个眼里穿过去勒紧，打个结
        for k in range(3): [put(a,x,y-2+k*2+(1 if x>2 else 0),绳[3 if k==0 else 2]) for x in range(5)]; 
        for k in range(2): [put(a,x,y-1+k*2+(1 if x>2 else 0),绳[1]) for x in range(5)]
        put(a,5,y,木[0]); put(a,2,y+4,绳[2]); put(a,3,y+5,绳[2]); 变 and put(a,3,y+6,绳[1])
    elif 样=='船绳':                                                    # 一股粗缆绳绕两圈，泡黑了
        色=hexs('33231a','574030','7c5e43','9b7a56')
        for k in (0,3): 
            for x in range(6): d=round(x*.5); put(a,x,y-3+k+d,色[3 if x%4 else 2]); put(a,x,y-2+k+d,色[1]); 
        put(a,6,y+1,色[2]); put(a,6,y+2,色[0]); put(a,0,y+2,色[0])
    elif 样=='鞋底':                                                    # 磨穿的旧鞋底，当皮子钉
        for j,(x0,x1) in enumerate(((1,5),(0,7),(0,7),(0,6),(1,4))): [put(a,x,y-2+j,革[3 if j==0 or (j==1 and x<4) else 2 if j<4 else 1]) for x in range(x0,x1)]
        put(a,2,y,革[0]); put(a,3,y,革[1]); put(a,5,y-1,铁[4]); put(a,1,y+1,铁[4]); [put(a,x,y+3,木[1]) for x in range(1,4)]
    elif 样=='铜片':                                                    # 两片小铜叶子，当中一根销
        for x in range(4): [put(a,x,y+j,hexs('6b4128','8f5d3a','ab7850')[2 if j==-2 or x==0 and j<1 else 1 if j<2 else 0]) for j in range(-2,3) if abs(j)<(3 if x<3 else 2)]
        put(a,2,y-1,木[0]); put(a,2,y+1,木[0])
