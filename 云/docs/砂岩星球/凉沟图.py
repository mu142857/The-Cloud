# "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B 凉沟图.py → 凉沟_全图.png（路、格子、看得见的范围）、凉沟_钻出来.png（那一下的六格示意）
import sys; sys.dont_write_bytecode=True
import 凉沟检查 as C
from 布局 import at_
from PIL import Image,ImageDraw,ImageFont,ImageFilter
A=C.A; HERE=C.HERE; F=lambda s,b=True: ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',s,index=2 if b else 0)
INK,PAPER=(48,38,36),(250,244,234)
BAND=[(168,(246,214,170)),(560,(236,200,150)),(850,(206,190,120)),(1250,(150,164,96)),(1600,(98,136,84)),(1950,(58,104,74)),(2260,(40,82,64)),(2420,(52,74,58))]
def band(y):
    for (a,c),(b,d) in zip(BAND,BAND[1:]):
        if a<=y<=b: t=(y-a)/(b-a); return tuple(round(p+(q-p)*t) for p,q in zip(c,d))
    return BAND[0][1] if y<168 else BAND[-1][1]
LEFT=[(0,1100),(380,1084),(424,1050),(560,1110),(690,1050),(790,1170),(940,1130),(1090,1112),(1250,1130),(1410,1176),(1570,1186),(1690,1360),(1770,1440),(1800,1200),(1840,1010),(1902,1010),(1960,1060),(2040,1084),(2120,1000),(2235,1000)]
RIGHT=[(0,2560),(380,2630),(424,2690),(560,2600),(690,2670),(800,2530),(950,2420),(1020,2560),(1100,2310),(1190,2430),(1380,2440),(1570,2410),(1700,2330),(1900,2300),(2030,2420),(2110,2560),(2130,2760)]
FACE=[(1000,2240),(2400,2262),(2380,2420),(2160,2424),(2030,2554),(1860,2554),(1740,2694),(1640,2700),(1560,2730),(1560,2834),(2010,2834),(2070,3153),(1000,3153)]
rock=lambda y:tuple(round(v*.52+w*.18) for v,w in zip(band(y),(120,60,44)))
K_PIL=C.K.PILLAR
def scene():
    im=Image.new('RGB',(2760,3153)); d=ImageDraw.Draw(im)
    for y in range(3153): d.line([(0,y),(2760,y)],fill=band(y))
    d.polygon([(1700,0),(2040,0),(1960,900),(1910,1700),(1880,2240),(1840,2240),(1810,1700),(1780,900)],fill=(255,240,200)); im=im.filter(ImageFilter.GaussianBlur(26)); d=ImageDraw.Draw(im)
    d.polygon([(2436,2262),(2470,2170),(2600,2110),(2760,2090),(2760,3153),(1500,3153),(1500,2262)],fill=(248,214,168))
    R=Image.new('RGB',im.size); e=ImageDraw.Draw(R); [e.line([(0,y),(2760,y)],fill=rock(y)) for y in range(3153)]
    M=Image.new('L',im.size,0); m=ImageDraw.Draw(M); m.polygon([(0,0)]+[(x,y) for y,x in LEFT]+[(0,2235)],fill=255); m.polygon([(2760,0)]+[(x,y) for y,x in RIGHT],fill=255); m.polygon(FACE,fill=255); m.rectangle([0,1500,1000,2580],fill=255); m.rectangle([0,2230,1002,3153],fill=255)
    m.polygon([(1349,1770),(1386,1800),(1443,1850),(1469,1900),(1465,1950)]+[tuple(q) for q in K_PIL['left']]+[tuple(q) for q in K_PIL['right'][::-1]]+[(1557,1950),(1551,1900),(1568,1850),(1609,1800),(1631,1770)],fill=255)      # 姥姥家脚下的石头和石柱
    def tun(ns,h):
        T=[p for p in A.P if p['kind']=='walk' for q in[1] if (p['a'] in ns and p['b'] in ns)]
        for p in T: m.polygon(p['pts']+[(x,y-h) for x,y in p['pts'][::-1]],fill=0)
    tun({'上洞西','上洞口'},60); tun({'闸口','绞盘','泉眼洞门口','下洞口'},88); tun({'空洞里头','缝脚','空洞口'},92)
    for a,b in(('缝脚','缝台一梯口'),('缝台二梯脚','缝台二梯口'),('缝台三梯脚','缝台三梯口'),('缝口','缝口梯脚')): x,y=A.N[a]; u=A.N[b][1]; m.rectangle([x-20,min(y,u)-50,x+20,max(y,u)],fill=0)
    for n in('缝台一','缝台二','缝台三'): x0,y=A.N[n+'左']; m.rectangle([x0,y-54,A.N[n+'右'][0],y],fill=0)
    im.paste(R,(0,0),M); d=ImageDraw.Draw(im)
    for ns,h,c in(({'上洞西','上洞口'},60,(22,18,18)),({'闸口','绞盘','泉眼洞门口','下洞口'},88,(26,38,36))):
        for p in A.P:
            if p['kind']=='walk' and p['a'] in ns and p['b'] in ns: d.polygon(p['pts']+[(x,y-h) for x,y in p['pts'][::-1]],fill=c)
    for r in A.rooms:
        if r['id']=='quan': d.rectangle([r['x'],r['foot']-r['h'],r['x']+r['w'],r['foot']],fill=(34,62,52)); continue
        c=tuple(round(v*.5+w*.5) for v,w in zip(band(r['foot']-40),(214,160,116))); d.rectangle([r['x'],r['foot']-r['h'],r['x']+r['w'],r['foot']],fill=c); d.rectangle([r['x']+r['door'],r['foot']-58,r['x']+r['door']+28,r['foot']],fill=(60,44,38))
    for x,y,w in((1130,930,270),(1110,1080,270),(1130,1240,300),(1300,800,1080),(2300,940,200)):
        for k in range(0,w,16): xx=x+k; yy=y if y!=800 else at_([(1300,800),(1560,826),(1830,836),(2100,826),(2380,800)],xx)-78; d.ellipse([xx-4,yy-16,xx+18,yy+4],fill=(104,142,64))
    d.line([(24,2247),(1470,2250)],fill=(112,160,140),width=12); d.rectangle([24,2150,38,2242],fill=(110,78,56))
    d.line([(2606,2160),(2606,2262)],fill=(80,58,46),width=7); d.line([(2572,2160),(2572,2262)],fill=(80,58,46),width=7); d.line([(2650,2160),(2650,3153)],fill=(80,58,46),width=4); d.rectangle([2628,2224,2672,2264],fill=(150,104,64)); d.line([(2560,2160),(2700,2160)],fill=(80,58,46),width=7)
    return im
