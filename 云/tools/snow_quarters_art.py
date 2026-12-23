"""《云》冰脉城 · 归班街（2026-12-07）。冰层凿床，风管养市，工棚改学校，楼下以同一壶水浇花。
指定 AI Oscar .venv/bin/python -B tools/snow_quarters_art.py --design / --thumbs / --preview / --review r1_before / --check。
纵向以三街各自的岩板为基准，横向从极远冷光、冰层、对岸住宅、供水廊、后街到路面与近处遮挡。
自选很亮稿（thumb_bright）。沿用阴天白天的冷丁香紫灰和右上方冰光，杏色归炉火；造型用不规则嵌冰洞、扭曲折铁和连片采光翼。
"""
from pathlib import Path
import sys,math,json,hashlib
from random import Random
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,"/Users/jiamulin/Desktop/程序programs/AI Oscar")
import oscarkit
from oscarkit.palette import from_lch,to_lab,oklab_to_srgb,srgb_to_oklab
from oscarkit.checks import check_image,report
import snowfield_art as S
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/snow_quarters';PRE=OUT/'_preview';DES=OUT/'_design'
W,H,B=2400,1320,440
SC={'sky':0.,'ridge':.06,'far':.18,'midfar':.38,'mid':.62,'main':1.,'front':1.36}
def wid(k):return 480+math.ceil((W-480)*SC[k])
def dims(k):return wid(k),H
def save(im,f):
    if f.relative_to(ROOT).as_posix() in json.loads((ROOT/'art/手改清单.json').read_text())['files']:raise RuntimeError(f)
    f.parent.mkdir(parents=True,exist_ok=True);im.save(f)
def qs(p):return [(int(round(a)),int(round(b))) for a,b in p]
def P(d,p,c):d.polygon(qs(p),fill=c)
def L(d,p,c,w=1):d.line(qs(p),fill=c,width=w,joint='curve')
def E(d,x,y,r,s,c):d.ellipse((round(x-r),round(y-s),round(x+r),round(y+s)),fill=c)
def R(d,x,y,r,b,c):d.rectangle((round(min(x,r)),round(min(y,b)),round(max(x,r)),round(max(y,b))),fill=c)
def curve(p,*segs):
    ps=[p]
    for a,b,c in segs:
        n=max(5,round(sum(math.dist(i,j) for i,j in ((p,a),(a,b),(b,c)))*.68))
        for t in np.linspace(0,1,n+1)[1:]:ps.append(tuple(round((1-t)**3*i+3*t*(1-t)**2*j+3*t*t*(1-t)*k+t**3*l) for i,j,k,l in zip(p,a,b,c)))
        p=c
    return ps
def off(p,x=0,y=0):return [(i+x,j+y) for i,j in p]
def arch(x,y,w,h,peak=.48):
    return curve((x,y),((x+.008*w,y-h*.59),(x+w*.17,y-h),(x+peak*w,y-h)),((x+w*.84,y-h),(x+w*.99,y-h*.6),(x+w,y)))
def band(d,line,a,b,c):P(d,off(line,0,a)+off(line,0,b)[::-1],c)
@lru_cache(None)
def mix(a,b,t):
    return tuple(map(int,oklab_to_srgb(((1-t)*to_lab(a)+t*to_lab(b))[None])[0]))
def ramp(l,u,h,v,c,a,n=13):
    return [tuple(from_lch(l+(u-l)*t,c+(a-c)*t,h+(v-h)*t)) for t in np.linspace(0,1,n)]
I=ramp(.19,.93,287,334,.034,.022,17)
S1=ramp(.143,.795,270,316,.029,.029,15)
A=ramp(.245,.946,334,441,.034,.084,15)
F=ramp(.209,.846,256,291,.048,.03,15)
G=ramp(.232,.82,218,130,.034,.079,13)
V=ramp(.205,.79,292,362,.043,.073,13)
ts=[[(0,293),(116,308),(218,336),(448,336),(586,318),(716,318),(862,279),(1030,231),(1132,231),(1288,251),(1450,267),(1612,267),(1788,309),(1952,309),(2120,252),(2253,252),(2400,270)],
    [(0,275),(210,255),(461,255),(678,321),(1030,321),(1212,242),(1314,242),(1480,289),(1560,306),(1863,306),(2010,296),(2160,272),(2400,272)],
    [(0,316),(166,291),(571,291),(717,330),(925,330),(1130,283),(1260,283),(1390,308),(1513,308),(1664,251),(2010,251),(2195,289),(2400,289)]]
def gy(i,x):
    vs=ts[i];j=max(1,min(len(vs)-1,int(np.searchsorted([v[0] for v in vs],x))))
    a,b=vs[j-1];c,d=vs[j];t=max(0,min(1,(x-a)/(c-a)))
    return int(round(b+(d-b)*t*(.3+.7*t*(3-2*t))))
rowdata=[[('west',42),('black',356),('duct',675),('crest',1050),('cold',1500),('clinic',1872),('cold_stair',2197),('east',2358)],
    [('beds',42),('worker',392),('school',866),('work_stair',1262),('queue',1533),('market',1816),('meal',2234),('bar',2358)],
    [('lawn',42),('rich',432),('garden',847),('rich_stair',1216),('ramp',1487),('arcade',1908),('tea',2220),('dinner',2358)]]
N={};paths=[]
for i,row in enumerate(rowdata):
    for name,x in row:N[name]=[x,B*i+gy(i,x)]
    for (a,x),(b,r) in zip(row,row[1:]):
        ps=[[j,B*i+gy(i,j)] for j in range(x,r,5)]+[N[b]]
        paths.append(dict(a=a,b=b,kind='walk',points=[pt for j,pt in enumerate(ps) if j==0 or j==len(ps)-1 or not ps[j-1][1]==pt[1]==ps[j+1][1]]))
doors=[dict(at=a,to='snow_spindle',entry=b) for a,b in zip('cold black worker market rich arcade'.split(),'iceroom pawn workers shop home mall'.split())]
doors+=[dict(at=a+'_stair',to='snow_stair',entry=b) for a,b in zip(('cold','work','rich'),('cold','work','rich'))]
land=[[(0,758,291),(75,162,106),(263,102,76),(474,134,96),(1090,660,245),(1777,214,133),(2136,122,148)],
      [(28,254,192),(309,305,146),(689,389,175),(1201,122,148),(1450,650,209),(2121,214,115)],
      [(117,455,204),(662,383,186),(1155,122,148),(1460,780,246),(2238,150,113)]]
def cam(i,x):
    x=int(x);y=gy(i,x)+B*i
    return (max(0,min(W-480,x-200)),y-203,(x,y))
