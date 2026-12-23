"""《云》吊轮井。楼层像沿空井夹开的书页；巨导轮在拥挤的住宅和开阔井筒之间反复出现。
雪原阴天，右上冰光。冷丁香与紫灰，暖色局限在矿灯、食物与暖层。七层按天空、雪脊、远壁、对岸井环、近冰龛、城和货轨、近管架排列。
指定 AI Oscar 的 python -B tools/snow_spindle_art.py --design / --thumbs / --preview / --review r1_before / --check。
"""
from pathlib import Path
import math,sys,json,argparse
from random import Random
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,"/Users/jiamulin/Desktop/程序programs/AI Oscar")
import oscarkit
from oscarkit.palette import from_lch,to_lab,oklab_to_srgb
from oscarkit.checks import check_image,report
import snowfield_art as S
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/snow_spindle';PRE=OUT/'_preview'
W,H=3420,1940;SC={'sky':(0,0),'ridge':(.06,.06),'far':(.18,.18),'midfar':(.38,.38),'mid':(.62,.62),'main':(1,1),'front':(1.4,1.4)}
N={};E=[];D=[];A=[]
def n(k,x,y):N[k]=(x,y);return k
def edge(a,b,k='walk',via=(),req=None):
    q=dict(a=a,b=b,kind=k,points=[N[a],*via,N[b]])
    if req:q['requires']=req
    E.append(q)
rows=[]
def row(data):
    keys=[n(*v) for v in data];rows.append(keys)
    for a,b in zip(keys,keys[1:]):edge(a,b)