COL=dict(walk=(255,250,240),stairs=(255,206,90),platform=(255,170,90),ladder=(120,226,205))
class Lab:
    def __init__(s,im,k): s.im=im; s.d=ImageDraw.Draw(im); s.k=k; s.u=[]; s.bad=0
    def put(s,t,x,y,size=26,bg=PAPER,fg=INK,to=None):              # 从近往远找空位
        f=F(size); b=s.d.multiline_textbbox((0,0),t,font=f,spacing=4); w,h=b[2]-b[0]+16,b[3]-b[1]+14
        for r in range(0,420,14):
            for dx,dy in((0,-1),(0,1),(1,0),(-1,0),(.8,-.7),(-.8,-.7),(.8,.7),(-.8,.7)):
                q=(x-w/2+dx*(r+w/2 if dx else 0),y-h/2+dy*(r+h/2+8)); q=(*q,q[0]+w,q[1]+h)
                if q[0]<4 or q[1]<4 or q[2]>s.im.width-4 or q[3]>s.im.height-4 or any(q[0]<u[2] and u[0]<q[2] and q[1]<u[3] and u[1]<q[3] for u in s.u): continue
                s.u.append(q)
                if r>30: s.d.line([(x,y),(min(max(x,q[0]),q[2]),min(max(y,q[1]),q[3]))],fill=fg,width=2)
                s.d.rounded_rectangle(q,6,fill=bg,outline=INK,width=2); s.d.multiline_text((q[0]+8-b[0],q[1]+7-b[1]),t,font=f,fill=fg,spacing=4); return
        s.bad+=1; print('  放不下',t)
