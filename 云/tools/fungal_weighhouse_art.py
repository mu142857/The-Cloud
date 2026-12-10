"""倾钟埠 · 交班地磅房。单屏正侧面剖面，远处花潮 → 罐壳磅房与计量机构 → 近处根叶。
花潮亮档的傍晚。扎口麻袋压在齐地磅台上，拉杆连到铜表，工人从左边取票。品红耳菌贴着墨绿罐壳。
以指定 AI Oscar Python 运行，--design / --thumbs / --preview / --check。各阶段分别执行。
"""
from pathlib import Path
import sys, json, math, argparse
from random import Random
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,"/Users/jiamulin/Desktop/程序programs/AI Oscar")
import oscarkit
from oscarkit.palette import from_lch, srgb_to_oklab
from oscarkit.checks import check_image, report
D=Path(__file__).resolve().parents[1]
OUT=D/'art/fungal_weighhouse'
P=OUT/'_preview'
DS=OUT/'_design'
W,H=480,270
N={'outside':[60,184],'ladder':[108,184],'scale':[270,184],'stair':[319,184],'pit':[393,242],'hatch':[411,242],'loft':[108,112],'ledger':[144,112]}
E=[('outside','ladder','walk'),('ladder','scale','walk'),('scale','stair','walk'),('stair','pit','stairs'),('pit','hatch','walk'),('ladder','loft','ladder'),('loft','ledger','platform')]
def edge(a,b,k):
    pts=[N[a],N[b]]
    if k=='stairs':
        pts=[N[a]]+[[round(319+(i+1)*74/10),round(184+(i+1)*58/10)] for i in range(10)]
    return dict(a=a,b=b,kind=k,points=pts)
ROUTE=dict(size=[W,H],spawn='outside',nodes=N,paths=[edge(*e) for e in E],doors=[dict(at='outside',to='fungal_bellworks',entry='weigh'),dict(at='hatch',to='fungal_dropwell',entry='office')],layers=[dict(name=k,speed=[s,s]) for k,s in [('back',.28),('main',1),('front',1.2)]])
def design():
    (OUT/'walk.json').write_text(json.dumps(ROUTE,indent=2),encoding='utf-8')
    i=Image.new('RGB',(W,H),'#e1d4d4');d=ImageDraw.Draw(i)
    d.polygon([(32,178),(32,77),(74,42),(198,30),(352,36),(420,68),(443,146),(428,245),(310,252),(221,207),(40,207)],fill='#546783')
    d.rectangle((52,80,156,112),fill='#838798');d.rectangle((216,80,327,184),fill='#80797b');d.ellipse((239,70,301,132),fill='#dca0a0')
    d.polygon([(22,184),(319,184),(393,242),(455,242),(455,252),(382,252),(310,195),(22,195)],fill='#344657')
    d.ellipse((389,195,434,242),fill='#355b68')
    for e in ROUTE['paths']: d.line([tuple(p) for p in e['points']],fill='#ece5b6',width=3)
    for x,y in N.values(): d.ellipse((x-3,y-3,x+3,y+3),fill='#ff997d')
    i.save(DS/'布局.png')
if __name__=='__main__' and '--design' in sys.argv: design()
def c(L,C,h): return tuple(map(int,from_lch(L,C,h)))+(255,)
def thumb(bright):
    l=.05 if bright else -.035
    im=Image.new('RGB',(240,135),c(.84+l,.038,323)[:3]); d=ImageDraw.Draw(im)
    def poly(pts,k):d.polygon(pts,fill=k)
    poly([(0,66),(22,41),(46,31),(74,44),(84,51),(55,58),(49,93),(40,94),(40,56),(18,69)],c(.62+l,.13,345))
    poly([(13,92),(17,41),(41,25),(106,11 if bright else 19),(174,17),(204,31),(222,63),(215,122),(150,126),(116,103),(14,103)],c(.38+l,.042,189))
    poly([(22,90),(23,46),(45,32),(106,20),(171,24),(199,37),(212,64),(205,117),(156,120),(118,97)],c(.57+l,.051,173))
    poly([(22,78),(22,52),(63,32),(94,28),(85,48)],c(.81+l,.038,334))
    poly([(13,92),(159,92),(197,121),(218,121),(217,126),(190,126),(155,98),(13,98)],c(.30,.043,216))
    for q in [(33,70,46,92),(55,55,78,58),(98,76,119,91),(131,50,138,92)]:d.rectangle(q,fill=c(.32,.049,206))
    x=137 if bright else 118
    d.ellipse((x-17,37,x+17,70),fill=c(.31,.04,210));d.ellipse((x-13,40,x+13,66),fill=c(.80+l,.045,154)); d.line((x,55,x+7,47),fill=c(.29,.03,251),width=2)
    d.ellipse((195,100,214,120),fill=c(.3,.012,272))
    for x,y,w in ((180,30,9),(189,28,6),(204,43,6),(24,90,7)):
        d.ellipse((x-w,y,x+w,y+5),fill=c(.65+l,.17,344))
    im.resize((W,H),Image.Resampling.NEAREST).save(P/'thumbs'/('thumb_bright.png' if bright else 'thumb_mid.png'))
if __name__=='__main__' and '--thumbs' in sys.argv: thumb(False);thumb(True)
import fungal_codex_art as F
from functools import lru_cache
SP=F.Palette('bright')
@lru_cache(None)
def metal(i):
    return c(.18+.049*i,.026+.020*math.sin(math.pi*i/13),267-i*8)
@lru_cache(None)
def oxide(i):return c(.24+.047*i,.036+.02*math.sin(i/3),352+i*2)
def curve(start,*segs):return F.xy(F.cubic(start,*segs))
def Pgon(d,pts,col):d.polygon(pts,fill=col)
def L(d,pts,col,w=1):d.line(pts,fill=col,width=w,joint='curve')
def R(d,box,col):d.rectangle(box,fill=col)
def O(d,box,col):d.ellipse(box,fill=col)
def blank():return Image.new('RGBA',(W,H))
def plate(d,pts,hi,base,shadow=1):
    Pgon(d,pts,metal(base));L(d,pts[:2],metal(hi),1);L(d,pts[2:4],metal(shadow))
def pin(d,x,y,t=6):
    O(d,(x-2,y-2,x+2,y+2),metal(t-2));R(d,(x-1,y-2,x+1,y-1),metal(t+2));R(d,(x-1,y,x,y+1),metal(t))
def fung(d,x,y,r,h,flip,phase):
    # The oysters erupt sideways from a seam around one attachment; ventral ribs converge on that heel.
    heel=(x,y); arc=[]
    for j in range(33):
        a=j/32*math.pi
        f=math.sin(a)**.63;u=1-math.cos(a)
        arc.append((round(x+flip*r*u),round(y-(h*(.14+.9*f)+.085*r*math.sin(a*5+phase)*f))))
    lower=[(xx,round(yy+2+h*(.26*math.sin(math.pi*j/32)+.08))) for j,(xx,yy) in enumerate(arc)]
    Pgon(d,arc+lower[::-1],SP.petals[4])
    for j in range(3,32,3):
        u=j/32; dx,dy=lower[j];L(d,[heel,(round(x+(dx-x)*.58),round(y+(dy-y)*.34)),(dx,dy)],SP.petals[2+(j%2)],1)
    crest=[(xx,round(yy-h*.32*math.sin(math.pi*j/32))) for j,(xx,yy) in enumerate(arc)]
    Pgon(d,crest+arc[::-1],SP.petals[6]);L(d,crest[3:23],SP.petals[8],2)
    for j in (6,12,16,22):
        xx,yy=crest[j];L(d,[(xx,yy+1),(xx+flip,yy+2),(xx+flip*2,yy+2)],SP.petals[7])
def backdrop():
    im=F.heavens(SP)
    for j in (0,1):
        lay=F.distant(SP,j); im.alpha_composite(lay.crop((96,0,576,270)))
    # The visible marsh is outside the tank, seen through real openings in the main plane.
    d=ImageDraw.Draw(im)
    Pgon(d,[(0,204),(55,191),(105,192),(140,199),(196,196),(270,202),(348,190),(437,189),(479,183),(479,269),(0,269)],metal(6))
    for s,base,fog,seed in [((0,130,56,39,8,-5,1),195,.43,756),((0,69,31,20,-8,3,0),194,.44,408),((0,153,60,43,-8,6,1),196,.41,567)]:
        sp,px=F.mushroom(SP,s,fog,seed);xx={756:28,408:104,567:448}[seed];im.alpha_composite(sp,(xx-px,base-sp.height+1))
    return im
HULL=curve((24,182),((20,147),(23,101),(40,74)),((68,28),(139,19),(210,17)),((269,13),(320,18),(355,25)),((404,36),(437,63),(443,115)),((451,169),(442,221),(430,249)),((409,253),(370,255),(335,252)),((288,250),(255,234),(216,216)),((149,204),(77,211),(35,204)),((28,203),(25,192),(24,182)))
WALL=curve((36,177),((30,147),(34,102),(53,79)),((76,51),(129,35),(193,31)),((251,24),(316,29),(351,36)),((406,53),(424,74),(431,118)),((438,158),(431,211),(419,238)),((365,246),(340,244),(318,239)),((273,230),(247,214),(220,203)),((139,192),(72,196),(43,194)),((40,192),(36,184),(36,177)))
def stamp(d,x,y):
    # Company mark: two interlocked halves of a tipping bowl, clipped corner from years of abrasion.
    Pgon(d,[(x-6,y-4),(x+8,y-4),(x+5,y-1),(x-3,y),(x-5,y+2)],metal(6));Pgon(d,[(x-6,y+1),(x-2,y+2),(x+5,y+1),(x+2,y+4),(x-4,y+4)],metal(6))
