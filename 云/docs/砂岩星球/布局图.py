# 暗渠、集市两张详细布局图和能走的线：直接读布局数据画，图和数据不会对不上。
# 跑法： "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B 布局图.py [暗渠] [集市]
import sys,math
import 出图 as O, 画 as P, 画大区 as Q
from PIL import Image,ImageDraw
from 画 import lch,q,rc,rough,R,ladder,stairs,jar,bowls,basket,table,bench,cloth,fig,ox,bed,window,door,rack,tiles
from 画大区 import tube,cave,rope,bridge,post,F_,tuft,hut,sheep,earth,sky
from 出图 import F,Lab,INK,PAPER,DIM,HERE
from 布局 import at_
LINE=dict(walk=(40,40,40),stairs=(40,40,40),platform=(196,120,0),ladder=(0,124,116))
SKIN=dict(淘叔=((.60,.07,60),'b',None),绳姨=((.70,.08,40),'b',None),小渠=((.78,.09,84),'b',None),缸掌柜=((.72,.07,70),'g',None))
def day_(A,when,d):                                 # 人按这一段站的地方画
    for m in A.people:
        for z in m['day']:
            if when in z['when'] and z['act']!='away': c,h,t=SKIN.get(m['name'],((.66,.07,50),'b',None)); F_(d,z['x'],z['y']+1,z['facing'],{'walk':'stand','nap':'lie'}.get(z['act'],z['act']),c,h,t)
def props_(A,d,when='noon',inside=True):
    for i,p in enumerate(A.props):
        if when in p.get('when',(when,)) and (inside or p['at'] not in {r['id'] for r in A.rooms if r['enter']}): P.prop(d,dict(id=p['id'],kind=p['kind'],x=p['x'],y=round(p['foot'])+1,w=p['w'],h=p['h'],at=''),i)
def sheet(A,im,title,sub,labels,file,rows=2,s=1.6,frame=None,head=170,size=26,over=0):     # over：两行重叠多少
    W,H=A.size; w=(W+over)/rows; X0=lambda i:round(i*(w-over)); row=lambda x: next(i for i in range(rows) if x<=X0(i)+w-(over*.5 if i<rows-1 else 0)); hh=round(H*s); gap=84; out=Image.new('RGB',(round(w*s),head+(hh+gap)*rows),PAPER)
    for i in range(rows): out.paste(im.crop((X0(i),0,X0(i)+round(w),H)).resize((round(w*s),hh),0 if s==int(s) else 1).convert('RGB'),(0,head+i*(hh+gap)))
    L=Lab(out); L.d.text((24,24),title,font=F(46),fill=INK); L.d.text((24,96),sub,font=F(27,False),fill=DIM)
    for i in range(1,rows): L.d.text((24,head+i*(hh+gap)-60),'接着往右',font=F(30),fill=INK)
    def T(x,y,i): return ((x-X0(i))*s,head+i*(hh+gap)+y*s)
    if frame: i=row(frame[0]); a,b=T(*frame,i),T(frame[0]+480,frame[1]+270,i); L.d.rectangle([*a,*b],outline=INK,width=4); L.d.rectangle([a[0]+4,a[1]+4,b[0]-4,b[1]-4],outline=PAPER,width=2)
    for t,x,y,to in labels: i=row((to or (x,y))[0]); L.put(t,*T(x,y,i),T(*to,i) if to else None,size)
    out.save(HERE+'/'+file)
def lines(A,im,title,file,rows=2,s=1.6,head=130,over=0):
    W,H=A.size; w=(W+over)/rows; X0=lambda i:round(i*(w-over)); hh=round(H*s); b=im.convert('RGB'); b=Image.blend(b,Image.new('RGB',b.size,PAPER),.5); out=Image.new('RGB',(round(w*s),head+(hh+30)*rows),PAPER); d=ImageDraw.Draw(out); d.text((24,24),title,font=F(46),fill=INK); x=1100
    for k,t in(('walk','地面和台阶'),('platform','能从下面跳上去、按 ↓ 落下来'),('ladder','梯子')): d.line([(x,54),(x+60,54)],fill=LINE[k],width=9); d.text((x+74,36),t,font=F(28),fill=INK); x+=110+d.textlength(t,font=F(28))+24
    for c,t in(((200,30,60),'能变的'),((60,70,170),'人（早中晚都标）'),((250,190,40),'路口'),((150,60,200),'警察')): d.rectangle([x,38,x+40,70],outline=c,width=4); d.text((x+52,36),t,font=F(28),fill=INK); x+=76+d.textlength(t,font=F(28))+16
    for i in range(rows):
        g=b.crop((X0(i),0,X0(i)+round(w),H)).resize((round(w*s),hh),0); e=ImageDraw.Draw(g); T=lambda x,y:((x-X0(i))*s,y*s)
        for k in A.blocks: X,Y,ww,h=k['rect']; e.rectangle([*T(X,Y),*T(X+ww,Y+h)],outline=(150,130,120),width=2)
        for p in A.props: e.rectangle([*T(p['x']-p['w']/2,p['foot']-p['h']),*T(p['x']+p['w']/2,p['foot'])],outline=(200,30,60),width=3)
        for p in A.P: e.line([T(*z) for z in p['pts']],fill=LINE[p['kind']],width=6)
        for r in A.rooms:
            if r['enter']: 
                for f in range(r['f']): e.line([T(r['x']+4,r['foot']-64*f),T(r['x']+r['w']-4,r['foot']-64*f)],fill=(90,90,90),width=3)
                for _,lx,t,bt in r['ladders']: e.line([T(lx,t),T(lx,bt)],fill=LINE['ladder'],width=5)
        for n,z in A.N.items(): X,Y=T(*z); e.ellipse([X-5,Y-5,X+5,Y+5],fill=PAPER,outline=INK,width=2)
        for z in A.D.get('exits',[]): X,Y=T(*A.N[z['at']]); e.ellipse([X-12,Y-12,X+12,Y+12],fill=(250,190,40),outline=INK,width=3)
        for m in A.people:
            for z in m['day']: X,Y=T(z['x'],z['y']); e.rectangle([X-11,Y-52,X+11,Y],outline=(60,70,170),width=2)
        for o in A.police_local if hasattr(A,'police_local') else (): X,Y=T(*o); e.rectangle([X-13,Y-60,X+13,Y],outline=(150,60,200),width=4)
        out.paste(g,(0,head+i*(hh+30)))
    out.save(HERE+'/'+file)
