"""《云》倾钟埠。废货翻料钟的翻边、破口与彩色菌褶相互穿插。
左上天光；花潮品红 / 墨绿。七层依次为天空、菌海、旧泊位、堆场、对岸菌丛、可爬的票秤镇与钟、近水草。
自选很亮档，入口菌冠两侧留出远泊位剪影。用 AI Oscar 虚拟环境的 python -B tools/fungal_bellworks_art.py --design / --thumbs / --preview / --check。
"""
from pathlib import Path
import math,sys,json,argparse,shutil
from random import Random
from PIL import Image,ImageDraw
import numpy as np
sys.path.insert(0,"/Users/jiamulin/Desktop/程序programs/AI Oscar")
import oscarkit
from oscarkit.palette import from_lch, to_lab, oklab_to_srgb
from oscarkit.checks import check_image,report
import fungal_codex_art as F
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art'/'fungal_bellworks'; PRE=OUT/'_preview'
W,H=2560,1000
speeds=dict(sky=0,ridge=.06,far=.18,midfar=.38,mid=.62,main=1.,front=1.4)
nodes=dict(start=(55,826),root=(200,830),ditch=(500,878),pack=(840,839),weigh=(1260,772),throat=(1600,784),foot=(1780,767),landing=(1960,596),shelter=(1810,596),cradle=(1810,470),yoke=(2010,350),upper=(2010,216),rim=(2230,172),yard=(2508,711))
paths=[]
def path(a,b,kind,*via):
    paths.append(dict(a=a,b=b,kind=kind,points=[nodes[a],*via,nodes[b]]))
path('start','root','walk',(125,829))
path('root','ditch','walk',(260,829),(342,843),(410,864))
path('ditch','pack','walk',(566,878),(653,859),(742,849))
path('pack','weigh','walk',(915,824),(1000,816),(1080,793),(1160,772))
path('weigh','throat','walk',(1360,772),(1450,785),(1520,785))
path('throat','foot','walk',(1670,784),(1720,768))
path('foot','landing','stairs',(1820,767),(1940,596))
path('landing','shelter','platform')
path('shelter','cradle','ladder')
path('cradle','yoke','stairs',(1850,470),(1982,350))
path('yoke','upper','ladder')
path('upper','rim','platform',(2060,216),(2160,172))
path('foot','yard','walk',(1890,767),(2040,773),(2190,747),(2350,724))
TERR=[(0,826),*sum([p['points'][:-1] for p in paths[:6]],[]),nodes['foot'],*paths[-1]['points'][1:],(W-1,711)]
def gy(x):
    return int(round(np.interp(x,[p[0] for p in TERR],[p[1] for p in TERR])))
buildings=[(885,39,32,'shelter'),(946,115,58,'barrel'),(1053,81,104,'bunk'),(1120,308,142,'scale'),(1852,66,49,'guard')]
def base(x,typ):return 596 if typ=='guard' else gy(x)
cams={'0':(0,625,(200,830)),'300':(300,674,(500,878)),'640':(640,635,(840,839)),'秤房':(1060,565,(1260,772)),'钟根':(1580,562,(1780,767)),'钟顶':(2030,0,(2230,172))}
def pt(d,p,c):d.polygon([(round(x),round(y)) for x,y in p],fill=c)
def line(d,p,c,w=1):d.line([(round(x),round(y)) for x,y in p],fill=c,width=w)
def size(s): return math.ceil(480+(W-480)*s),math.ceil(270+(H-270)*s)
def save(im,f):
    f.parent.mkdir(parents=True,exist_ok=True)
    if f.relative_to(ROOT).as_posix() in json.loads((ROOT/'art/手改清单.json').read_text())['files']: raise RuntimeError(f)
    im.save(f)