def big(k=1.25):
    w=scene(); M=C.seen(); hid=Image.new('L',(2760,3153),0); h=ImageDraw.Draw(hid)
    for r,row in enumerate(M):
        for c in range(0,2760//C.S):
            if not row[c]: h.rectangle([c*C.S,r*C.S,c*C.S+C.S-1,r*C.S+C.S-1],fill=150)
    w.paste(Image.new('RGB',w.size,(214,204,192)),(0,0),hid); w=w.resize((int(2760*k),int(3153*k)),1); top=250; im=Image.new('RGB',(w.width+60,w.height+top+40),PAPER); im.paste(w,(30,top)); d=ImageDraw.Draw(im); T=lambda x,y:(30+x*k,top+y*k)
    for i,y in enumerate(C.ROWS):
        for n,x in C.COLS.items(): a,b=T(x,y),T(x+480,y+270); d.rectangle([*a,*b],outline=(255,255,255),width=2)
    for b in A.blocks: x,y,ww,hh=b['rect']; d.rectangle([*T(x,y),*T(x+ww,y+hh)],outline=(206,66,50),width=6)
    for p in A.P:
        q=[T(*v) for v in p['pts']]; d.line(q,fill=INK,width=12,joint='curve'); d.line(q,fill=COL[p['kind']],width=6,joint='curve')
    L=Lab(im,k); d.text((30,22),'凉沟  第一批四块',font=F(66),fill=INK); d.text((30,118),'红框是块，白框是一屏（480×270），左上角的牌子是格子的名字。灰的地方镜头永远照不到，不用画。',font=F(34,False),fill=INK); x=30
    for t,c in(('走',COL['walk']),('台阶、坡',COL['stairs']),('能按 ↓ 落下去的平台',COL['platform']),('梯子',COL['ladder'])): d.line([(x,200),(x+80,200)],fill=INK,width=16); d.line([(x,200),(x+80,200)],fill=c,width=8); d.text((x+94,180),t,font=F(34),fill=INK); x+=150+d.textlength(t,font=F(34))+30
    for q in A.P:                                                     # 牌子不压在路上
        for (a,b),(c,e) in zip(q['pts'],q['pts'][1:]):
            n=max(1,int(max(abs(a-c),abs(b-e))//30))
            for i in range(n+1): u,v=T(a+(c-a)*i/n,b+(e-b)*i/n); L.u.append((u-9,v-9,u+9,v+9))
    CE=C.cells(M)
    for i,y in enumerate(C.ROWS):
        for n,x in C.COLS.items():
            if CE[f'{n}{i+1}']<.1: continue
            a=T(x+(54 if n!='甲' else 4),max(y+10,172)); t=f'{n}{i+1}'; ww=d.textlength(t,font=F(30))+14; q=(a[0],a[1],a[0]+ww,a[1]+42); L.u.append(q); d.rectangle(q,fill=(48,38,36)); d.text((q[0]+7,q[1]+4),t,font=F(30),fill=(255,240,200))
    for t,n in(('西沟口\n先拦着','西沟口'),('东沟口\n先拦着','东沟口'),('老吊桥',(1830,482)),('葡萄桥','葡萄桥'),('菜台一','菜台一右'),('菜台二','菜台二右'),('菜墙','菜墙'),('茶棚',(1846,1250)),('葱家',(2392,1016)),('两姐妹家',(2284,1180)),('晾叶台',(2330,1370)),('吊床',(2150,1540)),('藤台',(1250,1560)),('姥姥家',(1490,1760)),('洗衣台','洗衣台右'),('根台','根台右'),('钻出来的洞口','上洞口'),('水帘台',(1230,2030)),('泉眼','泉眼'),('沟底','沟底'),('盆码头','盆码头'),('泉眼洞',(920,2200)),('从暗渠来\n上面的黑道',(300,1930)),('水道',(520,2237)),('石坎',(2040,2550)),('瀑布底','瀑布底'),('瀑布后面的空洞',(1400,2826)),('石头缝',(1170,2500))):
        x,y=A.N[n] if isinstance(n,str) else n; L.put(t,*T(x,y))
    for t,x,y in(('7 水闸\n绞盘在里面这一头',60,2237),('4 菜筐\n松开刹车，一直降到集市鼓楼顶',2650,2700)): L.put(t,*T(x,y),28,(206,50,44),(255,250,240))
    im.save(HERE+'/凉沟_全图.png'); print('凉沟_全图.png',im.size,'放不下',L.bad)
# ---------------------------------------------------------------- 钻出来那一下：分格。只说明光和次序，不是美术
import random,json
def leaf(d,x,y,c,r=1): d.polygon([(x-4*r,y),(x,y-3*r),(x+4*r,y),(x,y+4*r)],fill=c)
LV=[(226,240,132),(188,220,98),(140,190,80),(92,146,68),(56,100,58)]
def octo(im,x,y,dark=0,run=0):
    O=json.load(open(HERE+'/../../../cloud_steam/art/octo/octo.json')); S=Image.open(HERE+'/../../../cloud_steam/art/octo/octo.png').convert('RGBA'); w,h=O['frame']; q=S.crop((run*w,0,run*w+w,h)); ax,ay=O['anchor']
    if dark: q=Image.composite(Image.new('RGBA',q.size,(18,16,18,255)),q,Image.new('L',q.size,int(dark*255))); q.putalpha(S.crop((run*w,0,run*w+w,h)).getchannel('A'))
    im.paste(q,(int(x-ax),int(y-ay)),q)
def green(cx,cy):                              # 洞外：远处一条亮缝，前头一层层叶子
    im=Image.new('RGB',(480,270)); d=ImageDraw.Draw(im); R=random.Random(4); top=lambda y:max(0,min(1,(y+cy-1600)/560))
    for y in range(270): t=top(y); d.line([(0,y),(480,y)],fill=tuple(round(a+(b-a)*t) for a,b in zip((150,186,104),(34,84,66))))
    sx=330-.177*(cx-1000)
    for k,(w,c) in enumerate(((78,(150,190,110)),(54,(190,218,132)),(34,(226,240,168)),(18,(250,252,216)))):
        L=[];M=[]
        for y in range(0,271,15): j=R.randint(-5,5); q=w*(1-.45*top(y)); L.append((sx-q+j,y)); M.append((sx+q+R.randint(-5,5),y))
        d.polygon(L+M[::-1],fill=tuple(round(v*(1-.0*k)) for v in c))
    for sp,c,gap in((.45,(74,122,80),120),(.7,(44,86,64),170)):            # 两层远一点的崖
        o=sx-(cx-800)*(sp-.177)*.5
        for side in(-1,1):
            P=[(o+side*600,0)]+[(o+side*(gap+R.randint(-14,14)+(y%60)/4),y) for y in range(0,300,22)]+[(o+side*600,280)]; d.polygon(P,fill=c)
    W=lambda x,y:(x-cx,y-cy)
    for y in range(2232,2262): d.line([W(1000,y),W(1500,y)],fill=(120,190,160) if y<2238 else (54,120,106))
    for k in range(9): x=1020+k*46; d.line([W(x,2234),W(x+26,2234)],fill=(214,244,206))
    d.polygon([W(1080,2030),W(1310,2030),W(1296,2046),W(1080,2050)],fill=(26,52,44)); [d.rounded_rectangle([*W(x,2008),*W(x+18,2030)],5,fill=(150,104,74)) for x in(1182,1221)]; [d.line([W(x,1902),W(x,2006)],fill=(170,220,186)) for x in(1190,1230,1262)]; [d.line([W(x,2048),W(x,2048+R.randint(30,170))],fill=(150,206,176)) for x in range(1096,1304,18)]
    d.polygon([W(1330,1760),W(1700,1760),W(1700,1774),W(1330,1780)],fill=(30,44,36)); d.rectangle([*W(1400,1680),*W(1584,1760)],fill=(96,92,62)); d.rectangle([*W(1470,1702),*W(1498,1760)],fill=(230,170,90))
    for i in range(12): x=1180+i*12.5; d.rectangle([*W(x,1900-i*11.7-12),*W(x+13,1900-i*11.7+3)],fill=(34,52,42))
    n=0
    for x in range(1030,1330,13):                 # 垂下来的藤，太阳在背后，叶子透亮
        n+=1; long=1690+R.randint(60,150)+(40 if x>1200 else 0); d.line([W(x,1600),W(x+3,long)],fill=(52,84,48))
        for y in range(1602,int(long),8): near=abs((x-cx)-sx); c=LV[min(4,int(near/62)+R.randint(0,1))]; leaf(d,x-cx+R.randint(-6,6),y-cy+R.randint(-3,3),c)
    return im
def rockin(im,cx,cy,c=(16,13,14),floor=(30,25,24)):   # 洞：上下的土
    d=ImageDraw.Draw(im); P=K_UP=C.K.UP; W=lambda x,y:(x-cx,y-cy); hi=lambda x:54 if 300<=x<=620 else 66
    xs=list(range(24,1001,8)); d.polygon([W(0,1400)]+[W(x,at_(P,x)-hi(x)+3*((x//24)%3)) for x in xs]+[W(1016,1822),W(1030,1780),W(1010,1700),W(1060,1600),W(1060,1400)],fill=c)
    d.polygon([W(x,at_(P,x)) for x in xs]+[W(x,at_(P,x)-hi(x)-4) for x in xs[::-1]],fill=(20,24,19))
    d.polygon([W(x,at_(P,x)) for x in xs]+[W(1236,1900),W(1230,1912),W(1120,1926),W(1070,1990),W(1084,2030),W(1010,2120),W(1000,2140),W(0,2300)],fill=c); d.line([W(x,at_(P,x)) for x in xs]+[W(1236,1900)],fill=floor,width=2)
def curtain(d,cx,cy,part=0):                    # 洞口的叶子门帘
    R=random.Random(9)
    for x in range(992,1024,5):
        for y in range(1826,1892,7):
            dx=part*(1 if x>1006 else -.4)*(y-1820)/70*22; leaf(d,x-cx+dx+R.randint(-2,2),y-cy,LV[R.choice((0,1,1,2,3))])
def frames():
    out=[]; UPY=lambda x:at_(C.K.UP,x)
    def cam0(x,y): return C.cam(x,y)
    x=-40; y=1913; im=Image.new('RGB',(480,270)); d=ImageDraw.Draw(im); cy=y-203; cx=x-200                                    # 1 洞外面
    for q in range(270): t=q/270; d.line([(0,q),(480,q)],fill=tuple(round(a+(b-a)*t) for a,b in zip((250,226,188),(255,240,212))))
    d.ellipse([60,40,146,126],fill=(255,254,246)); d.polygon([(0,170),(90,150),(200,168),(260,160),(260,270),(0,270)],fill=(232,184,146)); d.polygon([(238,0),(480,0),(480,270),(226,270),(244,200),(222,150),(250,90)],fill=(150,92,68)); d.polygon([(238,0),(246,0),(258,90),(231,150),(252,200),(240,206),(222,150),(250,90)],fill=(255,216,170))
    d.polygon([(252,205),(256,160),(272,142),(290,150),(296,205)],fill=(20,14,14)); d.rectangle([0,204,480,270],fill=(206,140,102)); d.line([(0,204),(480,204)],fill=(255,226,184),width=2); octo(im,200,204); d.polygon([(186,205),(214,205),(250,270),(190,270)],fill=(128,76,62)); out.append((im,'1  洞外','晒得发白。崖脚一道黑缝，两屏以内一点绿都没有。\n走近了，缝里有凉风，地上的热浪到这儿就断了。'))
    def dark(x,bg=(8,7,8)):
        cx,cy=cam0(x,UPY(x)); im=Image.new('RGB',(480,270),bg); d=ImageDraw.Draw(im); P=C.K.UP; d.polygon([(q-cx,at_(P,q)-cy) for q in range(24,1001,8)]+[(q-cx,at_(P,q)-(54 if 300<=q<=620 else 66)-cy) for q in range(1000,23,-8)],fill=(17,14,14)); return im,d,cx,cy
    im,d,cx,cy=dark(110); y=UPY(110); d.polygon([(24-cx,1850-cy),(24-cx,1912-cy),(240-cx,1922-cy)],fill=(120,74,50)); d.polygon([(24-cx,1862-cy),(24-cx,1912-cy),(150-cx,1912-cy)],fill=(206,140,92)); octo(im,110-cx,y-cy,.45); out.append((im,'2  进去第 1 秒','身后的光斜着跟进来，越来越短。\n外面的风声像关上门一样没了，只剩脚步。'))
    im,d,cx,cy=dark(420); octo(im,420-cx,UPY(420)-cy,.62); out.append((im,'3  全黑，3.3 秒','只看得见自己。洞顶压低，路往下沉一点再上来。\n中间听见一滴水。这儿什么都不画。'))
    im,d,cx,cy=dark(730); [d.line([(q-cx,at_(C.K.UP,q)-cy),(q+R_-cx,at_(C.K.UP,q)-cy)],fill=c_,width=1) for q,R_,c_ in((760,10,(40,58,40)),(800,16,(58,86,50)),(846,20,(84,122,64)),(894,26,(120,164,80)),(940,34,(168,208,104)))]; octo(im,730-cx,UPY(730)-cy,.55); out.append((im,'4  先在地上','还没看见光，先看见湿的地面反出几道绿，\n一道比一道亮。听见叶子响。1.2 秒。'))
    im,d,cx,cy=dark(915); d.polygon([(1000-cx,1836-cy),(1000-cx,1898-cy),(850-cx,1903-cy),(940-cx,1858-cy)],fill=(38,54,34)); [d.ellipse([q-cx,w-cy,q+9-cx,w+5-cy],fill=(98,138,66)) for q,w in((878,1892),(902,1884),(926,1893),(944,1872),(962,1889),(972,1862))]; d.rectangle([994-cx,1834-cy,1012-cx,1899-cy],fill=(236,246,170)); curtain(d,cx,cy); octo(im,915-cx,UPY(915)-cy,.4); out.append((im,'5  一道叶子门帘','洞口挂满叶子，光从叶缝里漏进来，\n碎光点在洞壁上慢慢晃。洞外还是全黑的。1.1 秒。'))
    cx,cy=cam0(1004,1900); im=green(cx,cy); rockin(im,cx,cy); d=ImageDraw.Draw(im); 
    e=int(1130-cx); fog=Image.new('RGB',im.size,(8,7,8)); m=Image.new('L',im.size,0); g=ImageDraw.Draw(m); [g.line([(q,0),(q,270)],fill=min(255,max(0,(q-e)*3))) for q in range(480)]; im.paste(fog,(0,0),m); d=ImageDraw.Draw(im); curtain(d,cx,cy,1); octo(im,1004-cx,1900-cy,.2); out.append((im,'6  掀开，0.45 秒','身子碰开门帘的那一下，黑从左往右退。\n先亮的是眼前的叶子，再是远处。'))
    cx,cy=cam0(1070,1900); im=green(cx,cy); rockin(im,cx,cy); curtain(ImageDraw.Draw(im),cx,cy); octo(im,1070-cx,1900-cy,.1); out.append((im,'7  第一眼','满屏透亮的叶子，太阳在它们背后。\n缝里那条亮是沟的尽头，不是天。右上角露出姥姥家的底。'))
    cx,cy=cam0(1222,1900); cy+=96; im=green(cx,cy); rockin(im,cx,cy); octo(im,1222-cx,1900-cy,.1); out.append((im,'8  第二眼','走到台子尖上停住，镜头往下挪一点。\n底下还有一层，水珠一串串掉进罐子。\n水面还看不见，只听得见。'))
    return out
def story():
    Q=frames(); z=2; w,h=480*z,270*z; im=Image.new('RGB',(4*w+5*36,190+2*(h+230)),PAPER); d=ImageDraw.Draw(im); d.text((36,28),'从暗渠钻出来，忽然全是绿的',font=F(62),fill=INK); d.text((36,112),'每格就是一屏。只说明光和先后，不是美术。跑着过一共 8 秒，走停随人。',font=F(34,False),fill=INK)
    for i,(p,t,s) in enumerate(Q): x=36+(i%4)*(w+36); y=190+(i//4)*(h+230); im.paste(p.resize((w,h),0),(x,y)); d.rectangle([x,y,x+w,y+h],outline=INK,width=3); d.text((x,y+h+14),t,font=F(42),fill=INK); d.multiline_text((x,y+h+74),s,font=F(33,False),fill=INK,spacing=10)
    im.save(HERE+'/凉沟_钻出来.png'); print('凉沟_钻出来.png',im.size)
if __name__=='__main__':
    if '只画分格' not in sys.argv: big()
    story()