# ================================================================= 暗渠
def aq(when='noon',back=True):
    import 暗渠布局 as M
    A=M.A; W,H=A.size; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); S,G,OL=M.S,M.G,M.O
    top=[(x,S(x)) for x in range(0,W+1,6)]; earth(d,top,W,H,(.64,.08,44),17,(.83,.06,62)); D=(.33,.03,190); D2=(.36,.035,70)
    # 旧渠和各个洞
    tube(d,M.OLD,72,D2,4); tube(d,[A.N['旧渠西头'],A.N['旧渠坡脚']],66,D2,5); tube(d,[(24-40,842),*M.LOW,(4840,752)],96,D,2); tube(d,[A.N[n] for n in('水塘西','水塘边左','水塘中','水塘边右','水塘东')],104,D,3)
    tube(d,[A.N[n] for n in('窖水路坡顶','窖水路坡脚','窖水路中','窖水路口')]+[(980,991)],74,(.34,.03,60),6); tube(d,[(3052,950),(3280,952)],70,D,7); rc(d,3086,786,3114,950,lch(*D)); cave(d,[(860,632),(860,590),(884,572),(960,572),(986,592),(986,632)],D2,9,[(862,632),(986,632)])
    # 塌井坡
    tube(d,[A.N['塌井底'],A.N['塌井坡脚']],104,(.46,.05,50),8); q(d,rough([(3700,424),(3760,466),(3900,506),(4040,466),(4100,424)],8,1)+[(4100,380),(3700,380)],(0,0,0,0)); Q.steps(d,A.N['塌井底'],A.N['塌井坡脚'],24)
    # 水
    d.line([(x,y+12) for x,y in M.LOW],fill=lch(.56,.07,195),width=16); d.line([(x,y+5) for x,y in M.LOW],fill=lch(.80,.04,185),width=2); d.line([(x,y) for x,y in M.LOW],fill=lch(.60,.05,60),width=5)
    q(d,[(3410,888),(3640,896),(3842,888),(3806,930),(3450,930)],lch(.42,.05,200)); [q(d,[(a,b),(a+12,b-4),(a+18,b),(a+12,b+4)],lch(.90,.02,60)) for a,b in((3520,906),(3630,914),(3720,905),(3760,916))]; [rc(d,2566+i*8,G(2566+i*8)+4,2572+i*8,G(2566+i*8)+30,lch(.88,.02,190)) for i in range(7)]
    # 井
    for x in M.WELLS: y=S(x); rc(d,x-13,y-2,x+13,G(x)-90,lch(*D)); q(d,rough([(x-46,y+4),(x-24,y-14),(x-14,y-16),(x-14,y+4)],x,1),lch(.74,.07,56)); q(d,rough([(x+14,y+4),(x+14,y-16),(x+26,y-13),(x+48,y+4)],x+1,1),lch(.60,.075,42))
    for x in(2300,2800): rc(d,x-13,OL(x),x+13,G(x)-90,lch(*D))
    # 大缸
    x,y=1450,round(S(1450))+4; q(d,rough([(x-60,y),(x-128,y-90),(x-150,y-180),(x-128,y-256),(x-84,y-296),(x+84,y-296),(x+128,y-256),(x+150,y-180),(x+128,y-90),(x+60,y)],4,1,20),lch(.60,.095,42)); q(d,[(x-60,y),(x-128,y-90),(x-150,y-180),(x-128,y-256),(x-84,y-296),(x-50,y-296),(x-92,y-180),(x-30,y)],lch(.72,.09,54)); q(d,[(x+84,y-296),(x+128,y-256),(x+150,y-180),(x+128,y-90),(x+60,y),(x+30,y),(x+96,y-90),(x+112,y-180)],lch(.49,.085,32)); rc(d,x-96,y-300,x+96,y-290,lch(.70,.09,50))
    d.line([(x+60,y-290),(x+80,y-240),(x+66,y-196),(x+90,y-150)],fill=lch(.36,.05,30),width=4)
    q(d,rough([(1338,y-3),(1338,y-60),(1360,y-104),(1420,y-120),(1520,y-116),(1556,y-80),(1560,y-3)],5,2),lch(.34,.045,40)) # 剖开看里面
    rc(d,1340,y-4,1562,y-1,lch(.62,.05,52)); post(d,1692,300,S(1694)*0+424,5) if 0 else None
    for a in(1604,1694): post(d,a,S(a),300,5)
    bridge(d,[(1600,300),(1700,300)],rail=0); bridge(d,[(1352,128),(1630,128)],rail=0); post(d,1624,300,130,4)
    for p in A.P:
        if p['kind']=='ladder': ladder(d,p['pts'][0][0],p['pts'][1][1],p['pts'][0][1])
    bridge(d,[(3700,424),(4100,424)],rail=0)
    # 歇脚屋、晾泥架、辘轳
    hut(d,2440,425,106,52,22,'shed','tu','ochre',1,True); rc(d,2570,386,2650,389,lch(.64,.05,58)); [post(d,a,424,388,4) for a in(2574,2642)]; [rc(d,a,376,a+14,386,lch(.55,.055,40)) for a in(2584,2606,2628)]
    a=2300; [post(d,z,S(z),S(z)-52,4) for z in(a-24,a+20)]; rc(d,a-28,S(a)-56,a+28,S(a)-52,lch(.60,.05,56))
    # 淘渠人家
    cave(d,[(1974,820),(1974,700),(1992,686),(2222,686),(2240,700),(2240,820)],(.42,.045,60),8,[(1976,820),(2238,820)]); d.line([(1972,820),(1972,698),(1990,683),(2224,683),(2242,698),(2242,820)],fill=lch(.90,.02,84),width=4); rc(d,1978,756,2236,760,lch(.58,.05,52)); ladder(d,2090,820,756); bed(d,2120,755,44,(.62,.08,200)); bed(d,1986,755,50,(.78,.09,84)); q(d,[(2180,820),(2180,768),(2188,762),(2200,762),(2208,768),(2208,820)],lch(.27,.03,30)); window(d,2020,776,20,16)
    props_(A,d); day_(A,when,d)
    for z in(180,660,1980,2700,3200,4300,4700): tuft(d,z,S(z))
    q(d,[(3990,760+8),(4030,768+8),(4024,782+8),(3996,782)],lch(.62,.06,52)) if 0 else None
    # 光最后叠上去
    Lg=Image.new('RGBA',im.size,(0,0,0,0)); l=ImageDraw.Draw(Lg)
    for x in M.WELLS: q(l,[(x-13,S(x)-8),(x+13,S(x)-8),(x+37,G(x)),(x-37,G(x))],lch(.95,.05,86,74))
    q(l,[(3900,506),(3960,520),(4330,764),(4180,764)],lch(.95,.05,86,46)); im.alpha_composite(Lg)
    if not back: return A,im
    bg=sky(W,H,430); bg.alpha_composite(im); return A,bg
