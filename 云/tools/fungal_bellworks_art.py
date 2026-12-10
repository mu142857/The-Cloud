"""《云》倾钟埠。废货翻料钟的翻边、破口与彩色菌褶相互穿插。
2026-12-07 质感精修。花潮重画。水中整簇菌洲与岸上步道分开。旧船厂的地磅从右侧推车上秤，中央复验，左边领票。
左上天光，花潮品红 / 墨绿。七层依次为天空、菌海、旧泊位、堆场、对岸菌丛、可爬的票秤镇与钟、近水草。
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
def west_lug_outline():
    # Must work while --design runs, before the paint helpers are declared.
    base=F.cubic((1669,714),((1664,680),(1688,643),(1711,630)),((1753,604),(1788,602),(1819,553)))+[(1840,514),(1884,383),(1880,290)]
    # The outer casing tore away from the cast eye. A short petal of steel rolled back on itself to the left.
    fold=F.cubic((1853,248),
        ((1852,243),(1856,236),(1861,232)),
        ((1867,227),(1869,220),(1876,217)),
        ((1880,215),(1887,214),(1891,217)),
        ((1895,220),(1893,223),(1891,225)),
        ((1895,226),(1899,224),(1901,224)),
        ((1905,225),(1907,230),(1913,230)),
        ((1924,230),(1927,218),(1930,205)),
        ((1934,188),(1934,166),(1945,150)),
        ((1952,139),(1960,131),(1969,126)),
        ((1977,122),(1982,118),(1992,120)),
        ((2003,121),(2010,131),(2012,141)),
        ((2014,151),(2008,157),(2012,165)),
        ((2014,170),(2019,173),(2025,176)))
    return base+fold

def dress_west_lug(sheet,x0,y0,shape):
    # Finish the annulus on the casting itself. The original through-hole remains open to the moving inlet.
    d=ImageDraw.Draw(sheet)
    iron=tones('283542','9cb4a4',11);cu=tones('443244','d0a392',11)
    def local(points):return [(x-x0,y-y0) for x,y in points]
    def stroke(p,c,n=1):line(d,local(p),c,n)
    def fill(p,c):pt(d,local(p),c)
    def arc(x,y,a,b,rx,ry):
        return [(x+rx*math.cos(t),y+ry*math.sin(t)) for t in np.linspace(a,b,91)]
    outline=west_lug_outline()[6:]
    # Narrow changing thickness: lit edge, dark undercut then reflected blue-grey of the flange.
    shoulder=bez((1912,232),((1926,234),(1932,213),(1935,196)),
                ((1938,175),(1943,156),(1956,142)),((1965,133),(1978,125),(1988,124)))
    stroke(shoulder,iron[3],6);stroke(shoulder[:44],iron[6],2)
    stroke([(a+1,b+2) for a,b in outline[132:204]],iron[8],2)
    stroke([(a,b+3) for a,b in outline[164:195]],cu[8])
    stroke([(a-2,b+1) for a,b in outline[207:238]],iron[3],3)
    # A tongue of steel crosses the broken fold and turns down again on the inboard side.
    trace=bez((1854,247),((1862,241),(1863,226),(1878,220)),
              ((1886,216),(1893,222),(1886,228)),((1880,231),(1879,224),(1885,224)))
    fill(trace[:40]+[(1895,230),(1902,235),(1888,238),(1874,242),(1862,247)],iron[4])
    stroke(trace,iron[2],5);stroke(trace[:37],cu[6],3)
    stroke([(x,y-1) for x,y in trace[7:29]],cu[8],1);stroke(trace[37:51],iron[6],2)
    seam=bez((1871,240),((1879,235),(1889,229),(1894,230)),((1904,232),(1906,237),(1919,235)))
    stroke(seam,iron[3],4);stroke(seam[:32],iron[6],2)
    stroke([(1893,226),(1900,226),(1905,230),(1912,231)],cu[5],2)
    stroke([(1873,238),(1874,242),(1869,247)],cu[4],2)
    # The loose bronze liner slipped down and right. Only the top and left shoulders catch sky light.
    for t0,t1,rx,ry,c,n in [(0,math.tau,20,22,iron[3],6),
            (2.02,5.34,22,23,iron[7],3),(-.89,1.63,20,22,iron[2],3),
            (0,math.tau,17,19,cu[4],5),(2.33,4.8,18,19,cu[7],3),
            (3.49,4.3,18,19,cu[9],1),(4.88,5.64,17,19,cu[6],2),
            (-.25,1.87,17,18,cu[5],3),(0,math.tau,14,15,iron[1],3),
            (1.12,2.64,14,15,iron[5],2)]:
        stroke(arc(1987,153,t0,t1,rx,ry),c,n)
    # Keyway worn on the lower-left cheek. Its short flat bottom distinguishes it from a painted ring.
    fill([(1968,160),(1974,157),(1976,161),(1971,165),(1968,164)],iron[1])
    stroke([(1968,161),(1968,164),(1971,165),(1976,162)],cu[7])
    stroke([(1994,134),(1997,138),(1996,141)],iron[2],2)
    # Water follows gravity, not the slant of the bell. One large stain divides around the old weld.
    bleed=bez((1972,169),((1975,177),(1974,180),(1973,186)),
              ((1972,191),(1971,198),(1974,202)))
    stain=bez((1984,174),((1981,178),(1978,181),(1978,185)),
              ((1977,191),(1975,199),(1974,202)))
    fill(bleed+stain[::-1],cu[4]);stroke(bleed[1:30],cu[6],2)
    stroke([(1985,175),(1983,179),(1983,188),(1981,192)],cu[5],2)
    stroke([(1976,175),(1977,178),(1976,184)],cu[7])
    stroke([(1962,162),(1960,167),(1959,176)],iron[4],2)
    stroke([(1962,162),(1960,164),(1960,168)],iron[7])
    # Do not let the width of a stroke change transparency, including inside the bearing.
    sheet.putalpha(shape)


def bellpoly():
    lower=west_lug_outline()
    # 样稿的几何图在文件底部定义前也可单独生成。
    arc=F.cubic((2040,183),((2060,180),(2083,181),(2112,164)),((2125,155),(2137,126),(2149,118)),((2157,111),(2166,111),(2173,116)),((2180,120),(2180,132),(2179,140)),((2178,149),(2185,154),(2193,157)),((2205,162),(2210,170),(2220,173)),((2229,175),(2240,171),(2248,177)),((2257,187),(2248,198),(2241,205)),((2227,217),(2209,247),(2207,270)))
    return lower+arc+[(2223,395),(2254,460),(2287,496),(2261,516),(2213,503),(2170,557),(2117,571),(2087,612),(2026,617),(1996,648),(1919,664)]+F.cubic((1919,664),((1907,678),(1898,693),(1875,700)),((1853,706),(1812,709),(1790,718)),((1763,729),(1744,751),(1721,754)),((1691,758),(1670,737),(1669,714)))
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
def backgrounds():
    ls={k:blank(k) for k in speeds}
    sky=pearl_weather();d=ImageDraw.Draw(sky)
    ls['sky']=sky
    oldshore(ls['ridge'],'ridge',189,4,215)
    estuary_far(ls['far'])
    amber_grove(ls['far']);second_grove(ls['midfar'])
    m=ls['mid'];watermeadow(m);backstreet(m)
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

def bell(im):
    x0,y0=1660,93; ww,hh=650,685; shape=Image.new('L',(ww,hh))
    ext=[(x-x0,y-y0) for x,y in bellpoly()]
    def P2(p):return [(x-x0,y-y0) for x,y in p]
    s=ImageDraw.Draw(shape);pt(s,ext,255)
    for x,y,r in [(1987,153,13)]:circle(s,x-x0,y-y0,r,0)
    s.ellipse((2163-x0-6,136-y0-9,2163-x0+7,136-y0+8),fill=0)
    # Cracked lower lip and torn register open to sky through the shell.
    for h in [[(2118,449),(2138,417),(2150,409),(2145,444),(2127,470),(2112,486)],[(1963,434),(1969,422),(1978,437),(1974,451)]]:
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
        if x<1794 and y>652:continue
        p=[(x,y),(x+w*.33,y-3),(x+w,y-h),(x+w*.85,y+1),(x+w*.45,y+2),(x+w*.13,y+h*1.25)]
        pt(d,P2(p),metal[r.choice((3,4,5,6))] if i%4 else oxide[r.choice((2,3,4))])
        if i%4==0:line(d,P2([(x+w*.37,y),(x+w*.29,y+h+6),(x+w*.15,y+h*2+8)]),oxide[2],2)
    # Stamped Ministry seal: crescent surrounding two stacked ingots, chipped at the bottom.
    c=(2047-x0,318-y0);cx,cy=c;d.arc((cx-35,cy-35,cx+35,cy+35),211,500,fill=metal[7],width=5)
    for j in (0,12):pt(d,[(cx-14+j*.3,cy-7+j),(cx+16+j*.3,cy-17+j),(cx+11,cy-6+j),(cx-18,cy+4+j)],metal[7])
    # Armoured lower lip, its three nested arcs and the broken tooth leave an undercut against sky.
    profile=bellpoly();lip=profile[profile.index((2223,395)):];line(d,P2(lip),metal[1],16);line(d,P2([(x,y-12) for x,y in lip]),metal[6],5)
    for x,y in lip[1:10]+[lip[24],lip[43]]:bolt(d,x-x0,y-y0-8,3)
    # Rivet clusters along curved seams; no dashed lines used as an edge.
    for xx,yy in [(1937,318),(1978,268),(2081,415),(2020,533),(1856,606),(1908,522),(1993,204),(2176,320),(1794,680)]:
        for dx,dy in [(0,0),(11,-4),(3,10)]:bolt(d,xx+dx-x0,yy+dy-y0,2)
    clockwork_skin(sheet,x0,y0,shape);replace_lug_plate(sheet,x0,y0,shape);dress_west_lug(sheet,x0,y0,shape);broken_drum(sheet,x0,y0);im.alpha_composite(sheet,(x0,y0))
    d=ImageDraw.Draw(im)
    # The collapsed unloading bell rests in two cradles, with a visible throat below the torn rim.
    rocker(im,2045,616);rocker(im,2223,505)
    for i,(xx,yy,ht,rr) in enumerate([(2128,172,32,23),(2240,505,94,68)],2):
        stamp(im,P,xx,yy,ht,rr,round(rr*.49),-4+i,4-i,2 if i in (0,3) else 1,.045,763+i)
def stairs(d):
    for p in paths[6:-1]:
        pts=p['points']
        if p['kind']=='stairs':continue
        for (x,y),(u,v) in zip(pts,pts[1:]):
            if p['kind']=='ladder':
                for a in (-8,7):girder(d,(x+a,y+3),(u+a,v-8),4)
                for yy in range(round(v)-3,round(y),10):line(d,[(x-7,yy),(u+7,yy)],metal[6],3)
                for yy in ([] if x==1810 else range(round(v)+14,round(y),47)):
                    line(d,[(x+9,yy),(x+20,yy+3),(x+24,yy-5)],metal[2],3)
            else:
                girder(d,(x,y+5),(u,v+5),10)
                if u!=x:
                    n=max(1,int(max(abs(v-y)/4.3,abs(u-x)/19)))
                    for i in range(n):
                        a=i/n; b=(i+1)/n; xx=x+(u-x)*a;yy=y+(v-y)*a
                        line(d,[(xx,yy),(x+(u-x)*b,yy)],metal[7],2)
                    if abs(v-y)<90 and y not in (767,596,470) and not (y==172 and v==172) and (x,y)!=(2010,216):
                        for i in sorted(set([*range(0,n,3),n])):
                            a=i/n;xx=x+(u-x)*a; yy=y+(v-y)*a
                            line(d,[(xx,yy),(xx,yy-16)],metal[3],2)
                        line(d,[(x,y-16),(u,v-16)],metal[4],2)
    # The exit from the ladder is open. The folded strap takes the platform load back to the stile.
    corbel=bez((2015,248),((2024,238),(2035,229),(2058,225)),((2044,222),(2023,221),(2016,224)))
    pt(d,corbel,metal[2]);line(d,corbel[:20],metal[5],2)
    for xx in (2002,2017):
        strap=bez((xx-4,219),((xx-5,214),(xx,212),(xx+4,216)),((xx+6,219),(xx+3,225),(xx,226)))
        pt(d,strap,metal[2]);line(d,strap[:18],oxide[5],2);bolt(d,xx,220,2)
    line(d,[(2027,216),(2027,201),(2030,199),(2059,200)],metal[2],3)
    line(d,[(2027,203),(2030,199),(2047,199)],metal[6])
    line(d,[(2029,217),(2045,217),(2051,218)],oxide[5],2)
    for x in (2027,2058):bolt(d,x,222,2)

def shaft_gate(im):
    """淤泥里的侧入检修口。右门向墙外滑开，留出贯穿下唇的梯位。"""
    d=ImageDraw.Draw(im);iron=tones('182033','92aa95',12);cu=tones('362236','c38a74',10)
    # Quarter turn of rolled boiler plate, with a narrow gasket and a much deeper interior lip.
    def arc(x,y,rx,ry,lo,hi):
        return [(x+rx*math.cos(t),y+ry*math.sin(t))for t in np.linspace(lo,hi,70)]
    outer=bez((1552,784),((1555,740),(1567,716),(1598,714)),((1621,713),(1641,734),(1649,760)),((1650,771),(1643,779),(1638,783)))
    pt(d,outer+[(1608,788),(1560,785)],iron[2]);line(d,outer[:39],iron[7],4)
    line(d,[(x+2,y+3)for x,y in outer[3:37]],iron[5],2)
    inner=bez((1568,784),((1566,751),(1575,729),(1597,728)),((1615,728),(1624,750),(1621,773)),((1621,781),(1617,783),(1613,784)))
    pt(d,inner,iron[0]);line(d,inner[2:35],iron[4],4)
    line(d,[(x+3,y+1)for x,y in inner[7:23]],cu[6],2)
    for dx,sg in ((1587,-1),(1606,1)):
        wall=dx+sg*12
        v=bez((dx,788),((dx,770),(dx-sg,756),(dx,748)),((dx,745),(wall-sg*2,744),(wall,744)))
        line(d,[(wall,741),(wall,747)],iron[5],5);bolt(d,wall,744,2)
        line(d,v,iron[3],4);line(d,[(x-1,y)for x,y in v[:23]],iron[7])
    for i,y in enumerate((753,763,773,783)):
        line(d,[(1588,y),(1605,y)],iron[4],3);line(d,[(1589,y-1),(1602-i,y-1)],iron[7-i%2])
    # The open hatch rests against its own stop; the guide does not extend into the air.
    door=bez((1620,733),((1636,741),(1645,763),(1637,779)),((1631,781),(1626,782),(1618,782)))
    pt(d,door,iron[4]);line(d,door[:17],iron[6],2)
    line(d,[(1620,733),(1618,781)],iron[1],4);line(d,[(1622,741),(1621,776)],iron[6])
    for x,y in [(1564,751),(1574,728),(1611,723),(1633,759),(1627,776)]:bolt(d,x,y,2)
    toe=bez((1557,785),((1568,779),(1573,779),(1582,780)))
    line(d,toe,iron[4],5);line(d,toe[:16],iron[7])
    line(d,[(1611,782),(1624,781),(1633,782)],iron[6],3)

def mechanism_finish(im):
    d=ImageDraw.Draw(im);p=tones('112132','8ba98d',11);rust=tones('2e243b','c38170',10)
    # Wheel forks terminate at the bearing center. Character, ground and wheel contacts share the physical plane.
    for x in (1347,1385):
        line(d,[(x-6,739),(x-3,741),(x,746),(x+5,739)],p[1],4)
        line(d,[(x-5,738),(x,746),(x+4,739)],p[5],2)
        circle(d,x,746,2,rust[6]);line(d,[(x-3,753),(x,752),(x+3,753)],p[1],2)
    pt(d,[(1390,753),(1395,748),(1397,752)],rust[5]);line(d,[(1391,752),(1395,748)],rust[7])
    # Side service cover for the lever. The removable lip closes around the edge beside the central wicket.
    p0=bez((1250,654),((1270,658),(1289,660),(1291,675)),((1294,686),(1288,696),(1298,716)))
    p1=bez((1305,719),((1304,693),(1301,680),(1300,671)),((1295,656),(1260,640),(1250,654)))
    pt(d,p0+p1,p[3]);line(d,p0[4:26],p[6],2);line(d,p1[8:31],p[1],2)
    for x,y in [(1284,663),(1296,696)]:bolt(d,x,y,2)
    arch=bez((1223,663),((1239,641),(1264,646),(1274,656)),((1283,668),(1284,681),(1279,685)))
    pt(d,arch+[(1241,678)],p[3]);line(d,arch[:26],p[6],2)
    # The transom opens on the ticket hall; the top hinge keeps it out of the queue below.
    gap=bez((1228,664),((1238,650),(1256,651),(1265,657)),((1271,661),(1275,667),(1275,674)))
    pt(d,gap+[(1253,674),(1237,670)],p[1])
    glass=bez((1233,663),((1247,651),(1265,655),(1271,671)))
    pt(d,glass+[(1255,671),(1237,667)],p[4])
    pt(d,glass[:13]+[(1251,666),(1237,665)],rust[5])
    line(d,glass[2:12],rust[7]);line(d,[(1254,657),(1253,671)],p[1],2)
    line(d,[(1235,664),(1241,661),(1247,661)],rust[8])
    line(d,[(1228,665),(1243,670),(1266,674),(1276,674)],p[5],2)
    # Lever gland and torsion box. Small shadow under the two ends secures the rocking arm to the pan.
    line(d,[(1314,749),(1314,755),(1324,762),(1343,763)],rust[6],2)
    for x,y in ((1314,755),(1324,762)):
        circle(d,x,y,3,p[1]);circle(d,x-1,y-1,1,rust[7])
    # Narrow strip of polished metal underneath the pillar, interrupted where the load sits.
    line(d,[(1340,758),(1346,756),(1354,756)],p[5])


def discarded(d,x,y,s=1):
    # Compressed shipping rings with two unequal torn ends.
    w=round(s*52);h=round(s*29)
    d.arc((x-w,y-h,x+w,y+h//2),165,354,fill=metal[2],width=max(3,round(5*s)))
    d.arc((x-w,y-h-1,x+w,y+h//2-1),188,273,fill=metal[6],width=max(1,round(2*s)))
    # Torn seam curls back into the existing hoop. Its outer cheek lies on the local slope.
    u=x+w;v=gy(u);a=y-round(h*.34)
    curl=bez((u-3,a),((u,a+3),(u-3,v-3),(u+2,v-2)),
              ((u+5,v-1),(u+8,v-3),(u+6,v-5)))
    line(d,curl,metal[1],6);line(d,curl,oxide[3],3)
    line(d,curl[5:19],oxide[5]);line(d,curl[-8:],metal[5],2)
    bolt(d,x-w+5,y-5,2)
def rear_fork(d,b):
    # Negative spaces below the fork preserve a readable loading cradle through the haze.
    d.ellipse((373,180,382,191),fill=P.cloud)
    line(d,[(380,179),(375,181),(372,189)],b[6],2)
    line(d,[(349,200),(356,184),(361,190)],b[5],3)
    for x,y in [(357,198),(367,203),(379,214)]:circle(d,x,y,2,b[6])
    line(d,[(330,237),(340,216),(355,208),(381,204)],b[4],2)
    line(d,[(340,216),(349,223),(355,208),(363,218),(368,207)],b[5],2)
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
    for xx,yy,dirn in [(2240,505,1)]:
        for j in range(4):
            dx=(10+j*5)*dirn;dy=8+j*2
            curve(d,[(xx+j-3,yy-8),((xx+dirn*2,yy-1),(xx+dx*.5,yy+1),(xx+dx*.78,yy+dy*.54)),((xx+dx,yy+dy*.87),(xx+dx*1.14,yy+dy*.7),(xx+dx*1.2,yy+dy))],gr[3+j%3],max(1,4-j))
def packing(d,x,y):
    # Crushed crate rests against the hoop; its peeled strap is still attached to the buckle.
    pts=[(x-27,y-2),(x-24,y-15),(x-14,y-20),(x+1,y-18),(x+9,y-11),(x+5,y)]
    pt(d,pts,oxide[2]);line(d,pts[1:5],oxide[4],2)
    pt(d,[(x-20,y-13),(x-11,y-16),(x-8,y-6),(x-16,y-7)],oxide[3]);line(d,[(x-11,y-16),(x-4,y-4),(x+2,y-4)],metal[7],2)
    curve(d,[(x-3,y-13),((x+8,y-26),(x+15,y-17),(x+13,y-10)),((x+10,y-5),(x+20,y-7),(x+21,y-11))],oxide[4],2);bolt(d,x-7,y-11,2)
def public_scale(im):
    """一架街秤。货车两轮落在磅板，短臂在柱脚变向，封闭连杆上接扇表。"""
    d=ImageDraw.Draw(im)
    iron=tones('111d30','80aaa0',11);rim=tones('32243a','dc9a7a',11);iv=tones('6b545e','f7deab',12)
    def shape(points,group,v):
        left,top=np.floor(np.min(points,0)).astype(int);right,bottom=np.ceil(np.max(points,0)).astype(int)+1
        Y,X=np.mgrid[top:bottom,left:right]
        oilfill(im,int(left),int(top),points,v(X,Y),group)
    def hub(x,y,sz):
        circle(d,x,y,sz+1,iron[1]);circle(d,x,y,sz,rim[5]);circle(d,x-1,y-1,sz*.59,rim[7]);circle(d,x,y,max(1,sz*.3),iron[2])
    # Bearing recess. Its fixed cheeks stop below the moving bed and do not bridge the load pins.
    pit=bez((1325,758),((1344,756),(1388,758),(1404,759)),((1410,763),(1419,773),(1421,780)))
    pt(d,pit+[(1362,772),(1326,772)],iron[1])
    line(d,[(1333,761),(1353,761),(1388,763),(1402,763)],iron[3],2)
    # 挡块与称板分开。磅板只在两枚承压销上着力，右轮可由过桥板滚入。
    foot=bez((1296,773),((1300,767),(1307,765),(1314,765)),((1349,765),(1370,765),(1401,768)),((1412,769),(1422,773),(1429,781)))
    sole=[(x,gy(x)+round(1+1.2*math.cos(x/7))) for x in range(1429,1290,-1)]
    pt(d,foot+sole,iron[1]);line(d,foot[22:45],iron[5],2)
    line(d,[(x,y-1) for x,y in sole[8:48]],iron[3],2)
    for x in (1312,1349,1391):
        y=gy(x)
        pt(d,[(x-11,y+1),(x-6,y-5),(x+3,y-5),(x+9,y+1),(x+1,y+2)],iron[3])
        line(d,[(x-6,y-5),(x,y-5),(x+4,y-4)],iron[6]);hub(x,y-2,2)
    lever=[(1313,756),(1323,762),(1348,763),(1394,765)]
    line(d,lever,iron[1],6);line(d,lever,rim[5],3);hub(1325,762,3)
    for xx in (1347,1392):
        pt(d,[(xx-3,755),(xx+3,755),(xx+1,764),(xx-1,764)],iron[4])
    bed=bez((1330,753),((1339,752),(1377,753),(1399,753)),((1403,753),(1406,754),(1406,757)))
    pt(d,bed+[(1401,759),(1332,758),(1328,755)],iron[2]);line(d,bed[:22],iron[7],2)
    pt(d,[(1404,755),(1423,768),(1433,779),(1426,779),(1400,758)],iron[3]);line(d,[(1404,755),(1417,764),(1427,774)],iron[6],2)
    # 有槽的铸铁立柱。朝街的开缝让校秤人看见拉杆与下端摇臂。
    pillar=bez((1293,654),((1296,669),(1304,678),(1305,691)),((1307,710),(1306,731),(1304,751)),((1303,760),(1295,761),(1294,769)))
    ret=bez((1334,769),((1331,760),(1324,753),(1324,742)),((1323,725),(1322,693),(1326,677)),((1327,669),(1332,665),(1337,659)))
    shape(pillar+[(1317,771)]+ret,iron,lambda x,y:3.3+1.54*np.cos((x-1308)/4.)+.52*np.sin(y/18))
    line(d,pillar[9:46],iron[6],2);line(d,ret[14:30],iron[2],2)
    pt(d,[(1310,754),(1312,687),(1315,673),(1318,679),(1317,751),(1313,757)],iron[1])
    line(d,[(1314,753),(1315,706),(1315,661)],rim[7],2)
    for y in (686,728,749):
        pt(d,[(1305,y-3),(1324,y-2),(1323,y+3),(1305,y+2)],iron[3]);line(d,[(1306,y-2),(1313,y-2),(1321,y-1)],iron[6])
    hub(1314,756,3)
    # 表盘有一圈遮雨的旧铜罩和一圈陷进去的象牙色读数带。读数弧以针轴为圆心。
    x,y=1315,656
    def polar(t,r):return (x+math.cos(t)*r,y+math.sin(t)*r)
    def span(r,lo=-2.86,hi=-.28):return [polar(t,r)for t in np.linspace(lo,hi,112)]
    def sector(rad,end,a=-2.86,b=-.28):return span(rad,a,b)+span(end,a,b)[::-1]
    hood=span(59,-3.00,-.14)+bez((1373,648),((1378,658),(1354,658),(1336,667)),((1324,674),(1301,676),(1292,665)),((1274,657),(1261,652),(1257,647)))
    shape(hood,iron,lambda u,v:3.3+.83*np.sin(u*.09)+.69*np.sin(v*.23))
    line(d,span(59,-2.92,-1.45),iron[7],3);line(d,span(57,-2.45,-.23),iron[2],4)
    shape(sector(54,8,-2.91,-.23),rim,lambda u,v:4.8+1.7*np.cos((u-1291)/19)+.65*np.sin(v*.26))
    line(d,span(53,-2.72,-1.55),rim[9],2)
    pt(d,sector(49,4),iron[1])
    shape(sector(45,6),iv,lambda u,v:6.1+.95*np.sin(u*.16+v*.055)+.48*np.sin(v*.15)-np.maximum(0,np.hypot(u-x,v-y)-39)*.47)
    pt(d,sector(15,2),rim[4]);line(d,span(44),iv[2],2)
    line(d,span(31,-2.52,-.6),iv[4]);line(d,span(42,-.86,-.37),rim[6],3)
    for i,t in enumerate(np.linspace(-2.72,-.42,17)):
        line(d,[polar(t,41),polar(t,34 if i%4==0 else 38)],iron[2 if i%4==0 else 4],2 if not i%4 else 1)
    pt(d,[polar(-1.93,40),polar(-1.62,7),polar(-1.93,-8),polar(-2.3,7)],oxide[3])
    line(d,[polar(-1.93,39),polar(-1.94,8)],oxide[5]);hub(x,y,6)
    for side in (-1,1):
        hub(x+side*49,y-8,2)
    # Short two-wheel trolley under the awning. A single tied bale leaves open daylight around the handles.
    line(d,[(1383,732),(1395,730),(1403,714),(1411,713)],iron[1],4)
    line(d,[(1397,725),(1403,714),(1409,713)],iron[7],1)
    for u in (1347,1385):
        circle(d,u,746,7,iron[1]);circle(d,u,746,5,rim[5]);circle(d,u,746,3,iron[2]);circle(d,u,746,1,iron[7])
    pt(d,[(1337,733),(1393,732),(1397,735),(1392,740),(1342,740),(1337,738)],iron[2]);line(d,[(1338,734),(1358,735),(1392,733)],iron[7],2)
    bale=bez((1344,733),((1340,729),(1344,719),(1344,714)),((1349,709),(1352,711),(1356,708)),((1363,706),(1368,710),(1374,709)),((1383,707),(1388,714),(1388,722)),((1388,728),(1385,730),(1385,733)))
    shape(bale,rim,lambda u,v:5.2+1.45*np.sin(v*.7+.3*np.cos(u*.36))-.07*(u-1360)-.05*(v-714))
    line(d,bale[16:43],rim[8],2)
    for u in (1353,1376):
        v=bez((u,710),((u-2,716),(u+2,724),(u,734)))
        line(d,v,iron[2],4);line(d,[(xx-1,yy)for xx,yy in v],iron[6],1)
    line(d,[(1332,753),(1335,747),(1338,752)],iron[4],3)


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
    for xx,yy in [(2222,172)]:
        girder(d,(xx,yy+4),(xx+2,yy-9),5);bolt(d,xx+1,yy-7,2)
    pt(d,[(2165,172),(2182,171),(2184,173),(2173,174),(2165,174)],metal[8])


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
    if kind=='bunk':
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
    if kind=='barrel':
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
def tuber(im,x,y,r,fog,seed):
    """宽板根沿柄身的受光带从上向下张开，带一段凹进去的湿阴和厚实的趾面。"""
    d=ImageDraw.Draw(im);a,g,b=P.ramps(fog);rr=Random(seed);R=max(11,r*.47);H0=max(10,min(43,r*.52))
    for n,(sg,u,span,h) in enumerate([(-1,-.17,1.,.92),(1,.15,.84,.7),(-1,-.07,.62,1.10),(1,.05,.44,.56)]):
        w=R*span;hh=H0*h*rr.uniform(.79,1.08);xx=x+u*R;ey=y-rr.randrange(0,3)
        def t(f,z):return xx+sg*w*f,ey-hh*z
        flank=bez(t(0,1), (t(.08,.73),t(.15,.39),t(.37,.23)),(t(.52,.11),t(.83,.16),t(1,0)))
        curl=bez(t(1,0),(t(.76,.02),t(.58,-.025),t(.38,.02)),(t(-.08,.02),t(-.18,.22),t(-.07,.55)),(t(-.02,.72),t(-.02,.85),t(0,1)))
        pt(d,flank+curl,g[2 if n%2 else 1])
        pocket=bez(t(-.03,.78),(t(.12,.28),t(.21,.13),t(.68,.075)))
        pt(d,flank[4:34]+pocket[::-1],g[4 if sg<0 else 3]);line(d,flank[7:25],g[5 if sg<0 else 4],max(1,int(w*.056)))
        line(d,pocket[6:17],b[2],max(1,int(w*.075)))
        if n==0:
            p=bez(t(.12,.18),(t(.27,.44),t(.31,.38),t(.44,.24)))
            line(d,p,g[4],2)
            for v in (7,11,16):
                a0,b0=p[v];line(d,[(a0,b0),(a0-2,b0-2)],g[5])

def foot_fan(im,x,y,scale,seed):
    """在主层的坡面上逐株安放，再用三角形以外的暗边把根接回泥炭。"""
    r=Random(seed);d=ImageDraw.Draw(im)
    for j in range(3):
        ax=x+(-13,7,17)[j];ay=gy(ax)+2
        body=Image.new('RGBA',(156,98))
        if j==0:F.stone(body,P,74,86,round(31*scale),round(12*scale),.012,seed+23)
        F.thicket(body,P,74,86,round((29 if j!=2 else 19)*scale),int(scale*(r.choice((19,26,14,12)) if j!=1 else 17)),seed+27*j,.01)
        im.alpha_composite(body,(ax-74,ay-86))
        if j in (0,2):
            rx=ax+r.randint(-9,9);rad=round(r.randint(6,13)*scale);h=round(r.randint(17,30)*scale)
            stamp(im,P,rx,gy(rx)+1,h,rad,round(rad*.6),r.choice((-2,1,3)),1,1,.02,2012+rx)
    for n in range(6):
        u=r.randint(-24,22)+x;y0=gy(u)+1
        line(d,[(u-4,y0+2),(u,y0),(u+2,y0+1)],gr[r.choice((2,3,4))],2)

def wetroad(im):
    # A narrow surface shows the walking route; beneath it the cool peat contains old layers of stems.
    d=ImageDraw.Draw(im);r=Random(8842);a=np.asarray(im).copy()
    Y,X=np.mgrid[690:H,:W];depth=Y-np.array([gy(j) for j in range(W)])
    v=noise2(W,H-690,46,8,798)+.52*noise2(W,H-690,17,3,799)
    w=np.sin(X*.046-.07*depth)+.67*np.sin(.19*X+.035*depth)
    s=depth+w+v
    shade=1.1+.63*v+.31*w-1.22*np.clip(depth/48,0,1)+.8*(s<13)+.68*(np.abs(s-24)<1.35)
    peat=fd_stops(['131127','1a1730','242038','30283d','433647','594759'],10)
    colors=peat[np.clip(np.rint(shade*1.78),0,9).astype(int)]
    # Shift most of the exposed soil into shadow, but preserve embedded stones and a narrow walking lip.
    region=(depth>6)&(a[690:,:,3]>0)
    a[690:,:,:3][region]=colors[region];im.paste(Image.fromarray(a))
    # Fast roots have a broad wet shoulder, followed by the narrow disappearing tips of old rhizomes.
    for x in range(7,W,28):
        x+=r.randint(-9,12);y=gy(x);k=r.choice((-1,1));end=r.randint(12,37)
        x1=x+k*r.randint(14,41);p=bez((x,y+6),((x+k*11,y+8),(x1-k*19,y+end-2),(x1,y+end)))
        q=bez((x1,y+end),((x1-k*23,y+end-1),(x+k*5,y+11),(x-3*k,y+7)))
        pt(d,p+q,bk[1]);line(d,p[1:13],bk[2],1)
        if x%3==0:
            line(d,bez(p[7],((x+k*6,y+14),(x+k*5,y+21),(x+k*12,y+24))),gr[1],2)
    # Banks occur in clusters. Where people work the ground under the door stays open.
    for x,sz in [(17,.78),(69,1.08),(116,.88),(257,.84),(312,.95),(414,1.08),(572,.99),(644,1.08),(762,.82),(859,.81),(901,.82),(1117,.77),(1448,1.07),(1510,.91),(1663,.84),(1710,.78),(1923,.89),(2076,.78),(2283,1.18),(2382,1.0),(2451,.84),(2544,.8)]:
        foot_fan(im,x,gy(x),sz,900+x)
    for x,rad in ((641,20),(904,24),(1490,52),(2360,77),(2460,57)):
        tuber(im,x,gy(x)+2,rad,.015,x)
    for x,span in ((2396,45),(2341,20),(2455,17)):
        y=gy(x);pad=Image.new('RGBA',(140,65));F.thicket(pad,P,68,60,span,18,x,.025)
        im.alpha_composite(pad,(x-68,y-59))
    # Broken clasp of a barrel hoop, caught below two wet roots. Only the outer return still reflects the sky.
    x=2413;y=gy(x)-29
    line(d,bez((x-25,y+1),((x-12,y-9),(x+12,y-10),(x+25,y-7))),metal[3],4)
    line(d,[(x+5,y-8),(x+13,y-7),(x+16,y-4)],oxide[3],3)
    for x,side in ((2348,1),(2403,-1)):
        y=gy(x);v=bez((x-9*side,y-16),((x+side*8,y-13),(x+side*11,y-3),(x+side*22,y+1)))
        line(d,v,gr[1],6);line(d,[(u,w-1)for u,w in v[1:17]],gr[4],2)


def bloom_islet(dst, cx, level, grove, radius, fog, seed, limit, lush=True):
    """同一株从冠到根画进局部画布；水面只反射这块洲，边缘保留真实透明。"""
    # Keep the local frame wider than the complete plant, including a waterfall of hanging spore sacs.
    x0=230;y=247;rg=Random(seed);pix=Image.new('RGBA',(460,y+1));d=ImageDraw.Draw(pix)
    a,b,c=P.ramps(fog);left=radius;right=int(radius*rg.uniform(.71,1.08))
    top=[]
    for j in range(-left,right+1):
        t=(j+left)/(left+right);v=math.sin(math.pi*t)**.67
        top.append((x0+j,y-round(v*(6+math.sin(.19*j)+math.sin(.37*j-.4)+1.5*math.sin(.07*j+seed)))))
    pt(d,top+[(x0+right-3,y),(x0-left+2,y)],b[2]);line(d,top[9:len(top)//2],b[4],2)
    for dx,hh,rr,lift,sway,sl,age,sid in grove:
        stamp(pix,P,x0+dx,y-2,hh,rr,lift,sway,sl,age,fog,sid)
    for dx,hh,rr,*_ in grove:
        if hh>=57:tuber(pix,x0+dx,y-2,rr,fog,seed+hh)
    for j,fract in enumerate((-.65,.42,.06,-.33,.82)):
        span=left if fract<0 else right;u=x0+int(fract*span)
        if j in [0,1,4]:F.stone(pix,P,u,y-1,max(7,round(radius*(.42 if j==0 else .35))),rg.randint(6,14),fog,seed+j)
        F.thicket(pix,P,u,y-1,max(12,int(radius*.45)),rg.randint(9,21) if lush else rg.randint(5,14),seed+24*j,fog)
    if lush:
        for j in range(rg.randint(3,5)):
            away=rg.choice((-1,1));span=left if away<0 else right;u=x0+int(away*span*rg.uniform(.12,.85))
            r=rg.randint(4,12)
            stamp(pix,P,u,y-3,rg.randint(14,29),r,round(r*.55),away*rg.randint(0,5),-1,j%3,fog,seed+204+j)
    # Small shore stones anchor the foliage but do not straighten the whole lip.
    for i in range(5):
        x=round(x0-left+(left+right)*(.09+i*.195)+rg.randint(-2,2))
        F.stone(pix,P,x,y,rg.randint(6,14),rg.randint(3,6),fog,i+seed+784)
    if not lush:
        # The foot of a small island narrows to a wet toe. Include it in its own reflection.
        last=int(np.flatnonzero(np.asarray(pix)[y-5:y+1,:,3].any(0))[-1])
        lip=bez((last-6,y-2),((last-1,y-6),(last+1,y-3),(last+3,y-2)),
                ((last+4,y-1),(last+6,y-1),(last+8,y)))
        pt(d,lip+[(last-8,y)],b[2]);line(d,lip[4:17],b[4])
        line(d,[(last-6,y),(last,y),(last+4,y-1)],b[1])
    reflection=np.zeros((limit,460,4),np.uint8);source=np.asarray(pix)
    for j in range(limit):
        xp=round(math.sin(.79*j)+math.sin(.14*j)*1.8+rg.uniform(-.11,.11)*j)
        shifted=np.roll(source[y-j-1],xp,axis=0);valid=shifted[:,3]==255
        if j>28:
            valid &= (np.roll(valid,-1)|np.roll(valid,1))
            valid &= (np.cos(j*.71+np.arange(460)/21)+.44*np.sin(np.arange(460)/9)>-.56+.7*((j-28)/42))
        v=round((.23+.41*min(1.,j/limit)+fog*.25)*12)/12
        reflection[j,valid,:3]=oklab_to_srgb(F.srgb_to_oklab(shifted[valid,:3])*(1-v)+to_lab(P.lake)*v)
        reflection[j,valid,3]=255
        for i in range(rg.choice((0,0,1,2,3))):
            t=rg.randrange(x0-left-3,x0+right+3);reflection[j,t:t+rg.randrange(5,24)]=0
    dst.alpha_composite(Image.fromarray(reflection),(cx-x0,level+1))
    dst.alpha_composite(pix,(cx-x0,level-y))

def amber_grove(far):
    # 山脊以下由五团远林接住天空。高处向右望仍然是开阔的装卸泊位。
    a=np.asarray(far).copy();Y,X=np.mgrid[:far.height,:far.width]
    m=(Y>186)&(X<554)&(a[:,:,3]>0)
    fade=np.clip((550-X)/204,0,1)**2*np.clip((282-Y)/57,0,1)
    farair=F.mix(P.air,P.cloud,.25)
    a[m,:3]=oklab_to_srgb(F.srgb_to_oklab(a[m,:3])*(1-.72*fade[m,None])+to_lab(farair)*(.72*fade[m,None]))
    far.paste(Image.fromarray(a))
    d=ImageDraw.Draw(far);r=Random(3459)
    # Some tapered stems emerge through other crowns; the old hoist remains visible in the one open inlet.
    for i,(x,h,rad,lean,fog) in enumerate([(-10,57,39,4,.80),(29,93,39,-9,.84),(76,62,39,6,.79),(100,29,20,-3,.78),(131,53,28,3,.82),(160,21,11,-2,.87),(182,23,12,4,.87),(227,53,28,11,.77),(251,40,22,-5,.74),(279,80,33,-7,.82),(306,46,25,0,.77),(406,57,32,3,.76),(433,90,41,10,.8),(466,42,24,1,.86),(511,36,22,6,.83)]):
        stamp(far,P,x,242,h,rad,round(rad*r.uniform(.37,.72)),lean,-2 if lean<0 else 3,(i%5)%3,fog,1720+i)
    for x1,x2 in ((-10,306),(390,468),(490,533)):
        for x in range(x1,x2,18):
            F.thicket(far,P,x,245,36,r.randint(9,19),641+x,.63)
        lip=bez((x1-15,246),((x1+13,239),((x1+x2)*.52,238),(x2,243)),((x2+18,245),(x2+15,247),(x2-9,248)))
        pt(d,lip+[(x1+6,248)],F.mix(gr[5],P.air,.67))
    sunken_capstan(far)

def second_grove(im):
    """将疏林放在旧堤之后。堤下有光，再往前是两组不同高度的根洲。"""
    # Relative to the lower path the back water sits at y=117. It opens along the whole width, even between islands.
    sea=357;w,h=im.size
    yy,xx=np.mgrid[sea:h,:w];rip=noise2(w,h-sea,56,2.6,227);glint=np.exp(-((xx-165)/69)**2)
    u=(yy-sea)/82-.046*rip-.13*glint
    ramp=np.array([F.mix(P.air,P.lake,i/18) for i in range(19)])
    water=Image.fromarray(np.uint8(ramp[np.rint(np.clip(u,0,1)*18).astype(int)]))
    im.paste(water,(0,sea))
    # Reflection bands where the sky opens between the drum and the stair.
    dr=ImageDraw.Draw(im);rg=Random(768)
    for j in range(26):
        x=round(rg.gauss(825,31));y=rg.randint(367,423)
        ell=rg.randint(3,19);col=tuple(ramp[max(0,round((y-sea)/82*18)-rg.choice([1,2,3]))])
        line(dr,[(x-ell,y),(x,y),(x+ell//2,y)],col)
    for i,(x,y,H0,R,z) in enumerate([(0,359,53,33,.64),(58,359,77,37,.67),(114,358,59,27,.62),(161,360,25,14,.67),(195,360,31,19,.71),(239,358,56,29,.65),(280,361,58,30,.64),(369,359,77,46,.66),(406,358,49,27,.63),(475,358,99,50,.64),(551,360,72,47,.65),(661,359,52,32,.65),(707,359,86,37,.69),(765,360,49,29,.72),(965,359,64,29,.67),(1216,358,59,31,.71)]):
        stamp(im,P,x,y,H0,R,round(R*(.38+.13*(i%3))),(-4,1,7)[i%3],(1,-4,2)[i%3],i%3,z,3312+i)
    for j in range(0,768,20):
        if 293<j<344 or 557<j<616:continue
        F.thicket(im,P,j,360,37,12+round(6*math.cos(j/32)),j+319,.55)
    # Each bank and its reflection now sit directly on this water, without a horizontal crop.
    developed_midfar(im)
    for i,(cx,base,rad,ht,b,lean,age) in enumerate([(58,378,32,62,33,-5,2),(152,372,27,43,22,-5,0),(264,383,36,53,27,2,1),(389,378,47,106,58,9,1),(539,374,39,73,41,-3,0),(632,380,38,99,51,8,2),(749,370,29,53,29,7,1),(967,377,27,53,25,6,1),(1184,372,38,78,41,-6,2)]):
        bloom_islet(im,cx,base,[(0,ht,b,int(.55*b),lean,2,age,1142+i)],rad,.45+i%3*.035,1229+i,43,False)

def watermeadow(im):
    # The lower walk winds in front of a flooded shelf of pink crowns. Keep the tall plants independent from the hero.
    w,h=im.size;start=519
    yy,xx=np.mgrid[start:h,:w]
    def wetfield(scale,high,seed):
        return np.pad(noise2(w,h-542,scale,high,seed),((23,0),(0,0)),mode='edge')
    u=(yy-542+13)/80+.077*wetfield(38,3,743)-.055*np.cos(xx/51)
    u-=.19*np.exp(-((xx-195)/57)**2)
    # A mirrored haze at the reeds. Near the bell the facing water continues the back pool's reflected colour.
    m=np.clip((xx-955)/121,0,1)
    u=u*(1-m)+m*(.795+.095*np.sin((yy-535)/16.)+.05*noise2(w,h-start,54,3,1659))
    ramp=np.array([F.mix(P.air,P.lake,i/19)for i in range(20)])
    array=np.zeros((h-start,w,4),np.uint8);array[:,:,:3]=ramp[np.rint(np.clip(u,0,1)*19).astype(int)];array[:,:,3]=255
    # Stagger the meeting of the two sheets of water. The back water shows through gaps in the front.
    surf=29+4*wetfield(39,2,159)+2*np.sin(xx/29)-25*np.exp(-((xx-1360)/87)**4)
    array[(yy-start)<np.maximum(0,surf[0:1])]=0
    im.alpha_composite(Image.fromarray(array),(0,start))
    groups=[
       (42,551,57,[(0,203,97,64,-13,-9,1,806),(50,84,32,23,6,4,0,447)]),
       (299,556,61,[(0,155,92,48,15,-7,1,473),(-49,53,21,13,-3,2,0,519)]),
       (433,546,31,[(0,77,42,16,5,2,2,667)]),
       (541,562,60,[(0,184,79,57,-14,9,1,1028),(42,61,29,23,5,4,0,466)]),
       (748,551,43,[(0,112,55,32,8,-6,0,522),(-45,48,22,9,-1,1,1,721)]),
       (1064,544,42,[(0,90,49,32,11,-7,2,811),(-27,37,20,11,-5,-2,1,659)]),
       (1363,528,38,[(0,91,48,31,4,-5,1,618)]),
       (1510,555,63,[(0,152,75,49,7,-4,1,806),(57,84,37,26,4,-2,0,904)]),
       (1699,562,55,[(0,102,50,33,-4,1,2,447)])]
    for i,(cx,y,rad,garden) in enumerate(groups):bloom_islet(im,cx,y,garden,rad,(.36 if cx in (1064,1363) else .19 if i==4 else .035),1709+(i-2 if i>=7 else i)*51,66)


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
    """隔水的修筏棚、绞盘工位与工人晾货间。透过棚能看见真正下层的水。"""
    c=fd_stops(['5c6176','747380','8d8191','ad959f','c6afa8','d6bcaa'],14)
    c=[tuple(a) for a in c]
    wood=tones('686f7e','c4ada3',10);reed=tones('677778','a4aca0',9)
    def piece(x,y,z,seed,draw):
        ww,hh=z;piece=Image.new('RGBA',(ww,hh));d=ImageDraw.Draw(piece)
        def fill(pts,j):pt(d,pts,c[j])
        def stroke(pts,j,k=1):line(d,pts,c[j],k)
        def arc(pts,j,k=1):line(d,bez(*pts),c[j],k)
        foot=hh-7
        draw(d,fill,stroke,arc,foot)
        # 板床架在水上；接缝与倒影由刚画完的屋子生成，巷口保留透明。
        r=Random(seed);a=np.asarray(piece);reflect=Image.new('RGBA',(ww,20));rd=ImageDraw.Draw(reflect)
        for v in range(2,18):
            if v in (4,8,9,13,16):continue
            row=a[max(0,foot-round(3.9*v)),:];xs=np.flatnonzero(row[:,3])
            if not len(xs):continue
            for ids in np.split(xs,np.flatnonzero(np.diff(xs)>1)+1):
                if not len(ids):continue
                u0,u1=int(ids[0]),int(ids[-1]);cc=F.mix(tuple(row[(u0+u1)//2,:3]),ink('b7b5a6'),.58+.016*v)
                shift=round(2.3*math.sin(v+.7));line(rd,[(u0+shift,v),(u1+shift,v)],cc)
        im.alpha_composite(reflect,(x,y+foot-1));im.alpha_composite(piece,(x,y))
        od=ImageDraw.Draw(im)
        for u in (int(ww*.2),int(ww*.67)):
            y0=y+foot+r.randrange(2);line(od,[(x+u-6,y0),(x+u+8,y0)],reed[6]);line(od,[(x+u+11,y0+2),(x+u+21,y0+2)],reed[7])
    def tent(d,f,s,a,b):
        # Open skiff beneath a salvaged canvas; seen side-on, stern low at left, rudder at right.
        for x,top in [(15,29),(58,14),(105,34)]:
            f([(x-2,b),(x-1,top),(x+3,top+1),(x+2,b+1)],4)
        # Daylight shows through the full width below the belly of the lowered canvas.
        roof=bez((2,34),((23,30),(39,21),(56,13)),((76,18),(82,29),(112,30)),((103,36),(91,39),(81,38)),((72,36),(67,32),(63,30)),((54,34),(45,39),(36,39)),((25,38),(21,34),(14,35)))
        f(roof,8);s(roof[:40],11,2);s(roof[51:98],6,2)
        for pts,j in [(((56,15),((47,24),(37,30),(29,33))),10),(((58,15),((60,22),(64,28),(68,31))),7),(((72,20),((78,27),(87,30),(96,32))),9)]:a(pts,j,2)
        f([(12,b-8),(22,b-4),(54,b-3),(74,b-6),(83,b-11),(80,b-4),(70,b),(26,b),(17,b-3)],3)
        s([(16,b-7),(29,b-5),(53,b-5),(73,b-7)],9,2)
        s([(7,b+1),(35,b+2),(61,b+2),(98,b+1),(105,b-1)],5,3)
        f([(80,b-3),(79,b-15),(91,b-15),(95,b-12),(94,b-3)],7);s([(81,b-15),(89,b-15),(94,b-13)],11)
    def winch(d,f,s,a,b):
        # Half timber cradle, overhanging shed and angled hoist: one wheel disappears into the shed.
        f([(18,28),(55,21),(75,29),(77,b-5),(65,b-2),(23,b-3)],6)
        f([(17,30),(30,28),(32,b-4),(23,b-4)],8)
        f([(21,31),(41,27),(58,23),(72,29),(70,32),(49,29),(34,35),(23,40)],5)
        f([(25,54),(33,51),(39,53),(39,b-11),(30,b-9),(26,b-12)],7)
        s([(22,36),(23,b-8),(31,b-6)],8);s([(35,35),(40,33),(44,32)],9)
        f([(51,36),(65,34),(69,39),(69,b-3),(50,b-3)],3)
        d.ellipse((39,b-31,65,b-5),fill=c[5]);d.ellipse((42,b-28,62,b-8),fill=c[9]);d.ellipse((45,b-25,60,b-10),fill=c[4])
        for t in (.25,1.35,2.40):
            s([(53-8*math.cos(t),b-17-8*math.sin(t)),(53+8*math.cos(t),b-17+8*math.sin(t))],7,2)
        f([(10,28),(22,24),(48,18),(54,16),(83,27),(80,31),(54,22),(31,28),(12,33)],4)
        s([(13,28),(23,25),(44,21),(53,18)],11,2);s([(55,18),(71,23),(80,27)],9)
        for u in (30,34,38):s([(u,35),(u+1,43)],4)
        f([(73,b-3),(77,34),(94,15),(96,14),(98,18),(83,38),(79,b-4)],5)
        s([(79,33),(93,17)],9);s([(94,18),(94,42),(93,42),(93,43),(91,43),(91,42),(90,42),(90,41)],4)
        f([(9,b-1),(13,b-5),(36,b-4),(69,b-5),(89,b-5),(99,b-1),(92,b+1),(24,b+1)],5)
        for x in (19,68,85):s([(x,b),(x-1,b+4)],3,3)
    def loft(d,f,s,a,b):
        # An inhabited upper room and an open lower drying deck. Broken roof folds tuck into the eave.
        for x,tt in [(15,47),(53,47),(83,33)]:
            f([(x-3,b-2),(x-1,tt),(x+3,tt+1),(x+2,b+1)],4)
        f([(13,26),(28,17),(61,13),(84,28),(83,48),(66,53),(15,50)],7)
        f([(63,16),(84,28),(83,49),(64,51)],5)
        f([(6,31),(14,25),(27,15),(59,8),(64,9),(73,18),(86,23),(92,29),(88,32),(68,25),(57,17),(29,22),(14,32)],6)
        s([(8,30),(26,17),(47,12),(59,10),(66,13)],11,2)
        f([(32,17),(46,13),(56,11),(52,15),(40,17)],9)
        s([(19,35),(18,45),(27,47)],8);s([(54,25),(56,26),(57,40)],6)
        s([(64,14),(71,20),(84,25)],9,2);s([(24,24),(47,18),(57,17)],9)
        f([(23,28),(46,24),(48,26),(46,39),(24,41)],4)
        for yy in (29,33,37):s([(24,yy+1),(44,yy-3)],8)
        f([(69,30),(79,33),(78,42),(69,40)],4);s([(70,31),(77,33)],9)
        f([(8,51),(17,47),(54,47),(81,45),(93,47),(85,51),(44,54),(14,54)],4)
        s([(12,51),(32,50),(63,49),(82,47)],9,2)
        a(((21,57),((36,65),(54,62),(69,55))),5)
        for coords,col in [([(30,61),(37,62),(36,72),(31,71)],8), ([(42,62),(51,61),(50,69),(45,70),(43,67)],9)]:f(coords,col)
        f([(11,b-4),(21,b-7),(49,b-5),(60,b-7),(82,b-7),(93,b-4),(92,b),(68,b),(49,b+2),(22,b+1)],5)
        s([(14,b-4),(31,b-5),(48,b-4)],9);s([(56,b-4),(78,b-6)],8)
        s([(57,b-6),(81,53)],5,3)
    piece(632,508,(117,77),162,tent)
    piece(802,494,(102,89),439,winch)
    piece(951,475,(98,109),828,loft)
    d=ImageDraw.Draw(im)
    for x,y,w,h,sd in [(630,581,20,10,1),(727,580,15,8,2),(797,579,20,12,3),(898,581,19,8,4),(954,580,12,7,5),(1035,579,35,15,6)]:
        reeds(d,x,y,w,h,6,292+sd,reed)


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
    for x,y,w,h,sg in [(2219,505,18,23,-1)]:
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
    for j,(x,y,n,fall) in enumerate([(1780,613,128,-71),(1890,423,104,-64),(2044,279,78,-43),(2147,168,69,-35),(2100,440,112,-70)]):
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
def foreground_leaf(im):
    d=ImageDraw.Draw(im);cc=tones('102633','4b676d',8)
    for x,w,h in [(38,49,43),(527,60,39),(753,34,31),(1457,51,28),(2323,37,32),(3078,68,48)]:
        y=round((gy(round(x/1.4))-205)*1.4+276)+4
        reedbeds(d,x,y,w,h,x,cc)


## 暮光、海岬和泊位。按同一个水位组织远岸、船身与倒影。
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
    X=np.asarray(x)
    return 190+1.7*np.sin(X/103)+.75*np.sin(X/27)+15*np.clip((439-X)/120,0,1)**2*(3-2*np.clip((439-X)/120,0,1))
def aftwater(im):
    w,h=im.size;Y,X=np.mgrid[:h,:w];src=np.asarray(im).copy()
    # Remove the obsolete line of bales and gantries on the right only; the low entry's distant bell at x350 remains intact.
    reset=(X>=439)&(Y<fd_bank(X)+3);src[reset]=0
    depth=Y-fd_bank(X)
    water=depth>=-.7
    pal=fd_stops(['9c98ad','afa4b3','c4acb7','d5b4bc','e6c6c1','f1d8c2'],20)
    wav=fd_waves(w,h,26,76,453);ww=fd_waves(w,h,14,44,455)
    shade=10.5-4.7*np.clip(depth/96,0,1)+1.7*np.cos((X+24)/109)+1.0*wav+1.1*ww
    # A path of warm sky falls on the water beyond the pier, interrupted by bands of cool air.
    streak=np.exp(-((X-556-.14*depth)/(27+.52*np.maximum(depth,0)))**2)
    shade+=4.8*streak*(.70+.30*np.sin(depth*.17+X*.012))+.9*np.cos(depth*.16+X*.015)
    # The western sky also reflects. Broad light close to the horizon breaks into intermittent satin bands.
    west=np.exp(-((X-179+.06*depth)/(23+.49*np.maximum(depth,0)))**2)
    shade+=3.2*west*(.65+.35*np.cos(.32*depth)) + 1.3*np.exp(-np.maximum(depth,0)/58.)
    col=pal[np.clip(np.rint(shade).astype(int),0,len(pal)-1)]
    src[water,:3]=col[water];src[water,3]=255;im.paste(Image.fromarray(src));d=ImageDraw.Draw(im)
    # Far trees are grouped on three peninsulas, with an open reach between them. Their roots enter the bank.
    pc=fd_stops(['ac99ab','b8a1b0','ceb0b5','dab8b6','e7c5bd'],8)
    for cx,rad,hei,seed in [(21,38,6,606),(152,52,6,604),(272,37,5,610),(459,44,7,652),(541,65,10,657),(690,74,8,660),(825,78,10,668)]:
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
    """旧船厂半埋在坡里，左边领票，中门进磅房，右侧让手车进秤台。
    public_scale 和 emblem 仍由 full() 在后面画。局部 (140,0) 对应实际门口。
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
    # Roof of the issuing office runs back behind a gantry. Skylight from the yard gets through its open end.
    roof=cv((185,-106),((199,-117),(220,-121),(243,-116)),((268,-111),(285,-103),(300,-90)))
    poly(roof+[(305,-82),(287,-82),(211,-104),(191,-99)],J[3]);line(roof,J[6],3);line(roof[10:24],Q[6],2)
    right=[(185,-10),(185,-87),(203,-99),(225,-106),(259,-103),(286,-91),(301,-77),(303,-47),(300,9)]
    panel(right,J,lambda u,v:4.05+1.7*np.maximum(0,1-abs(u-219)/50)-.011*(v+67),[(203,-91,7,28),(280,-82,7,31),(296,-64,8,24)])
    # East bay: rear wall is absent below the ventilator. A strip of the actual midground shows round the capstan.
    poly([(199,-68),(207,-80),(236,-85),(272,-79),(290,-66),(292,-9),(198,-10)],(0,0,0,0))
    poly([(204,-72),(212,-79),(241,-81),(267,-76),(281,-67),(271,-62),(239,-67)],J[2])
    for u,z in [(214,-72),(234,-77),(261,-74)]:line([(u,z),(u+15,z+4)],J[4],2)
    # Two uprights carry the roof independently of the weighing platform below.
    rod(210,-76,213,-7,5,J,4);rod(280,-65,282,-3,5,J,5)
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
    # Continuous roof shell under the one operable transom, no second sealed window.
    p=cv((84,-78),((91,-97),(111,-107),(128,-100)),((135,-98),(139,-94),(145,-84)))
    poly(p+[(118,-75)],J[3]);line(p[2:17],J[5],2)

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
    # Water exits the west gutter to a vessel left under the leak. Its handle and sill connect to real supports.
    line(cv((3,-59),((0,-48),(4,-47),(4,-40)),((4,-30),(2,-28),(4,-21))),Q[3],3)
    ellipse(2,-16,16,-11,WD[1]);poly([(1,-15),(16,-15),(14,-3),(11,-1),(4,-2)],J[4]);ellipse(2,-17,16,-12,J[7]);ellipse(4,-16,14,-14,J[3]);arc(3,-22,15,-11,179,360,WD[5])
    # Keel foot and drainage channel; foundation dips to the original walking lines, with no straight floating sill.
    apron=[(-9,7),(-5,2),(33,-6),(88,-11),(111,-10),(141,-10),(199,-10),(234,-8),(275,-1),(306,4),(307,10),(263,7),(219,-3),(131,-4),(89,-4),(39,0),(1,9)]
    poly(apron,J[2]);line(apron[1:8],mix(J[6],WD[5],.4),2)
    for a,z in [(8,-1),(82,-9),(111,-10),(157,-9),(242,-6),(276,0),(129,-135),(200,-121),(303,-65)]:
        stud(a,z,True)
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
    line(d,bez((638,204),((650,204),(659,201),(669,203)),((682,206),(690,204),(698,204))),h[5],2)
    line(d,[(632,206),(647,206),(656,205)],h[9]);line(d,[(673,208),(683,208),(690,207)],h[8])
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
    # The deck has two clear occupancies. A sheet protects one large reel, and leaves free ground at the bow.
    pt(d,[(X-11,Y-3),(X-9,Y-10),(X-6,Y-12),(X+2,Y-11),(X+4,Y-4)],hull[5])
    cargo=bez((X+4,Y-3),((X+7,Y-6),(X+7,Y-14),(X+14,Y-17)),((X+19,Y-19),(X+24,Y-15),(X+27,Y-12)),((X+33,Y-10),(X+33,Y-6),(X+37,Y-4)))
    pt(d,cargo+[(X+34,Y-2),(X+8,Y-2)],hull[4]);line(d,cargo[6:29],hull[7],1)
    line(d,bez((X+14,Y-16),((X+12,Y-11),(X+14,Y-8),(X+14,Y-5))),hull[6],1)
    line(d,[(X+43,Y-2),(X+43,Y-8),(X+44,Y-8),(X+44,Y-9),(X+46,Y-9),(X+46,Y-2)],hull[3])
    pt(d,base+belly,hull[2]);line(d,base,hull[6],2)
    low=bez((X-51,Y+5),((X-25,Y+10),(X+20,Y+8),(X+42,Y+6)))
    line(d,low,hull[4],2)
    for xx0,yy0,w0 in [(X-42,Y+12,23),(X-10,Y+13,32),(X+13,Y+10,20)]:line(d,[(xx0,yy0),(xx0+w0*.6,yy0+1),(xx0+w0,yy0)],h[7])
    # Mooring line droops from the jetty to the stern, visibly tying the vessel to this specific point.
    vine(d,(712,207),[((710,213),(706,218),(700,218))],1,h[3])


