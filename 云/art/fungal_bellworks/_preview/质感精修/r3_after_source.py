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
    lower=[(1680,686),(1710,633),(1780,600),(1840,514),(1884,383),(1880,290),(1853,248),(1885,211),(1930,240),(1942,160),(1980,119),(2012,121),(2012,170)]
    # 样稿的几何图在文件底部定义前也可单独生成。
    arc=F.cubic((2040,183),((2060,180),(2083,181),(2112,164)),((2125,155),(2137,126),(2149,118)),((2157,111),(2166,111),(2173,116)),((2180,120),(2180,132),(2179,140)),((2178,149),(2185,154),(2193,157)),((2205,162),(2210,170),(2220,173)),((2229,175),(2240,171),(2248,177)),((2257,187),(2248,198),(2241,205)),((2227,217),(2209,247),(2207,270)))
    return lower+arc+[(2223,395),(2254,460),(2287,496),(2261,516),(2213,503),(2170,557),(2117,571),(2087,612),(2026,617),(1996,648),(1919,664),(1879,702),(1794,718),(1720,767),(1680,751)]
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
        pt(d,pts,cols[t]);line(d,pts[:3],cols[min(len(cols)-1,t+1)])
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
    sky=pearl_weather();d=ImageDraw.Draw(sky)
    ls['sky']=sky
    oldshore(ls['ridge'],'ridge',189,4,215)
    far=ls['far'];fy=oldshore(far,'far',263,5,106); d=ImageDraw.Draw(far);rg=Random(23);b=P.ramps(.59)[2]
    # Rear gantry: blind flange, open forks, punched-out void between two supports.
    pts=[(298,269),(311,249),(327,239),(342,221),(350,201),(347,191),(355,183),(364,190),(371,183),(381,175),(388,176),(384,193),(381,210),(387,221),(398,226),(390,230),(378,227),(365,236),(349,236),(335,250),(317,265)]
    pt(d,pts,b[3]);pt(d,[(309,261),(331,249),(350,231),(372,224),(388,225),(379,219),(370,216),(348,226),(336,240)],b[6]);line(d,pts[4:11],b[7],2)
    for x,ww,hh in [(302,70,52),(604,94,67),(663,50,38)]:
        y=round(fy(x)+7);line(d,[(x,y),(x+15,y-hh),(x+ww,y-hh-12)],b[4],3)
        line(d,[(x+4,y),(x+15,y-hh+13),(x+ww,y-hh-12)],b[4],1);line(d,[(x+ww-10,y-hh-10),(x+ww-10,y-13)],b[6])
    aftwater(far);rear_fork(d,b);dockyard(d,b)
    mf=ls['midfar'];my=oldshore(mf,'midfar',398,10,492)
    shipping_horizon(far)
    m=ls['mid'];watermeadow(m);remains(m);open_hull(m);backstreet(m)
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
    for x,y,r in [(1987,153,13)]:circle(s,x-x0,y-y0,r,0)
    s.ellipse((2163-x0-6,136-y0-9,2163-x0+7,136-y0+8),fill=0)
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
    val=np.clip(np.rint(shade),1,8).astype(int); aa=np.zeros((hh,ww,4),np.uint8);aa[:,:,:3]=np.array(metal)[val];aa[:,:,3]=np.asarray(shape);sheet=wash_bell(Image.fromarray(aa),x0,y0,shape);d=ImageDraw.Draw(sheet);r=Random(3342)
    for i in range(28):
        x=r.randint(1681,2280);y=r.randint(127,757);w=r.randint(5,35);h=r.randint(2,9)
        p=[(x,y),(x+w*.33,y-3),(x+w,y-h),(x+w*.85,y+1),(x+w*.45,y+2),(x+w*.13,y+h*1.25)]
        pt(d,P2(p),metal[r.choice((3,4,5,6))] if i%4 else oxide[r.choice((2,3,4))])
        if i%4==0:line(d,P2([(x+w*.37,y),(x+w*.29,y+h+6),(x+w*.15,y+h*2+8)]),oxide[2],2)
    # Stamped Ministry seal: crescent surrounding two stacked ingots, chipped at the bottom.
    c=(2047-x0,318-y0);cx,cy=c;d.arc((cx-35,cy-35,cx+35,cy+35),211,500,fill=metal[7],width=5)
    for j in (0,12):pt(d,[(cx-14+j*.3,cy-7+j),(cx+16+j*.3,cy-17+j),(cx+11,cy-6+j),(cx-18,cy+4+j)],metal[7])
    # Armoured lower lip, its three nested arcs and the broken tooth leave an undercut against sky.
    lip=bellpoly()[-15:];line(d,P2(lip),metal[1],16);line(d,P2([(x,y-12) for x,y in lip]),metal[6],5)
    for x,y in lip[1:-1]:bolt(d,x-x0,y-y0-8,3)
    # Rivet clusters along curved seams; no dashed lines used as an edge.
    for xx,yy in [(1937,318),(1978,268),(2081,415),(2020,533),(1856,606),(1908,522),(1993,204),(2176,320),(1794,680)]:
        for dx,dy in [(0,0),(11,-4),(3,10)]:bolt(d,xx+dx-x0,yy+dy-y0,2)
    clockwork_skin(sheet,x0,y0,shape);replace_lug_plate(sheet,x0,y0,shape);im.alpha_composite(sheet,(x0,y0))
    d=ImageDraw.Draw(im)
    # The collapsed unloading bell rests in two cradles, with a visible throat below the torn rim.
    for xx,yy,top in ((1745,gy(1745),695),(2045,gy(2045),616),(2223,gy(2223),505)):
        girder(d,(xx-29,yy+5),(xx,top),17);girder(d,(xx+38,yy+6),(xx+4,top+2),11);bolt(d,xx,top,5)
    for i,(xx,yy,ht,rr) in enumerate([(1740,703,84,55),(1865,541,37,22),(2128,172,32,23),(2240,505,94,68),(1823,613,48,24)]):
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
                    if abs(v-y)<90 and not (y==172 and v==172):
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