def aq_():
    A,im=aq(); A.build([]); 
    lab=[('↑ 陶瓦镇 车马店\n渠上路',130,280,(24,432)),('井口堆着淘上来的泥，\n一个个小土包',520,240,(430,410)),('短井，有梯子',850,300,(900,404)),('大缸：烧好了搬不动，\n缸掌柜在里面卖茶',1130,150,(1420,400)),('外面的架子，一直爬到缸沿',1880,200,(1660,300)),('缸沿，全暗渠最高的地方，\n看得见镇子的烟和鼓楼',1450,14,(1500,128)),('摇绳的辘轳',2210,280,(2300,362)),
     ('↑ 陶瓦镇 沟里\n水路',130,930,(24,842)),('渠尾，坐木盆到这儿',470,930,(560,840)),('灯洞：小渠藏的灯。\n爬梯子半路拐进去',690,590,(890,620)),('旧渠，干的，\n地板缝里看得见水',1480,520,(1700,640)),('旧渠塌了，变成坡',1290,700,(1450,740)),('淘渠人家：一家三口。\n楼上睡觉，楼下吃饭',2140,560,(2110,690)),('深井，三层都通',2330,480,(2300,560)),('↑ 集市 水窖\n窖水路，要等集市',1090,1040,(1012,990)),('越往左，水声越小，\n头顶的脚步声越多',1560,1040,(1400,960)),
     ('歇脚屋，屋檐能走',2480,240,(2490,350)),('晾泥的架子',2740,300,(2630,384)),('歇脚井，三层都通',2920,240,(2800,392)),('塌井：上面两块跳板，\n下面是坑，随你走',3790,240,(3860,424)),('按 ↓ 从跳板落下去',4000,330,(3960,424)),('拦着，通凉沟',4650,300,(4770,430)),('只漏光的井，没有梯子',3390,240,(3390,390)),('小水坎，\n全暗渠水声最大',2560,930,(2590,812)),('岔渠：水分两股',3080,650,(3100,780)),('拦着，通地坑村',3180,1030,(3262,952)),('黑水塘：一池白鱼，不怕人',3630,990,(3630,906)),('塌井的坡，一直下到水边',4480,560,(4180,680)),('渠头，在这儿上木盆',4480,900,(4500,764)),('拦着，通凉沟',4680,650,(4774,748))]
    sheet(A,im,'暗渠，晌午','4800×1120 像素，10 屏宽、4 屏高；方框是一屏。色块只定位置和大小，不是正式美术。底下除了井口下来的光，正式画的时候要更暗。',lab,'06_暗渠.png',frame=(1840,570)); lines(A,im,'暗渠.json 里能走的线','07_暗渠_能走的线.png')
# ================================================================= 集市
K_=[(.62,.14,30),(.80,.11,84),(.60,.08,190),(.72,.06,20),(.68,.10,130),(.66,.09,50),(.58,.06,230)]      # 布的颜色，不用紫色，紫色只给警察
COP=(.42,.13,305); WHT=(.93,.015,300)
def cop(d,x,y,f=1,pose='stand'):
    fig(d,x,y,f,'lie' if pose=='nap' else pose,(.40,.03,300),P.HAIR['b'],None if pose=='nap' else (.40,.03,300))
    if pose!='nap': b=y-(24 if pose=='sit' else 30); q(d,[(x-5,b+1),(x+5,b+1),(x+13,b+18),(x-13,b+18)],lch(*COP)); rc(d,x-13,b+17,x+13,b+19,lch(*WHT))
