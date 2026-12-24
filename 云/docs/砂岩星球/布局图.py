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
def sheet(A,im,title,sub,labels,file,rows=2,s=1.6,frame=None,head=170,size=26):
    W,H=A.size; w=W/rows; hh=round(H*s); gap=84; out=Image.new('RGB',(round(w*s),head+(hh+gap)*rows),PAPER)
    for i in range(rows): out.paste(im.crop((round(w*i),0,round(w*(i+1)),H)).resize((round(w*s),hh),0 if s==int(s) else 1).convert('RGB'),(0,head+i*(hh+gap)))
    L=Lab(out); L.d.text((24,24),title,font=F(46),fill=INK); L.d.text((24,96),sub,font=F(27,False),fill=DIM)
    for i in range(1,rows): L.d.text((24,head+i*(hh+gap)-60),'接着往右',font=F(30),fill=INK)
    def T(x,y,i): return ((x-w*i)*s,head+i*(hh+gap)+y*s)
    if frame: i=int(frame[0]//w); a,b=T(*frame,i),T(frame[0]+480,frame[1]+270,i); L.d.rectangle([*a,*b],outline=INK,width=4); L.d.rectangle([a[0]+4,a[1]+4,b[0]-4,b[1]-4],outline=PAPER,width=2)
    for t,x,y,to in labels: i=min(rows-1,int((to or (x,y))[0]//w)); L.put(t,*T(x,y,i),T(*to,i) if to else None,size)
    out.save(HERE+'/'+file)
def lines(A,im,title,file,rows=2,s=1.6,head=130):
    W,H=A.size; w=W/rows; hh=round(H*s); b=im.convert('RGB'); b=Image.blend(b,Image.new('RGB',b.size,PAPER),.5); out=Image.new('RGB',(round(w*s),head+(hh+30)*rows),PAPER); d=ImageDraw.Draw(out); d.text((24,24),title,font=F(46),fill=INK); x=1100
    for k,t in(('walk','地面和台阶'),('platform','能从下面跳上去、按 ↓ 落下来'),('ladder','梯子')): d.line([(x,54),(x+60,54)],fill=LINE[k],width=9); d.text((x+74,36),t,font=F(28),fill=INK); x+=110+d.textlength(t,font=F(28))+24
    for c,t in(((200,30,60),'能变的'),((60,70,170),'人（早中晚都标）'),((250,190,40),'路口'),((150,60,200),'警察')): d.rectangle([x,38,x+40,70],outline=c,width=4); d.text((x+52,36),t,font=F(28),fill=INK); x+=76+d.textlength(t,font=F(28))+16
    for i in range(rows):
        g=b.crop((round(w*i),0,round(w*(i+1)),H)).resize((round(w*s),hh),0); e=ImageDraw.Draw(g); T=lambda x,y:((x-w*i)*s,y*s)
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
def aq(when='noon'):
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
    bg=sky(W,H,430); bg.alpha_composite(im); return A,bg
def aq_():
    A,im=aq(); A.build([]); 
    lab=[('↑ 陶瓦镇 车马店\n渠上路',130,280,(24,432)),('井口堆着淘上来的泥，\n一个个小土包',520,240,(430,410)),('短井，有梯子',850,300,(900,404)),('大缸：烧好了搬不动，\n缸掌柜在里面卖茶',1130,150,(1420,400)),('外面的架子，一直爬到缸沿',1880,200,(1660,300)),('缸沿，全暗渠最高的地方，\n看得见镇子的烟和鼓楼',1450,14,(1500,128)),('摇绳的辘轳',2210,280,(2300,362)),
     ('↑ 陶瓦镇 沟里\n水路',130,930,(24,842)),('渠尾，坐木盆到这儿',470,930,(560,840)),('灯洞：小渠藏的灯。\n爬梯子半路拐进去',690,590,(890,620)),('旧渠，干的，\n地板缝里看得见水',1480,520,(1700,640)),('旧渠塌了，变成坡',1290,700,(1450,740)),('淘渠人家：一家三口。\n楼上睡觉，楼下吃饭',2140,560,(2110,690)),('深井，三层都通',2330,480,(2300,560)),('↑ 集市 水窖\n窖水路，要等集市',1090,1040,(1012,990)),('越往左，水声越小，\n头顶的脚步声越多',1560,1040,(1400,960)),
     ('歇脚屋，屋檐能走',2480,240,(2490,350)),('晾泥的架子',2740,300,(2630,384)),('歇脚井，三层都通',2920,240,(2800,392)),('塌井：上面两块跳板，\n下面是坑，随你走',3790,240,(3860,424)),('按 ↓ 从跳板落下去',4000,330,(3960,424)),('拦着，通凉沟',4650,300,(4770,430)),('只漏光的井，没有梯子',3390,240,(3390,390)),('小水坎，\n全暗渠水声最大',2560,930,(2590,812)),('岔渠：水分两股',3080,650,(3100,780)),('拦着，通地坑村',3180,1030,(3262,952)),('黑水塘：一池白鱼，不怕人',3630,990,(3630,906)),('塌井的坡，一直下到水边',4480,560,(4180,680)),('渠头，在这儿上木盆',4480,900,(4500,764)),('拦着，通凉沟',4680,650,(4774,748))]
    sheet(A,im,'暗渠，晌午','4800×1120 像素，10 屏宽、4 屏高；方框是一屏。色块只定位置和大小，不是正式美术。底下除了井口下来的光，正式画的时候要更暗。',lab,'06_暗渠.png',frame=(1840,570)); lines(A,im,'暗渠.json 里能走的线','07_暗渠_能走的线.png')
if __name__=='__main__':
    w=sys.argv[1:] or ['暗渠','集市']
    if '暗渠' in w: aq_()
    if '集市' in w: js_()
    print('标签问题',O.BAD[0])
