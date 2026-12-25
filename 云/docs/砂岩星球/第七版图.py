# 第七版的图： "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B 第七版图.py [总 环 一环 | 某一间的代号]
import sys,math,importlib,random
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
import 画 as P, 画大区 as A, 布局图 as B, 星球 as S, 出整图 as E
V=importlib.import_module('第七版'); V6=importlib.import_module('第六版图')
from 出图 import F,INK,PAPER,DIM
from 画 import lch,q,rc,rough,R,ladder,stairs,jar,tiles,rack,ox
from 画大区 import earth,cave,tube,steps,rope,bridge,post,F_,tuft,hut,pile,trees,sheep
from 第六版图 import rock,mark,guard,WHT
HERE=E.HERE; ROOM=V.ROOM
BLK=(.25,.012,265); IRON=(.34,.014,262); LIT=(.62,.02,250)
SOIL=dict(yh=(.86,.02,80),lc=(.66,.085,58),yz=(.70,.08,64),cc=(.62,.055,50),kc=(.60,.04,50),kl=(.60,.09,36),fs=(.68,.08,46),sh=(.84,.06,74),ds=(.62,.09,34),lg=(.63,.07,44),xk=(.56,.085,36),yd=(.58,.02,70),ys=(.52,.03,60),nd=(.52,.085,34),hu=(.47,.045,60),cj=(.60,.05,66),tf=(.50,.06,48),lk=(.54,.06,52),xj=(.44,.035,50),zs=(.50,.06,44),lj=(.76,.06,72),bg1=BLK,bg2=BLK,bg3=BLK,sj=(.30,.014,262),cd=(.40,.03,40),bg4=IRON)
HOLE=dict(yd=(.88,.015,80),ys=(.68,.03,70),nd=(.70,.085,42),hu=(.66,.05,80),cj=(.86,.03,84),tf=(.68,.055,56),lk=(.74,.055,62),xj=(.64,.035,60),zs=(.70,.05,56),lj=(.90,.045,80),xk=(.78,.06,54),bg1=LIT,bg2=(.40,.014,262),bg3=LIT,sj=(.50,.018,262),cd=(.72,.04,52))
TALL=dict(tf=95,yd=230,hu=200,cj=210,xk=230,nd=170,lj=250,cd=230,bg1=230,bg2=220,bg3=240,sj=260,xj=250,lk=190,zs=150,ys=170)
WIDE=dict(xk=[(400,60,1500,900),(300,700,3500,2360)],lk=[(700,430,2560,1740)],hu=[(300,180,5350,880)],bg1=[(120,220,6280,900)],bg2=[(180,110,3240,1620)],bg3=[(140,120,2860,720),(140,760,2860,1600)],sj=[(120,110,1680,2180)],xj=[(170,60,1620,2560)],cd=[],lj=[(500,470,5000,930)],cj=[(400,200,3900,790)],yd=[(1500,420,4300,1080)])
def sky(w,h,t0,t1):                                       # 大太阳：上面暖橙，往下发白，不要蓝
    y=np.linspace(t0,t1,h)[:,None]; a=np.array([240,196,150.]); b=np.array([253,236,206.]); c=a+(b-a)*np.clip(y,0,1); return Image.fromarray(np.repeat(np.concatenate([c,np.full((h,1),255.)],1)[:,None,:].astype('uint8'),w,1),'RGBA')
def segs(r):                                              # 这间房里所有的路，含到门口的那一截
    v=ROOM[r]; out=[(V.line(r,e),e[3],e[2],V.LK.get(f'{r}:{e[0]}-{e[1]}')) for e in v['E'] or []]
    if v['E'] is None: out=[(p,'走',t,None) for t,p in S.town_lines()]
    lk={}
    for a,b,k,_ in V.LINK:
        for g in(a,b): lk[g]=V.LK.get(a,V.LK.get(b))
    for g,d in v['D'].items(): L=V.dline(r,g); out.append((L[2:] if (r,g)==('tw','板') else L,d[3],'门',lk[f'{r}.{g}']))   # 板：只画井，别把坡也画成堵的
    return out
