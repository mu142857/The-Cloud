"""《云》吊轮井。楼层像沿空井夹开的书页；巨导轮在拥挤的住宅和开阔井筒之间反复出现。
2026-12-07 街道走门，梯子只在暗井里。雪原阴天，右上冰光。冷丁香与紫灰，暖色局限在矿灯、食物与暖层。七层按天空、雪脊、远壁、对岸井环、近冰龛、城和货轨、近管架排列。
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
import snow_stair_art as T
from snow_stair_art import paint, arch, bez, pal, glow, grain, bolt, fire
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
row([('park',340,911),('alley',496,913),('dorm',675,915),('crew',760,909),('school',924,896),('workers',1170,912),('office',1375,902),('steps',1469,896),('plaza',1570,890),('midlift',1770,890),('ration',2000,887),('scangate',2200,874),('shop',2400,882),('canteen',2630,898),('tavern',2900,886)])
row([('exec',335,1233),('home',615,1223),('garden',900,1241),('warmring',1510,1212),('warmlift',1770,1212),('warmgate',2200,1200),('mall',2350,1207),('dining',2510,1217),('bath',2710,1219),('heat',2910,1222)])
row([('cast',1120,1517),('industrialring',1510,1510),('worklift',1770,1510),('lowergate',2200,1530),('industrial',2830,1535)])
row([('ore',1270,1800),('oregate',1510,1806),('orelift',1770,1806),('bottom',2200,1810)])
for a,b in [('surface','coldlift'),('coldlift','midlift'),('midlift','warmlift'),('warmlift','worklift'),('worklift','orelift')]:edge(a,b,'lift',req='lift')
# Doors in the three streets lead to different ends of the same district.
for area,links in [
    ('quarters',{'iceroom':'cold','pawn':'black','workers':'worker','shop':'market','home':'rich','mall':'arcade'}),
    ('solarium',{'park':'garden','plaza':'square','tavern':'theatre'}),
    ('stair',{'market':'well0','alley':'well1','exec':'well2','cold_lip':'inner0','steps':'inner1',
              'scangate':'east0','warmgate':'east1','lowergate':'east2','bottom':'east3'})]:
    for at,entry in links.items():
        d=dict(at=at,to='snow_'+area,entry=entry)
        if entry.startswith('east'):d['requires']='scanned'
        D.append(d)
for a,to,en,one in [('vent','snow_fan','outside',0),('cold','snow_fan','city',0),('heat','snow_heat','city',0),('industrial','snow_power','city',0),('ore','snow_orefold','camp',0),('adit','snow_orefold','deep',1),('wash','snow_waste','chute',1),('canteen','snow_waste','chute',1)]:
    D.append(dict(at=a,to=to,entry=en,oneway=bool(one)))
D.append(dict(at='crew',to='snow_orefold',entry='crew',requires='badge'))
A=[dict(at='dorm',flag='badge'),dict(at='office',flag='pass')]
FX=[dict(kind='heater',p=[730,482],size=[39,24]),dict(kind='grow',p=[848,1193],size=[108,33]),dict(kind='lamp',p=[340,832],size=[87,60]),dict(kind='scanner',p=[2220,835]),dict(kind='fog',p=[810,519]),dict(kind='lift',p=[1830,697],travel=135)]
C={'0':(0,380,(200,583)),'300':(300,353,(500,553)),'640':(640,330,(840,535)),'广场':(1370,687,N['plaza']),'折梯':(1269,693,N['steps']),'暖层':(700,1038,N['garden']),'地表':(1570,13,N['surface']),'货井':(1570,1307,N['worklift']),'矿门':(1070,1597,N['ore'])}
for title,key in [('主导轮','cold_lip'),('启程','cold'),('换班小门','crew'),('公园','park'),('高管','home'),('商业主街','canteen'),('发射台','launch'),('主管公署','office'),('剧院门','tavern'),('住宅','workers'),('玻璃廊','mall'),('下闸','lowergate'),('熔炉','cast'),('黑市','pawn')]:
    x,y=N[key];C[title]=(max(0,min(W-480,x-200)),max(0,min(H-270,y-203)),N[key])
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
def street_thumb(bright):
    a=Image.new('RGB',(480,270),ice[10 if bright else 7]);d=ImageDraw.Draw(a)
    for i,(x,y,r,h) in enumerate([(23,169,41,91),(104,168,23,123),(165,182,53,96),(299,155,31,97),(393,180,73,89),(470,184,22,72)]):
        poly(d,arch(x,y,r,h),ice[8 if bright else 6]);L(d,[(x,y),(x,270)],ice[8 if bright else 6],2*r)
    x0=367 if bright else 230
    d.arc((x0-145,-141,x0+145,149),0,180,fill=steel[3],width=23)
    for x in (x0-95,x0+23):L(d,[(x,0),(x,259)],steel[4],10)
    for x,y,w,h in [(6,216,63,82),(102,205,55,164),(169,202,43,95),(389,194,24,78)]:
        poly(d,arch(x,y,w,h),steel[4]);poly(d,arch(x,y,w-12,h-15),steel[2])
        for xx in range(x-w+22,x+w-12,19):poly(d,arch(xx,y-35,6,26),amber[5])
    poly(d,[(0,213),(161,202),(304,196),(480,192),(480,270),(0,270)],steel[1])
    return a
if __name__=='__main__' and '--thumbs' in sys.argv:
    for key in ('mid','bright'):save(street_thumb(key=='bright'),PRE/'扩城/thumbs'/('thumb_'+key+'.png'))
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
        poly(d,[polar(a0-.21,.17),polar(a0-.099,.32),polar(a0-.048,.59),polar(a0-.089,.91),polar(a0+.104,.92),polar(a0+.025,.56),polar(a0+.067,.28),polar(a0+.28,.16)],p[4])
        L(d,[polar(a0+.26,.16),polar(a0+.055,.28),polar(a0+.011,.56),polar(a0+.095,.89)],p[6],max(1,round(r*.019)))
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
    poly(d,p,[T.ore[4],T.tin[4],T.ink[3]][k%3]);L(d,p[:4],ice[7],2);L(d,[p[6],p[7]],steel[5]);R(d,(x+7,y+5,x+8,y+12),ice[6])
def lamp(d,x,y):
    L(d,[(x,y-9),(x,y-4)],steel[3]);poly(d,[(x-5,y),(x-4,y-4),(x+3,y-5),(x+6,y)],steel[2]);ell(d,x,y+2,3,4,amber[4]);R(d,(x,y+1,x+1,y+3),amber[7])
def person(d,x,y,h,seed):
    r=Random(seed);w=round(h*.24);shirt=steel[r.choice((2,3,4))];head=ice[r.choice((3,4,5))]
    ell(d,x+1,y-h+4,w*.63,4.6,head)
    poly(d,[(x-w+1,y-h+11),(x,y-h+6),(x+w-1,y-h+8),(x+w+1,y-h*.4),(x+w-1,y-1),(x+1,y),(x-1,y-h*.3),(x-2,y),(x-w,y)],shirt)
    poly(d,[(x-w+1,y-h+12),(x-w-2,y-h*.43),(x-w+1,y-h*.36),(x-w+4,y-h*.58)],steel[3])
    L(d,[(x-w*.5,y-h+5),(x+1,y-h+2),(x+w*.63,y-h+5)],ice[6],2)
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
def rack(im):
    d=ImageDraw.Draw(im);p=steel
    # Twin cage guides. Every layer has a door and the same pair of parallel cable grooves.
    for x in (1640,1862):
        beam(d,(x,1830),(x,139),20);L(d,[(x+4,140),(x+4,1831)],ice[6],3)
        for y in range(177,1840,67):beam(d,(x-11,y),(x+11,y),6);riv(d,x+4,y,2)
    for x in (1742,1750,1788,1797):L(d,[(x,162),(x,1811)],steel[3 if x%2 else 4],3)
    cx,cy=1654,483
    for a,b in [((1360,550),(cx,cy)),((1581,797),(cx,cy)),((cx,cy),(1911,306))]:beam(d,a,b,19)
    toothwheel(d,cx,cy,228,steel);well_fittings(im)
    # The massive skip is closed at the bottom and plated on the protected side.
    for xx,yy,h,wi in [(1707,271,126,82),(1802,1002,153,73),(1691,1408,190,102)]:
        beam(d,(xx+wi*.48,yy-33),(xx+wi*.48,yy+2),7)
        poly(d,[(xx,yy),(xx+wi,yy-3),(xx+wi-4,yy+h-21),(xx+wi*.74,yy+h),(xx+wi*.2,yy+h-9),(xx+1,yy+h-26)],steel[4])
        poly(d,[(xx+wi*.61,yy),(xx+wi-2,yy-3),(xx+wi-5,yy+h-21),(xx+wi*.72,yy+h),(xx+wi*.59,yy+h-18)],steel[6])
        for z in (.17,.65):beam(d,(xx,yy+h*z),(xx+wi,yy+h*z-2),6)
        for z in (.21,.49,.72):
            y=yy+round(h*z);beam(d,(xx+3,y),(xx+wi-4,y-2),7,T.tin,4)
            for u in [xx+9,xx+wi-11]:bolt(d,u,y-1)
        for u in (xx+14,xx+wi-12):
            beam(d,(u,yy+5),(xx+wi*.48,yy-31),7)
            beam(d,(u,yy+4),(u,yy+h-24),6)
            bolt(d,u,yy+4,3)
        beam(d,(xx+10,yy+h-16),(xx+wi-13,yy+h-15),7)
        glow(im,xx+wi-22,yy+25,wi,77,T.ice[10],.27,.35)
        coldpin(d,xx+wi//2,yy+45)
    for i,y in enumerate((216,538,890,1212,1510,1806)):
        hatch(d,1737,y-58,66,58,view=True);L(d,[(1746,y-51),(1746,y-6)],steel[4],3)
        beam(d,(1745,y-50),(1797,y-50),4);beam(d,(1741,y-10),(1798,y-10),4)
        for j in range(4):
            xx=1752+j*10;L(d,[(xx,y-50),(xx+8,y-11)],steel[4],2)
        riv(d,1798,y-51,2)
def well_fittings(im):
    d=ImageDraw.Draw(im);cx,cy=1654,483;r=228
    # Split bronze sleeve: its asymmetrical copper oil wick and a bolted cap obscure the open
    # centre of the thin wheel. Radial cast flutes terminate before this axle collar.
    for RR,cc in [(39,steel[2]),(36,steel[5]),(32,steel[2]),(27,steel[4])]:
        ell(d,cx,cy,RR,RR,cc)
    for j in range(6):
        a=j*math.pi/3+.27;x=cx+math.cos(a)*31;y=cy+math.sin(a)*31;riv(d,x,y,2)
    q=[(cx-23,cy+14),(cx-18,cy-15),(cx-7,cy-22),(cx+16,cy-19),(cx+22,cy-13),(cx+20,cy+14),(cx+11,cy+20),(cx-13,cy+19)]
    poly(d,q,steel[5]);L(d,q[1:5],ice[7],3)
    ell(d,cx+1,cy+1,12,12,steel[2]);ell(d,cx+2,cy,8,8,steel[5]);L(d,[(cx-1,cy+3),(cx+4,cy-2)],ice[7],2)
    L(d,[(cx-32,cy+14),(cx-38,cy+21),(cx-36,cy+35),(cx-45,cy+41)],amber[2],4)
    for a,b in [(-2.84,-2.4),(.34,.68)]:
        outer=[(cx+math.cos(a+(b-a)*i/18)*(r+7),cy+math.sin(a+(b-a)*i/18)*(r+7)) for i in range(19)]
        inner=[(cx+math.cos(a+(b-a)*i/18)*(r-7),cy+math.sin(a+(b-a)*i/18)*(r-7)) for i in reversed(range(19))]
        poly(d,outer+inner,steel[3]);L(d,outer,steel[7],2)
        for i in (2,10,16):riv(d,*outer[i],3)
        xx,yy=outer[9];beam(d,(xx,yy),(xx+18,yy-10),7)
    for a in [i*2*math.pi/7+.24 for i in range(7)]:
        for k in (-.015,.001):
            def pt(t):return cx+math.cos(a+k)*r*t,cy+math.sin(a+k)*r*t
            L(d,[pt(.31),pt(.55),pt(.71)],steel[5],2)
def backgrounds():
    ls={k:Image.new('RGBA',size(k)) for k in SC}
    ls['sky']=Image.open(ROOT/'art/snowfield/sky.png').convert('RGBA')
    # Snow roof seen in profile, lilac shafts of light through ice into warmer air below.
    for i,k in enumerate(('ridge','far','midfar','mid')):
        im=ls[k];w,h=im.size;d=ImageDraw.Draw(im);rng=Random(377+i)
        C=pal(T.col((.72,.657,.558,.432)[i],.046,280),T.col((.926,.905,.84,.756)[i],.026,321))
        if i<2:
            q=[(x,158+17*math.sin(.012*x)+8*math.sin(.046*x)+3*math.cos(x*.11)-15*i) for x in range(-5,w+6,4)]
            a=grain(w,h,39,83,535+i)*1.1+grain(w,h,12,46,14)*.64
            paint(im,q+[(w,h),(0,h)],C,lambda x,y:5.1+2.4*np.cos((x+.42*y)*.023)+1.8*np.cos(.073*x+.024*y)+a[y,x]-1.8*np.sin(y*.024))
            L(d,q,C[10],4)
            for x in range(14,w,43):
                y=190+int(13*math.cos(x*.023))
                T.spire(d,x,y,rng.randrange(5,12),rng.randrange(17,47),C,x)
            for x in range(70,w+80,141):
                y=244+round(41*math.sin(x*.021))
                glow(im,x,min(y,h-12),152,183,T.ice[12],.74,.4)
            if i==1:
                # A cutaway under the snow is continuous across the shaft. Skylight enters only through the roof.
                q=[(u,186+round(14*math.sin(u*.02)+5*math.cos(u*.13))) for u in range(-3,w+5,4)]
                paint(im,q+[(w,h),(0,h)],C,lambda u,v:7.7+1.8*np.cos(u*.034+.015*v)+a[v,u]*1.26+np.cos((u+.4*v)*.1))
                for u in range(78,w+33,199):
                    glow(im,u,277,155,171,T.ice[12],.85,.47)
                for u in range(2,w,79):
                    q1=[(u-49,164),(u+43,157),(u+12,213),(u+1,rng.randint(225,262)),(u-27,206)]
                    poly(d,q1,C[5]);poly(d,[q1[1],q1[2],q1[3],(u-7,192)],C[8])
            if i==0:continue
        # Arched trestles. The lights diminish down the far face of the shaft.
        sp=SC[k][0]
        for j in range(1,6):
            y=round((int(np.median([N[o][1] for o in rows[j]]))-196)*sp+170+(1-i)*12)
            if i==1 and j in (2,4):continue
            if i==3 and j in (1,3,5):continue
            s=(62,95,141)[i-1]
            for x in range(-31,w+s,s):
                if i==3 and (x//s)%5==1:continue
                nx=x+s
                a=bez((x-4,y+2),((x+s*.2,y+4),(x+s*.32,y+2),(x+s*.44,y+39)))+[(x+s*.4,h),(x+s*.62,h)]+bez((x+s*.57,y+39),((x+s*.68,y+4),(nx-20,y+4),(nx+3,y+2)))
                # Cut away the shaft between spans. Pier continues to next cornice.
                u=x+s*.5
                a[25]=(u-s*.07,min(h,y+243));a[26]=(u+s*.07,min(h,y+243))
                if y+243<h:
                    a[25]=(u-s*.07,h);a[26]=(u+s*.07,h)
                poly(d,a,C[4]); L(d,a[:24],C[6],2);L(d,a[27:],C[2],3)
                if (i<3 and rng.random()<.72) or (i==3 and x//s%4==0):
                    for z in range(rng.randrange(1,4)):
                        xx=x+rng.randrange(11,s-10);hh=rng.randrange(27,57+14*i)
                        T.spire(d,xx,y-2,rng.randrange(8+i,15+3*i),hh,C,xx)
            L(d,[(0,y),(w,y)],C[2],i*3+1);L(d,[(0,y-i),(w,y-i)],C[8],2)
        if i==2:
            # Visible beyond the cold street, a smaller companion wheel on the return water main.
            cx,cy=412,221
            for u in (359,457):L(d,[(u,299),(cx,cy)],C[3],9)
            toothwheel(d,cx,cy,56,C)
        for x in range(-18,w+50,[0,199,320,472][i]):
            z=rng.randint(22,54) if i<3 else rng.randint(33,63);x+=rng.randint(-61,61);yy=274 if i!=3 else 311
            left=[];right=[]
            for v in range(yy,h+43,22):
                a=math.sin(.017*v+x)*z*.32;f=z*(.62+.16*math.sin(.04*v+x)+.095*math.cos(.13*v)+max(0,1-(v-yy)/112))
                left.append((x+a-f,v));right.append((x+a+f,v))
            crown=bez(left[0],((x-9,yy-55),(x+z,yy-95),right[0]))
            paint(im,crown+right+left[::-1],C,lambda u,v:3.8+1.6*np.cos(.102*u+.012*v+np.sin(v*.034))+1.27*np.cos(u*.046+.039*v)+1.4*np.sin(.021*v))
            L(d,right,C[7],2)
        for x in range(160,w+60,291):
            for y in range(221,h+132,229):
                glow(im,x+rng.randint(-62,60),y,205,169,fire[11] if y>h*.62 else T.ice[12],(.72,.58,.42)[i-1],.49)
    ice_ceiling(ls)
    return ls

def ice_ceiling(ls):
    # 205..268 corresponds to the top of the camera on the cold street.
    im=ls['mid'];d=ImageDraw.Draw(im);w,h=im.size;r=Random(28)
    def rim(x):return 260+22*math.sin(.016*x+.3)+3*math.cos(.091*x)+6*math.sin(.057*x)
    q=[(u,rim(u)) for u in range(-10,w+12,4)]
    paint(im,[(0,196),(w,198)]+q[::-1],T.ice,lambda u,v:4.5+1.28*np.cos(u*.042+v*.112)+.94*np.cos(v*.073-u*.027)+.61*np.cos(u*.207+v*.17))
    for u in range(0,w+20,24):
        y=rim(u)
        poly(d,[(u-18,y-16),(u-3,y-19),(u+6,y-11),(u+29,rim(u+29)-8),(u+18,rim(u+18)+5),(u-2,y+4)],T.ice[r.randrange(4,7)])
        if r.random()<.64:icepiece(d,u-4,y-4,r.randint(4,13),r.randint(11,34),r)
    for x in range(135,w+34,283):glow(im,x,268,165,114,T.ice[12],.47,.45)
    # The upper side of this slab is the foundation under the surface.
    for u in range(0,w+5,45):
        y=192+8*math.cos(.042*u)
        poly(d,[(u-47,207),(u-27,y),(u+3,y-7),(u+31,y-3),(u+57,207)],T.ice[5])
def gatehall(im):
    d=ImageDraw.Draw(im)
    for x in [1429,1518,1611]:
        y=foot(2,x)
        beam(d,(x,y+4),(x,y-103),13,T.tin,4)
        for v in (y-9,y-82,y-96):beam(d,(x-11,v),(x+11,v),5,T.ore,5)
    for x in [1472,1565]:
        y=foot(2,x)
        a=arch(x,y,44,114,45)
        L(d,a,T.ore[2],11);L(d,a,T.tin[6],5)
        for j in [8,15,24,35,44]:bolt(d,*a[j],2)
    q=bez((1416,811),((1444,787),(1497,791),(1518,755)),((1533,782),(1587,769),(1623,797)))
    poly(d,q+[(1615,805),(1426,815)],T.tin[3]);L(d,q,T.tin[6],5);L(d,q[17:],T.ice[10],2)
    L(d,[(1419,812),(1624,802)],T.ore[7],3)
    for x in [1470,1567]:
        y=794 if x==1470 else 787
        ell(d,x,y,12,12,T.tin[1]);ell(d,x,y,9,9,T.ore[5])
        if x==1470:L(d,[(x-6,y+4),(x-2,y+4),(x-2,y),(x+2,y),(x+2,y-4),(x+6,y-4)],fire[11],2)
        else:ell(d,x,y,5,5,fire[11])
    glow(im,1567,793,56,74,fire[11],.38)
def estates(im):
    d=ImageDraw.Draw(im)
    for x,w,h in [(533,21,143),(669,25,175),(605,28,182)]:
        y=foot(3,x)-116;v=foot(3,x)-h
        q=bez((x-w-6,v+4),((x-7,v-7),(x-4,v-26),(x,v-39)),((x+5,v-18),(x+9,v-6),(x+w+6,v+4)))
        poly(d,[(x-w,y),(x-w,v),(x+w,v),(x+w,y)],T.ore[4]);poly(d,q,T.ore[3]);L(d,q[22:],T.ore[8],3)
        L(d,[(x-w-5,v+3),(x+w+5,v+3)],fire[7],3)
        pane(im,x,v+29,7,21,T.ore,True,x)
    y=foot(3,605)-63
    for u in range(516,692,10):
        L(d,[(u,y-11),(u,y+5)],T.ore[4],3)
    beam(d,(506,y-12),(698,y-12),4,T.ore,6);beam(d,(504,y+4),(700,y+4),7,T.ore,4)
    for u in (519,560,656,692):
        beam(d,(u,y+4),(u-9,y+25),5,T.ore,4)
    glow(im,633,y-47,118,104,fire[9],.32)
    # Fruit crates under an arched pantry counter. The downstream pipe ends inside the valve body.
    x=2498;y=foot(3,x)
    q=arch(x,y+2,47,74,29);poly(d,q,T.ore[3]);L(d,q,T.ore[7],4)
    poly(d,arch(x,y-6,41,67,26),T.ink[2])
    for u in (x-29,x+30):beam(d,(u,y-24),(u,y+4),5)
    beam(d,(x-45,y-23),(x+45,y-23),7,T.ore)
    for j in range(3):
        u=x-26+j*24
        for k in range(5):ell(d,u+k*4-8,y-35-(k%3)*3,3,4,[fire[8],leaf[5],T.ore[7]][j])
        poly(d,[(u-12,y-36),(u+11,y-36),(u+8,y-26),(u-9,y-26)],T.ore[5]);L(d,[(u-8,y-32),(u+8,y-32)],T.ore[8])
    L(d,[(x+17,y-67),(x+17,y-58)],T.ore[7]);R(d,(x+11,y-58,x+23,y-50),fire[10]);L(d,[(x+15,y-55),(x+18,y-55)],T.ink[4])
    glow(im,x,y-38,65,65,fire[10],.38)
def valve(im,x,y):
    d=ImageDraw.Draw(im)
    for dx in [-8,8]:beam(d,(x+dx,y-17),(x+dx,y+33),12,T.tin,4)
    beam(d,(x-19,y+28),(x+20,y+28),8)
    for z,c in [(22,steel[1]),(20,T.ore[6]),(17,T.tin[3]),(13,T.ice[9])]:ell(d,x,y,z,z,c)
    for k in range(7):
        a=math.pi*(1+k/6)
        L(d,[(x+t*math.cos(a),y+t*math.sin(a)) for t in [9,12]],T.tin[3])
    L(d,[(x,y),(x+6,y-8)],T.ore[4],2);bolt(d,x,y)
def snowbanks(im):
    d=ImageDraw.Draw(im);r=Random(7030)
    for x in (25,64,336,648,703,1150,1955,2015,2310,2415,2474,2590,2710,2980,3040,3265,3360):
        y=foot(0,x)
        for dx in (-1,1):
            poly(d,[(x-5*dx,y+3),(x,y-29),(x+6*dx,y-9),(x+21*dx,y+3)],T.ink[2])
            L(d,[(x,y-18),(x+11*dx,y-12),(x+25*dx,y-10)],T.ink[3],2)
        for j in range(4):
            a=x+r.randint(-23,21);w=r.randint(11,28);h=r.randint(5,15)
            q=bez((a-w,y+3),((a-w*.45,y-h),(a+w*.3,y-h-4),(a+w,y+2)))
            poly(d,q,T.ice[8+j]);L(d,q[3:21],T.ice[12],2)
def catwalk(im):
    d=ImageDraw.Draw(im)
    for y in [906,1229,1527]:
        for u in [1640,1862]:
            beam(d,(u,y+107),(u,y),13)
            xx=u+(1 if u==1640 else -1)*65
            beam(d,(u,y+96),(xx,y-12),10);bolt(d,u,y+93);bolt(d,xx,y-10)
        for off in (60,75):
            a=bez((1640,y+off),((1672,y+off+28),(1818,y+off+27),(1862,y+off)))
            L(d,a,steel[2],6);L(d,[(x,z-2) for x,z in a],steel[5],2)
        for x in [1640,1681,1726,1773,1818,1862]:
            yy=y+60+round(19*math.sin(math.pi*(x-1640)/222));beam(d,(x,yy-3),(x,yy+18),6);bolt(d,x,yy,2)

def streets(im):
    d=ImageDraw.Draw(im);r=Random(395)
    for j,ks in enumerate(rows):
        x0,x1=[(0,W),(0,1818),(0,W),(0,W),(0,W),(0,W)][j]
        def height(x):return foot(j,x)
        def belly(x):return height(x)+(62 if j else 92)+12*math.sin(.025*x+j)+6*math.sin(.086*x)+4*math.sin(.145*x)
        def tip(x):return height(x)+1+.54*math.sin(x*.16)+.84*math.cos(.049*x)
        for a,b in ([(0,1510),(1891,W)] if j in (2,3,4) else [(x0,x1)]):
            if j==1:b=1601
            if j==5:
                a=0;b=W
            pp=list(range(a,b,3))+[b]
            q=[(x,tip(x)) for x in pp]
            base=[(x,belly(x)+(H if j==5 else 0)) for x in pp]
            paint(im,q+base[::-1],T.ink,lambda u,v:1.85+1.03*np.cos((u+.5*v)*.026)+.68*np.sin(v*.128+.036*u)+.47*np.cos(u*.078+v*.116))
            for z,c in [(32,4),(17,6),(8,8)]:
                line=[(x,tip(x)+z*(.75+.17*math.sin(.051*x+z)+.15*math.sin(.119*x))) for x in pp]
                poly(d,q+line[::-1],T.ink[c] if j<2 else steel[c-2])
            for x in range(a+14,b-45,38):
                y=height(x);f=r.randrange(5,18);w=r.randrange(19,82)
                poly(d,[(x,y+23),(x+w*.3,y+20),(x+w*.6,y+25),(x+w,y+29),(x+w*.45,y+24+f),(x+w*.23,y+22+f)],T.ink[r.randint(2,4)])
                if j<2:
                    if r.random()<.59:icepiece(d,x,y+15,7,r.randint(6,18),r)
                    q1=bez((x,y+2),((x+5,y-2),(x+w*.36,y-r.randint(4,13)),(x+w*.68,height(x+w*.68)+2)))
                    poly(d,q1,T.ice[r.randint(8,11)])
            L(d,q,T.ice[11] if j<2 else T.ore[7],2)
        if j in (1,2,3,4):
            right=1812 if j==1 else 1892;left=1502
            q=[(x,height(x)) for x in range(left,right+1,4)]
            L(d,q,steel[1],12);L(d,[(x,v-4) for x,v in q],steel[7],2)
            for x in range(left,right-18,26):
                y=height(x);beam(d,(x,y+5),(x+25,height(x+25)+5),7);bolt(d,x,y+4)
            for u,v in zip([left,1640,1770],[1640,1770,right]):
                b=height(u);c=height(v)
                a=bez((u,b+74),((u+6,b+7),(u+40,b+6),((u+v)/2,(b+c)/2+5)),((v-44,c+5),(v-8,c+20),(v,c+64)))
                poly(d,[(u,b+4),(v,c+4)]+a[::-1],steel[2]);L(d,a,steel[5],4)
                beam(d,(u,b+4),(u,b+74),11)
                if v==right:beam(d,(v,c+2),(v,c+65),12)
                for a1 in [.19,.32,.68,.81]:
                    xx,yy=a[round(a1*(len(a)-1))]
                    beam(d,(xx,yy),(xx,height(xx)+4),4);bolt(d,xx,yy,1)
                if u==1640:
                    beam(d,(u,b+74),(u-21,b+16),8);bolt(d,u,b+67)
                if u==1770:beam(d,(u,b+66),(u+23,b+27),6)
                if v==right:beam(d,(v,c+54),(1862,c+24),8)
def pane(im,x,y,w,h,C,warm,s):
    d=ImageDraw.Draw(im)
    a=arch(x,y,w+4,h+5);poly(d,a,C[2]);L(d,a[14:39],C[7],2)
    q=arch(x,y-2,w,h-2)
    paint(im,q,fire if warm else T.ice,lambda u,v: (10.5 if warm else 5.3)-2.7*((y-v)/h)+.71*np.sin(u*.16+v*.04+s))
    L(d,[(x-w-3,y),(x+w+4,y)],C[8],2)
    if w>30:
        for z in range(-w+15,w-6,17):L(d,[(x+z,y-h+4+round((z/w)**2*12)),(x+z,y-2)],C[3],2)
    if w>7:
        L(d,[(x,y-h+2),(x,y-3)],C[3],2)
        L(d,[(x-w,y-h*.56),(x+w,y-h*.56)],C[3],2)
    if warm:
        L(d,[(x+2,y-4),(x+3,y-11),(x+5,y-14),(x+6,y-4)],T.ore[6],2)
        glow(im,x,int(y-h*.45),w*4,h*2,fire[10],.26)
def facade(im,j,x,w,h,typ):
    d=ImageDraw.Draw(im);r=Random(x);y=foot(j,x);b=max(foot(j,x-w),foot(j,x+w))+8;v=y-h
    C=(T.ink,T.ink,T.tin,T.ore,T.tin,T.ink)[j]
    g=arch(x,b,w,b-v,min(w*.74,h*.44))
    paint(im,g,C,lambda u,a:4.1+1.14*np.cos(.04*(u-x)-.73)+.35*np.sin(.13*u+.013*a)+.33*np.sin(.168*a)+1.35*(u-x)/w-(a>y-12)*1.2)
    L(d,g[:18],C[2],6);L(d,g[28:],C[6],3)
    if typ=='clock':
        roof=bez((x-w-6,v+37),((x-44,v+24),(x-28,v-3),(x,v-34)),((x+38,v+5),(x+31,v+11),(x+w+6,v+37)))
        poly(d,roof,C[3]);L(d,roof[24:],T.ice[9],3)
        L(d,[(x,v-48),(x,v-29)],C[4],2);coldpin(d,x,v-42)
    else:
        roof=arch(x,v+min(w*.74,h*.44)+7,w+8,min(w*.74,h*.44)+12,min(w*.74,h*.44)+9)[1:-1]
        poly(d,roof,C[3])
    L(d,roof,C[1],8);L(d,roof,C[6],5);L(d,roof[19:],C[9],2)
    if j<=2 and typ!='clock':
        for i in range(5,42,6):
            u,a=roof[i];n,o=roof[i+5]
            q=bez((u,a),((u,a-r.randrange(2,8)),(n,o-6),(n,o)))
            poly(d,q,T.ice[r.randrange(7,12)])
            if j==1 and r.random()<.7:icepiece(d,n-4,o,6,r.randint(8,22),r)
    if typ=='clock':
        z=v+35
        for rad,c in [(37,C[1]),(34,T.ore[7]),(31,C[2]),(27,fire[10])]:ell(d,x,z,rad,rad,c)
        for k in range(12):
            a=k*math.pi/6
            L(d,[(x+t*math.cos(a),z+t*math.sin(a)) for t in (20,25)],C[3],2)
        L(d,[(x-13,z-8),(x,z),(x+6,z-18)],C[2],3);bolt(d,x,z,3)
        glow(im,x,z,88,74,fire[10],.27)
    elif typ=='gallery':
        pane(im,x,y-68,w-16,min(51,h-78),C,True,x)
    elif typ=='mill':
        for i in range(-1,2):
            u=x+i*29;z=v+22-abs(i)*-8
            L(d,[(u,y-22),(u,z)],C[2],20);L(d,[(u+4,y-20),(u+4,z)],C[6],6)
            for a in range(z,y-16,26):beam(d,(u-12,a),(u+12,a),5)
    else:
        for u in range(x-w+21,x+w-15,29):
            hh=23+int(20*(1-abs(u-x)/w));z=v+45+round(21*abs(u-x)/w)
            if z<y-21:pane(im,u,z,8,hh-6,C,r.random()<.52,u)
    for u in [x-w+6,x+w-6]:
        z=v+round(min(w*.74,h*.44))+4
        beam(d,(u,z),(u,b),7,C,4);beam(d,(u-5,z+2),(u+5,z+2),6,C,5)
    if typ=='stalls':
        q=bez((x-w+5,y-55),((x-22,y-66),(x+14,y-52),(x+w-7,y-63)))
        for j,(a,c) in enumerate(zip(q[::3],q[3::3])):
            e,f=a;u,z=c
            poly(d,[a,c,(u+5,z+14),((e+u)/2+5,z+18),(e+4,f+14)],(T.ore,T.ink)[j%2][6])
        for dx in (-w+11,w-13):
            L(d,[(x+dx,y-52),(x+dx,b)],C[2],4)
            L(d,[(x+dx-9,y-18),(x+dx+10,y-18)],C[6],6)
            for i in range(3):ell(d,x+dx-6+i*5,y-24,3,4,fire[6+i])
    if typ=='clinic':
        R(d,(x-14,y-60,x+14,y-34),C[3]);L(d,[(x-9,y-47),(x+9,y-47)],T.ice[11],5);L(d,[(x,y-56),(x,y-38)],T.ice[11],5)
    if typ=='laundry':
        q=bez((x-w,y-57),((x-11,y-42),(x+18,y-41),(x+w,y-62)))
        L(d,q,C[2],2)
        for i in (2,8,15,20):cloth(d,*q[i],i%3)
    story(im,j,x,w,y,typ)
    if j==3:glow(im,x,y-30,w,77,fire[9],.27)
def story(im,j,x,w,y,typ):
    d=ImageDraw.Draw(im);C=T.tin if j==2 else T.ore
    if typ=='gallery':
        u=x-31;b=y-17
        if j==2:
            a=arch(u,b,44,48);poly(d,a,T.ink[2]);L(d,a[:27],C[7],3)
            poly(d,arch(u+1,b,39,43),T.ore[4])
            L(d,[(u-37,b-16),(u+39,b-16)],T.ore[7],3)
            beam(d,(u-49,b),(u+50,b),6)
            if x==2589:
                for dx in [-22,7]:
                    ell(d,u+dx,b-10,12,10,T.ink[2]);ell(d,u+dx,b-15,13,4,T.tin[6])
                    L(d,[(u+dx-7,b-14),(u+dx+6,b-14)],fire[9],2)
                    L(d,[(u+dx-1,b-18),(u+dx+2,b-24),(u+dx-3,b-30),(u+dx-2,b-36)],fire[8],2)
                for v in range(3):L(d,[(u+21,b-4-v*3),(u+34,b-4-v*3)],T.ice[10],2)
            else:
                for i in range(7):
                    a=u+i*8-30;z=b-21-i%3*4
                    R(d,(a,z,a+4,b-17),[T.ink[3],T.ore[7],T.tin[6]][i%3])
                    L(d,[(a,z+2),(a+4,z+2)],T.ice[9])
                ell(d,u-22,b-10,5,6,T.ore[8]);L(d,[(u-25,b-13),(u-18,b-15)],T.ore[4],2)
            glow(im,u,b-19,68,58,fire[10],.34)
        else:
            for a in (x-55,x+55):pane(im,a,b,13,45,C,True,a)
    elif typ=='laundry':
        u=x-w+19;b=y-77
        beam(d,(u,b+13),(u,b-50),12,T.ore,4);beam(d,(u-11,b-49),(u+11,b-49),8)
        for z in (b-29,b-19):beam(d,(u-8,z),(u+8,z),4)
        q=bez((x-w-8,b+14),((x-w*.39,b-9),(x-5,b-21),(x+14,b-18)),((x+w*.49,b-19),(x+w-8,b+2),(x+w+8,b+3)))
        poly(d,q,T.ink[2]);L(d,q,T.ink[6],7);L(d,q,T.ice[10],3)
        for dx in (-22,4,22):
            a=x+dx;z=b+5-abs(dx)//9
            ell(d,a,z,6,7,T.ink[1]);ell(d,a,z,4,4,fire[7]);L(d,[(a,z-5),(a,z+4)],T.ink[2])
        a=x+w-7;L(d,[(a,b+3),(a,y-17),(a+11,y-12),(a+11,y+11)],T.tin[2],6);L(d,[(a+1,b+4),(a+1,y-17),(a+12,y-12)],T.tin[7],2)
    elif typ=='mill':
        u=x-w+18;b=y-28
        a=arch(u,b,16,43)
        poly(d,a,T.ink[1]);poly(d,arch(u,b-4,12,35),T.ore[5])
        for z in range(5):L(d,[(u-10,b-7-z*5),(u+11,b-7-z*5)],fire[8+z%2],2)
        L(d,[(u,b-36),(u,b-4)],T.ink[2],3);glow(im,u,b-15,64,57,fire[8],.51)
    elif typ=='street' and x==2875:
        # Theatre fanlight and twin banners
        for a in (x-54,x+57):
            z=y-87
            poly(d,[(a-9,z),(a+9,z),(a+8,z+52),(a,z+59),(a-10,z+55)],T.ore[4])
            L(d,[(a-7,z+3),(a+6,z+3)],fire[9],2);coldpin(d,a,z+25)
            beam(d,(a-13,z-2),(a+13,z-2),5)
    elif typ=='stalls':
        for u in (x-w+12,x+w-13):
            beam(d,(u-10,y-12),(u+11,y-12),5)
            for a in [-6,5]:beam(d,(u+a,y-16),(u+a,y+9),4)

def hothouse(im,j,x,w,h):
    d=ImageDraw.Draw(im);y=foot(j,x);r=Random(x);a=arch(x,y+21,w,h+21,h)
    paint(im,a,T.tin,lambda u,v:6+.87*np.sin((u-x)*.037)+1.02*np.sin(v*.093+.051*u)+1.3*(y-v)/h)
    for z in [-.79,-.45,0,.45,.79]:
        q=arch(x,y+12,max(1,abs(z)*w),h+12,h)
        L(d,q[:26] if z<0 else q[25:],T.ore[4],4)
        L(d,q[26:] if z>0 else q[:25],T.tin[9])
    L(d,a,T.ore[3],9);L(d,a,T.ore[7],5);L(d,a[24:],fire[10],2)
    for u in [x-int(w*.57),x+int(w*.41),x+int(w*.22),x]:
        b=y-r.randint(35,round(h*.65));L(d,[(u,y+10),(u-2,b+3)],T.ore[3],5)
        for i in range(10):
            xx=u+r.randint(-21,19);v=b+r.randint(-15,14)
            L(d,[(u,b+23),(xx,v)],leaf[1],2)
            z=r.randint(9,18);ell(d,xx,v,z,z*.8,leaf[2]);ell(d,xx+3,v-3,z*.75,z*.6,leaf[3+i%2])
            for k in range(5):
                u1=xx+r.randrange(-11,13);v1=v+r.randrange(-11,10)
                poly(d,[(u1-4,v1),(u1-1,v1-3),(u1+5,v1-4),(u1+2,v1),(u1,v1+1)],leaf[r.choice([2,3,3,4,5])])
            if i%3==0:ell(d,xx+4,v-5,2,3,fire[8])
        for s in [-1,1]:
            L(d,[(u,y-28),(u+s*4,y-39),(u+s*17,b)],T.ore[3],3)
            L(d,[(u,y-17),(u+s*6,y-9),(u+s*15,y-8)],T.ore[3],4)
        beam(d,(u-21,y-6),(u+21,y-6),9,T.ore,4)
        for a1 in [-14,14]:beam(d,(u+a1,y-5),(u+a1,y+10),6)
    glow(im,x+int(w*.38),y-h//2,w,h,fire[11],.47,.29)
def boxoffice(im):
    # Film on the other side of the doors: a three-car tram under a crescent moon.
    d=ImageDraw.Draw(im);x,y=2831,foot(2,2831)
    q=arch(x,y+5,27,76,25)
    poly(d,q,T.ink[2]);L(d,q,T.ore[6],3)
    poly(d,arch(x,y-21,21,45,16),T.ore[3])
    poly(d,arch(x,y-26,17,34,13),fire[8])
    for u in [x-7,x+7]:L(d,[(u,y-55),(u,y-24)],T.ore[4],2)
    beam(d,(x-30,y-21),(x+31,y-21),7,T.ore,5)
    for u in [x-19,x+20]:beam(d,(u,y-18),(u,y+1),4)
    ell(d,x,y-38,5,6,T.ink[2]);poly(d,[(x-10,y-24),(x-6,y-34),(x+3,y-34),(x+9,y-24)],T.ink[3])
    a=bez((2790,y-63),((2820,y-95),(2861,y-89),(2867,y-62)))
    poly(d,a,T.ore[3]);L(d,a,T.ore[7],4);L(d,[(u,v+5) for u,v in a],T.ink[2],2)
    for u,v in a[1::3]:ell(d,u,v+5,1.6,2,fire[10])
    glow(im,x,y-41,47,48,fire[11],.39)
    x=2886;y-=128
    q=arch(x,y+34,47,67,31);poly(d,q,T.ore[3]);L(d,q,T.ore[7],3)
    poly(d,arch(x,y+31,42,60,27),T.tin[3])
    ell(d,x+12,y-8,13,13,fire[11]);ell(d,x+18,y-12,12,12,T.tin[3])
    poly(d,[(x-41,y+29),(x-41,y+14),(x-30,y+10),(x-25,y+15),(x-2,y-2),(x+14,y+11),(x+26,y+5),(x+42,y+14),(x+42,y+30)],T.ink[6])
    for j in range(3):
        u=x-31+j*12;v=y+6-j
        poly(d,[(u,v+8),(u,v),(u+3,v-2),(u+10,v),(u+10,v+8)],T.ink[1])
        for a in (2,5,8):L(d,[(u+a,v+1),(u+a,v+3)],fire[10])
    L(d,[(x-41,y+17),(x+40,y+9)],T.ink[1],3)
    for a in (-34,-13,8,29):beam(d,(x+a,y+15-a*.1),(x+a,y+31),4)
    L(d,[(x-47,y+32),(x+47,y+32)],T.ore[7],4);glow(im,x+11,y-9,54,42,fire[11],.29)
def full():
    ls=backgrounds();im=ls['main'];d=ImageDraw.Draw(im)
    surface(im);rack(im);catwalk(im);snowbanks(im)
    for j,halls in enumerate([[],
        [(86,95,122,'laundry'),(347,91,95,'stalls'),(489,61,82,'laundry'),(657,98,155,'mill'),(819,82,115,'street'),(958,55,83,'laundry'),(1070,62,138,'mill'),(1270,93,89,'clinic')],
        [(614,71,128,'laundry'),(720,95,99,'street'),(950,92,137,'gallery'),(1082,52,85,'stalls'),(1190,78,110,'street'),(1375,86,162,'clock'),(1972,104,131,'stalls'),(2352,98,114,'stalls'),(2589,116,118,'gallery'),(2712,58,90,'stalls'),(2875,82,143,'street')],
        [(605,101,160,'gallery'),(1330,125,168,'street'),(2350,107,141,'gallery'),(2520,80,108,'stalls'),(2729,98,130,'street'),(2904,68,150,'mill')],
        [(1137,92,156,'mill'),(1458,65,134,'mill'),(2304,103,112,'mill'),(2592,49,149,'mill'),(2813,117,163,'mill')],
        [(1281,105,147,'mill'),(1430,56,120,'stalls'),(2110,101,123,'mill')]]):
        for x,w,h,typ in halls:facade(im,j,x,w,h,typ)
    for j,x,w,h in [(2,285,132,153),(3,902,167,167),(3,2584,86,123)]:hothouse(im,j,x,w,h)
    # Tubular steam feeds run from the lower furnaces to the closed heating valves.
    for j,a,b in [(4,1148,1501),(4,2203,2821),(5,1260,1450),(1,729,1061)]:
        y=min(foot(j,a),foot(j,b))-(142 if j==1 else 67)
        for off in [0,16]:
            q=bez((a+off,foot(j,a)-33),((a+off,y+14),(a+off,y+off),(a+45,y+off)))+bez((b-45,y+off),((b-off,y+off),(b-off,y+off+22),(b-off,foot(j,b)-38)))
            L(d,q,steel[1],14);L(d,q,steel[4],11);L(d,[(u,v-3) for u,v in q],T.ore[7],2)
            for u in range(a+49,b-39,71):beam(d,(u,y+off-7),(u,y+off+7),6)
    estates(im);gatehall(im);boxoffice(im)
    for u,v in [(1442,1775),(1267,1768),(1493,1477),(2813,1490),(1060,482),(735,504)]:valve(im,u,v)
    for key in [o['at'] for o in D]+['office','dorm']:
        x,y=N[key]
        if key in ['adit','vent']:continue
        typ=0 if key in ('market','alley','exec','scangate','warmgate','lowergate','bottom','steps','cold_lip') else (1 if key in ('office','tavern','home','plaza','park','ore') else 3)
        T.door(im,x,y,typ,typ==0)
        if typ==0:
            a=arch(x,y+2,34,87);L(d,a,steel[2],6);L(d,a[3:38],T.ice[8],2)
        if key in ('dorm','office'):
            beam(d,(x+29,y-23),(x+52,y-23),6)
            R(d,(x+34,y-37,x+47,y-27),fire[10]);L(d,[(x+37,y-33),(x+44,y-33)],T.ore[5])
    streets(im)
    for j,xx in [(1,[191,449,576,778,1141,1174,1401]),(2,[472,847,896,984,1120,1271,1302,1326,1914,2060,2073,2320,2464,2702,2780]),(3,[672,748,1020,2239,2643,2656]),(4,[1177,1366,2490]),(5,[1340,1530])]:
        for x in xx:person(d,x,foot(j,x),30+x%12,x)
    for j,xx in [(1,[154,528,1003,1377]),(2,[396,872,1270,1521,2104,2288,2472,2789]),(3,[430,769,1107,2511]),(4,[1207,2263,2668]),(5,[1473,1988])]:
        for x in xx:
            y=foot(j,x);h=72+x%33
            beam(d,(x,y+1),(x,y-h),5)
            L(d,bez((x,y-h+8),((x+7,y-h-11),(x+19,y-h-11),(x+22,y-h+4))),steel[2],3)
            lamp(d,x+22,y-h+13);glow(im,x+22,y-h+13,51,58,fire[10],.56)
            beam(d,(x-6,y-3),(x+6,y-3),6)
    f=ls['front'];d=ImageDraw.Draw(f);r=Random(71)
    for x in [6,94,570,1111,1980,2720,3711,4260]:
        for i in range(13):
            a=x+r.randrange(-51,48);b=r.randrange(31,92)
            poly(d,[(a-19,-1),(a+17,-1),(a+9,b*.68),(a+4,b),(a-4,b*.46)],T.ink[1+i%3])
    for x in range(0,f.width,63):
        b=f.height
        poly(d,[(x-17,b),(x,b-r.randrange(13,56)),(x+42,b-r.randrange(9,41)),(x+98,b)],T.ink[1+x%3])
    return ls
def cabin():
    """移动件只画在晨背后。脚点 (45,100)，四道缆槽与主层相接。"""
    im=Image.new('RGBA',(90,116));d=ImageDraw.Draw(im)
    for x in (17,25,63,72):
        L(d,[(x,0),(x,29)],steel[3],3)
        beam(d,(x,11),(45,29),6)
        bolt(d,x,9)
    shell=arch(45,102,35,85,23)
    paint(im,shell,T.tin,lambda u,v:2.6+1.25*np.cos(.128*u+.007*v)+.45*np.cos(.18*v)+2.2*(u/90))
    L(d,shell,T.ink[1],5);L(d,shell[12:42],T.ore[7],3)
    for u in [20,69]:
        q=arch(u,78,6,39,8);poly(d,q,T.ink[1])
        poly(d,arch(u,75,4,33,6),(0,0,0,0))
        L(d,[(u-6,62),(u+6,62)],T.tin[6],2)
        beam(d,(u,80),(u,97),5,T.tin,4)
    for x in (11,79):
        for y in (39,83):
            ell(d,x,y,7,7,T.ink[1]);ell(d,x,y,5,5,T.ore[5]);bolt(d,x,y)
        beam(d,(x,48),(x,74),5,T.tin,6)
    for x in (24,65):
        L(d,[(x,101),(x,105),(x+7,111)],T.ink[2],6)
        bolt(d,x,104)
    q=[(4,100),(85,100),(83,105),(74,109),(17,109),(4,104)]
    poly(d,q,T.ink[1]);L(d,q[:2],T.ore[8],2)
    for u in (13,23,67,76):bolt(d,u,104)
    L(d,[(30,92),(30,43),(35,37),(56,37),(60,42),(60,96)],T.tin[3],2)
    beam(d,(15,35),(75,35),5);beam(d,(18,81),(71,81),5)
    for u in (22,68):bolt(d,u,34,2)
    lamp(d,45,30);glow(im,45,34,42,55,fire[10],.6)
    return im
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
        save(cabin(),OUT/'cabin.png')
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
    from snow_orefold_art import labels8
    for k,im in ls.items():
        arr,isles=labels8(im)
        print(k,'原生八连通',len(isles))
        for ii,n in isles[:10]:
            y,x=np.where(arr==ii);print(n,int(x[0]),int(y[0]))
        assert not isles
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true');ap.add_argument('--review');ap.add_argument('--check',action='store_true');arg=ap.parse_args();ls=full()
    if arg.review:output(ls,arg.review)
    if arg.preview:output(ls)
    if arg.check:checks(ls)