def plans():
    local_paths=list(paths); i=next(i for i,p in enumerate(paths) if p['a']=='pack' and p['b']=='weigh'); original=local_paths[i]['points']; entry=(985,gy(985)); nodes['bunk']=entry
    local_paths[i:i+1]=[dict(a='pack',b='bunk',kind='walk',points=[*original[:2],entry]),dict(a='bunk',b='weigh',kind='walk',points=[entry,*original[2:]])]
    data=dict(size=[W,H],spawn='start',nodes=nodes,paths=local_paths,doors=[dict(at='bunk',to='fungal_raftloft',entry='sill'),dict(at='weigh',to='fungal_weighhouse',entry='outside'),dict(at='throat',to='fungal_dropwell',entry='lip')],layers=[dict(name=k,speed=[s,s]) for k,s in speeds.items()],cameras=cams)
    (OUT/'walk.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def bellpoly():
    return [(1680,686),(1710,633),(1780,600),(1840,514),(1884,383),(1880,290),(1853,248),(1885,211),(1930,240),(1942,160),(1980,119),(2012,121),(2012,170),(2040,183),(2120,165),(2186,115),(2240,115),(2224,190),(2207,270),(2223,395),(2254,460),(2287,496),(2261,516),(2213,503),(2170,557),(2117,571),(2087,612),(2026,617),(1996,648),(1919,664),(1879,702),(1794,718),(1720,767),(1680,751)]
def layout():
    im=Image.new('RGB',(W,H),'#e6dbcb');d=ImageDraw.Draw(im)
    pt(d,TERR+[(W,H),(0,H)],'#394f56')
    pt(d,bellpoly(),'#b47769')
    for x,w,h,k in buildings:
        y=base(x,k);d.rectangle((x,y-h,x+w,y),fill='#766989')
    for p in paths:line(d,p['points'],'#fbc75e',5)
    for n,(x,y) in nodes.items(): d.ellipse((x-5,y-5,x+5,y+5),fill='#fcf6df')
    for i,x in enumerate((90,255,520,732)):
        y=gy(x);z=(110,178,84,58)[i];d.rectangle((x-6,y-z+15,x+6,y-1),fill='#21806e');d.ellipse((x-z//3,y-z,x+z//3,y-z+z//6),fill='#b55384')
    save(im,OUT/'_design/布局.png');plans()
if __name__=='__main__' and '--design' in sys.argv: layout();sys.exit()

def stamp(im,p,x,y,h,r,rise,lean,tilt,age,fog=0,seed=1):
    img,anchor=F.mushroom(p,(0,h,r,rise,lean,tilt,age),fog,seed)
    im.alpha_composite(img,(round(x-anchor),round(y-img.height+1)))
def thumbs():
    # 独立的入口构图试验。用剪影草拟卸料泊位、菌幕和溪，不复用正式层。
    for key in ('mid','bright'):
        p=F.Palette(key);im=F.heavens(p);d=ImageDraw.Draw(im);pk,gr,bk=p.ramps(.55)
        horizon=[(x,149+8*math.sin(x/70)+3*math.sin(x/17)) for x in range(480)]
        pt(d,horizon+[(480,191),(0,191)],gr[6])
        cx=292 if key=='mid' else 360
        pt(d,[(cx-57,151),(cx-50,137),(cx-38,133),(cx-27,105),(cx-32,83),(cx-23,69),(cx-11,77),(cx+8,59),(cx+16,64),(cx+9,99),(cx+23,126),(cx+7,135),(cx-10,133),(cx-32,151)],bk[4])
        for n,x in enumerate((15,100,190,272,423,468)):
            stamp(im,p,x,154+(n%2)*7,18+9*n,11+n*2,11,2,2,1,.6,n+17)
        pt(d,[(0,200),(87,206),(218,220),(374,213),(480,222),(480,270),(0,270)],p.leaf[2])
        big=[(38,217,182,64,54,-7,-5,1),(113,217,68,33,16,8,2,2),(459,225,106,61,40,-12,3,0)]
        if key=='mid':big=[(70,215,125,74,30,-7,-2,2),(400,222,180,93,52,-14,4,1)]
        for n,z in enumerate(big):stamp(im,p,*z,.065,n+127)
        save(im,PRE/'thumbs'/('thumb_'+key+'.png'))
if __name__=='__main__' and '--thumbs' in sys.argv:thumbs();sys.exit()
P=F.Palette('bright')
pk,gr,bk=P.ramps(0)
def ramp(vals):
    return [from_lch(*v) for v in vals]
metal=ramp([(.19,.044,285),(.255,.044,272),(.32,.05,252),(.401,.052,238),(.466,.055,214),(.528,.045,198),(.594,.04,176),(.667,.042,153),(.739,.042,127),(.809,.042,94)])
oxide=ramp([(.27,.04,297),(.38,.058,322),(.454,.061,337),(.53,.065,5),(.606,.065,28),(.68,.064,48),(.757,.06,70)])
cream=F.lch(.864,.052,75)
def blank(k):return Image.new('RGBA',size(speeds[k]))
def circle(d,x,y,r,c):d.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),fill=c)
def curve(d,p,c,w=1):
    coords=F.cubic(p[0],*p[1:]);line(d,coords,c,w)
def dune(d,top,bottom,col):pt(d,[*top,(top[-1][0],bottom),(top[0][0],bottom)],col)
def fungi(im,x,y,seed,scale=1,fog=0):
    rg=Random(seed)
    for j in range(rg.randrange(3,7)):
        u=rg.uniform(-1,1);h=max(9,round(scale*(1-abs(u)*.45)*rg.uniform(14,35))); r=max(3,round(h*rg.uniform(.31,.6)))
        stamp(im,P,round(x+u*scale*26),y,h,r,max(3,round(r*rg.uniform(.38,.84))),round(u*3),round(u*2),rg.choice((0,1,1,2)),fog,seed+j)
def reeds(d,x,y,w,h,n,seed,cols=gr):
    r=Random(seed)
    for j in range(n):
        u=r.uniform(-1,1);xx=x+w*u/2;hh=h*r.uniform(.3,1)*(1-.31*abs(u));lean=r.uniform(-.8,.9)*hh;ww=max(1,hh*.123);t=r.choice((2,3,4,4,5,6))
        pts=[(xx-ww*.4,y),(xx+lean*.33-ww*.37,y-hh*.63),(xx+lean,y-hh),(xx+lean*.58+ww*.32,y-hh*.57),(xx+ww*.7,y)]
        pt(d,pts,cols[t]);line(d,pts[:3],cols[min(8,t+1)])
def band(im,pts,lo,hi,seed):
    d=ImageDraw.Draw(im);x0=0
    for i in range(6):
        m=Random(seed+29*i);p2=[(x,y+i*3+math.sin(x/16+i)*1.8+m.uniform(-.6,.6)) for x,y in pts]
        dune(d,p2,im.height,F.mix(hi,lo,i/5))
def skyline(im,layer,baseline,amp,seed):
    rg=Random(seed);d=ImageDraw.Draw(im);s=speeds[layer];cols=P.ramps({'ridge':.84,'far':.73,'midfar':.51,'mid':.23}[layer])
    p,g,b=cols; xs=list(range(-5,im.width+8,3)); f=lambda x: baseline+amp*(math.sin(x/(87+seed%18))+.37*math.cos(x/(36+seed%9))+.19*math.sin(x/13))
    for x in range(-3,im.width+30,16 if layer=='ridge' else 26 if layer=='far' else 56):
        xx=x+rg.randint(-10,12);y=f(xx)+3
        near=1-min(1,max(0,(xx-im.width*.26)/(im.width*.37)))
        if rg.random()<near*.7+.2:
            h=rg.randint(5,13) if layer=='ridge' else rg.randint(11,30) if layer=='far' else rg.randint(18,58)
            r=max(2,int(h*.44));stamp(im,P,xx,round(y),h,r,max(2,round(r*.55)),rg.randint(-3,3),rg.randint(-3,3),rg.choice((0,1,2)),{'ridge':.86,'far':.78,'midfar':.58,'mid':.33}[layer],seed+xx)
        elif layer!='ridge':
            # Cargo bales have compressed creases and a buckled edge, never a pure rectangle.
            for n in range(rg.randint(2,5)):
                off=rg.randint(-12,15);a=rg.randint(8,26);ht=rg.randint(6,20)
                pp=[(xx+off-a,y-1),(xx+off-a+1,y-ht+4),(xx+off-3,y-ht-2),(xx+off+a,y-ht+1),(xx+off+a+2,y)]
                pt(d,pp,b[3+n%3]);line(d,pp[1:4],b[6])
    track=[(x,f(x)) for x in xs]
    band(im,track,g[4],g[7],seed)
    return f
def backgrounds():
    ls={k:blank(k) for k in speeds}
    sky=F.heavens(P);d=ImageDraw.Draw(sky)
    for y in range(143,270):line(d,[(0,y),(479,y)],F.mix(P.air,P.cloud,(y-142)/640))
    ls['sky']=sky
    skyline(ls['ridge'],'ridge',189,4,215)
    far=ls['far'];fy=skyline(far,'far',263,5,106); d=ImageDraw.Draw(far);rg=Random(23);b=P.ramps(.59)[2]
    # Rear gantry: blind flange, open forks, punched-out void between two supports.
    pts=[(298,269),(311,249),(327,239),(342,221),(350,201),(347,191),(355,183),(364,190),(371,183),(381,175),(388,176),(384,193),(381,210),(387,221),(398,226),(390,230),(378,227),(365,236),(349,236),(335,250),(317,265)]
    pt(d,pts,b[3]);pt(d,[(309,261),(331,249),(350,231),(372,224),(388,225),(379,219),(370,216),(348,226),(336,240)],b[6]);line(d,pts[4:11],b[7],2)
    for x,ww,hh in [(302,70,52),(604,94,67),(663,50,38)]:
        y=round(fy(x)+7);line(d,[(x,y),(x+15,y-hh),(x+ww,y-hh-12)],b[4],3)
        line(d,[(x+4,y),(x+15,y-hh+13),(x+ww,y-hh-12)],b[4],1);line(d,[(x+ww-10,y-hh-10),(x+ww-10,y-13)],b[6])
    rear_fork(d,b);dockyard(d,b)
    mf=ls['midfar'];my=skyline(mf,'midfar',398,10,492)
    m=ls['mid'];sf=skyline(m,'mid',584,16,332);d=ImageDraw.Draw(m)
    # Open flats between clumps. The water gathers in the same basin as the discarded hoop.
    for x in range(0,848):
        y=round(sf(x)+5)
        for j in range(45):
            q=F.mix(P.lake,P.air,.44-.008*j)
            d.point((x,y+j),fill=q)
    for j in range(110):
        x=rg.randrange(0,803);row=round(sf(x))+rg.randrange(9,42);w=rg.randrange(3,29)
        pt(d,[(x,row),(x+w*.42,row-1),(x+w,row),(x+w*.31,row+1)],F.mix(P.lake,P.air,rg.choice((.15,.38,.59))))
    # Approaching town: low shore fungi dominate the west; press bales and loading arms grow eastward.
    for i,(x,hh,rr) in enumerate([(29,126,67),(107,63,39),(270,72,43),(411,107,49),(510,60,32),(673,79,45),(793,51,26),(1329,85,37),(1510,54,38)]):
        yy=round(sf(x)+6);stamp(m,P,x,yy,hh,rr,round(rr*.52),[-5,8,-9,1][i%4],[-4,6,-5][i%3],i%3,.29,124+i)
        reeds(d,x,yy,rr,15,16,i+80,P.ramps(.25)[1])
    drydock(m);reflections(m,sf)
    return ls
def bolt(d,x,y,r=2):
    circle(d,x,y+1,r+1,metal[2]);circle(d,x,y,r,metal[5]);line(d,[(x-r,y),(x-1,y-r),(x,y-r)],metal[8]);d.point((x+1,y+1),fill=metal[2])
def girder(d,a,b,w,light=metal):
    x,y=a;u,v=b;ln=max(1,math.hypot(u-x,v-y));ox=-(v-y)/ln*w*.5;oy=(u-x)/ln*w*.5
    pp=[(x-ox,y-oy),(u-ox,v-oy),(u+ox,v+oy),(x+ox,y+oy)]
    pt(d,pp,light[3]);line(d,pp[:2],light[7],max(1,round(w*.22)));line(d,pp[2:],light[1],max(1,round(w*.18)))
def frame(d,x,y,w,h,open=False,glow=False):
    pts=[(x,y+3),(x+3,y),(x+w-2,y),(x+w,y+4),(x+w-1,y+h),(x,y+h)]
    pt(d,pts,metal[2]);line(d,pts[:4],metal[6],2)
    d.rectangle((x+3,y+4,x+w-3,y+h-2),fill=(0,0,0,0) if open else metal[1])
    line(d,[(x+3,y+h-3),(x+3,y+4),(x+w-4,y+4)],metal[0],2)
    if glow:
        d.rectangle((x+7,y+5,x+w-5,y+h-5),fill=oxide[4]); d.rectangle((x+8,y+6,x+w-7,y+h-7),fill=oxide[6]);line(d,[(x+w//2,y+6),(x+w//2,y+h-4)],metal[3],2)
def housing(im,x,w,h,kind):
    d=ImageDraw.Draw(im);y=base(x,kind);rng=Random(x); wall=metal
    if kind=='guard': y=596
    if kind=='scale':
        p=[(x-8,y+5),(x-8,y-68),(x+6,y-80),(x+36,y-82),(x+36,y-108),(x+81,y-120),(x+120,y-116),(x+137,y-137),(x+205,y-142),(x+228,y-117),(x+274,y-117),(x+w,y-94),(x+w-4,y+8)]
    elif kind=='barrel':
        p=[(x,y+2),(x-1,y-31),(x+5,y-46),(x+17,y-h),(x+w-15,y-h+2),(x+w-4,y-47),(x+w,y-29),(x+w-2,y+8)]
    elif kind=='shelter':
        p=[(x,y+2),(x+2,y-h+11),(x+11,y-h),(x+30,y-h+5),(x+w,y-7),(x+w,y+6)]
    elif kind=='bunk':
        p=[(x,y+4),(x,y-57),(x+8,y-58),(x+10,y-91),(x+29,y-h),(x+61,y-h+8),(x+65,y-64),(x+w,y-54),(x+w-2,y+3)]
    else:p=[(x,y),(x-3,y-h+4),(x+5,y-h),(x+w+4,y-h+3),(x+w,y-32),(x+w,y)]
    pt(d,p,wall[4]);line(d,p[1:-1],wall[7],4)
    # Clipped bent panelwork. Faces change value under the same top-left light.
    xx0=x-10; yy0=y-h-6;mw=w+27;mh=h+19
    mask=Image.new('L',(mw,mh)); pt(ImageDraw.Draw(mask),[(a-xx0,b-yy0) for a,b in p],255)
    face=Image.new('RGBA',(mw,mh));fd=ImageDraw.Draw(face)
    for j in range(18 if kind=='scale' else 8):
        xx=rng.randrange(mw);yy=rng.randrange(mh);a=rng.randrange(9,59)
        pt(fd,[(xx,yy),(xx+a,yy-2),(xx+a*1.14,yy+2),(xx+a*.3,yy+7),(xx+2,yy+18)],wall[rng.choice([3,4,5])]);line(fd,[(xx+1,yy+4),(xx+a*.36,yy+2),(xx+a*.7,yy+1)],wall[6])
    im.paste(face,(xx0,yy0),Image.fromarray(np.minimum(np.asarray(face.getchannel('A')),np.asarray(mask))))
    if kind=='scale':
        for a in (24,52,86,219,248,278):frame(d,x+a,y-58,19 if a<200 else 24,24,open=True)
        for a in (105,134,161,189):frame(d,x+a,y-101,19,23,glow=a==134)
        for a in (5,76,212,300):girder(d,(x+a,y-73),(x+a,y+4),6)
        # Street-level counter, deep double door and bundles of cancelled ration tickets.
        frame(d,1236,y-52,46,53);d.rectangle((1244,y-48,1255,y-8),fill=metal[2]);line(d,[(1266,y-31),(1272,y-31)],cream,2)
        for j in range(5):
            xx=x+45+j*5;line(d,[(xx,y-41),(xx-2,y-21+j%3*3)],oxide[3+j%3],3)
        # Balance beam supported in a fork. One loaded pan sunk lower than the empty one.
        cx=x+124;by=y-137;girder(d,(cx,by+3),(cx+8,by-43),8)
        a=(x-29,by-23);b=(x+248,by-63);girder(d,a,b,7);circle(d,cx+8,by-41,7,metal[3]);bolt(d,cx+8,by-41,3)
        for (xx,yy),lower,span in [(a,53,25),(b,37,19)]:
            line(d,[(xx,yy),(xx-span,yy+lower),(xx+span,yy+lower),(xx,yy)],metal[2],2)
            pt(d,[(xx-span-4,yy+lower-1),(xx+span+3,yy+lower-1),(xx+span*.59,yy+lower+7),(xx-span*.61,yy+lower+5)],metal[3])
            line(d,[(xx-span,yy+lower-2),(xx+span,yy+lower-2)],metal[7],2)
        girder(d,(x+238,y-116),(x+296,y-112),6);fungi(im,x+259,y-114,231,.66,.06);counter(d,x,y)
    elif kind=='barrel':
        barrelwork(d,x,y,w,h)
        for a in (15,85):curve(d,[(x+a,y-h+1),((x+a-7,y-h+13),(x+a-8,y-14),(x+a-5,y+3))],wall[2],4)
        frame(d,x+28,y-34,22,37);frame(d,x+62,y-36,16,14,glow=True)
    elif kind=='bunk':
        frame(d,x+22,y-84,24,21,open=True);frame(d,x+49,y-47,20,49);girder(d,(x+4,y-57),(x+w+1,y-58),6)
        for j in range(6):line(d,[(x+4,y-j*8),(x+16,y-j*8)],wall[6],2)
        for k in (4,16):line(d,[(x+k,y+4),(x+k,y-59)],wall[3],2)
    else:
        frame(d,x+7,y-min(31,h-6),min(21,w-13),min(33,h-5),glow=kind=='guard')
        if kind=='guard':frame(d,x+35,y-37,22,21,open=True)
    for k in range(2 if kind=='shelter' else 6):
        xx=x+rng.randrange(w);yy= y-rng.randrange(4,max(5,h//2));bolt(d,xx,yy,1)

def bell(im):
    x0,y0=1660,93; ww,hh=650,685; shape=Image.new('L',(ww,hh))
    ext=[(x-x0,y-y0) for x,y in bellpoly()]
    def P2(p):return [(x-x0,y-y0) for x,y in p]
    s=ImageDraw.Draw(shape);pt(s,ext,255)
    for x,y,r in [(1987,153,13),(2204,147,12)]:circle(s,x-x0,y-y0,r,0)
    # Cracked lower lip and torn register open to sky through the shell.
    for h in [[(2118,449),(2138,417),(2150,409),(2145,444),(2127,470),(2112,486)],[(1904,473),(1922,440),(1934,438),(1920,462),(1919,482),(1899,496)]]:
        pt(s,P2(h),0)
    Y,X=np.mgrid[:hh,:ww];X=X+x0;Y=Y+y0
    # Shell rolled from broad curved gores; zones approach the edge in bunched folds.
    v=np.maximum(0.,(Y-109)/655)
    axis=(X-(2015-177*v**1.9))/(1+1.17*v**2)
    shade=4.6+1.3*np.cos((axis+66)/79)-.95*np.sin((Y+.23*X)/122)+.34*np.cos(Y/29+.011*X)
    rib=((axis+280+.15*(Y-109))%77)/77
    shade+=np.where(rib<.058,1.35,np.where(rib<.19,-1.18,0))
    layers=(Y+.47*(X-1920)+15*np.cos(X/78))/77
    shade+=np.where(layers%1<.035,1.25,np.where(layers%1<.1,-1.2,0))
    val=np.clip(np.rint(shade),1,8).astype(int); aa=np.zeros((hh,ww,4),np.uint8);aa[:,:,:3]=np.array(metal)[val];aa[:,:,3]=np.asarray(shape);sheet=Image.fromarray(aa);d=ImageDraw.Draw(sheet);r=Random(3342)
    for i in range(110):
        x=r.randint(1681,2280);y=r.randint(127,757);w=r.randint(5,35);h=r.randint(2,9)
        p=[(x,y),(x+w*.33,y-3),(x+w,y-h),(x+w*.85,y+1),(x+w*.45,y+2),(x+w*.13,y+h*1.25)]
        pt(d,P2(p),metal[r.choice((3,4,5,6))] if i%4 else oxide[r.choice((2,3,4))])
        if i%4==0:line(d,P2([(x+w*.37,y),(x+w*.29,y+h+6),(x+w*.15,y+h*2+8)]),oxide[2],2)
    # Stamped Ministry seal: crescent surrounding two stacked ingots, chipped at the bottom.
    c=(2047-x0,318-y0);cx,cy=c;d.arc((cx-35,cy-35,cx+35,cy+35),211,500,fill=metal[7],width=5)
    for j in (0,12):pt(d,[(cx-14+j*.3,cy-7+j),(cx+16+j*.3,cy-17+j),(cx+11,cy-6+j),(cx-18,cy+4+j)],metal[7])
    # Armoured lower lip, its three nested arcs and the broken tooth leave an undercut against sky.
    lip=bellpoly()[18:];line(d,P2(lip),metal[1],16);line(d,P2([(x,y-12) for x,y in lip]),metal[6],5)
    for x,y in lip[1:-1]:bolt(d,x-x0,y-y0-8,3)
    # Rivet clusters along curved seams; no dashed lines used as an edge.
    for xx,yy in [(1937,318),(1978,268),(2081,415),(2020,533),(1856,606),(1908,522),(1993,204),(2176,320),(1794,680)]:
        for dx,dy in [(0,0),(11,-4),(3,10)]:bolt(d,xx+dx-x0,yy+dy-y0,2)
    sheet.putalpha(shape);im.alpha_composite(sheet,(x0,y0))
    d=ImageDraw.Draw(im)
    # The collapsed unloading bell rests in two cradles, with a visible throat below the torn rim.
    for xx,yy,top in ((1745,gy(1745),695),(2045,gy(2045),616),(2223,gy(2223),505)):
        girder(d,(xx-29,yy+5),(xx,top),17);girder(d,(xx+38,yy+6),(xx+4,top+2),11);bolt(d,xx,top,5)
    for i,(xx,yy,ht,rr) in enumerate([(1740,703,84,55),(1865,541,37,22),(2197,179,43,31),(2240,505,94,68),(1823,613,48,24)]):
        stamp(im,P,xx,yy,ht,rr,round(rr*.49),-4+i,4-i,2 if i in (0,3) else 1,.045,763+i)
def stairs(d):
    for p in paths[6:-1]:
        pts=p['points']
        for (x,y),(u,v) in zip(pts,pts[1:]):
            if p['kind']=='ladder':
                for a in (-8,7):girder(d,(x+a,y+3),(u+a,v-8),4)
                for yy in range(round(v)-3,round(y),10):line(d,[(x-7,yy),(u+7,yy)],metal[6],3)
                for yy in range(round(v)+14,round(y),47):
                    line(d,[(x+9,yy),(x+20,yy+3),(x+24,yy-5)],metal[2],3)
            else:
                girder(d,(x,y+5),(u,v+5),10)
                if u!=x:
                    n=max(1,int(max(abs(v-y)/4.3,abs(u-x)/19)))
                    for i in range(n):
                        a=i/n; b=(i+1)/n; xx=x+(u-x)*a;yy=y+(v-y)*a
                        line(d,[(xx,yy),(x+(u-x)*b,yy)],metal[7],2)
                    if abs(v-y)<90:
                        for i in range(0,n,3):
                            a=i/n;xx=x+(u-x)*a; yy=y+(v-y)*a
                            line(d,[(xx,yy),(xx,yy-16)],metal[3],2)
                        line(d,[(x,y-16),(u,v-16)],metal[4],2)
def throat(im):
    d=ImageDraw.Draw(im); x,y=1600,784
    # Seven-plate mouth enclosing the open door.
    for j,r in enumerate((50,45,40)):
        d.ellipse((x-r,y-r*1.37,x+r,y+r*.55),fill=metal[(2,6,2)[j]])
    frame(d,x-22,y-52,43,54);line(d,[(x-23,y-53),(x-12,y-61),(x+18,y-58)],metal[8],3)
    for xx,yy in [(-32,-31),(-20,-52),(30,-37),(39,-19)]:bolt(d,x+xx,y+yy,2)
    circle(d,x+28,y-30,5,oxide[2]);circle(d,x+27,y-32,2,cream)
def discarded(d,x,y,s=1):
    # Compressed shipping rings with two unequal torn ends.
    w=round(s*52);h=round(s*29)
    d.arc((x-w,y-h,x+w,y+h//2),165,354,fill=metal[2],width=max(3,round(5*s)))
    d.arc((x-w,y-h-1,x+w,y+h//2-1),188,273,fill=metal[6],width=max(1,round(2*s)))
    pt(d,[(x+w-7,y+2),(x+w+1,y-14),(x+w+8,y-18),(x+w+4,y-4),(x+w+6,y+3)],metal[4]);bolt(d,x-w+5,y-5,2)
def rock(d,x,y,w,h,colors,seed):
    r=Random(seed);v=r.uniform(-.2,.2)
    a=[(x-w*.58,y-1),(x-w*.48,y-h*.42),(x-w*(.24+v),y-h*.95),(x+w*.12,y-h),(x+w*.45,y-h*.48),(x+w*.55,y-1)]
    pt(d,a,colors[2]);pt(d,[a[0],a[1],a[2],a[3],(x+w*.12,y-h*.53),(x-w*.21,y-h*.31)],colors[5]);pt(d,[a[3],a[4],(x+w*.24,y-h*.23),(x+w*.12,y-h*.53)],colors[4])
def ground(im):
    d=ImageDraw.Draw(im);r=Random(244);xs=list(range(W))
    ys=[gy(x) for x in xs]
    for x,y in zip(xs,ys):
        t=round(2*math.sin(x/8)+1.5*math.sin(x/3)); d.line((x,y+1,x,H),fill=bk[1])
        d.line((x,y+2,x,y+8+t),fill=gr[4]);d.line((x,y,x,y+2+(t>0)),fill=gr[6])
    # Clay holds successive old tide levels and slow drips. Continuous sinuous strata pinch out.
    for j in range(390):
        x=r.randrange(-20,W);y=gy(x)+r.randrange(6,92);w=r.randrange(5,66);dep=r.randrange(2,9)
        if j%6==0:
            line(d,[(x,y),(x+6,y+2),(x+9,y+9),(x+17,y+11),(x+20,y+16)],bk[0],2)
        else:
            pt(d,[(x,y),(x+w*.33,y-2),(x+w*.77,y-3),(x+w,y-2),(x+w*.42,y+dep),(x+w*.14,y+dep-1)],bk[r.choice((0,2,2,3))])
    for x in [24,73,98,302,328,387,448,593,623,704,815,864,1420,1557,1642,1754,2156,2287,2342,2467]:
        y=gy(x);rock(d,x,y+3,r.randrange(10,34),r.randrange(4,12),metal,x+19)
        reeds(d,x-4,y+2,r.randrange(9,26),r.randrange(7,20),r.randrange(7,15),x)
    for x in [32,86,281,338,397,578,643,761,863,1127,1423,1770,2165,2391]:
        fungi(im,x,gy(x)+1,x+29,.52 if x%2 else .73,.01)
def rear_fork(d,b):
    # Negative spaces below the fork preserve a readable loading cradle through the haze.
    d.ellipse((373,180,382,191),fill=P.cloud)
    line(d,[(380,179),(375,181),(372,189)],b[6],2)
    line(d,[(349,200),(356,184),(361,190)],b[5],3)
    for x,y in [(357,198),(367,203),(379,214)]:circle(d,x,y,2,b[6])
    line(d,[(330,237),(340,216),(355,208),(381,204)],b[4],2)
    line(d,[(340,216),(349,223),(355,208),(363,218),(368,207)],b[5],2)
def reflections(im,sf):
    # Project each actual shoreline cap into the water in short, opaque continuous banks of colour.
    rng=Random(205); d=ImageDraw.Draw(im)
    for i,(x,hh,rr) in enumerate([(29,126,67),(107,63,39),(270,72,43),(411,107,49),(510,60,32),(673,79,45)]):
        yy=round(sf(x)+6);shape,anchor=F.mushroom(P,(0,hh,rr,round(rr*.52),[-5,8,-9,1][i%4],[-4,6,-5][i%3],i%3),.29,124+i)
        pix=np.asarray(shape); height=38 if hh>70 else 27
        for j in range(1,height):
            if j%5==2 or j%9==6:continue
            row=min(shape.height-1,max(0,shape.height-1-round((j/height)**.93*hh)))
            shift=round(2.4*math.sin(j*.63)+.9*math.cos(j*1.94))
            for u in range(0,shape.width,2):
                xx=x-anchor+u+shift;Y=yy+j
                if not pix[row,u,3] or Y<round(sf(xx)+5) or Y>round(sf(xx)+47):continue
                color=F.mix(tuple(pix[row,u,:3]),P.lake,.63+.2*j/height)
                d.line((xx,Y,xx+1,Y),fill=color)
        line(d,[(x-7,yy+1),(x,yy),(x+8,yy+1)],F.mix(P.lake,P.air,.67))
def dockyard(d,b):
    # Laminated cargo bales on the far bank, tied down on one side by a bent loading rail.
    for row,xx,yy,w,h in [(0,642,259,46,13),(0,688,262,51,17),(0,740,257,35,18),(1,654,246,49,16),(1,702,245,40,14),(2,680,233,42,11),(0,580,267,41,17),(1,591,252,29,10)]:
        q=[(xx,yy+1),(xx-2,yy-h+4),(xx+5,yy-h-1),(xx+w-5,yy-h+1),(xx+w,yy-h+5),(xx+w-2,yy)]
        pt(d,q,b[4+row%2]);line(d,q[1:5],b[7],2)
        line(d,[(xx+7,yy-3),(xx+w*.32,yy-6),(xx+w*.53,yy-3),(xx+w-6,yy-5)],b[6])
        for dx in (w//3,w-9):line(d,[(xx+dx,yy-h+1),(xx+dx-2,yy-2)],b[3])
    line(d,[(585,265),(585,236),(608,219),(661,217)],b[3],3);line(d,[(587,239),(608,226),(655,218)],b[5],2)
    line(d,[(650,220),(650,233),(653,237),(659,234)],b[3],2)
def barrelwork(d,x,y,w,h):
    for j,hue in [(6,metal[7]),(13,metal[6]),(23,metal[5])]:
        pt(d,[(x+13,y-h+j),(x+28,y-h+j-2),(x+73,y-h+j),(x+w-8,y-h+j+3),(x+w-4,y-h+j+6),(x+49,y-h+j+3),(x+10,y-h+j+3)],hue)
    for u in (14,85):
        curve(d,[(x+u+2,y-h+2),((x+u-8,y-h+18),(x+u-10,y-9),(x+u-4,y+2))],metal[3],5)
        curve(d,[(x+u+1,y-h+2),((x+u-9,y-h+18),(x+u-11,y-9),(x+u-5,y+2))],metal[7],2)
    curve(d,[(x+60,y-12),((x+74,y-9),(x+86,y-15),(x+111,y-9))],oxide[3],3)
    bolt(d,x+6,y-19,2)
def counter(d,x,y):
    xx=x+30;yy=y-37
    girder(d,(xx-3,yy),(xx+47,yy),6)
    for j,(u,length,width) in enumerate([(2,15,5),(9,23,4),(17,13,5),(25,19,3),(34,9,5)]):
        x0=xx+u;y0=yy+1;c=(oxide[4],oxide[5],metal[7])[j%3]
        pt(d,[(x0,y0),(x0+width,y0),(x0+width-1,y0+length-2),(x0+1,y0+length),(x0-1,y0+length-3)],c)
        line(d,[(x0+1,y0+3),(x0+width-1,y0+3)],oxide[2])
    pt(d,[(xx-5,y-11),(xx+55,y-12),(xx+59,y-8),(xx-7,y-7)],metal[6]);line(d,[(xx+5,y-8),(xx+9,y-3),(xx+15,y-9)],metal[2],2)
def roots_on_bell(im):
    d=ImageDraw.Draw(im)
    for xx,yy,dirn in [(1740,703,-1),(1740,702,1),(1865,540,-1),(2240,505,1)]:
        for j in range(4):
            dx=(10+j*5)*dirn;dy=8+j*2
            curve(d,[(xx+j-3,yy-8),((xx+dirn*2,yy-1),(xx+dx*.5,yy+1),(xx+dx*.78,yy+dy*.54)),((xx+dx,yy+dy*.87),(xx+dx*1.14,yy+dy*.7),(xx+dx*1.2,yy+dy))],gr[3+j%3],max(1,4-j))
    for xx,yy in [(1750,744),(2071,717),(2233,672)]:
        girder(d,(xx-12,yy-20),(xx+9,yy+3),8);bolt(d,xx-3,yy-10,3)


def bog(im):
    d=ImageDraw.Draw(im);rg=Random(2983)
    # The roots descend from the wet turf and fan around compressed scrap below it.
    for x in (34,86,129,148,286,340,443,563,644,761,860,1078,1410,1545,1753,2361):
        y=gy(x)+3;direc=rg.choice((-1,1))
        for j in range(3):
            dx=rg.randrange(15,39)*direc;dy=rg.randrange(11,30)
            curve(d,[(x+j*3,y),((x+3*direc,y+6),(x+dx*.38,y+7),(x+dx*.52,y+dy*.43)),((x+dx*.6,y+dy*.64),(x+dx*.28,y+dy*.9),(x+dx,y+dy))],gr[2+j%2],2 if j==0 else 1)
            line(d,[(x+dx*.52,y+dy*.43),(x+dx*.7,y+dy*.4),(x+dx*1.12,y+dy*.74)],bk[3])
        for j in range(rg.randrange(2,5)):
            xx=x+rg.randrange(-10,14); yy=gy(xx)+rg.randrange(2,8)
            pt(d,[(xx,yy),(xx+5,yy-1),(xx+9,yy),(xx+4,yy+1)],gr[5])
def packing(d,x,y):
    # Crushed crate rests against the hoop; its peeled strap is still attached to the buckle.
    pts=[(x-27,y-2),(x-24,y-15),(x-14,y-20),(x+1,y-18),(x+9,y-11),(x+5,y)]
    pt(d,pts,oxide[2]);line(d,pts[1:5],oxide[4],2)
    pt(d,[(x-20,y-13),(x-11,y-16),(x-8,y-6),(x-16,y-7)],oxide[3]);line(d,[(x-11,y-16),(x-4,y-4),(x+2,y-4)],metal[7],2)
    curve(d,[(x-3,y-13),((x+8,y-26),(x+15,y-17),(x+13,y-10)),((x+10,y-5),(x+20,y-7),(x+21,y-11))],oxide[4],2);bolt(d,x-7,y-11,2)
def dial_pan(d,x,y):
    # Counterweight in the low pan, the hanging seals and spider linkages feed a large mechanical dial.
    xx,yy=x-29,y-137-23+53
    pt(d,[(xx-14,yy),(xx-13,yy-7),(xx-6,yy-11),(xx+6,yy-11),(xx+13,yy-3),(xx+12,yy)],metal[3]);line(d,[(xx-13,yy-7),(xx-6,yy-11),(xx+5,yy-11)],oxide[5],2)
    d.arc((xx-5,yy-21,xx+5,yy-7),178,366,fill=metal[4],width=3)
    cx,cy=x+184,y-109
    girder(d,(x+138,y-154),(cx-29,cy+10),4)
    d.pieslice((cx-25,cy-25,cx+25,cy+25),172,366,fill=metal[2]);d.pieslice((cx-21,cy-21,cx+21,cy+21),183,355,fill=metal[7]);d.pieslice((cx-17,cy-17,cx+17,cy+17),180,360,fill=metal[6])
    for k in (-2.8,-2.51,-2.11,-1.64,-1.15,-.64,-.28):
        line(d,[(cx+16*math.cos(k),cy+16*math.sin(k)),(cx+20*math.cos(k),cy+20*math.sin(k))],metal[3],1)
    pt(d,[(cx-2,cy),(cx-15,cy-13),(cx+3,cy-2)],oxide[3]);bolt(d,cx,cy-1,2)
    # Two old tickets caught in the rain gutter, a split drain with a rust apron on the affluent end.
    xx=x+287;yy=y-90
    line(d,[(xx-9,yy-6),(xx+3,yy-6),(xx+3,yy+19),(xx-2,yy+23),(xx-2,yy+38)],metal[2],5);line(d,[(xx-9,yy-7),(xx+1,yy-7),(xx+1,yy+18)],metal[6],2)
    for dx,ln in [(-2,12),(1,8),(3,5)]:line(d,[(xx+dx,yy+37),(xx+dx,yy+37+ln)],oxide[3],1)
def well_steps(im):
    d=ImageDraw.Draw(im);x,y=1600,784
    for j in range(3):
        yy=y-5-j*7;xx=x-19+j*4
        pt(d,[(xx,yy),(x+18-j*3,yy-1),(x+17-j*3,yy+3),(xx-1,yy+4)],metal[2+j%2])
        line(d,[(xx,yy-1),(x+15-j*4,yy-1)],metal[4])
    for xx in (x-11,x+4):girder(d,(xx,y-44),(xx,y-22),3)
    for yy in (y-39,y-33,y-27):line(d,[(x-11,yy),(x+4,yy)],metal[5],2)
    curve(d,[(x-43,y-15),((x-40,y-38),(x-38,y-44),(x-31,y-52))],oxide[4],2)
def stoppers(d):
    for xx,yy in [(2163,172),(2222,172)]:
        girder(d,(xx,yy+4),(xx+2,yy-9),5);bolt(d,xx+1,yy-7,2)
    curve(d,[(2183,174),((2202,181),(2201,191),(2191,191)),((2187,191),(2185,188),(2188,185))],oxide[4],3)
    pt(d,[(2165,172),(2182,171),(2184,173),(2173,174),(2165,174)],metal[8])


def drydock(im):
    # A stripped hull intercepts the line of sight on approach. Its half-cut bulkheads are seen
    # through the belly of the unloading bell; the distant rig cannot present itself as a duplicate.
    d=ImageDraw.Draw(im);t=[F.mix(c,P.air,.54) for c in metal]
    rust=[F.mix(c,P.air,.60) for c in oxide]
    pts=[(825,613),(832,497),(844,450),(863,437),(875,407),(902,401),(908,386),(926,380),(939,334),(962,331),(972,302),(1000,296),(1021,267),(1042,265),(1057,220),(1080,215),(1086,172),(1112,164),(1122,142),(1151,142),(1158,148),(1204,149),(1222,155),(1263,154),(1287,160),(1312,190),(1329,221),(1353,236),(1365,289),(1397,316),(1434,449),(1449,593)]
    pt(d,pts,t[4]);line(d,pts[1:-1],t[7],3)
    # Protruding ribs face the setting light. Rust pools around the drain mouths.
    for i,(a,b) in enumerate(zip(pts[1:-1],pts[2:-1])):
        if i%3:continue
        x,y=a;u,v=b
        pt(d,[(x,y+4),(u,v+3),(u+12,v+25),(x+16,y+43)],t[5])
    for x,y,span in [(882,433,76),(942,361,89),(1029,283,64),(1101,194,98),(1181,191,87),(1256,209,51),(1307,296,40)]:
        pts2=[(x,y),(x+span*.42,y-2),(x+span,y-1),(x+span-2,y+9),(x+span*.44,y+12),(x+3,y+10)]
        pt(d,pts2,t[3]);line(d,pts2[:3],t[6],2)
        for a in (.21,.61,.8):line(d,[(x+span*a,y),(x+span*a-3,y+11)],t[5],3)
    for x,y in [(950,415),(1021,355),(1160,243),(1236,269),(1322,366)]:
        line(d,[(x,y),(x+14,y+12),(x+18,y+31),(x+32,y+38)],rust[2],3)
    for i,x in enumerate((908,933,1010,1074,1170,1211,1273,1329)):
        yy=[420,395,327,261,170,177,193,244][i]
        curve(d,[(x,yy),((x+13,yy+36),(x+74,yy+52),(x+102,yy+50))],t[5],3)
    # Empty hold doors expose the weather and the cargo mounds through the opposite side.
    for k,(x,y,w,h) in enumerate([(940,503,77,45),(1115,474,82,71),(1211,453,133,76),(1322,366,55,57)]):
        q=[(x,y+12),(x+10,y+2),(x+int(w*.68),y),(x+w-4,y+4),(x+w,y+12),(x+w-4,y+h-5),(x+w-11,y+h),(x+3,y+h-2)]
        pt(d,q,(0,0,0,0));line(d,q[0:5],t[6],3);line(d,q[4:7],t[2],3)
        for a in [x+9,x+w-14]:line(d,[(a,y+h-3),(a+3,y+h-7)],rust[3],2)
    for x,y,w,h in [(878,478,41,25),(987,432,78,41),(1028,497,58,34),(1117,395,84,53),(1232,346,85,60),(1311,479,70,27)]:
        pt(d,[(x,y),(x+w,y-3),(x+w-8,y+h-4),(x+w*.42,y+h),(x+6,y+h-4)],t[5])
        line(d,[(x+5,y+h-6),(x+w*.43,y+h-2),(x+w-10,y+h-6)],t[3],2)
        for dx,dy in [(7,6),(w-11,3),(w-15,h-8)]:circle(d,x+dx,y+dy,2,t[3])
    # The keel disappears into shore silt instead of ending above it.
    pt(d,[(825,596),(913,590),(1090,574),(1223,570),(1449,579),(1449,im.height),(825,im.height)],t[3])
def emblem(d,x,y):
    pt(d,[(x-12,y-7),(x+12,y-7),(x+14,y-5),(x+12,y+8),(x-12,y+8)],metal[3])
    pt(d,[(x-6,y-4),(x+8,y-4),(x+5,y-1),(x-3,y),(x-5,y+2)],metal[8])
    pt(d,[(x-6,y+1),(x-2,y+2),(x+5,y+1),(x+2,y+4),(x-4,y+4)],metal[7])


def full():
    ls=backgrounds(); im=ls['main'];d=ImageDraw.Draw(im)
    for i,(x,h,r,rise,lean,tilt,age) in enumerate([(40,188,80,45,-8,-8,1),(87,77,34,19,7,5,0),(287,132,58,41,9,-6,0),(365,74,48,20,-8,4,2),(560,118,81,22,20,-9,2),(724,60,25,16,4,5,1),(882,65,27,19,-3,-3,0),(1490,105,52,33,8,-7,2),(2360,114,77,33,-12,-7,2),(2460,158,57,46,13,9,0)]):
        stamp(im,P,x,gy(x)+4,h,r,rise,lean,tilt,age,.025,471+i)
    for xx,s in ((492,.38),(668,.80),(795,.69),(1471,.76),(2413,1.5)): discarded(d,xx,gy(xx)+2,s)
    packing(d,682,gy(682));packing(d,806,gy(806));bell(im);roots_on_bell(im);stairs(d);stoppers(d)
    for x,w,h,k in buildings:housing(im,x,w,h,k)
    dial_pan(d,1120,base(1120,"scale"));emblem(d,1259,711);throat(im);well_steps(im);ground(im);bog(im)
    # Narrow foreground only at intermittent wetland and quay edges.
    front=ls['front'];fd=ImageDraw.Draw(front);rng=Random(58)
    for i,x in enumerate([34,93,524,755,1418,2351,3069,3336]):
        wx=round(x/1.4);yy=round((gy(wx)-205)*1.4+270)+rng.randrange(-5,7)
        pt(fd,[(x-74,yy+11),(x-31,yy-5),(x+7,yy-8),(x+61,yy),(x+99,yy+18),(x+100,yy+44),(x-70,yy+44)],gr[1])
        reeds(fd,x-3,yy+1,83,34+rng.randrange(0,16),29,13+x,[gr[0],gr[0],gr[1],gr[1],gr[2],gr[3],gr[4],gr[4],gr[5],gr[6]])
    return ls
def comp(ls,cam):
    x,y,(xx,yy)=cam;im=Image.new('RGBA',(480,270))
    for k,s in speeds.items():
        if k=='front':
            im.alpha_composite(F.chen_idle(),(xx-x-28,yy-y-56))
        a,b=round(x*s),round(y*s)
        im.alpha_composite(ls[k].crop((a,b,a+480,b+270)))
    return im
def outputs(ls,review=None):
    for key,cam in cams.items():
        a=comp(ls,cam)
        if review:save(a.resize((1920,1080),Image.Resampling.NEAREST),PRE/'selfcheck'/f'{review}_cam_{key}.png')
        else:
            save(a,PRE/f'final_cam_{key}.png')
            if key=='0':save(a.resize((1920,1080),Image.Resampling.NEAREST),PRE/'final_1920.png')
    if not review:
        for k,im in ls.items():save(im,OUT/(k+'.png'))
        route=Image.new('RGBA',(W,H),F.lch(.84,.028,95));route.alpha_composite(ls['main']);d=ImageDraw.Draw(route)
        for p in paths:line(d,p['points'],F.lch(.87,.155,78),5)
        for key,(x,y) in nodes.items():circle(d,x,y,5,cream)
        save(route.resize((1280,500),Image.Resampling.NEAREST),PRE/'路线.png')
def check(ls):
    for k,s in speeds.items():
        assert ls[k].size==size(s)
        assert set(np.unique(np.array(ls[k].getchannel('A'))))<={0,255}
    for cam in cams.values():
        result=check_image(np.asarray(comp(ls,cam)),'block_room');print(report(result,str(cam[:2])))
        assert all(row['level']!='FAIL' for row in result)
    # Flood from the bottom of the main layer in 8-connectivity. With a non-rectangular terrain surface, PIL floodfill 4-neighbors after 1px diagonal bridge.
    from PIL import ImageFilter
    mask=ls['main'].getchannel('A');m=mask.filter(ImageFilter.MaxFilter(3));ImageDraw.floodfill(m,(0,H-1),90)
    non=int(np.sum((np.array(m)==255)&(np.array(mask)>0)));print('主层未连地的实体像素',non); assert non==0
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--preview',action='store_true');a.add_argument('--review');a.add_argument('--check',action='store_true');args=a.parse_args();ls=full()
    if args.preview: outputs(ls)
    if args.review:outputs(ls,args.review)
    if args.check:check(ls)

