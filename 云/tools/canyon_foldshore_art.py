"""翻层故岸 / 很亮。旧河洗过一条反转的砂岩褶皱，薄软层是洞，硬层作岸。
左向暖光落在赭、赤、奶沙及冷梅色层。七层：夕天、风廓、远方台地、对岸同层、浅滩、步道褶皱、近岸草石。
指定 AI Oscar 的 python -B tools/canyon_foldshore_art.py --design / --thumbs / --preview / --review r1_before / --check。
"""
import sys,math,json,argparse
from pathlib import Path
from random import Random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import from_lch,to_lab,oklab_to_srgb
from oscarkit.checks import check_image,report
import canyon_art as S
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/canyon_foldshore';PRE=OUT/'_preview'
W,H=3020,1110;SC=dict(sky=0,ridge=.06,far=.18,midfar=.38,mid=.62,main=1,front=1.4)
P=S.Pal('bright')
def size(k):s=SC[k];return math.ceil(480+(W-480)*s),math.ceil(270+(H-270)*s)
def save(im,p):
    if p.relative_to(ROOT).as_posix() in json.loads((ROOT/'art/手改清单.json').read_text())['files']:raise RuntimeError(p)
    p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
N={k:(x,y) for k,x,y in [('bank',200,925),('gatevalve',306,932),('wash',478,925),('apron',707,903),('brick',923,872),('dip',1160,899),('outcrop',1450,887),('under',1735,907),('alcove',2010,896),('toe',2310,864),('sluice',2775,901),('sieve',710,826),('drying',901,809),('pocket',1895,706),('lip',2190,505),('notch',2020,415),('crown',2380,280),('crest',2750,265)]}
E=[]
def edge(a,b,k='walk',via=()):
    E.append(dict(a=a,b=b,kind=k,points=[N[a],*via,N[b]]))
low=['bank','gatevalve','wash','apron','brick','dip','outcrop','under','alcove','toe','sluice']
for a,b in zip(low,low[1:]):edge(a,b)
edge('apron','sieve','ladder');edge('sieve','drying','platform',[(765,826),(811,810)]);edge('drying','brick','stairs',[(950,809),(968,830),(944,851)])
edge('toe','pocket','stairs',[(2250,864),(2176,825),(2145,824),(2050,775),(2001,774),(1932,708)])
edge('pocket','lip','stairs',[(1910,678),(2007,624),(2028,624),(2107,565),(2164,547)])
edge('lip','notch','stairs',[(2150,505),(2088,459),(2067,456)]);edge('notch','crown','stairs',[(2090,403),(2131,379),(2182,375),(2252,328),(2280,328),(2350,281)]);edge('crown','crest','walk',[(2450,274),(2490,282),(2540,275),(2610,276),(2670,261)])
D=[dict(at=a,to=b,entry=c) for a,b,c in [('crest','canyon_windstairs','rim'),('wash','canyon_colorhouse','outside'),('sluice','canyon_windstairs','low')]]
A=[dict(at='gatevalve',flag='publicwater')];FX=[dict(kind='ration_water',p=[262,923],size=[64,4])]
C={}
def foot(x):
    return round(np.interp(x,[0]+[N[k][0] for k in low]+[W],[904]+[N[k][1] for k in low]+[902]))
for x in (0,300,640):C[str(x)]=(x,foot(x+200)-201,(x+200,foot(x+200)))
for name,key in [('钻洞','alcove'),('翻鼻','pocket'),('岩心','lip'),('岸脊','crown')]:
    x,y=N[key];C[name]=(x-200,y-201,(x,y))
def poly(d,p,c):d.polygon([(round(x),round(y)) for x,y in p],fill=c)
def line(d,p,c,w=1):d.line([(round(x),round(y)) for x,y in p],fill=c,width=w)
def rect(d,p,c):d.rectangle(tuple(round(v) for v in p),fill=c)
def oval(d,x,y,rx,ry,c):d.ellipse(tuple(round(v) for v in (x-rx,y-ry,x+rx,y+ry)),fill=c)
TOP=[(1290,918),(1410,868),(1490,824),(1504,754),(1550,719),(1567,669),(1610,649),(1628,586),(1678,571),(1688,510),(1742,492),(1800,458),(1870,432),(1921,394),(2000,365),(2070,346),(2184,295),(2290,269),(2380,280),(2450,274),(2490,282),(2540,275),(2610,276),(2670,261),(2750,265),(2795,279),(2830,345),(2852,394),(2900,425),(2925,522),(2990,569),(3020,605)]
def writeplan():
    (OUT/'walk.json').write_text(json.dumps(dict(size=[W,H],spawn='bank',nodes=N,paths=E,doors=D,actions=A,effects=FX,cameras=C,layers=[dict(name=k,speed=[v,v]) for k,v in SC.items()]),ensure_ascii=False,indent=2)+'\n')
    im=Image.new('RGB',(W,H),'#dcc9bc');d=ImageDraw.Draw(im)
    poly(d,TOP+[(3020,940),(1290,940)],'#b27b73')
    poly(d,[(1450,885),(1540,835),(1740,805),(2090,752),(2290,766),(2490,814),(2860,822),(3020,753),(3020,939),(1450,940)],'#d5b6b0')
    for x,w,h in [(37,128,57),(399,156,112),(700,285,90),(1040,20,25)]:rect(d,(x,foot(x)-h,x+w,foot(x)),'#805445')
    for e in E:line(d,e['points'],'#654458',8)
    for a in [*D,*A]:x,y=N[a['at']];oval(d,x,y-6,6,7,'#ebbd68')
    save(im,OUT/'_design/布局.png')
def thumbs(key):
    b=key=='bright'; pal=S.Pal('bright' if b else 'mid');im=Image.new('RGBA',(480,270),pal.bg(110));d=ImageDraw.Draw(im)
    for y in range(235):line(d,[(0,y),(480,y)],pal.bg(y))
    y0=0 if b else -20
    for xx,yy,sw in [(-42,159,139),(94,202,52),(399,169,110)]:
        poly(d,[(xx,214),(xx+19,yy+9),(xx+sw*.6,yy),(xx+sw*.75,yy+26),(xx+sw,211)],S.mixc(pal.fam['rust'][3],pal.haze,.67))
    pts=[(103,224),(157,193),(191,131),(231,117),(290,83),(347,66),(409,73),(427,98),(459,125),(479,165),(480,236)]
    poly(d,[(x,y+y0) for x,y in pts],pal.fam['ochre'][3])
    for j in range(7):
        co=pal.fam[('rust','plum','ochre','cream')[j%4]][2 if j%2 else 3]
        p=[(469-j*8,103+j*9+y0),(388-j*13,102+j*6+y0),(297-j*10,136+j*5+y0),(260-j*9,163+j*5+y0),(259-j*11,180+j*4+y0),(284-j*12,185+j*4+y0),(346-j*6,161+j*6+y0),(394,138+j*7+y0)]
        line(d,p,co,4+j%3)
    poly(d,[(0,221),(62,213),(167,221),(239,218),(405,205),(480,208),(480,270),(0,270)],pal.sand[3]);line(d,[(0,236),(79,243),(186,238)],pal.twig[2],4)
    poly(d,[(0,255),(42,249),(71,255),(103,261),(197,256),(480,243),(480,270),(0,270)],pal.soil[1])
    return im