def sunken_capstan(im):
    """旧滑台半沉入芦泥，一面慢轮的孔隙透出远岸；天际上只设一处在役吊臂。"""
    d=ImageDraw.Draw(im);p=tones('948c9e','cbbbba',10);rust=tones('a28e9f','cfb4af',9)
    def draw(seq,k,w=1):line(d,seq,p[k],w)
    # Mud apron anchored to the existing island around x338.
    mat=bez((275,254),((290,251),(317,248),(344,249)),((366,249),(381,250),(401,254)),((382,259),(348,258),(321,257)),((303,258),(285,257),(275,254)))
    pt(d,mat,p[6]);draw(mat[5:34],8,2)
    # Rolled shell of a small capstan behind the standing face. The lower arc sinks into the mud.
    cx,cy=349,238;piece=Image.new('RGBA',(94,51));local=ImageDraw.Draw(piece);ox,oy=306,205
    def xy(pts):return [(a-ox,b-oy) for a,b in pts]
    for dx,rr,ink0 in [(8,19,p[3]),(4,21,rust[3]),(0,21,p[3])]:
        local.ellipse((cx+dx-rr-ox,cy-rr-oy,cx+dx+rr-ox,cy+rr-oy),outline=ink0,width=3)
    local.arc((cx-21-ox,cy-21-oy,cx+21-ox,cy+21-oy),207,322,fill=rust[6],width=2)
    for t in (-1.44,-.31,.86,2.04,3.29):
        cs,sn=math.cos(t),math.sin(t)
        pt(local,xy([(cx-3*sn,cy+3*cs),(cx+17*cs-sn,cy+17*sn+cs),(cx+17*cs+2*sn,cy+17*sn-2*cs),(cx+2*sn,cy-2*cs)]),p[3])
    local.ellipse((cx-5-ox,cy-5-oy,cx+5-ox,cy+5-oy),fill=rust[3]);local.ellipse((cx-2-ox,cy-2-oy,cx+2-ox,cy+2-oy),fill=p[6])
    im.alpha_composite(piece,(ox,oy));d=ImageDraw.Draw(im)
    # Sloping iron bed and cheek; the hub and the wheel share an axle. Both rails return progressively to the earth.
    pt(d,[(291,253),(312,249),(340,240),(350,238),(357,240),(346,242),(320,250),(307,254)],p[2]);draw([(295,252),(310,250),(334,243)],6,2)
    pt(d,[(341,251),(347,241),(351,238),(354,241),(359,251),(364,253),(356,254),(349,251),(345,254),(337,254)],p[4]);draw([(342,252),(349,242)],6)
    zz=bez((308,255),((324,252),(347,253),(359,253)),((380,251),(391,253),(397,255)))
    pt(d,zz+[(371,258),(328,257)],p[6]);draw(zz[:24],8)
    for a,b,delay in [(319,340,0),(343,363,1),(353,370,-1)]:
        for j in (0,3,6):draw([(a+j*.4,258+delay+j),(b-j,258+delay+j)],6+j//4)



def estuary_far(far):
    """同一水平远水先铺满全幅。低岸与地标作为 RGBA 小岛叠在它前面，不裁出矩形接头。"""
    # First draw a level inlet; the old unloading horn is founded on a different, closer strip of shore.
    aftwater(far)
    d=ImageDraw.Draw(far);silt=tones('8b8797','d7c2b3',11);forged=tones('827c91','c6b1b3',10)
    def pointbank(cx,yy,ww,hh,seed):
        r=Random(seed);p=bez((cx-ww,yy),((cx-ww*.75,yy-1),(cx-ww*.45,yy-hh*.73),(cx-ww*.19,yy-hh*.78)),((cx+ww*.08,yy-hh),(cx+ww*.23,yy-hh*1.27),(cx+ww*.42,yy-hh*.8)),((cx+ww*.62,yy-hh*.33),(cx+ww*.76,yy-2),(cx+ww,yy)))
        q=bez((cx+ww,yy),((cx+ww*.63,yy+1),(cx+ww*.29,yy+2),(cx+ww*.05,yy+3)),((cx-ww*.48,yy+6),(cx-ww*.76,yy+2),(cx-ww,yy)))
        pt(d,p+q,silt[6]);line(d,p[6:31],silt[8],2)
        for u in range(4):
            x=cx+r.randint(-int(ww*.6),int(ww*.55));y=yy+2+r.randrange(5);w=r.randrange(11,28)
            line(d,[(x-w,y),(x-w*.38,y+.5),(x+w*.35,y)],silt[7],1)
        return p
    for x,y,r,h,sd in [(19,241,69,8,1),(119,233,50,4,2),(338,261,135,16,3),(451,244,48,4,4)]:
        pointbank(x,y,r,h,sd)
    for x,y,ht,rr,fg in [(11,237,15,9,.79),(39,231,19,10,.77),(59,237,9,6,.8),(118,231,8,6,.85),(272,256,14,8,.79),(289,252,9,6,.82),(406,250,13,8,.82),(428,249,18,12,.78)]:
        stamp(far,P,x,y,ht,rr,max(2,int(rr*.55)),1,-1,2,fg,x+778)

    shipping_horizon(far)


def developed_midfar(im):
    """潮坝的四段旧石肋，崩开的回水口和细苇洲。沿共同水平线铺水，岸上每件东西落入同一个反射面。"""
    w,h=im.size
    rng=Random(3789)
    # Wet peat gathers in thin shelves along the sills of the old sluice. Keep stone and vegetation close in value.
    peat=tones('7a7e89','c7b4ab',9);rush=tones('7c858a','c2b6a4',8)
    slate=tones('817e8c','d2b7ad',10)
    def patch(left,right,level,knots,reed_beds,umbrellas,wall=False):
        level-=35  # original sill datum relative to the single estuary surface
        # Preserve the entire section, especially the lower halves of the openings.
        span=right-left+1;sky=96;local=Image.new('RGBA',(span,sky+1));d=ImageDraw.Draw(local)
        u=np.arange(span)
        xs=[round((span-1)*a) for a,_ in knots]
        ht=np.interp(u,xs,[v for _,v in knots])
        jaw=np.sin(np.pi*u/(span-1))**.53
        ht=np.maximum(0,np.rint(ht+jaw*(1.3*fd_waves(span,1,max(5,span//7),1,left+681)[0]+.56*np.cos(u/4)))).astype(int)
        surface=sky-ht
        def edge(x):
            return int(surface[max(0,min(x,span-1))])
        # A short remnant of a masonry tide sluice. Asymmetric tidal openings eroded almost to the springing of the right arch.
        if wall:
            stone=Image.new('RGBA',local.size);s=ImageDraw.Draw(stone)
            pts=bez((22,94),((38,92),(43,88),(53,84)),((64,79),(65,76),(77,76)),((93,75),(108,77),(122,76)),((146,75),(151,79),(169,83)),((184,87),(186,93),(204,95)))
            pt(s,pts+[(206,96),(21,96)],slate[3]);line(s,pts[7:86],slate[6],2)
            for x,bed,rx,ry in [(87,97,18,14),(135,96,15,10)]:
                p=[(x+round(rx*math.cos(t)),bed-round(ry*math.sin(t))) for t in np.linspace(0,np.pi,84)]
                line(s,[(a-1,b-1) for a,b in p],slate[5],3)
                line(s,p,slate[2],2)
                pt(s,p+[(x-rx,99),(x+rx,99)],(0,0,0,0))
            for x,y,wide in [(63,76,6),(110,75,5),(152,80,4)]:
                pt(s,[(x-wide,95),(x-wide+3,y+3),(x-1,y),(x+2,y),(x+3,y+6),(x+wide,95)],slate[3])
                line(s,[(x-wide+1,92),(x-2,y+2),(x+1,y)],slate[5],2)
            line(s,[(71,75),(91,75),(106,76),(120,75)],slate[7])
            line(s,[(83,79),(112,79),(122,78)],slate[4])
            pt(s,[(105,76),(105,72),(108,71),(111,72),(113,76)],slate[4])
            pt(s,[(51,86),(59,81),(63,81),(62,85),(64,89),(52,91)],peat[4])
            # A worn spill lip angles back to the right-hand shore. These are short glints on solid stone.
            line(s,[(59,82),(68,78),(80,77)],slate[6])
            line(s,[(155,82),(166,84),(177,88)],slate[5],2)
            line(s,[(105,74),(109,74),(111,75)],slate[6])
            local.alpha_composite(stone)
        for x,sz,rad,lift,slant,age,t in umbrellas:
            c=edge(x)+2
            stamp(local,P,x,c,sz,rad,lift,slant,round(slant*.49),age,t,left+x+794)
        for x,spread,height,n in reed_beds:
            for j in range(n):
                a=round(x+rng.uniform(-1,1)*spread);b=edge(a)+2
                ht0=int(height*rng.uniform(.48,1.05)*(1-.40*abs(a-x)/spread))
                dx=int(ht0*rng.uniform(-.62,.85));wd=max(1,round(ht0*.1));col=rush[rng.randrange(2,6)]
                p=[(a-wd,b),(a-wd+dx*.21,b-ht0*.57),(a+dx,b-ht0),(a+dx*.56+wd,b-ht0*.54),(a+wd,b)]
                pt(d,p,col)
                if j%4==0:line(d,[(a,b),(a+dx*.29,b-ht0*.54),(a+dx,b-ht0)],col,2)
        # Profile is built in columns to keep the underside perfectly level on both sides of the spill.
        for x,t in enumerate(surface):
            n=sky-t
            ck=3+int(math.sin(x*.079+1.6)>0)
            line(d,[(x,t),(x,sky)],peat[ck])
            if n>=2:line(d,[(x,t),(x,t+min(2,int(n*.42)))],rush[5 if ck==4 else 4])
            if n>=5 and math.sin(x*.080-3.2)>.2:line(d,[(x,sky-1),(x,sky)],peat[2])
        # Ripples sample this island only. Lateral wobble and short strips of water interrupt the lower image.
        ar=np.asarray(local);dep=min(h-level-1,44);waterline=im.crop((left,level+1,right+1,level+1+dep))
        out=np.array(waterline);yy,xx=np.mgrid[:dep,:span];n=fd_waves(span,dep,max(4,span//25),dep,level+left+72)
        sy=np.maximum(0,sky-1-np.rint(yy*1.64+2.4*n).astype(int));sx=np.clip(xx+np.rint(n*(1.6+.36*yy)).astype(int),0,span-1)
        src=ar[sy,sx,:]
        mix=np.clip(.45-yy/48.+.16*n,0,.45)*(src[:,:,3]==255)
        mix[(yy>2)&(n<-.22)]=0
        # Quantised glints leave long connected islands of colour rather than isolated points.
        mix=np.rint(mix*6.)/6.
        out[:,:,:3]=np.rint(src[:,:,:3]*mix[...,None]+out[:,:,:3]*(1-mix[...,None])).astype('u1')
        im.paste(Image.fromarray(out),(left,level+1))
        im.alpha_composite(local,(left,level-sky))
        d0=ImageDraw.Draw(im)
        for j in range(max(4,span//14)):
            x=left+rng.randrange(max(1,span-21));y=level+rng.choice((0,1,1,2,4,7,9,12));ln=rng.randint(4,19)
            c=rng.choice((.09,.12,.15,.17,.21))
            line(d0,[(x,y),(x+ln,y)],F.mix(im.getpixel((x,y))[:3],P.air,c))
    patch(33,277,396,[(0,0),(.08,3),(.23,8),(.30,3),(.39,1),(.45,5),(.51,2),(.61,2),(.7,7),(.8,5),(.92,3),(1,0)],[(33,9,8,9),(56,11,15,19),(166,9,13,13),(201,17,8,16)],[(202,35,20,10,-3,1,.64),(218,19,9,5,2,0,.61)],True)
    patch(287,369,401,[(0,0),(.14,3),(.31,6),(.49,4),(.8,3),(1,0)],[(21,11,14,17),(35,7,10,12),(57,13,7,17)],[])
    patch(436,654,397,[(0,0),(.11,4),(.31,8),(.44,10),(.60,6),(.76,7),(.88,3),(1,0)],[(32,12,13,22),(58,7,12,11),(103,28,7,32),(154,15,16,18)],[(74,49,24,14,5,0,.62),(59,22,12,6,-3,1,.59),(166,24,14,8,-4,0,.64)])
    patch(711,798,404,[(0,0),(.20,4),(.37,6),(.61,3),(.69,4),(1,0)],[(24,12,12,15),(59,5,7,11)],[])
    patch(865,1154,398,[(0,0),(.16,5),(.35,9),(.45,6),(.72,8),(.90,4),(1,0)],[(40,12,9,13),(96,14,19,19),(130,25,13,31),(186,12,12,17),(235,17,13,15)],[(57,28,17,10,-6,1,.66),(184,57,36,18,8,1,.64),(209,31,17,8,-3,1,.59)])
    patch(1144,1270,413,[(0,0),(.21,4),(.35,5),(.66,10),(.81,6),(1,0)],[(31,10,15,16),(68,18,13,23),(111,8,11,9)],[(73,26,15,7,4,0,.63)])


def ladder_landings(im):
    """三处平台可脱离大钟、墙板和小屋独立验收。"""
    d=ImageDraw.Draw(im)
    sea=tones('101e2d','96b9a4',12);cpr=tones('362338','e5a28e',12)
    # Specific compression of colour on rolled zinc: long green mid-tones, narrow apricot edge.
    tin=tones('192534','afafa1',12);warm=tones('55424e','ffd4ab',10)
    P=lambda pp,c:pt(d,pp,c)
    L=lambda pp,c,w=1:line(d,pp,c,w)
    B=bez
    def dot(x,y,r,c):
        d.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),fill=c)
    def face(p,pal,lev):
        nonlocal d
        xa,ya=np.floor(np.min(p,axis=0)).astype(int)
        xb,yb=np.ceil(np.max(p,axis=0)).astype(int)+1
        yy,xx=np.mgrid[ya:yb,xa:xb]
        oilfill(im,int(xa),int(ya),p,lev(xx,yy),pal);d=ImageDraw.Draw(im)
    def slip(p,lo,mid,hi,w=4):
        L(p,lo,w);L([(u-.6,v-1) for u,v in p],mid,max(1,w-2))
        L([(u-.9,v-1.5) for u,v in p[2:13]],hi,1)
    def pin(x,y):
        dot(x,y+1,2,sea[1]);dot(x,y,1.55,tin[4]);L([(x-1,y),(x,y-1),(x+1,y-1)],tin[8])
    # Ladder landing; wing-shaped castings clasp the existing girders. Do not displace a single boot location.
    def landing(x,y,w,t):
        a=B((x-2,y+1),((x+w*.29,y),(x+w*.66,y-.8),(x+w-3,y)),((x+w+4,y),(x+w+3,y+8),(x+w-2,y+10)))
        b=B(a[-1],((x+w*.77,y+8),(x+w*.67,y+10),(x+w*.55,y+10)),((x+w*.23,y+12),(x+4,y+13),(x-2,y+7)))
        face(a+b,tin,lambda u,v:2.9+1.05*np.sin((u-x)*.083-.44*v)+.41*np.cos(u*.21+v*.14)-.23*(v-y-6))
        L(a[:21],tin[7],2);L(a[2:9],warm[6]);L(a[21:34],cpr[6]);L(b[2:27],sea[1],2)
        for dx in t:
            s=x+dx
            q=B((s-5,y+5),((s-4,y+11),(s+3,y+10),(s+6,y+7)))
            L(q,sea[2],3);pin(s,y+5)
    landing(1797,596,163,[5,20,66,117,152])
    landing(1797,470,53,[5,20,44])
    landing(1982,350,41,[8,20,35])
    for x,y in [(1802,596),(1817,596),(1802,470),(1817,470),(2002,350),(2017,350)]:
        P([(x-3,y-4),(x+2,y-4),(x+4,y+3),(x+1,y+7),(x-4,y+4)],sea[2])
        L([(x-2,y-4),(x-2,y),(x-4,y+2)],tin[7])
        pin(x,y+3)
    # The handrail end should be anchored to the last step. A slight bow shows where it was pulled upright.
    slip(B((1850,455),((1852,458),(1847,466),(1849,470))),sea[1],sea[4],tin[8],3)

def town_petals(im):
    """在 full() 调完 orchard(im) 后调用。坐标不改，保持晨、门楣和磅盘标记可见。
    第六轮原生机位复看，先看四倍图再核对单独主层。
    入镇 (640,635)，(303–401,119–183) 左邻屋屋顶长直、右肋不像钢箍，门篷下两块垂布切成直柱。
    入镇 (640,635)，(414–461,73–159) 宿舍窗台下一整块紫褐平面，梯脚没有接地阴影。
    屋顶秤臂、秤盘、砝码、表盘和全部天窗都由上层工艺单独处理，本函数避开。
    秤房 (1060,565)，(58–167,137–159) 票窗大檐是一片硬楔，底面没有厚度，雨水流不到下方桶里。
    秤房 (1060,565)，右廊 (260–355,161–206) 的横板直切在卷筒后，前柱脚几乎消失。
    钟根 (1580,562)，(230–381,33–44) 平台像贴在钟上的长方条，机房和排梯的荷载没有落在平台上。
    钟根 (1580,562)，(240–363,35–206) 踏面冲着同一根扁斜线，跨过钟缘以后也没有光线、截面或支点变化。
    上梯 (1750,304)，(60–102,149–176) 伸出的小平台有一根悬臂栏杆，右端没接住，旧板切成直角。
    """
    import math
    import numpy as np
    from PIL import Image,ImageDraw
    d=ImageDraw.Draw(im)
    sea=tones('101e2d','96b9a4',12);cpr=tones('362338','e5a28e',12)
    clay=tones('282237','c58682',12);grass=tones('102e35','8bb988',11)
    # Specific compression of colour on rolled zinc: long green mid-tones, narrow apricot edge.
    tin=tones('192534','afafa1',12);warm=tones('55424e','ffd4ab',10)
    P=lambda pp,c:pt(d,pp,c)
    L=lambda pp,c,w=1:line(d,pp,c,w)
    B=bez
    def dot(x,y,r,c):
        d.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),fill=c)
    def face(p,pal,lev):
        nonlocal d
        xa,ya=np.floor(np.min(p,axis=0)).astype(int)
        xb,yb=np.ceil(np.max(p,axis=0)).astype(int)+1
        yy,xx=np.mgrid[ya:yb,xa:xb]
        oilfill(im,int(xa),int(ya),p,lev(xx,yy),pal);d=ImageDraw.Draw(im)
    def slip(p,lo,mid,hi,w=4):
        L(p,lo,w);L([(u-.6,v-1) for u,v in p],mid,max(1,w-2))
        L([(u-.9,v-1.5) for u,v in p[2:13]],hi,1)
    def dew(x,y,reach,fall,sg=1):
        # Only from a gutter joint, hanging over the lower return. Short leaves close to the roots.
        a=B((x,y),((x+sg*reach*.26,y-4),(x+sg*reach*.62,y-1),(x+sg*reach,y+1)))
        b=B(a[-1],((x+sg*reach*.65,y+3),(x+sg*reach*.24,y+4),(x,y+1)))
        P(a+b,grass[2]);L(a[4:17],grass[5],2);L(a[5:11],grass[7])
        for i,t in enumerate((.12,.31,.42,.66,.75)):
            u=x+sg*reach*t;v=y+1
            h=fall*(.33,.92,.73,.49,.23)[i]
            q=B((u,v),((u+sg*2,v+3),(u-sg*2,v+h*.64),(u-sg*(1+i%2),v+h)))
            L(q,grass[2],2 if i in (1,2) else 1); L(q[:7+i],grass[4+i%2])
            if i==1:
                P([q[6],(u+sg*4,v+2),(u+sg*3,v+5),q[11]],grass[5])
    def pin(x,y):
        dot(x,y+1,2,sea[1]);dot(x,y,1.55,tin[4]);L([(x-1,y),(x,y-1),(x+1,y-1)],tin[8])
    # Rain descends from the west shoulder of the old curved cylinder. Blanket plate overlaps the shaded shell.
    a=B((942,798),((943,771),(955,758),(978,757)),((1007,755),(1023,755),(1038,766)))
    b=B(a[-1],((1021,761),(1001,763),(984,763)),((960,763),(953,778),(949,805)))
    face(a+b,tin,lambda u,v:4.7+3.5*np.exp(-((u-959)/22)**2)-.08*(v-766)+.7*np.cos(.09*u+v*.2))
    L(a[:32],cpr[7],2);L(a[6:21],warm[6]);L(b[2:30],tin[3],2)
    for x,y,u,v in [(949,792,966,763),(1013,762,1025,795)]:
        sg=1 if x<970 else -1
        p=B((x,y),((x+sg*2,y-11),(u-8,v+1),(u,v))) if sg==1 else B((x,y),((x+9,y+7),(u+1,v-15),(u,v)))
        slip(p,tin[1],tin[5],tin[9],5)
    # Felt and gutter move differently: the hollow in the cloth faces down, the tin lip turns up.
    a=B((966,775),((970,768),(983,767),(991,769)),((998,770),(1003,769),(1006,768)))
    b=B(a[-1],((1003,774),(1003,779),(995,781)),((985,778),(976,784),(966,775)))
    face(a+b,clay,lambda u,v:7.8-.4*(v-771)+1.8*np.cos(.42*(u-.27*v))+.6*np.sin(u*.71))
    L(a[2:23],cpr[9]);L(b[7:36],clay[2],2);L(b[22:31],cpr[6])
    P([(970,779),(976,782),(976,793),(973,799),(972,793)],clay[4])
    L([(974,782),(974,789),(973,794)],cpr[7]);L([(1001,779),(999,790),(1000,800)],clay[3],3)
    dew(1036,765,15,13,-1)
    # Bunkhouse. Under the little upper casement, a bent plank and a rolled cloth eave push out into the light.
    a=B((1052,741),((1062,734),(1078,737),(1087,736)),((1098,735),(1104,732),(1114,734)))
    b=B(a[-1],((1114,740),(1107,745),(1100,746)),((1083,749),(1068,752),(1052,741)))
    face(a+b,cpr,lambda u,v:6.45-.27*(v-740)+1.5*np.cos((u-.5*v)*.27)+.53*np.cos(.57*u+.14*v))
    L(b[2:36],clay[2],3);L(b[19:31],cpr[6]); L(a[4:18],cpr[8])
    q=B((1075,735),((1081,736),(1093,734),(1099,732)))
    slip(q,clay[2],clay[6],warm[7],4)
    p=B((1076,752),((1087,751),(1099,750),(1108,746)),((1103,759),(1098,767),(1099,783)),((1094,787),(1083,789),(1077,793)))
    face(p,clay,lambda u,v:3.45+3*np.exp(-((u+.32*(v-751)-1090)/9)**2)-2*np.exp(-((v-750)/6)**2)+.56*np.sin(.27*u+.12*v))
    L([(1080,755),(1078,779),(1078,788)],clay[3],2)
    slip(B((1066,720),((1072,706),(1084,698),(1097,700))),clay[3],cpr[7],warm[6],4)
    dew(1100,746,11,15,1)
    # Ground contact follows precisely the authored slope, including the two ladder feet.
    for xa,xb,dy in [(949,975,4),(1053,1081,4),(1104,1130,3),(1192,1232,2),(1290,1328,3),(1382,1421,4)]:
        p=[(x,gy(x)) for x in range(xa,xb+1)]
        P(p+[(x,y+1+dy*math.sin(math.pi*(x-xa)/(xb-xa))) for x,y in p[::-1]],tin[2])
        L(p[2:-3],tin[4]);L(p[3:9],cpr[7])
    # Windward canopy. Dished ribs follow the roof curve, the lower edge turns back towards the ticket booth.
    a=B((1107,722),((1119,701),(1140,700),(1163,699)),((1180,698),(1202,697),(1229,706)))
    b=B((1229,706),((1211,708),(1181,710),(1154,713)),((1135,715),(1116,720),(1107,725)))
    p=[(x,y+3) for x,y in b]
    P(b+p[::-1],clay[2]);L(p[:24],clay[1],2)
    face(a+b,cpr,lambda u,v:5.7-.28*(v-705+.09*(u-1162))+1.48*np.cos(.145*u-.21*v)+.71*np.sin(.24*u+.28*v)+1.25*np.exp(-((u-1131)/25)**2))
    L(a[:27],cpr[8]);L(a[8:18],warm[7]);L(b[3:37],clay[4],2);L(b[17:28],cpr[7])
    for i,j in [(10,34),(23,17),(32,8)]:
        x,y=a[i];u,v=b[j]
        q=B((x,y),((x+1,y+3),(u-3,v-2),(u,v)));L(q,cpr[4],2);L([(a0-1,z)for a0,z in q[:12]],cpr[8])
    dew(1113,723,13,9,1)
    # The fore edge of the ticket ledge is cut from the actual light, leaving the voucher bunch free.
    slip(B((1133,744),((1142,745),(1148,743),(1158,744))),sea[1],sea[5],warm[6],3)
    slip(B((1180,744),((1194,744),(1204,744),(1213,742))),sea[1],sea[5],tin[8],3)
    ladder_landings(im)
    # Platform hut has a bent casing and wet lip over the guard's lit door. Its right rib enters a foot bolted to the landing.
    q=B((1848,577),((1846,555),(1861,543),(1882,544)),((1896,544),(1912,543),(1918,560)))
    slip(q,sea[2],sea[5],tin[9],5)
    p=B((1854,570),((1855,556),(1866,553),(1873,557)),((1877,559),(1879,563),(1879,566)))
    slip(p,sea[1],sea[4],cpr[8],4)
    p=B((1913,560),((1918,573),(1911,583),(1917,595)))
    slip(p,sea[1],sea[5],tin[8],5);dew(1907,591,11,9,-1)
    dew(1822,604,13,13,1);dew(1918,603,11,8,-1)
    return im


# 2026-12-07 作者指出辐孔后有断面。后梁、绞轮、支脚与验收使用同一轴心。
WEST_AXLE=(1702,707)

def broken_drum(sheet,x0,y0):
    # 钟皮从下方撕开。湿气最重的是弧带底边，卷边下面留一条斜光。
    d=ImageDraw.Draw(sheet)
    sea=tones('181b31','9db29c',13);ox=tones('2d2034','df9980',12)
    def local(p):return [(x-x0,y-y0) for x,y in p]
    def band(p,q,pal,fn):
        poly=local(p+q[::-1]);u,v=np.floor(np.min(poly,axis=0)).astype(int);r,b=np.ceil(np.max(poly,axis=0)).astype(int)+1
        y,x=np.mgrid[v:b,u:r];oilfill(sheet,int(u),int(v),poly,fn(x+x0,y+y0),pal)
    def L(p,c,w=1):line(d,local(p),c,w)
    def curve(*p):return bez(*p)
    # Retain the upper casting. Seven old splinters and the complete sheet below the lip are discarded.
    cut=curve((1657,494),((1736,490),(1823,492),(1897,491)),((1966,484),(2022,507),(2067,545)),((2111,548),(2157,479),(2215,461)),((2250,457),(2278,469),(2303,472)))
    pt(d,local(cut+[(2309,777),(1657,777)]),(0,0,0,0))
    shoulder=curve((1680,685),((1698,632),(1764,638),(1825,550)),((1850,514),(1858,457),(1875,412)))
    throat=curve((1740,702),((1774,652),(1826,594),(1890,554)),((1954,514),(2004,551),(2044,606)))
    ridge=curve((1875,412),((1901,451),(1939,428),(1978,450)),((2023,454),(2054,492),(2063,531)),((2096,491),(2176,458),(2218,404)),((2235,450),(2279,477),(2288,488)))
    throat+=curve((2044,606),((2060,610),(2070,572),(2095,552)),((2122,531),(2185,485),(2224,504)),((2249,521),(2271,498),(2288,488)))
    # The web returns around the bearing. The old implicit polygon closure ran right across both spoke windows.
    cx,cy=WEST_AXLE
    def journal(r,a,b):
        return [(cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t))) for t in np.linspace(a,b,80)]
    def neck(side,section,c1,c2,edge):
        # Rejoin the original casting above the wheel, preserving the shoulder and the span over the stair.
        return curve(edge,(c1,c2,side[section]))+side[section+1:]
    shoulder=neck(shoulder,8,(1693,680),(1700,657),journal(21,220,220)[0])
    throat=neck(throat,4,(1726,704),(1745,689),journal(14,40,40)[0])
    top=shoulder+ridge
    band(top,throat,sea,lambda x,y:5.0+1.18*np.cos((x+.52*y)/45)+1.46*np.sin((.87*x+.98*y)/35)+.55*np.cos((x+1.84*y)/14)-1.3*np.maximum(0,(y-551)/125))
    # Rolling inner flange. The exposed return is copper-coloured only where its paint has lifted.
    inner=curve((1736,717),((1786,642),(1837,592),(1894,565)),((1971,527),(2007,582),(2035,618)),((2047,633),(2064,616),(2079,592)),((2113,546),(2174,501),(2212,515)),((2240,527),(2275,516),(2288,488)))
    inner=neck(inner,4,(1731,709),(1749,700),journal(21,40,40)[0])
    band(throat,inner,ox,lambda x,y:3.65+1.14*np.sin((x+y)/23)+.85*np.cos(.2*y+x*.045))
    L(inner,sea[1],5);L(throat,sea[2],5);L(throat[11:63],ox[7],2);L(inner[44:63],ox[5],2);L(inner[68:102],sea[5],2)
    # Roll the dark cheek through a half turn into the lower lip. The pin passes through both cheeks.
    back=journal(21,40,220)
    pt(d,local(back+[shoulder[0],throat[0],inner[0]]),sea[2])
    L(back,sea[1],4);L(shoulder[:20],sea[2],3)
    L(shoulder[2:18],sea[5],1);L(back[1:22],ox[5],2)
    collar=journal(20,0,360)
    pt(d,local(collar),sea[2]);L(collar,sea[1],2)
    L(journal(19,168,284),ox[6],2);L(journal(19,285,368),sea[4],2)
    circle(d,cx-x0,cy-y0,15,sea[1]);circle(d,cx-x0,cy-y0,11,ox[4])
    circle(d,cx-x0,cy-y0,8,sea[2]);L(journal(8,158,270),ox[7],2)
    # Three large plates run into the bearing tangent. Their thickness is allowed to change, each has an overlap.
    for i,(u,v,a,b) in enumerate([(1722,647,1888,414),(1818,592,1953,446),(1918,543,2040,482),(2070,571,2227,435)]):
        p=curve((u,v),((u+58,v-51),(a-32,b+72),(a,b)))
        q=curve((u+9,v-3),((u+72,v-57),(a-11,b+69),(a+13,b+7)))
        band(p,q,sea,lambda x,y:4.2+.97*np.sin((x+y)/17)+.7*np.cos(x/10))
        L(p,sea[7],2);L(q,sea[3],3);L(p[2:8],sea[9],1)
        for k in [5,14]:
            x,y=p[k];x=round(x)+5;y=round(y)
            circle(d,x-x0,y-y0,2,sea[2]);L([(x-1,y-1),(x+1,y-1)],ox[8])
            if k==5:L([(x,y+2),(x-1,y+6),(x,y+12-i)],ox[4],2)
    # A missing gore between two bent plate edges admits real sky and a second line of distant crowns.
    p=curve((1930,511),((1946,492),(1963,481),(1969,458)),((1971,450),(1972,434),(1969,420)))
    q=curve((1930,511),((1951,495),(1978,489),(1985,462)),((1989,447),(1983,438),(1969,420)))
    pt(d,local(p+q[::-1]),(0,0,0,0));L(p,sea[2],4);L(q[4:31],ox[7],3)
    lip=curve((1977,484),((1991,475),(1992,461),(1988,449)),((1986,442),(1987,436),(1993,435)))
    L(lip,sea[3],6);L(lip[4:28],ox[7],2)
    # Folded copper lap joins the old body at a curved seam, avoiding a flat cut at the base of the crack.
    lap=curve((1871,411),((1889,455),(1939,430),(1966,446)))
    L(lap,sea[3],6);L(lap[3:39],ox[6],2);L(lap[4:10],ox[9],1)
    for k in (6,15):
        x,y=lap[k];circle(d,x-x0,y-y0,2,sea[2]);circle(d,x-x0-1,y-y0-1,1,ox[7])
    # Rolled metal has a return face; water can drain down from the joint.
    c=curve((1760,618),((1817,577),(1851,510),(1868,451)))
    L(c,sea[2],6);L(c,sea[6],3);L(c[3:11],ox[8],1)
    L(curve((1775,613),((1801,595),(1817,571),(1823,563))),ox[5],2)


def fern_at(im,x,y,w,h,seed,fog):
    pad=Image.new('RGBA',(208,128))
    F.thicket(pad,P,103,108,w,h,seed,fog,False)
    im.alpha_composite(pad,(x-103,y-108))


def brake_garden(im,feet_only=False):
    """西绞轮的轴压在地脚上，刹带卡死在外圈，真菌从刹带和轮之间的湿槽长出。"""
    d=ImageDraw.Draw(im)
    sea=tones('121629','96aa91',13);cu=tones('2c1f34','f2ac80',13)
    cx,cy=WEST_AXLE
    def arc(r,a,b,dr=0):
        return [(cx+(r+dr*t)*math.cos(math.radians(a+(b-a)*t)),cy+(r+dr*t)*math.sin(math.radians(a+(b-a)*t))) for t in np.linspace(0,1,max(19,round(abs(a-b)*.89)))]
    def L(p,c,n=1):line(d,p,c,n)
    def face(p,pal,fn):
        u,v=np.floor(np.min(p,axis=0)).astype(int);r,b=np.ceil(np.max(p,axis=0)).astype(int)+1
        y,x=np.mgrid[v:b,u:r];oilfill(im,int(u),int(v),p,fn(x,y),pal)
    def ring(ri,ro,a,b,pal,k):
        face(arc(ro,a,b)+arc(ri,b,a),pal,lambda x,y:k+1.35*np.cos((x-cx)/12+(y-cy)/18)-.027*(y-cy)-.017*(x-cx)+.38*np.cos((y+x)*.49))
    for a,b in [(1656,1683),(1718,1750)]:
        y=gy(a)
        foot=bez((a-5,y+3),((a-3,y-8),(a+4,y-12),(b,y-10)))
        pt(d,foot+[(b+6,y+6)],sea[2]);L(foot,cu[6],2)
    for x in [1670,1736]:
        y=gy(x)
        p=bez((x-10,y+2),((x-10,y-24),(cx-18,cy+33),(cx-14,cy)))
        q=bez((x+11,y+1),((x+8,y-25),(cx+19,cy+31),(cx+14,cy)))
        face(p+q[::-1],sea,lambda xx,yy:3.1+1.27*np.cos(xx/7+yy/10));L(p,sea[6],2)
    if feet_only:return
    # Exposed spoke windows, open to the view beyond the machine.
    for t in (17,78,136,200,260,315):
        def loc(r,deg):return arc(r,deg,deg)[0]
        a=bez(loc(10,t-27),((loc(21,t-24)),loc(31,t-11),loc(44,t-9)))
        b=bez(loc(10,t+21),(loc(19,t+8),loc(32,t-6),loc(44,t+4)))
        pt(d,a+b[::-1],sea[3]);L(a,sea[6],2);L(b,sea[1],2)
    ring(39,54,-180,180,sea,4);L(arc(39,0,360),sea[1],4);L(arc(52,139,300),sea[9],3)
    ring(44,48,52,375,cu,4);L(arc(48,168,257),cu[9],2);L(arc(53,-49,73),sea[1],3)
    ring(52,59,143,303,cu,4);L(arc(59,161,246),cu[8],2);L(arc(56,151,230),cu[6],2)
    for t in [12,65,122,178,238,296]:
        x,y=arc(43,t,t)[0];circle(d,x,y,2,sea[1]);circle(d,x-1,y-1,1,cu[8])
    for n,r in enumerate([18,14,11,8,5]):
        circle(d,cx,cy,r,[sea[1],cu[5],cu[3],sea[2],sea[4]][n]);L(arc(r,174,263),[sea[7],cu[9],cu[7],cu[6],sea[8]][n],2)
    # The worn brake shoe overhangs the rim only on the load side. Top of the wheel catches mud.
    seat=bez((1646,687),((1650,658),(1673,642),(1696,642)),((1717,642),(1734,648),(1748,663)))
    L(seat,sea[1],9);L([(x,y-2) for x,y in seat],sea[4],5);L(seat[4:25],cu[8],2)
    stamp(im,P,1694,648,81,68,34,-23,-6,1,.022,4987)
    fern_at(im,1690,647,37,12,990,.025)
    tuber(im,1694,647,36,.014,812)
    for i,(pts,w) in enumerate([
      ([(1688,631),((1686,645),(1666,636),(1653,659)),((1646,670),(1654,686),(1644,695))],8),
      ([(1693,636),((1703,647),(1727,642),(1733,662)),((1735,673),(1744,677),(1740,688))],7),
      ([(1690,635),((1688,654),(1672,649),(1669,663)),((1666,677),(1674,678),(1667,689))],5)]):
        v=bez(*pts);L(v,gr[1],w)
        L([(x-1,y-1)for x,y in v[:29]],gr[3+i%2],w-3);L(v[4:18],gr[5],1)
        L(v[29:39],gr[2],2)
    for i,(x,y,r,h) in enumerate([(1660,654,12,18),(1671,645,7,12),(1710,644,9,19),(1722,651,11,11),(1648,680,6,9),(1739,678,5,9)]):
        fern_at(im,x,y+2,15,11,x,.05)
        stamp(im,P,x,y,h,r,int(r*.5),-3+i,1,1,.04,x)
    for x,y,h,sg in [(1654,658,24,-1),(1718,651,17,1),(1661,660,36,-1)]:
        a=bez((x,y),((x+sg*6,y+4),(x+sg*4,y+h*.75),(x+sg*3,y+h)))
        L(a,gr[2],2);L(a[2:10],gr[5])
    fern_at(im,1650,785,52,42,728,.03)
    fern_at(im,1730,771,33,26,799,.012)



def cabin_awning(im):
    d=ImageDraw.Draw(im);sea=tones('14172b','a6b4a0',12);cu=tones('312037','e4a27e',12)
    def L(p,c,w=1):line(d,p,c,w)
    # The cabin's awning is rolled copper over a dark liner, bent where water runs off to the left.
    roof=bez((1837,568),((1849,540),(1873,532),(1899,540)),((1910,544),(1919,551),(1926,564)))
    edge=bez((1926,564),((1901,551),(1886,548),(1860,558)),((1852,560),(1845,568),(1837,568)))
    pt(d,roof+edge,cu[4]);L(roof,cu[7],3);L(roof[3:19],cu[10],2);L(edge,sea[2],3)
    for a,b in [(8,33),(15,22),(23,12),(32,6)]:
        p=bez(roof[a],((roof[a][0]-1,roof[a][1]+4),(edge[b][0]-3,edge[b][1]-3),edge[b]))
        L(p,cu[3],2);L(p[:11],cu[9])

def service_flight(im,include_roof=True):
    """两根受力梯梁，后侧是工人抓的废索，前侧露出栓接踏步。"""
    d=ImageDraw.Draw(im);sea=tones('14172b','a6b4a0',12);cu=tones('312037','e4a27e',12)
    def L(p,c,w=1):line(d,p,c,w)
    def hinge(x,y,r):
        circle(d,x,y,r+1,sea[1]);circle(d,x,y,r,cu[5]);circle(d,x,y,max(1,r*.61),sea[2]);L([(x-r*.7,y-r*.56),(x,y-r*.81)],cu[9])
    # Corbels transfer the weight to the curved rib. The porch projects over the bend.
    p=bez((1955,599),((1942,604),(1921,622),(1912,637)),((1909,636),(1909,633),(1908,628)),((1916,606),(1910,603),(1898,598)))
    pt(d,p,sea[2]);L(p[:17],cu[6],3);L(p[23:],sea[5],2)
    for x,y in [(1909,604),(1915,628)]:hinge(x,y,3)
    for i,(x,y,u,v,n) in enumerate([(1820,767,1940,596,24),(1850,470,1982,350,18)]):
        def at(t,dx=0,dy=0):return (x+(u-x)*t+dx,y+(v-y)*t+dy)
        # Each bearing is concealed behind the load-carrying web. Edge is lit at the top left.
        p=bez(at(0,-11,0),(at(.13,1,0),at(.6,2,3),at(1,-3,2)))
        q=bez(at(1,12,6),(at(.75,12,6),at(.20,14,4),at(0,9,5)))
        pt(d,p+q,sea[2]);L(q,sea[1],3)
        for j in range(n):
            xx,yy=at(j/n);xx1,yy1=at((j+1)/n);l=(j*3+i)%7
            xx,yy,xx1,yy1=map(round,(xx,yy,xx1,yy1))
            # Light hits the rounded toe and stops on the vertical riser.
            pt(d,[(xx-3,yy),(xx1-3,yy),(xx1-3,yy1+1),(xx1+5,yy1+1),(xx1+5,yy+3),(xx-2,yy+3)],sea[2+l%3])
            L([(xx-3,yy),(xx1+4,yy)],(cu[8] if j in (2,3,8,11,18,19)else sea[7+l%3]),2)
            L([(xx-3,yy+1),(xx-2,yy+3),(xx+1,yy+3)],cu[4 if j%4 else 6],1)
        # A lap at each change of metal, with a pair of holes around the central mortise.
        for z,(a,b) in enumerate([(0,.288),(.288,.666),(.666,1)]):
            p=[at(a,3,5),at(b,4,4),at(b,10,6),at(a,10,7)]
            pt(d,p,sea[4 if z==1 else 3]);L(p[:2],sea[6 if z==1 else 5],2);L(p[2:],sea[1],2)
            for j in (a+.026,b-.026):
                xx,yy=at(j,7,5);circle(d,xx,yy,1,cu[7])
        # Four slung spans. One middle segment sags visibly where the hand rope has stretched.
        post=[]
        for j in [0,.24,.53,.81,1]:
            a=at(j,-2,0);b=at(j,-4 if j!=.53 else -7,-21 if j!=.53 else -18)
            L([a,b],sea[1],4);L([(a[0]-1,a[1]),(b[0]-1,b[1])],sea[7])
            post.append(b)
        for j,((ax,ay),(bx,by)) in enumerate(zip(post,post[1:])):
            slump=(6,9,5,4)[j]
            p=bez((ax,ay),((ax+5,ay+slump),(bx-9,by+slump+5),(bx,by)))
            L(p,sea[1],2);L(p[6:16],cu[6])
        for xx,yy in post:circle(d,xx,yy,2,sea[2]);circle(d,xx-1,yy-1,1,cu[8])
        a=bez((x-13,y+1),((x-5,y-9),(x+8,y-7),(x+12,y+3)))
        pt(d,a,sea[2]);L(a[:14],cu[6],2);hinge(x+5,y,3)
        hinge(u+5,v+6,4)
    if include_roof: cabin_awning(im)
    for x,y in [(1810,596),(1810,470)]:
        L([(x-9,y-6),(x-9,y+4),(x+5,y+4)],sea[2],5);hinge(x-7,y+3,3)
    # Around the slipway where the first tread is planted, leave one clear boot length.
    fern_at(im,1838,gy(1838)+1,21,19,6651,.012)
    stamp(im,P,1843,gy(1843),17,10,5,4,1,1,.02,8121)



def issued_slips(im):
    """宿舍镜头 (785,614)。只处理台内、出票位、台脚。雨篷和正门沿用原层。"""
    d=ImageDraw.Draw(im)
    sea=tones('101e2c','8bafa0',11); plum=tones('201c31','b0716b',10)
    card=tones('624049','f0c391',9)
    P=lambda p,c:pt(d,p,c)
    L=lambda p,c,w=1:line(d,p,c,w)
    B=bez
    # A bowed recessed back in place of the hole to the sky. The window head stops the light.
    a=B((1136,740),((1137,732),(1138,724),(1146,723)),((1165,723),(1189,723),(1207,724)),
        ((1212,725),(1213,733),(1214,741)))
    P(a+[(1211,745),(1136,746)],sea[1])
    inner=B((1141,739),((1140,731),(1145,726),(1150,726)),((1166,725),(1199,725),(1204,727)),
            ((1210,728),(1210,735),(1210,739)))
    P(inner,plum[2])
    P([(1142,737),(1144,730),(1150,727),(1174,727),(1161,732),(1151,738)],plum[3])
    P([(1155,730),(1171,727),(1197,727),(1207,731),(1209,738),(1186,738),(1173,732)],plum[1])
    L(inner[:13],sea[4],2);L(a[11:35],sea[2],2)
    # The folded shutter catches light at the leading edge, with the inner reveal behind.
    L(B((1136,741),((1139,734),(1136,728),(1143,723))),plum[4],4)
    L([(1136,739),(1137,732),(1138,729)],plum[7])
    # Heavy feet are socketed into the slope. Keep the rooted fern in the gap.
    for x,sg in ((1146,1),(1206,-1)):
        base=gy(x);y=757
        l=B((x-7,y),((x-5,y+5),(x-2,base-6),(x-6,base-2)),((x-7,base-1),(x-6,base),(x-4,base)))
        r=B((x+5,base),((x+7,base-1),(x+3,base-5),(x+3,base-8)),((x+4,y+4),(x+8,y+3),(x+11,y)))
        P(l+r,sea[2]);L([(x-4,y+4),(x-2,base-6),(x-4,base-3)],sea[5],2)
        P([(x-4,base-3),(x+4,base-4),(x+7,base),(x-7,base)],sea[3])
        L([(x-5,base-2),(x+1,base-3),(x+4,base-2)],sea[6])
        L([(x-5,base),(x+6,base)],sea[1])
    # Curved faceplate sits under a distinct working ledge. Lower return carries the load between the legs.
    a=B((1130,743),((1141,740),(1175,741),(1198,740)),((1213,740),(1217,741),(1218,745)))
    b=B((1218,745),((1218,755),(1213,762),(1203,762)),((1184,763),(1153,764),(1137,762)),((1131,761),(1129,752),(1130,743)))
    P(a+b,sea[2]);L(b[7:39],sea[1],2)
    p=B((1132,745),((1148,745),(1185,743),(1215,744)),((1214,754),(1209,758),(1202,759)),((1180,761),(1153,759),(1135,759)),((1133,755),(1132,751),(1132,745)))
    P(p,sea[4])
    P(B((1133,748),((1141,745),(1157,746),(1169,745)),((1163,749),(1155,753),(1152,759)),((1139,759),(1134,756),(1133,748))),sea[5])
    P(B((1175,758),((1182,751),(1194,752),(1203,745)),((1209,745),(1213,745),(1214,747)),((1213,755),(1204,759),(1196,759))),sea[3])
    L([(1138,759),(1154,760),(1161,760)],plum[4],2)
    L([(1141,758),(1148,759)],plum[6])
    # A worn timber ledge. The ticket holder is riveted behind the lip, within an arm's reach from the footpath.
    a=B((1129,742),((1135,739),(1156,740),(1173,739)),((1198,738),(1219,737),(1218,741)))
    b=B(a[-1],((1219,745),(1202,744),(1196,744)),((1179,745),(1144,744),(1131,746)),((1128,746),(1127,744),(1129,742)))
    P(a+b,plum[3]);L(b[2:44],sea[2],2);L(a,plum[6],2);L(a[4:16],card[5])
    L([(1189,740),(1207,739),(1214,740)],plum[5])
    # One clearly wound paper roll on a cradle. A single wide tail curls over the lip and ends at hand height.
    P([(1154,740),(1157,731),(1161,729),(1172,730),(1175,739),(1173,742),(1156,742)],sea[1])
    P([(1155,740),(1158,733),(1163,733),(1167,740)],sea[4])
    # The paper unwinds across a flat guide before falling at the front; keep a gap under the paper.
    P([(1163,727),(1172,728),(1181,733),(1183,737),(1182,741),(1174,739),(1162,733)],card[3])
    L([(1164,727),(1171,728),(1179,732),(1181,735)],card[6],2)
    for xx,col in [(1160,plum[4]),(1163,card[4])]:
        d.ellipse((xx-6,726,xx+6,738),fill=col)
    d.arc((1157,726,1169,738),125,302,fill=card[7],width=2)
    d.arc((1159,728,1167,736),190,482,fill=card[2])
    d.ellipse((1161,730,1165,734),fill=sea[1]);L([(1162,731),(1164,731)],sea[6])
    P([(1173,738),(1179,736),(1185,738),(1184,742),(1175,742)],sea[2])
    L([(1174,737),(1182,736),(1185,738)],sea[6])
    P([(1176,738),(1184,739),(1185,744),(1184,751),(1182,755),(1174,754),(1177,751)],plum[2])
    P([(1175,736),(1181,736),(1182,741),(1181,749),(1179,753),(1172,752),(1175,748),(1175,743)],card[5])
    P([(1175,736),(1181,736),(1182,740),(1175,741)],card[7])
    L([(1175,742),(1181,742)],card[3]);L([(1177,745),(1179,745)],plum[4])
    L([(1176,748),(1179,748)],card[3]);L([(1173,751),(1178,752)],card[7])
    return im


def rocker(im,x,y):
    """偏倒后卡在死点的两根摇腿。近腿是翻缘槽钢，背腿细且暗。"""
    d=ImageDraw.Draw(im);steel=tones('151c30','a8b799',12);rust=tones('302237','d89679',12)
    def L(p,c,w=1):line(d,p,c,w)
    def face(p,colors,fn):
        a,b=np.floor(np.min(p,axis=0)).astype(int);e,f=np.ceil(np.max(p,axis=0)).astype(int)+1
        yy,xx=np.mgrid[b:f,a:e];oilfill(im,int(a),int(b),p,fn(xx,yy),colors)
    for s in (1,-1):
        dx=(41 if s==1 else -31);xf=x+dx;yf=gy(xf);span=yf-y;w=9 if s==-1 else 6
        def g(t,a=0):
            return x+dx*t+s*math.sin(t*math.pi)*5+a,y+span*t
        def part(a,b,m,q):return [g(t,m+(q-m)*(t-a)/(b-a)) for t in np.linspace(a,b,44)]
        knot=part(.03,.9,-w*1.4,-w*.87)+bez(g(.9,-w*.87),(g(.963,-w),g(.94,-w*1.6),g(.992,-w*1.8)),(g(1,-5),g(1,6),g(.986,w*1.84)),(g(.97,w*1.77),g(.943,w),g(.89,w*.85)))
        knot+=part(.89,.03,w*.85,w*1.45)
        def value(X,Y):
            a=(Y-y)/span;v=X-x-a*dx-s*np.sin(a*np.pi)*5
            return 3.45-s*.67+1.18*np.cos((v+2)*.34)+.44*np.sin(Y/12+X*.1)-.97*a
        face(knot,steel,value);L(knot[:39],steel[6 if s==-1 else 4],2);L(knot[-40:],steel[1],2)
        L(part(.12,.86,-w*.55,-w*.47),steel[2],3);L(part(.21,.47,-w*.72,-w*.69),rust[6],2)
        for t in (.186,.825):
            pts=bez(g(t,-w-1),(g(t+.023,-w*.6),g(t+.02,w*.8),g(t+.012,w+1)))
            L(pts,steel[1],6);L(pts,rust[5],3);L(pts[:8],rust[8])
        shoe=bez((xf-19,yf+1),((xf-17,yf-8),(xf-8,yf-9),(xf-8,yf-15)),((xf-1,yf-17),(xf+8,yf-15),(xf+9,yf-11)),((xf+12,yf-3),(xf+17,yf-4),(xf+18,yf+2)))
        face(shoe,steel,lambda X,Y:3.7+np.sin(X*.35+Y*.12));L(shoe[:24],steel[7],2)
        for r,k in [(6,steel[1]),(4,rust[5]),(2,steel[2])]:circle(d,xf,yf-8,r,k)
    # A single off-centre journal, with a heavy liner and socket on the compressed side.
    for r,c in [(16,steel[1]),(14,steel[4]),(11,rust[4]),(8,rust[6]),(6,steel[1]),(4,steel[3])]:circle(d,x,y,r,c)
    for r,ix in [(15,steel[8]),(9,rust[9]),(5,steel[6])]:
        L([(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(2.76,4.64,19)],ix,2)
    for j in (-1,1):
        u=x+8*j
        vine(d,(u,y+10),[((u-1,y+20),(u+1,y+22),(u+j*5,y+31))],3,rust[3],rust[6])

def worn_bearings(im):
    d=ImageDraw.Draw(im);steel=tones('16182d','a5b195',12);rust=tones('2c1c32','f3ad82',12)
    def L(a,c,w=1):line(d,a,c,w)
    def radial(r,a,b):
        return [(WEST_AXLE[0]+r*math.cos(t),WEST_AXLE[1]+r*math.sin(t))for t in np.linspace(a,b,50)]
    # The winding band has slipped down at the left. Keep the inner spokes readable.
    a=bez((1654,733),((1655,740),(1662,745),(1668,750)),((1676,757),(1674,766),(1666,768)),((1659,769),(1657,764),(1660,761)))
    L(a,steel[1],7);L(a,rust[5],4);L([(x-1,y-1)for x,y in a[5:26]],rust[8])
    for r,a,b,p,k in [(49,2.44,3.55,rust[8],1),(50,1.39,2.15,steel[5],2),(45,5.72,6.05,rust[7],1),(51,.23,.86,rust[4],3),(40,4.14,4.61,steel[6],2),(17,1.46,3.16,steel[5],2)]:
        L(radial(r,a,b),p,k)
    for r,c in [(9,steel[1]),(7,rust[6]),(5,rust[3]),(3,steel[2])]:
        p=[(WEST_AXLE[0]+r*math.cos(k*math.pi/3+.17),WEST_AXLE[1]+r*math.sin(k*math.pi/3+.17))for k in range(6)]
        pt(d,p,c)
        if r==7:L(p[3:6],rust[9],2)
    p=bez((1706,641),((1711,643),(1719,645),(1722,649)))
    L(p,gr[2],4);L(p[:11],gr[4],2)
    # Worn planks and a rail that ends at the stair post, clear of the opening.
    L([(1917,596),(1917,581),(1920,578),(1935,576)],steel[2],3);L([(1918,580),(1923,578),(1935,576)],steel[7])
    under=bez((1782,636),((1810,618),(1812,596),(1861,601)),((1825,605),(1821,630),(1782,636)))
    pt(d,under,steel[3]);L(under[2:17],steel[7],2);L(under[24:],rust[6],3)
    for x,y in ((1802,627),(1826,606)):
        circle(d,x,y,4,steel[1]);circle(d,x,y,2,rust[6]);circle(d,x-1,y-1,1,rust[9])
    # A short run of waterlogged felt overhangs the open side of the cabin.
    lip=bez((1834,568),((1845,572),(1848,559),(1865,557)),((1892,548),(1915,560),(1923,565)))
    L(lip,steel[1],5);L(lip,rust[5],3);L(lip[2:17],rust[9])
    for j in (0,1):
        x=1836+j*3;p=bez((x,568),((x-1,573),(x+2,577),(x,581-j*4)))
        L(p,steel[2],2);L(p[3:9],steel[6])
    fern_at(im,1830,599,18,11,669,.07)
    stamp(im,P,1829,597,16,10,6,-1,1,1,.04,554)
    for j in (6,15,19):
        x=1820+5*j;y=round(767-171*j/24)
        L([(x-2,y),(x+4,y)],rust[9],2)
    for y in range(477,589,10):
        L([(1803,y-1),(1808,y-1)],rust[7 if y%30==7 else 5])
    for i,(x,sg) in enumerate([(2014,-1),(2086,1),(2192,-1),(2264,1)]):
        u=x+sg*14;y=gy(u)
        fern_at(im,u,y+1,27,14+(i%3)*3,x,.024)
        if i!=2:stamp(im,P,u+sg*3,y,13+x%6,9-i,5,sg*2,2,1,.018,x+32)
    # The ladder spans the torn-out bay; this is the only wall tie, where the rolled rib actually crosses it.
    p=bez((1816,552),((1821,554),(1829,554),(1838,550)))
    L(p,steel[2],4);L(p[:15],steel[6],2)
    for x,y in ((1817,552),(1836,551)):
        circle(d,x,y,3,steel[1]);circle(d,x-1,y-1,1,rust[8])
    for j in range(2,17):
        x=round(1850+132*j/18);y=round(470-120*j/18)
        L([(x-3,y+1),(x+4,y+1)],steel[3],2)
        L([(x-3,y),(x+4,y)],rust[8 if j in (3,4,11,12) else 6] if 1<j<5 or 9<j<14 else steel[7])
    # The cable eye pulls on the cast shoulder, its socket wears down on one side.
    L(bez((1846,449),((1844,448),(1841,451),(1842,455)),((1842,461),(1847,466),(1849,471))),steel[3],3)
    L([(1843,451),(1842,453),(1842,456)],rust[8])



def foreground_tufts():
    for x,high,breadth in ((72,37,92),(337,34,65),(883,36,64),(1786,28,48),(3090,40,79),(3268,43,79),(3320,26,54)):
        spr=Image.new('RGBA',(214,88));F.thicket(spr,P,103,81,breadth,high,x+131,0,True)
        yield spr,x-103,round((gy(round(x/1.4))-205)*1.4+272)

def full():
    ls=backgrounds(); im=ls['main'];d=ImageDraw.Draw(im)
    for i,(x,h,r,rise,lean,tilt,age) in enumerate([(40,188,80,45,-8,-8,1),(87,77,34,19,7,5,0),(287,132,58,41,9,-6,0),(365,74,48,20,-8,4,2),(560,118,81,22,20,-9,2),(641,44,20,16,-2,4,1),(904,53,24,15,-1,-3,0),(1490,105,52,33,8,-7,2),(2360,114,77,33,-12,-7,2),(2460,158,57,46,13,9,0)]):
        if x>=680:stamp(im,P,x,gy(x)+4,h,r,rise,lean,tilt,age,.025,471+i)
    for xx,s in ((492,.38),(668,.80),(795,.69),(1471,.76),(2413,1.5)): discarded(d,xx,gy(xx)+2,s)
    packing(d,682,gy(682));packing(d,806,gy(806));bell(im);roots_on_bell(im);stairs(d);stoppers(d);platform_return(im)
    for x,w,h,k in buildings:
        town(im,x,w,h,k);recovered(im,x,w,h,k)
    emblem(d,1259,711);shaft_gate(im);peatsoil(im);stitches(im);orchard(im);wetroad(im)
    town_petals(im);public_scale(im);mechanism_finish(im)
    # Narrow foreground only at intermittent wetland and quay edges.
    issued_slips(im);brake_garden(im);service_flight(im)
    fringe(ls['front']);foreground_leaf(ls['front'])
    tufts=list(foreground_tufts())
    for spr,left,y in tufts:
        ls['front'].alpha_composite(spr,(left,y-81))
    worn_bearings(im)
    # Independent mounds have banked sides and a low folded face. Even the lowest camera cannot see a cut edge.
    bank=blank('front');dr=ImageDraw.Draw(bank);deep=tones('0e0f20','233949',8)
    for i,(x,w) in enumerate([(31,93),(115,65),(337,68),(529,90),(756,71),(883,73),(1415,73),(1457,72),(1786,68),(2340,72),(3079,109),(3268,89),(3336,95)]):
        y=round((gy(round(x/1.4))-205)*1.4+268)
        prof=[(x+u,y+round(1.8*math.sin(u/11+i)+.8*math.sin(u/4)+38*(abs(u)/w)**2.1))for u in range(-w,w+1)]
        # Both sides continue below the last reachable camera, including on a slope.
        prof=[(x-w-42,y+130),(x-w-13,y+61)]+prof+[(x+w+13,y+61),(x+w+43,y+130)]
        dune(dr,prof,bank.height,deep[1])
        lo=[(a,b+6+3*math.cos((a+x)*.054))for a,b in prof]
        pt(dr,prof+lo[::-1],deep[3]);line(dr,prof[w-21:w+12],deep[5],2)
        for j in (-1,1):
            v=bez((x+6*j,y),((x+j*18,y+12),(x+j*29,y+5),(x+j*43,y+23)))
            line(dr,v,deep[2],4);line(dr,v[:11],deep[4],2)
    # Seat the individual roots in the peat before any overlapping leaves are composited.
    soil=np.asarray(bank.getchannel('A'))>0
    for spr,left,y in tufts:
        roots=left+np.flatnonzero(np.asarray(spr)[81,:,3])
        for a in roots:
            u=int(a)
            if not 0<=u<bank.width or soil[y,u]:continue
            depth=int(np.flatnonzero(soil[y:,u])[0])
            assert depth<=18,(u,y,depth)
            line(dr,[(u,y),(u,y+depth)],gr[1])
            if depth>1:line(dr,[(u,y+1),(u-2,y+depth+1)],deep[3],2)
    bank.alpha_composite(ls['front']);ls['front']=bank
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
def check_rear_arm(draw=broken_drum):
    """单独渲染后梁，轮子和两只地脚不能帮它通过检查。"""
    x0,y0=1660,93
    panel=Image.new("RGBA",(650,685))
    draw(panel,x0,y0)
    alpha=np.asarray(panel.getchannel("A"))==255
    cx,cy=WEST_AXLE
    # Require a seated pin and a solid diagonal load path as far as the full-width rib.
    def occupied(x,y):
        return alpha[y-y0,x-x0]
    yy,xx=np.mgrid[-14:15,-14:15]
    disk=xx*xx+yy*yy<=14*14
    miss=int((~occupied(cx+xx,cy+yy)&disk).sum())
    t=np.arange(61)[:,None];cross=np.arange(-6,7)[None,:]
    neck=occupied(cx+t+cross,cy-t+cross)
    gaps=int(np.count_nonzero(~neck.all(1)))
    print('西绞轮后梁，轴座缺失像素',miss,'，61 个横截面中有空隙的截面',gaps)
    assert not (miss or gaps),'西绞轮后梁没有连续接到轴座'
    return panel

def root_gaps(front):
    """沿每丛单独绘出的根脚直查到画布底。叶尖互相搭接不算扎根。"""
    alpha=np.asarray(front.getchannel('A'))==255
    gaps=[];count=0
    for spr,left,y in foreground_tufts():
        xs=left+np.flatnonzero(np.asarray(spr)[81,:,3])
        for x in xs[(xs>=0)&(xs<front.width)]:
            count+=1
            holes=np.flatnonzero(~alpha[y:,x])
            if holes.size:gaps.append((int(x),y+int(holes[0]),len(holes)))
    print('七簇近草，根脚列',count,'，下方透底列',len(gaps))
    return gaps

def assembly(name,layer,draw,anchors=(),out=None):
    """画在空白图上，保留每个断片。禁止靠后景填满或用形态学膨胀过关。"""
    from snowfield_art import components
    panel=blank(layer)
    draw(panel)
    box=panel.getbbox()
    assert box is not None,name
    crop=panel.crop(box)
    if out:save(crop,out/(name+'.png'))
    labels,n=components(np.asarray(crop.getchannel('A'))==255,wrap=False)
    counts=np.bincount(labels.ravel())[1:].tolist()
    print(name,'独立绘制的连通块像素',counts)
    assert n==1,(name,'断件',counts)
    for x,y in anchors:
        assert panel.getpixel((x,y))[3]==255,(name,'缺少接点',x,y)
    return panel

def check_hook(draw=backstreet):
    # The J of the small hoist must remain joined along edges at native scale.
    street=blank('mid')
    draw(street)
    hook=street.getchannel('A').crop((891,525,898,539))
    assert hook.getpixel((5,0))==255
    ImageDraw.floodfill(hook,(5,0),96)
    assert hook.getpixel((1,10))==96 and not np.any(np.asarray(hook)==255), '绞轮棚吊钩仅角点相接'
    print('绞轮棚吊钩从钢索到钩尖四连通')

def check_subassemblies(ls,out=None):
    check_hook()
    panel=check_rear_arm()
    if out:save(panel,out/'后梁.png')
    assembly('港口和系泊船','far',shipping_horizon,[(798,217),(801,217),(736,174)],out)
    assembly('西轴两脚','main',lambda im:brake_garden(im,feet_only=True),
             [WEST_AXLE,(1670,gy(1670)),(1736,gy(1736))],out)
    assembly('西绞轮','main',brake_garden,[WEST_AXLE],out)
    for x,y in [(2045,616),(2223,505)]:
        assembly('摇架'+str(x),'main',lambda im:rocker(im,x,y),
                 [(x,y)]+[(u,gy(u)-8) for u in (x-31,x+41)],out)
    assembly('地磅','main',public_scale,[(1347,757),(1392,757),(1325,762)],out)
    assembly('领票窗','main',issued_slips,out=out)
    assembly('井门','main',shaft_gate,out=out)
    def access(im):
        stairs(ImageDraw.Draw(im))
        ladder_landings(im)
        service_flight(im,include_roof=False)
    stops=[(1820,767),(1945,602),(1850,470),(1987,356),(2010,216),(2230,172)]
    for x,y in ((1810,596),(1810,470),(2010,350)):
        stops.extend([(x-8,y+3),(x+7,y+3)])
    stairs_only=assembly('梯道不含墙和屋顶','main',access,stops,out)
    seats=blank("main")
    ladder_landings(seats)
    for x,y in [(1810,596),(1810,470),(2010,350)]:
        for u in (x-8,x+7):
            assert seats.getpixel((u,y+5))[3],('梯脚无承托',u,y+5)
            assert all(stairs_only.getpixel((u,v))[3] for v in range(y-7,y+6)),('梯脚断开',u,y)
    gaps=root_gaps(ls['front'])
    assert not gaps,gaps

def export_tiles(ls,folder):
    """对照实际导出文件。四倍检查图只换底色，素图和空白部分仍纳入索引。"""
    from hashlib import md5
    audit={}
    for name,drawn in ls.items():
        path=OUT/(name+'.png')
        with Image.open(path) as src:im=src.convert('RGBA')
        assert np.array_equal(np.asarray(im),np.asarray(drawn)),('正式层与脚本不一致',name)
        chunks={}
        for y in range(0,im.height,208):
            for x in range(0,im.width,352):
                rect=(x,y,min(im.width,x+368),min(im.height,y+224))
                tile=im.crop(rect)
                filename=f'{name}_{x}_{y}.png'
                empty=tile.getbbox() is None
                chunks[filename]={'rect':rect,'transparent':empty}
                if empty:continue
                mat=Image.new('RGB',tile.size,'#e7d9c4' if name in ('front','main','mid') else '#393449')
                mat.paste(tile,mask=tile.getchannel('A'))
                save(mat.resize((tile.width*4,tile.height*4),Image.Resampling.NEAREST),folder/name/filename)
        audit[name]={'md5':md5(path.read_bytes()).hexdigest(),'size':im.size,'tiles':chunks}
    (folder/'索引.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')

def check(ls,out=None):
    check_subassemblies(ls,out/'部件' if out else None)
    for k,s in speeds.items():
        assert ls[k].size==size(s)
        assert set(np.unique(np.array(ls[k].getchannel('A'))))<={0,255}
    for cam in cams.values():
        result=check_image(np.asarray(comp(ls,cam)),'block_room');print(report(result,str(cam[:2])))
        assert all(row['level']!='FAIL' for row in result)
    # Label unexpanded native masks. Diagonal pixel contact is allowed; a one-pixel gap is a real gap.
    from snowfield_art import components
    for plane in ('far','midfar','mid','main','front'):
        mask=np.asarray(ls[plane].getchannel('A'))>0
        labels,_=components(mask,wrap=False)
        attached=np.unique(labels[-1]);unbound=int((mask & ~np.isin(labels,attached[attached!=0])).sum())
        print(plane,'原生八连通未连底实体像素',unbound);assert unbound==0
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--preview',action='store_true')
    a.add_argument('--review')
    a.add_argument('--check',action='store_true')
    a.add_argument('--audit',action='store_true',help='逐层核对正式图，导出四倍分块和独立构件并运行全部检查')
    args=a.parse_args()
    ls=full()
    if args.preview: outputs(ls)
    if args.review:outputs(ls,args.review)
    if args.audit:
        folder=PRE/'分层复查'
        export_tiles(ls,folder)
        check(ls,folder)
    elif args.check:check(ls)

