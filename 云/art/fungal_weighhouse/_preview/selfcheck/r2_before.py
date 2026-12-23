"""票秤镇 · 翻斗磅房。单屏正侧面剖面，远处花潮 → 罐壳磅房与计量机构 → 近处根叶。
老称重盘、咬合的秤臂、夹在玻璃与冲压板之间的品红色耳菌，墨绿氧化的铁皮。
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
    # loft floor, brackets and drawer bank; tickets held on wire and manual punch.
    R(d,(65,110,156,117),metal(3));R(d,(67,111,151,113),metal(9))
    for x in [67,142]:Pgon(d,[(x,116),(x+10,116),(x,127)],metal(4));pin(d,x+1,120)
    R(d,(117,93,149,109),metal(4));R(d,(119,95,147,104),metal(5))
    for xx,n in [(121,4),(130,3),(139,2)]:R(d,(xx,97,xx+5,101),oxide(8));R(d,(xx+1,98,xx+3,99),metal(5))
    Pgon(d,[(122,92),(131,90),(139,91),(143,93),(130,93)],oxide(9))
    for xx in (103,113): R(d,(xx,109,xx+2,183),metal(3));L(d,[(xx,112),(xx,176)],metal(7))
    for j in range(9):y=113+j*8;R(d,(104,y,114,y+2),metal(5));R(d,(105,y,111,y),metal(9))
    # Weigh beam and heavy pedestal. Upper left is the lit cheek on every casting.
    Pgon(d,[(228,181),(236,173),(246,171),(249,132),(257,117),(276,121),(286,168),(294,174),(304,178),(304,184),(229,184)],metal(3))
    Pgon(d,[(240,174),(250,166),(252,133),(258,121),(263,121),(263,157),(256,172)],metal(6))
    Pgon(d,[(268,135),(274,132),(282,167),(279,171),(270,160)],metal(4));L(d,[(232,179),(240,175),(254,174)],metal(8),2)
    for x,y in [(249,177),(286,178)]:pin(d,x,y,5)
    Pgon(d,[(195,154),(255,143),(285,133),(307,133),(311,137),(281,140),(255,150),(197,158)],metal(4))
    L(d,[(196,153),(254,142),(282,134),(308,133)],metal(8),2)
    L(d,[(210,152),(203,165),(196,152)],metal(4),2)
    for xx in (197,211):L(d,[(xx,153),(xx,167)],metal(8))
    Pgon(d,[(173,167),(223,166),(221,170),(212,173),(187,173),(177,170)],metal(3))
    L(d,[(174,167),(191,166),(218,166)],metal(9),2)
    # Dial on a buff-coloured ceramic insert with a tangential scale and needle. No typeface.
    cx,cy=271,102
    for rad,t in [(33,3),(31,7),(29,4),(27,9)]:O(d,(cx-rad,cy-rad,cx+rad,cy+rad),metal(t))
    Pgon(d,[(249,108),(256,116),(275,122),(288,116),(292,111),(287,121),(280,125),(269,128),(257,123)],metal(8))
    for j in range(13):
        a=math.pi*(1.15+j*.70/12);rr=24;le=3 if j%3 else 5
        L(d,[(round(cx+math.cos(a)*(rr-le)),round(cy+math.sin(a)*(rr-le))),(round(cx+math.cos(a)*rr),round(cy+math.sin(a)*rr))],metal(4))
    Pgon(d,[(cx-3,cy+3),(cx+2,cy),(cx+15,cy-15),(cx+4,cy+3)],oxide(4));O(d,(cx-3,cy-3,cx+3,cy+3),metal(3));R(d,(cx-1,cy-1,cx,cy),metal(10))
    # tally wheel and unpaid ticket spool
    O(d,(299,127,321,149),metal(3));O(d,(302,130,318,146),metal(8));O(d,(307,134,314,141),metal(5))
    Pgon(d,[(317,136),(321,137),(320,151),(324,156),(321,160),(316,158),(318,154)],oxide(10))
    L(d,[(318,144),(320,145)],oxide(5))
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
    # The tray is an inset section, not a floating disk on the bridge.
    Pgon(d,[(159,184),(225,184),(222,190),(165,190)],metal(4));L(d,[(159,184),(221,184)],metal(9),2)
    for x in (22,81,136,231,306):
        R(d,(x,190,x+6,195),metal(4));pin(d,x+3,193,4)
    L(d,[(314,194),(379,245),(396,249)],metal(5),2)
    # feet and roots tie the actual shell into bog mud beneath the cut floor.
    Pgon(d,[(32,197),(54,197),(47,217),(42,231),(35,247),(29,249),(32,230)],metal(4))
    Pgon(d,[(348,245),(370,248),(372,269),(349,269)],metal(3))
    L(d,[(37,202),(35,226),(32,241)],metal(6),2)
def details(d):
    # Drying clothes and thick glove liners on a curved wire.
    pts=curve((158,59),((189,73),(216,72),(237,65)))
    L(d,pts,metal(4));pin(d,158,59);pin(d,237,65)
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
    # dead recorder, company enamel plate, small repair lamp under service stairs.
    R(d,(335,93,365,113),metal(4));R(d,(337,95,363,110),metal(7))
    stamp(d,350,103);L(d,[(340,94),(352,94),(357,95)],metal(10));pin(d,363,112,5)
    L(d,[(346,116),(348,134),(356,145),(356,163),(367,173)],metal(4),2)
    R(d,(365,172,371,179),metal(3));O(d,(365,175,370,181),c(.69,.07,79));R(d,(365,181,369,182),metal(3))
    # A fold of wet fungus follows the upper-right lap joint.
    root=curve((350,29),((362,33),(370,37),(369,48)),((369,61),(382,62),(385,77)),((389,90),(381,94),(388,106)))
    L(d,root,SP.leaf[2],5);L(d,[(x-1,y) for x,y in root[:46]],SP.leaf[5],2)
    for x,y,r,h,k,phase in [] if True else [(367,43,14,9,-1,1.2),(371,50,14,10,1,2.1),(375,58,10,6,-1,.3),(379,61,9,7,1,1.1),(385,75,5,4,1,2.1),(350,30,8,4,-1,1.4)]:
        fung(d,x,y,r,h,k,phase)
    for x,y,r,h,k,phase in [(85,82,6,4,-1,.3),(89,81,4,3,1,.5),(303,179,7,4,1,1.2)]:
        fung(d,x,y,r,h,k,phase)
def foreground():
    im=blank();d=ImageDraw.Draw(im);r=Random(635)
    ridge=[(x,round(252+9*math.sin(x*.013)+3*math.sin(x*.07)+1.5*math.cos(x*.42))) for x in range(W)]
    Pgon(d,ridge+[(479,269),(0,269)],SP.leaf[1])
    for x,reach,h in [(1,37,57),(13,38,36),(115,27,14),(142,19,10),(462,29,28),(478,31,50)]:
        y=ridge[x][1]+4;F.thicket(im,SP,x,y,reach,h,x+999,front=True)
    # Two lateral pilings and their wet mineral feet frame the entrance without covering Chen.
    Pgon(d,[(0,194),(3,194),(8,212),(11,239),(14,257),(0,263)],metal(2))
    L(d,[(1,201),(5,218),(8,237)],metal(6),2)
    return im
def first_repairs(d):
    # A loaded pan dangles from a real stirrup farther along the beam; its two eyes take the tension.
    L(d,[(225,148),(226,155),(217,167)],metal(3),2);L(d,[(226,155),(239,166)],metal(8),2)
    Pgon(d,[(211,166),(245,165),(243,169),(236,172),(220,173),(214,170)],metal(3))
    Pgon(d,[(214,167),(243,166),(236,169),(220,170)],metal(7));L(d,[(213,166),(231,165),(244,165)],metal(10))
    for x,y,r,h in [(221,164,5,4),(228,164,5,7),(234,164,3,3)]:
        Pgon(d,[(x-r,y),(x-r+2,y-h),(x+1,y-h-1),(x+r,y-2),(x+r-2,y+1)],oxide(5))
        L(d,[(x-r+1,y-2),(x-r+2,y-h),(x+1,y-h-1)],oxide(8))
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
    # Ledger books of different thickness, in a hollow lockable cupboard.
    R(d,(117,90,150,109),metal(4));R(d,(119,93,140,107),metal(2))
    for x,y,w,h,t in [(120,98,4,9,6),(125,95,3,12,9),(130,100,4,7,7)]:
        Pgon(d,[(x,y),(x+w,y-1),(x+w+1,y+h-1),(x+1,y+h-1)],oxide(t))
        L(d,[(x+1,y+2),(x+w-1,y+2)],oxide(10))
    Pgon(d,[(140,92),(152,89),(153,106),(141,108)],metal(6));R(d,(147,101,149,104),metal(3))
    Pgon(d,[(133,92),(127,91),(123,92),(119,90),(116,90),(115,88),(121,87),(126,88),(132,87),(138,89)],oxide(9))
    Pgon(d,[(135,104),(139,104),(139,110),(142,114),(140,120),(137,120),(139,115),(136,112)],oxide(10))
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

def layers():
    im=structure();d=ImageDraw.Draw(im);hardware(d);details(d);first_repairs(d);floor(d)
    bg=backdrop();under_water(bg)
    return {'back':bg,'main':im,'front':foreground()}
def frames(layers,where=(200,184)):
    im=layers['back'].copy();im.alpha_composite(layers['main'])
    x,y=where; d=ImageDraw.Draw(im);O(d,(x-12,y-1,x+12,y+2),metal(4))
    im.alpha_composite(F.chen_idle(),(x-28,y-56));im.alpha_composite(layers['front']);return im
def save4(im,path):
    im.resize((1920,1080),Image.Resampling.NEAREST).save(path)
def build_outputs(argv):
    if not ('--preview' in argv or '--review' in argv or '--check' in argv): return
    ll=layers();im=frames(ll)
    if '--review' in argv:
        key=argv[argv.index('--review')+1];save4(im,P/'selfcheck'/f'{key}_room.png')
    if '--preview' in argv:
        for k,v in ll.items():v.save(OUT/(k+'.png'))
        im.save(P/'final.png');save4(im,P/'final_1920.png')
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