def cloth_roof(d,x0,x1,y,k,i,y1=None):                    # 一块棚布：每种边和条纹不一样，脚踩在 y
    y1=y if y1 is None else y1; c=K_[k%len(K_)]; st=i%4; n=max(2,int((x1-x0)/(11,18,999,26)[st])); Y=lambda x:y+(y1-y)*(x-x0)/(x1-x0); w=(x1-x0)/n
    for j in range(n):
        a,b=x0+j*w,x0+(j+1)*w; col=c if j%2==0 else ((.92,.02,84) if st!=3 else (c[0]+.10,c[1]*.8,c[2])); dep=(13,9,16,11)[st]
        q(d,[(a,Y(a)),(b,Y(b)),(b,Y(b)+dep),*([((a+b)/2,Y(a)+dep+5)] if st in(0,3) else []),(a,Y(a)+dep)],lch(*col))
    d.line([(x0,Y(x0)),(x1,Y(x1))],fill=lch(min(.96,c[0]+.16),c[1]*.7,c[2]),width=2)
def awning(A,d,n,k,i,ground,posts=True):                  # 能走的棚顶 + 底下的架子
    a,b=A.N[n+'左'],A.N[n+'右']; [post(d,x,ground(x),y+4,4) for x,y in((a[0]+5,a[1]),(b[0]-9,b[1]))] if posts else None; cloth_roof(d,a[0],b[0],a[1],k,i,b[1])
def wood(d,x0,y0,x1,y1=None,leg=None):                    # 木板廊、木板台
    y1=y0 if y1 is None else y1; q(d,[(x0,y0),(x1,y1),(x1,y1+7),(x0,y0+7)],lch(.58,.055,54)); d.line([(x0,y0),(x1,y1)],fill=lch(.74,.055,62),width=2); n=int((x1-x0)/19)
    [rc(d,x0+(j+1)*19,y0+(y1-y0)*(j+1)/max(1,n)+2,x0+(j+1)*19+1,y0+(y1-y0)*(j+1)/max(1,n)+6,lch(.46,.05,48)) for j in range(n)]
    if leg: [post(d,x,leg,y0+7,5,(.50,.05,50)) for x in(x0+8,x1-13)]
def flight(d,a,b,c=(.72,.05,60),rise=9):                  # 台阶，下面透空
    if a[1]>b[1]: a,b=b,a
    n=max(2,round((b[1]-a[1])/rise)); dx=(b[0]-a[0])/n; dy=(b[1]-a[1])/n; q(d,[(a[0],a[1]+6),(b[0],b[1]+2),(b[0],b[1]-10 if 0 else b[1]+2),(a[0],a[1]+22)],lch(c[0]-.18,c[1],c[2]-10))
    for i in range(n): x0,x1=sorted((a[0]+dx*i,a[0]+dx*(i+1))); y=a[1]+dy*(i+1); rc(d,x0,y,x1,y+16,lch(c[0]-.09,c[1],c[2]-8)); rc(d,x0,y,x1,y+3,lch(c[0]+.10,c[1],c[2]+6))
