# 第六版草图： "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B 第六版图.py → 第六版_整颗星球.png、第六版_和第五版比.png
import sys,math,importlib
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
import 画 as P, 画大区 as A, 布局图 as B, 星球 as S, 出整图 as E
V=importlib.import_module('第六版')
from 出图 import F,INK,PAPER,DIM
from 画 import lch,q,rc,rough,R,ladder,stairs,jar,tiles,rack,ox
from 画大区 import earth,cave,tube,steps,rope,bridge,post,F_,tuft,hut,pile
BLK=(.25,.012,265); A.COP=B.COP=BLK; WHT=(.95,.01,260)
def new(r): v=V.REG[r]; im=Image.new('RGBA',(v['w'],v['h']),(0,0,0,0)); return im,ImageDraw.Draw(im),v
def top(r,a=0,b=None): return [(x,V.Y(x,V.REG[r]['ground'])) for x in range(a,(b or V.REG[r]['w'])+1,10)]
def mark(d,x,y,s,c=WHT): d.rectangle([x,y,x+s,y+s],outline=lch(*c),width=max(3,int(s*.12))); rc(d,x+s*.28,y+s*.44,x+s*.72,y+s*.58,lch(*c))     # 他们的记号：白方格里一小横
def guard(d,x,y): rc(d,x-9,y-48,x+9,y,lch(.17,.01,265)); rc(d,x-8,y-62,x+8,y-48,lch(.17,.01,265)); rc(d,x-6,y-57,x+6,y-54,lch(*WHT))
def ground(im,r,m,edge,seed): v=V.REG[r]; earth(ImageDraw.Draw(im),top(r),v['w'],v['h'],m,seed,edge)
def lc():
    im,d,v=new('lc'); r=R(61); g=lambda x:V.Y(x,v['ground']); W=['tu','hui','tu','shi','hui']; T=['ochre','grey','ochre','grey','ochre']
    k=0
    for x,b,w,h in((980,960,150,190),(1160,960,120,250),(1700,960,190,230),(2060,770,170,220),(2560,770,150,260),(2740,770,190,190),(3020,600,150,190),(3720,600,200,240),(3960,640,150,170),(620,1130,180,170),(4180,700,170,150)): hut(d,x,b+90,w,h,30,'flat',W[(k+2)%5],T[(k+1)%5],1,win=((w-40,h-30),(w-40,h-90)) if h>180 else ((w-40,h-30),)); k+=1       # 后一排，后巷从它们门前过
    q(d,[(3380,672),(3410,250),(3590,250),(3620,672)],lch(.76,.05,66)); q(d,[(3380,672),(3410,250),(3450,250),(3430,672)],lch(.85,.045,74)); [rc(d,a,268,a+14,350,lch(.36,.04,50)) for a in range(3424,3580,28)]; rc(d,3396,236,3604,252,lch(.62,.06,56)); [rc(d,3470+(i%2)*40,420+i*50,3490+(i%2)*40,444+i*50,lch(.36,.04,50)) for i in range(4)]
    ground(im,'lc',(.66,.085,58),(.84,.07,72),63); d=ImageDraw.Draw(im)
    for x,w,h in((40,130,120),(230,150,170),(760,120,140)): hut(d,x,1202,w,h,34,'flat',W[k%5],T[k%5],1,win=((w-40,60),)); k+=1
    for x,w,h in((1040,170,130),(1230,130,200),(1380,200,140),(1600,140,210),(1760,120,150)): hut(d,x,1032,w,h,32,'flat',W[k%5],T[k%5],1,win=((w-40,60),(w-40,h-34)) if h>170 else ((w-40,60),)); k+=1
    for x,w,h in((2040,150,110),(2210,210,170),(2450,130,130),(2600,160,220),(2780,90,120)): hut(d,x,852,w,h,30,'flat',W[k%5],T[k%5],1,win=((w-40,60),)); k+=1
    for x,w,h in((3010,150,150),(3180,170,210),(3660,180,170),(3860,130,230),(4000,90,120)): hut(d,x,672,w,h,30,'flat',W[k%5],T[k%5],1,win=((w-40,60),)); k+=1
    for x0,y0,x1,y1 in((900,1200,1010,1030),(1900,1030,2010,850),(2880,850,2990,670)): stairs(d,x0,y0,x1,y1,12)
    rc(d,1880,734,2230,746,lch(.56,.06,54)); rc(d,1880,690,2230,734,lch(.70,.06,60)); [rc(d,a,700,a+24,724,lch(.34,.04,50)) for a in range(1900,2210,44)]; rc(d,1870,680,2240,690,lch(.55,.10,36))      # 过街廊
    C=(.40,.045,48); tube(d,[(1000,1200),(2200,1190),(3900,1185),(4500,1100),(4700,912)],100,(.44,.05,50),3); [awn_(d,a,1186) for a in range(1300,4000,300)]
    cave(d,[(2860,1450),(2860,1330),(3000,1290),(3900,1290),(4040,1340),(4040,1460)],C,5,[(2860,1449),(4040,1459)]); [jar(d,a,1450,26,34,i%4) for i,a in enumerate(range(2940,3980,70))]; tube(d,[(560,1200),(560,1420),(1700,1450),(2900,1440)],62,C,6); tube(d,[(2360,870),(2360,1180),(2700,1300),(2900,1430)],56,C,7); tube(d,[(4000,1450),(4300,1450),(4600,1380),(4800,1160)],60,C,8); tube(d,[(6420,1150),(6380,1420),(5600,1560),(4300,1540),(3900,1440)],60,C,9); tube(d,[(3560,700),(3560,1430)],50,C,10)
    for x0,x1,y in((4790,5230,1160),(5430,5960,1190),(6190,6640,1150)): rc(d,x0,g((x0+x1)/2)-2,x1,y,lch(.78,.055,68)); rc(d,x0,y,x1,y+6,lch(.86,.05,74)); [rc(d,a,y-70,a+34,y,lch(.40,.045,46)) for a in range(x0+30,x1-40,110)]
    P.tree(d,5760,1190,2.1); stairs(d,5100,1160,5230,906,16); stairs(d,6480,1150,6640,906,16); tube(d,[(5230,1160),(5440,1190)],60,C,11); tube(d,[(5950,1190),(6200,1150)],60,C,12); ox(d,4960,1160,1); rc(d,6260,1080,6330,1120,lch(.32,.05,150))
    [d.line([(a,g(a)),(a+r.randint(-4,4),g(a)-r.randint(24,38))],fill=lch(.82,.10,84),width=3) for a in range(5000,7560,9) if not any(x0<a<x1 for x0,x1 in((4790,5230),(5430,5960),(6190,6640)))]
    rc(d,540,1172,584,1202,lch(.72,.03,70)); [F_(d,a,g(a),1 if i%2 else -1,'stand',A.COLS[i%6]) for i,a in enumerate((180,420,700,1100,1340,1660,2160,2500,3080,3300,3900))]; return im