# 湿地重新上色。大面积使用有限档的 OKLCh 色阶，切分跟随墙的坡面、盐锈和水线。
def ink(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def tones(a,b,n):
    a,b=to_lab(ink(a)),to_lab(ink(b))
    return [tuple(map(int,oklab_to_srgb(a*(1-i/(n-1))+b*i/(n-1)))) for i in range(n)]
def noise2(w,h,sx,sy,seed):
    r=np.random.default_rng(seed)
    g=r.integers(0,256,(int(h/sy)+3,int(w/sx)+3),dtype=np.uint8)
    return (np.asarray(Image.fromarray(g).resize((w,h),Image.Resampling.BICUBIC)).astype(float)/255-.5)*2
def oilfill(im,xx,yy,shape,field,colors):
    hh,ww=field.shape
    alpha=Image.new('L',(ww,hh));pt(ImageDraw.Draw(alpha),[(x-xx,y-yy) for x,y in shape],255)
    buf=np.zeros((hh,ww,4),np.uint8);buf[:,:,:3]=np.asarray(colors)[np.clip(np.rint(field),0,len(colors)-1).astype(int)]
    buf[:,:,3]=np.asarray(alpha);im.alpha_composite(Image.fromarray(buf),(xx,yy))
def bez(*p):return F.cubic(p[0],*p[1:])
def vine(d,start,segs,w,col,hi=None):
    pp=bez(start,*segs);line(d,pp,col,w)
    if hi and w>=3:line(d,[(a-w*.21,b-1) for a,b in pp],hi,max(1,round(w*.22)))
def tidefern(d,x,y,sz,side,colors,seed):
    # 密生的羽片从实在的叶轴上生出，外轮廓先读为一片叶。
    r=Random(seed);sp=bez((x,y),((x+side*sz*.04,y-sz*.34),(x+side*sz*.47,y-sz*.84),(x+side*sz*.92,y-sz)))
    line(d,sp,colors[2],max(1,round(sz/16)))
    for j in range(2,17,2):
        a,b=sp[j];t=j/20;wid=sz*(.17+.13*math.sin(t*math.pi))*(1-.56*t)
        for k in [-1,1]:
            e=wid*r.uniform(.81,1.08);u=a+side*(.25+k*.91)*e;v=b+(-.52+k*.35)*e
            pt(d,[(a,b+1),(a+side*(.21+k*.23)*e,b-e*.31),(u,v),(a+side*(.24+k*.53)*e,b+.03*e)],colors[2+(j//2+k)%3])
def appendage(d,x,y,span,hang,cols,seed):
    # 潮气从接缝下渗，边缘稍脆，中段绺连成片。
    r=Random(seed);pts=[(x,y)]
    for i in range(span+1):
        t=i/span;dp=max(1,hang*(.22+.39*math.sin(t*2*math.pi+1)**2+.39*math.sin(t*5*math.pi+.2)**6)*math.sin(math.pi*t)**.45)
        pts.append((x+i,y+dp))
    pt(d,pts+[(x+span,y-1)],cols[1]);line(d,[(a,b-1) for a,b in pts[1:]],cols[2])
    for i in (int(span*.25),int(span*.68)):
        a,b=pts[i+1];vine(d,(a,b-1),[((a+1,b+3),(a-2,b+5),(a-1,b+hang*.35))],2,cols[1])
def shell_field(w,h,seed,roundroof=False):
    yy,xx=np.mgrid[:h,:w];u=xx/w;v=yy/h;water=.5+.17*np.sin(xx/42)+.05*noise2(w,h,17,5,seed)
    sector=2.7+2.5*(1-v)+1.12*np.cos(u*4-.32)-.87*u+.43*noise2(w,h,40,55,seed+1)+.24*noise2(w,h,11,26,seed+2)
    if roundroof:sector+=1.15*np.cos((v-.27)*math.pi*1.72)
    return sector-1.*(v>water+.26)-.68*(v>water+.35)
# Réserves de couleur : ombre aubergine, reflets d'étain, lichen de cuivre, toile fanée.
tin=tones('272a40','baafa5',10);petrol=tones('192b3d','abc6b5',10);brick=tones('362f43','c59284',9)
moss=tones('203c44','859e83',7);canvas=tones('332c43','c18d93',9)
def canopy(d,x,y,w,h,seed):
    # 被雨压低的两片旧帆，铆在墙里；收起的一侧能看到折叠背面。
    u=[(x,y+4),(x+w*.14,y),(x+w*.6,y+1),(x+w*.85,y-3),(x+w,y+1)]
    low=bez((x-5,y+h-3),((x+w*.18,y+h+2),(x+w*.31,y+h+9),(x+w*.49,y+h+3)),((x+w*.64,y+h+1),(x+w*.73,y+h+8),(x+w*.86,y+h+3)),((x+w*.93,y+h),(x+w+2,y+h-5),(x+w+4,y+h-6)))
    pt(d,u+low[::-1],canvas[6]);pt(d,[u[0],u[1],low[15],low[20],low[24],low[0]],canvas[5])
    for a,b,n,c in [(.16,.26,.20,7),(.36,.44,.39,5),(.49,.60,.57,4),(.8,.88,.87,7)]:
        pt(d,[(x+w*a,y+2),(x+w*b,y+1),(x+w*n+3,y+h),(x+w*n-3,y+h)],canvas[c])
    line(d,low,canvas[2],3);line(d,low[5:25],canvas[6],1)
    for xx,yy,end in [(x-4,y+h-3,x+9),(x+w+3,y+h-5,x+w-5)]:
        line(d,[(xx,yy),(end,yy+12),(end,y+h+17)],petrol[2],2)
def opening_arched(d,x,b,w,h,mode):
    # 每樘凿出内深，拱顶用折弧而非黑描线；楼上的百叶有不同开合角度。
    y=b-h
    arch=bez((x,b),((x,y+h*.51),(x-1,y+7),(x+w*.25,y+2)),((x+w*.45,y-1),(x+w*.75,y-1),(x+w*.87,y+4)),((x+w+1,y+7),(x+w,y+14),(x+w,b)))
    pt(d,arch,petrol[1]);line(d,arch[:32],tin[6],2);line(d,arch[33:49],petrol[3],2)
    rim=[(x+2,b-1),(x+2,y+11),(x+5,y+5),(x+w*.32,y+3),(x+w*.26,y+8),(x+5,y+14),(x+5,b-1)];pt(d,rim,brick[4]);line(d,[(x+2,b),(x+w-1,b)],tin[6],2)
    if mode=='lantern':
        pt(d,[(x+6,b-3),(x+6,y+12),(x+9,y+7),(x+w-5,y+6),(x+w-4,b-3)],brick[6])
        pt(d,[(x+7,b-4),(x+8,y+12),(x+w*.6,y+10),(x+w*.47,b-4)],oxide[6]);line(d,[(x+w*.62,y+7),(x+w*.62,b-3)],brick[2],2)
    elif mode=='reed':
        for k in range(3):
            a=x+4+k*4;pt(d,[(a,y+10-k),(a+3,y+9-k),(a+2,b-3),(a,b-3)],petrol[4+k%2])
    else:
        pt(d,[(x+5,b-4),(x+5,y+13),(x+w*.5,y+8),(x+w-4,y+9),(x+w-4,y+11),(x+w*.65,y+12),(x+8,b-4)],petrol[3])
def town(im,x,w,h,kind):
    if kind=="scale":return hall_final(im,x,base(x,kind))
    d=ImageDraw.Draw(im);b=base(x,kind);R=Random(x)
    if kind=='scale':
        o=[(x-10,b+8),(x-10,b-47),(x-4,b-64),(x+12,b-73),(x+30,b-76),(x+35,b-94),(x+48,b-107),(x+73,b-117),(x+101,b-119),(x+123,b-123),(x+136,b-134),(x+157,b-143),(x+196,b-144),(x+221,b-135),(x+233,b-126),(x+256,b-121),(x+275,b-116),(x+294,b-103),(x+305,b-88),(x+309,b-62),(x+307,b+8)]
    elif kind=='bunk':
        o=[(x,b+4),(x-2,b-53),(x+4,b-63),(x+8,b-81),(x+16,b-94),(x+34,b-102),(x+53,b-98),(x+60,b-84),(x+65,b-62),(x+78,b-48),(x+81,b+4)]
    elif kind=='barrel':
        o=[(x-1,b+4),(x,b-26),(x+4,b-43),(x+14,b-55),(x+29,b-61),(x+74,b-62),(x+90,b-57),(x+105,b-44),(x+115,b-23),(x+115,b+7)]
    elif kind=='shelter':
        o=[(x-1,b+4),(x,b-15),(x+6,b-26),(x+15,b-33),(x+29,b-28),(x+37,b-13),(x+w,b+5)]
    else:
        o=[(x-3,b+2),(x-3,b-29),(x+2,b-42),(x+15,b-49),(x+45,b-52),(x+60,b-48),(x+w+3,b-33),(x+w,b+4)]
    left=min(z[0] for z in o)-2;top=min(z[1] for z in o)-2;ww=max(z[0] for z in o)-left+3;hh=b-top+12
    cols=petrol if kind in ('scale','guard') else tin if kind=='barrel' else brick
    oilfill(im,left,top,o,shell_field(ww,hh,x,kind!='scale'),cols)
    line(d,o[1:-1],cols[6],3);line(d,[(a,b1+4) for a,b1 in o[2:-2]],cols[3],3)
    if kind=='scale':
        # 老轮机舱的圆肩砌出内庭；退进的中央门楼、分开的办事窗口与遮雨帆有不同的厚度。
        for a,b1,c in [(8,31,3),(67,102,4),(144,164,3),(265,294,3)]:
            xx=x+a;yt=b-(66 if a<30 else 102 if a<230 else 77)
            pt(d,[(xx,yt),(x+b1,yt-2),(x+b1+2,yt+3),(xx+5,yt+6),(xx+2,b-7),(xx,b)],cols[c])
        for i,(a,z,hw,wh,mode) in enumerate([(17,24,17,29,'reed'),(47,23,18,29,'deep'),(91,23,13,28,'lantern'),(114,74,15,25,'deep'),(137,76,15,27,'lantern'),(163,77,14,25,'reed'),(188,75,14,23,'deep'),(231,31,21,34,'deep'),(264,28,18,28,'lantern')]):
            opening_arched(d,x+a,b-z,hw,wh,mode)
        # 陷下去的长门洞：廊里有二道门与斜帘，两边收进墙身。
        opening_arched(d,1236,b+2,48,63,'deep');pt(d,[(1243,b),(1243,b-40),(1248,b-49),(1256,b-52),(1264,b-53),(1262,b-6)],petrol[2])
        pt(d,[(1266,b-53),(1273,b-51),(1279,b-45),(1279,b-12),(1274,b-16),(1273,b-27),(1267,b-20)],canvas[3])
        canopy(d,x+8,b-74,80,12,1);canopy(d,x+225,b-70,57,11,2)
        for xx,yy in [(x+33,b-68),(x+66,b-66),(x+104,b-102),(x+240,b-68),(x+293,b-69)]: appendage(d,xx,yy,11+(xx%11),11,moss,x+xx)
        for j,(xx,yy,sz) in enumerate([(x+49,b-106,13),(x+67,b-113,8),(x+255,b-118,17),(x+263,b-115,12)]):tidefern(d,xx,yy,sz,(-1,1)[j%2],moss,xx)
        # 两间低房背上的真正排水沟，把菌盖天光带到坡脚。
        xx=x+290;curve(d,[(xx-8,b-95),((xx+4,b-95),(xx+3,b-85),(xx+2,b-77)),((xx+1,b-68),(xx+9,b-65),(xx+8,b-57)),((xx+9,b-40),(xx+8,b-26),(xx+8,b-18))],tin[2],6)
        curve(d,[(xx-7,b-96),((xx+6,b-97),(xx,b-86),(xx+1,b-77))],tin[7],2)
        cx=x+124;by=b-137;girder(d,(cx-3,by+20),(cx+8,by-41),10)
        A=(x-29,by-23);B=(x+248,by-63);girder(d,A,B,7);circle(d,cx+8,by-42,7,tin[3]);bolt(d,cx+8,by-42,3)
        for j,((xx,yy),h0,span) in enumerate([(A,53,25),(B,37,19)]):
            for sg in (-1,1):vine(d,(xx,yy+2),[((xx+sg*span*.15,yy+h0*.23),(xx+sg*span*.82,yy+h0*.77),(xx+sg*span,yy+h0))],2,petrol[2])
            arc=bez((xx-span-1,yy+h0),((xx-span*.7,yy+h0+11),(xx+span*.48,yy+h0+13),(xx+span+1,yy+h0-1)))
            pt(d,arc,brick[3]);line(d,arc[3:15],brick[5],2);line(d,[(xx-span-2,yy+h0),(xx-2,yy+h0+1),(xx+span+2,yy+h0-1)],tin[7],2)
        veranda(d,x,b);counter(d,x,y=b);fungi(im,x+259,b-116,231,.8,.08)
    elif kind=='barrel':
        for off in (18,87):
            pp=bez((x+off+8,b-h+2),((x+off-8,b-h+11),(x+off-11,b-19),(x+off-5,b+2)))
            line(d,pp,tin[2],6);line(d,[(a-2,b1) for a,b1 in pp],tin[6],2)
        opening_arched(d,x+26,b+1,28,40,'deep');opening_arched(d,x+67,b-14,21,23,'lantern')
        canopy(d,x+23,b-47,32,7,4);appendage(d,x+76,b-59,15,9,moss,191)
    elif kind=='bunk':
        opening_arched(d,x+22,b-68,23,25,'lantern');opening_arched(d,x+51,b,22,44,'reed');canopy(d,x+4,b-64,58,11,24)
        for t in (7,18):girder(d,(x+t,b+3),(x+t,b-51),4)
        for j in range(6):line(d,[(x+7,b-6-j*8),(x+19,b-7-j*8)],tin[5],2)
    else:
        opening_arched(d,x+6,b,19,min(34,h-4),'lantern' if kind=='guard' else 'deep')
        if kind=='guard':opening_arched(d,x+33,b-12,21,24,'reed')
    for xx in [x+3,x+w-8]:
        for j in range(2 if kind=='scale' else 1):tidefern(d,xx+j*3,gy(xx) if kind!='guard' else b,14+j*6,(-1 if xx%2 else 1),moss,xx+j)
    if kind not in ('shelter','guard'):
        for xx in (x+w*.15,x+w*.63):
            gy0=b-(8 if kind=='scale' else 2)
            for j in range(4):
                dx=R.randrange(4,20);line(d,[(xx+dx,gy0),(xx+dx+4,gy0-1),(xx+dx+7,gy0)],cols[4])


def peatsoil(im):
    # 潮泥剖面先连续成片，再刻蚀成凹凸夹层。阳光落在窄湿泥顶端。
    d=ImageDraw.Draw(im);h0=690;hh=H-h0;ww=W
    yy,xx=np.mgrid[h0:H,:W];surface=np.array([gy(x) for x in range(W)]);depth=yy-surface[None,:]
    s0=noise2(ww,hh,79,19,880);s1=noise2(ww,hh,21,7,881);s2=noise2(ww,hh,7,7,882)
    strata=depth+4*s0+1.7*s1+5*np.sin(xx/79+depth/32)
    v=2.45-1.7*np.clip(depth/58,0,1)+.85*s0+.52*s1
    v+=np.select([strata<2,strata<5,strata<8,strata<12,strata<15],[3.6,2.1,1.25,-.2,.8],0.)
    v+=.9*np.exp(-((strata-26)/3)**2)+.75*np.exp(-((strata-47)/4.2)**2)
    cls=tones('241e33','806a78',9); arr=np.zeros((hh,W,4),np.uint8);arr[:,:,:3]=np.asarray(cls)[np.clip(v.round(),0,8).astype(int)];arr[:,:,3]=np.uint8(depth>=0)*255
    moist=(depth>=0)&(depth<5+2*s0+2*s1); mc=np.asarray(tones('294a50','8a9689',7));arr[:,:,:3][moist]=mc[np.clip(np.round(1.5+1.4*s0[moist]+.8*s2[moist]+1.04*(depth[moist]<2)),0,5).astype(int)]
    im.alpha_composite(Image.fromarray(arr),(0,h0))
    rng=Random(7766)
    for xi in (30,112,300,385,551,655,778,978,1114,1169,1349,1411,1540,1648,1728,1845,1970,2160,2320,2475):
        yi=gy(xi);w=rng.randint(18,45)
        # 细绺由岸口伸入湿泥的暗层，弯曲时相互搭接，不平均撒。
        for j in range(4):
            dx=rng.randint(-24,20);dy=rng.randint(9,33);x=xi+rng.randint(-16,19);y=gy(x)+1
            cs=[((x+dx*.2,y+5),(x+dx*.14,y+dy*.32),(x+dx*.55,y+dy*.49)),((x+dx*.65,y+dy*.7),(x+dx*1.1,y+dy*.72),(x+dx*.87+2,y+dy))]
            vine(d,(x,y),cs,rng.randint(1,3),cls[1],cls[3])
        for j in range(rng.randrange(3,6)):
            x=xi+rng.randrange(-w,w);y=gy(x)+rng.randrange(3,13)
            z=rng.randrange(3,13);pt(d,[(x-z,y),(x-z*.7,y-2),(x+z*.5,y-3),(x+z,y-1),(x+z*.8,y+1),(x-z*.3,y+2)],cls[rng.choice((4,5))])
        reeds(d,xi,yi+2,w,12+rng.randint(0,10),11,xi+45,gr);tidefern(d,xi-4,yi+3,rng.randint(9,19),rng.choice((-1,1)),moss,xi)
    for x in (9,36,83,296,338,440,576,643,767,866,1131,1423,1771,2159,2423):
        fungi(im,x,gy(x)+1,x+29,.62 if x%2 else .74,.016)
def shorepiles(im,k,v,a,seed):
    d=ImageDraw.Draw(im);w,h=im.size;r=Random(seed);fogs={'ridge':.92,'far':.83,'midfar':.65};fog=fogs[k]
    def f(x):return v+a*(.6*math.sin(x/102+.9)+.42*math.cos(x/46+seed)+.19*math.sin(x/21))
    c=[F.mix(z,P.air,fog*.90) for z in [ink('3e4d63'),ink('666279'),ink('677c83'),ink('a19c9f'),ink('9aa391')]]
    # Island silhouettes separated by lenticular backwaters. Distant banks borrow the sky.
    top=[(x,round(f(x))) for x in range(-2,w+4,2)]
    dune(d,[(x,y+2) for x,y in top],h,c[3]); 
    for j in range(-2,w+90,101 if k=='far' else 88 if k=='midfar' else 65):
        cx=j+r.randint(-33,18);ww=r.randint(48,108);hei=r.randint(3,7) if k=='ridge' else r.randint(5,14)
        if r.random()<.16:continue
        linepts=[(cx+u,f(cx+u)-hei*max(0,1-(u/ww)**2)**1.35-1.5*math.sin(u/15+j)) for u in range(-ww,ww+1,3)]
        for _ in range(r.randint(2,6)):
            off=r.randint(-ww//2,ww//2);x=cx+off;y=f(x)-hei*(1-(off/ww)**2)+4
            ht=r.randint(5,13) if k=='ridge' else r.randint(10,30) if k=='far' else r.randint(19,45)
            stamp(im,P,x,int(y),ht,max(3,int(ht*.52)),max(3,int(ht*.24)),r.randint(-3,3),r.randint(-2,3),r.choice((1,0,2)),min(.94,fog+r.uniform(-.04,.03)),x%12031)
        pt(d,linepts+[(cx+ww,f(cx+ww)+3),(cx+ww*.28,f(cx)+11),(cx-ww*.78,f(cx)+8)],c[(j%3)])
        p=[(x,y+3+int(2*(1+math.sin(x/19)))) for x,y in linepts]
        line(d,p[4:len(p)//2],c[3],2)
    return f
def watermeadow(m):
    # Une ligne d'eau horizontale, des bancs qui se découpent devant leurs reflets.
    w,h=m.size;start=572;yy,xx=np.mgrid[start:h,:w];dep=yy-start
    n1=noise2(w,h-start,55,4,7311);n2=noise2(w,h-start,14,2,7310)
    # Pearl at the horizon, jade below. Tiny wavelets gather only under the opening in the canopy.
    colors=tones('507f80','dbc3ac',13);glint=np.exp(-((xx-253)/93)**2)*np.exp(-((dep-14)/33)**2)
    v=7.65-4*np.clip(dep/73,0,1)+1.4*n1+.62*n2+3*glint+1.1*np.cos(xx/129+dep/55)
    aa=np.zeros((h-start,w,4),np.uint8);aa[:,:,:3]=np.array(colors)[np.clip(v.round(),0,12).astype(int)];aa[:,:,3]=255;m.alpha_composite(Image.fromarray(aa),(0,start))
    d=ImageDraw.Draw(m);r=Random(304)
    for cx,wy,rad in ((29,584,43),(124,587,62),(265,581,79),(416,577,61),(520,589,46),(669,583,37),(780,591,69),(918,584,90),(1170,576,120),(1480,587,130),(1660,581,110)):
        bh=r.randint(7,18);p=bez((cx-rad,wy),((cx-rad*.76,wy-2),(cx-rad*.55,wy-bh*.52),(cx-rad*.29,wy-bh)),((cx+rad*.16,wy-bh-2),(cx+rad*.37,wy-bh*.92),(cx+rad*.56,wy-bh*.62)),((cx+rad*.7,wy-bh*.44),(cx+rad*.94,wy-1),(cx+rad,wy)))
        pt(d,p+[(cx+rad*.3,wy+2),(cx-rad*.49,wy+2)],F.mix(gr[4],P.air,.40));line(d,p[1:23],F.mix(gr[7],P.air,.48),2)
        for z in range(4):reeds(d,cx+r.randint(-rad//2,rad//2),wy-3,14,8+r.randrange(9),7,191+cx+z,P.ramps(.37)[1])
        ht=r.choice((50,78,91,103));rr=r.randint(23,51);rise=int(rr*r.uniform(.42,.68));yy0=wy-3
        form,anch=F.mushroom(P,(0,ht,rr,rise,(-7,4,9)[cx%3],cx%9-4,cx%3),.33,302+cx)
        pix=np.asarray(form);hh0=form.height;length=min(36,ht//2)
        # 出现冠色的倒影真实来自同一株菌；下方被有长有短的水平水光咬掉。
        for z in range(1,length):
            if z in (4,9,15,16,24,31):continue
            row=min(hh0-1,max(0,hh0-1-round(ht*z/length)));yp=wy+z;shift=int(math.sin(z*.71+cx)*2.4)
            xs=np.where(pix[row,:,3]>0)[0]; 
            for ix in xs[::2]:
                x=cx-anch+ix+shift
                if 0<=x<w-1:
                    col=F.mix(tuple(pix[row,ix,:3]),colors[7],.54+.25*z/length);line(d,[(x,yp),(x+1,yp)],col)
        m.alpha_composite(form,(round(cx-anch),round(yy0-form.height+1)))
        if cx in (124,416,669):fungi(m,cx+rad*.30,wy-3,320+cx,.75,.36)
        line(d,[(cx-rad*.76,wy+1),(cx-rad*.48,wy+2),(cx-rad*.2,wy+2)],colors[8],1)
    return lambda x:582
def remains(im):
    # Épave sur la rive opposée. Les membrures nues laissent respirer le ciel entre les bordés.
    d=ImageDraw.Draw(im);c=tones('918d9c','ccafb0',8);rr=Random(483)
    upper=bez((826,569),((876,536),(913,517),(949,493)),((1014,441),(1110,401),(1198,397)),((1276,390),(1341,427),(1393,472)),((1426,502),(1450,535),(1475,555)))
    keel=bez((1475,555),((1436,585),(1326,593),(1220,590)),((1110,601),(890,602),(826,569)))
    shape=upper+keel
    X,Y=812,383;hh,ww=239,692;yy,xx=np.mgrid[:hh,:ww]
    val=3.7+1.8*np.cos((yy+20)/83)-1.0*np.sin(xx/120)+.55*noise2(ww,hh,22,42,26)
    oilfill(im,X,Y,shape,val,c)
    line(d,upper,c[5],5)
    # The top was stripped off. Only the outer profile at the stern rises to full height.
    for i,(x,y,hw,hh) in enumerate(((944,495,48,69),(1000,458,64,91),(1089,423,53,102),(1164,401,51,123),(1224,402,51,95),(1315,423,41,68))):
        seg=bez((x,y+6),((x+hw*.10,y-hh*.25),(x+hw*.35,y-hh*.74),(x+hw*.82,y-hh)),((x+hw*.95,y-hh-4),(x+hw,y-hh-1),(x+hw+3,y-hh+3)))
        line(d,seg,c[1],7+i%3);line(d,[(u-2,v-2) for u,v in seg],c[5],3)
        if i in (1,3,4):vine(d,(x+hw*.7,y-hh+6),[((x+hw*.72,y-hh+25),(x+hw*.7,y-hh+39),(x+hw*.66,y-hh+49))],3,c[3])
    for yoff,s0,s1 in [(20,8,73),(45,15,74),(70,25,70)]:
        p=[(a,b+yoff) for a,b in upper[s0:s1] if b+yoff<581];line(d,p,c[2],3);line(d,[(a,b-1) for a,b in p[:len(p)//2]],c[4],1)
    for x,y,ht in [(1009,479,32),(1022,480,17),(1123,419,28),(1261,403,32),(1366,453,28)]:
        stamp(im,P,x,y,ht,round(ht*.59),round(ht*.21),2,-2,2,.63,x)
    # Near-shore foliage overlaps the stranded ship and draws an unbroken waterline around the keel.
    for j in range(17):
        x=860+j*34+rr.randrange(18);y=583+rr.randrange(9);reeds(d,x,y,35,rr.randint(8,22),10,j+200,P.ramps(.51)[1])
def shipping_horizon(im):
    d=ImageDraw.Draw(im);c=tones('958695','d2b5ac',7)
    for x,y,ht,rr in [(677,195,44,27),(723,196,27,16),(805,193,57,34),(831,194,24,12),(556,193,23,10)]:
        # Distant islands high cameras see far beyond the quay.
        pt(d,[(x-rr*1.65,y),(x-rr*.7,y-6),(x+rr*.7,y-5),(x+rr*1.65,y)],c[4])
        stamp(im,P,x,y-4,ht,rr,max(3,int(rr*.47)),2,-2,1,.86,x)
    for x,y,w in [(583,219,51),(694,234,71),(736,221,37)]:
        q=[(x-w//2,y),(x+w*.36,y+1),(x+w*.56,y-3),(x+w*.39,y+5),(x+w*.24,y+7),(x-w*.33,y+7)]
        pt(d,q,c[2]);line(d,q[:3],c[5],2);pt(d,[(x-8,y),(x-8,y-5),(x-3,y-8),(x+8,y-8),(x+13,y)],c[3])
def wash_bell(sheet,x0,y0,shape):
    # Broad stains pool below rolled seams; rose light grows out of bluish oxidation.
    aa=np.array(sheet);hh,ww=aa.shape[:2];yy,xx=np.mgrid[:hh,:ww];Y=yy+y0;X=xx+x0
    v=np.clip((Y-105)/670,0,1);a=(X-(2015-177*v**1.9))/(1+1.17*v**2);b=(Y+.47*(X-1920)+15*np.cos(X/78))
    rib=(a+273+.15*(Y-109))%77;ring=b%84
    rain=noise2(ww,hh,18,79,996);bloom=noise2(ww,hh,28,20,991);grain=noise2(ww,hh,6,9,498)
    sh=4.5+1.28*np.cos((a+66)/79)-.78*np.sin(b/127)+.45*rain+.24*grain
    sh+=np.where(rib<4,1.05,np.where(rib<10,-.98,0))+np.where(ring<3,1,np.where(ring<6,-.73,0))
    copper=tones('302d42','c79e91',11);pat=tones('222c3e','a3aea0',11)
    val=np.clip(np.rint(sh),1,9).astype(int)
    coat=np.asarray(pat)[val];threshold=.45+.17*np.cos(Y/31)+.10*grain
    rust=(bloom*.40+rain*.64+.35*np.exp(-((rib-5)/9)**2)+.32*np.exp(-((ring-10)/12)**2))>threshold
    coat[rust]=np.asarray(copper)[val[rust]];aa[:,:,:3]=coat;aa[:,:,3]=np.array(shape);return Image.fromarray(aa)



def pearl_weather():
    # A long cirrus bank fans away from the sun; all transitions stay at native pixel resolution.
    h,w=270,480;y,x=np.mgrid[:h,:w];sky=tones('756e9a','efd1b4',46)
    warmth=np.exp(-((x-164)/130)**2)*np.exp(-((y-65)/67)**2)
    v=np.clip(np.round(2+39*(1-np.exp(-y/78)) +3.7*warmth+1.0*np.sin(x/147+y/81)),0,45).astype(int)
    a=np.array(sky)[v];glow=tones('cbb2be','ffedc3',20)
    rad=np.hypot(x-178,y-67)
    for j,(limit,weight) in enumerate(((83,.08),(62,.11),(45,.17),(33,.25))):
        mask=rad<limit
        for idx in np.unique(v[mask]):
            s=mask&(v==idx);a[s]=F.mix(tuple(sky[idx]),glow[-2],weight)
    a[rad<=23.5]=ink('ffedc5')
    im=Image.fromarray(np.asarray(a,np.uint8)).convert('RGBA');d=ImageDraw.Draw(im)
    for X,Y,W0,H0,seed in [(-47,34,172,16,88),(36,19,56,4,78),(229,56,131,8,72),(312,40,210,21,41),(-27,113,167,8,551),(354,99,179,10,222)]:
        r=Random(seed);modes=[(r.uniform(.1,.86),r.uniform(.06,.21),r.uniform(.27,1.1)) for _ in range(6)]
        profile=lambda t:max([0]+[q*max(0.,1-((t-p)/s)**2)**.73 for p,s,q in modes])
        pts=[];foot=[]
        for u in range(W0+1):
            t=u/W0;env=math.sin(math.pi*t)**.55
            pts.append((X+u,Y-H0*env*(.22+profile(t))+.4*math.sin(t*44)))
            foot.append((X+u,Y+env*(2.7+2*math.sin(t*8))+.54*math.sin(t*28)))
        base=tuple(im.getpixel((min(479,max(0,X+W0//2)),Y))[:3])
        pt(d,pts+foot[::-1],F.mix(base,ink('b59aad'),.52));crest=[(a1,b1+1.1+(.6+2*(1+math.sin(j/19)))*max(0.,math.sin(math.pi*j/W0))**.8) for j,(a1,b1) in enumerate(pts)]
        pt(d,pts+crest[::-1],F.mix(base,ink('f6d6c6'),.47));p1=int(.13*W0);p2=int(.78*W0)
        line(d,[(xx,yy+1) for xx,yy in foot[p1:p2]],F.mix(base,ink('f6d9c4'),.26))
    return im
def oldshore(im,k,v,a,seed):
    # A receding low shelf with small cut banks, not a pile of angular silhouettes.
    w,h=im.size;r=Random(seed);d=ImageDraw.Draw(im); fog={'ridge':.90,'far':.78,'midfar':.60}[k]
    def f(x):return v +a*(.53*math.sin(x/103+seed)+.29*math.cos(x/56)+.13*math.sin(x/17)) 
    clr=[F.mix(z,P.air,fog) for z in (ink('43546e'),ink('668480'),ink('abc6a9'),ink('94a7a3'),ink('d1b5ad'))]
    top=[(x,f(x)) for x in range(-2,w+4,2)]
    dune(d,top,h,clr[3])
    for n in range(2):
        p=[(x,yy+3+n*5+2*math.sin(x/31+n)) for x,yy in top]
        dune(d,p,h,clr[4-n])
    for j in range(-35,w+150,120 if k=='ridge' else 135):
        cx=j+r.randint(-37,31);radius=r.randint(26,78);wy=f(cx)+3;ht=r.randint(2,7)
        if r.random()<.13:continue
        if k=='ridge':num=r.randrange(2,5)
        elif k=='far':num=r.randrange(3,7)
        else:num=r.randrange(2,7)
        for t in range(num):
            X=round(cx+r.randrange(-radius//2,radius//2+1));sz=r.randrange(7,18) if k=='ridge' else r.randrange(13,32) if k=='far' else r.randrange(8,46);cap=max(3,int(sz*r.uniform(.34,.71)))
            stamp(im,P,X,int(wy)-2,sz,cap,max(2,int(cap*r.uniform(.3,.75))),r.randint(-3,3),r.randrange(-3,3),r.choice((1,1,0,2)),min(.93,fog+r.uniform(.0,.13)),X+390)
        seg=bez((cx-radius,wy),((cx-radius*.5,wy-1),(cx-radius*.49,wy-ht*.8),(cx-radius*.17,wy-ht)),((cx+radius*.46,wy-ht-2),(cx+radius*.57,wy-.5),(cx+radius,wy)))
        pt(d,seg+[(cx+radius*.64,wy+1),(cx+radius*.24,wy+2),(cx-radius*.6,wy+1)],clr[1]);line(d,seg[3:19],clr[2],1)
    return f
def ledgecap(d,x,y,w,h,sg,lum,seed):
    # Rosettes of shelf fungus, thin cream lip around a folded salmon underside.
    r=Random(seed);cp=tones('552e55','f3b8a2',10);cc=lambda j:cp[min(9,max(0,j+lum))]
    yo=r.uniform(-.08,.08)*w
    cv=lambda u,v:(x+sg*w*u,y+h*v)
    p=bez(cv(0,.3),(cv(.08,-.24),cv(.32,-.79),cv(.62,-.70)),(cv(.79,-.66),cv(.9,-.45),cv(.99,-.30)),(cv(1.04,-.16),cv(.99,-.10),cv(.96,-.05)))
    q=bez(cv(.96,-.05),(cv(.75,.07),cv(.7,.03),cv(.55,.27)),(cv(.32,.62),cv(.12,.8),cv(-.10,.72)))
    pt(d,p+q,cc(3));lo=bez(cv(-.06,.38),(cv(.31,.05),cv(.61,-.06),cv(.95,-.04)))
    pt(d,p+list(reversed(lo)),cc(6));line(d,lo[4:],cc(8),1)
    for u in (.27,.48,.73):
        vein=bez(cv(.04,.54),(cv(u*.55,.33),cv(u*.88,.25),cv(u,.03)))
        line(d,vein,cc(4),1)
    hi=bez(cv(.03,.05),(cv(.25,-.36),cv(.52,-.65),cv(.79,-.48)))
    line(d,hi[3:18],cc(7),max(1,round(h/7)))
def roses(d,x,y,w,h,sg,seed):
    rr=Random(seed)
    for xn,yn,s in [(.10,.88,.39),(.06,.69,.55),(.28,.43,.46),(.02,.48,.70),(-.10,.30,.56),(.13,.18,.75),(-.1,.06,.50),(0,0,.54)]:
        ledgecap(d,x+int(w*xn)*sg,y+int(h*yn),w*s,h*s*.43,sg,rr.choice((-1,0,0)),rr.randrange(9999))
def backstreet(im):
    # A low second row faces the lagoon. Its boat sheds show between, above and through the ticket hall.
    d=ImageDraw.Draw(im);cc=tones('515e6e','bda6a3',9);veget=[F.mix(i,P.air,.35) for i in moss]
    for X,Y,W0,H0,kind in [(633,569,103,41,0),(709,558,88,48,1),(762,557,103,80,0),(856,556,78,91,2),(944,562,103,83,1),(1033,569,74,38,0)]:
        top=bez((X,Y-3),((X+1,Y-H0*.61),(X+W0*.20,Y-H0*.91),(X+W0*.37,Y-H0)),((X+W0*.62,Y-H0*1.03),(X+W0*.83,Y-H0*.88),(X+W0,Y-H0*.38)))
        pt(d,top+[(X+W0,Y+4),(X,Y+4)],cc[4]);line(d,top,cc[6],3)
        archs=[(.18,.43),(.43,.37),(.69,.45)] if kind!=2 else [(.13,.27),(.41,.4),(.7,.31)]
        for u,vv in archs:
            xx=X+W0*u;yy=Y-vv*H0;cw=int(W0*.12);ch=round(H0*.3)
            c1=bez((xx,Y-6),((xx,yy-ch*.14),(xx+3,yy-4),(xx+cw*.46,yy-4)),((xx+cw,yy-4),(xx+cw,yy),(xx+cw,Y-6)))
            pt(d,c1,cc[2]);line(d,c1[:22],cc[5],2)
            if u>.5:pt(d,[(xx+3,yy),(xx+cw-3,yy-1),(xx+cw-4,yy+4),(xx+3,yy+6)],cc[6])
        if kind==2:stamp(im,P,X+W0*.38,int(Y-H0+3),37,26,9,-3,3,2,.42,436)
        vine(d,(X+2,Y-4),[((X+8,Y-3),(X+22,Y-10),(X+35,Y-9))],3,veget[3])
    # The foot of the far houses is screened by a low reed bed; no giant row of windows.
    r=Random(410)
    for x in range(616,1102,22):
        y=563+8*math.cos(x/60);reeds(d,x,y,21,9+r.randrange(11),8,x,veget)
def open_hull(im):
    # Only the outer hull plating is cut; far scenery remains separate in the composition.
    d=ImageDraw.Draw(im);c=tones('948895','cdb2aa',9)
    for x,y,w,h in [(917,536,62,30),(1008,491,89,44),(1155,456,96,57),(1304,470,65,43)]:
        a=bez((x,y+h),( (x+2,y+h*.47),(x+3,y+3),(x+w*.15,y+2)),((x+w*.42,y-1),(x+w*.74,y+2),(x+w*.87,y+6)),((x+w,y+13),(x+w-3,y+h*.5),(x+w-5,y+h-1)))
        pt(d,a,(0,0,0,0));line(d,a[:30],c[6],3);line(d,a[35:],c[2],3)
        line(d,[(x+5,y+h),(x+w*.36,y+h+2),(x+w-5,y+h)],c[3],3)
    for X,Y,W0 in [(937,497,17),(1097,469,18),(1282,449,25),(1357,480,27)]:
        r=Random(X)
        for i in range(3):
            xx=X+r.randrange(W0);y=Y+r.randrange(7);vine(d,(xx,y),[((xx+1,y+5),(xx-3,y+9),(xx-1,y+12+r.randrange(13)))],2,c[3])
def aftwater(im):
    d=ImageDraw.Draw(im); cc=tones('a895a0','dec0ad',9)
    p=[(x,194+1.9*math.sin(x/49)+.9*math.sin(x/19)) for x in range(540,im.width+2,3)]
    for off,col in [(1,cc[6]),(9,cc[7]),(27,cc[6]),(44,cc[5])]:
        dune(d,[(x,yy+off) for x,yy in p],im.height,col)
    for x,y,w in [(583,219,51),(694,234,71),(736,221,37)]:
        r=Random(x)
        for j in (1,3,6):
            a=x-w*.38+j;b=x+w*.29-j;line(d,[(a,y+7+j),(x,y+8+j),(b+r.randrange(6),y+7+j)],cc[4 if j<4 else 5],1)
def veranda(d,x,y):
    # Balanced beam ports, one open wicket, bridged glass on the far side of the action plane.
    for xx,yy,w,h in [(x+19,y-56,9,18),(x+52,y-56,10,17),(x+116,y-98,8,16),(x+234,y-62,12,23)]:
        pp=[(xx,yy+5),(xx+3,yy+1),(xx+w-2,yy),(xx+w,yy+2),(xx+w,yy+h),(xx,yy+h)]
        pt(d,pp,(0,0,0,0));line(d,[(xx+2,yy+h),(xx+w,yy+h)],tin[4],2)
    # Cast-metal rain gutter. A line of copper is visible only on the side hit by the light.
    for x0,length in [(8,77),(214,66)]:
        a=x+x0;b=y-79
        pts=bez((a,b),((a+length*.25,b-6),(a+length*.61,b-4),(a+length,b-8)))
        line(d,pts,tin[2],4);line(d,pts[4:17],brick[6],1)
    # The central assembly is bolted onto two raised supports, with the clay and wet paint worn underneath.
    for xx,yy,h,di in [(x+104,y-87,65,-1),(x+214,y-90,57,1)]:
        pp=bez((xx,yy),((xx+di*2,yy+14),(xx+di*3,yy+42),(xx+di*4,yy+h)))
        line(d,pp,petrol[3],5);line(d,[(a-1,b) for a,b in pp[:15]],tin[5],2)
    # Rain collects in the seam around the central cast dial, leaving violet oxidation down its cheeks.
    for xx,yy,h in [(x+165,y-108,12),(x+203,y-106,12),(x+284,y-65,24),(x+66,y-47,12)]:
        vine(d,(xx,yy),[((xx+2,yy+h*.3),(xx-1,yy+h*.65),(xx,yy+h))],3,brick[4],petrol[5])
    A=bez((x+16,y-80),((x+36,y-93),(x+70,y-90),(x+95,y-82)))
    line(d,A,petrol[2],3)
    for u in (5,9,14):
        xx,yy=A[u];z=3 if u!=9 else 6
        pt(d,[(xx-2,yy),(xx+3,yy),(xx+3,yy+z),(xx,yy+z+2),(xx-2,yy+z)],brick[5 if u==9 else 4])
    # The building has a living seam, with overlapping shelves feeding on old wood under the gutter.
    roses(d,x+287,y-100,25,37,1,81);roses(d,x+36,y-106,14,18,-1,54)
def orchard(im):
    d=ImageDraw.Draw(im)
    for x,h,rr in [(4,32,14),(89,22,12),(275,21,10),(332,15,9),(575,19,13),(897,17,8),(1450,17,12),(1538,39,19),(1694,24,13),(2035,15,9),(2300,29,18)]:
        y=gy(x)
        for a,j in [(-1,0),(1,1)]:tidefern(d,x+j*4,y+2,h*(.89 if j else .72),a,moss,x+j)
        if x in (4,1538,2300):stamp(im,P,x,y+2,h,rr,max(4,rr//2),2,1,2,.11,x+122)
    # Fleshy fungal brackets fasten the mushroom root and the damp cradles of the lower bell.
    for x,y,w,h,sg in [(1738,700,18,26,-1),(1864,539,12,18,1),(2046,618,19,27,1),(2219,505,18,23,-1),(2133,175,10,12,-1)]:
        roses(d,x,y,w,h,sg,x)
def fringe(im):
    # Low wet woodland at the bottom of the frame. Isolated islets have a tapered silhouette on all sides.
    d=ImageDraw.Draw(im);r=Random(951);cols=tones('162333','507475',8)
    for sx,radius,tall,seed in [(29,67,40,12),(120,32,23,91),(529,51,31,145),(758,39,30,73),(1415,45,21,22),(2352,49,38,58),(3063,75,30,60),(3342,57,35,19)]:
        y=round((gy(round(sx/1.4))-205)*1.4+276)+r.randint(0,6)
        # Fade extent below the camera through a naturally rounded bank, not a vertical-ended block.
        p=bez((sx-radius,y+27),((sx-radius*.88,y+18),(sx-radius*.58,y+4),(sx-radius*.23,y+1)),((sx+radius*.14,y-9),(sx+radius*.38,y-4),(sx+radius*.58,y+4)),((sx+radius*.8,y+13),(sx+radius*.94,y+23),(sx+radius,y+28)))
        pt(d,p+[(sx+radius*.67,y+46),(sx-radius*.6,y+53)],cols[0])
        for n in range(6):
            dx=r.randint(-int(radius*.49),int(radius*.49));yy=y+4+max(0,abs(dx)/radius*9);orient=-1 if n%3 else 1
            tidefern(d,sx+dx,yy,tall*r.uniform(.45,1),orient,cols[:6],seed+n)
        reeds(d,sx,y+5,radius*.8,tall*.48,12,seed,[cols[0],cols[1],cols[1],cols[2],cols[3],cols[3],cols[4],cols[4],cols[5]])


def marsh_leaf(d,x,y,h,reach,c,seed=0):
    # 箭形湿生叶：先露一面背叶，再露卷起的另一面；叶背是暗青，只有折处接天空粉。
    r=Random(seed);sg=1 if reach>=0 else -1
    pet=bez((x,y),((x-sg*h*.08,y-h*.28),(x+reach*.35,y-h*.45),(x+reach*.48,y-h*.61)))
    line(d,pet,c[1],max(1,round(h*.06)))
    a,b=pet[-1];u,v=x+reach,y-h
    def xy(t,dx,dv):return (a+(u-a)*t+sg*dx*h,b+(v-b)*t+dv*h)
    left=bez(xy(-.29,-.17,.06),(xy(-.15,-.23,-.03),xy(.29,-.18,-.06),xy(.59,-.1,-.02)),(xy(.85,-.03,-.01),xy(.95,.01,0),(u,v)))
    right=bez((u,v),(xy(.91,.035,.025),xy(.71,.15,.06),xy(.47,.16,.10)),(xy(.21,.17,.13),xy(-.08,.09,.16),xy(-.17,.06,.18)))
    pt(d,left+right+[pet[-1]],c[2]);mid=bez((a,b),((a+(u-a)*.27,b+(v-b)*.44),(a+(u-a)*.85,b+(v-b)*.73),(u,v)))
    pt(d,left+mid[::-1],c[3+r.randrange(2)]);line(d,mid[2:16],c[4],1)
def fiddle(d,x,y,h,sg,c):
    k=h*.21;t=bez((x,y),((x+sg*h*.05,y-h*.48),(x+sg*.43*h,y-h*.89),(x+sg*.2*h,y-h*.99)),((x+sg*h*.035,y-h*1.11),(x-sg*h*.04,y-h*.88),(x+sg*h*.10,y-h*.89)),((x+sg*h*.17,y-h*.91),(x+sg*h*.16,y-h*.96),(x+sg*h*.09,y-h*.96)))
    line(d,t,c[2],max(2,round(h*.11)));line(d,[(a-1,b-1) for a,b in t[5:37]],c[4],max(1,round(h*.035)))
def reedbeds(d,x,y,w,h,seed,pal):
    r=Random(seed)
    for j in range(9):
        dx=r.uniform(-w*.43,w*.43);v=r.uniform(.36,1)*h*(1-.38*abs(dx/w));sg=(-1 if dx<-4 else 1) if abs(dx)>w*.12 else r.choice((-1,1))
        marsh_leaf(d,x+dx,y+1+r.randint(0,3),v,sg*(.34+abs(dx)/w)*v,pal,seed+j)
    fiddle(d,x+w*.17,y+2,h*.83,1,pal);tidefern(d,x-w*.22,y+2,h*.83,-1,pal,seed)
def stitches(im):
    d=ImageDraw.Draw(im);r=Random(776)
    # A short retaining wall. Only a few stones show where the plank skirt has fallen away.
    clay=tones('342c3d','977f86',8); tim=tones('2c303c','9b938d',8)
    for x0,x1 in [(926,1035),(1061,1099),(1138,1213),(1282,1389),(1556,1590)]:
        top=[(x,gy(x)+1) for x in range(x0,x1+1)]
        pp=top+[(x,gy(x)+10+2*math.sin(x/15)) for x in range(x1,x0-1,-1)]
        pt(d,pp,tim[2]);line(d,top,tim[5],2)
        xx=x0+2;low=gy(x0)+8
        while xx<x1-7:
            ww=min(x1-xx,r.randrange(9,23));y=gy(xx)+3;yb=gy(xx+ww)+3;ht=r.choice((4,6,7))
            pt(d,[(xx+1,y),(xx+ww-3,yb),(xx+ww,yb+2),(xx+ww-2,yb+ht),(xx+2,y+ht+1),(xx,y+3)],tim[r.choice((3,3,4))])
            if r.random()<.55:line(d,[(xx+3,y),(xx+ww*.46,y-.4),(xx+ww-4,yb+.6)],clay[5],1)
            xx+=ww
    # Moss comes out of joints, reeds grow where the street meets the wet hollow. Leave threshold clear.
    bush=tones('19383e','97a987',8)
    for x,w,h in [(17,32,25),(87,37,26),(273,24,18),(318,40,22),(406,21,15),(546,26,22),(682,25,19),(917,24,13),(1037,29,21),(1119,28,17),(1408,33,21),(1451,32,28),(1688,38,22),(2033,27,21),(2321,29,18),(2411,52,30)]:
        reedbeds(d,x,gy(x),w,h,x,bush)
    for x in (86,273,331,449,642,876,1431,1634,1778,2399):
        y=gy(x)+5; dx=r.randrange(10,36); sg=r.choice((-1,1))
        v=bez((x,y-7),((x+sg*2,y+4),(x+sg*dx*.57,y+6),(x+sg*dx*.63,y+13)),((x+sg*dx*.72,y+17),(x+sg*dx*.84,y+18),(x+sg*dx+4,y+20)))
        line(d,v,tim[2],3);line(d,[(a-1,b) for a,b in v[2:25]],bush[2],1)
def recovered(im,x,w,h,k):
    d=ImageDraw.Draw(im);y=base(x,k)
    # Turn the barrel into a reclaimed pressure tank with one band buckled outwards and a hand-sewn wind flap.
    if k=='barrel':
        outline=bez((x-1,y-17),((x-2,y-42),(x+13,y-59),(x+29,y-61)),((x+44,y-64),(x+65,y-63),(x+77,y-61)))
        line(d,outline,tin[3],6);line(d,[(xx,yy-2) for xx,yy in outline[7:32]],brick[6],2)
        for xx,yy,ww in [(x+7,y-36,13),(x+39,y-58,23),(x+77,y-43,18)]:
            c=bez((xx,yy),((xx+ww*.2,yy-2),(xx+ww*.75,yy-3),(xx+ww,yy-1)))
            line(d,c,tin[3],3);line(d,[(a1,b1-1) for a1,b1 in c[:14]],tin[6],1)
        for sg in [-1,1]:
            X=x+31 if sg==-1 else x+55;Y=y-38
            cloth=bez((X,Y),((X+sg*3,Y+8),(X-sg*4,Y+18),(X+sg*1,Y+26)),((X+sg*2,Y+30),(X+sg*3,Y+33),(X+sg*5,Y+34)))
            pt(d,cloth+[(X+sg*7,Y+27),(X+sg*5,Y+18),(X+sg*8,Y+7),(X+sg*8,Y)],canvas[3]);line(d,cloth[:16],canvas[6],1)
        ledgecap(d,x+97,y-41,12,6,1,0,21);ledgecap(d,x+100,y-38,8,4,1,-1,31)
        for u in (60,89):
            v=bez((x+u,y-52),((x+u-4,y-37),(x+u-3,y-24),(x+u-1,y-15)));line(d,v,tin[3],2)
    elif k=='bunk':
        c=bez((x+13,y-94),((x+28,y-103),(x+43,y-101),(x+55,y-94)))
        line(d,c,brick[6],3)
        for i in (0,1,2):
            dx=i*12;pt(d,[(x+4+dx,y-69-i),(x+14+dx,y-66-i),(x+13+dx,y-61-i),(x+7+dx,y-58-i),(x+3+dx,y-61-i)],canvas[3+i%2])
        for xx,yy in [(x+7,y-35),(x+46,y-93)]:ledgecap(d,xx,yy,8,4,1,-1,4)
    elif k=='guard':
        for X,Y in [(x+57,y-37),(x+47,y-45)]:ledgecap(d,X,Y,10,5,1,-1,53)
def clockwork_skin(sheet,x0,y0,shape):
    # Flanges with weight and broken lips instead of little unrelated scratches. Draw in world coords.
    d=ImageDraw.Draw(sheet);off=lambda ps:[(x-x0,y-y0) for x,y in ps]
    copper=tones('40323e','b8988c',10);blue=tones('23333e','95aa9e',10)
    for j,(x,y,n,fall) in enumerate([(1694,696,117,-40),(1780,613,128,-71),(1890,423,104,-64),(2044,279,78,-43),(2147,168,69,-35),(2100,440,112,-70)]):
        seg=bez((x,y),((x+n*.29,y+fall*.18+8),(x+n*.72,y+fall*.74+3),(x+n,y+fall)))
        lo=bez((x,y+9),((x+n*.27,y+fall*.15+13),(x+n*.70,y+fall*.73+9),(x+n,y+fall+4)))
        pt(d,off(seg+lo[::-1]),blue[2]);line(d,off(seg[:17]),blue[6],2)
        for i in (5,16):
            xx,yy=seg[i];bolt(d,round(xx)-x0,round(yy)-y0+4,2)
        for i in (6,7,16):
            xx,yy=lo[i];dy=(8 if i!=6 else 18)+2*j
            q=bez((xx,yy),((xx+1,yy+dy*.18),(xx-4,yy+dy*.57),(xx-2,yy+dy)));line(d,off(q),copper[4],1 if i==7 else 2)
    # A cast bevel around the upper bearing, rubbed bright on the sunward face.
    for cx,cy,rr in [(1986,153,15)]:
        dd=[cx-rr-x0,cy-rr-y0,cx+rr-x0,cy+rr-y0];d.arc(dd,129,293,fill=copper[7],width=4);d.arc(dd,294,451,fill=blue[2],width=5)
    sheet.putalpha(shape)
def saddle(im):
    d=ImageDraw.Draw(im);cc=tones('263747','8a998b',9);wood=tones('3b3943','b09c8d',9)
    for x,y,h in [(1745,695,gy(1745)-695),(2045,616,gy(2045)-616),(2223,505,gy(2223)-505)]:
        # Braced cast saddle and two creosoted blocks, keyed together with a steel fishplate.
        by=gy(x)
        pt(d,[(x-38,by-2),(x-31,by-9),(x+24,by-10),(x+38,by-5),(x+38,by+1),(x-38,by+2)],wood[2]);line(d,[(x-32,by-8),(x+17,by-10),(x+28,by-8)],wood[6],2)
        p=bez((x-14,y-1),((x-8,y-10),(x+7,y-14),(x+16,y-7)),((x+17,y-4),(x+9,y+1),(x+6,y+8)))
        pt(d,p+[(x-7,y+11)],cc[3]);line(d,p[:14],cc[6],2);bolt(d,x-2,y+1,2)
        for xx in (x-9,x+5):
            vine(d,(xx,y-1),[((xx-3,y+9),(xx-6,y+16),(xx-6,y+25)),((xx-7,y+32),(xx-5,y+36),(xx-8,y+40))],3,moss[1],moss[3])
    # Thin platform noses cast a shadow onto the thicker backing along the actual ascent.
    for a,b in [((1820,767),(1940,596)),((1850,470),(1982,350))]:
        x,y=a;u,v=b
        line(d,[(x+6,y+5),(u+6,v+5)],cc[1],4);line(d,[(x+4,y+5),(u+4,v+5)],cc[4],1)
        for t in (.18,.57,.85):
            xx=x+(u-x)*t;yy=y+(v-y)*t
            line(d,[(xx-6,yy+1),(xx+2,yy+1),(xx+4,yy+3)],wood[7],2)
    for xx,yy,dh,dw in [(1776,692,27,-10),(1850,536,17,9),(1980,260,31,-9),(2132,179,16,-8)]:
        vine(d,(xx,yy),[((xx+dw*.20,yy+dh*.37),(xx+dw*.64,yy+dh*.67),(xx+dw,yy+dh))],2,moss[2],moss[4])
def foreground_leaf(im):
    d=ImageDraw.Draw(im);cc=tones('102633','4b676d',8)
    for x,w,h in [(38,49,43),(527,60,39),(753,34,31),(1457,51,28),(2323,37,32),(3078,68,48)]:
        y=round((gy(round(x/1.4))-205)*1.4+276)+4
        reedbeds(d,x,y,w,h,x,cc)


# 第三轮倾钟埠的天光、海岬与船坞。置于原背景函数后、full()前。
# backgrounds() 只需把 for y in range(143,270) ... 整行删除。其余调用次序保持不变。
def fd_stops(stops,stages):
    stops=[to_lab(ink(c)) for c in stops];ts=np.linspace(0,len(stops)-1,stages)
    return np.asarray([oklab_to_srgb(stops[min(int(t),len(stops)-2)]*(1-(t-min(int(t),len(stops)-2)))+stops[min(int(t),len(stops)-2)+1]*(t-min(int(t),len(stops)-2))) for t in ts],np.uint8)
def fd_waves(w,h,fx,fy,seed):
    # Value noise only warps pigment boundaries in coarse coherent washes.
    r=np.random.default_rng(seed);im=Image.fromarray(r.integers(0,256,(fy,fx),dtype=np.uint8))
    return np.array(im.resize((w,h),Image.Resampling.BICUBIC),float)/255.-.5
def fd_cloud(art,cx,cy,rad,hgt,drift,seed,cold,warm):
    # Three-dimensional sheets of vapour, broad on the windward flank and thinning into separate downwind fibres.
    # Each ellipsoid contributes an optical depth and one lit shoulder. There is no outline stroke.
    H0,W0=art.shape[:2];Y,X=np.mgrid[:H0,:W0];rr=Random(seed);U=(X-cx)/rad;V=(Y-cy-drift*U)/hgt
    n0=fd_waves(W0,H0,13,15,seed+7);n1=fd_waves(W0,H0,44,40,seed+17)
    V=V+.23*n0+.10*n1
    field=np.full((H0,W0),-20.);light=np.zeros_like(field)
    for ux,vy,rx,ry in [(-.82,.17,.29,.19),(-.61,.10,.37,.35),(-.39,-.11,.37,.53),(-.10,-.14,.39,.62),(.19,-.31,.43,.81),(.41,-.16,.31,.60),(.67,.04,.36,.39),(.88,.16,.24,.20)]:
        ux+=rr.uniform(-.06,.06);vy+=rr.uniform(-.12,.14);ry*=rr.uniform(.76,1.12);rx*=rr.uniform(.83,1.1)
        u=(U-ux)/rx;v=(V-vy-.23*u)/ry;f=1-u*u-v*v+.20*n0+.09*n1
        # The underside faces the low sun. Differently oriented folds, not a continuous edge, get pink.
        zz=np.sqrt(np.maximum(0,f));sgn=-1 if cx<178 else 1
        li=.45+.28*v-.16*u*sgn+.27*zz+.18*math.sin(seed+ux*5)+.13*n0
        newer=f>field;light=np.where(newer,li,light);field=np.maximum(field,f)
    # Fine soft shutters at the margin, then hard-chosen native colour fields in visible vapour.
    thick=np.clip((field+.04)*1.25,0,1)
    vapor=np.clip(np.round((.44+.51*thick+.10*n0)*8)/8,0,.95)
    pal=fd_stops([cold,'b19bb3','d3a8b7',warm],14)
    cc=pal[np.clip(np.rint(2+8.5*light+.65*n1).astype(int),0,13)]
    mask=field>-.04
    alpha=np.clip(thick*3,0,1)*vapor
    a=art.copy();a[mask]=np.rint(art[mask]*(1-alpha[mask,None])+cc[mask]*alpha[mask,None]).astype('uint8')
    return a
def pearl_weather():
    h,w=270,480;Y,X=np.mgrid[:h,:w]
    pal=fd_stops(['726d92','9986a4','ba9cb5','dbacbc','edbcb9','f3cfb7','e2c3b5','c6b2b9'],74)
    n=fd_waves(w,h,9,13,223);nn=fd_waves(w,h,16,18,229)
    # Pink at middle latitudes, a warm pearly window within the mauve upper air; the sun itself has no surrounding rings.
    core=np.exp(-((X-161)/139)**2)
    levels=np.interp(Y,[0,28,54,80,108,136,168,207,269],[2,12,23,33,43,53,60,64,69])
    levels+=core*(3+3.7*np.exp(-((Y-69)/52)**2))+2*np.cos(X/168+Y/116)+.72*n+.24*nn
    a=pal[np.clip(np.rint(levels).astype(int),0,73)]
    # Bright but softly horizon-coloured sun. A small flat air band on its bottom edge makes it sit in the same sky.
    rad=np.hypot(X-178,Y-67);disc=rad<=20.45
    discpal=fd_stops(['ffded1','ffe5bf','fff1d1'],10)
    c=discpal[np.clip(np.rint(7.9-.055*(Y-67)-.13*np.maximum(Y-76,0)).astype(int),0,9)];a[disc]=c[disc]
    for vals in [(30,22,92,15,-5,514,'807995','dba8bb'),(118,13,47,6,-6,51,'91859e','e0b0c1'),
                 (368,33,109,15,-11,388,'827791','edb1be'),(466,46,48,7,-3,391,'8e7e98','edbac2'),
                 (-17,92,102,7,-7,120,'a18da3','f2c4c1'),(274,82,76,6,-4,193,'ae90a4','edc0b8'),
                 (436,106,81,6,-4,633,'b49cae','f0c5bd')]:
        a=fd_cloud(a,*vals)
    return Image.fromarray(a).convert('RGBA')
def fd_bank(x):
    # Continuous curve out of the old working bank into the eastern backwater. No rectangular change at its left edge.
    u=np.clip((np.asarray(x)-406)/153,0,1);return 262-72*(u*u*(3-2*u))+2.3*np.sin(np.asarray(x)/83)+1.2*np.sin(np.asarray(x)/21)
def aftwater(im):
    w,h=im.size;Y,X=np.mgrid[:h,:w];src=np.asarray(im).copy()
    # Remove the obsolete line of bales and gantries on the right only; the low entry's distant bell at x350 remains intact.
    reset=(X>=439)&(Y<fd_bank(X)+3);src[reset]=0
    depth=Y-fd_bank(X)
    water=(X>=405)&(depth>=-.7)
    pal=fd_stops(['8e8c9f','a5a3ad','b9b3b5','d8babe','e2c1bf','edd1bc'],20)
    wav=fd_waves(w,h,26,76,453);ww=fd_waves(w,h,14,44,455)
    shade=10.5-4.7*np.clip(depth/96,0,1)+1.7*np.cos((X+24)/109)+1.0*wav+1.1*ww
    # A path of warm sky falls on the water beyond the pier, interrupted by bands of cool air.
    streak=np.exp(-((X-556-.14*depth)/(27+.52*np.maximum(depth,0)))**2)
    shade+=4.8*streak*(.70+.30*np.sin(depth*.17+X*.012))+.9*np.cos(depth*.16+X*.015)
    col=pal[np.clip(np.rint(shade).astype(int),0,len(pal)-1)]
    src[water,:3]=col[water];src[water,3]=255;im.paste(Image.fromarray(src));d=ImageDraw.Draw(im)
    # Far trees are grouped on three peninsulas, with an open reach between them. Their roots enter the bank.
    pc=fd_stops(['ac99ab','b8a1b0','ceb0b5','dab8b6','e7c5bd'],8)
    for cx,rad,hei,seed in [(459,44,7,652),(541,65,10,657),(690,74,8,660),(825,78,10,668)]:
        rng=Random(seed);xx=np.arange(cx-rad,cx+rad+1);u=(xx-cx)/rad;env=np.maximum(0,1-u*u)**1.3
        roof=fd_bank(xx)-env*(hei*(.83+.19*np.sin(xx*.031))+1.6*np.cos(xx*.12))-.4
        for groupx,gscale in [(cx-rad*.3,.8),(cx+rad*.12,1.1),(cx+rad*.40,.55)]:
            for i in range(rng.randint(2,4)):
                x=round(groupx+rng.uniform(-11,10));y=round(np.interp(x,xx,roof))+2;ht=round(gscale*rng.uniform(6,18));r=round(ht*rng.uniform(.34,.6))
                line(d,[(x,y),(x+1,y-ht+1)],tuple(pc[1]),2)
                p=bez((x-r,y-ht+3),((x-r*.6,y-ht),(x-r*.35,y-ht-4),(x+1,y-ht-4)),((x+r*.6,y-ht-3),(x+r,y-ht+1),(x+r,y-ht+2)))
                pt(d,p+[(x+r*.4,y-ht+4),(x-r*.5,y-ht+4)],tuple(pc[2+i%2]))
        pt(d,list(zip(xx,roof))+list(zip(xx[::-1],(fd_bank(xx)+1)[::-1])),tuple(pc[2]))
        p=[(x,fd_bank(x)-.5-2.7*e) for x,e in zip(xx,env)]
        pt(d,p+list(zip(xx[::-1],(fd_bank(xx)+.7)[::-1])),tuple(pc[3]))
        for j in range(7):
            x=rng.randint(cx-rad//2,cx+rad//2);y=float(fd_bank(x))+rng.choice((1,3,5));ln=rng.randrange(4,19)
            line(d,[(x,y),(x+ln,y-.5)],tuple(pc[3]))
    # Patches of broken sunlight, restricted to the inlet. A single opaque water level remains visible between them.
    r=Random(8525)
    for cx,y0,wr,yspan in [(550,198,25,5),(557,212,31,8),(567,234,45,13),(601,259,37,10),(740,202,16,4),(805,218,22,6)]:
        for j in range(18):
            x=cx+r.gauss(0,wr*.42);y=y0+r.gauss(0,yspan*.46)
            if y<=fd_bank(x)+2:continue
            le=r.uniform(2,wr*.46);c=tuple(pal[r.choice((14,15,16,17,18))])
            pt(d,[(x-le*.48,y),(x-le*.19,y-.7),(x+le*.32,y-.55),(x+le*.50,y),(x+le*.13,y+.5),(x-le*.33,y+.6)],c)
def dockyard(d,b):
    # Piers and boats are painted together after water; the original stacked bales at water level are superseded.
    pass
def shipping_horizon(im):
    d=ImageDraw.Draw(im);quay=fd_stops(['858297','9793a2','afa2ac','c3adb4','d4b8b8','e4c5bd'],11)
    q=lambda n:tuple(quay[n])
    # A cool wet apron marks the waterline on the low island. Its colour goes into
    # the flat water directly below and then breaks up around the jetty.
    wet=[(628,204),(651,203),(670,203),(689,202),(710,203),(730,203),(753,202),(767,204)]
    pt(d,wet+[(754,208),(735,208),(719,207),(696,209),(678,208),(663,209),(643,207)],q(6))
    for x,y,wd in [(641,209,17),(668,210,15),(710,209,12),(755,208,9)]:
        line(d,[(x,y),(x+wd*.6,y+1),(x+wd,y)],q(7))
    # A small, irregular slip of land with a ferry shed. The stones continue under the deck.
    pt(d,[(625,205),(634,199),(653,198),(664,191),(678,190),(692,192),(710,191),(721,193),(734,197),(757,198),(772,203),(756,206),(708,207),(674,205),(643,207)],q(5))
    roof=bez((661,193),((662,187),(667,182),(677,181)),((690,178),(699,186),(704,193)))
    pt(d,roof+[(704,198),(661,198)],q(2));line(d,roof[5:22],q(6),2)
    pt(d,[(667,191),(669,187),(674,185),(678,186),(679,197),(667,197)],q(1))
    pt(d,[(692,190),(695,189),(697,190),(698,196),(692,196)],q(4))
    pt(d,[(709,196),(707,191),(712,187),(719,187),(724,193),(723,197)],q(3))
    # The curved crane stands on the property, its hook hangs in front of the mooring berth.
    line(d,[(698,193),(696,176),(701,169),(714,162),(733,160)],q(2),2)
    line(d,[(700,190),(700,178),(711,168),(729,162)],q(3),1)
    line(d,[(732,161),(731,179),(733,180),(736,178)],q(3),1)
    # Floating landing and downhill gangway physically connect the pontoon to the shore. Reflections share x positions.
    line(d,[(689,198),(688,202),(702,210),(733,211)],q(2),3);line(d,[(689,197),(689,201),(703,209),(731,210)],q(5),1)
    line(d,[(701,205),(703,201),(731,202)],q(3),1)
    for x in (702,718,733):
        a=209 if x==702 else 211;line(d,[(x,a-9),(x,a+7)],q(2),2);line(d,[(x+1,a+8),(x,a+11)],q(5),1)
    # Short launch moored alongside the ramp and a longer laden scow entering the inlet are different vessels.
    for x,y,ww,fl in [(745,216,44,0),(625,235,69,1)]:
        rng=Random(x);u=ww/2
        car=bez((x-u,y-3),((x-u*.65,y-1),(x+u*.68,y),(x+u,y-5)))
        dp=bez((x+u,y-5),((x+u*.84,y+3),(x+u*.66,y+5),(x+u*.39,y+5)),((x-u*.06,y+5),(x-u*.68,y+5),(x-u*.81,y+3)),((x-u*.97,y+1),(x-u,y-1),(x-u,y-3)))
        reflected=[(x-u*.87,y+3),(x-u*.59,y+4),(x+u*.47,y+4),(x+u*.76,y+2),
                   (x+u*.65,y+6),(x+u*.27,y+7),(x-u*.11,y+6),(x-u*.61,y+7)]
        pt(d,reflected,q(5))
        for j in range(3):
            line(d,[(x-u*.72+j*2,y+7+j*2),(x+u*.07,y+7+j*2),(x+u*.48-j*2,y+6+j*2)],q(5+j),1)
        if fl:
            pt(d,[(x-u*.72,y-2),(x-u*.7,y-9),(x-u*.42,y-11),(x-u*.20,y-7),(x-u*.18,y-2)],q(3))
            for i in range(3):
                xx=x-u*.13+i*8;pt(d,[(xx-1,y-2),(xx,y-7-i%2),(xx+4,y-8),(xx+8,y-6),(xx+8,y-2)],q(4))
            line(d,[(x-u*.53,y-9),(x-u*.55,y-12)],q(2),2)
        else:
            pt(d,[(x-u*.36,y-2),(x-u*.16,y-9),(x+3,y-10),(x+7,y-4),(x+8,y-2)],q(3))
        pt(d,car+dp,q(2 if fl else 3));line(d,car[5:20],q(6),1)
        line(d,[(x-u*.63,y+5),(x-u*.12,y+6),(x+u*.29,y+5)],q(4),1)
        for j in range(4):
            s=x-u*.89-rng.randrange(2,9);v=y+4+rng.randrange(1,5);line(d,[(s-rng.randrange(4,13),v+1),(s,v)],q(7))
    line(d,[(733,208),(740,211),(742,212)],q(3),1)

def crane_lug_profile():
    # The terminal lug is worn cast steel. It rises behind the stairs, turns over in an arc,
    # then descends below the landing before Chen's head enters the sky.
    return bez((2040,183),((2060,180),(2083,181),(2112,164)),
               ((2125,155),(2137,126),(2149,118)),((2157,111),(2166,111),(2173,116)),
               ((2180,120),(2180,132),(2179,140)),((2178,149),(2185,154),(2193,157)),
               ((2205,162),(2210,170),(2220,173)),((2229,175),(2240,171),(2248,177)),
               ((2257,187),(2248,198),(2241,205)),((2227,217),(2209,247),(2207,270)))
def replace_lug_plate(sheet,x0,y0,originalmask):
    # A through-hole with a worn bronze inner lip. Its centre stays transparent for true parallax.
    d=ImageDraw.Draw(sheet); cx,cy=2162-x0,134-y0
    def off(p):return [(x-x0,y-y0) for x,y in p]
    copper=tones('3c3341','d0a797',10);steel=tones('273646','a2b6a4',10)
    for j,(x,y,rx,ry) in enumerate([(cx,cy,15,19),(cx+1,cy+1,12,15),(cx+1,cy+2,9,12)]):
        box=(x-rx,y-ry,x+rx,y+ry);d.ellipse(box,fill=(steel[3],copper[5],steel[1])[j])
        d.arc(box,141,290,fill=(copper[7],copper[8],steel[5])[j],width=2 if j<2 else 1)
    arch=crane_lug_profile()
    line(d,off([(x,y+1) for x,y in arch[8:71]]),steel[7],3)
    line(d,off([(x,y+2) for x,y in arch[88:132]]),copper[5],2)
    gus=bez((2120,165),((2137,152),(2145,153),(2153,157)),((2168,165),(2179,166),(2188,170)))
    line(d,off(gus),steel[4],5);line(d,off(gus[2:26]),steel[6],2)
    for x,y in [(2144,155),(2188,168),(2209,179)]:bolt(d,x-x0,y-y0,2)
    sheet.putalpha(originalmask)
def platform_return(im):
    # The player's final step remains at (2230,172). A short return folds DOWN around the edge.
    d=ImageDraw.Draw(im);iron=tones('213340','acaba0',10);br=tones('413341','b98c7f',9)
    upper=bez((2194,173),((2206,172),(2224,171),(2232,171)),((2239,171),(2243,173),(2245,178)),((2247,182),(2245,185),(2243,188)))
    lower=bez((2243,188),((2237,193),(2232,191),(2228,189)),((2219,186),(2206,186),(2197,185)))
    pt(d,upper+lower,iron[2]);line(d,upper[:26],iron[7],2);line(d,upper[26:45],br[6],2)
    roll=bez((2235,176),((2244,173),(2247,185),(2240,187)),((2235,189),(2233,183),(2238,181)))
    line(d,roll,iron[4],4);line(d,roll[2:18],br[5],2)
    pt(d,[(2184,183),(2197,182),(2213,193),(2231,192),(2225,200),(2202,208),(2192,215),(2186,212),(2202,195)],iron[3])
    line(d,[(2189,213),(2204,196),(2227,194)],iron[5],2)
    for xx,yy in [(2204,192),(2227,189)]:bolt(d,xx,yy,2)
    # The end of the handline is set back from the boot ledge. Both eyelets are bolted to the uprights.
    for xx,yt in [(2163,156),(2203,154)]:
        girder(d,(xx,172),(xx+1,yt+1),3);bolt(d,xx+1,yt+2,1)
    rail=bez((2164,157),((2178,158),(2187,162),(2204,156)))
    line(d,rail,iron[3],2);line(d,rail[:13],iron[5])
    # Small grasses rooted behind the shoulder. The last two boot lengths are left clear.
    reeds(d,2122,168,19,12,8,106,moss+[moss[-1],moss[-1]])


def hall_final(im,x,b):
    """沿坡半埋的旧船厂，票秤镇主厅。用它替换 town() 的 scale 分支，不另画原拱窗和旧门廊。
    dial_pan 和 emblem 仍由 full() 在后面画。局部 (140,0) 对应实际门口。
    """
    import math
    import numpy as np
    from random import Random
    from PIL import Image,ImageDraw
    from oscarkit.palette import from_lch,to_lab,oklab_to_srgb
    from functools import lru_cache
    import fungal_codex_art as F
    oy,ox=211,67;W,H=396,235
    canvas=Image.new('RGBA',(W,H));d=ImageDraw.Draw(canvas)
    def shade(spec):return [tuple(map(int,from_lch(*v))) for v in spec]
    # Oil on warm copper, red oxide, fibrous rose awning, timber in a dry and a wet shadow.
    J=shade([(.188,.027,277),(.243,.032,258),(.296,.036,221),(.351,.042,197),(.406,.044,177),(.466,.045,163),(.530,.041,149),(.599,.031,130),(.669,.030,85),(.730,.034,52),(.791,.041,42)])
    Q=shade([(.221,.033,302),(.274,.036,310),(.331,.045,324),(.396,.052,337),(.466,.060,352),(.540,.064,8),(.617,.060,23),(.690,.050,33),(.750,.046,45)])
    A=shade([(.262,.026,301),(.319,.033,307),(.377,.039,332),(.442,.043,348),(.510,.052,2),(.588,.063,12),(.663,.066,19),(.740,.062,28),(.809,.057,40)])
    WD=shade([(.213,.032,267),(.270,.035,297),(.330,.039,319),(.391,.041,335),(.455,.048,351),(.521,.047,16),(.599,.047,30),(.681,.043,43)])
    GL=shade([(.325,.029,273),(.411,.032,274),(.501,.039,299),(.601,.043,331),(.703,.055,12),(.792,.056,35)])
    @lru_cache(None)
    def mix(a,b,t):return tuple(map(int,oklab_to_srgb((to_lab(a)*(1-t)+to_lab(b)*t)[None])[0]))
    def xy(u,v):return(int(round(ox+u)),int(round(oy+v)))
    def poly(points,col):d.polygon([xy(*p)for p in points],fill=col)
    def line(points,col,w=1):d.line([xy(*p) for p in points],fill=col,width=w,joint='curve')
    def ellipse(a,z,u,v,col):d.ellipse([xy(a,z),xy(u,v)],fill=col)
    def rect(a,z,u,v,col):d.rectangle([xy(a,z),xy(u,v)],fill=col)
    def arc(a,z,u,v,aa,ee,col,w=1):d.arc([xy(a,z),xy(u,v)],aa,ee,fill=col,width=w)
    def cv(p,*s):return F.cubic(p,*s)
    def wrap(pts):return [(float(a),float(b)) for a,b in pts]
    def rod(a,z,u,v,w,cc,lit=5):
        du,dv=u-a,v-z;ll=max(1,math.hypot(du,dv));nx,ny=-dv/ll*w*.5,du/ll*w*.5
        pts=[(a-nx,z-ny),(u-nx,v-ny),(u+nx,v+ny),(a+nx,z+ny)]
        poly(pts,cc[3]);line(pts[:2],cc[lit],max(1,int(w*.24)));line(pts[2:],cc[1],max(1,int(w*.24)))
    def stud(a,z,large=False):
        if large:
            ellipse(a-2,z-1,a+2,z+2,J[2]);line([(a-1,z-1),(a+1,z-1)],J[7])
        else:line([(a,z),(a+1,z+1)],J[2]);d.point(xy(a,z),fill=J[7])
    def panel(pts,cols,lightfn,drips=()):
        nonlocal d
        # Large rolled faces have local hammering and a handful of wet slips, no global grain.
        mask=Image.new('L',(W,H));ImageDraw.Draw(mask).polygon([xy(*p) for p in pts],fill=255);m=np.asarray(mask)>0
        v,u=np.mgrid[:H,:W];v=v-oy;u=u-ox
        nr=.52*np.sin(.093*u+.051*v)+.42*np.sin(.038*u-.132*v)+.27*np.sin(.228*u-.071*v)
        light=lightfn(u,v)+.42*nr
        bc=np.array(canvas);ii=np.clip(np.floor(light).astype(int),0,len(cols)-1);bc[m,:3]=np.asarray(cols)[ii[m]];bc[m,3]=255
        for i,(cx,cy,wd,ht) in enumerate(drips):
            t=(v-cy)/ht;s=u-cx-(np.sin(t*4+i)*.9+.034*(v-cy));edge=.49*np.sin(v*.63+u*.25)+.26*np.cos(u*2.5)
            ron=m&(t>0)&(t<1)&(s>-.6+edge)&(s<wd*(1-np.clip(t,0,1))**1.75+edge)
            idx=np.clip(np.rint(ii*.42+.8*np.cos(u*.7+v*.13)+.4*np.sin(v*.52)),1,6).astype(int)
            bc[ron,:3]=np.asarray(Q)[idx[ron]]
            lip=ron&(s>wd*(1-np.clip(t,0,1))**1.75+edge-1.0)&(t<.69);bc[lip,:3]=np.asarray(Q)[np.minimum(idx[lip]+1,7)]
        canvas.paste(Image.fromarray(bc));d=ImageDraw.Draw(canvas)
    def house_box(a,z,ww,hh):
        # A receipt cupboard with one drawer pulled past its neighbour.
        rect(a,z,a+ww,z+hh,WD[1]);rect(a+2,z+2,a+ww-1,z+hh-1,WD[3])
        for q in (1,6,10):
            line([(a+3,z+q),(a+ww-2,z+q)],WD[2]);line([(a+ww*.39,z+q+2),(a+ww*.63,z+q+2)],WD[5])
    # Raised rear carriage and the two different volumes that grew around it.
    left=[(-4,10),(-4,-60),(4,-77),(22,-91),(53,-100),(72,-113),(98,-119),(123,-110),(132,-93),(128,-14),(121,4)]
    panel(left,J,lambda u,v:5-.014*(u-35)-.022*(v+86)+.58*np.sin(v*.05+u*.012),[(17,-83,6,18),(84,-104,7,27),(118,-86,6,20)])
    bulk=[(89,-5),(90,-86),(104,-111),(121,-119),(123,-137),(143,-148),(172,-151),(195,-147),(216,-132),(222,-113),(224,-102),(248,-92),(254,-68),(254,8)]
    panel(bulk,J,lambda u,v:4.4+1.57*np.exp(-((u-144)/46)**2)-.013*(v+85)-.8*np.maximum(0,(u-195)/42),[(143,-146,11,12),(192,-137,6,24),(217,-113,10,41)])
    # Shallow sawtooth lantern: glass faces the sky, the weathered backslope is rolled zinc.
    poly([(8,-83),(15,-96),(55,-105),(57,-113),(88,-122),(107,-118),(126,-104),(120,-98),(40,-93)],J[2])
    poly([(16,-89),(21,-95),(56,-105),(58,-110),(86,-117),(88,-108),(50,-98)],GL[2])
    poly([(19,-90),(24,-95),(54,-103),(46,-98),(36,-96)],GL[4])
    poly([(61,-107),(67,-110),(84,-115),(78,-110),(65,-105)],GL[4])
    line([(16,-88),(55,-100),(89,-109)],J[6],2)
    for a,z in [(34,-100),(57,-108),(73,-114)]:rod(a,z,a+1,z+7,2,J,6)
    upper=cv((105,-113),((116,-132),(131,-138),(150,-141)),((165,-143),(184,-142),(197,-135)))
    line(upper,J[2],6);line([(a,z-2)for a,z in upper[4:29]],J[7],2)
    # Roof drive bearings. The beam is pinned to the hull's transverse girder, with unequal chained pans.
    rod(117,-128,132,-178,9,J,6);rod(145,-130,133,-176,6,J,5)
    poly([(109,-129),(118,-137),(129,-140),(147,-136),(153,-129),(143,-126)],J[3]);line([(111,-130),(122,-135),(131,-136)],J[7],2)
    for i in [117,140]:stud(i,-132,True)
    L=(-29,-160);R=(248,-200);rod(*L,*R,7,J,7)
    line([(-29,-161),(59,-174),(97,-179)],mix(J[8],Q[6],.26),2)
    ellipse(125,-185,139,-171,J[2]);ellipse(128,-182,136,-174,Q[4]);stud(132,-178,True)
    for idx,((xx,z),drop,span) in enumerate([(L,53,25),(R,37,19)]):
        ellipse(xx-2,z-1,xx+3,z+5,J[2]);ellipse(xx,z+1,xx+1,z+3,J[6])
        for side in (-1,1):
            seg=cv((xx,z+3),((xx+side*span*.18,z+drop*.22),(xx+side*span*.78,z+drop*.79),(xx+side*span,z+drop)))
            line(seg,J[2],2);line(seg[4:15],J[5] if side==-1 else J[3])
        rim=cv((xx-span-2,z+drop),((xx-span*.51,z+drop+10),(xx+span*.6,z+drop+11),(xx+span+2,z+drop-1)))
        poly(rim, Q[3]);line(rim[2:16],Q[5],2);line([(xx-span-2,z+drop),(xx-2,z+drop+1),(xx+span+2,z+drop-1)],J[8],2)
    # Roof of the issuing office runs back behind a gantry. Skylight from the yard gets through its open end.
    roof=cv((185,-106),((199,-117),(220,-121),(243,-116)),((268,-111),(285,-103),(300,-90)))
    poly(roof+[(305,-82),(287,-82),(211,-104),(191,-99)],J[3]);line(roof,J[6],3);line(roof[10:24],Q[6],2)
    right=[(185,-10),(185,-87),(203,-99),(225,-106),(259,-103),(286,-91),(301,-77),(303,-47),(300,9)]
    panel(right,J,lambda u,v:4.05+1.7*np.maximum(0,1-abs(u-219)/50)-.011*(v+67),[(203,-91,7,28),(280,-82,7,31),(296,-64,8,24)])
    # East bay: rear wall is absent below the ventilator. A strip of the actual midground shows round the capstan.
    poly([(199,-68),(207,-80),(236,-85),(272,-79),(290,-66),(292,-9),(198,-10)],(0,0,0,0))
    poly([(204,-72),(212,-79),(241,-81),(267,-76),(281,-67),(271,-62),(239,-67)],J[2])
    for u,z in [(214,-72),(234,-77),(261,-74)]:line([(u,z),(u+15,z+4)],J[4],2)
    # The back of the loading machine: one large cable reel and a hanging loop secured to the roof.
    # The reel bolts to the inside frame. Its left strut is seen through the open bay.
    rod(210,-76,213,-7,5,J,4);rod(280,-65,282,-3,5,J,5);rod(212,-11,248,-48,4,WD,4)
    for u,z in [(238,-77),(242,-78),(247,-79)]:
        h0={238:19,242:24,247:14}[u];poly([(u,z),(u+3,z),(u+3,z+6),(u+1,z+h0),(u-1,z+h0-2)],WD[3 if u==242 else 4])
    rect(211,-48,282,-39,WD[2]);line([(214,-48),(253,-49),(280,-45)],WD[5],2)
    poly([(207,-14),(211,-34),(226,-39),(245,-35),(253,-18),(249,-10)],J[3]);line([(209,-16),(213,-30),(220,-34)],J[6],2)
    ellipse(223,-45,261,-13,J[1]);ellipse(227,-44,259,-16,Q[2]);ellipse(230,-42,255,-17,WD[4])
    for q in (0,1,2):arc(230+q*3,-41+q*2,256-q*3,-17-q*2,146,335,WD[6-q],1)
    ellipse(239,-33,246,-26,J[3]);line([(240,-31),(242,-32),(245,-32)],J[7])
    rod(225,-22,213,-11,4,J,6);rod(251,-23,260,-12,4,J,5)
    line(cv((272,-68),((278,-54),(279,-45),(274,-42)),((270,-40),(267,-43),(268,-48)),((269,-54),(271,-60),(272,-68))),WD[3],2)
    # Recess the complete ground-floor work space, not nine punched arches.
    chamber=[(2,-9),(2,-57),(9,-69),(28,-76),(85,-79),(112,-74),(121,-61),(118,-10)]
    poly(chamber,J[1]);poly([(8,-51),(14,-63),(29,-70),(84,-72),(111,-65),(110,-23),(9,-17)],WD[2])
    # The opening behind the counter has a cool sash and an actual gap to the sky beyond. The left sash slides over it.
    win=[(13,-63),(25,-68),(76,-69),(88,-63),(86,-42),(13,-42)]
    poly(win,J[1]);poly([(18,-60),(29,-65),(62,-65),(62,-46),(18,-45)],(0,0,0,0))
    poly([(14,-59),(22,-64),(50,-65),(52,-46),(16,-44)],GL[1])
    for z in [(-60,-57),(-54,-50)]:
        poly([(19,z[0]),(25,z[0]-3),(46,z[0]-4),(46,z[1]-3),(23,z[1])],GL[3 if z[0]==-60 else 2])
    line([(34,-65),(35,-45)],WD[3],2);line([(14,-52),(49,-55)],WD[3],2)
    house_box(76,-64,21,15);house_box(93,-52,14,13)
    # Town clerk's tools. Behind iron grille: punch with wooden handle, dipped enamel mug, received ledger.
    rect(26,-44,82,-38,WD[2]);line([(26,-44),(52,-45),(80,-44)],WD[6],2)
    poly([(33,-46),(34,-52),(43,-52),(43,-47),(41,-45)],J[6]);arc(40,-52,48,-46,255,105,J[6],1)
    poly([(58,-46),(62,-50),(67,-49),(69,-44)],Q[4]);rod(62,-51,70,-58,2,WD,7)
    for u,z,c0 in [(80,-40,Q[5]),(86,-39,J[6]),(90,-40,Q[6])]:rect(u,z,u+3,z+3,c0)
    # Ticket wicket with folded slatted leaf thrown towards the left; sliding tracks and triangular handle.
    upright=[(3,-62),(13,-68),(19,-68),(17,-43),(14,-32),(10,-31),(9,-46),(3,-42)]
    poly(upright,WD[4]);line(upright[:3],WD[7],2)
    for a in (7,11,15):line([(a,-61),(a-1,-45)],WD[2])
    line([(18,-40),(37,-42),(56,-41),(94,-42),(106,-40)],WD[1],5)
    line([(16,-41),(42,-43),(79,-43),(105,-42)],WD[6],2)
    # A shutter wound upward upon itself leaves two-thirds of the aperture in use.
    poly([(25,-69),(83,-71),(98,-67),(98,-58),(90,-56),(87,-59),(24,-59)],J[4])
    line([(28,-66),(71,-68),(94,-65)],J[6]);line([(24,-61),(82,-63),(90,-60)],J[2],2)
    # Core doorway is dimensioned on the exact node u=140. Stacked jambs break the light.
    port=[(112,3),(112,-53),(119,-65),(133,-71),(149,-69),(159,-61),(164,-47),(164,2)]
    poly(port,J[2]);line(port[1:6],J[6],3)
    poly([(117,1),(117,-49),(122,-59),(134,-65),(150,-61),(157,-53),(158,1)],WD[1])
    poly([(121,0),(121,-46),(126,-55),(137,-58),(148,-56),(149,-4)],J[1])
    poly([(126,-2),(126,-44),(130,-50),(137,-52),(137,-4)],J[3])
    line([(120,-47),(125,-55),(132,-59)],J[8],2);line([(147,-56),(154,-53),(156,-47)],Q[4],2)
    # One upper drive inspector's window. Tall eastern wall has no repetitive chapel apertures.
    inlet=[(93,-83),(101,-96),(119,-101),(134,-101),(139,-96),(138,-83),(129,-80)]
    poly(inlet,J[1]);poly([(101,-89),(107,-95),(124,-98),(133,-96),(131,-86),(114,-86)],GL[3])
    line([(109,-97),(107,-85)],J[3],2);line([(123,-99),(120,-86)],J[3],2)
    # A shallow corroded rain eyebrow with a bent entry lintel, making the left-lit coupon stamp legible.
    poly([(108,-59),(113,-68),(128,-75),(147,-74),(161,-66),(167,-57),(160,-58),(153,-64),(129,-66),(116,-59)],J[4]);line([(111,-65),(127,-73),(147,-72)],Q[6],2)
    # Edge-on canopy in front of the service counter. The curved worn plate folds at the west end.
    over=cv((-12,-61),((-1,-77),(18,-82),(48,-82)),((69,-84),(93,-85),(109,-76)))
    low=cv((109,-76),((97,-72),(66,-70),(42,-68)),((24,-65),(2,-63),(-12,-56)))
    poly(over+low,Q[4]);line(over,Q[6],2);line(low,WD[2],4)
    # Patches of fen colour are broad wet reflections, torn hem leaves a sheltered dark line under the drip.
    patch=cv((-6,-63),((14,-76),(25,-77),(54,-78)),((80,-83),(88,-80),(100,-77)))
    line(patch[:23],mix(Q[5],J[7],.25),4);line(patch[15:30],Q[6],2)
    line([(-11,-57),(6,-63),(24,-65),(37,-66)],J[7])
    # Forward post overlaps the clerk's hatch, but stands away from the playable main entrance. Its footing follows terrain.
    def post(u,top,bottom,wide):
        poly([(u-wide*.55,top),(u+wide*.76,top+1),(u+wide*.45,top+15),(u+wide*.22,bottom-9),(u+wide*.6,bottom-6),(u+wide*.6,bottom),(u-wide*.6,bottom),(u-wide*.55,bottom-5),(u-wide*.3,bottom-11)],J[2])
        line([(u-wide*.46,top+4),(u-wide*.42,top+17),(u-wide*.3,bottom-9)],J[5],2)
        sg=-1 if u>275 else 1
        poly([(u-sg*wide*.9,top),(u+sg*wide*2.6,top-1),(u+sg*wide*2.0,top+3),(u+sg*wide*.4,top+13)],J[3]);line([(u-wide*.5,bottom-1),(u+wide*.4,bottom-1)],Q[5],2)
    post(0,-62,5,8);post(96,-72,-2,7)
    # Porched issuing slot. Repairs are concentrated at the corners touched by people or leaking gutter screws.
    bevel=[(10,-36),(15,-39),(38,-38),(54,-40),(89,-39),(98,-41),(98,-29),(89,-20),(12,-20)]
    panel(bevel,J,lambda u,v:5.8+.5*np.sin(u*.050)-.085*(v+39),[(28,-38,5,15),(83,-39,7,13)])
    line([(13,-37),(31,-37),(57,-39),(82,-38)],J[8],2)
    line([(15,-22),(37,-23),(49,-22)],Q[4],2)
    # Voucher material, not bunting, is held together by ONE loop of cord, and the ration bowl is chipped.
    line([(48,-37),(50,-33),(54,-33)],WD[1])
    for xx,yy,h0 in [(46,-33,8),(50,-34,12),(55,-33,7)]:
        poly([(xx,yy),(xx+4,yy+1),(xx+3,yy+h0-1),(xx+1,yy+h0),(xx-1,yy+h0-1)],A[6 if h0!=12 else 7]);line([(xx,yy+3),(xx+2,yy+3)],WD[3])
    poly([(17,-41),(26,-41),(24,-37),(19,-38)],J[7]);line([(17,-42),(24,-42)],Q[7])
    # East shed in the foreground. Asymmetric tie-brackets, drive, then knee and column in front of them.
    beam0=cv((176,-81),((194,-88),(221,-90),(244,-84)),((263,-80),(284,-74),(299,-61)))
    line(beam0,J[1],7);line([(a,z-3)for a,z in beam0],J[6],2)
    post(195,-79,-3,7);post(294,-61,6,10)
    rod(197,-59,214,-80,4,J,5);rod(292,-35,274,-67,5,J,5)
    # The crank feeds the rope reel. A shallow crescent highlight gives its drum a forged rim.
    arc(224,-45,261,-13,179,272,Q[6],2);arc(229,-41,256,-17,22,103,Q[2],2)
    rod(243,-30,251,-22,3,J,7);ellipse(249,-24,255,-20,J[2]);line([(251,-23),(254,-23)],J[6])
    # Empty sack slumps against a salt-caked sill. The stitched corner takes all the pink light.
    sack=cv((265,-6),((259,-10),(258,-19),(265,-27)),((270,-31),(275,-30),(277,-29)),((277,-24),(285,-17),(283,-10)),((281,-6),(274,-5),(265,-6)))
    poly(sack,Q[3]);line(sack[9:24],Q[6],2);line([(267,-20),(269,-17),(268,-13)],Q[5])
    # Water exits the west gutter to a vessel left under the leak. Its handle and sill connect to real supports.
    line(cv((3,-59),((0,-48),(4,-47),(4,-40)),((4,-30),(2,-28),(4,-21))),Q[3],3)
    ellipse(2,-16,16,-11,WD[1]);poly([(1,-15),(16,-15),(14,-3),(11,-1),(4,-2)],J[4]);ellipse(2,-17,16,-12,J[7]);ellipse(4,-16,14,-14,J[3]);arc(3,-22,15,-11,179,360,WD[5])
    # Keel foot and drainage channel; foundation dips to the original walking lines, with no straight floating sill.
    apron=[(-9,7),(-5,2),(33,-6),(88,-11),(111,-10),(141,-10),(199,-10),(234,-8),(275,-1),(306,4),(307,10),(263,7),(219,-3),(131,-4),(89,-4),(39,0),(1,9)]
    poly(apron,J[2]);line(apron[1:8],mix(J[6],WD[5],.4),2)
    for a,z in [(8,-1),(82,-9),(111,-10),(157,-9),(242,-6),(276,0),(129,-135),(200,-121),(303,-65)]:
        stud(a,z,True)
    # Below the pointer lies a cast transmission case, flanged into the original hull.
    # Its body describes the curve of an upright elbow: broad old copper at left, shell shadow at right.
    spine=cv((158,-91),((172,-91),(178,-82),(178,-71)),((179,-59),(173,-56),(174,-46)),((174,-34),(184,-35),(184,-24)),((184,-15),(183,-10),(184,-7)))
    line(spine,J[1],10);line([(i-1,j)for i,j in spine],J[4],7)
    line([(i-3,j-1)for i,j in spine[1:29]],mix(J[7],Q[6],.23),2);line([(i-2,j)for i,j in spine[48:65]],Q[4],2)
    for u,z,tilt in [(171,-87,-3),(178,-68,0),(176,-46,-1),(183,-27,-2)]:
        poly([(u-5,z+tilt),(u+5,z-tilt-1),(u+6,z-tilt+1),(u-5,z+tilt+3)],J[2]);line([(u-5,z+tilt),(u,z-1)],J[7])
    # Paint peeled in a directed patch where the flange used to sweat. A few curling pieces cast their own shadows;
    # intact sheet between the flange, port and roof is kept quiet.
    def scars(cu,cz,wd,ht,tilt,seed):
        nonlocal d
        v,u=np.mgrid[:H,:W];v=v-oy;u=u-ox;uv=(u-cu)-(v-cz)*tilt
        a=np.array(canvas);wear=((uv/wd)**2+((v-cz)/ht)**2)
        jag=.18*np.sin(v*.66+u*.27+seed)+.19*np.cos(u*.45-v*.13)+.13*np.sin(v*1.37-u*.75)
        q0=wear+jag
        eligible=np.isin(a[:,:,0],np.asarray(J)[:,0])&(a[:,:,3]>0)&(abs(uv)<wd*1.6)&(abs(v-cz)<ht*1.65)
        for t0,t1,ix in [(0,1,3),(.73,1.07,4),(.89,1.06,5)]:
            m=eligible&(q0>=t0)&(q0<t1)&((np.sin(u*.41+v*.11)>-.78)|(wear<.33))
            a[m,:3]=Q[ix]
        m=eligible&(q0>.86)&(q0<1.12)&(uv<0)&(v<cz);a[m,:3]=np.array(mix(J[7],Q[6],.5))
        canvas.paste(Image.fromarray(a));d=ImageDraw.Draw(canvas)
    for zz in [(149,-126,10,5,.33,4),(201,-98,9,4,.10,2),(278,-85,11,6,.30,3),(190,-52,4,11,-.17,8),(159,-21,5,9,.3,1),(21,-22,8,3,.70,23)]:
        scars(*zz)
    # The long top sheet has an indented lap, a slumped rain gutter with a warm sky edge and worn rivets at joints.
    lap=cv((211,-105),((226,-112),(238,-109),(250,-107)),((263,-104),(273,-101),(282,-97)))
    line(lap,J[3],3);line([(i,j-1)for i,j in lap[4:31]],mix(J[8],Q[6],.3),2)
    under=cv((223,-92),((235,-96),(253,-90),(264,-87)),((278,-84),(284,-81),(292,-78)))
    line(under,J[3],2);line(under[11:23],J[6])
    for u,z in [(214,-102),(231,-106),(272,-97),(282,-95),(110,-114),(157,-124)]:
        stud(u,z,True)
    # External work window: a split bench with a hanging dark apron on its inner hook. Late sun picks the tools.
    polys=[([(16,-63),(19,-66),(23,-67),(23,-47),(19,-47),(17,-51)],WD[5]),([(19,-64),(24,-65),(27,-63),(24,-48),(21,-47)],WD[3])]
    for shape,col in polys:poly(shape,col)
    line([(19,-61),(22,-62)],WD[7]);line([(19,-57),(23,-58)],WD[6]);line([(19,-52),(23,-53)],WD[6])
    poly([(72,-43),(75,-45),(80,-45),(83,-42),(83,-41),(72,-40)],A[7]);line([(75,-43),(78,-43)],WD[3])
    line([(92,-53),(93,-54),(95,-53),(95,-51)],WD[6])
    poly([(91,-50),(94,-50),(96,-47),(99,-41),(97,-38),(95,-40),(93,-38),(91,-45)],Q[3]);line([(92,-48),(94,-45),(94,-42)],Q[5])
    # A real board takes the bentpan sign that full() places above the central doorway; two pin heads and shading
    # extend onto the wall so that it reads as a plaque rather than an interface element.
    poly([(124,-76),(133,-81),(154,-79),(157,-75),(156,-61),(151,-59),(123,-63)],WD[2]);line([(124,-75),(132,-79),(150,-78)],J[6],2)
    for u,z in [(123,-67),(156,-64)]:stud(u,z)
    # The feet receive the remaining weak pink light, between the wicket and threshold.
    line([(41,-7),(57,-8),(79,-9)],mix(J[6],A[6],.45),2)
    # Ferns belong to the old wet lip, not an ornamental fringe.
    for u,z,s,side in [(287,-87,13,1),(282,-91,8,-1),(28,-93,10,-1),(303,4,12,1)]:
        for j in range(3):
            tip=(u+side*(s*.4+j*1.4),z-s*(.47+.21*j))
            leaf=cv((u,z),((u+side*2,z-s*.34),(tip[0]-side*2,tip[1]+1),tip))
            line(leaf,J[4+j%2],2);line(leaf[8:17],J[6])
    im.alpha_composite(canvas,(x-ox,b-oy))

def shipping_horizon(im):
    # One harbour at the top of the climb: land, a single loading crane, its scow, and open water.
    # The dark values are always softer than the observation platform; the hook has clear sky around it.
    d=ImageDraw.Draw(im)
    h=tones('827e94','dfc0bc',12);hull=tones('837e91','dfbdb1',12)
    pier=bez((628,203),((641,200),(648,195),(659,195)),((677,194),(688,197),(698,198)),((708,199),(712,201),(718,203)))
    pt(d,pier+[(707,206),(685,207),(659,205),(640,206)],h[7]);line(d,[(641,205),(663,204),(689,205),(708,204)],h[8],2)
    # Low shed under the hoist, one door clearly set back from its sunlit roof.
    p=bez((646,195),((649,189),(656,185),(664,185)),((670,185),(673,190),(676,194)))
    pt(d,p+[(676,199),(646,199)],h[4]);line(d,p[4:25],h[7],2);pt(d,[(653,197),(653,191),(658,190),(660,191),(660,198)],h[2])
    # Open crane boom and the few struts needed for its load, with a continuous hoisting cable.
    line(d,[(681,197),(686,167),(691,163),(692,196)],h[3],4)
    jib=bez((686,168),((700,159),(716,152),(737,154)))
    line(d,jib,h[2],4);line(d,[(x,y-2)for x,y in jib[:15]],h[6],2)
    line(d,[(692,177),(714,161),(735,156)],h[4],2)
    line(d,[(736,155),(736,181),(739,183),(742,179)],h[2],1)
    pt(d,[(676,196),(697,195),(701,199),(677,200)],h[3])
    # Jetty and shore make a single continuous silhouette. Piles remain visible only in open water.
    line(d,[(666,199),(696,200),(717,209),(733,210)],h[4],3)
    for x,y in [(677,199),(695,201),(714,208)]:
        line(d,[(x,y),(x,y+6)],h[4],2);line(d,[(x,y+7),(x+1,y+10)],h[7],1)
    # One long garbage scow, left stern, raised right bow. The uneven deck load reads at 1×.
    X,Y=755,221
    base=bez((X-61,Y-4),((X-40,Y-1),(X+15,Y-1),(X+40,Y-3)),((X+51,Y-4),(X+55,Y-8),(X+62,Y-9)))
    belly=bez((X+62,Y-9),((X+55,Y+1),(X+49,Y+7),(X+42,Y+8)),((X+12,Y+11),(X-32,Y+10),(X-50,Y+7)),((X-55,Y+5),(X-58,Y+1),(X-61,Y-4)))
    for j,(cx,ww) in enumerate([(X-30,49),(X+6,54),(X+36,33)]):
        ys=Y+10+j;pt(d,[(cx-ww*.7,ys),(cx-ww*.2,ys-1),(cx+ww*.65,ys-1),(cx+ww*.44,ys+2),(cx-ww*.52,ys+2)],h[5+j])
    # Windowed wheel cabin at stern; the cabin's opening and the raised bow make direction unmistakable.
    pt(d,[(X-49,Y-4),(X-47,Y-16),(X-43,Y-19),(X-27,Y-19),(X-22,Y-15),(X-22,Y-2)],hull[5])
    pt(d,[(X-51,Y-17),(X-47,Y-21),(X-27,Y-22),(X-21,Y-19),(X-19,Y-17)],hull[3])
    for xx,yy,v in [(X-44,Y-15,3),(X-37,Y-15,4),(X-29,Y-15,4)]:
        d.rectangle((xx,yy,xx+v,yy+4),fill=hull[2]);line(d,[(xx,yy+4),(xx+v,yy+4)],hull[7])
    line(d,[(X-45,Y-21),(X-46,Y-26),(X-49,Y-26)],h[3],2)
    load=[(-16,-5,12,10),(-4,-4,17,13),(12,-4,14,8),(24,-5,5,6)]
    for dx,dy,w,z in load:
        x,y=X+dx,Y+dy;pt(d,[(x,y),(x+1,y-z+3),(x+4,y-z),(x+w-3,y-z+1),(x+w,y-3),(x+w-1,y)],hull[5 if dx>0 else 4])
        line(d,[(x+4,y-z),(x+w-4,y-z+1)],hull[7])
    pt(d,base+belly,hull[2]);line(d,base,hull[6],2)
    low=bez((X-51,Y+5),((X-25,Y+10),(X+20,Y+8),(X+42,Y+6)))
    line(d,low,hull[4],2)
    for xx0,yy0,w0 in [(X-42,Y+12,23),(X-10,Y+13,32),(X+13,Y+10,20)]:line(d,[(xx0,yy0),(xx0+w0*.6,yy0+1),(xx0+w0,yy0)],h[7])
    # Mooring line droops from the jetty to the stern, visibly tying the vessel to this specific point.
    vine(d,(712,207),[((710,213),(706,218),(700,218))],1,h[3])


def full():
    ls=backgrounds(); im=ls['main'];d=ImageDraw.Draw(im)
    for i,(x,h,r,rise,lean,tilt,age) in enumerate([(40,188,80,45,-8,-8,1),(87,77,34,19,7,5,0),(287,132,58,41,9,-6,0),(365,74,48,20,-8,4,2),(560,118,81,22,20,-9,2),(724,60,25,16,4,5,1),(882,65,27,19,-3,-3,0),(1490,105,52,33,8,-7,2),(2360,114,77,33,-12,-7,2),(2460,158,57,46,13,9,0)]):
        stamp(im,P,x,gy(x)+4,h,r,rise,lean,tilt,age,.025,471+i)
    for xx,s in ((492,.38),(668,.80),(795,.69),(1471,.76),(2413,1.5)): discarded(d,xx,gy(xx)+2,s)
    packing(d,682,gy(682));packing(d,806,gy(806));bell(im);roots_on_bell(im);stairs(d);saddle(im);stoppers(d);platform_return(im)
    for x,w,h,k in buildings:
        town(im,x,w,h,k);recovered(im,x,w,h,k)
    dial_pan(d,1120,base(1120,"scale"));emblem(d,1259,711);throat(im);well_steps(im);peatsoil(im);stitches(im);orchard(im)
    # Narrow foreground only at intermittent wetland and quay edges.
    fringe(ls['front']);foreground_leaf(ls['front'])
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