def js(when='afternoon',back=True):
    import 集市布局 as M
    A=M.A; W,H=A.size; D,B,C=M.D,M.B,M.C; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); r=R(21); N=A.N
    # 桥洞后面的干河，一直往远处去
    q(d,[(960,690),(4660,690),(4660,1262),(960,1262)],lch(.88,.04,70)); q(d,rough([(960,800),(1700,860),(2300,900),(3300,900),(3900,860),(4660,790)],3,3)+[(4660,1262),(960,1262)],lch(.80,.05,62)); q(d,rough([(960,920),(1800,1010),(2800,1040),(3800,1000),(4660,900)],4,3)+[(4660,1262),(960,1262)],lch(.75,.055,58)); q(d,rough([(2500,1040),(2900,1040),(3300,1120),(2600,1180),(3000,1262),(2300,1262),(2420,1150)],5,3),lch(.84,.045,72))
    # 桥身
    G=Image.new('RGBA',im.size,(0,0,0,0)); b=ImageDraw.Draw(G); S_=(.70,.05,64); xs=list(range(930,4671,10)); q(b,[(x,D(x)) for x in xs]+[(4640,720),(4060,1250),(1560,1250),(960,720)],lch(*S_))
    for _ in range(760):
        x,y=r.uniform(940,4630),r.uniform(566,1240); 
        if y>D(x)+12 and y>D(min(4669,x+34))+12: rc(b,x,y,x+r.randint(14,36),y+r.randint(6,12),lch(S_[0]+r.choice([-.05,-.03,.03,.05]),S_[1],S_[2]))
    pr=[1520+i*510 for i in range(6)]
    for a,c in zip(pr,pr[1:]):
        x0,x1=a+44,c-44; Rr=(x1-x0)/2; m=(x0+x1)/2; t=max(D(x0),D(x1))+62; cy=t+Rr; b.ellipse([m-Rr-15,cy-Rr-15,m+Rr+15,cy+Rr],fill=lch(.82,.045,72)); b.ellipse([m-Rr,cy-Rr,m+Rr,cy+Rr],fill=(0,0,0,0)); rc(b,x0,cy,x1,1262,(0,0,0,0))
    for x0,x1 in((1240,1476),(4114,4364)): m=(x0+x1)/2; b.ellipse([x0-12,846,x1+12,846+260],fill=lch(.82,.045,72)); b.ellipse([x0,858,x1,858+236],fill=(0,0,0,0)); rc(b,x0,976,x1,1262,(0,0,0,0))
    for p in pr: rc(b,p-44,730,p-38,1250,lch(.79,.045,70)); rc(b,p+36,730,p+44,1250,lch(.59,.05,54)); rc(b,p-50,1196,p+50,1256,lch(.62,.05,56)); rc(b,p-50,1196,p+50,1200,lch(.80,.045,70))
    im.alpha_composite(G); d=ImageDraw.Draw(im)
    # 两岸和河床的土
    earth(d,[(x,D(x)) for x in range(0,931,6)]+[(930+(1290-930)*i/50,687+(985-687)*i/50) for i in range(1,51)]+[(1290+(1560-1290)*i/40,985+(1240-985)*i/40) for i in range(1,41)]+[(x,B(x)) for x in range(1566,4060,6)]+[(4060+(4400-4060)*i/50,1240-(1240-985)*i/50) for i in range(51)]+[(4400+(4670-4400)*i/40,985-(985-686)*i/40) for i in range(1,41)]+[(x,D(x)) for x in range(4676,W+1,6)],W,H,(.66,.075,48),23,(.84,.06,66))
    d.line([(x,D(x)+3) for x in xs],fill=lch(.85,.045,74),width=8); d.line([(x,D(x)+8) for x in xs],fill=lch(.58,.05,54),width=2)
    # 水窖、菜窖
    cave(d,[(2150,1486),(2150,1400),(2230,1372),(2640,1362),(3060,1376),(3140,1402),(3130,1484),(2640,1476)],(.36,.03,200),5,[(x,C(x)) for x in range(2172,3131,20)]); [rc(d,x,max(1484-(1484-1256)*(x-3130)/270-78,B(x)-1),x+3,1484-(1484-1256)*(x-3130)/270,lch(.40,.035,60)) for x in range(3130,3400,3)]; [rc(d,x-13,B(x)-2,x+13,1380,lch(.36,.03,200)) for x in(2250,2700)]; q(d,[(2420,1481),(2980,1481),(2940,1506),(2460,1506)],lch(.46,.05,200)); d.line([(2430,1482),(2970,1482)],fill=lch(.74,.05,190),width=2)
    cave(d,[(5182,862),(5182,800),(5210,778),(5500,778),(5530,800),(5530,862)],(.42,.04,60),6,[(5190,862),(5520,862)]); rc(d,5337,D(5350)-2,5363,782,lch(.42,.04,60))
    # 后面的木廊、台子
    for p in A.P:
        if p['tag'] in('桥洞','河坡') or p['a'] in('驴坡脚','水窖坡顶'):
            u,v=p['pts'][0],p['pts'][-1]
            if p['kind']=='platform' and v[1]!=820: wood(d,min(u,v)[0],min(u,v)[1],max(u,v)[0],max(u,v)[1])
            if p['kind']=='stairs': (Q.steps(d,u,v,24) if p['tag']=='河坡' or p['a'] in('驴坡脚','水窖坡顶') else flight(d,u,v))
    for x,y in((1600,930),(1720,930),(1880,930),(2200,930),(2470,860),(2700,900),(2790,900),(3000,900),(3200,942),(3330,942),(3450,942),(3650,962),(3950,962),(4090,962),(4200,966)): post(d,x,B(x) if x<4060 else 1240-(x-4060)*.75,y+7,6,(.52,.05,52))
    for a,y,z in((1384,784,'一'),(1498,784,''),(3138,692,''),(3284,692,''),(3408,792,''),(3520,792,''),(2908,738,''),(3056,738,'')): rc(d,a,D(a)+6,a+1,y,lch(.42,.03,50))      # 吊绳
    for x0,x1,y in((2000,2120,1100),(2500,2624,1080),(2796,2904,1070),(3556,3696,1100)): [post(d,x,B(x),y+7,7,(.50,.05,50)) for x in(x0+10,x1-18)]
    # 桥洞里的屋
    def cut_(id,wl,roof='flat',tl=None,rr=0):
        z=next(r_ for r_ in A.rooms if r_['id']==id); hut(d,z['x'],round(z['foot'])+1,z['w'],z['h'],rr,roof,wl,tl,z['f'],True); [ladder(d,lx,bt,t) for _,lx,t,bt in z['ladders']]; dx=z['x']+z['door']; q(d,[(dx,z['foot']),(dx,z['foot']-52),(dx+8,z['foot']-58),(dx+20,z['foot']-58),(dx+28,z['foot']-52),(dx+28,z['foot'])],lch(.27,.03,30)); return z
    cut_('xin','mu','shed','ochre',14); window(d,1604,738,40,24); cut_('yao','hui','shed','red',26); [q(d,[(2630+k*13,816),(2636+k*13,816),(2633+k*13,834)],lch(.56,.08,120)) for k in range(6)]; bed(d,2790-26,900,44,(.90,.02,80))
    cut_('cha','mu','flat'); wood(d,3616,820,4000,820); [window(d,a,846,22,26) for a in(3654,3696,3790,3840)]; bed(d,3846,897,40,(.70,.08,60)); cut_('bie','zhuan','shed','grey',12); bed(d,3284-14,1249,36,(.60,.05,60))
    # 桥上的屋（正面）
    HS=dict(tang=('tu',None,(.60,.10,30),((60,52),(104,52))),bu=('hui',None,(.56,.07,190),((14,52),(56,52),(16,112),(58,112),(100,112))),guan=('tu','ochre',(.54,.07,50),((56,50),(94,50),(60,86))),gu=('mu',None,(.50,.06,36),((10,112),(46,112),(10,52))),zhan=('mu','red',(.58,.07,60),((14,52),(96,52),(14,108),(56,108),(100,108))),cai=('tu',None,(.56,.06,56),()),liang2=('zhuan','grey',(.50,.05,48),((62,52),(118,52),(20,110),(66,110),(116,110))))
    for z in A.rooms:
        if z['id'] in HS:
            wl,tl,dc,win=HS[z['id']]; rr=0 if not tl else 18; y=round(z['foot'])+3; hut(d,z['x'],y,z['w'],z['h']-rr+3,rr,'front' if tl else 'flat',wl,tl,z['f'],False,dc=dc,dx=z['door'],win=win)
    rc(d,1450,584-26,1466,D(1455),lch(.66,.10,20)) if 0 else None; y=round(D(3650)); rc(d,3596,y-60,3684,y-2,lch(.33,.035,40)); cloth_roof(d,3590,3690,y-66,4,2)
    [q(d,[(1772+k*42,470),(1796+k*42,470),(1796+k*42,470+58+k*9),(1772+k*42,470+58+k*9)],lch(*K_[(k*2)%7])) for k in range(3)]; rc(d,3925,462+8,3950,474,lch(.50,.05,48)); rc(d,3944,474,3945,540,lch(.42,.03,50)); P.prop(d,dict(id='',kind='sack',x=3945,y=566,w=22,h=26,at=''),1); post(d,3404,442,392,9,(.52,.03,50)); q(d,[(3400,394),(3396,380),(3410,376),(3416,392)],lch(.46,.03,50))
    # 鼓楼
    x=2700; y=round(D(2800))+3; q(d,[(x,y),(x+12,212),(x+188,212),(x+200,y)],lch(.66,.07,46)); q(d,[(x,y),(x+12,212),(x+46,212),(x+40,y)],lch(.75,.065,56)); q(d,[(x+160,y),(x+158,212),(x+188,212),(x+200,y)],lch(.55,.07,38)); P.patch(d,x+20,230,x+170,y-70,(.66,.07,46),5,40,.04); q(d,[(x+64,y),(x+64,y-60),(x+100,y-92),(x+136,y-60),(x+136,y)],lch(.34,.04,40)); [rc(d,x+a,b_,x+a+16,b_+26,lch(.34,.04,40)) for a in(52,92,132) for b_ in(300,390)]
    rc(d,2688,204,2914,213,lch(.78,.05,68)); [post(d,x+a,206,136,7) for a in(4,64,130,190)]; q(d,[(x-26,138),(x+100,84),(x+226,138)],lch(.60,.13,32)); q(d,[(x-26,138),(x+100,84),(x+92,138)],lch(.69,.12,40)); d.ellipse([x+76,146,x+124,198],fill=lch(.56,.13,30)); d.ellipse([x+84,154,x+116,190],fill=lch(.88,.04,80)); wood(d,2646,396,2742); wood(d,2874,362,2962)
    Pn=[(2914+(3288-2914)*i/22,204+(442-204)*i/22) for i in range(23)]; d.line(Pn,fill=lch(.45,.03,50),width=3); [q(d,[(a,b_),(a+13,b_+8),(a+3,b_+20)],lch(*K_[k%7])) for k,(a,b_) in enumerate(Pn[1:-1])]
    # 棚、架子
    for i,(n,k) in enumerate((('车棚顶',5),('水铺檐',2),('桥头棚',1),('皮货棚',5),('陶碗棚',3),('条纹棚',0),('干果棚',4),('草席棚',1),('花布棚',2),('卖伞的棚',6),('灯笼棚',0),('烤饼棚',1),('旧帽子棚',5),('小板车棚',4),('仓棚顶',6))): awning(A,d,n,k,i,D)
    for n in('牌坊梁','晾布架','台阶口横梁','望台'): u,v=N[n+'左'],N[n+'右']; wood(d,u[0],u[1],v[0]); [post(d,x_,D(x_) if n!='望台' else 462,u[1]+6,6) for x_ in(u[0]+4,v[0]-10)]
    [rc(d,1938+k*20,494,1954+k*20,494+54+(k%3)*8,lch(*K_[(k*3+1)%7])) for k in range(5)]; q(d,[(780,542),(840,542),(840,566),(780,566)],lch(.80,.06,80)); post(d,3826,346,300,3); q(d,[(3829,300),(3858,306),(3829,314)],lch(.62,.14,30))
    for x0,x1,y,g in((2288,2340,543,D),(3076,3154,532,D)): 
        n=round((g(x0)-y)/20)+0 or 1; [basket(d,x0+13+c*26,y+20*(k+1)+1,25,20) for k in range(2) for c in range(int((x1-x0)/26))]
    [basket(d,3252+k*20,D(3252)-0-34*j,20,34) for k in range(2) for j in range(3)]; rc(d,3240,474,3288,478,lch(.64,.05,58))
    q(d,[(5140,D(5150)),(5150,632),(5228,632),(5240,D(5230))],lch(.80,.10,84)); rc(d,5262,664,5330,670,lch(.58,.05,52)); [d.ellipse([a,674,a+26,700],outline=lch(.46,.05,48),width=4) for a in(5268,5300)]
    # 河床的棚、草料、破车
    wood(d,1652,1168,1812,leg=1249); rc(d,1656,1175,1808,1182,lch(.80,.09,84)); q(d,[(1592,1246),(1594,1206),(1642,1206),(1644,1247)],lch(.80,.10,84)); ox(d,1760,B(1760),1); ox(d,1860,B(1860),-1); [sheep(d,a,B(a),f) for a,f in((2010,1),(2050,-1),(2090,1))]; wood(d,3560,1216,3640); [d.ellipse([a,1218,a+32,1250],outline=lch(.46,.05,48),width=5) for a in(3564,3604)]
    q(d,[(2168,1246),(2174,1234),(2188,1234),(2192,1218),(2197,1218),(2196,1238),(2208,1240),(2200,1254),(2178,1256)],lch(.94,.01,85))
    for x_ in(2250,2700): [rc(d,x_-24+k*36,B(x_)-22,x_-12+k*36,B(x_),lch(.72,.05,62)) for k in(0,1)]
    # 摊子的矮架子（没有能走的顶的）
    for i,s in enumerate(M.SHOP):
        if when in s['open'] and s['h'] and not s['walk']:
            g=B if s['layer']=='河床' else D if s['layer']=='桥面' else {'剃头':lambda x:968,'挂铺糖水':lambda x:784,'木廊里的面':lambda x:930,'补鞋的':lambda x:942,'挂铺鸟笼':lambda x:792,'缝补':lambda x:965}[s['id']]
            y=g(s['x']+s['w']/2); [post(d,a,y,y-s['h'],3) for a in(s['x']+3,s['x']+s['w']-6)]; cloth_roof(d,s['x'],s['x']+s['w'],y-s['h'],i*3+1,i)
    for p in A.P:
        if p['kind']=='ladder': ladder(d,p['pts'][0][0],max(p['pts'][0][1],p['pts'][1][1]),min(p['pts'][0][1],p['pts'][1][1]))
    z={t['id'] for t in A.rooms if t['id'] in HS}
    for i,p in enumerate(A.props):
        if p['at'] not in z: P.prop(d,dict(id=p['id'],kind=p['kind'],x=p['x'],y=round(p['foot'])+1,w=p['w'],h=p['h'],at=''),i)
    # 路人按人流画
    for k in M.FLOW:
        n=k['crowd'][when]; a,b_=k['from_']-7200,k['to']-7200; g={'桥面':D,'河床':B}.get(k['layer'])
        if not n: continue
        x_=a+20
        while x_<b_-10:
            st=(200,96,46,30)[n-1]; x_+=r.uniform(.5,1.4)*st
            if x_>b_-10: break
            if g: y=g(x_)
            else: c=[at_(p['pts'],x_) for p in A.P if p['tag']=='桥洞' and p['kind']=='platform' and at_(p['pts'],x_) is not None]; y=max(c) if c else None
            if y is None or any(abs(o['x']-x_)<26 for o in M.PO for o in o['posts'] if when in o['when'] and g is D): continue
            F_(d,x_,y+1,r.choice([-1,1]),r.choice(['stand','stand','stand','bend'] if '坐' not in k['way'] else ['sit','stand']),(r.uniform(.56,.84),r.uniform(.04,.10),r.choice([30,45,60,85,130,190])),r.choice('bgr'),r.choice([None,None,(.86,.05,84),(.60,.07,60)]))
    keep=A.people; A.people=[dict(m,day=[t for t in m['day'] if t.get('house') not in z]) for m in keep]; day_(A,when,d); A.people=keep
    # 警察、旗、扣东西的桌子
    for x_,h in M.FLAGS: post(d,x_,D(x_),D(x_)-h,4,(.60,.02,280)); y=D(x_)-h; q(d,[(x_+4,y),(x_+32,y),(x_+32,y+22),(x_+18,y+14),(x_+4,y+22)],lch(*COP)); rc(d,x_+4,y,x_+32,y+2,lch(*WHT))
    t=M.TABLE; table(d,t['x']-t['w']/2,t['foot']+1,t['w'],t['h']); [jar(d,t['x']-9+k*9,t['foot']-t['h']+1,8,11,k) for k in range(3)]
    A.police_local=[(s_['x']+(34 if o['id'].endswith('甲') else 0),s_['y']) for o in M.PO for s_ in o['posts'][:1]]
    for o in M.PO:
        for s_ in o['posts']:
            if when in s_['when']: x_=s_['x']+(34 if o['id'].endswith('甲') else 0); bench(d,x_-9,D(x_)+1,18) if s_['act']=='sit' else None; cop(d,x_,D(x_)+1,s_['facing'],s_['act'] if s_['act']!='walk' else 'stand')
    if not back: return A,im
    bg=sky(W,H,690); bg.alpha_composite(im); return A,bg