def awn_(d,x,y): q(d,[(x,y-76),(x+110,y-76),(x+120,y-54),(x-10,y-54)],lch(*A.COLS[(x//100)%5])); rc(d,x+6,y-26,x+104,y,lch(.60,.05,54))
def cw():
    im,d,v=new('cw'); r=R(71); MT=(.66,.03,210); H=(.60,.075,42)
    # 大船骸：船头翘着，船尾埋在地里
    hull=[(3560,1040),(3700,820),(4300,640),(5200,360),(6000,120),(6420,70),(6740,190),(6680,330),(6300,520),(5500,860),(5000,1060),(4300,1300),(3600,1200)]
    q(d,rough(hull+[hull[0]],3,3,40),lch(*H)); q(d,[(3700,820),(4300,640),(5200,360),(6000,120),(6420,70),(6430,100),(6020,170),(5230,420),(4330,700),(3720,880)],lch(.72,.07,52)); q(d,[(6680,330),(6300,520),(5500,860),(5000,1060),(4900,1060),(5440,790),(6280,440),(6690,290)],lch(.47,.07,36))
    for i in range(15): a=3900+i*170; y=820-(a-3700)*.29; d.line([(a,y+20),(a+110,y+330)],fill=lch(.52,.07,38),width=7)
    for i,(x,y) in enumerate(((4180,900),(4460,960),(4560,740),(4850,860),(5020,640),(5260,760),(5380,520),(5680,580),(5780,380),(6100,360))): c,s_=math.cos(-.33),math.sin(-.33); w,h=(190,120) if i%2 else (150,100); q(d,[(x+u*c-t*s_,y+u*s_+t*c) for u,t in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))],lch(.32,.04,40))
    q(d,[(6330,130),(6560,150),(6600,240),(6380,230)],lch(.38,.05,210)); [q(d,[(3560+i*60,1010-i*22),(3585+i*60,1005-i*22),(3640+i*62,760-i*30),(3615+i*62,755-i*30)],lch(.44,.05,40)) for i in range(5)]
    ground(im,'cw',(.62,.055,50),(.80,.045,64),72); d=ImageDraw.Draw(im); [rc(d,x,1139,x+90,1146,lch(.76,.02,80)) for x in range(780,2200,110)]
    q(d,[(780,900),(820,700),(900,640),(1960,636),(2090,690),(2170,810),(2140,920),(2040,1020),(900,1026),(800,980)],lch(*MT)); q(d,[(820,700),(900,640),(1960,636),(2090,690),(2070,700),(910,690)],lch(.80,.025,200)); rc(d,1300,820,1640,940,lch(.36,.03,230)); [tiles(d,1330+i*70,940,50,40,'red',i) for i in range(4)]; [q(d,[(x-10,1020),(x+10,1020),(x+24,1140),(x+12,1140)],lch(.46,.03,230)) for x in(960,1300,1900)]; stairs(d,1120,1140,1300,942,14,(.72,.02,210))
    post(d,2300,1060,480,14,(.50,.03,230)); rc(d,2090,474,2640,488,lch(.60,.03,215)); d.line([(2560,488),(2560,800)],fill=lch(.45,.03,50),width=4); rc(d,2520,800,2600,860,lch(.64,.06,60))
    rc(d,2640,900,2960,1000,lch(*BLK)); mark(d,2700,920,56); [rc(d,2820+i*44,950,2856+i*44,1000,lch(.40,.02,265)) for i in range(3)]; guard(d,2620,1000); rail(d,2900,7000,900,1000)
    for i in range(6): A.awn(d,3220+i*40,3258+i*40,1000,90,(.62,.05,50)) if i%3==0 else rack(d,3240+i*50,1000,40,36,2,i)
    [F_(d,a,1000 if a>2400 else 1140,1,'stand',A.COLS[i%6]) for i,a in enumerate((700,1700,1760,3300,3480))]; [tuft(d,a,1000) for a in(60,300,520,3560)]; return im
def rail(d,x0,x1,y,g,car=True):
    rc(d,x0,y,x1,y+9,lch(.30,.015,265)); [rc(d,a,y+9,a+12,g,lch(.36,.015,265)) for a in range(x0+80,x1,300)]
    if car: [(rc(d,a,y-60,a+90,y-4,lch(.34,.02,265)),mark(d,a+30,y-48,28)) for a in range(x0+500,x1,1500)]
def gd():
    im,d,v=new('gd'); ground(im,'gd',(.62,.055,50),(.84,.02,75),73); d=ImageDraw.Draw(im); rail(d,0,2600,900,1000); [(rc(d,a,950,a+10,1000,lch(*BLK)),rc(d,a,950,a+10,962,lch(*WHT))) for a in range(200,2600,400)]; F_(d,700,1000,1,'stand',(.70,.09,60)); return im
def bg():
    im,d,v=new('bg'); r=R(81)
    ground(im,'bg',(.62,.055,50),(.78,.02,75),74); d=ImageDraw.Draw(im)
    rc(d,700,520,6000,2140,lch(*BLK)); rc(d,700,520,6000,540,lch(.44,.012,265)); rc(d,700,540,730,2140,lch(.34,.012,265)); rc(d,5970,540,6000,2140,lch(.19,.012,265))
    rc(d,5440,60,5470,760,lch(.24,.012,265)); rc(d,5530,60,5560,760,lch(.18,.012,265)); [d.line([(5455,a),(5545,a+50)],fill=lch(.30,.012,265),width=7) for a in range(80,740,60)]; rc(d,5380,150,5620,166,lch(.30,.012,265)); rc(d,5410,260,5590,274,lch(.30,.012,265)); rc(d,5490,20,5510,60,lch(*WHT))
    X0,Y0,cw_,ch=1500,620,300,150; gap={(3,2),(6,4),(8,1)}      # 格子墙：9 列 6 行，空着三格，别的格子才挪得动
    C=[(.66,.03,210),(.60,.13,35),(.74,.09,80),(.62,.08,190),(.70,.03,70),(.55,.06,40)]
    for j in range(6):
        for i in range(9):
            x,y=X0+i*cw_,Y0+j*ch
            if (i,j) in gap: rc(d,x,y,x+cw_-8,y+ch-8,lch(.12,.01,265)); continue
            op=r.random()<.34; rc(d,x,y,x+cw_-8,y+ch-8,lch(.33+.03*((i+j)%2),.014,265)); rc(d,x,y,x+cw_-8,y+5,lch(.46,.012,265))
            if op:
                rc(d,x+14,y+16,x+cw_-22,y+ch-14,lch(.50,.03,70)); c=r.choice(C); k=r.randrange(3)
                if k==0: [jar(d,x+44+n*44,y+ch-14,30,60+n%2*14,n%4) for n in range(5)]
                if k==1: q(d,[(x+30,y+90),(x+90,y+50),(x+210,y+46),(x+256,y+94),(x+210,y+126),(x+70,y+126)],lch(*c)); rc(d,x+180,y+62,x+214,y+84,lch(.36,.04,220))
                if k==2: [rc(d,x+30+n*74,y+60+n%2*20,x+90+n*74,y+ch-14,lch(*C[(n+i)%6])) for n in range(3)]
            else: rc(d,x+110,y+60,x+180,y+74,lch(.80,.01,265))
    rc(d,1440,572,4260,586,lch(.62,.02,265)); rc(d,2460,580,2490,930,lch(.62,.02,265)); rc(d,2420,900,2530,930,lch(.72,.02,265))       # 机械臂
    for x,w,c in((900,360,C[0]),(1340,300,C[1]),(1720,420,C[3]),(2240,260,C[2])): q(d,[(x,480),(x+w*.2,410),(x+w*.8,404),(x+w,470),(x+w*.8,520),(x+w*.15,520)],lch(*c)); rc(d,x+w*.6,424,x+w*.76,456,lch(.36,.04,220))
    rc(d,1100,1660,3400,2094,lch(.44,.02,250)); [rc(d,1160,1990-n*130,3340,2000-n*130,lch(.58,.02,265)) for n in range(2)]; [rc(d,1200+i*120,1950-(i%2)*130,1270+i*120,1990-(i%2)*130,lch(*C[i%6])) for i in range(17)]; rail(d,0,1300,1700,2100,False); rc(d,560,1640,650,1696,lch(.34,.02,265)); mark(d,590,1652,28)
    rc(d,4430,740,4500,2094,lch(.16,.01,265)); rc(d,4434,1300,4496,1400,lch(.62,.02,265)); rc(d,4560,1880,5520,2094,lch(.48,.02,70)); [rc(d,4600+i*130,2050,4690+i*130,2094,lch(.62,.03,60)) for i in range(6)]; rc(d,5060,1560,5840,1704,lch(.48,.02,250)); [rc(d,a,1560,a+8,1704,lch(.20,.01,265)) for a in range(5100,5840,26) if (a//130)%2]; rc(d,4540,640,5240,764,lch(.70,.03,80)); rc(d,4580,664,4800,724,lch(.86,.03,220))
    rc(d,1000,2440,6300,2564,lch(.22,.012,265)); rc(d,0,2470,1000,2560,lch(.22,.012,265)); rc(d,6300,2490,6400,2560,lch(.36,.03,190)); q(d,[(980,2440),(980,2564),(820,2502)],lch(.62,.02,265)); [ladder(d,x,2560,y,16,(.62,.02,265)) for x,y in((2700,2090),(5900,1700))]
    rc(d,60,1960,340,2100,lch(*BLK)); mark(d,150,1985,90); rc(d,480,1800,700,1816,lch(*BLK)); rc(d,6000,1930,6070,1990,lch(.16,.01,265)); pile(d,6010,6330,2100,70,(.55,.04,60),6)
    mark(d,820,760,440); [guard(d,a,2100) for a in(400,450,760)]+[guard(d,a,2092) for a in(1500,2200,3100,4700,4900,5100)]+[guard(d,a,522) for a in(3000,3500)]+[guard(d,5000,762)]; return im
def kl():
    im,d,v=new('kl'); r=R(91); ground(im,'kl',(.60,.09,36),(.76,.09,48),92); d=ImageDraw.Draw(im); g=lambda x:V.Y(x,v['ground'])
    for row,y in enumerate(range(660,1260,92)):
        for x in range(1240+row%2*56,3990,118):
            if g(x)+46<y and not 2470<x<2790: s=r.choice([26,32,38]); d.pieslice([x-s,y-s,x+s,y+s],180,360,fill=lch(.30,.05,36)); rc(d,x-s,y,x+s,y+22,lch(.30,.05,36)); d.arc([x-s-5,y-s-5,x+s+5,y+s+5],180,360,fill=lch(.72,.09,46),width=5)
    D_=(.33,.05,38); tube(d,[(1240,1220),(1560,1180),(1900,1080),(2100,1000),(2300,1120),(2600,1240)],80,D_,3); tube(d,[(2700,1236),(3000,1180),(3300,960),(3560,1040),(3860,1110)],80,D_,4); q(d,rough([(2440,540),(2500,900),(2400,1240),(2860,1240),(2760,900),(2790,530)],6,4),(0,0,0,0)); q(d,rough([(2440,540),(2500,900),(2400,1240),(2860,1240),(2760,900),(2790,530)],6,4),lch(.80,.07,52)); rc(d,2620,1240,2660,1700,lch(*D_)); ladder(d,2640,1700,1240,14)
    [jar(d,x,g(x)+r.randint(0,14),r.randint(20,46),r.randint(28,64),r.randrange(4)) for x in sorted(r.randint(60,1230) for _ in range(90))]; [jar(d,x,1244,r.randint(20,40),r.randint(28,54),r.randrange(4)) for x in range(2440,2840,34)]; P.smoke(im,3900,1050,2.4); F_(d,3930,g(3930),-1,'sit',(.70,.09,60)); return im
def rock(d,x,yt,yb,w,s,c=(.66,.085,40)):
    n=w*.46; L=[(x-w/2,yt),(x-w*.56,yt+(yb-yt)*.16),(x-n/2,yt+(yb-yt)*.42),(x-n*.44,yb-(yb-yt)*.2),(x-w*.36,yb+10),(x+w*.36,yb+10),(x+n*.44,yb-(yb-yt)*.2),(x+n/2,yt+(yb-yt)*.42),(x+w*.56,yt+(yb-yt)*.16),(x+w/2,yt)]; q(d,rough(L+[L[0]],s,4,24),lch(*c)); q(d,[L[0],L[1],L[2],L[3],L[4],(x-w*.16,yb),(x-n*.2,yt+(yb-yt)*.42),(x-w*.2,yt)],lch(c[0]+.08,c[1],c[2]+8))
    for k in(.1,.24,.6): y=yt+(yb-yt)*k; ww=w*.5 if k<.3 else n*.45; rc(d,x-ww,y,x+ww,y+6,lch(c[0]-.08,c[1],c[2]))
def sl():
    im,d,v=new('sl'); g=lambda x:V.Y(x,v['ground'])
    for x,y,w in((420,760,180),(980,860,150),(2300,900,170),(2700,700,220),(3860,520,300),(4500,560,360),(5200,480,260),(6000,640,320),(6620,820,200),(1360,980,110)): rock(d,x,y,g(x),w,x)
    x=3280; rock(d,x,420,g(x),560,5,(.70,.09,44)); d.ellipse([x-90,560,x+70,760],fill=(0,0,0,0)); d.arc([x-98,552,x+78,768],0,360,fill=lch(.84,.07,56),width=8)
    ground(im,'sl',(.68,.08,46),(.84,.07,60),96); d=ImageDraw.Draw(im)
    [d.line([(a,b),(a+l,b)],fill=lch(.97,.02,80),width=6) for a,b,l in((500,560,420),(1500,700,520),(1900,480,380),(3700,300,560),(4900,340,480),(5500,820,360),(4200,900,420))]; post(d,6000,640,430,10); q(d,[(6010,436),(6180,500),(6010,600)],lch(.88,.03,80)); F_(d,5940,640,1,'sit',(.60,.10,190)); return im
def sh():
    im,d,v=new('sh'); T=[(x,V.Y(x,v['ground'])) for x in range(0,2611,10)]; earth(d,T,2611,v['h'],(.84,.06,74),98,(.93,.05,82)); m=A.ms(); im.alpha_composite(m,(2600,0)); d=ImageDraw.Draw(im)
    D_=(.62,.06,66); [d.ellipse([1900-w,890-w*.12+k,1900+w,890+w*.12+k],outline=lch(.70,.06,68),width=5) for w,k in((200,8),(140,12),(80,16))]; tube(d,[(1900,900),(2000,1150),(2500,1420),(3700,1590),(4480,1560)],54,D_,3); F_(d,1930,888,1,'stand',(.60,.12,30)); return im
SOIL=dict(lc=(.66,.085,58),cw=(.62,.055,50),gd=(.62,.055,50),bg=(.62,.055,50),kl=(.60,.09,36),sl=(.68,.08,46),sh=(.84,.06,74)); E.SOIL.update(SOIL)
CACHE={}
def pic(r):
    if r not in CACHE: CACHE[r]=P.scene(False,True,False) if r=='tw' else dict(lc=lc,cw=cw,gd=gd,bg=bg,kl=kl,sl=sl,sh=sh)[r]() if r in SOIL else A.xk(True) if r=='xk' else A.DRAW[r]()
    return CACHE[r]
def strip(order,reg,H,gy,s,poke=()):                # 一片一片画好再缩小，省内存
    W=sum(reg[r]['w']+w for r,w,_ in order); out=Image.new('RGBA',(int(W*s),int(H*s)),(0,0,0,0)); x=0; pos={}; up=[]
    for i,(r,w,n) in enumerate(order):
        v=reg[r]; m=pic(r); y=gy-v['gates']['W'][2]; c=A.sky(v['w'],H,gy); c.alpha_composite(E.road(r,r,v['w'],H,(gy+30,gy+30),''),(0,0)); t=max(0,-y); m2=m.crop((0,t,v['w'],min(v['h'],t+H))); 
        if y+v['h']<H:
            yy=y+v['h']-2; col=Image.new('RGBA',(v['w'],H-yy),m.getpixel((v['w']//2,v['h']-3))[:3]+(255,)); a_=np.minimum(1,np.minimum(np.arange(v['w']),np.arange(v['w'])[::-1])/500)*255; mk=Image.fromarray(np.repeat(a_[None].astype('uint8'),H-yy,0)); c.paste(col,(0,yy),mk)
        if r in('tw','lg'):       # 两边的土慢慢化进去，不留直边
            a_=np.array(m2); e=np.minimum(1,np.minimum(np.arange(v['w']),np.arange(v['w'])[::-1])/360)[None]; y0=max(0,int(v['gates']['W'][2])-t+16); a_[y0:,:,3]=(a_[y0:,:,3]*e).astype('uint8'); m2=Image.fromarray(a_)
        c.alpha_composite(m2.crop((0,0,v['w'],min(m2.height,H-(y+t)))),(0,y+t)); a,b=int(x*s),int((x+v['w'])*s); out.paste(c.resize((b-a,out.height),1),(a,0)); pos[r]=(x,y)
        if r in('tw','lg'): pass
        if r in poke and y<0: up.append((a,m.crop((0,0,v['w'],-y)).resize((b-a,int(-y*s)),1)))
        x+=v['w']; g2=y+(v['gates']['E'][2] if 'E' in v['gates'] else gy-y); nx=order[(i+1)%len(order)][0]
        if w: im=A.sky(w,H,gy); im.alpha_composite(E.road(r,nx,w,H,(g2,gy),n)); a,b=int(x*s),int((x+w)*s); out.paste(im.resize((b-a,out.height),1),(a,0)); x+=w
    return out.convert('RGB'),pos,up
KC={V.居:(214,120,62),V.帝:(38,38,46),V.道:(34,140,132),V.荒:(112,140,62)}
KF={V.居:PAPER,V.帝:PAPER,V.道:PAPER,V.荒:PAPER}
DC=dict(泥=(226,150,92),水=(98,214,200),窖=(255,240,200),走私=(236,92,96),钻=(196,204,224)); DN=dict(泥='挖泥的挖的：宽、矮，有木头撑着',水='走水的：圆顶，脚边有水',窖='躲税的挖的：窄，刷过白灰，藏在柜子和灶台后面',走私='走私的挖的：又直又窄，地上铺着木轨',钻='黑柜钻的：笔直，圆的，铁皮包着')
KREG=dict(tw=V.居,js=V.居,lc=V.居,xk=V.居,cw=None,gd=V.帝,bg=V.帝,yh=V.荒,ds=V.荒,lg=V.荒,kl=V.荒,sl=V.荒,sh=V.荒,aq=V.道)
def bars(d,x,y,w,sh5,n5,sh6,n6,z=40):
    m=max(n5,n6)
    for i,(t,sh_,n) in enumerate((('第五版',sh5,n5),('第六版',sh6,n6))):
        yy=y+i*150; d.text((x,yy+18),t,font=F(z),fill=INK); a=x+190; L=(w-190)*n/m
        for k in V.KINDS:
            b=a+L*sh_[k]; d.rectangle([a,yy,b,yy+84],fill=KC[k]); tx=f'{k} {sh_[k]*100:.0f}%'; f=F(int(z*.8)); tw_=d.textlength(tx,font=f)
            if tw_+16<b-a: d.text((a+(b-a-tw_)/2,yy+22),tx,font=f,fill=PAPER)
            else: tt=f'{sh_[k]*100:.0f}%'; tw_=d.textlength(tt,font=f); (d.text((a+(b-a-tw_)/2,yy+22),tt,font=f,fill=PAPER) if tw_+4<b-a else d.text((a+(b-a)/2-tw_/2,yy+88),tt,font=f,fill=INK))
            a=b
def arrow(d,A1,B1,c,w,bend=1):
    L=[(A1[0]+(B1[0]-A1[0])*(t*t*(3-2*t)),A1[1]+(B1[1]-A1[1])*t) for t in [i/40 for i in range(41)]]; d.line(L,fill=INK,width=w+6,joint='curve'); d.line(L,fill=c,width=w,joint='curve'); [d.ellipse([p[0]-12,p[1]-12,p[0]+12,p[1]+12],fill=c,outline=INK,width=4) for p in(A1,B1)]; return L[20]
def curve(d,P0,c,w):
    Q=[P0[0],*P0,P0[-1]]; L=[]
    for i in range(1,len(Q)-2):
        for t in [k/16 for k in range(17)]: L.append(tuple(.5*(2*Q[i][j]+(Q[i+1][j]-Q[i-1][j])*t+(2*Q[i-1][j]-5*Q[i][j]+4*Q[i+1][j]-Q[i+2][j])*t*t+(3*Q[i][j]-Q[i-1][j]-3*Q[i+1][j]+Q[i+2][j])*t**3) for j in(0,1)))
    d.line(L,fill=INK,width=w+6,joint='curve'); d.line(L,fill=c,width=w,joint='curve'); [d.ellipse([p[0]-12,p[1]-12,p[0]+12,p[1]+12],fill=c,outline=INK,width=4) for p in(P0[0],P0[-1])]; return L[24]
def planet(sh5,n5,sh6,n6):
    s=.17; HB,GB,HF,GF=3300,1150,2900,1000; far,pf,_=strip(V.FAR,V.REG,HB,GB,s); near,pn,up=strip(V.ORDER,V.REG,HF,GF,s,('bg',)); print('带子',far.size,near.size)
    W=near.width+120; x0=60; xf=1060; yb=860; ym=yb+far.height+190; ha=int(1120*s); yf=ym+ha+290; im=Image.new('RGB',(W,yf+near.height+330),PAPER); d=ImageDraw.Draw(im); im.paste(far,(xf,yb)); im.paste(near,(x0,yf)); [im.paste(u,(x0+a,yf-u.height),u) for a,u in up]
    a=A.aq(); k=A.sky(*a.size,430); k.alpha_composite(a); xa=1500; im.paste(k.resize((int(4800*s),ha),1).convert('RGB'),(xa,ym)); d.rectangle([xa,ym,xa+int(4800*s),ym+ha],outline=INK,width=4)
    d.text((60,34),'砂岩星球  第六版草图',font=F(96),fill=INK); [d.text((60,170+i*68),t,font=F(50),fill=INK) for i,t in enumerate(('一共 102 个地方。小方框是一屏那么大。','上面一条是远的一圈，下面一条是近的一圈，','从最右边走出去，就从最左边进来。','只有近的一圈，地面被黑柜堵住，得从地底下过。','','进黑柜有四条路，图上标了 ①②③④：','① 混在换岗的队里走大门   ② 变成箱子坐轨道','③ 从走私道或盐水道爬   ④ 从大船船头走缆绳'))]
    TT={}
    for r in pf: TT[r]=lambda x,y,p=pf[r]:(xf+(p[0]+x)*s,yb+(p[1]+y)*s)
    for r in pn: TT[r]=lambda x,y,p=pn[r]:(x0+(p[0]+x)*s,yf+(p[1]+y)*s)
    TT['aq']=lambda x,y:(xa+x*s,ym+y*s); D=TT['dd']=lambda x,y:(x0+x*s,yf+(GF+y)*s)
    G=lambda i:(lambda r,k: TT[r](*V.REG[r]['gates'][k][1:]))(*i.split('.'))
    # ---- 地道
    dig=[(V.S.line('dd',rd),'泥' if rd[2]=='挖泥的洞' else '走私' if rd[2]=='走私的道' else '水' if '湖' in rd[2] else '泥') for rd in V.REG['dd']['roads']]+[(L,k) for *_,k,L in V.DIG]; bitx=V.NX['cw']+2400; dig.append(([(bitx,V.ZJ[1]),V.dk_],'钻'))
    hx,hy=V.hu; cv=[D(hx+u,hy+t) for u,t in((-1150,90),(-1000,-160),(-500,-330),(200,-360),(800,-250),(1100,40),(1000,170),(-1000,170))]; q(d,rough(cv+[cv[0]],4,3,14),(58,40,40)); q(d,[D(hx-1010,hy+60),D(hx+980,hy+60),D(hx+900,hy+170),D(hx-900,hy+170)],(48,128,130)); [d.line([D(hx-700+i*320,hy-330),D(hx-640+i*320,hy+60)],fill=(150,170,150),width=5) for i in(1,3)]
    for L,k in dig: PP=[D(*p) for p in L]; d.line(PP,fill=(50,34,36),width=26,joint='curve'); [d.ellipse([p[0]-13,p[1]-13,p[0]+13,p[1]+13],fill=(50,34,36)) for p in PP]
    for L,k in dig: PP=[D(*p) for p in L]; d.line(PP,fill=DC[k],width=9,joint='curve')
    p=D(bitx,V.ZJ[1]); q(d,[(p[0]+6,p[1]-18),(p[0]+6,p[1]+18),(p[0]-30,p[1])],(196,204,224))
    d.line([(x0,D(0,560)[1]),D(V.YD[0]-1000,560)],fill=(50,34,36),width=26); d.line([(x0,D(0,560)[1]),D(V.YD[0]-1000,560)],fill=DC['水'],width=9)
    for n in('hd','sc','bj','tf'): x,y=D(*V.REG['dd']['places'][n][1:]); d.ellipse([x-30,y-22,x+30,y+16],fill=(50,34,36))
    # ---- 路
    for r,v in V.REG.items():
        if r=='dd': continue
        if r=='gd': d.line([TT[r](0,993),TT[r](2600,993)],fill=(255,250,240),width=3)
        for rd in v['roads']: L=[TT[r](x,y-7) for x,y in V.S.line(r,rd)]; d.line(L,fill=(255,250,240),width=3)
        for g_ in('W','E'):
            if g_ in v['gates']: p_,x,y=v['gates'][g_]; d.line([TT[r](*v['places'][p_][1:]),TT[r](x,y)],fill=(255,250,240),width=3)
    mid={}
    for a_,b_,n,w,_,t in V.LINK:
        JX=V.NX['js']; JE=JX+V.REG['js']['w']
        if n in('窖水路','岔渠'): mid[n]=curve(d,[G(a_),*([D(JX-330,-900),D(JX-260,300),D(JX+500,1010)] if n=='窖水路' else [D(JE+20,-1100),D(JE+190,-200),D(JE+230,600)]),G(b_)],DC['水'],10); continue
        if t in('里','下') and a_!='sh.井': mid[n]=arrow(d,G(a_),G(b_),(255,206,70) if t=='里' and n not in('水路','窖水路') else DC['水'] if n in('水路','窖水路','岔渠') else DC['泥'],10)
    mid['老井']=arrow(d,G('sh.井'),G('yh.井'),DC['泥'],10); P1,P2=G('cw.缆'),G('bg.缆'); d.line([P1,((P1[0]+P2[0])/2,(P1[1]+P2[1])/2+60),P2],fill=INK,width=12,joint='curve'); d.line([P1,((P1[0]+P2[0])/2,(P1[1]+P2[1])/2+60),P2],fill=(255,206,70),width=6,joint='curve'); mid['旧缆绳']=((P1[0]+P2[0])/2,(P1[1]+P2[1])/2+60)
    # ---- 字
    fx,fy=TT['tw'](640,640); d.rectangle([fx,fy,fx+480*s,fy+270*s],outline=INK,width=5)
    sx,sy=TT['tw'](330,866); d.ellipse([sx-34,sy-40,sx+34,sy-6],fill=(238,232,220),outline=INK,width=4); d.pieslice([sx-18,sy-54,sx+18,sy-18],180,360,fill=(110,176,190),outline=INK,width=4); [d.line([(sx+a,sy-10),(sx+a*1.4,sy)],fill=INK,width=5) for a in(-18,18)]
    L=E.Auto(im,(10,yb-10,W-10,im.height-40)); 
    def big(r,x,y,sub):
        f,g_=F(60),F(38,False); t=V.REG[r]['name']; w=max(d.textlength(t,font=f),d.textlength(sub,font=g_))+40; w0=max(x-w/2,20); r_=(w0,y,w0+w,y+132); d.rounded_rectangle(r_,12,fill=KC[KREG[r]] if KREG[r] else KC[V.荒]); 
        if r=='cw': d.rounded_rectangle((r_[0],r_[1],r_[0]+w*.42,r_[3]),12,fill=KC[V.居])
        d.text((w0+20,y+6),t,font=f,fill=PAPER); d.text((w0+20,y+80),sub,font=g_,fill=(250,238,220)); L.block(r_)
    SB=dict(tw='烧陶、烧瓦的镇子',js='长在一座老桥上的集',lc='比烧瓦还老的城，全是平顶',xk='坑里天天排戏',cw='左边有人，右边是一条栽下来的大船',gd='刮得精光，没处躲',bg='帝国在这儿的基地',yh='晒盐的，还有一座澡堂',sh='埋掉的村子，只剩一个奶奶',ds='只剩放羊的一家',lg='上面有人，底下没有',kl='上千只罐子，有几只会挪',sl='躲风，不是躲人')
    for r in pf: big(r,TT[r](V.REG[r]['w']/2,0)[0],yb-142,SB[r])
    for r in pn: big(r,TT[r](V.REG[r]['w']/2,0)[0],yf+near.height+14,SB[r])
    big('aq',xa+4800*s/2,ym-142,'一条地下水道，在两圈中间')
    # 右上角：各占多少、谁挖的
    X=1560; Y_=50; L.block((0,0,W,yb-150)); d.text((X,Y_),'各占多少（按能走的路算，越长越大）',font=F(54),fill=INK); bars(d,X,Y_+110,3700,sh5,n5,sh6,n6,50); d.text((X,Y_+440),f'居民区的路从 {sh5[V.居]*n5/1e4:.1f} 万像素变成 {sh6[V.居]*n6/1e4:.1f} 万，只短了一成；多出来的全是另外三样。',font=F(46),fill=DIM); X=5700; Y_=-370
    d.text((X,Y_+420),'地道是谁挖的，看颜色',font=F(54),fill=INK)
    for i,k in enumerate(DN): y=Y_+510+i*62; d.line([(X,y+24),(X+110,y+24)],fill=(50,34,36),width=28); d.line([(X,y+24),(X+110,y+24)],fill=DC[k],width=10); d.text((X+135,y),DN[k],font=F(42),fill=INK)
    d.line([(X,Y_+850),(X+110,Y_+850)],fill=INK,width=16); d.line([(X,Y_+850),(X+110,Y_+850)],fill=(255,206,70),width=10); d.text((X+135,Y_+826),'弯弯的长线是两圈之间的路。黄的走地面，别的颜色走地道',font=F(42),fill=INK)
    for r in TT:
        if r=='gd': continue
        for i,p in V.REG[r]['places'].items():
            if r in V.KEEP5 and V.KEEP5[r]!='*' and i not in V.KEEP5[r].split(): continue
            if r=='tw': continue
            x,y=TT[r](p[1],p[2]-6); L.block((x-6,y-8,x+6,y+4))
    PT=[('sh','fz','最高的那栋楼','风筝还在飘'),('dd','tf','塌方口','得趴着过'),('dd','hu','地下湖','全网最大最亮的一处'),('dd','sc','六岔口','地底下认路看这儿'),('dd','bj','半截洞','死路，有个人还在挖'),('dd','hd','藏货洞','走私的东西都在这儿'),('dd','dk','③ 断口','黑柜的钻头打穿了走私的道'),
     ('bg','mg','① 大门','老远就看得见你'),('bg','ct','格子墙','扣下来的船和货都塞在这儿'),('bg','tx','天线','全星球哪儿都看得见'),('bg','jl','拘留间',''),('bg','zj','钻机房',''),('bg','fj','分拣厅',''),('bg','tc','停船台','扣下来的船'),
     ('cw','hc','货船',''),('cw','hz','② 放货站','箱子从这儿坐轨道进黑柜'),('cw','wai','歪屋子','墙是地，地是墙'),('cw','ct','船头',''),
     ('lc','ft','风塔','从顶上一直通到地窖'),('lc','hx','后巷',''),('lc','jiao','大窖','各家的地窖都通这儿'),('lc','xs','杏树院','挖下去的院子'),('lc','po','街洞','穿过土梁'),
     ('kl','gz','罐子滩','有几只会挪'),('kl','tl','塌了顶的大窑',''),('kl','yk','最后一口窑','唯一的一个人'),('sl','ss','哨石','风来之前它先响'),('sl','fan','挂帆的石头','借风飞过来'),('sl','gou','背风沟','等风过去'),('sh','ls','流沙窝','慢慢沉到老街上'),('sh','nn','奶奶家',''),('sh','lj','老街',''),
     ('yh','yd','盐洞',''),('yh','zt','澡堂',''),('yh','dt','大盐堆',''),('ds','sd','石头顶',''),('ds','lf','挂布的缝',''),('lg','cp','茶棚',''),('lg','qy','泉眼',''),('js','ld','鼓楼',''),('js','jh','旧货滩','地板底下通老城'),('xk','td','台底','活板门'),('aq','dg','大缸',''),('tw','yaobei','两根窑烟囱',''),('tw','di','飞船','从这儿开始'),('tw','shu','槐树下',''),('tw','laoyao','老窑','')]
    for r,i,t,sub in PT:
        v=V.REG[r]['places'][i]; v=(0,4530,640) if i=='yaobei' else v; X_,Y1=TT[r](v[1],v[2]-(170 if i=='yaobei' else 6))
        if i=='po': X_,Y1=TT[r](3000,1150)
        L.put(t,E.wrap(sub,11) if sub else '',X_,Y1,56,560)
    L.put('一屏','',fx+480*s,fy+20,56,560)
    x,y=TT['tw'](2330,950); L.put('铁栅门','镇上的地道口',x,y,56,560); x,y=D(200,560); L.put('盐水道','从左边出去，就到黑柜底下',x,y,56,560); x,y=TT['bg'](6000,1960); L.put('垃圾口','只能出，不能进',x,y,56,560); x,y=D(bitx,V.ZJ[1]); L.put('钻头','停在这儿，死路',x,y,56,560)
    for n in('盐道','羊道','柴火路','风口','岔渠','旧缆绳'): L.put('④ '+n if n=='旧缆绳' else n,'',*mid[n],50,420)
    L.draw(); im.save(E.HERE+'/旧图/第六版/第六版_整颗星球.png'); print('整图',im.size,'标签问题',E.BAD[0])
    v5=Image.open(E.HERE+'/旧图/第五版/整颗星球.png').convert('RGB'); k=s/.155; v5=v5.resize((int(v5.width*k),int(v5.height*k)),1); o=Image.new('RGB',(im.width,im.height+v5.height+190),PAPER); o.paste(im,(0,0)); dd=ImageDraw.Draw(o); dd.rectangle([0,im.height,im.width,im.height+130],fill=INK); dd.text((60,im.height+22),'下面是第五版，同一个比例，放在这儿比着看',font=F(74),fill=PAPER); o.paste(v5,(0,im.height+170)); o.save(E.HERE+'/旧图/第六版/第六版_和第五版比.png'); print('对比图',o.size)
if __name__=='__main__':
    s5,n5=(lambda:(setattr(V.S,'REG',V.V5),setattr(V.S,'LINK',V.V5L),V.shares(V.V5,V.V5L,V.kind5))[2])(); V.S.REG,V.S.LINK=V.REG,V.LINK; s6,n6=V.shares(V.REG,V.LINK,V.kind6)
    V.S.REG={**V.V5,**V.REG}; w=sys.argv[1:]
    if w and w[0] in SOIL: a=pic(w[0]); b=A.sky(*a.size,V.GY[w[0]]); b.alpha_composite(a); b.convert('RGB').resize((a.width//3,a.height//3),1).save('/private/tmp/claude-501/s/628923563747/scratchpad/r.png')
    else: planet(s5,n5,s6,n6)