row([('launch',224,214),('gate',1370,219),('surface',1770,216),('vent',2170,232),('spruces',2530,209),('icefall',2900,224),('adit',3180,250)])
row([('west_end',54,598),('market',245,578),('pawn',380,561),('cold',630,545),('iceroom',835,535),('wash',1100,512),('clinic',1330,523),('cold_lip',1580,538),('coldlift',1770,538)])
row([('park',340,911),('dorm',675,915),('school',924,896),('workers',1170,912),('office',1375,902),('plaza',1570,890),('midlift',1770,890),('ration',2000,887),('scangate',2200,874),('shop',2400,882),('canteen',2630,898),('tavern',2900,886)])
row([('exec',335,1233),('home',615,1223),('garden',900,1241),('warmring',1510,1212),('warmlift',1770,1212),('warmgate',2200,1200),('mall',2350,1207),('dining',2510,1217),('bath',2710,1219),('heat',2910,1222)])
row([('cast',1120,1517),('industrialring',1510,1510),('worklift',1770,1510),('lowergate',2200,1530),('industrial',2830,1535)])
row([('ore',1270,1800),('oregate',1510,1806),('orelift',1770,1806),('bottom',2200,1810)])
n('switchback',1330,689);n('bend',1590,782)
edge('cold_lip','switchback','stairs',[(1532,538),(1372,689)]);edge('switchback','bend','stairs',[(1375,689),(1555,782)])
edge('bend','plaza','stairs',[(1570,782),(1458,882),(1520,890)])
for a,b in [('surface','coldlift'),('coldlift','midlift'),('midlift','warmlift'),('warmlift','worklift'),('worklift','orelift')]:edge(a,b,'lift',req='lift')
for a,b in [('scangate','warmgate'),('warmgate','lowergate'),('lowergate','bottom')]:edge(a,b,'stairs',[(2100,(N[a][1]+N[b][1])//2)],'scanned')
edge('market','park','ladder',[(245,711),(340,733)]);edge('park','exec','ladder',[(340,1090),(335,1105)])
for a,to,en,one in [('vent','snow_fan','outside',0),('cold','snow_fan','city',0),('heat','snow_heat','city',0),('industrial','snow_power','city',0),('ore','snow_orefold','camp',0),('adit','snow_orefold','deep',1),('wash','snow_waste','chute',1),('canteen','snow_waste','chute',1)]:
    D.append(dict(at=a,to=to,entry=en,oneway=bool(one)))
A=[dict(at='dorm',flag='badge'),dict(at='office',flag='pass')]
FX=[dict(kind='heater',p=[730,482],size=[39,24]),dict(kind='grow',p=[848,1193],size=[108,33]),dict(kind='lamp',p=[340,832],size=[87,60]),dict(kind='scanner',p=[2220,835]),dict(kind='fog',p=[810,519]),dict(kind='lift',p=[1830,697],travel=135)]
C={'0':(0,380,(200,583)),'300':(300,353,(500,553)),'640':(640,330,(840,535)),'广场':(1370,687,N['plaza']),'折梯':(1160,486,(1360,689)),'暖层':(700,1038,N['garden']),'地表':(1570,13,N['surface']),'货井':(1570,1307,N['worklift']),'矿门':(1070,1597,N['ore'])}
def foot(row,x):
    ps=[N[k] for k in rows[row]]
    return round(np.interp(x,[p[0] for p in ps],[p[1] for p in ps]))
def size(k):
    sx,sy=SC[k];return math.ceil(480+(W-480)*sx),math.ceil(270+(H-270)*sy)
def poly(d,p,c):d.polygon([(round(x),round(y)) for x,y in p],fill=c)
def L(d,p,c,w=1):d.line([(round(x),round(y)) for x,y in p],fill=c,width=w)
def R(d,box,c):d.rectangle(tuple(round(a) for a in box),fill=c)
def ell(d,x,y,rx,ry,c):d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
def save(im,path):
    if path.relative_to(ROOT).as_posix() in json.loads((ROOT/'art/手改清单.json').read_text())['files']:raise RuntimeError(path)
    path.parent.mkdir(parents=True,exist_ok=True);im.save(path)
B=[(1,270,51,34,'stove'),(1,349,83,54,'pawn'),(1,445,108,62,'still'),(1,647,386,146,'cave'),(1,1014,95,174,'stack'),(1,1124,137,47,'wash'),(1,1263,135,66,'clinic'),(2,242,196,102,'park'),(2,565,198,94,'dorm'),(2,750,127,80,'family'),(2,866,126,84,'school'),(2,994,286,107,'row'),(2,1263,316,178,'office'),(2,1870,204,93,'ration'),(2,2345,68,48,'shop'),(2,2500,204,92,'canteen'),(2,2830,121,69,'tavern'),(3,453,269,133,'villa'),(3,800,203,90,'garden'),(3,2190,310,114,'mall'),(3,2500,97,59,'restaurant'),(3,2620,150,76,'bath'),(4,970,207,138,'cast'),(5,1176,147,69,'ore')]
def plan():
    (OUT/'walk.json').write_text(json.dumps(dict(size=[W,H],spawn='cold',nodes=N,paths=E,doors=D,actions=A,effects=FX,layers=[dict(name=k,speed=list(s)) for k,s in SC.items()],cameras=C),ensure_ascii=False,indent=2)+'\n')
    im=Image.new('RGB',(W,H),'#dcd0d7');d=ImageDraw.Draw(im)
    for row_,ks in enumerate(rows):
        ps=[(0,foot(row_,0)),*[N[k] for k in ks],(W,foot(row_,W))]
        poly(d,ps+[(x,y+49) for x,y in ps[::-1]],'#67637b')
    R(d,(1620,129,1858,1813),'#aea7b5');ell(d,1654,483,229,229,'#726c7c');ell(d,1654,483,176,176,'#dcd0d7')
    for row_,x,w,h,k in B:R(d,(x,foot(row_,x)-h,x+w,foot(row_,x)),'#976e78' if row_==3 else '#8d8897')
    for p in E:L(d,p['points'],'#e4bc70' if 'requires' not in p else '#a46748',5)
    for v in [*D,*A]:
        x,y=N[v['at']];ell(d,x,y-6,6,6,'#ca5e56')
    save(im,OUT/'_design/布局.png')
if __name__=='__main__' and '--design' in sys.argv:plan();sys.exit()

S.set_pal('lilac'); S.set_mode('day')
def Cc(l,c=.035,h=301):return from_lch(l,c,h)
ice=[S.col(q,raw=True) for q in (.19,.26,.33,.40,.47,.54,.61,.68,.74,.80,.85,.9)]
steel=[Cc(.157+i*.062,.023+.015*math.sin(i*.39),265+i*3.6) for i in range(11)]
amber=[Cc(.27+i*.085,.037+.029*math.sin(i*.47),18+i*8) for i in range(8)]
leaf=[Cc(.24+i*.066,.043,193-i*7) for i in range(8)]
def compthumb(key):
    im=Image.new('RGBA',(480,270),ice[7 if key=='bright' else 5]);d=ImageDraw.Draw(im);b=1 if key=='bright' else -1
    for xx,yy,w,h in [(17,58,83,94),(124,41,60,137),(37,120,27,75),(202,37,42,172),(390,48,88,126)]:R(d,(xx,yy,xx+w,yy+h),ice[5+b]);R(d,(xx+7,yy+12,xx+w-13,yy+h),ice[4+b])
    cx,cy=(306,77) if key=='bright' else (182,41)
    d.arc((cx-88,cy-88,cx+88,cy+88),-117,199,fill=steel[4],width=15)
    for a in (.16,1.36,2.63,3.76,5.04):L(d,[(cx,cy),(cx+80*math.cos(a),cy+80*math.sin(a))],steel[4],6)
    for x in (cx-7,cx+19):L(d,[(x,0),(x,247)],steel[5],3)
    p=[(0,222),(88,217),(120,197),(179,197),(217,209),(286,210),(350,201),(480,203)];poly(d,p+[(480,270),(0,270)],steel[2])
    for x,y,w,h in [(0,216,66,68),(74,209,74,92),(159,200,45,78)]:
        poly(d,[(x,y),(x,y-h+13),(x+13,y-h),(x+w-14,y-h+2),(x+w,y-h+15),(x+w,y)],steel[4]);R(d,(x+12,y-39,x+32,y-5),steel[1]);R(d,(x+16,y-32,x+25,y-23),amber[4])
    L(d,[(224,211),(340,119),(369,119)],steel[3],7)
    return im
if __name__=='__main__' and '--thumbs' in sys.argv:
    for key in ('mid','bright'):save(compthumb(key),PRE/'thumbs'/('thumb_'+key+'.png'))
    sys.exit()
def mix(a,b,t):
    return tuple(oklab_to_srgb((to_lab(a)*(1-t)+to_lab(b)*t)[None])[0])
def beam(d,a,b,w,col=steel,shade=4):
    x,y=a;u,v=b;ll=max(1,math.hypot(u-x,v-y));ox=-(v-y)/ll*w*.5;oy=(u-x)/ll*w*.5
    pts=[(x-ox,y-oy),(u-ox,v-oy),(u+ox,v+oy),(x+ox,y+oy)]
    poly(d,pts,col[shade]);L(d,pts[:2],col[min(len(col)-1,shade+2)],max(1,round(w*.17)));L(d,pts[2:],col[max(0,shade-2)],max(1,round(w*.22)))
def riv(d,x,y,r=2,c=steel):
    ell(d,x-1,y+1,r+1,r+1,c[2]);ell(d,x,y,r,r,c[5]);L(d,[(x,y-r),(x+r,y-1)],c[8])
def chain(d,x,y,end,c=steel):
    for j in range(round(y),round(end)+1,6):d.ellipse((x-2,j,x+2,j+7),outline=c[3],width=2)
def bulb(d,x,y,z=1):
    ell(d,x,y,5*z,5*z,amber[1]);ell(d,x,y,3*z,3*z,amber[4]);R(d,(x,y-2*z,x+z,y+z),amber[7])
def toothwheel(d,cx,cy,r,p,teeth=True):
    # A cast sheave with concave spokes, heavy rim, cable grooves and inspection screws.
    n=7
    def polar(a,k):return(cx+r*k*math.cos(a),cy+r*k*math.sin(a))
    for a0 in [i*2*math.pi/n+.24 for i in range(n)]:
        poly(d,[polar(a0-.21,.17),polar(a0-.099,.32),polar(a0-.048,.59),polar(a0-.089,.83),polar(a0+.104,.86),polar(a0+.025,.56),polar(a0+.067,.28),polar(a0+.28,.16)],p[4])
        L(d,[polar(a0+.26,.16),polar(a0+.055,.28),polar(a0+.011,.56),polar(a0+.095,.83)],p[6],max(1,round(r*.019)))
    for q,width,idx in [(1,.13,3),(.99,.028,7),(.946,.023,5),(.913,.026,2),(.887,.027,6)]:
        d.ellipse((round(cx-r*q),round(cy-r*q),round(cx+r*q),round(cy+r*q)),outline=p[idx],width=max(1,round(r*width)))
    if teeth:
        for i in range(25):
            a=i*2*math.pi/25
            if i%7==1:continue
            poly(d,[polar(a-.026,.942),polar(a-.026,.985),polar(a+.014,.985),polar(a+.022,.944)],p[4+(i%3==0)])
            if r>100:
                xx,yy=polar(a,.89);ell(d,xx,yy,2,2,p[3])
    for size_,idx in [(.206,2),(.182,6),(.148,3),(.085,5),(.052,2)]:ell(d,cx,cy,r*size_,r*size_,p[idx])
def texture_band(im,k,start,end,seed,fog):
    w,h=im.size;rg=Random(seed); d=ImageDraw.Draw(im);p=[mix(c,ice[9],fog) for c in ice]
    top=[(x,start+7*math.sin(x/92)+4*math.cos(x/37)+3*math.sin(x/13)) for x in range(-8,w+9,4)]
    poly(d,top+[(w,end),(0,end)],p[4])
    # Light coming down the fissure catches one wall of each oblique mineral joint.
    for x in range(-65,w+8,33 if k!='far' else 22):
        xx=x+rg.randint(-8,10);y=round(start+8*math.sin(xx/92)+8);dep=end-y
        wi=rg.randint(23,80);j=rg.uniform(.1,.39)
        q=[(xx,y+2),(xx+wi*.52,y+rg.randrange(4,19)),(xx+wi,y+3),(xx+wi*.68,y+dep*j),(xx+wi*.72,y+dep*.53),(xx+wi*.18,y+dep*.62),(xx+wi*.25,y+dep*.3)]
        poly(d,q,p[rg.choice([4,5,5,6])]);L(d,q[1:4],p[6],2)
    for n in range(ceildiv(w,19)):
        x=rg.randrange(w);y=rg.randrange(start+8,end);ww=rg.randrange(6,36);dy=rg.randrange(2,11)
        poly(d,[(x,y),(x+ww*.4,y-2),(x+ww,y-dy),(x+ww*.75,y-dy+4),(x+ww*.25,y+4)],p[rg.choice((3,4,5,6))])
    return p
def ceildiv(a,b):return (a+b-1)//b
def backgrounds():
    ls={k:Image.new('RGBA',size(k)) for k in SC}
    ls['sky']=Image.open(ROOT/'art/snowfield/sky.png').convert('RGBA')
    for k,top,seed,fog in [('ridge',139,289,.78),('far',159,347,.66),('midfar',172,270,.44),('mid',180,387,.18)]:
        im=ls[k];d=ImageDraw.Draw(im);w,h=im.size;rg=Random(seed)
        if k=='ridge':
            pp=[(x,top-17*math.sin(x/104)-12*math.cos(x/48)-5*math.sin(x/14)) for x in range(-5,w+8,3)]
            poly(d,pp+[(w,h),(0,h)],ice[8]);L(d,pp,ice[9],2);continue
        pal=texture_band(im,k,top,h+2,seed,fog); s=SC[k][0]
        if k=='far':
            for i in range(18):
                x=rg.randrange(w);y=top+rg.randrange(0,11);ht=rg.randrange(8,29);poly(d,[(x-ht*.23,y),(x,y-ht),(x+ht*.31,y)],pal[3])
        if k=='midfar':
            # Rear wall in a deep shaft. As the camera moves this small, structurally separate wheel stays on the opposite bank.
            xx=584;cy=250;toothwheel(d,xx,cy,62,pal,False)
            for off in (-56,55):L(d,[(xx+off,cy-15),(xx+off,h)],pal[4],3)
        if k in ('midfar','mid'):
            # Galleries on the far ice wall have street-widths that recede with distance.
            for row_i,Y in enumerate((530,900,1218,1515,1806)):
                baseline=round((Y-203)*s+132)
                for a in range(-150,w+80,120 if k=='midfar' else 245):
                    x=a+rg.randrange(30,67);wi=rg.randrange(58,96) if k=='midfar' else rg.randrange(124,184)
                    # Leave clear strips instead of a uniform grid.
                    if k=='mid' and x in range(470,700):continue
                    ht=rg.randrange(27,57)
                    poly(d,[(x-11,baseline),(x-4,baseline-ht+10),(x+9,baseline-ht),(x+wi-12,baseline-ht+3),(x+wi,baseline-ht+15),(x+wi,baseline)],pal[3])
                    for j in range(rg.randint(3,7)):
                        xx=x+7+j*max(9,wi//7); yy=baseline-ht+12
                        R(d,(xx,yy,xx+rg.randint(4,9),yy+10),pal[2])
                        if (j+row_i)%4==1:R(d,(xx+2,yy+4,xx+5,yy+8),mix(amber[6],pal[6],.56))
                    beam(d,(x-12,baseline),(x+wi+6,baseline-1),4,pal,4)
    # Through selected breaches in the nearest ice wall the rear galleries and sheave are visible.
    mid=ls['mid'];d=ImageDraw.Draw(mid)
    for i,(x,y,w,h) in enumerate([(550,273,206,167),(838,341,122,204),(1096,370,263,412),(1153,816,231,172),(1560,590,117,154),(438,735,163,99)]):
        q=[(x,y+h),(x-3,y+28),(x+16,y+10),(x+w*.42,y+3),(x+w*.69,y),(x+w-9,y+21),(x+w,y+47),(x+w-7,y+h)]
        poly(d,q,(0,0,0,0));L(d,q[1:7],ice[6],4)
    return ls
def spray_tree(im,x,y,h,r,seed):
    f,s,b=S.tree_pals(.08,.34,nf=5,ns=6,span_f=.10,span_s=.18,L_bark=.1)
    spr=Image.fromarray(S.snow_tree(h,r,seed,f,s,b,kind='fir' if seed%3==0 else 'spruce',detail=2,load=1.15+seed%7*.06,vary=.93,ragged=.17))
    im.alpha_composite(spr,(x-spr.width//2,y-spr.height+1))
def coldpin(d,x,y,s=1):
    # Split ore company stamp, a crystal over a cut ring.
    poly(d,[(x-6*s,y),(x-1*s,y-7*s),(x+5*s,y-1*s),(x+1*s,y+4*s)],ice[8]);L(d,[(x-8*s,y+1*s),(x-6*s,y+6*s),(x+4*s,y+7*s),(x+8*s,y+2*s)],ice[7],max(1,s))
def icepiece(d,x,y,w,h,r):
    xx=x+w*r.uniform(.28,.72)
    p=[(x,y),(x+w*.17,y+3),(xx,y+h),(x+w*.83,y+max(3,h*.27)),(x+w,y)]
    poly(d,p,ice[r.choice([5,6,7])]);poly(d,[p[2],p[3],p[4],(xx+1,y-1)],ice[r.choice([8,9])]);L(d,[p[2],p[3]],ice[9])
def hatch(d,x,y,w,h,gl=0,view=False):
    p=[(x,y+h),(x,y+7),(x+7,y),(x+w-6,y),(x+w,y+6),(x+w,y+h)]
    poly(d,p,steel[1]);L(d,p[1:5],steel[7],3);L(d,[p[4],p[5]],steel[3],3)
    if view:
        poly(d,[(x+5,y+h-3),(x+5,y+9),(x+9,y+5),(x+w-6,y+5),(x+w-4,y+h-3)],(0,0,0,0))
    if gl:
        R(d,(x+6,y+9,x+w-6,y+h-7),amber[2]);R(d,(x+w*.35,y+min(12,h//2),max(x+w*.35,x+w-7),max(y+min(12,h//2),y+h-9)),amber[5]);L(d,[(x+w*.63,y+7),(x+w*.63,y+h-6)],steel[3],2)
def cloth(d,x,y,k=0):
    p=[(x,y),(x+4,y-2),(x+8,y),(x+14,y+1),(x+20,y+12),(x+16,y+15),(x+12,y+7),(x+14,y+28+k*2),(x+1,y+28),(x+2,y+10),(x-2,y+17),(x-5,y+13)]
    poly(d,p,steel[2+k%3]);L(d,p[:4],ice[7],2);L(d,[p[6],p[7]],steel[5]);R(d,(x+7,y+5,x+8,y+12),ice[6])
def lamp(d,x,y):
    L(d,[(x,y-9),(x,y-4)],steel[3]);poly(d,[(x-5,y),(x-4,y-4),(x+3,y-5),(x+6,y)],steel[2]);ell(d,x,y+2,3,4,amber[4]);R(d,(x,y+1,x+1,y+3),amber[7])
def person(d,x,y,h,seed):
    r=Random(seed);w=round(h*.24);shirt=steel[r.choice((2,3,4))];head=ice[r.choice((3,4,5))]
    ell(d,x+1,y-h+4,w*.63,4.6,head)
    poly(d,[(x-w+1,y-h+11),(x,y-h+6),(x+w-1,y-h+8),(x+w+1,y-h*.4),(x+w-1,y-1),(x+1,y),(x-1,y-h*.3),(x-2,y),(x-w,y)],shirt)
    poly(d,[(x-w+1,y-h+12),(x-w-2,y-h*.43),(x-w+1,y-h*.36),(x-w+4,y-h*.58)],steel[3])
    L(d,[(x-w*.5,y-h+5),(x+1,y-h+2),(x+w*.63,y-h+5)],ice[6],2)
def house_shell(d,x,y,w,h,typ,rg):
    styles={
        'cave':[(0,1),(.01,.46),(.07,.29),(.23,.25),(.33,.07),(.45,.05),(.59,.12),(.76,0),(.85,.02),(.98,.28),(1,1)],
        'office':[(0,1),(.01,.58),(.11,.52),(.13,.22),(.28,.19),(.32,.08),(.46,.08),(.53,.02),(.74,0),(.79,.15),(.91,.19),(.92,.44),(1,.5),(1,1)],
        'stack':[(0,1),(.02,.7),(.07,.69),(.09,.4),(.17,.4),(.19,.04),(.60,0),(.83,.06),(.84,.38),(.93,.38),(.95,.8),(1,.81),(1,1)],
        'park':[(0,1),(0,.68),(.08,.64),(.14,.24),(.31,.05),(.6,0),(.85,.11),(.92,.29),(.98,.64),(1,1)],
        'garden':[(0,1),(0,.55),(.1,.36),(.25,.21),(.53,0),(.73,.05),(.9,.18),(1,.40),(1,1)],
        'villa':[(0,1),(.01,.37),(.08,.29),(.3,.23),(.36,.05),(.72,.01),(.88,.13),(.91,.31),(.99,.38),(1,1)],
        'mall':[(0,1),(0,.28),(.05,.19),(.29,.18),(.35,.06),(.74,.02),(.87,.11),(.91,.28),(1,.30),(1,1)]}
    profile=styles.get(typ,[(0,1),(0,rg.uniform(.18,.49)),(.08,.09),(.3,.06),(.66,0),(.89,.08),(1,.23),(1,1)])
    p=[(x+t*w,y-h+v*h) for t,v in profile]
    glow=typ in ('villa','mall','garden','restaurant','bath');c=ice if typ in ('cave','clinic','wash') else steel
    body=c[4 if glow else 3];poly(d,p,body);L(d,p[1:-1],c[6 if not glow else 7],4)
    # The panel field is clipped to the individual wall contour rather than spilling over adjoining roofs.
    for i in range(max(2,int(w/26))):
        u=rngpoint=rg.uniform(.10,.8);v=rg.uniform(.51,.85);xx=x+w*u; yy=y-h+h*v; wi=rg.randrange(6,26)
        poly(d,[(xx,yy),(xx+wi*.35,yy-2),(xx+wi,yy-3),(xx+wi*.73,yy+1),(xx+wi*.3,yy+4)],c[4 if i%4 else 5])
    return c

def bed(d,x,y,k=3):
    for j in range(k):
        Y=y-j*10;R(d,(x,Y-3,x+23,Y),steel[2]);R(d,(x+2,Y-4,x+10,Y-3),ice[7]);R(d,(x+11,Y-5,x+21,Y-2),steel[5])
    for a in (0,23):L(d,[(x+a,y+3),(x+a,y-k*10)],steel[4],2)
def coatroom(d,x,y,w,h):
    L(d,[(x+1,y+1),(x+w*.58,y+7),(x+w-1,y-1)],ice[7],2)
    for i,t in enumerate((.13,.38,.61,.78)):
        cloth(d,round(x+w*t),round(y+3+math.sin(t*math.pi)*3),i%3)
def tree_branch(d,x,y,h,intensity=1):
    p=[(x-4,y),(x-3,y-h*.49),(x+1,y-h*.67),(x+6,y-h),(x+8,y-h+1),(x+6,y-h*.46),(x+3,y)]
    poly(d,p,leaf[2]);rng=Random(x+int(y))
    for j in range(7):
        v=j/8;dx=(j%2*2-1)*rng.randrange(7,17)*(1-v*.5);yy=y-h*(.3+.6*v)
        L(d,[(x,yy+4),(x+dx*.5,yy-2),(x+dx,yy-7)],leaf[3],2)
        ell(d,x+dx,yy-9,max(2,7-4*v),4,leaf[4+j%2]);ell(d,x+dx+2,yy-11,3,2,leaf[6])
def facade(im,row_i,x,w,h,k):
    d=ImageDraw.Draw(im);rg=Random(x);y=foot(row_i,x+w//2)+3;c=house_shell(d,x,y,w,h,k,rg)
    if k=='cave':
        for j,(u,v,ww,hh) in enumerate([(.04,.62,46,41),(.20,.50,71,58),(.42,.35,49,38),(.59,.55,63,50),(.79,.40,38,49),(.12,.82,39,27),(.36,.75,67,40),(.68,.80,92,25)]):
            xx=x+int(w*u); top=y-h+int(h*v);hatch(d,xx,top,ww,hh,gl=j in (1,4));L(d,[(xx-4,top+hh+1),(xx+ww+1,top+hh+1)],ice[6],2)
            if j==1:coatroom(d,xx+8,top+29,41,23)
            if j==7:bed(d,xx+6,top+23,1);lamp(d,xx+ww-10,top+8)
        for xx in (x+123,x+305):
            L(d,[(xx,y-4),(xx,y-81)],steel[4],3);L(d,[(xx+9,y-4),(xx+9,y-81)],steel[3],2)
            for j in range(9):L(d,[(xx,y-8-j*8),(xx+9,y-8-j*8)],ice[6],2)
        for xx,yy in [(x+28,y-87),(x+211,y-91),(x+313,y-128)]:
            for a in range(4):icepiece(d,xx+a*5,yy,4+rg.randrange(3),5+rg.randrange(10),rg)
    elif k in ('stack','row','dorm'):
        floors=5 if k=='stack' else 3 if k=='dorm' else 2
        for j in range(floors):
            by=y-j*(h//(floors+1))-4
            for i in range(2 if k=='stack' else 4):
                xx=x+int(w*(.17+i*(.34 if k=='stack' else .18)));yy=by-20
                hatch(d,xx,yy,max(13,int(w*.13)),18,gl=(j+i)%5==0)
                if k=='dorm':bed(d,xx+2,by-2,1)
            if j>0:beam(d,(x+w*.12,by+3),(x+w*.86,by+3),4)
        if k=='stack':coatroom(d,x+7,y-68,w-23,24)
        if k=='dorm':
            hatch(d,x+84,y-47,32,46);R(d,(x+103,y-30,x+113,y-20),ice[6]);L(d,[(x+106,y-27),(x+110,y-27)],steel[4])
    elif k in ('office','ration'):
        # An inset civic counter, a returning bank of queue rails, and an overhead town-pipe diagram.
        for u in (.10,.27,.46,.69,.85):
            xx=round(x+w*u); hatch(d,xx,y-68,min(35,w//7),32,gl=k=='office' and u==.69)
            beam(d,(xx-2,y-34),(xx+min(35,w//7)+3,y-34),5)
        if k=='office':
            px=x+int(w*.34);py=y-int(h*.72)
            poly(d,[(px-6,py+2),(px,py-5),(px+100,py-5),(px+107,py+2),(px+104,py+31),(px,py+31)],steel[2])
            for n,(ww,base_) in enumerate([(66,6),(87,13),(49,20)]):
                L(d,[(px+8,py+base_),(px+18,py+base_),(px+21,py+base_-3),(px+ww,py+base_-3)],ice[6+n%2],2)
            coldpin(d,x+w-38,y-88,2)
        ids=[(.16,27),(.35,35),(.59,31),(.79,38)]
        for idx,(u,jj) in enumerate(ids):
            if k=='ration' or idx<2:person(d,round(x+w*u),y-1,jj,idx+953)
        for a in (.02,.28,.62,.93):
            xx=x+w*a;L(d,[(xx,y-1),(xx,y-14)],steel[3],3);ell(d,xx,y-14,2,2,steel[7])
    elif k=='park':
        cx=x+w//2; cy=y-h+21
        for rad,cc in [(50,steel[2]),(47,steel[6]),(41,amber[3]),(33,amber[5]),(22,amber[6])]:
            d.pieslice((cx-rad,cy-rad//2,cx+rad,cy+rad//2),0,180,fill=cc)
        tree_branch(d,x+41,y-6,42);beam(d,(x+64,y-15),(x+w-16,y-15),7)
        for xx in (x+71,x+w-21):R(d,(xx,y-14,xx+4,y),steel[3])
        person(d,x+109,y,27,302)
    elif k in ('garden','villa','mall','restaurant','bath'):
        for i in range(max(2,w//52)):
            xx=x+14+i*45;hh=int(h*.48);yy=y-hh-10
            if k in ('villa','mall','restaurant'):hatch(d,xx,yy,34,hh,gl=i%4==0,view=i%4!=0)
            else:
                hatch(d,xx,yy,35,hh);R(d,(xx+4,yy+6,xx+31,yy+hh-3),mix(leaf[4],ice[7],.55))
            if k in ('garden','villa','mall') and i%3!=2:tree_branch(d,xx+18,yy+hh-2,hh*.65)
            if k=='restaurant':
                R(d,(xx+4,yy+28,xx+28,yy+31),ice[8]);L(d,[(xx+8,yy+31),(xx+8,yy+39)],steel[3],2)
        if k=='bath':
            d.pieslice((x+8,y-38,x+w-10,y+10),0,180,fill=ice[6]);R(d,(x+13,y-18,x+w-15,y-12),ice[8])
        if k=='mall':coldpin(d,x+w-32,y-h+27)
    elif k in ('pawn','stove','still','canteen','tavern','shop'):
        if k in ('pawn','stove','still'):
            yy=y-h+8;poly(d,[(x-5,yy+3),(x+w*.37,yy-1),(x+w-1,yy+1),(x+w+4,yy+11),(x+w*.72,yy+10),(x+w*.3,yy+16),(x-9,yy+12)],ice[5])
        width=min(w-17,77);hatch(d,x+8,y-min(h-12,47),width,min(h-14,43))
        by=y-11
        if k=='still' or k=='canteen':
            for z in range(2):
                xx=x+23+z*27;ell(d,xx,by-9,10+z,9+z,steel[5]);R(d,(xx-9,by-12,xx+10,by-9),ice[6])
                L(d,[(xx,by-15),(xx+6,by-21),(xx+5,by-25)],ice[5],2)
        elif k=='pawn' or k=='shop':
            for j in range(4):
                xx=x+13+j*8;R(d,(xx,by-j%3*3-8,xx+5,by),steel[4+j%3]);ell(d,xx+2,by-10-j%3*3,1,2,ice[7])
        else:
            lamp(d,x+w-16,y-h+18);beam(d,(x+9,by),(x+w-8,by),4)
            if k=='tavern':ell(d,x+47,by-12,11,9,steel[1]);ell(d,x+47,by-12,4,3,amber[3])
        if k=='canteen':person(d,x+92,y-2,35,876)
    elif k in ('clinic','school','family','wash','cast','ore'):
        if k=='wash':coatroom(d,x+5,y-h+8,w-10,28)
        elif k=='clinic':
            hatch(d,x+10,y-49,71,44);bed(d,x+15,y-4,1);bed(d,x+51,y-4,1);R(d,(x+95,y-43,x+116,y-24),ice[6]);L(d,[(x+105,y-39),(x+105,y-28)],steel[4],3);L(d,[(x+99,y-34),(x+112,y-34)],steel[4],3)
        elif k=='school':
            hatch(d,x+8,y-63,w-16,60);R(d,(x+24,y-52,x+83,y-31),steel[3]);L(d,[(x+31,y-44),(x+39,y-48),(x+52,y-42),(x+68,y-48)],ice[6]);beam(d,(x+16,y-15),(x+66,y-15),4)
        elif k=='family':hatch(d,x+13,y-51,39,49,gl=True);coatroom(d,x+61,y-50,46,20)
        elif k=='ore':
            for j in range(6):
                xx=x+9+j*17;R(d,(xx,y-44,xx+15,y-1),steel[4]);R(d,(xx+2,y-41,xx+12,y-35),steel[2]);bulb(d,xx+7,y-25)
        else:
            hatch(d,x+33,y-84,95,81);d.pieslice((x+50,y-51,x+110,y+17),180,360,fill=amber[4]);L(d,[(x+48,y-13),(x+91,y-15),(x+128,y-7),(x+161,y-7)],amber[5],4)
    if k not in ('garden','park','wash'):
        for i in range(max(2,w//75)):
            xx=x+rg.randrange(8,w-6);yy=y-rg.randrange(3,max(h//3,5));riv(d,xx,yy,1)
def surface(im):
    d=ImageDraw.Draw(im);rg=Random(881)
    for i,x in enumerate((25,64,336,648,703,1150,1955,2015,2310,2415,2474,2590,2710,2980,3040,3265,3360)):
        hh=rg.randrange(68,169);spray_tree(im,x,foot(0,x)+2,hh,round(hh*rg.uniform(.14,.28)),881+i)
    # The launch towers share the same geometry as the hoist's split jaws.
    for i,x in enumerate((196,468,798)):
        y=foot(0,x);hh=(149,128,141)[i]
        for z in ((-28,-10),(31,7)):
            beam(d,(x+z[0],y+2),(x+z[1],y-hh+12),9);beam(d,(x+z[0],y-38),(x+z[1],y-hh*.53),6)
        poly(d,[(x-15,y-44),(x-16,y-hh+33),(x-8,y-hh+10),(x-1,y-hh),(x+11,y-hh+10),(x+17,y-hh+32),(x+14,y-42)],steel[5]);L(d,[(x+7,y-hh+10),(x+10,y-hh+26),(x+9,y-51)],ice[8],4);coldpin(d,x,y-77)
    x=2170;y=foot(0,x);d.pieslice((x-75,y-90,x+75,y+40),180,360,fill=steel[4]);d.pieslice((x-63,y-80,x+63,y+30),180,360,fill=steel[1])
    for dx in (-43,-18,14,34):beam(d,(x+dx,y-42),(x+dx+10,y-6),4)
    for a in (x-63,x+37):icepiece(d,a,y-49,16,22,rg)
    for X in (1330,3190):
        y=foot(0,X);w=100;h=59
        poly(d,[(X-w*.5,y),(X-w*.46,y-h+15),(X-w*.29,y-h),(X+w*.26,y-h-5),(X+w*.43,y-h+9),(X+w*.46,y)],ice[5])
        hatch(d,X-19,y-41,39,41,gl=X<2000)
        if X>2000:
            beam(d,(X-26,y-12),(X+29,y-35),7);beam(d,(X-22,y-37),(X+27,y-18),5)
    # Hoist crown exposed above the ice; the ground cable visibly continues down to the large wheel.
    for x,u in [(1504,1635),(1917,1798)]:beam(d,(x,foot(0,x)+3),(u,23),19)
    beam(d,(1639,141),(1655,97),12);beam(d,(1655,97),(1708,61),9);beam(d,(1861,141),(1814,85),12);beam(d,(1814,85),(1725,62),8);beam(d,(1626,28),(1812,28),17);toothwheel(d,1708,61,39,steel)
    for x in (1670,1746):L(d,[(x,63),(x,216)],steel[3],4)
def floors(im):
    d=ImageDraw.Draw(im);rg=Random(901);sw=im.width
    for i,ks in enumerate(rows):
        xs=list(range(-4,W+10,4));top=[(x,foot(i,x)) for x in xs]
        if i==0:
            bot=[(x,y+30+int(7*math.sin(x/48)+3*math.sin(x/14))) for x,y in top];poly(d,top+bot[::-1],ice[4])
            for j in range(3):L(d,[(x,y+j*2) for x,y in top],ice[9-j],2)
            for x in range(0,W,18):
                y=foot(0,x);icepiece(d,x,y+22,rg.randrange(7,27),rg.randrange(6,28),rg)
        else:
            # Narrow ledges jut out into the central void. Thick buttresses remain against the walls.
            bot=[(x,y+(9 if 1300<x<2050 else 20)+int(2*math.cos(x/41))) for x,y in top];poly(d,top+bot[::-1],steel[2])
            L(d,top,ice[6 if i!=1 else 8],2)
            for x in range(17,W,37):
                yy=foot(i,x);w=rg.randrange(8,26)
                L(d,[(x,yy+4),(x+w*.3,yy+3),(x+w,yy+3)],steel[5],2)
            for x in range(26,W,103):
                yy=foot(i,x); beam(d,(x,yy+5),(x-8,yy+26),6);beam(d,(x-8,yy+26),(x+28,yy+9),4)
            if i==1:
                for x in range(2,1340,28):icepiece(d,x,foot(i,x)+17,rg.randrange(8,23),rg.randrange(8,37),rg)
def rack(im):
    d=ImageDraw.Draw(im);p=steel
    # Twin cage guides. Every layer has a door and the same pair of parallel cable grooves.
    for x in (1640,1862):
        beam(d,(x,1830),(x,139),20);L(d,[(x+4,140),(x+4,1831)],ice[6],3)
        for y in range(177,1840,67):beam(d,(x-11,y),(x+11,y),6);riv(d,x+4,y,2)
    for x in (1742,1750,1788,1797):L(d,[(x,162),(x,1811)],steel[3 if x%2 else 4],3)
    cx,cy=1654,483
    for a,b in [((1360,550),(cx,cy)),((1581,797),(cx,cy)),((cx,cy),(1911,306))]:beam(d,a,b,19)
    toothwheel(d,cx,cy,228,steel)
    # The massive skip is closed at the bottom and plated on the protected side.
    for xx,yy,h,wi in [(1707,271,126,82),(1802,1002,153,73),(1691,1408,190,102)]:
        beam(d,(xx+wi*.48,yy-33),(xx+wi*.48,yy+2),7)
        poly(d,[(xx,yy),(xx+wi,yy-3),(xx+wi-4,yy+h-21),(xx+wi*.74,yy+h),(xx+wi*.2,yy+h-9),(xx+1,yy+h-26)],steel[4])
        poly(d,[(xx+wi*.61,yy),(xx+wi-2,yy-3),(xx+wi-5,yy+h-21),(xx+wi*.72,yy+h),(xx+wi*.59,yy+h-18)],steel[6])
        for z in (.17,.65):beam(d,(xx,yy+h*z),(xx+wi,yy+h*z-2),6)
        coldpin(d,xx+wi//2,yy+45)
    for i,y in enumerate((216,538,890,1212,1510,1806)):
        hatch(d,1737,y-58,66,58,view=True);L(d,[(1746,y-51),(1746,y-6)],steel[4],3)
        beam(d,(1745,y-50),(1797,y-50),4);beam(d,(1741,y-10),(1798,y-10),4)
        for j in range(4):
            xx=1752+j*10;L(d,[(xx,y-50),(xx+8,y-11)],steel[4],2)
        riv(d,1798,y-51,2)
def tracks(im):
    d=ImageDraw.Draw(im);r=Random(92)
    for e in E:
        if e['kind'] not in ('ladder','stairs'):continue
        for (x,y),(u,v) in zip(e['points'],e['points'][1:]):
            if e['kind']=='ladder':
                for z in (-7,7):beam(d,(x+z,y),(u+z,v),4)
                n=max(1,round(math.hypot(u-x,v-y)/11))
                for i in range(n):
                    a=i/n;xx=x+(u-x)*a;yy=y+(v-y)*a;L(d,[(xx-6,yy),(xx+7,yy)],ice[6],2)
            else:
                beam(d,(x,y+6),(u,v+6),11)
                n=max(1,round(max(abs(v-y)/4.,abs(u-x)/20)))
                for i in range(n):
                    a=i/n;z=(i+1)/n;xx=x+(u-x)*a;yy=y+(v-y)*a
                    L(d,[(xx,yy),(x+(u-x)*z,yy)],ice[6],2)
                for i in range(0,n,max(1,n//4)):
                    a=i/n;xx=x+(u-x)*a;yy=y+(v-y)*a;L(d,[(xx,yy-1),(xx,yy-17)],steel[3],2)
                L(d,[(x,y-18),(u,v-18)],steel[4],2)
def portals(im):
    d=ImageDraw.Draw(im)
    for k in ('cold','wash','canteen','heat','industrial','ore','scangate','warmgate','lowergate'):
        x,y=N[k]
        if k in ('wash','canteen'):
            poly(d,[(x-24,y-1),(x-27,y-24),(x-14,y-34),(x+20,y-33),(x+25,y-19),(x+19,y)],steel[4]);poly(d,[(x-18,y-20),(x-10,y-27),(x+17,y-27),(x+12,y-13),(x-10,y-13)],steel[1]);beam(d,(x-19,y-9),(x+16,y-8),4)
        elif k in ('cold','heat','industrial','ore'):
            hatch(d,x-25,y-60,49,60);linep=[(x-27,y-10),(x-30,y-49),(x-17,y-65),(x+21,y-64),(x+29,y-48)]
            L(d,linep,ice[5],6);coldpin(d,x+16,y-49);lamp(d,x-18,y-51)
        else:
            beam(d,(x-23,y),(x-22,y-63),7);beam(d,(x+23,y),(x+23,y-63),8)
            beam(d,(x-24,y-63),(x+24,y-63),8);bulb(d,x+20,y-39);R(d,(x+17,y-31,x+25,y-22),steel[2])
def fronts(im):
    d=ImageDraw.Draw(im)
    for x,y in ((170,649),(750,716),(1998,839),(2221,983),(1370,1510),(3650,1690),(2900,2117)):
        beam(d,(x-45,y+76),(x+11,y+13),17);beam(d,(x+11,y+13),(x+66,y+72),16)
        for a,b in ((x-9,y+30),(x+30,y+39)):riv(d,a,b,3)
def blockface(d,x,y,w,h,p,k=3):
    poly(d,[(x,y),(x+w*.35,y-2),(x+w,y-1),(x+w-3,y+h-5),(x+w*.44,y+h),(x+2,y+h-3)],p[k])
def ledges(im):
    d=ImageDraw.Draw(im);rg=Random(1762)
    for row in range(6):
        for lo,hi in ([(0,1430),(1925,W)] if row!=0 else [(0,1613),(1883,W)]):
            heights=[(x,foot(row,x)) for x in range(lo,hi+1,4)]
            depth=88 if row in (0,5) else 60 if row in (1,3) else 44
            bottom=[(x,y+depth+round(9*math.sin(x/39)+7*math.sin(x/16)+3*math.sin(x/8))) for x,y in heights]
            p=ice if row<4 else steel
            poly(d,heights+bottom[::-1],p[3]);L(d,bottom,p[2],3)
            for j in range(5):
                z=4+j*(depth*.19)
                path=[(x,y+z+3*math.sin(x/(31+3*j)+j)+4*math.cos(x/16+j*.6)) for x,y in heights]
                L(d,path,p[6-j//2],1 if j%2 else 3)
            for x,y in bottom[4::7]:
                dd=rg.randint(10,28);ww=rg.randint(5,22)
                if row<4:icepiece(d,x,y-3,ww,dd,rg)
                else:poly(d,[(x-ww,y-3),(x+ww,y-4),(x+ww*.37,y+dd*.6),(x-3,y+dd)],steel[3])
            for x,y in heights[9::6]:
                v=rg.randint(7,depth-8);w=rg.randrange(7,24)
                poly(d,[(x,y+v),(x+w*.23,y+v-3),(x+w,y+v-4),(x+w*.7,y+v),(x+3,y+v+3)],p[rg.choice((3,4,5))])
                if rg.random()<.31:L(d,[(x+1,y+4),(x+5,y+v*.23),(x-2,y+v*.55),(x+7,y+v)],p[2],2)
def wallworks(im):
    d=ImageDraw.Draw(im);rg=Random(2992);w,h=im.size
    # Contour and cable shadows give the cut wall three physical depths.
    for row_i,Y in enumerate((530,900,1218,1515,1806)):
        by=round((Y-203)*.62+132)
        for a in range(-150,w+80,245):
            x=a+rg.randrange(28,62)
            for j in range(rg.randrange(2,5)):
                xx=x+15+j*27;L(d,[(xx,by+2),(xx+4,by+9),(xx+1,by+22+7*j)],ice[4],3)
        for group in range(w//118):
            xx=group*118+rg.randrange(0,50);yy=by-49+rg.randrange(-34,17)
            curve=[(xx-18,yy),(xx-9,yy-6),(xx+17,yy-3),(xx+24,yy-8),(xx+49,yy-14)]
            L(d,curve,ice[5],3);L(d,[(x,y-2) for x,y in curve[1:4]],ice[7],2)
    # First cold doorstep truly overlooks the other side: carve a broader opening for the rear sheave.
    q=[(505,257),(520,235),(540,221),(575,217),(606,221),(646,244),(662,262),(670,321),(659,368),(530,382),(514,358)]
    poly(d,q,(0,0,0,0));L(d,q[:7],ice[7],5)
def interior_items(im):
    d=ImageDraw.Draw(im);x=647;w=386;h=146;y=foot(1,x+w//2)+3
    for u,v,ww,hh in [(.04,.62,46,41),(.42,.35,49,38),(.59,.55,63,50),(.36,.75,67,40)]:
        xx=round(x+w*u);yy=round(y-h+h*v);R(d,(xx+6,yy+7,xx+ww-4,yy+hh-3),steel[2])
        L(d,[(xx+6,yy+hh-4),(xx+6,yy+12),(xx+12,yy+5),(xx+ww-6,yy+5)],ice[4],3)
        if u==.42:
            bed(d,xx+9,yy+hh-3,2);lamp(d,xx+ww-9,yy+10)
        elif u==.59:
            beam(d,(xx+9,yy+hh-13),(xx+40,yy+hh-13),4);R(d,(xx+13,yy+hh-22,xx+23,yy+hh-13),steel[4]);ell(d,xx+17,yy+hh-23,4,2,amber[3])
        else:
            R(d,(xx+9,yy+15,xx+17,yy+25),ice[6]);R(d,(xx+12,yy+17,xx+15,yy+22),steel[4]);ell(d,xx+ww-13,yy+hh-8,7,4,steel[3])
    xx=800;y=foot(3,900)+3
    for j in range(7):
        bx=xx+12+j*25;by=y-5
        poly(d,[(bx,by-8),(bx+21,by-8),(bx+19,by),(bx+2,by)],amber[2])
        for z in range(3):
            tx=bx+5+z*5;yy=by-10-z%2*2;ell(d,tx,yy,3,2,leaf[5]);L(d,[(tx,yy+2),(tx+1,yy+7)],leaf[3])
    L(d,[(xx+6,y-9),(xx+18,y-9),(xx+22,y-3),(xx+176,y-3),(xx+188,y-15)],amber[4],3);riv(d,xx+22,y-4,2)
def plaza_bodies(im):
    d=ImageDraw.Draw(im)
    xs=[1480,1501,1520,1588,1608,1627,1655,1671,1708,1726]
    for j,x in enumerate(xs):
        y=foot(2,x);height=(28,33,25,39,32,34,30,25,40,34)[j]
        person(d,x,y-1,height,j*42+17)
        if j in (1,4,6):
            R(d,(x+3,y-height//2,x+9,y-height//2+6),ice[6]);L(d,[(x+5,y-height//2+2),(x+7,y-height//2+2)],steel[3])
    for x in (1578,1617,1664,1701):
        y=foot(2,x);beam(d,(x,y),(x+1,y-14),3);ell(d,x+1,y-15,2,2,ice[6])
    L(d,[(1578,875),(1597,879),(1617,874),(1643,878),(1664,874),(1681,878),(1701,874)],steel[4],2)
    x,y=N['switchback'];beam(d,(x+11,y+4),(x+47,y+49),9);beam(d,(x+47,y+49),(x+64,y+9),8)
    for xx in (1440,1620,1703):
        yy=foot(2,xx);lamp(d,xx,yy-67);beam(d,(xx+1,yy-73),(xx+1,yy-10),3)
def oreload(im):
    d=ImageDraw.Draw(im);r=Random(255)
    for xx,yy,h,wi in [(1707,271,126,82),(1802,1002,153,73),(1691,1408,190,102)]:
        for j in range(9):
            x=xx+7+j*(wi-12)/9;y=yy+1;rr=r.randrange(7,16)
            poly(d,[(x-6,y+3),(x-5,y-rr*.64),(x+1,y-rr),(x+8,y-rr*.73),(x+13,y+2)],steel[3]);L(d,[(x-4,y-rr*.65),(x+1,y-rr),(x+8,y-rr*.73)],ice[7],2)
        for z in (.28,.72):
            Y=yy+h*z
            L(d,[(xx+6,Y),(xx+wi*.5,Y-3),(xx+wi-7,Y-2)],steel[2],2)
            for x in (xx+6,xx+wi-9):riv(d,x,Y,2)
        for off in (13,23,71):
            x=xx+off;y=yy+23
            L(d,[(x,y),(x+3,y+6),(x+2,y+21),(x+6,y+25)],amber[2],2)
    for j in range(8):
        x=1315+j*12;y=foot(5,x)-2;hh=r.randrange(8,27)
        poly(d,[(x-8,y),(x-6,y-hh*.68),(x+2,y-hh),(x+8,y-hh*.81),(x+12,y)],steel[3]);L(d,[(x-2,y-2),(x+2,y-hh*.45),(x+6,y-hh*.53),(x+6,y-hh*.7)],ice[7],2)
def skin(im,role):
    # Large irregular facets follow geological pressure and right-hand light. Nothing is scattered as point noise.
    a=np.asarray(im).copy();h,w=a.shape[:2];colors={tuple(c) for c in (ice+steel)};pairs={}
    for c in colors:
        lab=to_lab(c);pairs[c]=[tuple(oklab_to_srgb((lab+np.array([v,v*.029,-v*.068]))[None])[0]) for v in [-.061,-.032,0,.034,.062]]
    for yoff in range(0,h,96):
        mm=a[yoff:yoff+96];Y,X=np.mgrid[yoff:yoff+mm.shape[0],:w]
        if role=='main': field=.7*np.sin(X/54+Y/39+.66*np.sin(Y/47))+.49*np.cos(X/132-Y/45)+.38*np.sin((X+1.8*Y)/30)+.18*np.cos(X/17+Y/45)
        else:field=.7*np.sin(X/99+Y/55)+.32*np.cos(X/53+Y*.012+np.sin(X*.02))+.56*np.cos((X+Y*.7)/70)
        idx=np.digitize(field,[-.99,-.39,.34,.96]);old=mm[:,:,:3].copy()
        for c,tab in pairs.items():
            mask=(old[:,:,0]==c[0])&(old[:,:,1]==c[1])&(old[:,:,2]==c[2])&(mm[:,:,3]>0)
            if np.any(mask):mm[mask,:3]=np.array(tab)[idx[mask]]
    return Image.fromarray(a)
def fixedfront(im):
    d=ImageDraw.Draw(im)
    # Only the rooted buttress remains in each cropped foreground passage; no free-floating chevron.
    for x,y in [(6,535),(899,659),(2027,840),(2297,1120),(1240,1530),(3620,1710)]:
        beam(d,(x-7,y+120),(x+3,y+36),13)
        beam(d,(x+3,y+36),(x+24,y+4),11);beam(d,(x+24,y+4),(x+35,y+86),13)
        poly(d,[(x-19,y+99),(x+39,y+93),(x+55,y+105),(x+55,y+118),(x-18,y+119)],steel[1])
        riv(d,x+23,y+9,2)


def nearcables(im):
    d=ImageDraw.Draw(im);w,h=im.size
    for x,n in [(15,0),(890,1),(2095,2),(3111,3),(4241,4)]:
        pts=[(x,0),(x-3,180),(x+4,395),(x+4,584),(x-2,687),(x-2,961),(x+6,1157),(x+6,1696),(x-4,h)]
        L(d,pts,steel[1],8 if n%2==0 else 5);L(d,[(u+2,v) for u,v in pts],steel[3],2)
        for Y in (156,441,611,952,1290,1561,1987):
            R(d,(x-5,Y,x+8,Y+5),steel[3]);R(d,(x+5,Y-2,x+8,Y+8),steel[4])
def region_brightness(im):
    # Broad sources have five angular bands. They sit behind inhabited silhouettes.
    a=np.array(im);h,w=a.shape[:2]; old=a[:,:,:3].copy()
    Y,X=np.mgrid[:h,:w]
    spots=[(360,320,185,113),(645,415,167,168),(1180,519,287,166),(678,779,167,103),(1384,921,171,127),(1008,1104,130,106)]
    exposure=np.zeros((h,w),float)
    for xx,yy,rx,ry in spots:
        u=(X-xx)/rx;v=(Y-yy)/ry;dist=abs(u+.19*v)*.68+abs(v+u*.19)*.67+np.maximum(abs(u),abs(v))*.27
        exposure+=np.maximum(0,1.2-dist)
    seam=np.cos(X*.022+Y*.016+.8*np.sin(Y*.026))*.28+np.cos(Y*.035-X*.013)*.16
    field=np.clip(np.floor((exposure+seam)*3),-2,4).astype(int)
    # Use the scene's real colour set and precompute each transfer in OKLab.
    ca,inv=np.unique(old.reshape(-1,3),axis=0,return_inverse=True);labs=np.array([to_lab(c) for c in ca]); lut=[]
    for j in range(-2,5):
        adj=labs.copy();adj[:,0]+=j*.034;adj[:,1]-=j*.0016;adj[:,2]-=j*.0016;lut.append(oklab_to_srgb(adj))
    a[:,:,:3]=np.asarray(lut)[field+2,inv.reshape(h,w)];return Image.fromarray(a)
def pipes_and_traffic(im):
    d=ImageDraw.Draw(im); rg=Random(375)
    # Cold pipe lane; restrained repeated flange shapes show that the black market siphons the official heat line.
    y=foot(1,397);L(d,[(203,y-63),(261,y-63),(278,y-78),(393,y-78),(408,y-68),(479,y-68),(499,y-56),(546,y-56)],steel[2],11)
    L(d,[(203,y-66),(260,y-66),(277,y-81),(394,y-81),(411,y-71),(478,y-71)],ice[5],3)
    for xx,yy in [(240,y-63),(355,y-78),(458,y-68)]:R(d,(xx-4,yy-8,xx+3,yy+8),steel[4]);riv(d,xx-1,yy-5,1)
    L(d,[(477,y-67),(477,y-44),(490,y-37),(490,y-20)],amber[3],4)
    for xx in (362,382):
        yy=foot(1,385)-30;ell(d,xx,yy,6,6,steel[6]);ell(d,xx,yy,3,3,steel[2]);L(d,[(xx+5,yy-1),(xx+11,yy-4),(xx+14,yy-2)],ice[6],2)
    # Clip-on frost crown and an outdoor fire escape on the five-storey tenement.
    xx=1014;yy=foot(1,1061)+3
    L(d,[(xx+9,yy-121),(xx+85,yy-122),(xx+88,yy-126)],ice[7],3)
    for j in range(4):
        by=yy-6-j*29
        L(d,[(xx+17,by-4),(xx+8,by-4),(xx+8,by-13)],steel[5],2)
        L(d,[(xx+12,by-4),(xx+20,by-30)],steel[4],3)
        if j in (1,3):L(d,[(xx+16,by-25),(xx+25,by-25),(xx+25,by-18)],amber[3],2)
    for j,(xx,yy) in enumerate([(719,427),(803,393),(890,406),(958,391),(1020,436)]):
        poly(d,[(xx-12,yy+2),(xx-7,yy-1),(xx+2,yy-3),(xx+16,yy-1),(xx+11,yy+2),(xx-1,yy+4)],ice[6])
    # Coal carts left tilted against a bank, two loops from a pitched haulage cable.
    xx=1370;yy=foot(5,xx)
    poly(d,[(xx-16,yy-15),(xx+23,yy-21),(xx+18,yy-6),(xx-10,yy-2)],steel[3]);L(d,[(xx-17,yy-16),(xx+25,yy-22)],ice[6],3)
    ell(d,xx-7,yy-3,4,4,steel[1]);ell(d,xx+13,yy-6,4,4,steel[1])
    for off in (2,11):L(d,[(xx+off,yy-17),(xx+off+4,yy-25),(xx+off+8,yy-20)],ice[6],2)
    for xx,sz in [(1109,43),(1195,70),(1303,91)]:
        yy=foot(5,xx);poly(d,[(xx-24,yy+2),(xx-20,yy-sz*.55),(xx-12,yy-sz*.71),(xx-4,yy-sz),(xx+14,yy-sz*.78),(xx+26,yy-sz*.28),(xx+28,yy+1)],steel[3])
    for xx,y0 in [(1124,1776),(1202,1750),(1310,1724)]:
        q=[(xx-20,y0+19),(xx-11,y0+11),(xx-3,y0+12),(xx+5,y0+4),(xx+13,y0),(xx+17,y0-8)]
        # Veins bite the basalt, dropping back into the waste bank.
        L(d,q,steel[2],6);L(d,q[1:],ice[6],3);L(d,[q[2],(xx+1,y0+18),(xx+9,y0+17)],ice[5],2)
        poly(d,[(xx-21,y0+20),(xx-16,y0+24),(xx+20,y0-4),(xx+11,y0+17),(xx-1,y0+30)],steel[3])
    for i,(x,Y) in enumerate([(1480,890),(1520,889),(1588,890),(1627,889),(1671,889),(1726,889)]):
        y=foot(2,x);h=(28,25,39,34,25,34)[i]
        if i%2:
            poly(d,[(x-4,y-h+9),(x,y-h+8),(x+6,y-h+12),(x+3,y-h+13),(x-4,y-h+11)],ice[5])
            L(d,[(x+3,y-h//2),(x+9,y-h//2+5),(x+13,y-h//2+2)],steel[4],3)
        else:R(d,(x-6,y-h*.45,x+2,y-h*.23),steel[5]);L(d,[(x-4,y-h+9),(x+2,y-h*.4)],steel[5],2)
def rim_wear(d):
    c=(1654,483);r=228
    for a,n in [(.35,3),(.77,4),(1.22,3),(1.6,3),(2.2,4),(2.77,3),(3.98,4),(5.1,3)]:
        for i in range(n):
            angle=a+i*.024;xx=c[0]+math.cos(angle)*r*.958;yy=c[1]+math.sin(angle)*r*.958
            pts=[(xx-1,yy-1),(xx+5,yy-3),(xx+8,yy-1),(xx+2,yy+1)]
            poly(d,pts,steel[7-i%2])
def full():
    ls=backgrounds();wallworks(ls['mid']);im=ls['main'];surface(im);rack(im);ledges(im)
    for p in B:facade(im,*p)
    interior_items(im);oreload(im);floors(im);tracks(im);portals(im);plaza_bodies(im);nearcables(ls['front']);pipes_and_traffic(im);rim_wear(ImageDraw.Draw(im));ls['main']=skin(im,'main');ls['mid']=region_brightness(ls['mid'])
    return ls
def composite(ls,cam):
    xx,yy,actor=cam;im=Image.new('RGBA',(480,270))
    for k,(sx,sy) in SC.items():
        if k=='front':
            af=Image.fromarray(S.chen_frame(7));im.alpha_composite(af,(round(actor[0]-xx-28),round(actor[1]-yy-56)))
        x,y=round(xx*sx),round(yy*sy);im.alpha_composite(ls[k].crop((x,y,x+480,y+270)))
    return im
def output(ls,review=None):
    for k,cam in C.items():
        f=composite(ls,cam);big=f.resize((1920,1080),Image.Resampling.NEAREST)
        if review:save(big,PRE/'selfcheck'/(review+'_cam_'+k+'.png'))
        else:
            save(f,PRE/('final_cam_'+k+'.png'))
            if k=='0':save(big,PRE/'final_1920.png')
    if not review:
        for k,im in ls.items():save(im,OUT/(k+'.png'))
        im=Image.new('RGBA',(W,H),ice[8]);im.alpha_composite(ls['main']);d=ImageDraw.Draw(im)
        for e in E:L(d,e['points'],amber[6] if 'requires' not in e else leaf[6],5)
        for v in [*D,*A]:
            x,y=N[v['at']];ell(d,x,y-3,5,5,amber[4])
        save(im.resize((1140,647),Image.Resampling.NEAREST),PRE/'路线.png')
def checks(ls):
    for k,im in ls.items():
        assert im.size==size(k);assert set(np.unique(np.asarray(im.getchannel('A'))))<={0,255}
    for k,cam in C.items():
        result=check_image(np.asarray(composite(ls,cam)),'block_room');print(report(result,k)); assert all(row['level']!='FAIL' for row in result)
    from PIL import ImageFilter
    m=ls['main'].getchannel('A');dil=m.filter(ImageFilter.MaxFilter(3));ImageDraw.floodfill(dil,(1770,1808),83)
    lost=(np.asarray(m)>0)&(np.asarray(dil)==255)
    print('主层实体未连接到货轨或道路的像素',lost.sum());assert not lost.any()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true');ap.add_argument('--review');ap.add_argument('--check',action='store_true');arg=ap.parse_args();ls=full()
    if arg.review:output(ls,arg.review)
    if arg.preview:output(ls)
    if arg.check:checks(ls)