C={k:cam(i,x) for i,ss in enumerate([{'0':200,'300':500,'640':840,'风道':344,'风口':709,'冰窟':1386,'候诊':1840,'晾衣':2120},{'夜班':209,'排屋':465,'学校':798,'过街':1192,'配给':1705,'宵夜':2106},{'高管':327,'花园':763,'泉水':1130,'商廊':1657,'晚餐':2118}]) for k,x in ss.items()}
def design():
    for out in [DES,PRE]:
        out.mkdir(parents=True,exist_ok=True);(out/'.gdignore').touch(exist_ok=True)
    (OUT/'walk.json').write_text(json.dumps(dict(size=[W,H],spawn='cold',nodes=N,paths=paths,doors=doors,actions=[],effects=[dict(kind='fog',p=[1310,226]),dict(kind='heater',p=[1582,244],size=[33,17])],layers=[dict(name=k,speed=[s,1]) for k,s in SC.items()],cameras=C),ensure_ascii=False,indent=1)+'\n')
    im=Image.new('RGB',(W,H),I[14]);d=ImageDraw.Draw(im)
    for i,line in enumerate(land):
        y=i*B
        for j,(a,w,h) in enumerate(line):
            z=y+gy(i,a+w//2)
            if i==0 and j==0 or i==2 and j==3:P(d,arch(a,z+60,w,h+45,.36),I[7])
            elif i==0 and j==4:P(d,[(a-20,z+40),(a+37,z-h+30),(a+202,z-h),(a+w-46,z-h+49),(a+w,z+50)],I[8])
            else:P(d,[(a,z+65),(a,z-h+28),(a+24,z-h),(a+w-10,z-h+13),(a+w,z-h+31),(a+w,z+65)],S1[7] if i<2 else A[7])
        prof=[(x,gy(i,x)+y) for x in range(W)]
        P(d,prof+[(W,y+B-1),(0,y+B-1)],S1[3]);L(d,prof,A[11],5)
    for door in doors:
        x,y=N[door['at']];R(d,x-18,y-62,x+18,y,S1[1]);E(d,x,y-10,7,7,A[13])
    save(im,DES/'布局.png')
def thumbs():
    for a,name in [(0,'mid'),(1,'bright')]:
        im=Image.new('RGB',(480,270),I[8+a*5]);d=ImageDraw.Draw(im)
        for x,y,w in [(0,91,77),(48,138,76),(118,61,86),(205,124,60),(268,77,108),(402,46,95)]:
            P(d,[(x-5,210),(x,y+18),(x+w*.28,y),(x+w-6,y+5),(x+w,212)],I[6+a*4]);L(d,[(x+11,y+22),(x+16,y+13),(x+w*.5,y+10)],I[8+a*4],3)
        m=236 if a else 122
        P(d,[(m-43,216),(m-24,155),(m+11,82),(m+55,61),(m+69,34),(m+168,15),(m+221,41),(m+250,182),(m+276,220)],I[4+a*2])
        for x,y,r in [(m+60,137,50),(m+142,97,51),(m+159,198,62),(m+221,143,23)]:
            P(d,arch(x-r,y,2*r,r*.85),S1[2]);L(d,[(x-r+6,y),(x+r-2,y)],I[9+a*3],4)
            R(d,x-7,y-18,x+18,y-3,A[7+a*3]);L(d,[(x+5,y-19),(x+5,y)],S1[4],3)
        line=[(0,196),(80,195),(150,201),(223,205),(322,205),(412,218),(480,218)]
        P(d,line+[(480,270),(0,270)],S1[2]);L(d,line,I[10+a*4],7)
        L(d,[(0,45),(72,78),(148,91),(m+47,82)],S1[2],2)
        for j,x in enumerate([75,106,146]):P(d,[(x-6,79+j*5),(x+7,79+j*5),(x+12,112+j*7),(x-4,114+j*7)],V[4+j])
        im.paste(chen(),(172,149),chen());save(im,PRE/'thumbs'/('thumb_'+name+'.png'))
def chen():return Image.open(ROOT/'art/characters/chen/chen_oscar.png').crop((7*68,0,8*68,60)).convert('RGBA')
if __name__=='__main__' and '--design' in sys.argv:design();sys.exit()
if __name__=='__main__' and '--thumbs' in sys.argv:thumbs();sys.exit()

# All plates are drawn at 1x. Each street is bounded by the rock slab belonging to that level.
def local(k='main'):return Image.new('RGBA',(wid(k),B))
def light(im,x,y,rx,ry,col,strength=.4,steps=6,clip=None):
    x1,y1,x2,y2=max(0,round(x-rx)),max(0,round(y-ry)),min(im.width,round(x+rx)+1),min(im.height,round(y+ry)+1)
    if x1>=x2 or y1>=y2:return
    a=np.array(im.crop((x1,y1,x2,y2)));yy,xx=np.mgrid[y1:y2,x1:x2]
    lev=np.maximum(0,1-((xx-x)/rx)**2-((yy-y)/ry)**2)**2
    if clip is not None:lev*=clip(xx,yy)
    l=(np.rint(lev*steps)/steps*strength)[...,None]
    a[:,:,:3]=np.rint(a[:,:,:3]*(1-l)+np.array(col)*l).astype('u1')
    a[a[:,:,3]==0,:3]=0
    im.paste(Image.fromarray(a),(x1,y1))
def shade(im,p,pal,f):
    x,y=zip(*p);l=max(0,math.floor(min(x)));u=max(0,math.floor(min(y)));r=min(im.width,math.ceil(max(x))+1);b=min(im.height,math.ceil(max(y))+1)
    if r<=l or b<=u:return
    mask=Image.new('L',(r-l,b-u));P(ImageDraw.Draw(mask),off(p,-l,-u),255)
    v,h=np.mgrid[u:b,l:r]
    a=np.array(pal,np.uint8)[np.clip(np.rint(f(h,v)),0,len(pal)-1).astype(int)]
    im.paste(Image.fromarray(a),(l,u),mask)
def field(x,y):
    return np.sin(x*.031+y*.009)+.48*np.sin(.13*x-.029*y+.74*np.sin(x*.068))+.37*np.cos(.20*y+.03*x)+.28*np.cos(.3*x-.15*y)
def rope(d,p,c,w=1):
    # Every elbow shares an edge, even where a fine cord turns against the light.
    if w>1:L(d,p,c,w);return
    for (a,b),(x,y) in zip(qs(p),qs(p)[1:]):
        if a==x or y==b:L(d,[(a,b),(x,y)],c);continue
        n=max(abs(a-x),abs(b-y));u,v=a,b
        for j in range(1,n+1):
            m,h=round(a+(x-a)*j/n),round(b+(y-b)*j/n);L(d,[(u,v),(m,v),(m,h)],c);u,v=m,h
def glint(d,p,c,w=1):
    if len(p)>1:L(d,p,c,w)
def env(i,k):
    im=local(k);d=ImageDraw.Draw(im);ww=im.width;rng=Random(1198+SC[k]*100+i*55)
    if k=='sky':
        pale=[I[15],mix(I[15],A[13],.13),mix(I[14],A[13],.48)][i]
        pal=[mix(I[7+i],pale,j/18) for j in range(19)]
        shade(im,[(0,0),(ww,0),(ww,B),(0,B)],pal,lambda x,y:17.8-((x-331)/115)**2-((y-178)/47)**2+field(x*.33,y*.13)*.99)
        return im
    if k=='ridge':
        # Folded ice under the mine. Bright outer tips share a dark rooted lateral seam.
        prof=[(x,round(58+23*math.sin(.023*x+i)+12*math.cos(.044*x)+6*math.sin(.08*x))) for x in range(ww)]
        P(d,[(0,0),(ww,0)]+prof[::-1],I[10])
        x=-34
        while x<ww+32:
            w=rng.randint(35,99);q=rng.choice([72,106,139,173,200])+rng.randrange(-15,20);a=x+rng.randint(-18,14)
            c=rng.choice([10,11,12]);r=rng.randint(5,18)
            p=curve((x-w,0),((x-w+3,42),(a-w*.53,q*.68),(a-20,q-17)),((a-12,q-9),(a-4,q+1),(a+r,q)),((a+r+9,q-11),(x+w*.50,28),(x+w,0)))
            P(d,p,I[c]);P(d,[(x+21,0),(a+1,q*.61),(a-1,q-23),(a+r,q),(a+r+7,q-21),(x+23,69 if q>94 else 30),(x+34,0)],mix(I[c],I[14],.57))
            P(d,[(x-23,0),(a-20,q-17),(a-14,q-13),(a-9,q-26),(x-15,q*.53),(x-4,0)],mix(I[c],I[8],.23))
            if q>147:
                P(d,[(a+9,q-62),(a+14,q-21),(a+18,q-33),(a+21,q-92)],I[13])
                L(d,[(a-7,q-38),(a+1,q-24),(a+4,q-27)],I[12],2)
            x+=rng.randint(23,104)
        light(im,342,182,335,230,I[16] if i<2 else A[13],.43)
        return im
    if k=='far':
        # Distant opposing ice mantle, three large basins with one or two broken flanks each.
        prof=[(x,round(224+22*math.sin(x/59+i)+6*math.sin(x/13))) for x in range(ww)]
        P(d,prof+[(ww,B),(0,B)],I[9])
        for j in range(7):
            a=round(j*ww/6)+rng.randint(-62,32);w=rng.randint(44,116);z=rng.randrange(73,186)
            if j in (1,5):z-=34
            f1=rng.randint(12,40);e=rng.randint(-39,20);cx=a+e
            profile=[(a-w,302),(a-w+6,z+100),(cx-w*.56,z+64),(cx-w*.45,z+34),(cx-10,z+8),(cx+5,z),(cx+f1,z+9),(cx+w*.50,z+59),(a+w-8,z+108),(a+w,283)]
            c=mix(I[10],I[14],rng.choice([.19,.35,.43]))
            P(d,profile+[(a+w,B),(a-w,B)],c)
            P(d,[(cx-10,z+8),(cx+5,z),(cx+f1,z+9),(cx+f1-6,z+24),(cx+f1-2,z+61),(a+12,242),(cx+3,z+47)],mix(c,I[15],.5))
            P(d,[(cx-10,z+8),(cx-1,z+64),(a+5,232),(a-5,204),(cx-18,z+75),(cx-28,z+30)],mix(c,I[8],.26))
            P(d,[(cx+f1,z+9),(cx+.56*w,z+62),(a+w-12,z+106),(a+w*.62,226),(cx+f1-2,z+61)],mix(c,I[13],.33))
            L(d,[(cx+4,z+1),(cx+f1-1,z+10),(cx+f1-3,z+17)],I[14],2)
            if j%3!=0:
                P(d,[(a-w,269),(cx-39,z+63),(cx-26,z+38),(cx-19,z+46),(a-22,253)],mix(c,I[14],.36))
        P(d,prof+[(ww,B),(0,B)],I[9])
        light(im,389,202,494,185,I[15] if i<2 else A[13],.29)
        return im
    if k=='midfar':
        # The inhabited opposite rim catches the artificial sky on its bevels.
        floor=[255,262,267][i]
        prof=[(x,round(floor+16*math.sin(x*.013+i)+4*math.cos(x*.029))) for x in range(ww)]
        P(d,prof+[(ww,B),(0,B)],I[8])
        for j in range(20):
            x=round(j*(ww/19)-18+rng.randrange(-34,28));w=rng.randint(57,135);y=prof[max(0,min(ww-1,x))][1];t=y-rng.randint(29,139)
            cp=mix(I[7+rng.randrange(2)],I[12],rng.choice([.31,.47,.54]))
            peak=rng.randint(10,w-22)
            p=curve((x-12,y+63),((x-9,t+53),(x+4,t+14),(x+peak,t+4)),((x+w-11,t-19),(x+w-6,t+15),(x+w+10,y+57)))
            P(d,p,cp);L(d,p[len(p)//3:len(p)*3//5],mix(cp,I[14],.45),2)
            P(d,[(x+peak,t+4),(x+peak-3,t+14),(x+11,t+59),(x-5,y+14),(x+6,y+39),(x+20,t+43)],mix(cp,I[7],.22))
            depth=rng.randint(13,19)
            for z in range(t+29,y-4,depth):
                xx=x+(14 if z<t+51 else 8);r=x+w-(15 if z<t+54 else 7)
                if r-xx<16:continue
                if rng.random()>.26:
                    L(d,[(xx-1,z+9),(r,z+9)],mix(cp,I[6],.24),3)
                    for h in range(xx+2,r-5,j%5+8):
                        c=mix(cp,I[5] if rng.random()>.19 else A[12],.29)
                        if rng.random()>.3:R(d,h,z,h+rng.randint(2,5),z+rng.randint(4,8),c)
                else:
                    r0=round(.77*r+.23*xx);L(d,[(xx,z+6),(r0,z+6)],mix(cp,I[6],.37),6)
                    L(d,[(xx,z+2),(r0,z+2)],mix(cp,I[13],.32))
        if i==0:
            for j in (283,343,407):
                p=arch(j-109,268,241,161+j%41,.53)
                for u in (j-109,j+132):
                    R(d,u-12,234,u+11,316,I[6]);R(d,u+4,237,u+10,316,I[8])
                for w,clr in ((24,I[6]),(19,I[8]),(10,I[7])):L(d,p,clr,w)
                L(d,off(p,0,-6),I[10],3)
                for k0 in (0.19,.71):
                    u,v=p[round(len(p)*k0)];L(d,[(u-7,v-9),(u+8,v+9)],I[6],4)
        if i==1:
            for x in range(560,870,73):
                v=(x-560)//73
                lift=[15,19,22,19,11][v]
                P(d,[(x-10,314),(x-10,184-lift),(x+3,145-lift),(x+68,179-lift),(x+71,314)],I[7])
                L(d,[(x-7,173-lift),(x,145-lift),(x+59,176-lift)],I[10],4)
                P(d,[(x+1,157-lift),(x+51,181-lift),(x+1,182-lift)],mix(I[12],A[13],.53))
                for u in range(x+8,x+48,11):L(d,[(u,159-lift+(u-x)*.48),(u,182-lift)],I[8],2)
                for y in [188-lift,214-lift]:
                    R(d,x-4,y+1,x+58,y+12,I[6]);R(d,x+1,y+2,x+54,y+9,I[8])
                    for a in range(3):R(d,x+4+18*a,y+2,x+6+18*a,y+10,I[6])
                R(d,x-9,179-lift,x-6,287,I[9])
        coast=[(x,round(y-5+7*math.sin(.031*x)+2*math.cos(.082*x))) for x,y in prof]
        P(d,coast+[(ww,B),(0,B)],I[7]);band(d,coast,0,5,I[8])
        if i==2:light(im,605,187,709,243,A[13],.34)
        return im
    # mid: real seats, posts, chimneys and a low inclined shore rather than a second ground line.
    floor=np.asarray([gy(i,(x-76)/.62) for x in range(ww)])
    prof=[(x,round(floor[x]-24+17*math.sin(x/128))) for x in range(ww)]
    P(d,prof+[(ww,B),(0,B)],I[6])
    for j in range(13):
        x=round(j*ww/12+rng.randrange(-62,73));y=prof[max(0,min(ww-1,x))][1];w=rng.randrange(34,120);h=rng.randrange(31,94)
        w=max(48,w);h=h if j%4!=0 else h+22
        a=x-w*.34;peak=x+rng.randrange(-w//4,w//4)
        if i==0:p=curve((x-w,y+83),((x-w+4,y-11),(x-w*.53,y-h+10),(peak,y-h)),((x+31,y-h-4),(x+w-11,y-24),(x+w,y+89)))
        elif i==1:p=curve((x-w,y+90),((x-w,y-18),(x-w+10,y-h+24),(a,y-h+8)),((x+3,y-h-14),(x+w*.66,y-h+5),(x+w-9,y-h+16)))+[(x+w,y+86)]
        else:p=arch(x-w,y+60,w*2,h+43,.39)
        cp=mix(I[6],I[8],rng.choice([.26,.52,.70]));hi=mix(cp,I[12],.43)
        P(d,p+[(x+w,B),(x-w,B)],cp);L(d,p[len(p)//3:len(p)*2//3],hi,3)
        if i==0:
            P(d,[(x+9,y-h+6),(x+w*.46,y-h+21),(x+w*.61,y+7),(x+26,y-24)],mix(cp,I[10],.37))
        for b in range(y-h+40,y+6,24):
            r=min(39,int(w*.51));start=x-r+5
            if r<20 or b>y:continue
            if j%3!=2:
                pl=curve((start,b+1),((x-7,b-2),(x+3,b+2),(x+r-2,b)))
                band(d,pl,0,4,I[5])
                for m in range(start+3,x+r-13,14 if i==0 else 18):
                    P(d,arch(m,b,11,14 if i!=1 else 9),I[5])
                    c=mix(cp,A[12],.47) if rng.random()<.40 else I[7]
                    R(d,m+2,b-6,m+7,b-2,c)
            else:
                r1=x+int(.53*r);P(d,arch(start,b,r1-start,16),I[6]);L(d,[(start,b),(r1,b)],hi,2)
        if j%3==0 and i==1:
            u=x+12;R(d,u-4,y-h-13,u+2,y-h+10,I[5]);R(d,u-6,y-h-15,u+5,y-h-12,I[8])
    if i<2:
        for a,b,y,h in ([(35,382,130,75),(587,995,104,62),(1102,1660,138,86)] if not i else [(120,585,135,60),(740,1136,151,39),(1255,1628,127,53)]):
            for x in (a,b):
                R(d,x-8,y-23,x+6,372,I[5]);R(d,x-1,y-22,x+5,350,I[7]);L(d,[(x-9,y-20),(x+7,y-20)],I[9],4)
            p=curve((a,y),((a+(b-a)*.26,y+h),(b-65,y+h),(b,y-5)))
            for k1,clr,w in [(2,I[5],5),(0,I[8],2),(12,I[6],2)]:L(d,off(p,0,k1),clr,w)
            for j in (.13,.47,.77):
                x,y0=p[round(len(p)*j)];R(d,x-1,y0-1,x+1,y0+19,I[5]);L(d,[(x-4,y0+19),(x+4,y0+19)],I[5],3);R(d,x-2,y0+20,x+2,y0+24,A[10])
    else:
        for x,y,w,h in [(30,293,240,142),(308,340,201,145),(692,289,412,166),(931,332,484,199),(1443,330,293,146)]:
            p=arch(x,y,w,h,.44)
            for j in (0,7,18):L(d,off(p,0,j),I[7 if j else 9],4)
            for j in np.linspace(.13,.85,6):
                a,b=p[int(j*len(p))];L(d,[(a,b+2),(a-8,366)],I[7],3)
    cp=[(x,round(t+8+5*math.sin(.017*x)+1.6*math.sin(.081*x))) for x,t in prof]
    P(d,cp+[(ww,B),(0,B)],I[5]);band(d,cp,0,3,I[7])
    if i==2:light(im,775,182,1170,230,A[13],.31)
    else:light(im,800,107,735,192,I[13],.2)
    return im

# Practical metalwork, lamps and glazed recesses.
def cap(d,x,y,r,col=S1):
    E(d,x,y+1,r+1,r+1,col[2]);E(d,x,y,r,r,col[6]);L(d,[(x,y-r),(x+r,y-1)],col[9])
def strut(d,x,y,u,v,w,p=S1,s=5):
    a,b=u-x,v-y;ll=max(1,math.hypot(a,b));a,b=b/ll,-a/ll
    if a-b<0:a,b=-a,-b
    L(d,[(x,y),(u,v)],p[s-2],w+2);L(d,[(x,y),(u,v)],p[s],w)
    L(d,[(x+a*w*.26,y+b*w*.26),(u+a*w*.26,v+b*w*.26)],p[s+2],max(1,int(w*.23)))
def post(d,x,y,z,w,p=S1,s=5):
    r=w//2
    for m,n,k in [(0,1,-2),(.19,.85,-1),(.41,.81,0),(.65,.82,2),(.81,.93,1)]:
        R(d,x-r+round(m*w),y,x-r+round(n*w),z,p[s+k])
    for a in [y+4,z-5]:
        R(d,x-r-2,a-3,x+r+2,a+2,p[s-2]);R(d,x-r,a-2,x+r+2,a,p[s+1])
        if r>4:cap(d,x+1,a,1,p)
def roof(d,p,w=9,pal=S1,s=5):
    band(d,p,0,w+4,pal[s-3]);band(d,p,-1,w-2,pal[s]);band(d,p,0,max(1,int(w*.23)),pal[s+2]);glint(d,off(p[len(p)//2:3*len(p)//4],0,-1),pal[min(s+5,len(pal)-1)],2)
def bulb(im,x,y,arm=14,k=0):
    d=ImageDraw.Draw(im)
    rope(d,[(x,y-arm),(x,y-7)],S1[3],2);light(im,x,y,44 if not k else 63,45 if not k else 72,A[11],.43)
    P(d,[(x-8,y-4),(x-3,y-9),(x+2,y-10),(x+8,y-4)],A[3])
    R(d,x-4,y-3,x+4,y+6,A[8]);R(d,x-2,y-3,x+2,y+5,A[13]);L(d,[(x-5,y+6),(x+5,y+6)],A[4],2)
    L(d,[(x-1,y-1),(x+1,y-2),(x+1,y+2)],mix(A[14],I[16],.42),2)
def room(im,x,y,w,h,power=0,shape=0):
    d=ImageDraw.Draw(im)
    def path(a):
        l=x+a;r=x+w-a;z=y-a;t=y-h+a
        if shape==0:return curve((l,z),((l-1,z-h*.44),(l+2,t+15),(l+w*.16,t+6)),((l+w*.34,t-3),(r-w*.21,t+1),(r-w*.14,t+4)),((r+2,t+10),(r-2,z-18),(r,z)))
        if shape==1:return [(l,z),(l,t+11),(l+9,t+1),(r-16,t),(r-2,t+7),(r,z)]
        return curve((l,z),((l-2,t+18),(l+4,t+6),(l+18,t+2)),((l+w*.4,t-2),(r-12,t),(r-7,t+10)),((r-1,t+20),(r-1,z-6),(r,z)))
    p=path(0);P(d,p,I[9 if not shape else 6])
    p=path(2);P(d,p,S1[2]);L(d,p[:max(2,len(p)//3)],S1[5],3)
    p=path(6);pal=A if power>0 else S1
    shade(im,p,pal,lambda a,b:1.6+power*1.33+(.75+power*1.15)*np.maximum(0,1-((a-x-.58*w)/(.46*w))**2-((b-y+.36*h)/(.68*h))**2)+field(a,b)*.23+.56*np.sin((a-x)*.048))
    L(d,[(x+4,y-5),(x+w-7,y-5)],pal[4],3)
    P(d,[(x-3,y-3),(x+8,y-4),(x+w+2,y-5),(x+w,y+2),(x+5,y+4)],S1[4]);L(d,[(x+2,y-3),(x+w//2,y-3),(x+w-5,y-4)],I[10],2)
def pot(d,x,y,s=1,p=A):
    E(d,x,y-6*s,7*s,5*s,p[4]);P(d,[(x-6*s,y-6*s),(x-4*s,y),(x+3*s,y),(x+6*s,y-6*s)],p[5])
    E(d,x,y-9*s,5*s,2*s,p[8]);E(d,x,y-10*s,4*s,1*s,p[2])
    L(d,[(x+4*s,y-7*s),(x+2*s,y-3*s)],p[9],max(1,round(2*s)))
def jar(d,x,y,h=11,p=G,j=0):
    w=max(2,round(h*.23));a=y-h
    P(d,[(x-w+1,y),(x-w,y-h*.54),(x-1,a+3),(x-1,a),(x+1,a),(x+1,a+3),(x+w,y-h*.54),(x+w-1,y)],p[3+j])
    L(d,[(x+1,a+4),(x+w-1,y-h*.56),(x+w-1,y-3)],p[7+j]);L(d,[(x-1,a),(x+1,a)],A[8],2)
    if h>=13:R(d,x-w+1,y-6,x+w-1,y-4,A[9])
def plank(d,x,y,w,h=6,p=A):
    P(d,[(x-1,y+1),(x+3,y),(x+w,y),(x+w-2,y+h-1),(x+w*.29,y+h+1),(x+2,y+h)],p[3]);L(d,[(x+1,y+2),(x+w*.36,y+1),(x+w-1,y+1)],p[6],2);L(d,[(x+w*.6,y),(x+w-2,y)],p[9])
def table(d,x,y,w,h=24,p=A):
    for u in [x+5,x+w-8]:
        R(d,u,y-h,u+3,y,p[3]);L(d,[(u+3,y-h+4),(u+3,y-1)],p[6])
    plank(d,x,y-h,w,5,p)
def book(d,x,y,w,n,seed):
    rng=Random(seed);R(d,x,y-n*21-2,x+w,y,A[2])
    for k in range(n):
        for a in range(x+4,x+w-5,5):
            h=rng.randrange(9,18);z=y-k*21-1
            col=rng.choice([I,V,G,A]);j=rng.randrange(3,6)
            R(d,a,z-h,a+3,z,col[j]);L(d,[(a+2,z-h+3),(a+2,z-3)],col[j+2])
        plank(d,x-1,y-k*21-1,w+2,3)
    R(d,x,y-21*n,x+2,y,A[4]);R(d,x+w-2,y-21*n,x+w,y,A[5]);plank(d,x-2,y-n*21-4,w+4,4)
def body(d,x,y,h=43,face=1,cl=S1,act='walk',capmode=0):
    # Feet are the support datum. Seated masters bend at the hip; the carrying arm and hand change with the load.
    s=h/48
    def pt(a,b):return (x+face*round(a*s),y+round(b*s))
    def p(ps,c):P(d,[pt(*q) for q in ps],c)
    def l(ps,c,w=1):L(d,[pt(*q) for q in ps],c,max(1,round(w*s)))
    t=7 if act=='sit' else 0
    if t:
        p([(-6,-15),(-3,-18),(12,-15),(15,-5),(18,-4),(18,0),(10,0),(7,-10),(-5,-8)],S1[2]);l([(7,-12),(10,-10),(13,-3)],S1[5],3)
    else:
        p([(-6,-17),(0,-17),(0,-7),(-1,-1),(-9,-1),(-9,-3),(-6,-6)],S1[1])
        p([(0,-15),(6,-16),(5,-5),(9,-3),(9,0),(2,0),(1,-6)],S1[2]);l([(4,-13),(4,-6)],S1[5],2)
    def q(ps,c):p([(a,b+t) for a,b in ps],c)
    def m(ps,c,w=1):l([(a,b+t) for a,b in ps],c,w)
    b=-21 if t else -12
    q([(-10,b),(-8,-29),(-5,-36),(1,-38),(7,-33),(8,b-4),(4,b),(-4,b+1)],cl[2])
    q([(-7,b-1),(-6,-30),(0,-37),(6,-32),(7,b-3),(2,b),(-2,-24),(-4,b)],cl[4])
    q([(2,-34),(6,-32),(6,b-4),(3,b-2),(2,-23),(-3,-27)],cl[6])
    q([(-3,-43),(2,-45),(6,-41),(6,-39),(8,-38),(5,-35),(1,-35),(-4,-38)],A[7]);m([(4,-42),(5,-39)],A[10],2)
    q([(-7,-36),(-7,-43),(-3,-48),(2,-49),(7,-45),(7,-43),(1,-42),(-1,-37)],cl[3])
    q([(-6,-43),(-3,-47),(2,-48),(6,-45),(0,-45)],cl[6])
    if capmode==1:m([(-6,-42),(3,-44),(9,-43)],A[8],3);m([(4,-45),(6,-45)],A[12],2)
    if capmode==2:q([(-7,-36),(-9,-29),(-5,-27),(-3,-42)],A[2])
    m([(-5,-35),(1,-33),(6,-35)],V[7] if cl!=V else I[9],3)
    if act=='show':arm=[(-4,-31),(1,-24),(17,-35)];end=(19,-36)
    elif act in ('cup','sit'):arm=[(-5,-30),(-1,-22),(9,-26)];end=(10,-26)
    elif act=='carry':arm=[(-5,-30),(-4,-18),(7,-16)];end=(8,-16)
    else:arm=[(-5,-30),(-6,-23),(-4,-15)];end=(-4,-14)
    m(arm,cl[2],7);m(arm,cl[5],4);m([arm[-1],end],A[8],3)
    if act=='carry':
        u,v=pt(10,-9);l([(8,-16),(13,-14),(12,-8)],A[7],2);pot(d,u,v+round(s*7),s,S1)
    if act=='cup':
        m([(9,-30),(6,-30),(6,-26),(9,-26)],A[9])
        q([(8,-32),(15,-32),(14,-26),(10,-25),(9,-27)],A[10]);m([(9,-31),(14,-31)],A[4]);m([(13,-29),(13,-27)],A[13])
def cloth(d,x,y,n=1,p=V,w=23):
    s=w/23
    def a(ps):return [(x+round(a*s),y+round(b*s)) for a,b in ps]
    if n==0:
        P(d,a([(-10,0),(10,0),(14,33),(5,37),(-8,34)]),p[4]);P(d,a([(-8,0),(-1,0),(-4,32),(-7,31)]),p[6]);L(d,a([(-7,29),(10,31)]),p[7],2);return
    P(d,a([(-4,0),(4,0),(13,5),(19,25),(13,28),(8,15),(9,36),(-1,39),(-12,34),(-8,15),(-16,25),(-20,22),(-11,4)]),p[2])
    P(d,a([(-4,1),(3,1),(12,6),(15,18),(10,11),(7,13),(7,34),(1,35),(-2,16),(-6,34),(-9,32),(-8,8),(-16,22),(-18,21),(-10,5)]),p[5])
    P(d,a([(2,5),(7,8),(5,20),(6,32),(2,34)]),p[7]);L(d,a([(-5,1),(0,6),(5,1)]),I[10],2)
    L(d,a([(-5,26),(-1,25)]),p[8],2)
def laundry(d,x,y,u,v,which):
    p=curve((x,y),((x+(u-x)*.31,y+32),(x+(u-x)*.6,v+25),(u,v)))
    rope(d,p,S1[2],2)
    for idx,(f,n,pa,w) in enumerate(which):
        a,b=p[int(f*len(p))];cloth(d,a,b,n,pa,w);L(d,[(a-2,b-2),(a-2,b+3)],A[7],2)
    for a,b in ((x,y),(u,v)):cap(d,a,b,3)

def door(im,i,name):
    x,y=N[name];y-=B*i;d=ImageDraw.Draw(im);public=name.endswith('stair');w=26 if public else 22;h=76 if public else 67
    p=A if i==2 else S1
    for j,n in enumerate([2,6,1,4,2]):
        a=w+10-j*3;c=h+10-3*j
        pts=[(x-a,y+2),(x-a,y-c+16),(x-a+6,y-c+7),(x-5,y-c),(x+a-12,y-c+2),(x+a,y-c+13),(x+a,y+4)]
        P(d,pts,p[n]);L(d,pts[1:5],(I if not i else p)[n+3],2)
        if j==4:
            shade(im,pts,S1,lambda u,v:1+np.maximum(0,2.54-((u-x-7)/13)**2-((v-y+14)/28)**2))
    R(d,x-w+4,y-h+20,x-w+11,y-3,p[4]);R(d,x+w-9,y-h+19,x+w-6,y-3,p[6])
    L(d,[(x-w+10,y-h+22),(x-w+10,y-10)],p[8],2)
    P(d,[(x-w+14,y-8),(x-1,y-13),(x+w-5,y-12),(x+w,y),(x-w-2,y)],p[5])
    for q in [-w-2,w+2]:
        R(d,x+q-2,y-h+18,x+q+2,y-h+32,A[4]);R(d,x+q-1,y-h+19,x+q+1,y-h+28,A[12])
        light(im,x+q,y-h+25,26,26,A[12],.26)
    if public:
        L(d,[(x-11,y-64),(x-5,y-64),(x-5,y-69),(x+1,y-69),(x+1,y-74),(x+8,y-74)],A[13],2)
    else:
        P(d,[(x-7,y-57),(x,y-64),(x+8,y-57),(x,y-54)],I[11])
        P(d,[(x-3,y-57),(x,y-61),(x+3,y-57)],S1[3])
    L(d,[(x-w-3,y-3),(x-7,y-3),(x+2,y-5),(x+w,y-5)],p[7],3)
def portal(im,i,x):
    d=ImageDraw.Draw(im);y=gy(i,x);p=(F,S1,A)[i]
    a=x-62;b=x+61;top=y-142+i*10
    pp=curve((a,y+18),((a-12,top+51),(a+7,top+7),(x+5,top)),((b-4,top-4),(b,top+31),(b+5,y+15)))
    shade(im,pp,p,lambda u,v:3.5+(u-a)*.02+field(u,v)*.45+1.2*np.cos((u-x)/26)+np.clip((v-top)/19,0,1)-np.maximum(0,(v-y+36)/18))
    glint(d,pp[len(pp)//3:len(pp)*2//3],p[9],4)
    for j in (-1,1):post(d,x+j*46,y-85,y+10,10,p,5)
    roof(d,curve((a+4,y-91),((x-18,y-102),(x+24,y-103),(b+3,y-94))),8,p,6)
    bulb(im,x,y-89,12)
    if not i:
        for b,h in [(x-51,24),(x-42,12),(x+37,16),(x+43,23)]:icicle(d,b,y-89,5,h)
    door(im,i,('cold_stair','work_stair','rich_stair')[i])
def icicle(d,x,y,w,h):
    P(d,[(x-w,y),(x+w,y-2),(x+w*.64,y+h*.34),(x-1,y+h),(x-w*.64,y+h*.42)],I[9])
    P(d,[(x+1,y),(x+w,y-1),(x+1,y+h*.61),(x,y+h*.77)],I[14])
def shale(im,x,y,w,h,seed,p=I,base=5):
    d=ImageDraw.Draw(im);r=Random(seed)
    outline=curve((x-w,y+56),((x-.90*w,y-h*.42),(x-.68*w,y-h*.74),(x-.31*w,y-h*.93)),((x-w*.03,y-h*1.08),(x+w*.51,y-h*.96),(x+w*.61,y-h*.81)),((x+w*.94,y-h*.42),(x+.89*w,y-h*.34),(x+w,y+56)))
    outline=[(u+round(2.3*math.sin(v*.079+seed)+1*math.cos(v*.28)),v+round(1.6*math.sin(u*.089)+.85*math.sin(u*.24))) for u,v in outline]
    def lit(u,v):
        a=(u-x)/w;b=(v-y)/h;k=u+.14*(v-y)+6*np.sin((v-y)*.037+seed)
        return base+1.8*a-2.9*b+np.round(.96*np.sin(.063*k)+.53*np.sin(.133*k+.9*np.sin(v*.04)))+.42*field(u*.82,v*.75)-1.52*np.maximum(0,1+(v-y)/22)
    shade(im,outline,p,lit)
    glint(d,outline[int(len(outline)*.31):int(len(outline)*.69)],p[min(len(p)-1,base+5)],3)
    glint(d,off(outline[int(len(outline)*.40):int(len(outline)*.62)],0,2),p[min(len(p)-1,base+7)],2)
    for j in range(int(w/22) if h>40 else 0):
        u=r.randint(x-int(w*.56),x+int(w*.55));v=r.randint(y-int(h*.61),y-20)
        a=r.randint(4,13);b=r.randint(5,17)
        ps=[(u-a,v-b),(u-2,v-3),(u+4,v),(u+3,v+6),(u+6,v+13)]
        L(d,ps,p[base+1]);L(d,off(ps[1:4],2,-1),p[min(len(p)-1,base+4)])
def market_stall(im,x,y,w,h,style,seed):
    d=ImageDraw.Draw(im);p=[V,F,A,G][style];rng=Random(seed)
    # Nobody displays goods on a loose top. Shelf, back curtain, countertop and front feet are independent.
    for u,k in [(x+9,0),(x+w-9,7)]:post(d,u,y-h+k-5,y+11,7)
    c=curve((x+8,y-h+6),((x+w*.24,y-h+18),(x+w*.57,y-h+27),(x+w-9,y-h+10)))
    pp=c+[(x+w-8,y-17),(x+9,y-13)]
    shade(im,pp,p,lambda u,v:2.4+.9*np.cos((u-x)*.21)+.3*np.sin(v*.08)-np.maximum(0,(v-y+38)/20))
    for u in (x+18,x+w-21):
        P(d,[(u-5,y-h+3),(u+9,y-h+12),(u+2,y-57),(u+8,y-26),(u-7,y-22),(u-4,y-47)],p[4])
        L(d,[(u+1,y-h+17),(u-2,y-61),(u+2,y-39)],p[6],2)
    ps=curve((x-7,y-h+9),((x+24,y-h-12),(x+w*.59,y-h+12),(x+w+6,y-h+3)))
    end=curve((x-6,y-h+21),((x+30,y-h+13),(x+w*.5,y-h+36),(x+w+10,y-h+25)))
    P(d,ps+end[::-1],p[6]);L(d,ps,p[8],3)
    for j in (.16,.49,.80):
        u,v=ps[int(len(ps)*j)];a,b=end[int(len(end)*j)]
        P(d,[(u-3,v+2),(u+4,v+3),(a+12,b),(a-6,b)],p[5])
    L(d,end,p[3],3);glint(d,off(end[len(end)//3:len(end)*2//3],0,-2),p[8])
    bulb(im,x+w-(43 if style==1 else 25),y-h+(33 if style==1 else 42),23)
    table(d,x+5,y,w-10,31,S1)
    plank(d,x+7,y-3,w-14,10,S1)
    body(d,x+w*(.32 if style==0 else .45),y-3,52,-1 if style%2 else 1,F if style!=1 else V,'cup' if style==0 else 'carry',style%3)
    P(d,[(x+9,y-28),(x+w-10,y-27),(x+w-11,y-5),(x+11,y-8)],p[3])
    R(d,x+16,y-24,x+w-18,y-12,p[4]);plank(d,x+2,y-32,w-5,6)
    if style in [0,3]:
        for j in range(5):
            a=x+w*.52+j*9
            if a<x+w-11:jar(d,a,y-32,rng.randint(10,19),G if j%2 else A,j%3)
        pot(d,x+24,y-32,1.13,S1)
    if style==1:
        for a in (x+23,x+w-23):
            bearing(d,a-8,y-32,8+int(a)%4,seed+a)
    if style==2:
        for j in range(7):
            a=x+w-20-j*9;E(d,a,y-36,7,4,A[8]);L(d,[(a,y-39),(a+2,y-38)],A[12])
    light(im,x+w-25,y-h+44,w*.52,h*.68,A[11],.21)
def bed(d,x,y,w):
    for q in [0,w-5]:
        R(d,x+q,y-30,x+q+4,y,A[3]);R(d,x+q+3,y-30,x+q+4,y,A[6])
    plank(d,x,y-12,w)
    E(d,x+w-16,y-17,12,5,I[11])
    p=curve((x-2,y-10),((x+2,y-27),(x+14,y-20),(x+w-26,y-21)),((x+w-13,y-20),(x+w-25,y-9),(x+w-18,y-7)))
    P(d,p,V[4]);L(d,p[:int(len(p)*.78)],V[7],2)
def stove(d,x,y):
    R(d,x-11,y-26,x+11,y-3,S1[2]);R(d,x-9,y-23,x+8,y-8,A[4]);R(d,x-7,y-21,x+6,y-10,A[9]);P(d,[(x-6,y-10),(x-2,y-20),(x-1,y-16),(x+4,y-19),(x+5,y-10)],A[13]);R(d,x-13,y-28,x+13,y-26,S1[6])
    for u in [x-8,x+7]:R(d,u-1,y-4,u+2,y,S1[3])
    pot(d,x+2,y-28,.82,S1)
def cold(im):
    d=ImageDraw.Draw(im)
    # The original 3/4 barrel was broken open along the track. Its back skin remains attached to the west piers.
    p=arch(-98,394,853,337,.45)
    q=arch(-48,381,737,279,.48)
    shade(im,p+[(756,432),(-98,432)],S1,lambda x,y:4.82+2.2*np.sin((y-x*.04)/69)+.38*field(x,y)-.000009*(x-392)**2)
    for j in [0,19,38]:
        z=arch(-98+j,394,853-2*j,337-j,.45)
        L(d,z,S1[2],15);L(d,z,S1[6],9);L(d,z,I[9],2)
    # Slots cut out of the disused lining reveal the opposite rim.
    for j,(x,z,w,h) in enumerate([(9,234,143,76),(179,200,156,80),(369,198,147,75),(531,245,83,79)]):
        p0=arch(x,z,w,h,.56);P(d,p0,S1[2]);P(d,arch(x+7,z-6,w-14,h-12,.54),(0,0,0,0));L(d,p0,S1[8],3)
        for u in [x+w*.31,x+w*.68]:L(d,[(u,z-h*.94),(u,z)],S1[4],4)
        plank(d,x-3,z-1,w+5,7,S1)
    for x,y,v in [(165,121,327),(350,91,344),(525,117,331),(643,166,335)]:
        post(d,x,y,v,18)
        for q in (-1,1):strut(d,x,y+58,x+q*29,y+21,7)
    for x,y,w,h,typ in [(3,304,137,93,1),(148,335,151,112,0),(412,337,132,107,3),(551,321,106,91,1)]:
        market_stall(im,x,y,w,h,typ,x)
    for x in (129,311,397,573):
        body(d,x,gy(0,x),44+x%7,1 if x%3 else -1,F if x%2 else V,'carry',1)
    door(im,0,'black')
    # A real crossbar spans between these posts; the luminaire hangs from its lowest joint.
    p=curve((644,208),((698,257),(781,215),(903,155)))
    for x,y in [(900,151),(777,203)]:
        post(d,x,y,gy(0,x)+6,8)
    L(d,p,S1[3],3);bulb(im,781,p[min(range(len(p)),key=lambda j:abs(p[j][0]-781))][1]+19,21)
    shale(im,1114,254,126,109,119,base=5)
    shale(im,1461,292,384,267,84,base=5)
    shale(im,1227,269,147,173,76,base=6)
    shale(im,1694,308,121,201,33,base=6)
    for k,(x,y,w,h,b) in enumerate([(1243,163,135,76,1),(1412,129,173,89,1),(1557,195,136,80,0),(1132,238,149,77,0),(1293,258,165,92,2),(1539,269,154,79,2)]):
        room(im,x,y,w,h,b,0)
        if k in (0,1,3):
            sleep(d,x+14,y-6,w*.51)
            if k!=3:bulb(im,x+w-27,y-h+34,24)
            else:cloth(d,x+w-36,y-h+15,1,S1,23)
        elif k==2:
            plank(d,x+15,y-26,w-36)
            for j in range(5):jar(d,x+22+13*j,y-26,11+j%3*2,S1)
        if k==4:
            table(d,x+18,y-6,72,26);pot(d,x+49,y-32,1.05);body(d,x+132,y-6,46,-1,F,'cup',2);bulb(im,x+50,y-h+31,25)
        if k==5:
            stove(d,1582,y-6);body(d,x+86,y-6,48,-1,V,'cup',1);light(im,1582,y-20,60,52,A[12],.48)
        for j in range(4):
            u=x+9+j*7;icicle(d,u,y+2,2+(j%2),4+(j*13+k*9)%14)
    door(im,0,'cold')
    post(d,968,124,gy(0,968)+5,10);strut(d,940,gy(0,940)+5,969,192,7)
    laundry(d,966,128,1246,119,[(.13,1,F,27),(.34,0,V,24),(.65,1,S1,31),(.79,1,F,20)])
    shale(im,1912,312,153,126,999,base=5)
    room(im,1815,292,153,79,2,2)
    sleep(d,1830,286,67);body(d,1926,286,50,-1,F,'cup',2);bulb(im,1899,244,23)
    R(d,1860,196,1866,211,I[13]);R(d,1855,201,1871,206,I[13])
    for x,h,a in [(1784,49,'carry'),(1810,33,'walk'),(1968,48,'cup'),(1995,45,'walk')]:body(d,x,gy(0,x),h,1 if x<1860 else -1,S1 if x%2 else F,a,x%3)
    portal(im,0,2197)
    laundry(d,1932,210,2161,164,[(.25,1,V,21),(.45,0,S1,20),(.62,1,F,26),(.82,0,I,17)])
    shale(im,2395,286,118,154,37,base=6)

def factory(im,x,y,w,h,kind):
    d=ImageDraw.Draw(im);t=y-h
    top=curve((x-9,t+43),((x+24,t+12),(x+26,t+8),(x+.38*w,t+1)),((x+.58*w,t-2),(x+.77*w,t+13),(x+w+8,t+26)))
    shade(im,top+[(x+w,y+60),(x,y+60)],S1,lambda a,b:5+.39*field(a,b)+np.clip((a-x)/w,0,1)*2-.8*np.cos((b-t)*.083)-np.clip((b-y+55)/24,0,3)-1.7*np.maximum(0,1-(b-t)/50))
    roof(d,top,9,S1,6)
    for u in (x+8,x+w-9):
        post(d,u,t+(42 if u<x+40 else 30),y+34,13)
    for j in range(4):
        u=x+23+(w-48)*j/4
        if kind!='class':
            R(d,u,t+39,u+18,t+44,S1[4]);L(d,[(u,t+45),(u+17,t+45)],S1[8])
def houses(im):
    d=ImageDraw.Draw(im)
    factory(im,25,270,254,192,'beds');factory(im,313,268,305,161,'row')
    for x,y,w,h in [(48,189,198,66),(48,264,199,68),(433,254,147,81)]:
        room(im,x,y,w,h,int(y>200),1)
        for u in range(x+11,x+w-60,81):sleep(d,u,y-6,68)
        if y==264:body(d,162,y-6,46,1,F,'carry',1)
        if w<170:bulb(im,x+w-32,y-h+29,24)
    roof(d,[(27,187),(101,186),(193,190),(275,186)],8)
    post(d,255,126,262,8);door(im,1,'worker')
    laundry(d,252,140,374,153,[(.18,0,F,20),(.51,1,V,22),(.8,1,I,18)])
    for x,h in [(287,33),(321,41),(572,42)]:body(d,x,gy(1,x),h,1 if x!=321 else -1,V if x==287 else F,'cup',0)
    # School: slate board and an exposed seam, low benches, children turning to the teacher.
    factory(im,686,321,396,184,'class')
    for x in [724,787,855,924,998]:
        P(d,[(x,198),(x,174),(x+48,169),(x+48,198)],S1[2]);P(d,[(x+4,193),(x+4,177),(x+42,174),(x+43,193)],mix(I[13],A[10],.43))
        highwindow(d,x,198,49,28,x)
    room(im,716,316,335,111,2,1)
    R(d,919,222,1021,271,A[4]);R(d,921,225,1017,268,G[1])
    for u,v in [(926,248),(934,253),(952,252)]:
        L(d,[(u,v),(u+16,v-7),(u+29,v-4),(u+41,v-12),(u+61,v-8)],G[7 if u==934 else 5],2)
    E(d,995,238,7,7,I[10]);E(d,994,239,5,5,G[1])
    plank(d,914,268,111,4);body(d,912,311,56,1,F,'show',2)
    for x,h,p in [(753,34,V),(824,39,F),(870,36,S1)]:
        table(d,x-13,311,25,12);body(d,x,311,h,1,p,'sit',0);table(d,x+8,311,23,19);L(d,[(x+8,291),(x+23,291)],I[14],2)
    book(d,731,310,21,3,333);bulb(im,837,239,27);bulb(im,1019,237,25)
    for u in (714,1057):post(d,u,201,325,11)
    portal(im,1,1262)
    # Shed in two spans. A service skylight, a long counter and a real queue.
    y=306
    for j,(x,w,t) in enumerate([(1434,318,123),(1736,364,106)]):
        p=[(x-14,t+37),(x+50,t+3),(x+w*.42,t-4),(x+w-33,t+19),(x+w+18,t+20)]
        shade(im,p+[(x+w-4,t+87),(x+9,t+90)],S1,lambda a,b:5+field(a,b)*.42+(b-t)/85-.95*np.cos(a*.038+b*.008))
        roof(d,p,12,S1,6)
        for u in [x+12,x+w-12]:
            post(d,u,t+38,gy(1,u)+6,17)
            strut(d,u,t+100,u+(42 if u==x+12 else -39),t+50,9)
        for a in range(x+64,x+w-53,52):
            R(d,a,t+40,a+43,t+74,S1[3]);P(d,[(a+4,t+44),(a+39,t+44),(a+38,t+68),(a+4,t+68)],mix(A[11],I[11],.49))
            highwindow(d,a,t+74,43,34,a//52)
        roof(d,[(x-5,t+80),(x+w*.5,t+82),(x+w+5,t+76)],9)
    factory(im,1765,305,314,125,'row')
    room(im,1865,295,196,66,2,1)
    body(d,1950,290,47,1,F,'cup',1);body(d,2021,290,47,-1,V,'cup',2)
    table(d,1872,299,179,29);pot(d,1901,270,1.35,S1)
    for x in (1931,1939,1949,1957,1968):E(d,x,266,6,4,A[10]);L(d,[(x-3,264),(x+1,262)],A[13])
    door(im,1,'market')
    for j,x in enumerate([1485,1525,1585,1613,1656,1677,1733]):
        body(d,x,gy(1,x),[43,49,43,33,46,52,47][j],1,[F,V,S1,G][j%4],['carry','walk','cup'][j%3],j%3)
    for x,y in [(1505,227),(1682,227),(1988,213)]:bulb(im,x,y,19 if x<1800 else 25,1)
    factory(im,2120,275,225,126,'row');room(im,2136,267,193,78,2,1)
    for x in [2155,2240,2298]:
        face=1 if x==2155 else -1;seat(d,x-10,262,22,14,face);body(d,x,262,46,face,S1 if x==2155 else V,'sit',x%3)
    table(d,2251,262,35,23)
    table(d,2173,262,56,23);pot(d,2203,239,1.26);jar(d,2184,239,13);bulb(im,2213,217,25)

def branch(d,x,y,h,s,seed):
    rng=Random(seed);r=rng.uniform(-.14,.14)*h
    tips=[]
    for j in range(7):
        u=x+rng.uniform(-1,1)*s*(.84 if j<5 else .47)+r
        v=y-h*rng.uniform(.54,.85) if j<5 else y-rng.uniform(.81,1.04)*h
        p=curve((x,y),((x+r*.08,y-.37*h),(x+.75*(u-x),v+22),(u,v)))
        L(d,p,G[2],max(2,round(h*.043)));L(d,off(p,1,0),G[5],max(1,round(h*.018)))
        for m in (.40,.67,.89):
            a,b=p[int(m*len(p))]
            w=rng.uniform(.2,.42)*s;r2=rng.randint(-1,1)*7
            for side in [-1,1]:
                t=side*w;z=b-(w*.52+r2)
                leaves=curve((a,b),((a+t*.45,b-7),(a+t*.84,z-5),(a+t,z)),((a+t*.74,z),(a+t*.46,b+3),(a,b)))
                P(d,leaves,G[2+j%3]);L(d,leaves[:len(leaves)//2],G[5+(j+1)%3],max(1,int(w*.11)))
        tips.append((u,v))
    for j,(a,b) in enumerate(sorted(tips,key=lambda v:-v[1])):
        w=rng.uniform(.28,.63)*s;ht=rng.uniform(.63,1.23)*w
        # Lobed foliage catching the light along the upper right edge.
        for k in range(6):
            u=a+rng.uniform(-.51,.53)*w;v=b+rng.uniform(-.32,.32)*ht
            rx=rng.uniform(.38,.61)*w;ry=rng.uniform(.35,.58)*ht
            for n in range(9):
                th=rng.random()*math.tau
                xx=u+math.sin(th)*rx*.63;yy=v+.65*ry*math.cos(th)
                jx=rng.uniform(.35,.72)*rx;jy=rng.uniform(.31,.67)*ry
                f=2+int(xx>u)+int(yy<v)
                E(d,xx,yy,jx,jy,G[f]);E(d,xx+.07*jx,yy-.25*jy,jx*.86,jy*.7,G[f+1])
                for side in (-1,1):
                    a0=xx+side*jx*.47;b0=yy-jy*.41;ln=rng.randrange(2,7)
                    P(d,[(a0,b0+2),(a0+side*ln*.3,b0-1),(a0+side*ln,b0-3),(a0+side*(ln-1),b0),(a0,b0+3)],G[min(10,f+rng.randint(1,4))])
            if rng.random()>.68:
                E(d,u-3,v+3,3,3,A[6]);E(d,u-2,v+2,2,2,A[10]);L(d,[(u-2,v+1),(u-1,v)],A[13])
def hedge(d,x,y,w,h,seed):
    rng=Random(seed)
    for a in range(x,x+w,6):
        v=y-rng.randrange(2,7)
        for j in range(5):
            t=rng.randint(-12,12);z=v-rng.randint(7,h)
            P(d,[(a-1,y),(a+t*.7,z+5),(a+t,z),(a+t*.75+3,z+4),(a+3,y)],G[rng.randint(2,6)])
            if j==0 and a%5==0:E(d,a+t,z,3,2,A[10])
def glazing(im,x,y,w,h,pal,thick=12):
    # Open glazing. The mullions terminate on a common spring line, not at arbitrary pixel heights.
    d=ImageDraw.Draw(im)
    p=curve((x,y),((x+5,y-.63*h),(x+w*.16,y-.82*h),(x+w*.38,y-.95*h)),((x+w*.61,y-1.08*h),(x+w*.94,y-.88*h),(x+w,y)))
    roof(d,p,thick,pal,6)
    floor=y-22
    for a in range(x+34,x+w-25,52):
        u,v=min(p,key=lambda v:abs(v[0]-a))
        if v>floor-11:continue
        strut(d,u,v+4,a,floor,3,pal,6)
        if floor-v>68 and (a//52)%3:
            b=v+28+int(5*math.cos(a*.57))
            P(d,[(a,b+13),(a+5,b+3),(a+10,b),(a+7,b+7),(a+1,b+16)],mix(I[11],A[12],.31))
    roof(d,[(x+1,y-26),(x+w*.52,y-22),(x+w-3,y-26)],9,pal,5)
    for u in [x+8,x+w-11]:post(d,u,y-28,y+84,13,pal,5)
    return p
def hothouse(im):
    d=ImageDraw.Draw(im)
    for a,h,w in [(32,78,39),(91,126,52),(552,133,59),(585,85,28)]:branch(d,a,gy(2,a),h,w,70+a)
    # Split-level residence, first floor facing the street, upper library behind the overhang.
    x=116;w=450
    p=curve((116,301),((107,163),(126,118),(257,91)),((367,64),(453,102),(495,152)),((529,193),(520,222),(555,297)))
    shade(im,p+[(530,328),(140,325)],S1,lambda u,v:6+.38*field(u,v)+1.72*np.cos(.045*u-.01*v)-np.maximum(0,(v-220)/21))
    roof(d,p[:len(p)*3//4],11,A,6)
    room(im,206,182,207,82,2,2);book(d,226,176,109,3,198)
    table(d,343,176,51,21);jar(d,361,155,17,A);bulb(im,373,134,22)
    room(im,154,282,228,86,2,2)
    book(d,176,276,44,3,41)
    seat(d,242,277,25,14);body(d,257,277,50,1,V,'sit',2);table(d,276,277,56,22);jar(d,309,255,18,G);pot(d,294,255,.84)
    branch(d,346,277,41,16,44);bulb(im,291,226,24)
    roof(d,curve((116,186),((235,175),(382,198),(504,180))),8,A,5)
    for a in [144,389,480]:post(d,a,188,gy(2,a)+7,12,A)
    door(im,2,'rich')
    for a in [480,524]:branch(d,a,gy(2,a)+1,64+(a%27),18+(a%8),745+a)
    # Botanical beds lie lower than the polished boulevard.
    glazing(im,659,297,389,156,G)
    for a,h,w in [(680,65,31),(752,108,52),(829,81,45),(908,129,61),(991,83,38)]:
        branch(d,a,gy(2,a)-12,h,w,72+a)
    hedge(d,667,318,346,26,303)
    strut(d,676,317,1010,317,8,A,6)
    for u in [691,942]:
        post(d,u,302,341,7,A)
    for u in [604,1078,1130,1317,1382]:
        branch(d,u,gy(2,u),56+(u%58),19+(u%20),u+230)
    portal(im,2,1216)
    # The company galleries. Light from the opposite cave travels through the entire roof.
    glazing(im,1450,260,790,219,A,15)
    for j,(a,b,v) in enumerate([(1490,1696,166),(1680,1866,131),(1860,2023,128),(2011,2225,165)]):
        q=curve((a,v+29),((a+19,v-20),(b-53,v-38),(b,v+24)))
        roof(d,q,9,S1,7)
        for u in [a+4,b-5]:
            post(d,u,v+25,gy(2,u)+8,13,A,6)
            strut(d,u,v+67,u+(27 if u<b-31 else -24),v+8,6,A)
        for u in [a+40,b-40]:
            yy0=min(q,key=lambda p:abs(p[0]-u))[1];bulb(im,u,v+36,v+36-yy0,1)
    for a,y,w,ty in [(1518,245,139,0),(1707,248,126,1),(1957,249,112,0),(2080,254,120,1)]:
        R(d,a+4,y-14,a+w-5,320,S1[3]);room(im,a,y,w,80,2,2)
        if ty==0:
            post(d,a+20,y-64,y-6,5,A);post(d,a+w-20,y-64,y-6,5,A)
            strut(d,a+19,y-59,a+w-18,y-59,4,A,5)
            for j,u in enumerate([a+36,a+w-38]):
                rope(d,[(u,y-60),(u,y-53)],A[10]);cloth(d,u,y-54,1 if not (a==1957 and j) else 0,[V,F][j],22 if j else 26)
        else:
            table(d,a+11,y-5,w-24,24)
            for u in [a+33,a+w-36]:
                E(d,u,y-33,17,5,A[5]);L(d,[(u-16,y-33),(u+13,y-33)],A[10],2)
                for k in range(4):
                    h=y-38-k%2*3;E(d,u+6*k-9,h,4,4,A[8+(k%3)]);L(d,[(u+6*k-10,h-3),(u+6*k-8,h-6)],G[6],2)
        for u in [a+8,a+w-9]:L(d,[(u,y-59),(u,y-10)],I[10],2)
    door(im,2,'arcade')
    for u in [1428,1482,1861,2216,2364]:branch(d,u,gy(2,u)+3,60+u%26,18+u%20,171+u)
    body(d,1680,gy(2,1680),49,1,G,'walk',2);body(d,2058,gy(2,2058),52,-1,F,'carry',2)
    table(d,2251,289,80,26);P(d,[(2247,261),(2334,261),(2338,275),(2326,273),(2312,269),(2260,272),(2247,279)],I[13]);L(d,[(2253,262),(2290,262),(2331,262)],A[14],2)
    jar(d,2285,261,20,G);pot(d,2304,261,1.1)
    body(d,2241,289,51,1,S1,'cup',2);body(d,2338,289,49,-1,V,'cup',2)
def floor_layer(im,i):
    d=ImageDraw.Draw(im);line=[(x,gy(i,x)) for x in range(W)]
    yy=np.array([y for x,y in line])
    p=line+[(W,B),(0,B)]
    def rock(x,y):
        z=y-yy[x]
        w=np.sin(x*.03+y*.022)+.5*np.sin(x*.068-.006*y)+.33*np.sin(x*.14+y*.021)
        return 2.6+.6*field(x*.8,y*.83)+.67*np.cos(z*.19+1.5*w)+np.maximum(0,2-z/15)+w*.41-.5*np.maximum(0,(z-45)/39)
    shade(im,p,I,rock)
    rng=Random(543+i)
    groundtail(im,i,line)
    for x,y in line:
        n=5+round(1.1*math.cos(x*.061)+.6*math.cos(.21*x)+.5*math.cos(.128*x))
        if i==0:
            R(d,x,y,x,y+n+5,I[6]);R(d,x,y,x,y+n,I[10]);R(d,x,y,x,y+round(n*.5),I[12]);R(d,x,y,x,y+1,I[14])
        elif i==1:
            R(d,x,y,x,y+14,S1[2]);R(d,x,y+1,x,y+7,S1[5]);R(d,x,y,x,y+2,S1[9])
        else:
            R(d,x,y,x,y+n+8,S1[3]);R(d,x,y,x,y+7,mix(A[8],I[8],.56));R(d,x,y,x,y+2,mix(A[12],I[12],.55))
    if i:
        for x in range(11,W,43 if i==1 else 72):
            y=gy(i,x);L(d,[(x,y+1),(x-3,y+7)],S1[3],2)
            if i==1:cap(d,x+5,y+8,1)
    else:
        for j in range(74):
            x=rng.randrange(W);z=gy(i,x);w=rng.randint(4,23);h=rng.randint(2,8)
            p=curve((x-w,z+4),((x-1,z-h),(x+3,z-h),(x+w,z+5)))
            P(d,p,I[10]);glint(d,p[5:len(p)//2],I[13],2)
    for key in doors:
        x,v=N[key['at']]
        if v//B!=i:continue
        y=v-i*B
        R(d,x-26,y-2,x+26,y+4,S1[4]);R(d,x-25,y-2,x+25,y,S1[8]);L(d,[(x-20,y-2),(x+15,y-2)],A[10],2)
        for a in (x-20,x+19):cap(d,a,y+4,1)
def front(i):
    im=local('front');d=ImageDraw.Draw(im)
    ww=im.width;pr=[(a,gy(i,round((a+72)/1.36))+60+round(6*math.cos(a*.013)+5*math.cos(a*.022))) for a in range(ww)]
    P(d,pr+[(ww,B),(0,B)],S1[1]);band(d,pr,1,9,S1[2]);rng=Random(616+i)
    for j in range(11):
        a=rng.randint(0,ww-2);y=pr[a][1];w=rng.randint(29,85)
        if i==1 and j not in (0,3,6,8,9):continue
        if i==0:shale(im,a,y,w,rng.randint(9,34),a+445,p=S1,base=0)
        if i==1:
            p=curve((a-w,y+47),((a-w,y-28),(a-8,y-29),(a+17,y-26)),((a+43,y-25),(a+59,y-5),(a+w+5,y+30)))
            L(d,p,S1[0],16);L(d,p,S1[3],6);L(d,off(p,0,-4),S1[4],2)
            for u,v in (p[int(.21*len(p))],p[int(.74*len(p))]):
                L(d,[(u-4,v-6),(u+4,v+6)],S1[0],6)
                L(d,[(u-4,v-6),(u+1,v+1)],S1[5],2)
        if i==2:hedge(d,a,y+11,w,31,a+300)
    profile=[(a,max(y+2,round(y+7+5*math.cos(a*.064)+2*math.sin(a*.041)))) for a,y in pr]
    P(d,profile+[(ww,B),(0,B)],S1[0])
    return im
def full():
    layers={k:Image.new('RGBA',dims(k)) for k in SC}
    for i in range(3):
        im=local();[cold,houses,hothouse][i](im);home_life(im,i);finish_rooms(im,i);floor_layer(im,i);streetlight(im,i)
        for k in SC:
            sheet=im if k=='main' else (front(i) if k=='front' else env(i,k));layers[k].alpha_composite(sheet,(0,i*B))
    return layers
def comp(ls,c,upto=None,actor=True):
    x,y,(u,v)=c;a=Image.new('RGBA',(480,270))
    for k,s in SC.items():
        if k=='front' and actor:a.alpha_composite(chen(),(u-x-28,v-y-56))
        l=round(x*s);a.alpha_composite(ls[k].crop((l,y,l+480,y+270)))
        if upto==k:break
    return a
def zoom(im,n=4):return im.resize((im.width*n,im.height*n),Image.Resampling.NEAREST)
def outs(ls,review=None):
    if not review:
        for k,v in ls.items():save(v,OUT/(k+'.png'))
        im=Image.new('RGBA',(W,H),I[13]);im.alpha_composite(ls['main']);d=ImageDraw.Draw(im)
        for p in paths:L(d,p['points'],A[13],6)
        for u in doors:
            x,y=N[u['at']];E(d,x,y-5,9,9,V[8]);E(d,x,y-5,5,5,A[14])
        save(im.resize((1440,792),0),PRE/'路线.png')
    for name,c in C.items():
        img=comp(ls,c)
        if review:
            if name in auditcams:
                f=PRE/'selfcheck'/f'{review}_cam_{name}.png'
                if f.exists():raise RuntimeError(f)
                save(zoom(img),f)
        else:
            save(img,PRE/f'final_cam_{name}.png')
            if name=='0':save(zoom(img),PRE/'final_1920.png')
    if not review:
        keys=[['0','风口','冰窟','候诊'],['夜班','学校','配给','宵夜'],['高管','花园','商廊','晚餐']]
        a=Image.new('RGB',(1932,818),S1[1])
        for i,jj in enumerate(keys):
            for j,k in enumerate(jj):a.paste(comp(ls,C[k]),(j*484,i*274))
        save(a,PRE/'街景.png')
auditcams=['0','风口','冰窟','候诊','夜班','学校','配给','宵夜','高管','花园','商廊','晚餐']
def fetch():return {k:Image.open(OUT/f'{k}.png').convert('RGBA') for k in SC}
# Pass 1. Make the equipment readable with the environment removed.
def bearing(d,x,y,r,sd):
    p=F if sd%2 else A
    P(d,[(x-r-3,y),(x-r,y-4),(x-r+4,y-4),(x+r,y-4),(x+r+3,y)],S1[4])
    E(d,x,y-r-2,r,r,p[3]);E(d,x,y-r-2,r-2,r-2,p[8]);E(d,x,y-r-2,r-4,r-4,p[2])
    for j in range(6):
        a=j*math.pi/3+.27
        L(d,[(x,y-r-2),(x+math.cos(a)*(r-1),y-r-2+math.sin(a)*(r-1))],p[6],2)
    cap(d,x,y-r-2,2,p)
def sleep(d,x,y,w):
    rng=Random(round(x+y+w));q=rng.choice([F,V,S1,I])
    for a in [x,x+w-4]:
        R(d,a,y-26,a+3,y,A[2]);L(d,[(a+2,y-26),(a+2,y-4)],A[6],2)
    plank(d,x,y-11,w);E(d,x+w-15,y-15,11,5,I[10]);L(d,[(x+w-21,y-18),(x+w-13,y-18),(x+w-8,y-17)],I[13],2)
    h=rng.randint(19,27);p=curve((x-2,y-9),((x+4,y-h+2),(x+9,y-h-2),(x+23,y-h)),((x+w-19,y-h+1),(x+w-19,y-13),(x+w-17,y-10)))
    P(d,p+[(x+w-21,y-8),(x+19,y-7),(x+2,y-6)],q[4]);L(d,p,q[7],2)
    for a in [x+12,x+25,x+w-25]:
        u,v=min(p,key=lambda n:abs(n[0]-a));L(d,[(u,v+2),(u-4,v+6),(u-5,y-9)],q[5],3)
    if x in (59,1257,1146):
        E(d,x+w-20,y-21,7,6,S1[2]);E(d,x+w-17,y-20,4,4,A[8]);L(d,[(x+w-17,y-21),(x+w-15,y-21)],S1[3])
    if x%2:
        P(d,[(x+13,y-8),(x+28,y-9),(x+25,y-3),(x+17,y-1),(x+12,y-2)],q[4]);L(d,[(x+14,y-4),(x+22,y-3)],q[6])
def seat(d,x,y,w,h,face=1,p=A):
    table(d,x,y,w,h,p);u=x if face==1 else x+w-5
    R(d,u,y-h-16,u+3,y-3,p[3]);L(d,[(u+1,y-h-14),(u+1,y-h-4)],p[7],2)
def highwindow(d,x,z,w,h,index):
    r=x+w;t=z-h
    P(d,[(x,z),(x+1,t+5),(x+8,t),(r-2,t),(r,z-3),(r-2,z)],S1[2])
    P(d,[(x+4,z-4),(x+4,t+7),(x+9,t+4),(r-5,t+4),(r-4,z-4)],(0,0,0,0))
    P(d,[(x+3,z-3),(x+3,t+8),(x+8,t+5),(x+9,z-4)],S1[7])
    L(d,[(x+10,z-3),(r-4,z-3),(r-2,t+5)],S1[6],2)
    a=x+round(w*(.38+.13*(index%3)));L(d,[(a,t+4),(a,z-3)],S1[5],3)
    if index%3==1:L(d,[(x+4,t+12),(r-3,t+12)],S1[5],2)
    if index%3==2:
        P(d,[(x+5,t+9),(x+9,t+5),(r-5,t+6),(r-6,t+12),(x+4,t+15)],A[8]);L(d,[(x+6,t+8),(r-6,t+7)],A[10],2)
def home_life(im,i):
    d=ImageDraw.Draw(im)
    if i==0:
        # Frost collecting at the low side of each window, and thawed rebates at the stove.
        for a,z,w,h in [(1243,163,135,76),(1412,129,173,89),(1557,195,136,80),(1132,238,149,77),(1293,258,165,92),(1539,269,154,79)]:
            for j in range(2 if a in (1412,1557,1243) else 4):
                u=a+w-27-j*4;v=z+1
                L(d,[(u,v),(u-1,v+2+(j*7+a)%3)],I[9],1+j%2)
        plank(d,1378,202,55,4)
        for j in range(3):jar(d,1386+j*13,202,11+j*2,[S1,G,A][j])
        pot(d,1325,226,.68,F);R(d,1271,101,1294,115,A[2]);R(d,1273,103,1292,113,I[10])
        P(d,[(1274,113),(1281,107),(1284,110),(1287,106),(1292,113)],F[4])
        # Patients receive the cup through a pulled-aside heavy screen.
        plank(d,1938,260,20,3);jar(d,1944,260,13,G);jar(d,1952,260,10,A)
        L(d,[(1831,226),(1949,226)],A[3],3)
        P(d,[(1831,225),(1855,226),(1845,259),(1850,277),(1828,281)],F[4])
        for j in range(3):L(d,[(1834+j*7,226),(1832+j*4,261),(1831+j*6,276)],F[6+j%2],3)
        L(d,[(1829,257),(1846,255)],A[8],3)
        light(im,1884,278,53,30,A[9],.21)
    elif i==1:
        for a,z in [(177,211),(88,138)]:
            plank(d,a,z+11,39,4,S1);jar(d,a+9,z+11,12,G);pot(d,a+25,z+11,.7)
        cloth(d,219,138,0,F,14)
        L(d,[(211,138),(234,138)],S1[6],3)
        for a in [534,550,563]:jar(d,a,246,12+a%5,S1)
        # A floor map of the ore seam. The stick reaches the third layer.
        L(d,[(932,270),(948,254),(963,243)],A[12],2)
        L(d,[(937,261),(958,258),(972,250),(1003,246)],I[10])
        for x in [941,958,978]:L(d,[(x,230),(x,237)],G[6])
        for x,v in [(771,248),(796,229)]:
            R(d,x,v,x+17,v+18,A[5]);R(d,x+2,v+2,x+15,v+16,I[11])
            L(d,[(x+3,v+12),(x+8,v+8),(x+12,v+10)],V[6],2)
        highwindow(d,2276,219,36,20,42)
        pot(d,2273,239,.82);jar(d,2255,239,11,G);pot(d,2220,239,.71,F)
        light(im,2259,244,54,33,A[10],.25)
    else:
        P(d,[(185,274),(297,271),(370,273),(363,278),(180,278)],V[5])
        pot(d,347,278,1.46,A)
        # Tall panelled plinths. The ground slopes away at the left edge.
        for a,y,w in [(1518,245,139),(1707,248,126),(1957,249,112),(2080,254,120)]:
            for u in [a+6,a+w-7]:
                post(d,u,y+3,max(y+5,gy(2,u)+5),8,A)
        # Tie the planting bed to the frame and let water run into the lowest trough.
        P(d,[(677,321),(991,321),(986,345),(682,345)],S1[3])
        L(d,[(682,322),(729,324),(809,323),(901,325),(995,322)],G[5],3)
        for a in [718,889,976]:cap(d,a,324,2,A)
def groundtail(im,i,line):
    d=ImageDraw.Draw(im);r=Random(453*i+324)
    if i==0:
        for a in range(-154,W,108):
            v=a+r.randrange(-35,28);w=r.randrange(62,180);h=r.randrange(13,32)
            p=curve((v,gy(i,v)+10),((v+w*.16,gy(i,v+w*.16)+8),(v+w*.58,gy(i,v+w*.58)+h),(v+w,gy(i,v+w)+15)))
            p=[(u,max(gy(i,u)+10,z)) for u,z in p]
            band(d,p,0,5,I[5]);glint(d,p[len(p)//4:len(p)//2],I[6],2)
            for j in range(r.randint(1,5)):
                u=v+r.randrange(12,42);z=gy(i,u)+13;h=r.randrange(6,25)
                P(d,[(u-4,z),(u+2,z),(u,z+h),(u-3,z+8)],I[r.randint(5,7)]);L(d,[(u,z+2),(u,z+h-4)],I[8])
    if i==1:
        # The bearing surface follows the hill; only some truss bays are open.
        band(d,line,10,45,S1[2])
        for x in range(-30,W,119):
            p=line[max(0,x):x+103]
            if not p:continue
            band(d,p,16,38,S1[1])
            span=([x-7,x+48,x+110] if x%3 else [x-7,x+110])
            for j,(a,b) in enumerate(zip(span,span[1:])):
                if (j+x)%2:a,b=b,a
                strut(d,a,gy(1,a)+41,b,gy(1,b)+12,8,S1,4)
                cap(d,a,gy(1,a)+39,2);cap(d,b,gy(1,b)+15,2)
            post(d,x+110,gy(1,x+110)+12,gy(1,x+110)+43,12,S1,4)
        band(d,line,40,46,S1[3]);band(d,line,40,41,S1[6])
    if i==2:
        band(d,line,12,42,S1[2]);band(d,line,18,38,G[1]);band(d,line,19,22,G[3]);band(d,line,20,21,G[5]);band(d,line,33,37,S1[1])
        for k in range(3):
            for j in range(111):
                a=r.randrange(0,W-28);b=a+r.randint(7,43);t=r.randint(22,31)
                glint(d,off(line[a:b],0,t),[G[2],G[3],G[2]][k])
        for x in range(5,W,124):
            post(d,x,gy(2,x)+10,gy(2,x)+44,17,A,4)
        band(d,line,39,45,S1[3]);band(d,line,39,40,A[6])
# Pass 2. Service joints, reflected heat and functional furniture.
def drum(im):
    d=ImageDraw.Draw(im)
    # Section of the cast sleeve is darker on the inside. Offset seams share their bolts.
    p=arch(-98,394,853,337,.45)
    for j in [0,1,2]:
        a=arch(-98+j*19,394,853-38*j,337-19*j,.45)
        end=min(range(len(a)),key=lambda k:abs(a[k][0]-692)+abs(a[k][1]-207)*.32)
        if j==0:glint(d,a[end-100:end+55],I[11],3)
        if j==1:L(d,a[end-79:end+67],S1[4],7);glint(d,a[end-33:end+15],S1[7],2)
    for a in [.088,.173,.322,.476,.597,.743,.798,.864,.914]:
        j=int(a*len(p));x,y=p[j];u,v=p[min(j+7,len(p)-1)];m=math.hypot(u-x,v-y)
        if not m or x<0 or y>gy(0,x)-49:continue
        nx,ny=-(v-y)/m,(u-x)/m
        # A short casting rib sits entirely inside the arc.
        pts=[(x+nx*2,y+ny*2),(x+nx*24,y+ny*24)]
        L(d,pts,S1[3],5);L(d,off(pts,2,-1),S1[8],2)
        for k in [6,20]:cap(d,x+nx*k,y+ny*k,2)
    for x in [661,687,719]:
        y=gy(0,x)
        p=[(x-11,y),(x-7,y-24),(x-2,y-33),(x+7,y-23),(x+14,y)]
        P(d,p,S1[3]);L(d,p[2:],S1[6],3);cap(d,x+1,y-16,2)
    for x,y,w in [(9,234,143),(179,200,156),(369,198,147),(531,245,83)]:
        for a in (x+w-17,x+8):
            for u,l in [(a-3,9),(a+1,12),(a+4,5)]:
                L(d,[(u,y+4),(u-1,y+l)],S1[6],2)
        L(d,[(x+5,y-1),(x+28,y-2),(x+38,y-2)],I[11],2)
    # Patchwork has folded hems and one tied repair across the slit.
    for x,y,w,h in [(3,304,137,93),(148,335,151,112),(412,337,132,107),(551,321,106,91)]:
        u=x+round(w*.22);v=y-h+10
        P(d,[(u-7,v-3),(u+6,v-2),(u+10,v+10),(u-6,v+9)],mix(A[6],I[6],.5))
        L(d,[(u-6,v+7),(u+7,v+9)],A[8])
        for a in [u-3,u+3]:L(d,[(a,v+7),(a+1,v+11)],A[4])
        P(d,[(x+7,y-24),(x+w-9,y-26),(x+w-12,y-9),(x+15,y-10)],S1[3])
        for u in [x+15,x+w*.52,x+w-17]:
            L(d,[(u,y-25),(u-2,y-11)],S1[5],3)
            cap(d,u,y-21,1)
    # A returned brass token and a cloth-wrapped vial on the dim counter.
    for x,y in [(170,303),(178,303),(184,303)]:
        E(d,x,y-2,4,2,A[6]);L(d,[(x-2,y-3),(x+1,y-3)],A[10])
def finish_rooms(im,i):
    d=ImageDraw.Draw(im)
    if i==0:
        drum(im)
        # One arm holds a narrow chipped medical emblem, integrated into the ice above the sleeve.
        P(d,[(1845,198),(1855,190),(1870,189),(1878,194),(1874,213),(1852,213)],F[3])
        R(d,1859,193,1864,209,I[13]);R(d,1854,199,1870,203,I[13]);cap(d,1873,195,1)
        for a,z in [(1321,226),(1378,203),(1939,260),(1572,169)]:
            L(d,[(a+2,z+2),(a+2,z+10),(a+8,z+4)],A[3],2)
        for x,y,r in [(1390,245,42),(1602,256,28),(1883,282,37)]:
            light(im,x,y,r,12,A[11],.24)
        # Darkest seams follow the lip; the roof is not a repeated row of icicles.
        for x,y,w in [(1243,163,135),(1412,129,173),(1557,195,136),(1132,238,149),(1293,258,165),(1539,269,154)]:
            L(d,[(x+5,y),(x+round(w*.23),y+1),(x+round(w*.54),y)],I[6],2)
            for j in (9,23,w-19):cap(d,x+j,y,1)
    if i==1:
        for x,z in [(88,138),(177,212)]:
            P(d,[(x,z+12),(x+8,z+14),(x,z+21)],S1[3]);L(d,[(x+27,z+13),(x+27,z+18),(x+34,z+12)],S1[4],2)
        for x,y in [(59,183),(140,183),(59,258),(140,258),(444,248)]:
            L(d,[(x+5,y),(x+46,y-1),(x+69,y)],S1[2],2)
        for x,y in [(58,233),(518,239),(731,297),(1015,293)]:
            light(im,x,y,48,31,A[10],.21)
        # Flanged skylight ribs take the load above the middle pier.
        for u in (697,1072,1446,1740,2086):
            y=gy(1,u)
            for j in [y-48,y-15]:
                L(d,[(u-5,j-3),(u+4,j-4),(u+6,j+1),(u-5,j+2)],S1[6],2);cap(d,u,j,1)
        for x,y in [(778,255),(800,230)]:
            cap(d,x+1,y,1,A)
        # One school drawing is of a mountain, the other a miner's cart.
        R(d,799,231,810,244,I[12]);P(d,[(799,235),(809,235),(807,240),(802,240)],V[5])
        for x in (802,808):E(d,x,241,1,1,F[2])
        for x in (944,1001):
            L(d,[(x,265),(x+8,265)],I[11],2)
        # The table is not a card hung in front of the service bay.
        P(d,[(1874,275),(2048,275),(2043,292),(1881,292)],A[3])
        for x in (1881,1934,1984):R(d,x,277,x+44,288,A[4]);L(d,[(x+15,279),(x+25,279)],A[7],2)
        for x in [1930,1941,1953,1965]:
            L(d,[(x,266),(x+3,263)],A[12],2)
        R(d,1993,256,2011,269,S1[3]);E(d,2003,256,10,2,S1[7]);L(d,[(2001,256),(1998,247)],A[9],2)
        # Catch light on rolled roof lips. Shape follows the source, not a horizontal decal.
        for x,y,w,h in [(25,270,254,192),(313,268,305,161),(686,321,396,184),(1765,305,314,125),(2120,275,225,126)]:
            t=y-h
            top=curve((x-9,t+43),((x+24,t+12),(x+26,t+8),(x+.38*w,t+1)),((x+.58*w,t-2),(x+.77*w,t+13),(x+w+8,t+26)))
            for j in [.19,.63,.86]:
                u,v=top[int(j*len(top))]
                L(d,[(u-2,v-1),(u+1,v+6),(u,v+11)],S1[3],4);cap(d,u,v+4,1)
                if j==.63:glint(d,off(top[int(.66*len(top)):int(.79*len(top))],0,1),I[11],2)
    if i==2:
        # A snow outlook cut into the wall, with a deep jamb instead of a crooked frame.
        P(d,[(424,131),(443,131),(452,137),(451,165),(423,165)],S1[2])
        P(d,[(427,136),(441,136),(448,141),(448,161),(427,161)],I[12])
        P(d,[(427,160),(432,151),(437,155),(443,146),(448,152),(448,160)],I[7])
        L(d,[(438,153),(443,146),(448,152)],I[15],2);plank(d,420,164,36,4)
        # Intact curtain legs attach to the foot rail, not the books or the table.
        P(d,[(231,255),(229,239),(233,225),(241,225),(244,248),(253,254),(270,255),(273,264),(233,264)],V[4])
        L(d,[(231,250),(232,229),(238,228),(240,237)],V[8],3)
        body(d,257,277,50,1,V,'sit',2)
        P(d,[(264,251),(261,244),(269,246),(277,242),(275,251),(270,254)],I[12]);L(d,[(269,247),(270,252)],I[8])
        L(d,[(262,252),(265,251)],A[9],3)
        for u in [236,268]:R(d,u,261,u+3,274,A[3])
        body(d,866,330,48,-1,G,'carry',2)
        # Rising walkway meets a triangular, vented under-counter frame.
        for a,y,w in [(1518,245,139),(1707,248,126),(1957,249,112),(2080,254,120)]:
            p=curve((a+8,y+10),((a+34,y+11),(a+w*.48,y+6),(a+w-6,y+9)))
            roof(d,p,6,A,4)
            for x in range(a+17,a+w-15,29):
                z=gy(2,x);depth=max(0,z-y-19)
                if depth<9:continue
                t=y+18;v=t+depth-2;r=x+18
                P(d,[(x,t),(r,t),(r,v-5),(x,v)],S1[1])
                L(d,[(x,t),(r,t),(r,v-5)],A[5],2)
                L(d,[(x+3,v-4),(r-2,t+2)],S1[5],3)
            if a in [1707,2080]:
                for j,u in enumerate([a+33,a+w-36]):
                    b=y-30;E(d,u,b-3,18,4,A[3]);L(d,[(u-17,b-3),(u+17,b-3)],A[12],2)
                    for m in range(3+j):
                        z=b-8-(3 if m==1 else 0);v=u-10+7*m
                        E(d,v,z,4,4,(V if m==1 else A)[7+m]);E(d,v+1,z-1,2,2,A[10+j]);L(d,[(v,z-4),(v+2,z-7)],G[6],2)
                if a==2080:jar(d,2137,224,18,G)
        for x in (1513,1704,1953,2077):
            L(d,[(x+10,gy(2,x)-20),(x+7,gy(2,x)-10)],A[8],2)
def streetlight(im,i):
    # Windows spill onto the sill, top of the path, adjacent toe stones and little else.
    d=ImageDraw.Draw(im)
    xx=[(84,39),(273,64),(355,41),(471,50),(584,40),(780,30),(1345,67),(1587,83),(1892,72),(2197,44)] if i==0 else ([(147,56),(392,36),(528,36),(832,70),(1011,48),(1262,46),(1511,68),(1680,74),(1816,49),(1998,80),(2212,65)] if i==1 else [(274,73),(436,58),(760,69),(954,63),(1216,47),(1590,72),(1771,56),(1920,66),(2044,64),(2145,48),(2282,82)])
    for x,r in xx:
        y=gy(i,x)
        light(im,x,y-1,r,26 if i==0 else 18,A[12 if i else 11],.36 if i else .27)
        p=[(u,gy(i,u)+1) for u in range(x-r//3,x+r//3)]
        L(d,p,A[11+i],1)
    if i==1:
        for x in [128,285,319,572,1485,1525,1585,1613,1656,1677,1733]:
            y=gy(i,x);L(d,[(x-10,y+1),(x+6,y+1)],S1[4],2)
    if i==2:
        for x in [1680,2058,2241,2338,866]:
            y=gy(i,x);L(d,[(x-8,y+1),(x+7,y+1)],A[5],2)

if __name__=='__main__' and '--preview' in sys.argv:outs(full());sys.exit()
if __name__=='__main__' and '--review' in sys.argv:outs(fetch(),sys.argv[sys.argv.index('--review')+1]);sys.exit()



def islands(im,anchor='base'):
    """原生透明度按行标号，八邻域，不作膨胀。每条街单查，隔层的泥底不能充当上方的吊点。"""
    a=np.asarray(im.getchannel('A'));assert not ((a!=0)&(a!=255)).any()
    parents=[];runs=[]
    def find(x):
        while parents[x]!=x:
            parents[x]=parents[parents[x]];x=parents[x]
        return x
    prev=[]
    for y,row in enumerate(a):
        rr=np.flatnonzero(np.diff(np.r_[False,row>0,False])).reshape(-1,2)
        nr=[];k=0
        for l,r in rr.tolist():
            idx=len(parents);parents.append(idx);runs.append((l,y,r));nr.append((l,r,idx))
            while k<len(prev) and prev[k][1]<l:k+=1
            j=k
            while j<len(prev) and prev[j][0]<=r:
                p=find(prev[j][2]);q=find(idx)
                if p!=q:parents[q]=p
                j+=1
        prev=nr
    boxes={}
    for j,(l,y,r) in enumerate(runs):
        p=find(j);a,b,c,e,s=boxes.get(p,(im.width,im.height,0,0,0))
        boxes[p]=(min(a,l),min(b,y),max(c,r),max(e,y+1),s+r-l)
    out=[]
    for a,b,c,e,s in boxes.values():
        if (anchor=='base' and e==im.height) or (anchor=='top' and b==0):continue
        out.append((a,b,c,e,s))
    return len(boxes),out
def audit(ls):
    d=PRE/'分层审查';d.mkdir(parents=True,exist_ok=True);msg=[];bad=0
    for k,im in ls.items():
        assert im.size==dims(k)
        for i in range(3):
            plate=im.crop((0,B*i,im.width,B*(i+1)))
            n,boxes=islands(plate,'top' if k=='ridge' else 'base')
            msg.append(f'{k} {i}  区域数 {n}  未连接 {len(boxes)}  {boxes[:20]}');bad+=len(boxes)
            matte=Image.new('RGB',plate.size,('#b7947a' if k in ('main','front') else '#584661'))
            matte.paste(plate,(0,0),plate)
            save(matte,d/f'{k}_{i}.png')
    for i in range(3):
        # Actual cable, rack, glazing and vegetation without any opaque layer behind it.
        for name,fn in ([( '搭绳',lambda im:laundry(ImageDraw.Draw(im),966,128,1246,119,[(.13,1,F,27),(.34,0,V,24),(.65,1,S1,31),(.79,1,F,20)])),('摊架',lambda im:market_stall(im,148,335,151,112,0,148))] if i==0 else [('棚壳',lambda im:factory(im,686,321,396,184,'class')),('公梯门',lambda im:portal(im,1,1262))] if i==1 else [('商廊玻璃',lambda im:glazing(im,1450,260,790,219,A,15)),('果树',lambda im:branch(ImageDraw.Draw(im),752,318,108,52,824))]):
            part=local();fn(part);box=part.getbbox();n,bb=islands(part,'both')
            bad+=int(n!=1)
            msg.append(f'{name} 外框 {box}  独立块 {n}  {bb[:16]}')
            a=part.crop(box);matte=Image.new('RGB',a.size,'#baa78a');matte.paste(a,(0,0),a);save(zoom(matte),d/(name+'.png'))
    for i,row in enumerate(rowdata):
        for x in range(42,2359):
            y=gy(i,x)+i*B
            assert ls['main'].getpixel((x,y))[3]==255
            ox,oy,_=cam(i,x)
            for k,img in ls.items():assert round(ox*SC[k])+480<=img.width and oy+270<=img.height
        msg.append(f'街 {i}  2317 取样列全部有实地，视口无漏边。')
    for k,v in ls.items():msg.append(k+' '+hashlib.md5((OUT/(k+'.png')).read_bytes()).hexdigest())
    shots=Image.new('RGB',(1452,826),S1[1])
    for i,xs in enumerate(([1230,670,1083],[1000,1640,1147],[930,1690,1272])):
        for j,x in enumerate(xs):
            c=cam(i,x);shots.paste(comp(ls,c),(j*484,i*274));msg.append(f'远近图 街 {i} 第 {j+1} 列 镜头 {c[:2]}')
    save(shots,d/'远近复核.png')
    shots=Image.new('RGB',(1452,826),S1[1])
    assert len(set(v['at'] for v in doors))==len(doors)
    for j,v in enumerate(doors):
        x,y=N[v['at']];c=cam(y//B,x);shots.paste(comp(ls,c),(j%3*484,j//3*274))
        msg.append(f"门位图 {j+1} {v['at']} → {v['to']}/{v['entry']} 镜头 {c[:2]} 脚下 {(x,y)}")
    save(shots,d/'门位复核.png')
    (d/'悬空.txt').write_text('\n'.join(msg)+'\n');print('\n'.join(msg));return bad
if __name__=='__main__' and '--audit' in sys.argv:sys.exit(int(audit(fetch())>0))

def check():
    from collections import Counter
    d=PRE/'分层审查';r=PRE/'selfcheck'
    ls=fetch();q=full();count=Counter();reports=[]
    info=['# 归班街交付校验','','两轮每个镜头的前后都按原生像素计算变化，文件另记 MD5。第一轮改后作为第二轮改前。第二轮改后逐像素比对最近邻放大四倍的当前画面。','','|轮次|镜头|左上角|有变化的原生像素|改前 MD5|改后 MD5|','|---|---|---|---:|---|---|']
    def md5(f):return hashlib.md5(f.read_bytes()).hexdigest()
    def sample(path):
        im=Image.open(path).convert('RGBA')
        assert im.size==(1920,1080)
        return np.asarray(im)[::4,::4]
    for k in q:assert np.array_equal(np.asarray(q[k]),np.asarray(ls[k])),k
    db=json.loads((OUT/'walk.json').read_text())
    assert db['nodes']==N and db['doors']==doors and db['paths']==paths
    assert db['layers']==[dict(name=k,speed=[v,1]) for k,v in SC.items()]
    for p in paths:
        assert p['points'][0]==N[p['a']] and p['points'][-1]==N[p['b']]
        for (x,y),(x1,y1) in zip(p['points'],p['points'][1:]):
            for xx in range(x,x1+1):
                real=y+(y1-y)*(xx-x)/(x1-x)
                assert abs(real-gy(y//B,xx)-B*(y//B))<=1.1,(xx,real)
    for rnd in [1,2]:
        for k in auditcams:
            a,b=[r/f'r{rnd}_{s}_cam_{k}.png' for s in ('before','after')]
            n=int(np.any(sample(a)!=sample(b),axis=2).sum())
            assert n>0 and md5(a)!=md5(b)
            if rnd==2:
                assert md5(a)==md5(r/f'r1_after_cam_{k}.png')
                assert np.array_equal(np.asarray(zoom(comp(ls,C[k]))),np.array(Image.open(b)))
            info.append(f'|{rnd}|{k}|{C[k][:2]}|{n}|{md5(a)}|{md5(b)}|')
    thumbs=[PRE/'thumbs'/f'thumb_{a}.png' for a in ('mid','bright')]
    assert md5(thumbs[0])!=md5(thumbs[1])
    for k,c in C.items():
        fp=PRE/f'final_cam_{k}.png';a=np.array(comp(ls,c))
        assert np.array_equal(a,np.asarray(Image.open(fp)))
        for f in thumbs:assert not np.array_equal(a[:,:,:3],np.asarray(Image.open(f).convert('RGB')))
        rows=check_image(a,'block_room')
        for row in rows:count[(row['rule'],row['level'])]+=1
        reports.append(report(rows,k))
    assert np.array_equal(np.asarray(Image.open(PRE/'final_1920.png')),np.asarray(zoom(comp(ls,C['0']))))
    info += ['','两张草稿分别为 '+', '.join(f'{p.name} {md5(p)}' for p in thumbs)+'。RGB 分别与 19 张正式预览比较，均不相同。','七张重新生成的图层、全部十九张重新叠合的镜头都和磁盘图逐像素相同。路线、九门和层速与 walk.json 一致。各段线性插值与画面走面误差不超过 1.1 像素。']
    (r/'核对.md').write_text('\n'.join(info)+'\n')
    stats='\n'.join(f'{rule} {level} {n}' for (rule,level),n in sorted(count.items()))
    (d/'风格.txt').write_text('oscarkit.checks.check_image / block_room / 19 机位，包含晨\n'+stats+'\n\n'+'\n'.join(reports)+'\n')
    print(stats);print('7 层、19 机位复绘一致。24 组四倍对照与缩略稿核对完成。')
    assert not any(lvl=='FAIL' and n>0 for (k,lvl),n in count.items())
if __name__=='__main__' and '--check' in sys.argv:check()