def structure():
    im=blank();d=ImageDraw.Draw(im);Pgon(d,HULL,metal(2));Pgon(d,WALL,metal(6))
    # light and wear follow the curved pressure skin, then stop at its edge.
    Y,X=np.mgrid[:H,:W];rng=np.random.default_rng(929)
    ma=Image.new('L',(W,H)); ImageDraw.Draw(ma).polygon(WALL,fill=255);mask=np.asarray(ma)>0
    field=.8*np.sin(X*.027+Y*.015)+.48*np.sin(.012*X-Y*.044)+.29*np.sin(.053*X+Y*.076)
    light=7.8-.0095*X-.007*Y + field*.36 + np.maximum(0,1-np.abs(X-(116+(Y-65)*.82))/60)*2
    vals=np.clip(np.floor(light),3,10).astype(int)
    a=np.asarray(im).copy()
    for n in range(3,11):a[mask&(vals==n)]=metal(n)
    im=Image.fromarray(a);d=ImageDraw.Draw(im)
    L(d,HULL[10:86],metal(7),3);L(d,HULL[17:65],metal(9),1);L(d,WALL[15:79],metal(3),4)
    # ribs and lap seams have a slowly changing width; most are in shade.
    for pts in [curve((48,178),((41,141),(44,99),(61,80)),((77,62),(107,49),(139,42))),curve((302,36),((307,71),(318,102),(320,148)),((325,189),(338,220),(351,239))),curve((371,47),((392,77),(398,111),(399,142)),((397,182),(398,208),(390,238)))]:
        L(d,pts,metal(4),4);L(d,[(x-1,y) for x,y in pts],metal(7))
    # Back pockets where old pieces of paint delaminated around a bolt.
    r=Random(499)
    for x,y,k in [(70,121,17),(232,59,24),(374,86,21),(335,137,15),(389,151,25),(157,93,9),(169,162,13),(319,203,16)]:
        Pgon(d,[(x-k,y),(x-k//3,y-3),(x+2,y-1),(x+k//2,y-3),(x+k,y-2),(x+6,y+2),(x+4,y+8),(x+2,y+12),(x-1,y+4),(x-8,y+3)],metal(5))
        L(d,[(x+3,y+3),(x+3,y+8),(x+2,y+13+r.randint(0,9))],metal(4))
    # Glazing is physically cleared from main; the greenhouse colour is in the independent back layer.
    pane=curve((80,80),((99,62),(132,51),(167,46)),((177,45),(185,45),(193,44)),((182,57),(180,68),(177,79)),((146,83),(110,85),(80,80)))
    Pgon(d,pane,metal(2));win=[(89,77),(103,66),(135,56),(184,48),(174,75),(129,80)]
    Pgon(d,win,(0,0,0,0));L(d,[(84,82),(128,84),(177,80)],metal(9),3)
    for p,q in [((118,62),(114,80)),((149,54),(144,79))]:L(d,[p,q],metal(4),3);L(d,[p,(q[0]-1,q[1])],metal(8))
    # Rain cap: underlapping plates; rivets at actual panel ends.
    eave=curve((17,93),((41,47),(109,21),(186,13)),((261,5),(331,14),(369,25)),((407,38),(430,53),(443,79)))
    L(d,eave,metal(3),7);L(d,[(x,y-3) for x,y in eave],metal(8),2)
    for j in (5,14,24,37,50,56):x,y=eave[j];pin(d,x,y+1)
    return im
def hardware(d):
    # street door with deep rebate; six-foot opening, pivot and battered kick plate.
    Pgon(d,[(39,184),(39,142),(45,132),(64,127),(77,130),(81,137),(81,184)],metal(3))
    Pgon(d,[(44,184),(44,143),(48,137),(65,132),(73,133),(75,140),(75,184)],metal(7))
    Pgon(d,[(48,184),(48,143),(53,138),(69,136),(72,140),(72,184)],metal(3))
    Pgon(d,[(50,181),(50,147),(54,139),(65,138),(67,177)],metal(5))
    R(d,(65,159,71,161),metal(9));L(d,[(50,175),(62,174)],metal(6),2)
    # The shelf's centre is flat at the walked height. The two cheeks curve inward to the return brackets.
    face=cp((63,115),((63,111),(65,110),(70,110)),((85,110),(137,109),(149,110)),((155,110),(158,111),(157,114)),((157,117),(154,118),(151,119)),((147,121),(144,124),(143,128)),((141,126),(141,120),(138,118)),((128,115),(87,116),(76,118)),((71,120),(70,123),(68,127)),((67,120),(63,119),(63,115)))
    pg(d,face,TIN[2])
    pg(d,cp((64,113),((65,110),(69,110),(75,110)),((90,110),(137,109),(152,110)),((157,111),(154,113),(152,114)),((130,114),(91,114),(64,113))),TIN[6])
    strok(d,[(68,111),(92,111),(109,110),(139,110)],blend(TIN[8],RUST[5],.25),2)
    for x in (68,143):
        strok(d,cp((x,123),((x+1,117),(x+4,116),(x+8,114))),TIN[4],2)
        pin(d,x+1,117,4)
    for xx in (103,113): R(d,(xx,109,xx+2,183),metal(3));L(d,[(xx,112),(xx,176)],metal(7))
    for j in range(9):y=113+j*8;R(d,(104,y,114,y+2),metal(5));R(d,(105,y,111,y),metal(9))
    # Service hatch below the staircase, barrel collar and old keeper.
    O(d,(386,192,435,246),metal(3));O(d,(389,195,431,243),metal(7));O(d,(393,199,426,239),metal(2))
    Pgon(d,[(407,203),(423,202),(428,207),(429,230),(424,235),(412,236),(406,232)],metal(5))
    L(d,[(411,206),(423,205),(425,210)],metal(8),2)
    for yy in (210,230):R(d,(422,yy,432,yy+2),metal(4));R(d,(428,yy,430,yy+1),metal(8))
    O(d,(406,216,417,228),metal(3));O(d,(408,218,415,225),metal(6));L(d,[(409,225),(416,218)],metal(9),2)
def floor(d):
    # Outline follows the actual staircase, with a single cast stringer under the nosings.
    stairs=[(319,184)]
    for i in range(1,11):
        x,y=N['stair'];nx=x+round(i*74/10);ny=y+round(i*58/10)
        stairs.extend([(nx,stairs[-1][1]),(nx,ny)])
    base=[(0,185),(19,183),(319,184)]+stairs[1:]+[(450,242),(478,245)]
    Pgon(d,base+[(478,255),(394,254),(377,245),(307,197),(26,203),(0,202)],metal(3))
    L(d,base,metal(8),2)
    for x in (22,81,136,306):
        R(d,(x,190,x+6,195),metal(4));pin(d,x+3,193,4)
    L(d,[(314,194),(379,245),(396,249)],metal(5),2)
    # feet and roots tie the actual shell into bog mud beneath the cut floor.
    Pgon(d,[(32,197),(54,197),(47,217),(42,231),(35,247),(29,249),(32,230)],metal(4))
    Pgon(d,[(348,245),(370,248),(372,269),(349,269)],metal(3))
    L(d,[(37,202),(35,226),(32,241)],metal(6),2)
def details(d):
    # Drying clothes and thick glove liners on a curved wire.
    pts=curve((171,61),((182,72),(211,72),(237,65)))
    L(d,pts,metal(4));pin(d,171,61);pin(d,237,65)
    for x,y,drift in [(182,67,1),(196,69,-2)]:
        Pgon(d,[(x,y),(x+6,y),(x+5,y+7),(x+drift+6,y+12),(x+drift+5,y+17),(x+3,y+16),(x+1,y+12),(x-1,y+11),(x-2,y+7)],oxide(5))
        L(d,[(x,y+3),(x+2,y+6),(x+2,y+10)],oxide(7));R(d,(x+1,y-3,x+2,y+1),metal(8))
    # worker's unused tin lunch kettle on a spare stool, folded cloth and wet gumboots
    R(d,(147,159,169,162),metal(7))
    for x in (149,166):L(d,[(x,163),(x-1,181)],metal(4),2)
    O(d,(150,144,160,158),metal(4));R(d,(153,143,157,144),metal(7));L(d,[(153,146),(152,151),(154,156)],metal(8),2);d.arc((150,139,161,152),180,354,fill=metal(6),width=1)
    for x,y,k in [(126,183,0),(135,183,2)]:
        Pgon(d,[(x,y-12+k),(x+5,y-12+k),(x+4,y-4),(x+8,y-2),(x+8,y),(x-1,y)],metal(3))
        L(d,[(x,y-11+k),(x+3,y-11+k)],metal(7))
    # The porcelain company mark sits on the wall, independent from the low service light.
    R(d,(335,93,365,113),metal(4));R(d,(337,95,363,110),metal(7))
    stamp(d,350,103);L(d,[(340,94),(352,94),(357,95)],metal(10));pin(d,363,112,5)
    # A fold of wet fungus follows the upper-right lap joint.
    root=curve((350,29),((362,33),(370,37),(369,48)),((369,61),(382,62),(385,77)),((389,90),(381,94),(388,106)))
    L(d,root,SP.leaf[2],5);L(d,[(x-1,y) for x,y in root[:46]],SP.leaf[5],2)
    for x,y,r,h,k,phase in [(82,90,6,4,-1,.3),(88,90,4,3,1,.5),(303,179,7,4,1,1.2)]:
        fung(d,x,y,r,h,k,phase)
def foreground():
    im=blank();d=ImageDraw.Draw(im);r=Random(635)
    # Recut the bank itself: long water-smoothed coves with a raised root collar and a shallow concave return.
    bank=cp((0,247),((27,245),(49,262),(74,259)),((98,256),(126,249),(151,255)),((168,261),(182,267),(205,265)),((231,263),(238,256),(263,255)),((305,255),(318,240),(342,242)),((371,245),(374,251),(390,249)),((413,246),(423,238),(444,242)),((457,243),(465,246),(479,245)))
    ridge=[(x,round(np.interp(x,[z[0] for z in bank],[z[1] for z in bank]))) for x in range(W)]
    Pgon(d,ridge+[(479,269),(0,269)],SP.leaf[1])
    for left,right,deep in [(40,117,6),(123,205,4),(242,360,8),(414,475,5)]:
        rr=ridge[left:right];n=len(rr)
        low=[(x,y+round(math.sin(i/max(1,n-1)*math.pi)*deep)) for i,(x,y) in enumerate(rr)]
        pg(d,rr+low[::-1],blend(SP.leaf[1],SP.leaf[3],.32));strok(d,rr[n//5:n//2],blend(SP.leaf[2],TIN[6],.28))
    for x,reach,h in [(1,37,57),(13,38,36),(115,27,14),(142,19,10),(462,29,28),(478,31,50)]:
        y=ridge[x][1]+4;F.thicket(im,SP,x,y,reach,h,x+999,front=True)
    # Two lateral pilings and their wet mineral feet frame the entrance without covering Chen.
    Pgon(d,[(0,194),(3,194),(8,212),(11,239),(14,257),(0,263)],metal(2))
    L(d,[(1,201),(5,218),(8,237)],metal(6),2)
    return im
def first_repairs(d):
    # Fold fungus from its heel. Each bracket has an asymmetric profile, bright weathered crown and branching gills.
    ears=[(364,42,20,11,-1,1),(371,50,25,15,1,2),(372,57,13,9,-1,3),(381,67,12,7,1,1),(385,75,7,6,-1,0)]
    for x,y,w,h,k,key in ears:
        ul=curve((0,0),((w*.05,-h*.5),(w*.28,-h*1.4),(w*.71,-h*1.23)),((w*.87,-h*1.26),(w,-h*.75),(w*1.12,-h*.74)))
        low=curve(ul[-1],((w*.92,-h*.36),(w*.74,-h*.08),(w*.54,-h*.15)),((w*.32,-h*.12),(w*.16,h*.16),(0,0)))
        def tr(p):return [(round(x+k*u),round(y+v+.035*u*key)) for u,v in p]
        Pgon(d,tr(ul+low),SP.petals[4]);L(d,tr(ul[:27]),SP.petals[7],3);L(d,tr(ul[8:25]),SP.petals[8])
        for j in (7,13,20,27):
            ux,uy=low[j];L(d,tr([(0,0),(ux*.45,uy*.18-1),(ux,uy)]),SP.petals[2 if j!=13 else 3])
        L(d,tr(low[6:15]),SP.petals[6])
    L(d,[(307,184),(307,181),(309,179),(310,178)],SP.leaf[3],3)
    L(d,[(310,178),(309,180),(308,183),(314,184)],SP.leaf[6])
    # Hatch leaf is hinged right, open towards the viewer's right in side elevation.
    O(d,(394,200,425,239),metal(1))
    for x in (402,414):
        L(d,[(x,239),(x,210),(x+2,207)],metal(5),2)
    for y in (215,225,234):L(d,[(403,y),(415,y-1)],metal(6),2)
    Pgon(d,[(421,201),(430,197),(439,202),(440,229),(434,237),(423,236),(425,228)],metal(4))
    Pgon(d,[(426,204),(431,201),(436,204),(436,228),(431,232),(427,230)],metal(6))
    L(d,[(430,201),(435,203),(436,207)],metal(9));L(d,[(430,215),(434,213),(434,219),(431,220)],metal(3),2)
    for yy in (207,230):R(d,(420,yy,427,yy+2),metal(3));R(d,(422,yy,425,yy),metal(9))
    # Recessed ticket desk. The right-hand leaf opens on the same 141-pixel hinge at top and bottom.
    pg(d,cp((115,109),((114,101),(114,96),(117,94)),((121,91),(130,91),(136,91)),((141,91),(143,93),(143,99)),((143,105),(142,109),(140,110))),TIN[3])
    pg(d,[(118,108),(118,98),(121,95),(135,94),(140,95),(139,108)],TIN[1])
    strok(d,cp((116,99),((117,94),(123,93),(134,93)),((138,93),(141,93),(142,95))),TIN[8],2)
    for x,y,w,h,t in [(120,99,4,9,6),(125,96,3,12,8),(130,101,4,7,7)]:
        pg(d,[(x,y),(x+w,y-1),(x+w+1,y+h-1),(x+1,y+h-1)],oxide(t))
        strok(d,[(x+1,y+2),(x+w-1,y+2)],oxide(10))
    pg(d,[(141,94),(148,91),(151,92),(152,95),(152,103),(150,106),(141,108)],TIN[4])
    pg(d,[(142,96),(148,94),(150,95),(150,103),(143,105)],TIN[5])
    strok(d,[(141,94),(147,92),(150,92)],RUST[6])
    O(d,(146,99,149,102),TIN[2]);R(d,(147,99,148,99),TIN[7])
    strok(d,[(141,96),(141,106)],TIN[2],2);strok(d,[(141,96),(141,98)],TIN[7])
    strok(d,[(141,104),(141,106)],TIN[7])
    # The last punched coupon feeds over the near edge of the shelf.
    slot=cp((120,105),((123,103),(132,103),(136,104)),((139,105),(138,108),(136,109)),((131,110),(122,110),(120,108)))
    pg(d,slot,TIN[1]);strok(d,slot[2:17],TIN[6])
    strok(d,[(121,108),(125,109),(134,109),(137,108)],TIN[6],2)
    pg(d,[(125,106),(132,106),(132,110),(133,112),(132,118),(129,118),(128,120),(125,119),(126,112),(125,109)],RUST[6])
    pg(d,[(126,106),(131,106),(131,110),(127,111)],TIN[10])
    strok(d,[(126,112),(129,112),(132,111)],RUST[4])
    strok(d,[(127,115),(130,115)],RUST[3]);strok(d,[(127,117),(129,117)],RUST[4])
def under_water(im):
    d=ImageDraw.Draw(im);r=Random(412)
    # Reclaimed sump reflects the broad lower rim; the most distant bank at left is nearly sunlit.
    for y in range(207,270):
        stop=min(11,max(3,round(8.5-(y-207)*.067+math.sin(y*.28)*.5)))
        L(d,[(0,y),(479,y)],metal(stop))
    for j in range(50):
        x=r.randrange(480);y=r.randrange(207,265);w=r.randint(6,36)
        Pgon(d,[(x,y),(x+w//3,y-1),(x+w,y),(x+w//2,y+1)],metal(r.choice([5,6,7,8])))
    for x,y,w in [(13,233,15),(39,244,23),(72,236,7),(111,249,26),(445,230,21)]:
        Pgon(d,[(x-w,y),(x,y-1),(x+w,y),(x+2,y+1)],SP.leaf[7])

def windowlight(d):
    # Reflected rose daylight breaks around the ledger, without crossing the play band in front of Chen.
    Pgon(d,[(83,84),(104,84),(121,104),(119,110),(95,110)],metal(8))
    Pgon(d,[(108,84),(129,83),(150,101),(148,109),(129,111)],metal(8))
    Pgon(d,[(134,83),(157,82),(170,92),(180,103),(164,106),(155,102)],metal(7))
    L(d,[(86,84),(108,85),(128,84)],oxide(8))
    L(d,[(132,84),(134,88),(135,93),(136,95)],oxide(7))
    # Vertical rust at old window screws has a different hue to daylight.
    for x,y,h in [(84,84,8),(129,84,11),(174,81,6)]:
        Pgon(d,[(x-2,y),(x+3,y),(x+2,y+4),(x+1,y+h),(x-1,y+h-2)],oxide(6))
def second_repairs(d):
    # Thumb, palm and rolled cuffs read in silhouette, not from tiny detached finger spots.
    for x,y,k,dx in [(182,67,1,0),(197,69,-1,1)]:
        pts=[(-3,0),(4,-1),(6,5),(5,8),(9,10),(8,13),(5,12),(5,17),(3,18),(1,15),(0,18),(-2,17),(-3,13),(-5,11),(-5,8),(-3,5)]
        Pgon(d,[(x+k*xx,y+yy-dx) for xx,yy in pts],oxide(5))
        Pgon(d,[(x+k*xx,y+yy-dx) for xx,yy in [(-4,0),(4,-1),(5,2),(-2,4),(-4,3)]],oxide(8))
        L(d,[(x-2*k,y+5),(x-2*k,y+8),(x,y+11)],oxide(7));L(d,[(x+k,y+15),(x+2*k,y+12)],oxide(4))
    # A recessed notice light on its own two lugs. The bottom clip casts a shadow on the wall.
    pl=cp((360,173),((359,169),(362,166),(366,166)),((372,166),(375,169),(375,174)),
          ((375,182),(371,184),(366,184)),((361,184),(360,181),(360,173)))
    pg(d,pl,TIN[2]);strok(d,pl[10:28],TIN[5],2)
    pg(d,cp((362,173),((367,169),(372,171),(372,175)),((373,180),(366,182),(363,179))),c(.707,.073,55))
    pg(d,cp((363,174),((365,172),(369,172),(370,174)),((370,177),(367,179),(364,178))),c(.78,.089,75))
    strok(d,[(360,171),(366,170),(374,171)],TIN[3],3);strok(d,[(361,170),(366,169),(370,170)],TIN[7])
    strok(d,[(361,179),(367,180),(373,179)],TIN[3],3);strok(d,[(363,179),(368,179)],RUST[5])
    # The loading step is built of 10 independent iron plates. Its vertical riser stays in shadow.
    for j in range(10):
        x=319+round(j*74/10);y=184+round(j*58/10);xx=319+round((j+1)*74/10);yy=184+round((j+1)*58/10)
        R(d,(x+1,y,xx,y+2),metal(6+j%2));R(d,(xx-1,y+2,xx+1,yy),metal(3))
        R(d,(x+2+(j%2),y,xx-2,y),metal(9 if j in (0,3,4,8) else 8))
        R(d,(xx-1,y+1,xx+1,y+1),metal(5))
    # A little green salting around the hatch has one wet shoulder facing the lamp.
    for x,y in [(396,205),(393,210),(390,222)]:L(d,[(x,y),(x-1,y+2),(x-1,y+5)],SP.leaf[5])
def water_reflection(im):
    d=ImageDraw.Draw(im)
    for x,y,w in [(13,233,15),(39,244,23),(72,236,7),(111,249,26),(445,230,21)]:
        Pgon(d,[(x-w,y),(x,y-1),(x+w,y),(x+2,y+1)],metal(7))
    Pgon(d,[(27,246),(40,246),(38,248),(32,249),(37,250),(31,252),(22,253),(29,251),(25,249)],metal(4))
    L(d,[(22,245),(33,244),(44,245),(50,245)],c(.58,.025,322),2)
    Pgon(d,[(82,241),(111,240),(132,241),(139,242),(117,242),(106,241)],c(.54,.024,306))

ENAMEL=[c(*v) for v in ((.29,.029,270),(.70,.059,15),(.81,.043,29),(.34,.039,201))]
def enamel_pan(d,x,y):
    """The same chipped enamel routing plate is bolted to both faces of the passage."""
    def ps(a):return [(x+i,y+j) for i,j in a]
    shadow,clay,lit,ink=ENAMEL
    shape=[(-10,-5),(-8,-7),(6,-7),(7,-5),(10,-4),(10,5),(8,7),(-9,7),(-10,5)]
    d.polygon(ps([(a+1,b+1) for a,b in shape]),fill=shadow)
    d.polygon(ps(shape),fill=clay)
    d.line(ps([(-9,-5),(-7,-6),(4,-6)]),fill=lit)
    # Old stamped line descends from a lifting eye to the two ends of a weighing dish.
    d.line(ps([(-5,1),(0,-4),(4,0)]),fill=ink)
    d.polygon(ps([(-7,1),(6,1),(4,4),(-3,4),(-6,3)]),fill=ink)
    d.point((x-8,y-3),fill=ink);d.point((x+8,y+5),fill=ink)

# The tank is being used from inside. Tones pivot from the lower wet green lip to plum cast steel
# and warm zinc where the fenestration catches the late open sky.
from oscarkit.palette import to_lab,oklab_to_srgb
@lru_cache(None)
def blend(a,b,t):
    return tuple(map(int,oklab_to_srgb((to_lab(tuple(a[:3]))*(1-t)+to_lab(tuple(b[:3]))*t)[None])[0]))+(255,)
TIN=[c(*z) for z in [(.196,.030,291),(.244,.031,277),(.285,.032,251),(.335,.038,221),(.389,.038,205),(.447,.037,197),(.51,.033,185),(.572,.024,147),(.634,.028,72),(.691,.040,37),(.760,.049,24),(.838,.045,32)]]
RUST=[c(*z) for z in [(.267,.030,323),(.327,.038,331),(.384,.046,345),(.433,.052,356),(.498,.055,9),(.566,.051,24),(.644,.043,38)]]
def cp(*pts):return curve(pts[0],*pts[1:])
def strok(d,p,b,w=1):L(d,[(int(round(x)),int(round(y))) for x,y in p],b,w)
def pg(d,p,b):Pgon(d,[(int(round(x)),int(round(y))) for x,y in p],b)
def exterior_dusk():
    # A low, gently torn cloud shelf crosses the two windows. The marsh is reflected along individual banks.
    im=F.heavens(SP);d=ImageDraw.Draw(im)
    for s0,r1,r2,z in [(-27,100,109,31),(291,165,112,35),(194,158,96,102)]:
        xx=np.arange(s0,s0+r1+r2);t=(xx-s0)/(r1+r2)
        base=z+3.6*np.cos(t*math.pi*1.21)-2*np.sin(t*math.pi*2.32)
        edge=base-(7*np.exp(-((t-.28)/.20)**2)+4*np.exp(-((t-.41)/.085)**2)+6*np.exp(-((t-.61)/.16)**2))*np.sin(t*math.pi)
        k=np.clip(s0+r1,0,W-1);co=im.getpixel((int(k),z))
        pg(d,list(zip(xx,edge))+list(zip(xx[::-1],base[::-1])),blend(co,tuple(SP.cloud),.45))
        hi=slice(int(len(xx)*.14),int(len(xx)*.48))
        strok(d,list(zip(xx[hi],edge[hi])),blend(co,tuple(SP.air),.34))
    for j,off in ((0,320),(1,595)):
        l=F.distant(SP,j);im.alpha_composite(l.crop((off,0,off+480,270)))
    # Outside lake with a scalloped shoreline. Instead of a wedge cut from the sky,
    # the sun is reflected only in quiet water between stems.
    arr=np.array(im);X=np.arange(W);near=149+np.rint(1.15*np.sin(X*.037)+1.35*np.sin(X*.093)+.45*np.sin(X*.24)).astype(int)
    surf=arr.copy()
    for j in range(145,215):
        delta=j-near;select=delta>=0
        reflected=np.clip(np.rint(near-.53*delta).astype(int),0,149)
        swell=np.clip(np.rint(X+1.2*np.sin(j*.42+X*.035)+.7*np.cos(j*.16-X*.08)).astype(int),0,W-1)
        scene=srgb_to_oklab(surf[reflected,swell,:3])
        f=np.rint(8*np.clip((delta+2*np.cos(X*.069+j*.72))/53,0,1))/8
        deep=to_lab(tuple(TIN[5][:3]))[None,:]*f[:,None]+to_lab(tuple(SP.air))[None,:]*(1-f[:,None])
        middle=np.clip((.40+.1*np.sin(j*.34)+.23*np.sin(X*.03)-np.abs(X-198)*.001),.19,.61)
        reflected_col=scene*middle[:,None]+deep*(1-middle[:,None])
        shaft=np.clip(1-np.abs(X-177-3.3*np.sin(j*.39)-1.3*np.cos(j*.97))/13,0,1)
        amount=(.24+.27*np.cos(j*.57)**2)*shaft*np.clip(1-delta/64,0,1)
        reflected_col=reflected_col*(1-amount[:,None])+to_lab((239,202,171))[None,:]*amount[:,None]
        arr[j,select,:3]=oklab_to_srgb(reflected_col)[select]
    im=Image.fromarray(arr);d=ImageDraw.Draw(im)
    for p0,p1,p2,p3 in [((19,155),(28,153),(47,157),(61,155)),((302,164),(310,166),(327,164),(344,164)),((131,174),(146,173),(162,176),(174,175)),((447,159),(463,159),(470,158),(481,160))]:
        strok(d,cp(p0,(p1,p2,p3)),blend(TIN[7],RUST[6],.50))
    # Receding old pink fan at the taller pane; a younger pair at the sill casts the long shadows.
    for x,b,h,w,rise,tilt,key,f in [(7,192,155,41,28,-2,11,.22),(205,154,110,42,23,-4,93,.40),(394,187,109,44,26,-3,49,.34),(491,203,175,78,43,5,65,.21)]:
        mush,foot=F.mushroom(SP,(0,h,w,rise,(-8,6)[key%2],tilt,1),f,key)
        # A submerged stem is shorter, less chromatic and breaks naturally under a single capillary ripple.
        yy,xx=np.mgrid[:22,:mush.width];ref=np.array(mush)[np.clip(mush.height-1-(yy*1.64).astype(int),0,mush.height-1),np.clip(xx+(1.55*np.sin(yy*.52)+.5*np.cos(yy*.87)).round().astype(int),0,mush.width-1)].copy()
        for row in range(22):
            fy=b+row
            if fy>=H:break
            lo=max(0,x-foot);hi=min(W,x-foot+mush.width)
            if hi<=lo:continue
            sec=ref[row,lo-(x-foot):hi-(x-foot)];mask=sec[:,3]>0
            bgpx=np.array(im.crop((lo,fy,hi,fy+1)))[0];t=.5*(1-row/22)**.65
            bgpx[mask,:3]=oklab_to_srgb(srgb_to_oklab(bgpx[mask,:3])*(1-t)+srgb_to_oklab(sec[mask,:3])*t)
            im.paste(Image.fromarray(bgpx[None]),(lo,fy))
        im.alpha_composite(mush,(x-foot,b-mush.height+1))
        wet=cp((x-w*.38,b+1),((x-w*.27,b-1),(x+w*.17,b+1),(x+w*.37,b)));strok(ImageDraw.Draw(im),wet,blend(TIN[7],RUST[6],.42))
    for x,b,w,h,k in [(9,191,30,28,91),(40,195,28,21,191),(190,155,40,11,427),(378,188,33,17,63),(478,202,55,43,911)]:
        F.thicket(im,SP,x,b,w,h,k,fog=.27)
    # Reflect the actual bank into the sump. Nearby obstructions make compact, erratic spans of quiet water.
    a=np.array(im);Y,X=np.mgrid[:H,:W];lake=201+3*np.sin(X*.021)-2*np.cos(X*.043);v=Y-lake
    ink=np.asarray([k[:3] for k in TIN]);source=a.copy()
    for row in range(196,H):
        m=v[row]>=0
        if not np.any(m):continue
        ix=np.arange(W);twist=np.rint(1.2*np.sin(row*.63+ix*.02)+1.4*np.sin(row*.21+ix*.028)).astype(int)
        ry=np.clip(np.rint(lake[row]-v[row]*.79).astype(int),0,H-1)
        ref=source[ry,np.clip(ix+twist,0,W-1),:3]
        optical=.42+.3*np.clip(v[row]/60,0,1); rowlab=srgb_to_oklab(ref)
        val=oklab_to_srgb(rowlab*(1-optical[:,None])+to_lab(tuple(TIN[4][:3]))*optical[:,None])
        a[row,m,:3]=val[m]
    im=Image.fromarray(a);d=ImageDraw.Draw(im)
    for x,y,w in [(17,210,37),(25,220,24),(56,235,39),(156,221,53),(181,234,61),(270,240,52),(437,230,43),(461,213,29)]:
        pts=cp((x-w,y),((x-w*.48,y+1),(x-w*.2,y-2),(x+1,y-1)),((x+w*.25,y-2),(x+w*.64,y+1),(x+w,y)))
        strok(d,pts,blend(TIN[7],RUST[6],.39),1)
    return im
def blade(d,root,end,off,width,cols):
    x,y=root;xx,yy=end;cv=cp((x,y),((x+off,y-(y-yy)*.39),(xx-off*.15,yy+(y-yy)*.14),(xx,yy)))
    z=np.sin(np.linspace(0,math.pi,len(cv)))**.68
    b=[(a+f*width,j+f*width*.24) for (a,j),f in zip(cv,z)]
    pg(d,cv+b[::-1],cols[0]);strok(d,cv[4:17],cols[1]);return cv
def fen_reeds(d,x,y,s,flip=1):
    def xy(u,v):return(x+u*s*flip,y+v*s)
    for i,(u,v,off,w) in enumerate([(-15,-39,-12,3),(-24,-27,-12,4),(-16,-53,-3,3),(2,-70,2,3),(7,-45,5,4),(26,-59,19,3),(39,-37,18,3),(24,-22,18,5),(-30,-15,-11,4),(0,-28,-4,4)]):
        blade(d,xy((i%3)-1,0),xy(u,v),off*s*flip,w*s*flip,(SP.leaf[[3,4,2,5,3][i%5]],blend(SP.leaf[4+(i%3)],RUST[6],.19) if i%3==1 else SP.leaf[3+i%3]))
    for u,v,w in [(-5,-60,6),(18,-48,8)]:
        cv=cp(xy(1,0),(xy(5,-19),xy(u+3,v+15),xy(u,v)));strok(d,cv,TIN[5],2)
        pp=[xy(u,v+1),xy(u-w*.5,v-1),xy(u-w*.45,v-8),xy(u-w*.16,v-10),xy(u+1,v-9),xy(u+1.5,v-2)];pg(d,pp,RUST[2]);strok(d,pp[2:5],RUST[5],1)
def bulged_shell():
    im=blank();d=ImageDraw.Draw(im);pg(d,HULL,TIN[1]);pg(d,WALL,TIN[4])
    mask=Image.new('L',(W,H));ImageDraw.Draw(mask).polygon(WALL,fill=255);m=np.asarray(mask)>0
    Y,X=np.mgrid[:H,:W];a=np.array(im);bb=np.array(TIN)
    # Broad unequal pressure panels, illuminated by the left opening; crenulated paint is confined to plate edges.
    ax=(X-231)/211;ay=(Y-137)/126
    light=4.2+1.7*np.maximum(0,1-abs(ax+.30)*1.3)-.93*ax-.57*ay
    light+=.72*np.cos(ay*2.1+ax*.89)-1.12*np.maximum(0,ay-.2)-.98*np.maximum(0,-ay-.46)*3.1
    wob=.86*np.sin(X*.037+Y*.014)+.68*np.sin(X*.015-Y*.077)+.44*np.cos(Y*.23+X*.041)+.24*np.sin(X*.3+Y*.48)
    # The strip between two window bars projects down the curvature; two overlapping reflections die away before the east seam.
    ray=(X-.99*(Y-64));fall=np.clip((228-X)/87+.45,0,1)*np.clip((208-Y)/42,0,1)
    ray1=np.maximum(0,1-abs(ray-136)/52);ray2=np.maximum(0,1-abs(ray-191)/36)
    lit=(1.95*ray1+1.50*ray2)*fall
    ixs=np.clip(np.floor(light+lit+.25*wob).astype(int),1,10);a[m]=bb[ixs[m]]
    # Green paint thins and oxidises under lap joints, not across the entire steel plate.
    rust=np.array(RUST)
    influences=np.zeros((H,W),float)
    for x,y,rx,ry in [(207,33,46,11),(321,51,20,46),(352,104,35,14),(392,178,40,27),(121,120,48,13),(292,181,39,9),(52,142,16,29),(205,204,50,14)]:
        q=((X-x)/rx)**2+((Y-y)/ry)**2
        influences=np.maximum(influences,1-q)
    neck=Y-(39+8*np.sin((X-175)*.013)+.12*(X-198))
    seam=np.exp(-(neck/7.)**2)*np.clip((X-192)/53,0,1)*np.clip((392-X)/44,0,1)
    value=influences*.95+seam*.51+wob*.29-.18*np.cos(X*.077+Y*.175)
    for threshold,offset in [(.62,0),(.93,1),(1.22,2)]:
        t=m&(value>threshold);ir=np.clip(((light[t]-2)*.66+offset*.43+np.sin(X[t]*.035)).astype(int),0,6);a[t]=rust[ir]
    im=Image.fromarray(a);d=ImageDraw.Draw(im)
    # Curved double-overlap welds. They terminate at the flanges; each side receives its own colour.
    for pts,w in [(cp((44,185),((36,140),(41,102),(63,81)),((87,57),(111,48),(136,40))),4),
      (cp((224,29),((233,43),(242,58),(249,77))),3),
      (cp((307,32),((313,64),(325,93),(326,129)),((328,171),(341,214),(352,239))),5),
      (cp((367,42),((394,78),(402,117),(402,148)),((403,185),(402,209),(395,239))),3)]:
        strok(d,pts,TIN[2],w);strok(d,[(x-2,y) for x,y in pts],TIN[5],2);strok(d,[(x-2,y) for x,y in pts[4:18]],TIN[7])
    for pts,w in [(cp((61,117),((98,109),(151,105),(184,102)),((214,101),(228,100),(251,102))),2),(cp((328,125),((368,129),(400,137),(430,146))),2)]:
        strok(d,pts,TIN[3],w);strok(d,[(x,y-1) for x,y in pts[3:32]],TIN[6])
    eave=cp((29,106),((41,48),(109,21),(186,13)),((261,5),(331,14),(369,25)),((411,39),(434,65),(440,102)))
    strok(d,eave,TIN[2],8);strok(d,[(x,y-3) for x,y in eave],TIN[5],3);strok(d,[(x,y-4) for x,y in eave[3:30]],TIN[9],2)
    for j in (5,15,23,39,50,57):
        x,y=eave[j];pin(d,x,round(y+1))
    # The long transect is a real cut. A rounded sill rolls into the jamb, stretching beneath the oldest roof lap.
    up=cp((68,89),((100,60),(138,45),(182,41)),((212,38),(232,41),(247,48)))
    lo=cp((247,48),((230,58),(218,72),(205,81)),((166,84),(114,91),(68,89)))
    pg(d,up+lo,TIN[1]);strok(d,[(x,y-2) for x,y in up[2:-3]],TIN[7],3)
    pane=cp((81,82),((80,80),(96,70),(109,63)),((135,51),(160,46),(182,45)),((209,42),(231,46),(231,49)),((231,51),(227,54),(221,60)),((214,68),(208,75),(201,77)),((168,81),(137,81),(114,83)),((104,84),(83,86),(81,82)))
    pg(d,pane,(0,0,0,0));strok(d,[(x,y+2) for x,y in lo[1:-1]],TIN[7],3);strok(d,lo[23:56],TIN[10],2)
    for j,(u,v) in enumerate([((126,58),(118,85)),((176,43),(165,82)),((211,44),(201,79))]):
        strok(d,[u,v],TIN[2],4);strok(d,[(u[0]-1,u[1]),(v[0]-1,v[1])],TIN[7],1)
    vent=cp((375,126),((388,114),(410,115),(423,125)),((425,132),(426,145),(424,151)),((404,147),(385,146),(373,146)),((373,139),(372,129),(375,126)))
    pg(d,vent,TIN[1]);ap=cp((378,129),((391,119),(406,120),(419,126)),((420,133),(420,139),(420,145)),((405,144),(387,142),(377,142)),((376,136),(377,131),(378,129)))
    pg(d,ap,(0,0,0,0));strok(d,vent[38:60],TIN[6],3)
    for x,y in [(390,121),(407,121)]:strok(d,[(x,y),(x-3,y+23)],TIN[3],3)
    return im
def afternoon_hardware(d):
    cx,cy=271,102
    buff=[c(*q) for q in [(.411,.033,342),(.513,.033,348),(.602,.039,10),(.679,.045,35),(.745,.048,50),(.823,.044,59)]]
    # Worn half-round gunmetal bezel and half-enamelled face: tonal strips follow the cast convexity.
    O(d,(238,69,304,135),TIN[1]);O(d,(240,71,302,133),TIN[5]);O(d,(243,74,299,130),TIN[2])
    O(d,(245,76,297,128),buff[2])
    pg(d,cp((247,97),((249,81),(263,76),(273,77)),((286,77),(294,86),(296,97)),((285,100),(272,100),(257,112)),((251,111),(248,107),(247,97))),buff[3])
    pg(d,cp((248,98),((249,85),(259,80),(270,79)),((275,79),(279,80),(280,81)),((267,86),(257,99),(252,104)),((250,104),(249,101),(248,98))),buff[4])
    d.arc((238,69,303,134),191,286,fill=TIN[9],width=2);d.arc((243,74,299,131),19,89,fill=RUST[4],width=2)
    d.arc((246,77,296,127),192,307,fill=buff[5],width=1)
    for j in range(13):
        t=math.pi*(1.10+j*.80/12);rr=23;le=2+(j%3==0)*3
        strok(d,[(cx+math.cos(t)*(rr-le),cy+math.sin(t)*(rr-le)),(cx+math.cos(t)*rr,cy+math.sin(t)*rr)],TIN[2])
    pg(d,[(268,104),(270,101),(285,85),(274,103),(272,105)],RUST[2]);O(d,(268,99,274,105),TIN[2]);R(d,(270,100,271,101),TIN[9])
def roomwater(d):
    # Weight-bearing work deck is damp near the window and dry in the lee of the dial.
    for path,side in [(cp((91,184),((112,184),(124,182),(144,183)),((161,182),(176,182),(186,184))),1),(cp((207,185),((229,184),(249,183),(265,184))),1)]:
        pg(d,path+[(q,r+2+side) for q,r in path[::-1]],blend(TIN[7],c(.733,.065,20),.56))
        strok(d,path[5:18],TIN[9])
def roofgrowth(d):
    # One sponge bed following the leaking flange; caps emerge from folds in its body.
    a=cp((337,29),((351,30),(361,32),(371,39)),((373,44),(371,54),(378,60)),((387,66),(391,74),(390,85)))
    strok(d,a,SP.leaf[2],8);strok(d,[(x-2,y) for x,y in a[6:49]],SP.leaf[4],3)
    for x,y,w,orient in [(349,31,11,-1),(358,35,12,1),(373,54,6,1),(383,67,8,-1),(389,78,5,1)]:
        p=cp((x,y),((x+orient*2,y-4),(x+w*orient*.7,y-7),(x+w*orient,y-5)),((x+w*orient*.8,y-2),(x+orient*2,y+1),(x,y)))
        pg(d,p,blend(SP.leaf[6],SP.petals[3],.30));strok(d,p[3:18],blend(SP.leaf[7],SP.petals[5],.30))

def palette_band(a,source,percent):
    """Four steps per local tone envelope keep the reflected light on the underlying material."""
    return blend(tuple(a),tuple(source),round(percent*20)/20)
def formedskin(im):
    # Light follows the wall of the horizontal tank, then fades into old blue-green enamel.
    # The red oxide is exposed where water collects behind curved laps, never as unrelated round patches.
    Y,X=np.mgrid[:H,:W];d=ImageDraw.Draw(im)
    hull_mask=Image.new('L',(W,H));ImageDraw.Draw(hull_mask).polygon(WALL,fill=255)
    arr=np.array(im);eligible=(np.asarray(hull_mask)>0)&(arr[:,:,3]==255)
    cold=np.array([k[:3] for k in TIN]); rust=np.array([k[:3] for k in RUST])
    for i,old in enumerate(rust):
        t=eligible&np.all(arr[:,:,:3]==old,axis=2)
        tone=np.clip((5.1-(X-170)*.006-(Y-96)*.005+.56*np.sin((Y+X*.12)*.040)+.42*np.sin(X*.021)).astype(int),3,7)
        arr[t,:3]=cold[tone[t]]
    # Chipped enamel starts at a seam or a screw, sometimes tears out with the direction of rolling.
    rng=Random(1883)
    for n,(x,y,end,sgn) in enumerate([(72,112,29,1),(120,86,26,-1),(189,42,32,1),(227,35,25,1),(309,54,44,1),(325,113,33,1),(383,90,28,-1),(399,158,34,-1),(299,177,17,1),(87,169,14,1),(363,212,20,1)]):
        v=Y-y;u=(X-x)*sgn
        wav=1.8*np.sin(v*.22+n)+1.2*np.sin(v*.83-n/2)+.66*np.sin(v*2.03)
        # Swollen lip below the screw, narrowing towards a single discoloured trail.
        w=np.maximum(0,(1-np.clip(v/end,0,1))**1.4*(5+(n%3)*2))
        line=u-(.047*v+1.4*np.sin(v*.14+.8*n)); r=(v>=-2)&(v<=end)&(line>-.9+.53*wav)&(line<w+wav)
        area=eligible&r
        val=np.clip(np.floor(2.8+1.05*np.sin(u*.68+v*.085+n)+.53*np.sin(v*.37+n*.8)+.3*np.cos(u*1.7)).astype(int),0,6)
        arr[area,:3]=rust[val[area]]
        l=area&(line<w+.63*wav)&(line>w+wav-1.4)&(v<end*.76);arr[l,:3]=np.array(RUST[5][:3])
        under=eligible&(v>2)&(v<end*.7)&(line>-.6+wav*.48)&(line<.75+wav*.48)
        arr[under,:3]=np.array(TIN[2][:3])
    # Several patches of fine, elongated reflected colour selected by curvature, not global noise.
    for x,y,rx,ry,sign in [(73,145,31,15,1),(223,53,31,13,1),(365,167,15,21,-1),(334,81,13,21,-1),(179,174,30,8,-1)]:
        v=Y-y;u=X-x;shape=(u/rx)**2+(v/ry)**2+.24*np.sin(v*.32-u*.06)+.22*np.cos(u*.23+v*.04)
        for lo,hi in [(1,1.62),(-.05,.37)]:
            zone=(shape>lo)&(shape<hi)&eligible&(np.cos(v*.23+u*.052)>-.3)
            for j in range(2,8):
                t=zone&np.all(arr[:,:,:3]==cold[j],axis=2);arr[t,:3]=blend(TIN[j],TIN[min(max(j+sign,0),11)],.45)[:3]
    im.paste(Image.fromarray(arr));d=ImageDraw.Draw(im)
    # External shell lip is an overlapping series of rolled plates, with protected dark undersides.
    roof=cp((29,106),((41,48),(109,21),(186,13)),((261,5),(331,14),(369,25)),((411,39),(434,65),(440,102)))
    # Fill the light leaks and switch from round edging to a broad steel skin that changes from sheet to sheet.
    band=lambda pts,h:[(x,y) for x,y in pts]+[(x,y+h) for x,y in pts[::-1]]
    pg(d,band(roof,9),TIN[2])
    for j,(a,b,t,throat) in enumerate([(0,12,4,8),(11,24,5,6),(23,39,5,7),(38,52,3,9),(51,len(roof)-1,3,10)]):
        seg=roof[a:b+1]
        if len(seg)<2:continue
        lower=[(xx+(q/len(seg))*.4,yy+throat+2*math.sin(q*.27+j)) for q,(xx,yy) in enumerate(seg)]
        pg(d,seg+lower[::-1],TIN[t])
        strok(d,lower,TIN[max(1,t-2)],2)
        if j not in (3,4):strok(d,[(xx,yy+.5)for xx,yy in seg[1:]],blend(TIN[7],RUST[5],.25),2)
        i=seg[-2];xx,yy=i;strok(d,[(xx-2,yy+1),(xx-1,yy+4),(xx+1,yy+throat)],TIN[2],2)
        if j%2==0:strok(d,[(xx-3,yy+1),(xx-2,yy+3)],TIN[8])
    # The two rolled ends mate with the side walls. There is no bracket or free-standing tie on the shoulder.
    for outer,under in [
         (cp((27,115),((27,101),(32,88),(39,78)),((45,69),(54,61),(64,54))),
          cp((64,54),((46,74),(36,96),(31,111)),((30,115),(29,117),(27,115)))),
         (cp((405,45),((428,60),(441,81),(443,109))),
          cp((443,109),((440,116),(438,98),(434,93)),((429,75),(420,58),(405,45))))]:
        pg(d,outer+under,TIN[3]);strok(d,outer,TIN[5],2);strok(d,under,TIN[2],2)
        strok(d,outer[4:14],TIN[7])
    # Open an entire bay to the reed bed; both edges roll over the tank thickness. One louvre blade only.
    big=cp((365,129),((369,115),(379,104),(395,101)),((409,99),(422,103),(428,111)),((432,122),(432,145),(428,159)),((415,162),(390,159),(367,152)),((364,147),(364,136),(365,129)))
    pg(d,big,TIN[1]);strok(d,big[2:37],TIN[6],3)
    key=cp((370,130),((378,112),(390,106),(402,106)),((414,104),(424,109),(425,114)),((428,122),(428,139),(425,146)),((424,151),(421,153),(414,153)),((401,153),(386,152),(375,149)),((368,147),(367,142),(370,130)))
    pg(d,key,(0,0,0,0));strok(d,[(x,y+3)for x,y in key[61:96]],TIN[6],2)
    vane=cp((389,108),((385,122),(385,138),(384,154)));strok(d,vane,TIN[3],3);strok(d,[(x-1,y)for x,y in vane[2:13]],TIN[7])
    # At the edge of the glazing the hanging lip actually turns back into the wall.
    lip=cp((365,149),((375,156),(397,158),(411,158)),((421,158),(426,155),(429,147)))
    strok(d,lip,TIN[4],3);strok(d,lip[2:15],TIN[8])
    # Reflected skylight on a bowed wall. Actual wood shelf and two steel mullions cast slender soft-edged shadows.
    arr=np.array(im);m=(arr[:,:,3]==255)&(np.asarray(hull_mask)>0);rho=X-(Y-77)*.90
    gate=m&(Y>81)&(Y<184)&(X<299)&(X>77)
    env=np.clip((Y-81)/24,0,1)*np.clip((188-Y)/35,0,1)
    stripes=((rho>85)&(rho<121))|((rho>129)&(rho<164))|((rho>175)&(rho<196))
    lit=gate&stripes
    sourcecols=np.unique(arr[lit,:3],axis=0)
    for v in sourcecols:
        v=tuple(int(t) for t in v);inside=lit&np.all(arr[:,:,:3]==v,axis=2);amount=np.clip(np.rint(env*3-.2),0,3)
        for z in (1,2,3):
            t=inside&(amount==z)
            arr[t,:3]=blend(v,TIN[10],z*.068)[:3]
    im.paste(Image.fromarray(arr));d=ImageDraw.Draw(im)
    # Coherent cast shadows from the loft ledger and pedestal; both fall down and to the right.
    pg(d,[(111,116),(151,115),(170,131),(168,135),(132,129)],blend(TIN[4],TIN[5],.48))
    # A true shadow of the fixed case lies behind the upright, cast away from the skylight.
    pg(d,cp((269,128),((279,129),(297,148),(309,170)),((311,175),(306,179),(302,176)),((290,165),(276,148),(269,128))),TIN[3])
    return im
def last_light(im):
    # Pink subsurface light from the far canopy actually bounces onto the damp wall; the saddle at right stays green.
    rr=c(.723,.066,22);Y,X=np.mgrid[:H,:W];a=np.array(im)
    ma=Image.new('L',(W,H));ImageDraw.Draw(ma).polygon(WALL,fill=255);geo=np.asarray(ma)>0
    v=X-.76*(Y-78);gain=np.clip(1-abs(v-155)/95,0,1)*np.clip((Y-72)/22,0,1)*np.clip((191-Y)/34,0,1)
    lanes=(gain*6).astype(int);cm=geo&(a[:,:,3]>0)&(X<300)&(Y>=76)&(Y<187)
    for rgb in np.unique(a[cm,:3],axis=0):
        rgb=tuple(map(int,rgb));m=cm&np.all(a[:,:,:3]==rgb,axis=2)
        for j in (1,2,3,4,5,6):a[m&(lanes==j),:3]=blend(rgb,rr,j*.045)[:3]
    im.paste(Image.fromarray(a));d=ImageDraw.Draw(im)
    # A slightly flared, folded replacement plate bridges the lit shoulder, breaking the unvarying hood.
    upper=cp((112,28),((144,17),(173,14),(197,13)),((213,12),(229,10),(238,11)))
    lower=cp((238,11),((236,14),(229,17),(217,18)),((205,20),(183,21),(168,23)),((151,24),(133,27),(112,31)))
    # Continue the inner return across the cylindrical ceiling. Its long seam tucks into the right rib.
    hull=cp((94,43),((144,24),(193,21),(238,18)),((280,17),(303,21),(332,30)),((342,34),(348,37),(355,43)))
    edge=cp((355,43),((316,28),(287,25),(247,25)),((187,25),(144,30),(94,43)))
    pg(d,hull+edge,TIN[3]);strok(d,edge[17:36],blend(TIN[4],RUST[2],.27),2)
    pg(d,upper+lower,TIN[5]);strok(d,upper[:34],blend(TIN[8],RUST[6],.45),2);strok(d,lower[22:45],TIN[3],2)
    lip=cp((162,17),((166,18),(169,19),(168,23)));strok(d,lip,TIN[3],2);strok(d,lip[3:12],RUST[5])
    for x,y in ((134,24),(171,20),(219,15)):
        O(d,(x-2,y-1,x+2,y+2),TIN[4]);R(d,(x-1,y-1,x,y),TIN[8])
    # Growth starts at the open wet seam. Three leather-like leaves lie ALONG the steel; their tips turn into the sky.
    for x,y,dx,dy,w in [(331,19,16,-6,3),(336,21,21,-9,4),(342,22,25,-1,3),(348,25,9,-12,3),(321,18,-19,-4,3),(352,27,15,-4,4)]:
        path=blade(d,(x,y),(x+dx,y+dy),dx*.4,w,(SP.leaf[4],blend(SP.leaf[6],TIN[8],.35)))
    return im
def joining_details(d):
    # Rivet pairs clamp the end rather than being repeated decoratively across the entire skin.
    for x,y in [(308,48),(314,66),(66,109),(320,105),(387,89),(391,96),(404,163),(91,168),(138,118)]:
        O(d,(x-2,y-1,x+2,y+3),TIN[2]);strok(d,[(x-1,y-1),(x+1,y-1)],TIN[7]);strok(d,[(x,y+1),(x+1,y+1)],RUST[4])
    # Wet solder is silver only along the edge facing the window.
    for cv,base,glint in [(cp((199,36),((211,36),(219,38),(231,39))),TIN[4],TIN[8]),(cp((325,104),((325,114),(324,120),(328,129))),TIN[3],TIN[6]),(cp((425,165),((424,178),(425,186),(423,193))),TIN[3],TIN[5])]:
        strok(d,cv,base,2);strok(d,cv[4:9],glint);strok(d,cv[11:17],TIN[5])
def intimate(d):
    # The street door has a gasket in shadow, green damp bottom, a pushed brass lever and a peeled kick plate.
    p=cp((40,181),((38,168),(39,149),(42,140)),((45,130),(55,128),(64,129)),((72,129),(78,130),(79,136)))
    strok(d,p,TIN[4],3);strok(d,p[14:37],TIN[7],1)
    pg(d,cp((49,172),((52,169),(65,166),(69,167)),((71,169),(71,175),(67,178)),((64,181),(54,182),(51,179)),((49,177),(49,174),(49,172))),TIN[4])
    t=cp((38,184),((45,181),(52,182),(57,182)),((70,181),(77,182),(82,184)))
    pg(d,t+[(79,186),(50,185),(42,185)],TIN[4]);strok(d,t[8:31],blend(TIN[7],RUST[6],.37),2)
    strok(d,[(49,173),(53,172),(65,169),(70,169)],blend(TIN[7],RUST[5],.44))
    for x,y in [(52,174),(68,170)]:R(d,(x,y,x+1,y+1),RUST[5])
    pg(d,[(64,157),(69,157),(71,160),(67,163),(63,163)],TIN[3]);strok(d,[(66,159),(64,161),(59,162)],TIN[8],2)
    # Box exposes end grain and a bent repair clamp only on the lit top and hinge side.
    pg(d,[(117,93),(123,89),(135,90),(142,92),(136,94),(124,94)],RUST[5])
    strok(d,[(142,93),(149,90),(151,92)],TIN[8],2);strok(d,[(143,101),(148,99),(150,100)],RUST[3])
    pg(d,[(119,105),(125,104),(129,105),(134,104),(138,106),(137,108),(121,109)],RUST[2])
    # Gashed, riveted lower web & two plates which turn under the street-side sill.
    pg(d,[(14,188),(71,187),(87,188),(126,189),(122,194),(101,194),(89,196),(40,196),(27,199),(18,197)],TIN[3])
    strok(d,[(18,188),(65,188),(80,189)],TIN[6]);strok(d,[(16,197),(25,198),(40,195),(55,195)],RUST[4],2)
    for x in (40,91,182,275):
        y=193;O(d,(x-2,y-2,x+3,y+2),TIN[2]);strok(d,[(x-1,y-1),(x+2,y-1)],TIN[6])
    cv=cp((308,194),((328,204),(354,232),(389,249)))
    strok(d,cv,TIN[2],7);strok(d,[(x,y-2) for x,y in cv],TIN[5],2)
    cv2=cp((328,203),((345,211),(347,220),(356,224)));strok(d,cv2,RUST[3],3);strok(d,cv2[:9],RUST[5])
    for x,y in [(320,198),(353,222),(378,240)]:
        O(d,(x-2,y-2,x+2,y+2),TIN[2]);R(d,(x-1,y-2,x+1,y-1),TIN[6])
def splitgills(d):
    # New oyster brackets have flesh below the arched cap. Highlights stop on the sunward shoulder.
    for x,y,w,h,sgn,t in [(361,41,18,11,-1,0),(371,50,26,13,1,1),(373,56,16,7,-1,2),(381,67,13,7,1,3),(387,78,7,6,-1,4)]:
        def B(u,v):return(x+sgn*u,y+v)
        top=cp(B(0,1),(B(w*.13,-h*.58),B(w*.43,-h*1.39),B(w*.69,-h*1.28)),(B(w*.91,-h*1.21),B(w*.94,-h*.83),B(w*1.13,-h*.72)))
        bottom=cp(top[-1],(B(w*.83,-h*.33),B(w*.61,h*.03),B(w*.38,h*.02)),(B(w*.18,h*.21),B(w*.05,h*.14),B(0,1)))
        pg(d,top+bottom,SP.petals[3]);lip=cp(B(0,0),(B(w*.23,-h*.45),B(w*.47,-h*.61),B(w*.69,-h*.71)),(B(w*.87,-h*.78),B(w*.95,-h*.62),top[-1]))
        pg(d,top+lip[::-1],SP.petals[5]);strok(d,top[6:24],SP.petals[7],2);strok(d,top[11:20],SP.petals[8],1)
        for i in (8,13,22,28):
            xx,yy=bottom[i];strok(d,cp(B(1,0),((x+(xx-x)*.2,y+1),(x+(xx-x)*.63,y-1),(xx,yy))),SP.petals[4])
        strok(d,lip[3:23],SP.petals[6]);strok(d,bottom[9:17],SP.petals[5])
        strok(d,[B(-2,1),B(1,2),B(w*.3,0)],blend(SP.leaf[5],SP.petals[4],.4),2)
def water_contact(bg,im):
    Y,X=np.mgrid[:H,:W];a=np.array(bg);hull=np.array(im);lake=203+1.9*np.sin(X*.026);v=Y-lake
    for y in range(202,H):
        ix=np.arange(W);sx=np.clip(np.rint(ix+1.05*np.sin(.34*y+ix*.031)+.29*np.sin(.71*y)).astype(int),0,W-1)
        sy=np.clip(np.rint(lake[y]-.71*v[y]).astype(int),0,H-1)
        shadow=hull[sy,sx]
        t=(shadow[:,3]>0)&(v[y]>0)
        if t.any():
            pale=srgb_to_oklab(a[y,t,:3]);dark=srgb_to_oklab(shadow[t,:3]);q=np.clip(.36-.004*v[y,t],.12,.36)
            a[y,t,:3]=oklab_to_srgb(pale*(1-q[:,None])+dark*q[:,None])
    bg.paste(Image.fromarray(a));d=ImageDraw.Draw(bg)
    for x,y,w,frac in [(37,220,21,.31),(30,231,13,.59),(57,238,19,.36),(175,217,35,.27),(445,238,11,.46)]:
        cv=cp((x-w,y),((x-w*.4,y-3),(x+w*.2,y+2),(x+w,y-1)))
        strok(d,cv,blend(TIN[6],RUST[5],frac))
        strok(d,cv[4:13],blend(TIN[8],RUST[6],frac))

def quiet_sump(bg):
    # Wet iron reflection in the lee of the curved tank. Preserve the direction of the bank;
    # group low-contrast underfloor colours in long, uneven sheets instead of breaking every ripple.
    a=np.array(bg);Y,X=np.mgrid[:H,:W];source=a[:,:,:3].copy();flat=source.astype(float)
    for t in (-5,-3,-1,1,3,5):flat+=np.roll(source,t,axis=1).astype(float)
    flat/=7
    # The local luminance window is less than 0.22 wide; eight steps make broad coherent planes.
    u=np.clip((flat[:,:,0]*.23+flat[:,:,1]*.64+flat[:,:,2]*.13-63)/81,0,1)
    ca=np.array([blend(TIN[3],c(.617,.025,104),i/8)[:3] for i in range(9)])
    # Across the curved cast shadow the water returns to open sky. No square mask boundaries.
    rise=np.clip((Y-199-2*np.sin(X*.025))/11,0,1)
    east=np.clip((370+7*np.cos(Y*.12)-X)/87,0,1)
    west=np.clip((X-3+3*np.sin(Y*.17))/34,0,1)
    damp=(np.rint(6*rise*east*west)/6)[...,None]
    level=np.clip(np.rint(8*u+.32*np.sin(X*.038+Y*.028)+.17*np.sin(Y*.61)),0,8).astype(int)
    a[:,:,:3]=np.rint(source*(1-damp)+ca[level]*damp).astype(np.uint8)
    bg.paste(Image.fromarray(a));d=ImageDraw.Draw(bg)
    for xa,xb,y,h,t in [(28,77,237,2,5),(104,167,222,2,6),(153,214,239,2,6),(187,246,245,1,5),(63,103,254,1,5)]:
        length=xb-xa
        upper=cp((xa,y),((xa+length*.23,y-1),(xa+length*.52,y-h),(xb,y-1)))
        lower=cp((xb,y-1),((xa+length*.74,y+1),(xa+length*.30,y),(xa,y)))
        pg(d,upper+lower,tuple(map(int,ca[t])));strok(d,upper[4:13],blend(TIN[6],RUST[6],.38))
    return bg
def fen_palette(bg,main,front):
    # The still water inherits thousands of numerical blends; keep only the dusk colours that actually show
    # through the window, the banks and the sump. No ordered or error-diffusion dithering.
    a=np.asarray(bg);visible=(np.asarray(main)[:,:,3]==0)&(np.asarray(front)[:,:,3]==0)
    sample=np.concatenate([a[visible,:3]]*3+[a[::3,::3,:3].reshape(-1,3)])
    src=Image.fromarray(sample[:len(sample)//3*3].reshape(-1,3,3).astype('uint8'))
    pal=src.quantize(70,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    return bg.convert('RGB').quantize(palette=pal,dither=Image.Dither.NONE).convert('RGBA')
def seating_edges(im):
    # Old plates and wall now have a common silhouette, defined once for each scan line.
    a=np.array(im);ys=np.arange(45,133)
    for side,pairs in [
        (1,[(45,69),(48,65),(56,55),(64,47),(72,41),(80,35),(88,31),(95,28),(104,26),(112,26),(117,25),(124,24),(132,23)]),
        (-1,[(45,413),(48,416),(56,423),(64,430),(72,434),(80,438),(88,441),(98,443),(113,444),(124,444),(132,445)])]:
        xx=np.rint(np.interp(ys,*zip(*pairs))).astype(int)
        for y,x in zip(ys,xx):
            if side>0:a[y,:x]=0
            else:a[y,x+1:]=0
            if y<57:continue
            w=round(np.interp(y,[57,67,93,103,117,132],[1,3,4,3,1,0]))
            for j in range(w+1):
                col=1 if j==0 else 5 if j<=1 and y<94 else 4 if j<=2 and y<104 else 2
                if side<0 and col>2:col-=1
                if 66<y<77 and side>0 and j==1:col=7
                a[y,x+side*j]=TIN[col]
    im.paste(Image.fromarray(a))
def polished_dial(d):
    afternoon_hardware(d)
    # Dial's ring is thick opposite the light, thin on the lit side. The wrist of a needle is screwed to the boss.
    # Re-turned spun bezel uses one radius; grooves rotate into shadow continuously at the bottom.
    for yy in range(68,137):
        for xx in range(237,306):
            x0=xx-271;y0=yy-102;r0=math.hypot(x0,y0)
            if not (26.06<r0<=33.55):continue
            light=-(x0*.6+y0*.8)/max(1,r0)
            edge=33.25+.27*light-r0
            lv=2.25+1.30*light+(2.2 if .85<edge<2.8 else .4 if edge<4 else .0)+(1.6 if 5.4<edge<6.6 else .0)
            if 1.1<=edge<2.2 and light>.71:lv+=2
            co=TIN[min(9,max(1,round(lv)))]
            if 4.10<edge<5.5 and light>.03:co=blend(co,RUST[5],.4)
            d.point((xx,yy),fill=co)
    d.arc((246,77,297,127),209,253,fill=TIN[10],width=2)
    for x,y,wx,wy in [(250,91,13,-10),(247,97,6,-7)]:
        path=cp((x,y),((x+2,y+1),(x+wx*.55,y+wy*.75),(x+wx,y+wy)))
        strok(d,path,blend(TIN[11],RUST[6],.15),1)
    pg(d,[(283,83),(285,82),(283,87),(280,90)],RUST[3])
    pg(d,[(269,102),(271,100),(274,101),(272,103),(271,104)],TIN[3]);R(d,(270,100,271,100),TIN[10])
def platform_scale(d):
    # Side cutaway, boots on y=184. Fixed parts are cold iron, moving links pick up the reflected red of the packet.
    # Fixed column stands on the right of the floating platen.
    iron=TIN; clay=RUST
    post=cp((253,184),((254,177),(263,177),(266,169)),((269,159),(267,143),(259,129)),
            ((266,125),(278,124),(284,128)),((280,144),(279,158),(283,168)),
            ((286,174),(294,177),(295,184)))
    pg(d,post,iron[2]);strok(d,post[9:31],iron[5],3)
    pg(d,cp((270,132),((277,129),(278,134),(277,140)),((275,153),(278,168),(282,176)),
               ((273,176),(269,166),(270,164)),((272,153),(269,140),(270,132))),iron[4])
    strok(d,cp((272,133),((273,144),(270,164),(276,171))),iron[6],2)
    pg(d,[(270,182),(272,177),(285,176),(292,179),(294,184)],iron[3])
    strok(d,[(272,178),(282,177),(288,178)],iron[6])
    for x in (274,288):pin(d,x,181,4)
    # Mortise in the front girder, sized precisely to the moving beam. Two rounded ends leave the shell continuous.
    pocket=cp((205,189),((205,185),(210,184),(219,184)),((234,183),(254,183),(267,184)),
              ((273,185),(273,195),(267,198)),((252,201),(218,200),(208,197)),((205,196),(204,192),(205,189)))
    pg(d,pocket,iron[0]);strok(d,pocket[43:80],iron[5],2)
    # Both shoes stand clear of the tray. Lift is visible either side of the central knife edge.
    for x in (216,246):
        pg(d,[(x-3,185),(x+3,185),(x+2,190),(x,192),(x-2,190)],iron[4])
        strok(d,[(x-2,186),(x-2,189),(x,190)],iron[8])
    pg(d,[(213,190),(220,190),(229,191),(242,190),(249,190),(248,192),(232,194),(226,193),(214,192)],iron[4])
    strok(d,[(214,190),(222,190),(229,191),(242,190),(248,190)],iron[7])
    pg(d,[(246,200),(253,191),(256,191),(260,200)],iron[5])
    strok(d,[(248,199),(252,193),(255,192)],iron[7])
    strok(d,[(230,194),(254,193),(265,190)],clay[2],4)
    strok(d,[(229,193),(252,192),(265,189)],clay[6],2)
    # This vertically guided rod slides up as the long end of the lever drops. The spring resists the crosshead.
    strok(d,[(265,190),(265,106)],iron[1],5);strok(d,[(264,190),(264,106)],clay[5],3)
    strok(d,[(263,175),(263,157)],iron[9])
    # First the receding half of each turn, then the guide rod, then the near side of each turn.
    for j in range(4):
        yy=141+j*4
        strok(d,[(259,yy),(262,yy-1),(269,yy-1)],iron[2],3)
        strok(d,[(260,yy),(265,yy-1),(269,yy-1)],iron[4])
    strok(d,[(265,136),(265,160)],iron[2],4);strok(d,[(264,136),(264,161)],clay[5],2)
    for j in range(4):
        yy=141+j*4
        q=cp((259,yy),((259,yy+2),(268,yy+2),(269,yy+3)))
        strok(d,q,iron[2],3);strok(d,q,iron[6],2);strok(d,q[1:9],iron[9])
    for yy in (137,156):
        pg(d,[(258,yy+1),(260,yy),(271,yy),(272,yy+2),(269,yy+4),(260,yy+4),(258,yy+3)],iron[3])
        strok(d,[(259,yy+1),(263,yy),(269,yy)],iron[7])
    # Bezel in front of the post, glass in front of the lower tooth window.
    polished_dial(d)
    for x,y in [(230,194),(254,193),(265,190)]:
        O(d,(x-2,y-2,x+2,y+2),iron[2]);R(d,(x-1,y-1,x+1,y),iron[7])
    # The rack behind the glass becomes visible through an inspection slot. The lower rim is left whole.
    cover=cp((260,115),((258,111),(260,102),(265,100)),((269,98),(275,98),(276,101)),
             ((278,105),(272,107),(269,109)),((268,114),(265,117),(260,115)))
    pg(d,cover,blend(iron[1],clay[4],.36));strok(d,cover[4:18],clay[4])
    strok(d,[(262,114),(262,102)],clay[5],3);strok(d,[(261,113),(261,104)],iron[9])
    for y in (102,105,108,111,114):L(d,[(263,y),(266,y)],iron[7])
    strok(d,[(261,116),(264,117),(267,115)],iron[9])
    for j in range(10):
        t=math.tau*j/10
        strok(d,[(271+4*math.cos(t),102+4*math.sin(t)),(271+5.5*math.cos(t),102+5.5*math.sin(t))],iron[6],2)
    O(d,(267,98,275,106),iron[5]);d.arc((267,98,275,106),152,267,fill=iron[8],width=1)
    pg(d,[(270,102),(272,99),(285,84),(274,102),(272,104)],clay[2])
    O(d,(269,100,273,104),iron[1]);R(d,(270,100,271,101),iron[10])
    # The platform is a thick shoe with two free side clearances. The goods never hang from the dial.
    deck=cp((205,184),((205,182),(209,181),(213,181)),((226,181),(242,181),(249,181)),
            ((253,181),(255,184),(252,185)),((245,186),(212,186),(207,185)),((206,185),(205,185),(205,184)))
    pg(d,deck,iron[4]);strok(d,deck[:46],iron[7],2);strok(d,deck[6:26],iron[9]);strok(d,deck[60:81],iron[2])
    # The loaded sack has a settled belly and a folded mouth tied with the same worn braid.
    shadow=cp((216,181),((224,179),(243,179),(249,181)),((242,183),(224,183),(216,181)))
    pg(d,shadow,iron[2])
    sack=cp((219,180),((216,179),(216,174),(218,170)),((220,165),(225,164),(226,158)),
            ((227,157),(234,156),(236,158)),((240,163),(246,166),(247,173)),
            ((249,179),(244,181),(240,181)),((234,181),(225,181),(219,180)))
    pg(d,sack,clay[2]);strok(d,sack[7:35],clay[6],2)
    pg(d,cp((219,175),((218,168),(227,165),(228,158)),((229,160),(235,161),(234,165)),
               ((235,169),(242,170),(237,175)),((230,179),(222,178),(219,175))),clay[4])
    pg(d,cp((220,173),((219,169),(227,164),(228,159)),((231,160),(226,167),(225,170)),((222,171),(222,174),(220,173))),clay[5])
    pg(d,[(233,158),(238,160),(244,169),(246,176),(241,172),(239,167)],clay[3])
    strok(d,cp((223,178),((230,180),(239,177),(244,176))),clay[3],2)
    pg(d,[(226,157),(223,152),(225,149),(229,151),(233,147),(238,149),(237,152),(234,157)],clay[4])
    pg(d,[(225,151),(230,154),(233,150),(237,149),(235,154),(230,156)],clay[3])
    strok(d,[(224,150),(228,151),(230,153)],clay[6]);strok(d,[(230,151),(233,148),(236,149)],clay[6])
    strok(d,[(225,157),(230,156),(235,155)],iron[2],2);strok(d,[(226,156),(233,155)],iron[8])
    strok(d,[(234,156),(236,159),(238,163)],iron[6])
def layers():
    im=last_light(formedskin(bulged_shell()));seating_edges(im);d=ImageDraw.Draw(im);joining_details(d);roofgrowth(d);hardware(d);details(d);first_repairs(d);floor(d);second_repairs(d);roomwater(d);intimate(d);splitgills(d);enamel_pan(d,411,187);platform_scale(d)
    # Reeds physically touch the old tank pilings; both edges remain below or outside the live doors.
    fen_reeds(d,25,208,.82,-1);fen_reeds(d,5,203,.7,1);fen_reeds(d,446,246,.68,1)
    bg=exterior_dusk();water_contact(bg,im);quiet_sump(bg);front=foreground()
    return {'back':fen_palette(bg,im,front),'main':im,'front':front}
def frames(layers,where=(200,184)):
    im=layers['back'].copy();im.alpha_composite(layers['main'])
    x,y=where; d=ImageDraw.Draw(im);O(d,(x-12,y-1,x+12,y+2),metal(4))
    im.alpha_composite(F.chen_idle(),(x-28,y-56));im.alpha_composite(layers['front']);return im
def save4(im,path):
    im.resize((1920,1080),Image.Resampling.NEAREST).save(path)
def build_outputs(argv):
    if not ('--assay' in argv or '--finish' in argv or '--preview' in argv or '--review' in argv or '--check' in argv): return
    ll=layers();im=frames(ll)
    if '--assay' in argv:
        key=argv[argv.index('--assay')+1];q=P/'花潮返修'
        save4(im,q/f'{key}.png');im.save(q/f'{key}_原生.png')
        q1=q/'分层';q1.mkdir(parents=True,exist_ok=True)
        for name,layer in ll.items():layer.save(q1/f'{key}_{name}.png')
    if '--finish' in argv:
        key=argv[argv.index('--finish')+1];q=P/'质感精修';frames4=q/'分层复核';frames4.mkdir(parents=True,exist_ok=True)
        save4(im,q/f'{key}.png');im.save(q/f'{key}_原生.png')
        for k,v in ll.items():
            f=Image.new('RGBA',v.size,(135,122,145,255));f.alpha_composite(v);f.save(frames4/f'{key}_{k}.png')
            for topic,box in [('上窗',(57,22,253,111)),('右窗',(353,88,448,166)),('表柜',(103,58,321,177)),('水面',(19,175,325,269))]:
                z=v.crop(box);z.resize((z.width*4,z.height*4),Image.Resampling.NEAREST).save(frames4/f'{key}_{topic}_{k}.png')
    if '--review' in argv:
        key=argv[argv.index('--review')+1];save4(im,P/'selfcheck'/f'{key}_room.png')
    if '--preview' in argv:
        for k,v in ll.items():v.save(OUT/(k+'.png'))
        im.save(P/'final.png');save4(im,P/'final_1920.png')
    if '--route-preview' in argv:
        route=ll['main'].copy();route.alpha_composite(Image.new('RGBA',route.size,(30,38,54,80)));d=ImageDraw.Draw(route)
        for e in ROUTE['paths']:L(d,[tuple(a) for a in e['points']],(255,218,146,255),2)
        for x,y in N.values():O(d,(x-3,y-3,x+3,y+3),(247,169,129,255))
        route.save(P/'路线.png')
    if '--check' in argv:checks(ll,im)
def checks(ll,im):
    from collections import deque
    amounts={}
    for k,v in ll.items():
        a=np.array(v)[...,3];assert set(np.unique(a))<={0,255} and v.size==(480,270)
        if k=='back':assert a.min()==255;continue
        # Structural components must touch side/floor; roots and shell are independent planes.
        m=a>0;seen=np.zeros_like(m);q=deque();hh,ww=m.shape
        for y,x in zip(*np.nonzero(m)):
            if x in (0,ww-1) or y in (0,hh-1):q.append((y,x));seen[y,x]=True
        while q:
            y,x=q.popleft()
            for yy in range(max(0,y-1),min(hh,y+2)):
                for xx in range(max(0,x-1),min(ww,x+2)):
                    if m[yy,xx] and not seen[yy,xx]:seen[yy,xx]=True;q.append((yy,xx))
        amounts[k]=np.count_nonzero(m&~seen).item()
    print('FLOAT',amounts);assert sum(amounts.values())==0,amounts
    print(report(check_image(np.asarray(im),'block_room')))
if __name__=='__main__':build_outputs(sys.argv)