def js_():
    import 集市布局 as M
    A,im=js(); A.extra['police']=M.police(A); A.build([])
    lab=[('← 陶瓦镇，赶集路',110,560,(6,700)),('被抓了，在这儿放下来',150,790,(150,702)),('停牛车的棚。\n爬上去，一直能走棚顶',370,480,(300,592)),('卖水的',610,470,(610,566)),('桥头牌坊',800,440,(800,534)),('大坡，一直下到河床',900,900,(1110,836)),('查人的坐着盖章，\n扣下的东西在他手边的桌上',1130,420,(1131,636)),('剃头的',1180,1060,(1400,950)),('挂在桥外面的糖水铺',1200,760,(1390,770)),
      ('糖嫂家，也是铺子',1520,410,(1530,560)),('摊一：卖罐子的',1690,350,(1690,590)),('布庄',1830,390,(1830,470)),('摊二：卖布的',2010,410,(2006,570)),('大台阶，两折下到河床',2260,650,(2250,706)),('写信的，睡在里面',1640,660,(1650,740)),('木廊，本地人走这儿',1700,1010,(1700,934)),('牲口市。\n棚顶能上',1690,1330,(1730,1170)),('没人要的鹅',2060,1330,(2186,1240)),('水井，下去是水窖',2300,1130,(2250,1240)),('桥墩边的台子',2120,1170,(2060,1104)),
      ('罐子铺',2510,400,(2510,480)),('敲鼓的家，\n全集市最窄',2560,300,(2640,440)),('鼓楼顶，全集市最高，\n在镇子的瓜棚上就看得见',2550,110,(2700,200)),('郎中的药铺',2690,770,(2700,850)),('晒药的台子',2740,1140,(2830,1070)),
      ('拉旗的绳子，能在上面走',3180,230,(3090,316)),('查人的站着，\n专看鼓楼底下',2990,400,(2806,530)),('下货的台子',2980,820,(2980,742)),('赶集客栈',3370,350,(3370,450)),('挂在桥外面的两层铺子',3300,850,(3440,790)),('驴走的长坡',3390,1130,(3300,1106)),('老瘪的棚，睡这儿',3150,1330,(3260,1240)),('旧货滩',3750,1330,(3750,1240)),('水窖：凉，没人。\n一直有滴水声',2620,1550,(2660,1440)),('↑ 暗渠，窖水路',2290,1550,(2176,1484)),('水窖的坡',3360,1420,(3270,1366)),
      ('摊三：卖菜的',3640,420,(3690,570)),('粮行。上面有个望台',3860,240,(3850,346)),('下茶馆的宽台阶',4120,740,(3920,690)),('茶馆屋顶，能坐',3560,730,(3680,810)),('茶馆，两层，\n说书的在楼上',3780,1010,(3790,930)),('缝补的',4270,1050,(4270,960)),('棚顶到这儿下来',4260,480,(4250,578)),('收了摊的在这儿等牛车',4900,480,(4940,596)),('菜窖',5350,940,(5350,850)),('拦着，通地坑村',5460,560,(5590,700))]
    sheet(A,im,'集市，下午，最挤的时候','5600×1640 像素，12 屏宽、6 屏高；方框是一屏。色块只定位置和大小，不是正式美术。紫色只有警察和他们的旗子用。',lab,'08_集市.png',frame=(1700,560),s=1.4,over=400); lines(A,im,'集市.json 里能走的线','09_集市_能走的线.png',s=1.4,over=400)