if __name__=='__main__' and '--design' in sys.argv:writeplan();sys.exit()
if __name__=='__main__' and '--thumbs' in sys.argv:
    for key in ['mid','bright']:save(thumbs(key),PRE/'thumbs'/('thumb_'+key+'.png'))
    sys.exit()

def lch(l,c,h):return from_lch(l,c,h)
def mix(a,b,t):return tuple(oklab_to_srgb((to_lab(a)*(1-t)+to_lab(b)*t)[None])[0])
def noise(h,w,sy,sx,seed):return S.vnoise2(h,w,sy,sx,np.random.default_rng(seed)).astype('f')
def drift(w,period,amp,seed):
    rng=np.random.default_rng(seed);xp=np.arange(-period,w+period,period);return np.interp(np.arange(w),xp,rng.uniform(-amp,amp,len(xp)))
def prof(w,pts,seed,amp=1):
    a=np.asarray(pts);return np.interp(np.arange(w),a[:,0],a[:,1])+amp*(drift(w,34,3.5,seed)+drift(w,9,2,seed+5)+drift(w,3,.75,seed+7))
ramp=[]
for index in range(5):
    ramp.append([mix(P.fam[('rust','ochre','cream','plum','rust')[index]][max(0,min(4,i//2))],P.fam[('rust','ochre','cream','plum','ochre')[index]][max(0,min(4,(i+1)//2))],.50) for i in range(9)])
woods=[lch(.25+i*.058,.037+.011*math.sin(i*.4),356+i*7.8) for i in range(9)]
wash=[lch(.43+i*.061,.033,202+i*5) for i in range(7)]
def strata(mask,x0,y0,cx,cy,scale,seed,fade=0,material='fold',tint=None):
    # Rock skins live inside their own silhouettes. The folded layer distance is continuous at both tangencies.
    h,w=mask.shape;Y,X=np.ogrid[:h,:w]; X=X.astype('f')+x0;Y=Y.astype('f')+y0
    sc=scale;dx=(X-cx)/sc;dy=(Y-cy)/sc
    pool=noise(h,w,max(3,28*sc),max(4,47*sc),seed+30)
    wide=noise(h,w,max(4,76*sc),max(5,90*sc),seed+43)
    cr=noise(h,w,max(3,23*sc),max(1,4*sc),seed+99)
    thin=noise(h,w,max(1,3*sc),max(3,17*sc),seed+44)
    if material=='fold':
        u=-dx*.855+dy*.519;v=dx*.519+dy*.855
        v=v+22*np.sin(dx/151.)-12*np.sin(dx/76.)+.000055*np.minimum(0,u)**2
        z=np.sqrt(np.maximum(0,u)**2*.78+v*v)+5.1*(wide-.5)+5.4*(pool-.5)+1.8*(cr-.5)
    else:
        z=(dy+.10*dx+19*np.sin(dx/130)+14*np.sin(dx/83)+12*(wide-.5)+4*(pool-.5))+1130
    # An ordered sediment history. Broad sandstone beds contain cross-sets; thin clay, seams and gravel alternate.
    rng=Random(917);starts=[0];fams=[];hard=[]
    hist=[(1,35),(0,51),(4,24),(3,9),(2,16),(1,42),(0,24),(1,17),(2,27),(3,13),(0,66),(2,9),(0,18),(1,42)]
    while starts[-1]<5000:
        i=len(fams);f,th=hist[i%len(hist)];fams.append(f);hard.append(f in [1,2,4]);starts.append(starts[-1]+th*rng.uniform(.72,1.39))
    starts=np.asarray(starts);idx=np.maximum(0,np.searchsorted(starts,z,'right')-1).clip(0,len(fams)-1);fac=np.asarray(fams)[idx]
    thick=starts[idx+1]-starts[idx];dep=z-starts[idx];fr=dep/thick
    # Modelling is coherent across several beds. Incised channels and partly rubbed-out laminae are restricted to their parent bed.
    relief=(.75*np.sin(X/(36*sc)+.65*np.sin(Y/(47*sc)))+.45*np.sin((X+.16*Y)/(10.5*sc))+1.8*(wide-.5)+1.8*(pool-.5))
    shade=4.6+relief+(np.asarray(hard)[idx]*.5)-.50*(fac==3)
    shade+=np.where((dep<(2.9+4*pool))&(pool>.31),1.25,0)
    shade-=np.where(((thick-dep)<(2+3*pool))&(pool>.25),1.35,0)
    shade+=np.where((cr>.72)&(thin>.40),.70,0)
    cross=((dep+(X/sc)*.06+3*np.sin(X/(37*sc))+3*wide)%7)
    shade-=np.where((fac!=3)&(fr>.13)&(fr<.79)&(cross<1.3)&(wide>.40)&(thin>.33),.85,0)
    # The wind has grooved soft beds; fractures only run through a stiff bed where it is exposed.
    shade-=np.where((cr>.79)&(pool>.38)&(fr>.06)&(fr<.91),.82,0)
    if material=='fold' and not fade:
        # Tangent cross-sets truncate at their own bed boundary. Oxide crust forms lenses along the grain.
        crossset=(dep*1.25+8*np.sin(X/74+pool*.35)+6*np.sin(Y/59)+12*wide)%19
        shade-=((crossset<(1.2+1.3*pool))&(fr>.16)&(fr<.88)&(wide>.34)&(pool>.29))*1.85
        flake=(np.sin(X/104+Y/53)+np.sin(X/31-Y/67)*.4+3*(pool-.5))
        shade-=((flake>.78)&(fac!=2))*.82
        shade+=((flake<-.74)&(pool<.49)&(dep<9))*1.24
    tones=np.clip(np.rint(shade),0,8).astype('u1')
    colors=np.array([[mix(c,tint or P.haze,fade) if fade else c for c in row] for row in ramp],dtype='u1')
    arr=np.zeros((h,w,4),'u1');arr[:,:,:3]=colors[fac,tones];arr[:,:,3]=mask.astype('u1')*255
    return Image.fromarray(arr)
def rockband(im,pts,base,origin,sc,seed,fade=0,mat='fold'):
    x0=max(0,min(x for x,y in pts));x1=min(im.width-1,max(x for x,y in pts));y0=max(0,math.floor(min(y for x,y in pts)-8));y1=min(im.height-1,base)
    if x1<=x0 or y1<=y0:return
    ww=x1-x0+1;hh=y1-y0+1;p=[(x-x0,y-y0) for x,y in pts];surf=prof(ww,p,seed,.65 if fade else 1.1)
    mask=np.arange(hh)[:,None]>=surf[None];out=strata(mask,x0,y0,*origin,sc,seed,fade,mat);im.alpha_composite(out,(x0,y0))
def ground_bg(im,ybase,seed,pal):
    h,w=im.height,im.width;gy=ybase+drift(w,126,9,seed)+drift(w,27,3,seed+1)
    y,x=np.ogrid[:h,:w];a=np.zeros((h,w,4),'u1');dep=y-gy
    rough=noise(h,w,5,39,seed);coarse=noise(h,w,24,80,seed+2)
    idx=np.where(dep<3,4,np.where(dep<9,3,np.where((np.sin(dep/13+x*.006+coarse*2)>.73)&(rough>.37),2,1)))
    a[:,:,:3]=np.asarray(pal)[idx];a[:,:,3]=(dep>=0)*255;im.alpha_composite(Image.fromarray(a))
def bg():
    ls={k:Image.new('RGBA',size(k)) for k in SC};ls['sky']=Image.fromarray(S.sky(P).a);rng=Random(149)
    for k,top,fade in [('ridge',139,.82),('far',170,.73)]:
        im=ls[k];w,h=im.size;p=[(-20,top+23)];x=0
        while x<w:
            span=rng.randint(89,184);hh=rng.randint(5,40);p.extend([(x,top+25),(x+span*.22,top+14),(x+span*.34,top-hh),(x+span*.59,top-hh+rng.randint(-4,8)),(x+span*.8,top+17)]);x+=span
        p.append((w,top+24));p=[(int(x),int(y)) for x,y in p]
        rockband(im,p,h-1,(0,top),.79 if k=='ridge' else .65,55 if k=='ridge' else 65,fade,'plain')
    im=ls['midfar'];w,h=im.size
    pts=[(0,446),(61,444),(108,418),(179,414),(232,382),(253,353),(291,343),(319,313),(371,298),(427,285),(479,287),(510,308),(536,359),(596,395),(670,419),(723,429),(806,400),(935,384),(1038,330),(1101,318),(1156,341),(1212,361),(1322,388),(w,370)]
    rockband(im,pts,h-1,(369,361),.30,73,.48)
    ground_bg(im,473,98,[mix(c,P.haze,.48) for c in P.mud]+[mix(P.sand[4],P.haze,.53)])
    im=ls['mid'];w,h=im.size;ground_bg(im,620,201,[mix(c,P.haze,.36) for c in P.mud]+[mix(P.sand[4],P.haze,.32)])
    pts=[(0,623),(79,613),(116,621),(219,620),(367,625),(485,616),(572,603),(689,555),(735,534),(788,547),(872,599),(966,594),(1060,569),(1150,537),(1240,502),(1277,466),(1375,407),(1431,404),(1514,475),(1629,542),(1708,555),(1817,541),(1907,510),(w,525)]
    rockband(im,pts,h-1,(1312,483),.53,170,.30)
    return ls
def mainrock(im):
    x0=1270;y0=247;w=W-x0;h=H-y0
    p=[(x-x0,y-y0) for x,y in TOP];surf=prof(w,p,270,1.)
    # The lower limb divides around an old river channel. A rock bridge at the east grounds the fold.
    basepts=[(1270,975),(1400,924),(1455,887),(1521,851),(1570,828),(1688,810),(1740,793),(1820,789),(1920,766),(2030,751),(2110,739),(2250,752),(2310,767),(2420,792),(2520,815),(2593,820),(2650,842),(2710,883),(2780,976),(2830,926),(2890,828),(3020,775)]
    bottom=prof(w,[(x-x0,y-y0) for x,y in basepts],312,1)
    Y=np.arange(h)[:,None];m=(Y>=surf)&(Y<=bottom)
    img=strata(m,x0,y0,1957,608,1.,912);a=np.array(img)
    # Reflected shadow under a collapsed bed and a discontinuous sunward rim.
    shade=np.rint(4*np.minimum(1,np.maximum(0,(19-(bottom-Y))/22)))/4
    cols=np.array(woods[1]);a[:,:,:3]=(a[:,:,:3]*(1-.33*shade[:,:,None])+cols*.33*shade[:,:,None]).astype('u1')
    im.alpha_composite(Image.fromarray(a),(x0,y0))
def shore(im):
    h,w=im.height,im.width;d=ImageDraw.Draw(im);y0=840;hh=h-y0
    top=np.array([foot(i) for i in range(w)])
    y,x=np.ogrid[:hh,:w];depth=y+y0-top
    contour=noise(hh,w,7,37,76);wide=noise(hh,w,29,105,902)
    f=(depth*.8+3*np.sin(x/83)+6*(wide-.5)+3*(contour-.5))%67
    fac=np.where(f<3,3,np.where(f<17,0,np.where(f<25,1,np.where(f<49,4,0))))
    tone=3.8+1.9*(wide-.5)+1.7*(contour-.5)+1.9*(depth<8)+.8*(f<5)
    cols=np.asarray(ramp)[fac,np.clip(np.rint(tone),0,8).astype('u1')];a=np.zeros((hh,w,4),'u1');a[:,:,:3]=cols;a[:,:,3]=(depth>=0)*255
    im.alpha_composite(Image.fromarray(a),(0,y0))
    rng=Random(371)
    for i in range(430):
        xx=rng.randrange(w);yy=foot(xx)+rng.randint(3,75);rr=rng.choice([2,3,3,4,6,10]);hh=rng.choice([1,2,3]);sh=rng.choice(ramp)[rng.randint(1,5)]
        poly(d,[(xx-rr,yy+1),(xx-rr+2,yy-hh),(xx+1,yy-hh-1),(xx+rr,yy-1),(xx+rr-1,yy+1)],sh)
    for xc,ww in [(77,151),(196,74),(574,104),(1552,78),(1653,74),(2440,63)]:
        pts=[(x,foot(x)+2) for x in range(max(0,xc-ww//2),xc+ww//2,4)]
        tail=[(x,y+max(1,round(7*(1-abs(x-xc)/(ww*.5))))) for x,y in pts[::-1]]
        poly(d,pts+tail,wash[2]);line(d,pts[3:min(13,len(pts))],wash[4])
    for x,h in [(22,13),(134,5),(625,8),(1134,7),(1301,11),(1520,9),(2402,6),(2847,14)]:
        sp=Image.fromarray(S.dead_shrub(h,x,P));im.alpha_composite(sp,(x-sp.width//2,foot(x)-sp.height+2))

def timber(d,p,q,w=5):
    x,y=p;u,v=q;line(d,[p,q],woods[2],w+2);line(d,[(x-1,y-1),(u-1,v-1)],woods[5],max(1,w-1))
    if w>4:line(d,[(x-1,y-1),((x*2+u)/3-1,(y*2+v)/3-1)],woods[6],1)
def bag(d,x,y,s,i):
    c=ramp[(i+1)%3];pts=[(x-s,y),(x-s-1,y-6),(x-s+2,y-s-4),(x-3,y-s-8),(x-2,y-s-11),(x+4,y-s-11),(x+3,y-s-7),(x+s-2,y-s-3),(x+s+1,y-3),(x+s-2,y)]
    poly(d,pts,c[3]);poly(d,[(x-s+1,y-3),(x-s+4,y-s-4),(x-2,y-s-7),(x+2,y-s-3),(x-2,y-3)],c[6]);line(d,[(x-4,y-s-7),(x+4,y-s-8)],woods[2])
    line(d,[(x+2,y-s+1),(x+4,y-5),(x+6,y-4)],c[2])
def canvas(d,pts,c,seed):
    rng=Random(seed);poly(d,pts,c[3]);line(d,pts[:3],c[6],2)
    a,b,e,f=pts[:4]
    for i in range(7):
        t=(i+.4)/8;x=a[0]*(1-t)+b[0]*t;y=a[1]*(1-t)+b[1]*t;X=f[0]*(1-t)+e[0]*t;Y=f[1]*(1-t)+e[1]*t
        poly(d,[(x,y),(x+2,y+1),(X+rng.randint(1,5),Y),(X-1,Y)],c[rng.choice([2,4,5])])
def buildings(im):
    d=ImageDraw.Draw(im);y=foot(85)
    # A bent tamarisk carrying a slung sieve net, with stones weighing down the edges.
    for x in (42,117,157):timber(d,(x,foot(x)+1),(x+3,y-48+(x%9)),5)
    canvas(d,[(31,y-45),(97,y-58),(170,y-42),(138,y-32),(90,y-36),(38,y-30)],ramp[1],17)
    timber(d,(84,y-41),(89,y-3),3)
    line(d,[(41,y-31),(64,y-19),(88,y-17),(115,y-31)],woods[3],2)
    for x in range(48,113,7):
        h=round(9*(1-abs(x-80)/36));line(d,[(x,y-32),(x+5,y-22+h)],woods[4])
    for i,x in enumerate((52,67,84,138,152)):bag(d,x,foot(x),6+i%2,i)
    # The proportion and ground slope make this a sunken adobe dye house, not a hut copied along a street.
    x=395;y=foot(478);p=[(x,y+3),(x+5,y-51),(x+18,y-93),(x+39,y-99),(x+52,y-103),(x+107,y-101),(x+123,y-84),(x+143,y-74),(x+162,y-52),(x+168,y+5)]
    poly(d,p,ramp[1][4]);poly(d,[p[6],p[7],p[8],p[9],(x+109,y+2),(x+104,y-47)],ramp[0][2]);line(d,p[2:7],ramp[2][7],4)
    for i in range(17):
        yy=y-6-i*5;xx=x+9+i//2;line(d,[(xx,yy),(xx+7+i%9,yy-1),(xx+18+i%11,yy)],ramp[1][3 if i%2 else 5],2)
    dx=478
    arch=[(dx-20,y+1),(dx-19,y-43),(dx-15,y-54),(dx-7,y-60),(dx+6,y-60),(dx+17,y-52),(dx+21,y-41),(dx+22,y+1)]
    poly(d,arch,woods[0]);line(d,arch[:6],ramp[2][4],5);line(d,[(dx+10,y-50),(dx+14,y-42),(dx+15,y-1)],woods[3],3)
    for xx,yy in ((422,y-65),(434,y-65),(531,y-51)):rect(d,(xx,yy,xx+4,yy+10),woods[1]);line(d,[(xx,yy+11),(xx+5,yy+11)],ramp[2][5])
    for xx in (402,429,450):bag(d,xx,foot(xx),8+(xx%3),xx)
    # Broken colonial seal on a door tile: a drop with a bite cut out at the right.
    poly(d,[(509,y-54),(503,y-43),(505,y-38),(513,y-39),(516,y-46)],wash[3]);rect(d,(513,y-47,518,y-44),ramp[1][4])
    # Two terraces of drying pigment. The awning is off centre; workers left space for the hanging trays.
    for xx in (715,767,810,879,939):timber(d,(xx,foot(xx)+1),(xx,829 if xx<800 else 812),5)
    timber(d,(710,829),(767,829),9);timber(d,(767,829),(813,813),8);timber(d,(813,813),(943,813),9)
    for a,b in [((715,891),(765,832)),((881,859),(840,815)),((880,860),(928,815))]:timber(d,a,b,4)
    for xx,yy in ((754,829),(793,821),(845,813)):timber(d,(xx,yy),(xx-1,779+xx%11),4)
    canvas(d,[(738,783),(787,766),(859,782),(842,795),(783,788),(739,797)],ramp[0],71)
    for i,xx in enumerate(range(824,939,11)):
        for j in range(1+(i*7+i//3)%3):
            yy=808-j*5;poly(d,[(xx,yy),(xx+1,yy-4),(xx+8,yy-4),(xx+9,yy)],ramp[0][2+j]);line(d,[(xx+1,yy-4),(xx+6,yy-4)],ramp[1][5])
    for x in [707,713]:line(d,[(x,foot(x)),(x,824)],woods[3],2)
    for yy in range(830,904,7):line(d,[(707,yy),(713,yy)],woods[6],2)
    for i in range(2):bag(d,914+i*13,foot(914+i*13),8,i)
    # Small window licensed to sell water. Inscribed ticks on the thick base.
    xx=1042;yy=foot(xx);poly(d,[(xx-12,yy),(xx-9,yy-20),(xx-6,yy-27),(xx+8,yy-26),(xx+12,yy)],ramp[2][4]);rect(d,(xx-5,yy-19,xx+5,yy-10),woods[1]);line(d,[(xx-7,yy-9),(xx+7,yy-9)],ramp[2][7],2)
def cistern(d):
    # Trough is deliberately empty. The runtime fills its interior after the player works the handle.
    y=923;poly(d,[(225,y-2),(234,y-5),(281,y-4),(298,y-3),(295,y+9),(233,y+9)],woods[3])
    rect(d,(230,y-2,293,y+3),woods[1]);line(d,[(231,y+6),(270,y+7),(288,y+5)],ramp[2][5],2)
    timber(d,(303,933),(304,900),6);line(d,[(304,910),(310,896),(317,892)],woods[1],4);oval(d,317,892,3,3,woods[4])
    line(d,[(302,915),(291,915),(286,920)],wash[1],4)
def ledge(im):
    d=ImageDraw.Draw(im);rng=Random(61)
    for e in E:
        if e['a'] not in ['toe','pocket','lip','notch']:continue
        ps=e['points']
        for (x,y),(u,v) in zip(ps,ps[1:]):
            n=max(1,round(abs(u-x)/8));p=[]
            for i in range(n):
                xx=round(x+(u-x)*i/n);zz=round(x+(u-x)*(i+1)/n);yy=round(y+(v-y)*i/n)
                p.extend([(xx,yy),(zz,yy)])
            p+=[(u,v)];under=[(a,b+10+rng.randrange(3,10)) for a,b in p[::-1]]
            poly(d,p+under,ramp[0][2]);line(d,p,ramp[1][6],3)
            for i in range(0,len(p)-2,6):
                a,b=p[i];line(d,[(a,b+4),(a+3,b+6),(a+1,b+10)],ramp[0][3],2)
def front(im):
    d=ImageDraw.Draw(im);rng=Random(911);s=1.4
    # Three foreground bluffs: a narrow foreground shelf only appears where the camera can look down on it.
    for x0,span,gy in [(0,350,1276),(540,202,1298),(1095,170,1233),(1840,270,1281),(2380,116,1288),(2680,142,1028),(2960,113,771),(3280,230,499),(3740,219,417)]:
        h=im.height;pts=[]
        for j in range(0,span+1,5):
            hump=max(0,math.sin(math.pi*j/span));yy=gy+28-38*hump+4*math.sin(j/17)+rng.choice([-1,0,1])
            pts.append((x0+j,yy))
        poly(d,pts+[(x0+span,h),(x0,h)],ramp[3][1]);line(d,pts,woods[3],3)
        for zz in (span*.47,span*.61):
            x=round(x0+zz);y=min(pts,key=lambda p:abs(p[0]-x))[1]+2;sp=Image.fromarray(S.dead_shrub(rng.randint(7,16),x,P));im.alpha_composite(sp,(x-sp.width//2,round(y)-sp.height+1))
def horizon(ls):
    rng=Random(44)
    for k,base,fade in [('ridge',204,.90),('far',260,.79)]:
        im=Image.new('RGBA',size(k));w,h=im.size;x=-84;p=[]
        while x<w:
            span=rng.randint(157,313);e=rng.randrange(3);hh=rng.randint(17,53);floor=base+rng.randint(-8,10)
            if e==0:s=[(0,0),(.22,-6),(.44,-hh),(.53,-hh-1),(.68,-24),(.81,-9),(1,1)]
            elif e==1:s=[(0,0),(.08,-hh*.71),(.15,-hh),(.51,-hh+3),(.56,-hh+17),(.8,-6),(1,2)]
            else:s=[(0,0),(.37,-18),(.62,-hh),(.67,-hh+10),(.75,-hh+10),(.81,-6),(1,2)]
            p.extend([(int(x+t*span),int(floor+zz)) for t,zz in s]);x+=span
        rockband(im,p,h-1,(103,211),.65,84 if k=='far' else 69,fade,'plain');ls[k]=im
    im=Image.new('RGBA',size('midfar'));w,h=im.size
    pts=[(0,482),(69,469),(130,467),(184,458),(238,448),(270,443),(290,424),(301,409),(318,401),(325,386),(347,382),(359,376),(389,378),(418,374),(430,377),(438,395),(451,397),(463,419),(492,436),(543,450),(626,447),(735,449),(838,431),(972,421),(1110,403),(1245,420),(w,444)]
    rockband(im,pts,h-1,(353,410),.19,73,.65)
    ls['midfar']=im
    im=Image.new('RGBA',size('mid'));w,h=im.size
    pts=[(0,639),(132,631),(210,635),(338,639),(423,636),(522,630),(626,620),(691,606),(727,601),(792,611),(885,622),(996,613),(1084,579),(1148,566),(1230,531),(1272,494),(1342,463),(1423,410),(1501,464),(1637,528),(w,519)]
    rockband(im,pts,h-1,(620,620),.54,178,.42,'plain')
    ls['mid']=im
def westmud(im):
    # Water is level. The player walks through the ankle-deep film in front of these islands.
    d=ImageDraw.Draw(im);rng=Random(63)
    for x0,x1,y in [(-20,235,914),(504,671,906),(1426,1592,873),(1650,1782,889)]:
        w=x1-x0;floor=max(foot(x) for x in range(max(0,x0),x1,5))+2
        p=[(x0,y+3),(x0+int(w*.12),y),(x0+int(w*.51),y-1),(x0+int(w*.63),y+1),(x1-7,y),(x1,y+4),(x1+6,floor),(x0,floor)]
        poly(d,p,mix(wash[3],P.mud[2],.46))
        for i in range(17):
            xx=rng.randint(x0+4,x1-15);yy=y+rng.randrange(1,max(2,floor-y));ww=min(rng.randint(3,25),x1-xx)
            line(d,[(xx,yy),(xx+ww,yy)],mix(wash[4 if i%4 else 2],P.mud[3],.52),1)
        for j in range(3):
            xx=x0+int((.10+j*.31)*w);poly(d,[(xx-16,y+3),(xx-9,y+1),(xx+5,y),(xx+12,y+2)],P.mud[2])
def adobe(d):
    # Patches are contiguous with the wall, their rough edge separates clay plaster from a coursed masonry core.
    rng=Random(99);y=foot(478)
    for x0,yy,ww,hh in [(407,875,29,34),(423,839,24,15),(508,904,31,18)]:
        outline=[(x0,yy+2),(x0+ww*.25,yy-2),(x0+ww*.63,yy+2),(x0+ww,yy-4),(x0+ww-2,yy+hh*.65),(x0+ww*.45,yy+hh),(x0+2,yy+hh-5)]
        poly(d,outline,ramp[0][4])
        for j in range(1,int(hh//6)):
            xx=x0+3;Y=int(yy+j*5)
            while xx<x0+ww-6:
                ln=min(rng.randrange(5,12),int(x0+ww-4-xx));line(d,[(xx,Y),(xx+ln-2,Y-1)],ramp[1][4+j%2],2);xx+=ln+2
    for xx in [445,454,523]:
        yy=862+(xx%7);line(d,[(xx,yy),(xx+1,yy+9),(xx-2,yy+15),(xx+1,yy+21)],ramp[0][4])
    timber(d,(456,y),(458,y-46),4);timber(d,(497,y),(494,y-44),4)
    for j in range(4):
        x=466+j*6;line(d,[(x,y-7),(x+1,y-37+j%2*3)],woods[2],2)
    timber(d,(464,y-12),(488,y-14),3);oval(d,486,y-25,2,2,woods[6]);line(d,[(391,y+1),(411,y+1),(424,y-1),(441,y+1)],ramp[0][2],2)
def facepaths(im):
    d=ImageDraw.Draw(im);rng=Random(199);width,height=im.size
    for e in E:
        if e['a'] not in ['toe','pocket','lip','notch']:continue
        for (x,y),(u,v) in zip(e['points'],e['points'][1:]):
            n=max(1,int(abs(u-x)/16));depth=rng.randrange(9,21)
            for j in range(n):
                t=j/n;end=(j+1)/n;xf=x+(u-x)*t;X=x+(u-x)*end;yy=y+(v-y)*t;Y=y+(v-y)*end
                rr=rng.randrange(2,7);pts=[(xf,yy),(X,Y),(X+rr,Y+depth),(X-3,Y+depth+rng.randrange(3,12)),(xf+rr,yy+depth+3),(xf-3,yy+5)]
                poly(d,pts,ramp[0][3+(j//3)%2]);line(d,pts[2:5],ramp[3][2],2)
                line(d,[(xf-1,yy+3),(xf+1,yy+7),(xf+rr,yy+9)],ramp[1][2],1)
                pts=[(xf-1,yy),(X*.45+xf*.55,yy+1),(X,Y-1),(X+2,Y+2),(xf,yy+3)]
                poly(d,pts,ramp[1][5+j%3])
    for xx,key in [(1895,'pocket'),(2190,'lip'),(2020,'notch')]:
        yy=N[key][1];p=[(xx-20,yy+2),(xx-13,yy-1),(xx+10,yy-2),(xx+20,yy+2),(xx+15,yy+8),(xx+6,yy+13),(xx-10,yy+10)]
        poly(d,p,ramp[0][3]);line(d,p[:4],ramp[2][6],2);line(d,p[4:7],ramp[3][2],2)
def crestlife(im):
    d=ImageDraw.Draw(im);rr=Random(85)
    for xx in (2371,2510,2542,2627,2718):
        gy=round(np.interp(xx,[a for a,b in TOP],[b for a,b in TOP]));sz=rr.randrange(5,10)
        sp=Image.fromarray(S.sage(sz,xx,P));im.alpha_composite(sp,(xx-sp.width//2,gy-sp.height+2))
        for j in range(3):
            px=xx+rr.randrange(7,26);yy=round(np.interp(px,[a for a,b in TOP],[b for a,b in TOP]))+1
            poly(d,[(px,yy),(px+3,yy-3),(px+8,yy-2),(px+9,yy)],ramp[0][3])
def safe_bluffs(ls):
    im=Image.new('RGBA',size('front'));d=ImageDraw.Draw(im);rng=Random(75)
    for x0,span in [(0,295),(612,175),(1165,93),(1732,162),(2137,202),(2650,208),(3480,180)]:
        gy=int(1.4*(foot(x0/1.4)-201)+258);p=[]
        for t in range(0,span+1,4):
            a=t/span;yy=gy+12-22*math.sin(math.pi*a)**1.4+2.6*math.sin(t/13)+rng.choice([-1,0,1]);p.append((x0+t,yy))
        poly(d,p+[(x0+span,gy+57),(x0,gy+57)],woods[2]);line(d,p,woods[4],2)
        pp=p[len(p)//3];sp=Image.fromarray(S.dead_shrub(9,x0,P));im.alpha_composite(sp,(pp[0]-sp.width//2,round(pp[1])-sp.height+3))
    ls['front']=im


def piers(im):
    # Eroded flood-channel pockets are carved out of the same strata field as the roof above.
    for x0,footx,top,bottom,w in [(1938,2068,705,899,96),(2151,2191,808,892,83)]:
        x1=footx+w;ww=x1-x0+1;h=bottom-top+1;mask=Image.new('L',(ww,h));d=ImageDraw.Draw(mask)
        p=[(0,0),(w*.60,2),(w*.70,h*.19),(ww*.59,h*.37),(ww*.79,h*.53),(ww*.84,h*.70),(ww-10,h*.91),(ww,h),(ww*.37,h),(ww*.33,h*.84),(ww*.45,h*.67),(ww*.34,h*.50),(ww*.21,h*.37),(ww*.13,h*.2)]
        poly(d,p,255)
        if h>120:
            hole=[(ww*.50,h*.94),(ww*.53,h*.76),(ww*.60,h*.69),(ww*.64,h*.71),(ww*.66,h*.79),(ww*.72,h*.94),(ww*.72,h),(ww*.48,h)]
            poly(d,hole,0)
        route=next(e for e in E if e['a']=='toe' and e['b']=='pocket')['points']; ps=sorted(route)
        tops=np.interp(np.arange(x0,x0+ww),[x for x,y in ps],[y for x,y in ps])
        material=(np.asarray(mask)>0)&(np.arange(h)[:,None]+top>=tops[None,:]+5)
        a=strata(material,x0,top,1957,608,1.,912)
        arr=np.array(a);m=np.asarray(mask)>0;Y,X=np.ogrid[:h,:ww]
        value=np.where(X/ww>.5,.33,.18);arr[:,:,:3]=(arr[:,:,:3]*(1-value[:,:,None])+np.array(ramp[3][1])*value[:,:,None]).astype('u1')
        im.alpha_composite(Image.fromarray(arr),(x0,top))
def pigment(d,x,y,w,h):
    p=[(x-w/2,y),(x-w/2-1,y-h+3),(x-w/2+3,y-h),(x+w/2-5,y-h-1),(x+w/2,y-h+1),(x+w/2+1,y-2),(x+w/2-2,y)]
    poly(d,p,ramp[0][2]);line(d,p[2:5],ramp[1][5],2);line(d,[(x-w*.2,y-h),(x-w*.17,y-1)],woods[5],2);line(d,[(x+w*.27,y-h),(x+w*.28,y)],woods[3],2)
    line(d,[(x-2,y-h*.52),(x+2,y-h*.55),(x+3,y-h*.32)],ramp[2][5])
def detailtown(im):
    d=ImageDraw.Draw(im)
    for x,y,w,h in [(526,925,39,10),(530,915,33,8),(546,928,18,6),(882,872,43,11),(900,871,25,10),(876,862,30,8),(887,854,19,7)]:pigment(d,x,y,w,h)
    for x,y,t in [(482,922,0),(489,921,1)]:
        p=[(x,y),(x+2,y-39+t),(x+8,y-36),(x+7,y-1)]
        poly(d,p,woods[3+t]);line(d,p[:2],woods[5],1)
    line(d,[(484,913),(495,902)],woods[6],2)
    for x,w,h in [(837,16,5),(871,26,4),(896,13,6),(921,20,4)]:
        yy=808;poly(d,[(x-2,yy),(x+1,yy-h),(x+w-3,yy-h-2),(x+w+1,yy-2),(x+w,yy)],ramp[0][4]);line(d,[(x+1,yy-h),(x+w-4,yy-h-1)],ramp[1][6],1)
    # A darned awning, the two missing strips rolled and tied.
    for x,y in [(49,874),(108,875),(774,778)]:
        p=[(x,y),(x+11,y-2),(x+15,y),(x+13,y+4),(x+1,y+5)]
        poly(d,p,woods[4]);line(d,p[1:4],ramp[1][5]);line(d,[(x+3,y-1),(x+3,y+2)],woods[2]);line(d,[(x+9,y-1),(x+9,y+1)],woods[2])
def joints(im):
    # Weathering along joints: plum varnish under delaminating flakes, interrupted sunlit lip on the other face.
    main=np.asarray(im);a=im.getchannel('A');d=ImageDraw.Draw(im);rr=Random(231)
    for x,y,hh,lean in [(1521,817,35,9),(1625,724,57,-7),(1706,631,65,10),(1786,589,42,12),(1812,669,48,-8),(1867,484,68,-11),(1934,558,49,-14),(1984,607,60,14),(2014,697,46,11),(2057,489,69,13),(2184,431,85,22),(2207,583,53,-8),(2281,396,48,13),(2314,514,63,11),(2390,404,37,-13),(2484,317,57,-9),(2560,432,53,9),(2621,399,44,16),(2685,629,71,8),(2774,371,55,-14),(2901,589,47,9)]:
        if not a.getpixel((x,y)):continue
        col=main[y,x,:3];dark=mix(col,ramp[3][0],.46);br=mix(col,ramp[2][7],.40)
        pts=[(x,y),(x+1,y+hh*.14),(x+lean*.26,y+hh*.28),(x+lean*.65,y+hh*.4),(x+lean*.52,y+hh*.58),(x+lean*.95,y+hh*.76),(x+lean,y+hh)]
        if all(a.getpixel((int(xx),int(yy))) for xx,yy in pts):
            line(d,pts,dark,1);line(d,pts[1:4],dark,2);line(d,[(q+2,p) for q,p in pts[2:4]],br,1)
            jx,jy=pts[3];line(d,[(jx,jy),(jx-5,jy+5),(jx-8,jy+13),(jx-14,jy+16)],dark,1)
            poly(d,[(jx-1,jy+2),(jx-5,jy+5),(jx-8,jy+13),(jx-4,jy+11)],mix(col,dark,.56))
    # Pebbles welded into one saltation bed. Larger clasts are rare and have a directional imbrication.
    for base in [(1747,646),(1866,618),(1973,663),(2114,489),(2232,445),(2516,363)]:
        for j in range(rr.randint(6,12)):
            x=base[0]+rr.randrange(-16,26);y=round(base[1]-(x-base[0])*.45+rr.randrange(-3,4))
            if not a.getpixel((x,y)):continue
            c=main[y,x,:3];ww=rr.randrange(2,7)
            poly(d,[(x,y),(x+2,y-2),(x+ww,y-2),(x+ww-1,y),(x+2,y+1)],mix(c,ramp[3][2],.42));line(d,[(x+2,y-2),(x+ww-1,y-2)],mix(c,ramp[2][7],.39))
def trailheads(im):
    d=ImageDraw.Draw(im);rr=Random(299)
    for x,y in [(2343,285),(2693,263)]:
        p=[(x-15,y+2),(x-11,y-3),(x-6,y-7),(x+3,y-8),(x+10,y-4),(x+15,y)]
        poly(d,p,ramp[0][2]);line(d,p[1:4],ramp[2][5],2)
        for j in range(3 if x in (2750,2775) else 1):
            xx=x+(-2,1,2)[j];yy=y-6-j*7;ww=9-2*j
            pp=[(xx-ww,yy),(xx-ww+3,yy-4),(xx-1,yy-7),(xx+ww-2,yy-5),(xx+ww,yy-1),(xx+ww-3,yy+1)]
            poly(d,pp,ramp[1][3+j%2]);line(d,pp[1:4],ramp[2][5+j%2],1)
        if x in (2750,2775):
            line(d,[(x-3,y-9),(x+2,y-13),(x-2,y-16)],woods[1],1)
    for xx in (2394,2407,2684):
        y=int(np.interp(xx,[a for a,b in TOP],[b for a,b in TOP]))+2
        line(d,[(xx,y),(xx-3,y-6),(xx+1,y-10),(xx+8,y-12),(xx+13,y-14)],woods[3],2);line(d,[(xx-2,y-6),(xx+4,y-7),(xx+9,y-11)],woods[4],1)
def bluffcuts(ls):
    im=ls['front'];d=ImageDraw.Draw(im);rr=Random(7)
    for x0,span in [(0,295),(612,175),(1165,93),(1732,162),(2137,202),(2650,208),(3480,180)]:
        a=im.getchannel('A');gy=int(1.4*(foot(x0/1.4)-201)+258)
        for j in range(8):
            xx=x0+rr.randrange(12,span-14);p=np.flatnonzero(np.asarray(a)[:,xx])
            if not len(p):continue
            yy=int(p[0])+rr.randint(2,7);ww=rr.randint(5,17)
            poly(d,[(xx,yy+3),(xx+ww*.42,yy),(xx+ww,yy-1),(xx+ww-3,yy+3),(xx+5,yy+5)],woods[3]);line(d,[(xx+ww*.43,yy),(xx+ww-3,yy-1)],woods[4])
        poly(d,[(x0+span-63,gy+4),(x0+span-45,gy+7),(x0+span-34,gy+16),(x0+span-16,gy+26),(x0+span+1,gy+57),(x0+span+1,gy-45),(x0+span-63,gy-45)],(0,0,0,0))


def carved_route(im):
    # Use the rock's own bedding along the riser. Transverse fractures chip the lower face without dividing it into blocks.
    rr=Random(329)
    for ei,e in enumerate(E):
        if e['kind']!='stairs' or e['a'] not in ('toe','pocket','lip','notch'):continue
        ps=sorted(e['points']);x0=ps[0][0]-7;x1=ps[-1][0]+7;y0=min(v[1] for v in ps)-7;y1=max(v[1] for v in ps)+64
        ww=x1-x0+1;hh=y1-y0+1;xx=np.arange(x0,x1+1)
        raw=np.interp(xx,[u for u,v in ps],[v for u,v in ps])
        top=np.round(raw/3)*3+drift(ww,8,.65,424+ei)-y0
        face=17+drift(ww,39,10,561+ei)+drift(ww,9,2.6,510+ei)
        face*=np.clip((xx-x0+2)/10,.1,1)*np.clip((x1-xx+2)/10,.1,1)
        Y=np.arange(hh)[:,None];depth=Y-top;mask=(depth>=0)&(depth<=face)
        rock=strata(mask,x0,y0,1957,608,1,912);a=np.array(rock);fc=(depth/np.maximum(1,face))
        casts=np.where(fc>.83,.53,np.where(fc>.65,.37,np.where(fc>.22,.25,.14)))
        # Stronger dark backing occurs beneath the crossing where the shelf is freestanding.
        casts=np.minimum(.70,casts+.08*(e['a']=='toe'))
        a[:,:,:3]=np.round(a[:,:,:3]*(1-casts[:,:,None])+np.array(ramp[3][1])*casts[:,:,None])
        im.alpha_composite(Image.fromarray(a),(x0,y0));d=ImageDraw.Draw(im)
        i=4
        while i<ww-10:
            j=min(ww-1,i+rr.randint(5,22));pts=[(x0+k,float(top[k]+y0)) for k in range(i,j+1,2)]
            if len(pts)>1:line(d,pts,ramp[1][rr.choice([4,4,5,6])],1+int(rr.random()<.32))
            if rr.random()<.35:
                k=min(ww-1,j+1);y=top[k]+y0;line(d,[(x0+k,y+2),(x0+k+2,y+5),(x0+k-1,y+9)],ramp[0][3],1)
            i=j+rr.randint(3,13)
    for k in ['lip','pocket','notch','crown']:
        x,y=N[k];w=23 if k=='pocket' else 15;p=[(x-w,y+2),(x-w+6,y-1),(x+5,y),(x+w,y+2),(x+w-4,y+6),(x+1,y+9),(x-9,y+7)]
        poly(ImageDraw.Draw(im),p,ramp[0][3]);line(ImageDraw.Draw(im),p[:4],ramp[1][6],1)


def threshold_marks(im):
    d=ImageDraw.Draw(im); x,y=N['crest'];x-=14
    # Wind cord fixed to a battered trail peg. Two knotted ends of unequal length are left to fray.
    timber(d,(x-36,y-1),(x-34,y-32),5)
    line(d,[(x-34,y-31),(x-23,y-34),(x-10,y-34),(x-3,y-32)],woods[2],4)
    line(d,[(x-33,y-32),(x-22,y-35),(x-13,y-35)],ramp[2][4],1)
    for ox,k,cut in [(-25,6,1),(-6,10,3)]:
        pts=[(x+ox,y-34),(x+ox+1,y-31),(x+ox+2,y-28),(x+ox+1,y-24+cut)]
        line(d,pts,woods[2],3);line(d,[(px-1,py) for px,py in pts[:3]],ramp[2][6],1)
        xx=x+ox+1;yy=y-24+cut
        oval(d,xx,yy,3,2,woods[3]);line(d,[(xx-2,yy-1),(xx+1,yy-1)],ramp[1][7])
        for j in range(4):
            line(d,[(xx-2+j,yy+1),(xx-2+j,yy+3+j%2),(xx-5+j*2,yy+k+j%3)],ramp[1 if j%3 else 2][3+j])
    # A sheared trough has two pieces; a horizontal iron slide projects over the break.
    x,y=N['sluice'];x+=19
    p=[(x-5,y+2),(x-7,y-14),(x+7,y-22),(x+21,y-20),(x+18,y-15),(x+21,y-11),(x+16,y-8),(x+20,y+1)]
    poly(d,p,ramp[0][3]);line(d,p[1:4],ramp[2][6],3);line(d,p[3:7],ramp[3][1],2)
    p=[(x+27,y+2),(x+27,y-7),(x+23,y-10),(x+28,y-13),(x+25,y-17),(x+32,y-20),(x+48,y-17),(x+44,y+1)]
    poly(d,p,ramp[1][3]);line(d,p[4:7],ramp[2][5],2);line(d,[(x-3,y-10),(x+6,y-13),(x+17,y-13)],woods[1],4)
    # The slide passes a riveted sleeve; a short grip turns down at the far end.
    rect(d,(x-1,y-14,x+37,y-10),woods[1]);line(d,[(x+1,y-14),(x+11,y-14),(x+14,y-13),(x+34,y-13)],wash[3]);rect(d,(x+10,y-16,x+15,y-8),woods[3]);rect(d,(x+11,y-16,x+13,y-15),ramp[1][5]);line(d,[(x+35,y-11),(x+35,y-5),(x+32,y-4)],woods[1],3)


def full():
    ls=bg();horizon(ls);im=ls['main'];mainrock(im);joints(im);piers(im);carved_route(im);westmud(im);shore(im);buildings(im);adobe(ImageDraw.Draw(im));cistern(ImageDraw.Draw(im));crestlife(im);trailheads(im);threshold_marks(im);detailtown(im);safe_bluffs(ls);bluffcuts(ls);return ls

def compose(ls,cam):
    xx,yy,p=cam;im=Image.new('RGBA',(480,270))
    for k,s in SC.items():
        if k=='front':
            a,(fx,fy)=S.chen_sprite(7);im.alpha_composite(Image.fromarray(a),(round(p[0]-xx-fx),round(p[1]-yy-fy)))
        x,y=round(xx*s),round(yy*s);im.alpha_composite(ls[k].crop((x,y,x+480,y+270)))
    return im
def output(ls,review):
    for k,cam in C.items():
        f=compose(ls,cam);big=f.resize((1920,1080),Image.Resampling.NEAREST)
        if review:save(big,PRE/'selfcheck'/(review+'_cam_'+k+'.png'))
        else:
            save(f,PRE/('final_cam_'+k+'.png'))
            if k=='0':save(big,PRE/'final_1920.png')
    if not review:
        for k,im in ls.items():save(im,OUT/(k+'.png'))
        sheet=Image.new('RGBA',(W,H),P.haze);sheet.alpha_composite(ls['main']);save(sheet.resize((1208,444),Image.Resampling.NEAREST),PRE/'主层全貌.png')
        dd=ImageDraw.Draw(sheet)
        for e in E:line(dd,e['points'],wash[5] if e['kind']=='walk' else ramp[2][8],5)
        for v in [*D,*A]:
            x,y=N[v['at']];oval(dd,x,y-3,8,8,woods[1]);oval(dd,x,y-3,4,4,ramp[2][8])
        save(sheet.resize((1208,444),Image.Resampling.NEAREST),PRE/'路线.png')
def checks(ls):
    for k,im in ls.items():assert size(k)==im.size and set(np.unique(np.asarray(im.getchannel('A'))))<={0,255}
    for k,cam in C.items():
        res=check_image(np.asarray(compose(ls,cam)),'block_room');print(report(res,k));assert all(row['level']!='FAIL' for row in res)
    m=ls['main'].getchannel('A');dil=m.filter(ImageFilter.MaxFilter(3));ImageDraw.floodfill(dil,(420,960),83);lost=(np.asarray(m)>0)&(np.asarray(dil)==255);print('主层悬空像素',lost.sum());assert not lost.any()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true');ap.add_argument('--review');ap.add_argument('--check',action='store_true');arg=ap.parse_args();ls=full()
    if arg.review:output(ls,arg.review)
    if arg.preview:output(ls,None)
    if arg.check:checks(ls)