def carve(im,r):
    v=ROOM[r]; d=ImageDraw.Draw(im); c=lch(*HOLE[r]); T=TALL[r]
    for i,(x0,y0,x1,y1) in enumerate(WIDE.get(r,[])):
        if v['zone']=='黑柜' and r!='xj': d.rectangle([x0,y0,x1,y1],fill=c); continue
        n=40; Q=[((x0+x1)/2+(x1-x0)/2*math.copysign(abs(math.cos(a))**.5,math.cos(a)),(y0+y1)/2+(y1-y0)/2*math.copysign(abs(math.sin(a))**.5,math.sin(a))) for a in [2*math.pi*k/n for k in range(n+1)]]; q(d,rough(Q,i+3,8,30),c)
    for L,k,n,_ in segs(r):
        for a,b in zip(L,L[1:]):
            m=max(1,int(math.dist(a,b)//14)); up=abs(b[1]-a[1])>abs(b[0]-a[0])*2.2
            for i in range(m+1):
                x,y=a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m; j=6*math.sin(x/70+y/50)
                if up: d.rectangle([x-46+j,y-14,x+46+j,y+4],fill=c)
                else: h=T*(.55 if n=='门' else 1)+j*2; d.rectangle([x-16,y-h,x+16,y+4],fill=c)
def trail(d,r):                                           # 台阶、梯子、桥、绳
    v=ROOM[r]; g=lambda x: V.yat(v['top'],x) if v.get('top') else None
    for L,k,n,_ in segs(r):
        for a,b in zip(L,L[1:]):
            up=abs(b[1]-a[1])>abs(b[0]-a[0])*2.2
            if up and k!='单向': ladder(d,a[0],min(a[1],b[1]),max(a[1],b[1]),22) if k!='吊筐' else d.line([a,b],fill=lch(.45,.03,60),width=6)
            elif k=='桥': bridge(d,[a,b])
            elif k in('台阶','洞'):
                gy=[g(p[0]) for p in(a,b)]
                if None in gy or max(abs(gy[0]-a[1]),abs(gy[1]-b[1]))>14: steps(d,a,b,34) if k=='台阶' else d.line([a,b],fill=lch(.92,.03,80),width=5)
def base(r):
    v=ROOM[r]; w,h=v['rect'][2:]; rr=R(hash_(r)); y0=v['rect'][1]; f=lambda y:(y+6685)/9000
    if r in('tw','js','aq','gj'):
        im=sky(w,h,.2,1.1)
        if r=='gj': earth(ImageDraw.Draw(im),[(x,V.yat(v['top'],x)) for x in range(0,w+1,10)],w,h,(.60,.085,38),5,(.80,.08,54)); d=ImageDraw.Draw(im); rc(d,500,366,720,374,lch(.62,.055,58)); [jar(d,x,372,26,34,x%4) for x in(140,960,1010)]; return im
        m=P.scene(False,True,False) if r=='tw' else A.DRAW[r]() ; m=m.convert('RGBA')
        im.alpha_composite(m.crop((0,0,w,min(h,m.height)))); 
        if m.height<h: im.paste(m.crop((0,m.height-3,w,m.height-2)).resize((w,h-m.height)),(0,m.height))
        return im
    if r=='lg':
        im=sky(w,h,.1,.5); m=A.lg(); s=earth_(w,h,[(0,2300),(w,2300)],(.40,.05,40),7); im.alpha_composite(s); im.alpha_composite(m); d=ImageDraw.Draw(im)
        rc(d,0,2490,w,h,lch(.34,.045,38)); cave(d,[(2320,2270),(2660,2300),(2720,2500),(2640,3153),(1100,3153),(960,2700),(900,2380),(1100,2300),(1240,2560),(2200,2600)],(.74,.05,60),4); [d.line([(x,2560+(x%7)*30),(x+rr.randint(-20,20),3153)],fill=lch(.62,.05,52),width=10) for x in range(1150,2640,60)]; tube(d,[(0,2237),(1150,2234)],90,(.42,.04,90),3); tube(d,[(0,1915),(1000,1900),(1330,1754)],110,(.5,.05,60),3); tube(d,[(2480,1080),(3600,1080)],110,(.5,.05,50),3); rc(d,1070,0,1130,420,lch(.72,.05,60)); trail_only(d,r,('帆','沟','筐')); return im
    if v.get('cave'):
        im=earth_(w,h,[(0,-200),(w,-200)],SOIL[r],7,1.4) if v['zone']!='黑柜' or r=='xj' else Image.new('RGBA',(w,h),lch(*BLK)); carve(im,r); return im
    if r=='ct': return sky(w,h,0,.3)
    im=sky(w,h,f(y0)-.05,f(y0)+.35)
    return im
def hash_(r): return sum(map(ord,r))
def earth_(w,h,top,m,seed,step=1.): im=Image.new('RGBA',(w,h),(0,0,0,0)); earth(ImageDraw.Draw(im),[(x,V.yat(top,x)) for x in range(0,w+1,10)],w,h,m,seed,None,step); return im
def trail_only(d,r,gs):
    for g in gs:
        L=V.dline(r,g)
        for a,b in zip(L,L[1:]): ladder(d,a[0],min(a[1],b[1]),max(a[1],b[1]),22) if abs(b[1]-a[1])>abs(b[0]-a[0])*2 else steps(d,a,b,34)
def solid(im,r):                                         # 露天的房间：地、地底下挖空的路
    v=ROOM[r]; w,h=v['rect'][2:]; T=[(x,V.yat(v['top'],x)) for x in range(0,w+1,10)]; m=SOIL[r]; edge=(min(.95,m[0]+.16),m[1]*.9,m[2]+12); earth(ImageDraw.Draw(im),T,w,h,m,hash_(r),edge,1.5); d=ImageDraw.Draw(im); g=lambda x:V.yat(v['top'],x)
    for a,b,y in v.get('pits',[]): q(d,rough([(a,g(a)-2),(a+6,y),(b-6,y),(b,g(b)-2)],a,3,20),lch(.84,.05,72)); d.line([(a,y),(b,y)],fill=lch(.94,.03,80),width=5)
    for L,k,n,_ in segs(r):
        for a,b in zip(L,L[1:]):
            s=max(1,int(math.dist(a,b)//14)); up=abs(b[1]-a[1])>abs(b[0]-a[0])*2.2; fl=[]
            for i in range(s+1):
                x,y=a[0]+(b[0]-a[0])*i/s,a[1]+(b[1]-a[1])*i/s
                if y>g(x)+24 and not any(p[0]<x<p[1] and y<p[2]+6 for p in v.get('pits',[])):
                    t=max(g(x)+8,y-(16 if up else 130)); d.rectangle([x-(44 if up else 16),t,x+(44 if up else 16),y+3],fill=lch(*DARK(r))); fl.append((x,y))
            if len(fl)>1 and not up: d.line(fl,fill=lch(.86,.05,70),width=5)
    return d,g
def DARK(r): return (.40,.05,42) if r!='yh' else (.62,.03,70)
def box(d,x0,y0,x1,y1,c,e=6): rc(d,x0,y0,x1,y1,lch(*c)); d.rectangle([x0,y0,x1,y1],outline=lch(max(.1,c[0]-.14),c[1],c[2]),width=e)
def ship(d,x,y,w,h,c,s=0): d.ellipse([x-w/2,y-h,x+w/2,y],fill=lch(*c)); d.ellipse([x-w/2,y-h,x+w/2,y-h*.45],fill=lch(c[0]+.08,c[1],c[2])); rc(d,x-w*.12,y-h*.6,x+w*.05,y-h*.1,lch(c[0]-.18,c[1],c[2])); [rc(d,x+k*w,y-8,x+k*w+10,y+14,lch(.3,.01,260)) for k in(-.28,.22)]
def art(r):
    im=base(r); v=ROOM[r]; w,h=v['rect'][2:]; rr=R(hash_(r)); W=['tu','hui','shi']; T=['ochre','grey','dark']; d=ImageDraw.Draw(im)
    if r in('tw','js','aq','gj','lg'): return im
    if r=='yh':
        q(d,rough([(0,-10),(w,-10),(w,120),(4200,150),(3300,110),(2700,200),(2350,420),(2250,760),(2380,1365),(1180,1365),(1320,900),(1200,420),(700,240),(0,180)],5,8,40),lch(.80,.06,66)); d,g=solid(im,r)
        q(d,[(1700,0),(1880,0),(1930,1100),(2050,1365),(1560,1365),(1690,1100)],lch(.92,.05,82)); [d.line([(x,0),(x+rr.randint(-20,20),1340)],fill=lch(.86,.055,78),width=5) for x in range(1720,1880,26)]
        q(d,rough([(3440,1366),(3860,848),(3950,848),(4330,1366)],4,5,30),lch(.96,.008,90)); q(d,[(3440,1366),(3860,848),(3900,848),(3760,1366)],lch(.90,.012,80)); [rc(d,x,1372,x+90,1380,lch(.97,.01,90)) for x in range(3000,3440,110)]
        rc(d,540,1210,900,1222,lch(.70,.09,60)); [post(d,x,1345,1222,8) for x in(550,880)]; rc(d,560,1330,880,1346,lch(.74,.05,190)); [ (post(d,x,1365,1190,8),q(d,[(x+8,1195),(x+110,1240),(x+8,1320)],lch(.90,.03,80))) for x in(2520,2700)]; hut(d,4600,1330,110,90,16,'flat','shi','grey'); [F_(d,x,1364,1,'stand',(.7,.09,60)) for x in(3100,3180,2620)]
    elif r=='lc':
        q(d,rough([(0,-10),(w,-10),(w,1000),(3850,1040),(3600,700),(3250,560),(3050,330),(2900,480),(1900,500),(1750,820),(1300,980),(900,1300),(500,1420),(0,1500)],5,8,40),lch(.74,.075,56)); q(d,rough([(1980,330),(2960,330),(3000,570),(1960,570)],7,6,30),lch(.42,.05,44))
        for x,b,W_,H_ in((2010,566,150,120),(2180,566,120,170),(2330,566,180,110),(2560,566,110,150),(2790,566,150,100)): hut(d,x,b,W_,H_,14,'flat','tu','ochre',win=((W_-40,H_-30),))
        k=0
        for x,b,W_,H_ in((1660,1530,170,200),(1900,1500,140,150),(2080,1460,190,190),(2460,1350,150,170),(2700,1350,200,210),(980,1800,190,150),(1300,1760,160,210),(3560,1140,160,150),(1840,1700,150,170),(2140,1700,170,150)): hut(d,x,b+70,W_,H_,20,'flat',W[k%3],T[k%3],win=((W_-40,H_-30),)); k+=1
        d,g=solid(im,r); k=1
        for x,W_,H_ in((60,150,130),(480,130,190),(840,150,165),(1130,170,190),(1330,140,240),(1720,200,190),(1960,190,160),(2560,170,190),(2780,150,230),(3650,90,120)): hut(d,x,g(x+W_/2)+3,W_,H_,22,'flat',W[k%3],T[(k+1)%3],win=((W_-40,H_-30),)); k+=1
        q(d,[(3180,1332),(3230,600),(3500,600),(3560,1332)],lch(.76,.05,66)); q(d,[(3180,1332),(3230,600),(3290,600),(3280,1332)],lch(.86,.045,74)); [rc(d,a,622,a+16,720,lch(.36,.04,50)) for a in range(3250,3490,34)]; rc(d,3214,584,3516,604,lch(.62,.06,56)); [q(d,[(a,730),(a+40,730),(a+30,820),(a+6,820)],lch(*A.COLS[i%5])) for i,a in enumerate(range(3246,3480,60))]
    elif r=='yz':
        q(d,rough([(0,-10),(w,-10),(w,250),(2500,330),(1700,240),(900,420),(0,360)],5,8,40),lch(.76,.07,58)); d,g=solid(im,r)
        trees(d,1650,1402,1,560,[(.60,.09,100),(.66,.09,92),(.72,.08,86)],4); [trees(d,x,y,1,300,[(.60,.09,100),(.68,.09,92),(.72,.08,86)],x) for x,y in((2660,1352),(900,1352))]; [pile(d,x,x+170,g(x),70,(.84,.10,84),x) for x in(2300,2560,2850)]; [cave(d,[(x,y),(x,y-70),(x+40,y-96),(x+80,y-70),(x+80,y)],(.40,.05,44),x) for x,y in((560,1352),(840,1352),(1430,1402),(1830,1402),(2330,1352),(2590,1352))]; rc(d,330,1652,520,1660,lch(.7,.05,60)); q(d,[(1500,912),(1440,850),(1560,850)],lch(.6,.06,60)); [F_(d,x,g(x),1,'stand',(.6,.1,30)) for x in(1980,2100)]
    elif r=='xk':
        q(d,[(700,0),(1400,0),(2500,2150),(1300,2150)],lch(.90,.05,78)); rc(d,1450,2150,2450,2360,lch(.58,.07,46)); rc(d,1430,2140,2470,2156,lch(.80,.06,62)); rc(d,1480,1560,1500,2150,lch(.5,.05,46)); rc(d,2400,1560,2420,2150,lch(.5,.05,46)); q(d,[(1460,1540),(2440,1540),(2440,1640),(1460,1640)],lch(.56,.16,26)); q(d,[(1480,1640),(1620,1640),(1560,2150),(1480,2150)],lch(.52,.16,26)); q(d,[(2280,1640),(2420,1640),(2420,2150),(2340,2150)],lch(.52,.16,26))
        [rc(d,700+i*110,1200+i*150,1500,1212+i*150,lch(.84,.05,64)) for i in range(6)]; [F_(d,x,1300+int((x-800)/110)*150,1,'sit',(.6,.12,30+x%200)) for x in(840,930,1050,1170,1290)]; trail(d,r); [q(d,[(x,440),(x+60,440),(x+30,520)],lch(*A.COLS[i%5])) for i,x in enumerate(range(860,2900,150))]; q(d,[(2600,0),(3500,0),(3400,330),(3050,440),(2760,300)],lch(.40,.03,40)); F_(d,1950,2150,1,'stand',(.6,.16,26)); [box(d,x,1420,x+70,1500,(.7,.08,60)) for x in(3260,3420)]; return im
    elif r in('yd','ys','nd','hu','cj','tf','lk','xj','zs','lj','cd','sj'):
        if r=='yd':
            [q(d,[(x,1090),(x+30,430+rr.randint(0,80)),(x+70,430),(x+110,1090)],lch(.95,.01,90)) for x in(1720,2560,3540,4180)]; rc(d,2750,1040,3900,1080,lch(.70,.05,190)); [q(d,[(x,440),(x+16,440+rr.randint(60,180)),(x+32,440)],lch(.94,.01,90)) for x in range(1700,4200,90)]; q(d,[(2700,0),(3000,0),(3040,430),(2660,430)],lch(.95,.02,90)); d.line([(0,820),(500,820),(900,780)],fill=lch(*IRON),width=34)
        if r=='ys': d.line([(0,560),(1500,540),(2100,300),(3200,470)],fill=lch(*IRON),width=40); box(d,2180,180,2460,332,IRON); mark(d,2210,205,60)
        if r=='nd':
            [d.line([(x,y),(x+90,y-14)],fill=lch(.58,.09,36),width=8) for x,y in((300,480),(700,430),(1200,440),(1800,520),(3000,760),(3900,470))]; [ (post(d,x,y,y-160,14),post(d,x+150,y,y-160,14),rc(d,x-10,y-170,x+174,y-156,lch(.52,.05,50))) for x,y in((1050,530),(1700,560),(2560,460),(3150,400),(1300,850))]; [jar(d,x,842,44,54,x%4) for x in range(3080,3500,52)]
        if r=='hu': q(d,rough([(500,760),(5100,760),(4800,980),(900,980)],3,4,30),lch(.60,.07,195)); d.line([(520,760),(5080,760)],fill=lch(.86,.04,190),width=8); q(d,[(2640,0),(2760,0),(2980,760),(2440,760)],lch(.88,.05,84)); q(d,rough([(2480,770),(2540,690),(2860,690),(2960,770)],5,4,20),lch(.50,.04,60)); q(d,rough([(3440,320),(4120,310),(3900,420),(3560,400)],5,4,20),lch(.50,.04,60))
        if r=='cj':
            [jar(d,x,y,150,230,i%4) for i,(x,y) in enumerate([(x,768) for x in(1500,1690,1880,2080,2270,2460,2650,2990)])]; [jar(d,x,398,90,110,x%4) for x in(2480,2600,2820,2930)]; [rc(d,x,200,x+10,300,lch(.7,.04,60)) for x in range(500,3900,220)]
        if r=='tf': [d.line([(x,190),(x+60,320)],fill=lch(.6,.06,56),width=16) for x in(900,1250,2050,2700,3200)]
        if r=='lk':
            [d.ellipse([x-70,y-120,x+70,y],fill=lch(.34,.045,46)) for x,y in((860,1220),(860,1740),(2500,1690),(2480,560),(1000,540))]; [rc(d,860,y,2500,y+16,lch(.60,.05,56)) for y in(560,1180)]; rc(d,900,1700,2500,1716,lch(.60,.05,56)); 
        if r=='xj': rc(d,960,0,1060,2300,lch(.52,.02,250)); [d.line([(960,y),(1060,y+40)],fill=lch(.38,.02,250),width=12) for y in range(0,2300,60)]; q(d,[(900,2300),(1120,2300),(1010,2520)],lch(.70,.02,250)); [rc(d,150,y,200,y+90,lch(*IRON)) for y in range(0,1100,120)]; [rc(d,1600,y,1650,y+90,lch(*IRON)) for y in range(500,2500,120)]; box(d,1270,1130,1460,1250,(.6,.06,56))
        if r=='zs':
            for L in(V.line('zs',ROOM['zs']['E'][0]),V.line('zs',ROOM['zs']['E'][2]),V.dline('zs','东')):
                for a,b in zip(L,L[1:]): [rc(d,a[0]+(b[0]-a[0])*i/30-8,a[1]+(b[1]-a[1])*i/30,a[0]+(b[0]-a[0])*i/30+8,a[1]+(b[1]-a[1])*i/30+10,lch(.55,.05,50)) for i in range(31)]
            [box(d,x,520-k*0,x+70,585,(.66,.07,60)) for k,x in enumerate((2440,2530,2900,2990))]; rc(d,4300,450,4400,505,lch(.5,.03,260))
        if r=='lj':
            for i,(x,W_,H_) in enumerate(((620,220,300),(900,190,340),(1160,240,280),(1560,220,330),(1840,200,290),(2120,260,350),(2460,180,300),(3560,300,240),(4000,220,300),(4600,200,320))): y=568 if x==3560 else 900 if x<3000 else 720; hut(d,x,y,W_,H_,16,'flat',W[i%3],T[i%3],win=((W_-50,H_-40),(W_-50,H_-150)))
            [q(d,[(x-10,0),(x+10,0),(x+26,y),(x-26,y)],lch(.93,.05,84)) for x,y in((400,820),(1450,900),(2360,900),(3050,900),(4300,800))]; [post(d,x,900,740,8) for x in(1080,1500,2080,2640)]
        if r=='cd':
            # 斜着的船壳
            hull=[(1250,0),(2700,0),(3750,1500),(3650,2700),(3250,3200),(2700,3100),(1250,2850),(380,2300),(420,1500),(900,700)]; im2=Image.new('RGBA',im.size,(0,0,0,0)); d2=ImageDraw.Draw(im2); im=sky(w,h,.3,.7); d=ImageDraw.Draw(im); q(d,rough([(0,2525),(1000,2560),(2200,3000),(3000,3200),(0,3200)],3,6,40),lch(.60,.07,46)); q(d,rough([(3000,3200),(3700,2900),(4200,2820),(4200,3200)],3,6,40),lch(.60,.07,46)); q(d,hull,lch(.46,.04,36)); q(d,[(x*.88+240,y*.9+130) for x,y in hull],lch(.70,.045,50))
            bm=im.copy(); bd=ImageDraw.Draw(bm)
            for t in range(9): y=200+t*340; bd.line([(300+t*20,y+500),(3700,y-560)],fill=lch(.56,.045,42),width=16)
            for t in range(7): bd.line([(900+t*400,100),(1500+t*400,3100)],fill=lch(.60,.045,44),width=10)
            mk=Image.new('L',im.size,0); ImageDraw.Draw(mk).polygon([(x*.88+240,y*.9+130) for x,y in hull],fill=255); im.paste(bm,(0,0),mk); d=ImageDraw.Draw(im)
            q(d,rough([(0,2525),(760,2540),(1000,2850),(0,3200)],3,6,40),lch(.60,.07,46)); [box(d,x,y,x+110,y+80,(.62,.08,50)) for x,y in((1500,1850),(1700,2020),(1120,1620))]; hut(d,480,2512,180,120,20,'flat','mu','grey')
        if r=='sj': rc(d,640,200,660,1100,lch(.7,.02,260)); box(d,560,860,840,1030,(.58,.05,60)); [rc(d,120,y,170,y+130,lch(.40,.014,262)) for y in range(110,2180,170)]; [rc(d,1630,y,1680,y+130,lch(.40,.014,262)) for y in range(110,2180,170)]; mark(d,1200,140,120)
    elif r=='sh':
        d.ellipse([400,60,800,460],fill=lch(.98,.03,92)); [ (rc(d,x,y,x+W_,1200,lch(.70,.05,62)),rc(d,x,y,x+W_*.3,1200,lch(.80,.05,70)),rc(d,x-10,y-14,x+W_+10,y,lch(.60,.06,50)),[rc(d,x+20+k*56,yy,x+48+k*56,yy+40,lch(.40,.04,50)) for k in range(int(W_//60)) for yy in range(int(y)+30,880,90)]) for x,y,W_ in((3560,380,270),(3000,700,190),(4140,800,170),(4560,700,220),(2640,820,140))]; d,g=solid(im,r)
        [d.ellipse([1400-a,905-a*.13,1400+a,905+a*.13],outline=lch(.72,.06,66),width=6) for a in(220,150,80)]; d.line([(3700,380),(3900,200),(4150,140)],fill=lch(.5,.05,50),width=4); q(d,[(4150,100),(4200,140),(4150,200),(4100,140)],lch(.6,.16,28)); hut(d,5520,936,190,100,18,'flat','mu','ochre'); ox(d,5760,945)
    elif r=='ds':
        m=A.ds().crop((1200,0,4850,1404)); d,g=solid(im,r); im.alpha_composite(m,(1200,0)); d=ImageDraw.Draw(im); q(d,rough([(1180,1500),(1400,1408),(2000,1300),(1500,1250),(1200,1330)],4,5,30),lch(.60,.10,32)); [ (rc(d,x,1990,x+70,2045,lch(.5,.06,46)),d.ellipse([x+4,1984,x+66,2000],fill=lch(*c))) for x,c in((200,(.6,.16,28)),(300,(.78,.13,84)),(420,(.5,.08,46)))]; [q(d,[(x,1800),(x+60,1800),(x+56,1970),(x+4,1970)],lch(*c)) for x,c in((120,(.62,.16,30)),(210,(.80,.12,84)),(300,(.58,.10,50)))]; [sheep(d,x,g(x)) for x in(3300,3420,3500,3700)]; rc(d,3064,1420,3120,2300,lch(.42,.06,38)); trail_only(d,r,('绳',)); return im
    elif r=='kl':
        d,g=solid(im,r); im=Image.composite(im,im,im.getchannel('A')); d=ImageDraw.Draw(im)
        for row,y in enumerate(range(330,1010,92)):
            for x in range(1240+row%2*56,4100,118):
                if g(x)+46<y and not 2400<x<3010: s=rr.choice([26,32,38]); d.pieslice([x-s,y-s,x+s,y+s],180,360,fill=lch(.30,.05,36)); rc(d,x-s,y,x+s,y+22,lch(.30,.05,36)); d.arc([x-s-5,y-s-5,x+s+5,y+s+5],180,360,fill=lch(.72,.09,46),width=5)
        q(d,rough([(2560,60),(2500,500),(2360,1124),(3040,1124),(2960,500),(2860,60)],6,5),lch(.80,.07,52)); q(d,[(2620,60),(2800,60),(2900,1124),(2500,1124)],lch(.93,.05,84)); trail(d,r); [jar(d,x,1080,rr.randint(24,56),rr.randint(34,78),rr.randrange(4)) for x in sorted(rr.randint(20,1000) for _ in range(46))]; [jar(d,x,1124,40,56,x%4) for x in range(2440,2960,60)]; P.smoke(im,3960,840,3); pile(d,4420,4640,1078,70,(.56,.06,56),3); F_(d,4000,960,-1,'sit',(.70,.09,60)); return im
    elif r=='cc':
        rc(d,0,0,w,330,lch(*BLK)); [rc(d,x,40,x+230,300,lch(.30,.012,265)) for x in range(20,w,260)]; mark(d,1850,80,170); d,g=solid(im,r)
        q(d,[(720,1240),(640,900),(860,700),(1700,640),(1900,760),(1980,1000),(1860,1240)],lch(.62,.05,210)); q(d,[(640,900),(860,700),(1700,640),(1800,700),(1000,800),(720,940)],lch(.74,.04,205)); [d.ellipse([x,880,x+60,940],fill=lch(.90,.06,84)) for x in(1000,1120,1240)]; rc(d,1380,960,1560,1240,lch(.4,.03,220)); rc(d,820,1240,860,1254,lch(.3,.01,260))
        post(d,2290,1038,520,26); d.line([(1900,620),(2300,540),(2560,600)],fill=lch(.5,.09,60),width=20); [box(d,x,y,x+86,y+72,(.70,.08,56+x%30)) for x,y in((2560,962),(2650,962),(2750,962),(2610,890),(2700,890),(3060,962),(3150,962),(3450,962))]; rc(d,3000,1034,4000,1042,lch(.4,.02,260)); box(d,3560,930,3700,1030,IRON); mark(d,3590,945,60); box(d,380,1030,520,1078,(.55,.06,50)); guard(d,450,1032); guard(d,3300,1034); hut(d,2640,1040,0,0,1,'flat','mu','grey') if 0 else None; rc(d,2240,1050,2380,1062,lch(.4,.02,260))
    elif r=='kc':
        [rc(d,0,y,w,y+4,lch(.95,.03,84)) for y in(1290,1330,1360)]; d,g=solid(im,r); rc(d,1000,1396,1210,1408,lch(*IRON)); [post(d,x,1400,1290,16,IRON) for x in(350,900,1700,2500)]; [guard(d,x,1400) for x in(1500,2100,2700)]; box(d,2790,1270,2920,1400,BLK); cave(d,[(640,1398),(650,1450),(790,1450),(800,1398)],(.4,.04,46),3)
    elif r=='fs':
        for x,y,W_ in((420,900,200),(1500,1180,160),(1900,1010,200),(2400,850,230),(3200,790,340),(3700,800,170),(4300,858,360),(5000,940,170),(900,1200,130)): rock(d,x,y,V.yat(v['top'],x),W_,x)
        rock(d,2880,560,1372,460,5,(.70,.09,44)); d.ellipse([2800,700,2960,900],fill=lch(.95,.04,82)); d.arc([2792,692,2968,908],0,360,fill=lch(.84,.07,56),width=10); d,g=solid(im,r); [d.line([(a,b),(a+l,b)],fill=lch(.98,.02,90),width=7) for a,b,l in((400,560,420),(1500,500,520),(2100,340,380),(3500,560,460),(4500,420,480))]; post(d,4360,858,540,12); q(d,[(4374,546),(4640,640),(4374,780)],lch(.90,.05,78)); q(d,[(4374,600),(4500,650),(4374,700)],lch(.62,.14,32)); hut(d,4180,856,110,60,14,'flat','mu','ochre')
    elif r in('bg1','bg2','bg3'):
        if r=='bg1': rc(d,1500,640,5400,660,lch(.3,.012,262)); [d.ellipse([x,650,x+40,690],fill=lch(.45,.02,262)) for x in range(1500,5400,90)]; [box(d,x,570,x+90,642,(.68,.09,40+x%60)) for x in range(1600,5300,230)]; rc(d,120,688,6280,700,lch(*BLK)); rc(d,0,430,120,685,lch(.95,.03,84)); [rc(d,x,230,x+400,246,lch(.97,.01,250)) for x in range(400,6000,800)]; [guard(d,x,685) for x in(520,2200,3500,4800)]; mark(d,1000,320,150)
        if r=='bg2':
            for i,x in enumerate(range(200,3200,200)):
                for j,y in enumerate(range(130,1580,170)):
                    if rr.random()<.72: c=rr.choice([(.60,.10,40),(.72,.09,70),(.55,.06,180),(.50,.02,262),(.78,.05,84)]); rc(d,x+8,y+8,x+184,y+154,lch(.30,.012,265)); rc(d,x+30,y+60,x+160,y+150,lch(*c))
                    else: rc(d,x+8,y+8,x+184,y+154,lch(.56,.015,262))
        if r=='bg3': rc(d,140,720,2860,760,lch(*BLK)); [ (rc(d,x,1420,x+150,1440,lch(.8,.02,250)),rc(d,x,1340,x+150,1360,lch(.8,.02,250)),post(d,x,1480,1330,8,IRON),post(d,x+146,1480,1330,8,IRON)) for x in(300,520,740)]; [guard(d,x,1480) for x in range(1750,2200,60)]; [rc(d,x,760,x+10,890,lch(*BLK)) for x in range(620,1160,44)]; box(d,1300,220,1760,300,(.5,.05,50)); rc(d,1900,150,2300,270,lch(.95,.04,84)); jar(d,2250,270,30,40,1)
    elif r=='bg4':
        d.ellipse([5100,-220,5700,380],fill=lch(.99,.03,92)); rc(d,0,802,w,h,lch(*BLK)); [rc(d,x,840,x+230,970,lch(.31,.012,265)) for x in range(20,w,260)]; rc(d,0,796,w,806,lch(.6,.02,262)); [ship(d,x,786,W_,H_,c) for x,W_,H_,c in((800,420,170,(.62,.06,190)),(1500,520,230,(.60,.10,30)),(2500,480,210,(.72,.08,80)),(3180,380,170,(.60,.03,260)))]; post(d,4288,800,90,24,IRON); [d.line([(4200+k*0,200+k*120),(4400,200+k*120)],fill=lch(*IRON),width=10) for k in range(5)]; d.ellipse([4250,40,4350,110],fill=lch(.6,.02,262)); box(d,5900,690,6100,796,IRON); [guard(d,x,798) for x in(3900,5300)]
    elif r=='ct':
        q(d,rough([(0,2400),(1100,2400),(1000,2100),(700,1500),(480,900),(560,500),(900,420),(1500,520),(2300,1000),(2900,1700),(3050,2400)],3,4,40),lch(.46,.04,36)); q(d,[(1150,2400),(1100,2050),(860,1500),(660,900),(700,620),(950,560),(1450,660),(2150,1120),(2680,1750),(2820,2400)],lch(.62,.045,44)); q(d,[(1060,1240),(1620,1180),(1760,1500),(1120,1500)],lch(.90,.05,84)); rc(d,1300,1420,1340,1460,lch(.3,.02,50)); [d.line([(700+i*230,560+i*90),(1000+i*230,2300)],fill=lch(.52,.045,40),width=14) for i in range(8)]; q(d,rough([(2350,1700),(2760,1690),(2680,1600),(2420,1600)],5,6,16),lch(.5,.06,60)); [d.ellipse([x,1590,x+50,1640],fill=lch(.92,.03,84)) for x in(2470,2540,2600)]; rope(d,(0,350),(900,520),60,(.4,.03,50),8)
    trail(d,r); return im
C6={V.居:(204,104,44),V.帝:(30,30,40),V.道:(24,118,112),V.荒:(104,132,50)}
RED=(214,40,40); YEL=(255,206,70); GRN=(40,170,70); CRM=(255,250,238); UP=(70,110,220)
def dash(d,L,c,w,on=26,off=18):
    pos=0
    for a,b in zip(L,L[1:]):
        l=math.dist(a,b); t=0
        while t<l:
            k=pos%(on+off); s=min((on-k) if k<on else (on+off-k),l-t)
            if k<on: d.line([(a[0]+(b[0]-a[0])*t/l,a[1]+(b[1]-a[1])*t/l),(a[0]+(b[0]-a[0])*(t+s)/l,a[1]+(b[1]-a[1])*(t+s)/l)],fill=c,width=w)
            t+=s+1e-6; pos+=s+1e-6
def badge(d,x,y,t,c=RED,s=30,f=None): f=f or F(int(s*1.2)); d.ellipse([x-s,y-s,x+s,y+s],fill=c,outline=CRM,width=max(3,s//8)); w=d.textlength(t,font=f); d.text((x-w/2,y-s*.86),t,font=f,fill=CRM)
def home(d,x,y,s=16): d.polygon([(x-s,y),(x-s,y-s),(x,y-s*1.8),(x+s,y-s),(x+s,y)],fill=YEL,outline=INK,width=max(2,s//6))
def path(doors):                                         # 一个环走过的线，世界坐标
    import itertools; EE=V.edges(); ALL=set(range(len(V.LOCK))); M={}
    for e in EE:
        if e[7]: M[e[7][0]]=e; M[e[7][1]]=e
    adj={}
    for e in EE:
        L=geo(e); adj.setdefault(e[0],[]).append((e[1],e[3],L)); (e[4] or adj.setdefault(e[1],[]).append((e[0],e[3],L[::-1])))
    def sp(a,b):
        import heapq; D={a:0}; pr={}; Q=[(0,a)]
        while Q:
            x,u=heapq.heappop(Q)
            if u==b: break
            if x>D[u]: continue
            for v,t,L in adj.get(u,[]):
                if x+t<D.get(v,1e9): D[v]=x+t; pr[v]=(u,L); heapq.heappush(Q,(x+t,v))
        o=[]; u=b
        while u!=a: u,L=pr[u]; o.insert(0,L)
        return D[b],o
    es=[M[g] for g in doors]; best=None
    for ds in itertools.product((0,1),repeat=len(es)):
        if any(e[4] and k for e,k in zip(es,ds)): continue
        z=list(zip(es,ds)); tot=0; out=[]; ok=True
        for (e,k),(e2,k2) in zip(z,z[1:]+z[:1]):
            if e[1-k].split('.')[0]!=e2[k2].split('.')[0]: ok=False; break
            tot+=e[3]; out.append(geo(e) if not k else geo(e)[::-1]); t,o=sp(e[1-k],e2[k2]); tot+=t; out+=o
        if ok and(best is None or tot<best[0]): best=(tot,out)
    return best
def geo(e):
    if e[7]:
        a,b=e[7]; (ra,ga),(rb,gb)=a.split('.'),b.split('.'); return [V.wx(ra,p) for p in V.dline(ra,ga)]+[V.wx(rb,p) for p in V.dline(rb,gb)][::-1]
    r=e[6]
    if ROOM[r]['E'] is None: return [V.wx(r,ROOM[r]['P'][n.split('.')[1]][1:]) for n in e[:2]]
    x=next(x for x in ROOM[r]['E'] if (f'{r}.{x[0]}',f'{r}.{x[1]}',x[2])==e[:3]); return [V.wx(r,p) for p in V.line(r,x)]
ART={}
def small(r,s):
    if (r,s) not in ART: a=art(r).convert('RGB'); ART[r,s]=a.resize((round(a.width*s),round(a.height*s)),Image.LANCZOS)
    return ART[r,s]
ORDER=list(ROOM)
NUM={r:i+1 for i,r in enumerate([x for x in ROOM if x!='gj'])}
UPN={}
for i,(a,b) in enumerate([(l[0],l[1]) for l in V.LINK if l[2]=='里']): UPN[a]=UPN[b]='一二三四五'[i]
class Auto(E.Auto):                                       # 和 出整图.Auto 一样，只是从近往远找，够近了就停，快很多
    def put(s,t,sub,x,y,size=30,far=330,step=12):
        f,g=F(size),F(int(size*.8),False); w=max(s.d.textlength(t,font=f),s.d.textlength(sub,font=g) if sub else 0)+24; h=size+18+(int(size*1.08) if sub else 0); best=None; m=far+w
        K=[k for k in s.u if k[0]<x+m and x-m<k[2] and k[1]<y+m and y-m<k[3]]; LS=[l for l in s.lines if abs(l[1][0]-x)<2*m and abs(l[1][1]-y)<2*m]
        if (w,h) not in OFF: OFF[w,h]=sorted((max(math.hypot(max(0,abs(dx)-w/2),max(0,abs(dy)-h/2)),0)+.25*abs(dx),dx,dy) for dy in range(-far,far+1,step) for dx in range(-far,far+1,step))
        for lo,dx,dy in OFF[w,h]:
            if best and lo>=best[0]: break
            cx,cy=x+dx,y+dy; r=(cx-w/2,cy-h/2,cx+w/2,cy+h/2)
            if r[0]<s.box[0] or r[1]<s.box[1] or r[2]>s.box[2] or r[3]>s.box[3] or(r[0]-8<x<r[2]+8 and r[1]-22<y<r[3]+22): continue
            if any(r[0]-6<k[2] and k[0]<r[2]+6 and r[1]-6<k[3] and k[1]<r[3]+6 for k in K): continue
            a=((r[2] if x>r[2] else r[0]),cy) if r[1]<=y<=r[3] else (min(max(x,r[0]+10),r[2]-10),r[3] if y>r[3] else r[1])
            c=math.dist(a,(x,y))+(30 if y<r[1] else 0)+.25*abs(dx)+s.k*s.busy(r)
            if best and c>=best[0]: continue
            for i in range(1,10): u,v=a[0]+(x-a[0])*i/10,a[1]+(y-a[1])*i/10; c+=400*sum(k[0]<u<k[2] and k[1]<v<k[3] for k in K)
            for p1,p2 in LS: c+=300*E.cross(a,(x,y),p1,p2)
            if best is None or c<best[0]: best=(c,r,a)
        if not best: E.BAD[0]+=1; print('  放不下',t); return
        if best[0]>=300: E.BAD[0]+=1; print('  线会撞',t,round(best[0]))
        s.u.append(best[1]); s.lines.append((best[2],(x,y))); s.todo=getattr(s,'todo',[])+[(best[1],best[2],(x,y),t,sub,f,g,size)]
OFF={}
def plan(rooms,s,file,ring=None,detail=False,pad=(90,90,90,90),head=None,z=1.):
    x0=min(ROOM[r]['rect'][0] for r in rooms); y0=min(ROOM[r]['rect'][1] for r in rooms); x1=max(ROOM[r]['rect'][0]+ROOM[r]['rect'][2] for r in rooms); y1=max(ROOM[r]['rect'][1]+ROOM[r]['rect'][3] for r in rooms)
    W=round((x1-x0)*s)+pad[0]+pad[2]; H=round((y1-y0)*s)+pad[1]+pad[3]; im=Image.new('RGB',(W,H),PAPER); T=lambda x,y:(pad[0]+(x-x0)*s,pad[1]+(y-y0)*s)
    for r in rooms: x,y=T(*ROOM[r]['rect'][:2]); im.paste(small(r,s),(round(x),round(y)))
    if ring:
        t,Ls=path(ring); o=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(o)
        JP={(tuple(V.wx(a.split('.')[0],ROOM[a.split('.')[0]]['D'][a.split('.')[1]][1:3])),tuple(V.wx(b.split('.')[0],ROOM[b.split('.')[0]]['D'][b.split('.')[1]][1:3]))) for a,b,k,_ in V.LINK if k=='里'}; JP|={(b,a) for a,b in JP}; NL=[]
        for L in Ls:
            c=[[L[0]]]
            for p,q_ in zip(L,L[1:]): (c.append([q_]) if (tuple(p),tuple(q_)) in JP else c[-1].append(q_))
            NL+=c
        for L in NL: Q=[T(*p) for p in L]; len(Q)>1 and od.line(Q,fill=(40,190,80,150),width=round(46*z),joint='curve'); [od.ellipse([p[0]-23*z,p[1]-23*z,p[0]+23*z,p[1]+23*z],fill=(40,190,80,150)) for p in Q]
        im=Image.alpha_composite(im.convert('RGBA'),o).convert('RGB')
    d=ImageDraw.Draw(im)
    for r in rooms:                                        # 框
        v=ROOM[r]; a,b=T(*v['rect'][:2]); c,e=T(v['rect'][0]+v['rect'][2],v['rect'][1]+v['rect'][3]); d.rectangle([a,b,c,e],outline=C6[v['kind']],width=round(11*z)); d.rectangle([a-2,b-2,c+2,e+2],outline=CRM,width=3)
    lb=[]
    for r in rooms:                                        # 路
        for L,k,n,lk in segs(r):
            Q=[T(*V.wx(r,p)) for p in L]; Q=[(x,y-3) for x,y in Q]
            if lk is not None: d.line(Q,fill=CRM,width=round(9*z)); dash(d,Q,RED,round(9*z))
            else: d.line(Q,fill=(70,40,30),width=round(9*z),joint='curve'); d.line(Q,fill=YEL if k=='单向' else CRM,width=round(5*z),joint='curve')
            if k=='单向' or(n=='门' and k=='单向'): p=Q[-1]; d.polygon([(p[0]-14*z,p[1]-26*z),(p[0]+14*z,p[1]-26*z),(p[0],p[1])],fill=YEL,outline=INK)
    A_=Auto(im,(10,10,W-10,H-10)); inside=set(rooms)
    if head: A_.block(head(d,T))
    pt=[]                                                   # 牌子要躲开的点：门、路、小房间
    for r in rooms:
        for L,k,n,_ in segs(r):
            for p,q_ in zip(L,L[1:]): m=max(1,int(math.dist(p,q_)//30)); pt+=[(*T(*V.wx(r,(p[0]+(q_[0]-p[0])*i/m,p[1]+(q_[1]-p[1])*i/m))),4*z) for i in range(m+1)]
        for g,D_ in ROOM[r]['D'].items(): pt.append((*T(*V.wx(r,D_[1:3])),(34 if D_[3]!='里' else 90)*z))
        for n,x,y,k,t in ROOM[r]['small']: X,Y=T(*V.wx(r,(x,y))); pt.append((X,Y-14*z,24*z))
    for r in rooms:                                        # 房间牌子
        v=ROOM[r]; a0,b0=T(*v['rect'][:2]); f=F(round(46*z)); g=F(round(27*z),False); t=(f'{NUM[r]} ' if r in NUM else '')+v['name']; sub=f"{v['rect'][2]/480:.1f}×{v['rect'][3]/270:.1f} 屏"+('　已搭好' if v['st']==V.有 else ''); w=max(d.textlength(t,font=f),d.textlength(sub,font=g))+28*z; h=94*z; rw=v['rect'][2]*s; rh=v['rect'][3]*s; best=None
        for dy in range(round(9*z),max(round(9*z)+1,int(min(rh*.45,rh-h-9*z))),round(10*z)):
            for dx in range(round(9*z),max(round(9*z)+1,int(rw-w-9*z)),round(12*z)):
                a,b=a0+dx,b0+dy; hit=sum(a-m<x<a+w+m and b-m<y<b+h+m for x,y,m in pt); c=hit*400+dx*.6+dy*2.2
                if best is None or c<best[0]: best=(c,a,b)
        _,a,b=best; d.rounded_rectangle([a,b,a+w,b+h],round(10*z),fill=C6[v['kind']],outline=GRN if v['st']==V.有 else CRM,width=round((8 if v['st']==V.有 else 3)*z)); d.text((a+14*z,b+3*z),t,font=f,fill=CRM); d.text((a+14*z,b+55*z),sub,font=g,fill=(250,232,204)); A_.block((a,b,a+w,b+h))
    done=set(); late=[]
    for a,b,k,_ in V.LINK:                                 # 门
        lk=V.LK.get(a,V.LK.get(b))
        for g in(a,b):
            r,n=g.split('.')
            if r not in inside: continue
            D_=ROOM[r]['D'][n]; x,y=T(*V.wx(r,D_[1:3])); m=11*z
            if k=='里':
                bx=x+(34*z if lk is not None or D_[1]==0 else 0)
                if any(abs(T(*V.wx(r,(q_[1],q_[2])))[0]-bx)<48*z and abs(T(*V.wx(r,(q_[1],q_[2])))[1]-y)<50*z for q_ in ROOM[r]['small']): bx+=46*z
                late.append((bx,y-34*z,UPN[g],UP,round(23*z))); A_.block((min(x,bx)-28*z,y-60*z,bx+28*z,y))
            elif lk is None: d.rounded_rectangle([x-m,y-m-3,x+m,y+m-3],4,fill=YEL,outline=INK,width=3)
            other=b if g==a else a
            if lk is not None and(lk not in done or k=='里'): late.append((x,y-(3 if k!='里' else 34*z),str(lk+1),RED,round(27*z))); done.add(lk); A_.block((x-30*z,y-32*z,x+30*z,y+28*z))
            if k!='里' and other.split('.')[0] not in inside: lb.append((x,y,'去 '+ROOM[other.split('.')[0]]['name'],''))
            if k=='绕': lb.append((x,y,'接最'+('左' if g==a else '右')+'边的 '+ROOM[other.split('.')[0]]['name'],''))
    for r in rooms:                                        # 房间里头堵住的
        for L,k,n,lk in segs(r):
            if lk is None or n=='门' or lk in done: continue
            Q=[T(*V.wx(r,p)) for p in L]; m=Q[len(Q)//2] if len(Q)>2 else ((Q[0][0]+Q[-1][0])/2,(Q[0][1]+Q[-1][1])/2); late.append((*m,str(lk+1),RED,round(27*z))); done.add(lk); A_.block((m[0]-30*z,m[1]-30*z,m[0]+30*z,m[1]+30*z))
    sx,sy=T(330,866)
    if 'tw' in inside: P_=round(26*z); d.ellipse([sx-P_*1.5,sy-P_*1.3,sx+P_*1.5,sy-4],fill=(238,232,220),outline=INK,width=4); d.pieslice([sx-P_*.8,sy-P_*2,sx+P_*.8,sy-P_*.5],180,360,fill=(214,110,60),outline=INK,width=4); lb.insert(0,(sx,sy-P_*1.6,'飞船','从这儿开始'))
    for r in rooms:
        for n,x,y,k,t in ROOM[r]['small']:
            X,Y=T(*V.wx(r,(x,y))); home(d,X,Y,round(17*z)); A_.block((X-18*z,Y-32*z,X+18*z,Y))
            if not(ROOM[r]['st']==V.有 and '等' in n) and not(detail and n in [p[0] for p in ROOM[r]['P'].values()]): lb.append((X,Y-16*z,n,''))
        if detail and ROOM[r]['st']!=V.有:
            for i,(n,x,y) in ROOM[r]['P'].items(): X,Y=T(*V.wx(r,(x,y))); d.ellipse([X-9,Y-12,X+9,Y+6],fill=(255,255,255),outline=INK,width=3); lb.append((X,Y-3,n,f'{x},{y}'))
    for x,y,t,sub in lb: A_.put(t,sub,x,y,round((30 if not detail else 34)*z),round(330*z),round(12*z))
    A_.draw()
    for q_ in late: badge(d,*q_)
    im.save(HERE+'/'+file); print(file,im.size,'放不下的字',E.BAD[0]); return im
def legend(d,T):
    x,y=90,80; d.text((x,y),'砂岩星球  第七版  总房间图',font=F(100),fill=INK); y+=150
    for t in('31 间大房间，每个框就是一间，大小按真的比例。','像站在山对面看这座山：越往上越高、越靠后；上面那间，就是下面那间背景里看得见的东西。','最左边和最右边是连着的，从走私道的东头出去，就从盐水道进来。'): d.text((x,y),t,font=F(46,False),fill=INK); y+=66
    y+=30; f=F(42,False); Y0=y
    def row(x,y,dr,t): dr(x,y); d.text((x+150,y-28),t,font=f,fill=INK)
    row(x,y+20,lambda x,y:(d.line([(x,y),(x+120,y)],fill=(70,40,30),width=12),d.line([(x,y),(x+120,y)],fill=CRM,width=6)),'能走的路'); y+=74
    row(x,y+20,lambda x,y:(d.rounded_rectangle([x+46,y-14,x+74,y+14],4,fill=YEL,outline=INK,width=3)),'房间和房间之间，一开始就开着'); y+=74
    row(x,y+20,lambda x,y:(dash(d,[(x,y),(x+120,y)],RED,12),badge(d,x+60,y,'5',RED,30)),'堵住的捷径，号码对着设计稿里的表'); y+=74
    row(x,y+20,lambda x,y:home(d,x+60,y+14,20),'能进去的小房间'); y+=74
    row(x,y+20,lambda x,y:(badge(d,x+30,y,'一',UP,26),badge(d,x+94,y,'一',UP,26)),'按 ↑ 往里走，号一样的是同一个口'); y+=74
    row(x,y+20,lambda x,y:d.line([(x,y),(x+120,y)],fill=(120,205,130),width=40),'第一个环：先做这一圈'); y+=74
    X=x+1130; y=Y0
    for k,t in((V.居,'有人住的'),(V.荒,'荒野'),(V.道,'地道'),(V.帝,'黑柜和它的井')): d.rectangle([X,y-4,X+110,y+46],fill=C6[k]); d.text((X+140,y-8),t,font=f,fill=INK); y+=74
    d.rounded_rectangle([X,y-4,X+110,y+46],10,fill=PAPER,outline=GRN,width=8); d.text((X+140,y-8),'绿边的牌子：已经搭好能走',font=f,fill=INK); y+=74
    a=480*.3; d.rectangle([X,y,X+a,y+270*.3],outline=INK,width=6); d.text((X+a+24,y+12),'一屏这么大',font=f,fill=INK)
    return (0,0,3080,1010)
def head1(d,T):
    d.text((90,60),'第一个环：先做这一圈',font=F(110),fill=INK)
    for i,t in enumerate(('从飞船出发，车马店按 ↑ 下暗渠，往东走到凉沟底。','在凉沟把菜筐（4 号）放下来，落到集市的鼓楼顶，','沿赶集路走回飞船。通了以后一圈两分多钟。','只有凉沟是新的，里面标了每个地方的坐标。')): d.text((90,220+i*74),t,font=F(52,False),fill=INK)
    return (0,0,1400,560)
def rings():                                             # 九个环，一格一个
    s=.052; W0=round(V.WRAP*s); H0=round(9585*s); G=60; cols=3; hd=250; im=Image.new('RGB',(cols*(W0+G)+G,hd+3*(H0+190)+30),PAPER); d=ImageDraw.Draw(im); d.text((G,40),'绕得回来的九个环',font=F(84),fill=INK); d.text((G,150),'秒数是捷径都通了以后，按平常跑的快慢，一直不停绕一圈要多久。红点是这一圈上原来堵着、要自己弄通的地方。',font=F(40,False),fill=INK)
    for i,(n,why,ds) in enumerate(V.RING):
        ox_=G+(i%3)*(W0+G); oy=hd+(i//3)*(H0+190); t,Ls=path(ds); d.text((ox_,oy),n,font=F(52),fill=INK); w=d.textlength(n,font=F(52)); d.text((ox_+w+24,oy+10),f'{why}　{t:.0f} 秒',font=F(36,False),fill=DIM); oy+=80; T=lambda x,y:(ox_+(x+7600)*s,oy+(y+6685)*s); on=set()
        for L in Ls:
            for p in L:
                for r,v in ROOM.items():
                    x,y,w_,h_=v['rect']
                    if x+4<p[0]<x+w_-4 and y+4<p[1]<y+h_-4: on.add(r)
        for r,v in ROOM.items(): a=T(*v['rect'][:2]); b=T(v['rect'][0]+v['rect'][2],v['rect'][1]+v['rect'][3]); c=C6[v['kind']] if r in on else (222,212,196); d.rectangle([*a,*b],fill=tuple(int(u*.45+255*.55*.96) for u in c) if r in on else c,outline=PAPER,width=4)
        for L in Ls:
            Q=[T(*p) for p in L]
            if any(abs(a[0]-b[0])>W0*.7 for a,b in zip(Q,Q[1:])):
                k=next(i for i,(a,b) in enumerate(zip(Q,Q[1:])) if abs(a[0]-b[0])>W0*.7); [d.line(q_,fill=GRN,width=14,joint='curve') for q_ in(Q[:k+1],Q[k+1:]) if len(q_)>1]
            else: d.line(Q,fill=GRN,width=14,joint='curve'); [d.ellipse([p[0]-7,p[1]-7,p[0]+7,p[1]+7],fill=GRN) for p in Q]
        for r in on: v=ROOM[r]; a=T(v['rect'][0]+v['rect'][2]/2,v['rect'][1]+v['rect'][3]/2); f=F(30); tt=v['name']; w=d.textlength(tt,font=f); d.rounded_rectangle([a[0]-w/2-8,a[1]-20,a[0]+w/2+8,a[1]+20],8,fill=(255,250,238)); d.text((a[0]-w/2,a[1]-20),tt,font=f,fill=INK)
        for a_,b_,k,_ in V.LINK:
            lk=V.LK.get(a_,V.LK.get(b_)); 
            if lk is not None and(a_ in ds or b_ in ds): r,g=a_.split('.'); x,y=T(*V.wx(r,ROOM[r]['D'][g][1:3])); badge(d,x,y,str(lk+1),RED,20)
        x,y=T(700,600); d.ellipse([x-12,y-12,x+12,y+12],fill=YEL,outline=INK,width=3)
    im.save(HERE+'/第七版_九个环.png'); print('环',im.size)
if __name__=='__main__':
    w=sys.argv[1:] or ['总','环','一环']; SC='/private/tmp/claude-501/s/628923563747/scratchpad/'
    for k in w:
        if k=='总': plan(ORDER,.3,'第七版_总房间图.png',V.RING[0][2],pad=(90,90,90,90),head=legend)
        elif k=='环': rings()
        elif k=='一环': plan(['tw','gj','js','aq','lg'],.5,'第七版_第一环.png',V.RING[0][2],detail=True,pad=(150,90,150,130),z=1.25,head=head1)
        else: a=art(k).convert('RGB'); a.resize((a.width//3,a.height//3),1).save(SC+f'r7_{k}.png')