# ================================================================= 赶集路
def gj_():
    import 集市布局 as M
    A=M.K; W,H=A.size; S=M.Rr; N=A.N; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=lch(.74,.05,48); q(d,[(1066,330),(1072,262),(1104,262),(1110,330)],f); q(d,[(1060,262),(1088,240),(1116,262)],lch(.70,.07,36)); q(d,rough([(860,345),(980,328),(1200,322),(1200,380),(860,380)],2,2),lch(.80,.04,60))     # 很远的鼓楼和桥
    earth(d,[(x,S(min(max(x,4),1196))) for x in range(0,W+1,6)],W,H,(.62,.08,40),17,(.82,.07,58))
    for a,b in((20,460),(810,1190)): [d.line([(x,S(max(4,x))+4+k),(x+9,S(x+9)+4+k)],fill=lch(.56,.075,40),width=2) for k in(0,7) for x in range(a,b,14)]     # 车辙
    [d.ellipse([x,S(x)+4,x+11+x%7,S(x)+9],fill=lch(.74,.04,60)) for x in range(556,740,23)]
    a,b=N['旧门板左'],N['旧门板右']; wood(d,a[0],a[1],b[0]); [rc(d,x,a[1]-1,x+3,a[1]+7,lch(.40,.05,46)) for x in range(int(a[0])+84,int(b[0])-20,84)]
    a,b=N['翻了的车左'],N['翻了的车右']; g=S(257); q(d,[(a[0]-6,a[1]),(b[0]+4,b[1]),(b[0]-4,g),(a[0]+6,g)],lch(.58,.06,52)); rc(d,a[0]-6,a[1],b[0]+4,a[1]+4,lch(.74,.055,62)); [rc(d,x,a[1]+6,x+2,g,lch(.46,.05,48)) for x in range(int(a[0])+16,int(b[0]),18)]
    a,b=N['车轮上左'],N['车轮上右']; m=(a[0]+b[0])/2; g=S(m); R_=(g-a[1])/2; c=(m,a[1]+R_); d.ellipse([m-R_,a[1],m+R_,g],outline=lch(.50,.06,48),width=6); [d.line([(c[0]-R_*.85*math.cos(t),c[1]-R_*.85*math.sin(t)),(c[0]+R_*.85*math.cos(t),c[1]+R_*.85*math.sin(t))],fill=lch(.55,.06,50),width=3) for t in(0,1.05,2.1)]
    a,b=N['歇脚石左'],N['歇脚石右']; q(d,[(a[0],a[1]),(b[0],b[1]),(b[0]+12,S(b[0])+4),(a[0]-14,S(a[0])+4)],lch(.66,.06,44)); q(d,[(a[0],a[1]),(b[0],b[1]),(b[0]+3,b[1]+6),(a[0]-4,a[1]+6)],lch(.82,.06,60))
    props_(A,d); ox(d,120,S(120),1); [F_(d,x,S(x)+1,1,'stand',c,h,None) for x,c,h in((60,(.62,.14,30),'b'),(1140,(.66,.10,130),'g'))]
    bg=sky(W,H,330); bg.alpha_composite(im)
    lab=[('← 陶瓦镇，瓜地东边',130,250,(6,366)),('翻了的牛车，能站上去',250,170,(257,326)),('车轮，再高一截',400,230,(322,294)),('路上一直有人掉东西，\n罐、瓦、麻袋、瓜、木箱，都能变',900,110,(910,328)),('旧门板搭在沟上，\n按 ↓ 落进沟里',640,250,(640,370)),('干水沟，里面有个破缸',640,510,(650,420)),('歇脚石，能站',990,220,(1000,316)),('很远的鼓楼和桥。\n越往右走越大',1120,150,(1088,238)),('集市西桥头 →',1100,480,(1194,370))]
    sheet(A,bg,'赶集路，早上','1200×620 像素，2 屏半宽。没有警察，没有人住。色块只定位置和大小，不是正式美术。',lab,'10_赶集路.png',rows=1,s=2,frame=(420,190))
if __name__=='__main__':
    w=sys.argv[1:] or ['暗渠','集市','赶集路']
    if '暗渠' in w: aq_()
    if '集市' in w: js_()
    if '赶集路' in w: gj_()
    print('标签问题',O.BAD[0])
