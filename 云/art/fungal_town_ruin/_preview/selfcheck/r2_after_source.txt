"""蘑菇星 · 被花潮吞没的工人小镇。指定 Python 运行 --thumbs、--review 或 --preview --check。
继承花潮清晨的左上光、品红波瓣和墨绿板根。紫天、废料山、卸料吊臂、沉淀渠、破顶工房、溢液街、湿地近岸。
1920 宽正侧面。正式稿采用很亮档，污液沿街缝走，屋内外共一株菌。平台仅作美术。
"""
from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace
from math import sin,cos,pi
from random import Random
import argparse,sys,json
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import from_lch,to_lab,oklab_to_srgb
from oscarkit.checks import check_image,report
import snowfield_art as S
W,H=1920,270
R=Path(__file__).resolve().parents[1]
OUT=R/'art'/Path(__file__).stem.removesuffix('_art')
PV=OUT/'_preview'
CAM=(0,300,640)
SCROLL=dict(sky=0.,ridge=.06,far=.18,midfar=.38,mid=.62,main=1.,front=1.4)
@lru_cache(maxsize=12000)
def C(l,c=.038,h=300):return tuple(int(z) for z in from_lch(l,c,h%360))
@lru_cache(maxsize=4096)
def mixed(a,b,t):return tuple(int(x) for x in oklab_to_srgb((to_lab(a)*(1-t)+to_lab(b)*t)[None])[0])
def P(d,pts,col):d.polygon([(round(x),round(y)) for x,y in pts],fill=col)
def L(d,pts,col,w=1):d.line([(round(x),round(y)) for x,y in pts],fill=col,width=round(w))
def blank():return Image.new('RGBA',(W,H))
def ground(x):return 228+1.6*sin(2*pi*x/W*3+.7)+1.05*sin(2*pi*x/W*7+2.)

import fungal_codex_art as F

def wreck_yard(p,detail):
    """桃粉尘雾下面的拆船坟场。后层堆场由模压机壳形成，前一层抓斗正把废料转进翻车架。"""
    from PIL import Image, ImageDraw
    from random import Random
    from math import sin,cos,pi
    def mix(a,b,t):return F.mix(tuple(a),tuple(b),t)
    far=Image.new('RGBA',(W,H));ridge=Image.new('RGBA',(W,H))
    def art(im):
        d=ImageDraw.Draw(im)
        def pts(q):return [(round(x),round(y)) for x,y in q]
        def poly(q,c):d.polygon(pts(q),fill=c)
        def line(q,c,w=1):d.line(pts(q),fill=c,width=w)
        def oval(x,y,r,h,c):d.ellipse((round(x-r),round(y-h),round(x+r),round(y+h)),fill=c)
        return poly,line,oval
    def hill(x,table,base):
        f=x%W;ans=0
        for center,w,height in table:
            t=((f-center+W*.5)%W-W*.5)/w
            if abs(t)<1:
                shoulder=(max(0,1-abs(t)**1.32))**1.1
                ans=max(ans,height*shoulder)
        return base-ans+sin(f*2*pi/W*13)*2+sin(f*2*pi/W*43)*1.1
    def piles(im,idx):
        poly,line,oval=art(im);rng=Random(7927+idx)
        table=([(10,167,36),(343,149,56),(523,110,44),(802,204,59),
                (1135,165,41),(1466,133,67),(1798,149,35)] if idx==0 else
               [(22,102,26),(279,80,32),(457,101,36),(602,62,27),(845,166,38),
                (1050,82,34),(1334,149,28),(1648,104,46),(1886,112,32)])
        base=157 if idx==0 else 174
        pal=[mix(x,p.air,a) for x,a in zip(
             [p.bark[4],p.bark[6],p.leaf[5],p.petals[3],p.bark[7],p.leaf[6]],
             ([.67,.62,.70,.72,.61,.71] if idx==0 else [.47,.51,.50,.54,.50,.52]))]
        top=lambda x:hill(x,table,base)
        outline=[]
        for x in range(-1,W+3,2):outline.append((x,top(x)))
        # A few sections of torn sheet stand upright along the skyline. Use groups separated by open land.
        for x0,ww,hh in table:
            for k in range(rng.randint(4,7)):
                x=(x0+rng.uniform(-ww*.71,ww*.71))%W;y=top(x)+2
                wid=rng.randrange(12,43) if idx==0 else rng.randrange(10,34)
                ht=rng.randrange(3,12);t=rng.randrange(-5,6)
                for off in (-W,0,W):
                    xx=x+off
                    if xx < -50 or xx>W+50:continue
                    poly([(xx-wid*.5,y+3),(xx-wid*.2,y-ht*.67),(xx-wid*.08,y-ht),(xx+wid*.13,y-ht+t*.42),
                          (xx+wid*.39,y-ht*.74+t),(xx+wid*.5,y+3)],pal[k%4])
                    if detail and k%2==0:
                        line([(xx-wid*.2,y-ht*.67),(xx-wid*.08,y-ht),(xx+wid*.22,y-ht+t*.42)],pal[4])
        poly(outline+[(W+1,H),(-1,H)],pal[0])
        for x0,ww,hh in table:
            for i in range(25 if detail else 12):
                u=rng.uniform(-.9,.9);x=(x0+u*ww)%W;y=top(x)+rng.uniform(2,14+hh*.19)
                wid=rng.uniform(8,37);slope=rng.uniform(-.11,.15)+.15*(1 if u>0 else -1)
                deep=rng.uniform(2,6)
                for off in (-W,0,W):
                    xx=x+off
                    if xx < -50 or xx>W+10:continue
                    poly([(xx,y+1),(xx+wid*.19,y-1),(xx+wid*.58,y+slope*wid*.43),
                          (xx+wid*.76,y+wid*slope-.6),(xx+wid,y+wid*slope),(xx+wid*.77,y+wid*slope+deep),
                          (xx+wid*.18,y+deep)],pal[rng.randrange(1,6)])
        return top,pal
    ry,backcol=piles(ridge,0)
    # Side-on hull sections distinguish the mountains of waste from ordinary sand or rock.
    bp,bl,bo=art(ridge)
    for j,(cx,ww,tilt) in enumerate([(45,50,-5),(302,82,-9),(565,46,4),(788,69,-5),(1210,53,-4),(1430,76,7),(1830,53,-4)]):
        y=ry(cx)+5;bx=cx-ww*.5
        q=lambda u,v:(bx+u*ww,y+v+tilt*u)
        bp([q(0,-13),q(.13,-9),q(.42,-8),q(.46,-11),q(.89,-10),q(1,-14),
            q(.89,-1),q(.72,3),q(.25,2),q(.06,-3)],backcol[1])
        bp([q(.06,-8),q(.16,-6),q(.84,-6),q(.94,-9),q(.84,-2),q(.64,1),q(.20,-1)],backcol[0])
        bp([q(.38,-8),q(.41,-13),q(.55,-14),q(.65,-10),q(.69,-9)],backcol[3])
        if detail:
            for u in (.24,.32,.76):
                xk,yk=q(u,-6);bl([(xk,yk),(xk+2,yk)],backcol[4])
    fy,fl=piles(far,1)
    poly,line,oval=art(far)
    shade=mix(p.bark[2],p.air,.47); deep=mix(p.bark[1],p.air,.43)
    iron=mix(p.bark[5],p.air,.47);light=mix(p.bark[7],p.air,.55)
    ox=mix(p.petals[3],p.air,.59);green=mix(p.leaf[4],p.air,.59)
    if detail:
        # 一节富客舱在废料堆里歪斜下陷。先立撕裂的框架，再用近侧的废板埋住腹部。
        ax=186; ay=128
        def hull(pts,col):poly([(ax+x,ay+y) for x,y in pts],col)
        def hl(pts,col,w=1):line([(ax+x,ay+y) for x,y in pts],col,w)
        enamel=mix(p.bark[7],p.air,.46);shade1=mix(p.bark[3],p.air,.42);glass=mix(p.leaf[4],p.air,.46)
        hull([(-36,8),(-31,0),(-19,-6),(2,-10),(20,-15),(33,-14),(42,-17),(45,-14),
              (39,-9),(43,-5),(34,8),(21,14),(-3,26),(-27,40),(-39,41)],shade1)
        hull([(-38,6),(-26,-3),(-13,-8),(4,-11),(23,-16),(34,-15),(31,-12),(17,-8),
              (0,-6),(-21,2),(-30,6)],enamel)
        hull([(-36,9),(-20,4),(2,-4),(27,-11),(35,-11),(31,-3),(7,9),(-19,17),(-34,20)],light)
        for j,(z,ht) in enumerate([(-20,5),(-9,1),(2,-3),(17,-7)]):
            hull([(z,ht),(z+4,ht-2),(z+6,ht-1),(z+5,ht+5),(z,ht+6),(z-2,ht+4)],shade1)
            hl([(z,ht+1),(z+4,ht)],glass,2)
        # 一枚磨损的冠形镀金饰仍在；断面上翻出来的是加强筋及隔热毡。
        hl([(-32,11),(-32,7),(-30,9),(-29,5),(-27,8),(-24,5),(-25,10),(-32,12)],mix(p.petals[8],p.air,.47))
        for z,off in [(29,1),(34,0),(38,-1)]:hl([(z,-10+off),(z+4,-13+off),(z+7,-16+off)],shade1,2)
        hull([(-42,30),(-29,19),(-16,20),(-5,14),(5,13),(14,10),(20,9),(28,4),(39,3),
              (38,11),(31,20),(19,27),(11,39),(-2,53),(-44,53)],fl[0])
        hull([(-34,24),(-23,19),(-16,21),(-6,17),(-1,17),(-12,23),(-24,26)],fl[4])
        hull([(24,11),(33,6),(43,4),(38,9),(29,12)],fl[2])
    def crane(cx,cy,reach,rise,mode):
        # External head pulley and two ropes carry a genuine toothed clamshell.
        s=1 if reach>0 else -1;reach=abs(reach)
        def xy(x,y):return (cx+s*x,cy+y)
        def pl(points,c):poly([xy(x,y) for x,y in points],c)
        def ln(points,c,w=1):line([xy(x,y) for x,y in points],c,w)
        def el(x,y,r,h,c):X,Y=xy(x,y);oval(X,Y,r,h,c)
        ground=fy(cx)-cy+6
        pl([(-25,ground),(-21,ground-11),(-13,ground-16),(13,ground-16),(22,ground-10),(25,ground)],shade)
        pl([(-19,ground-12),(-12,ground-17),(12,ground-17),(18,ground-12)],light)
        pl([(-16,ground-15),(-10,10),(10,8),(14,ground-15)],iron)
        pl([(-16,ground-15),(-10,10),(-3,10),(-6,ground-15)],shade)
        pl([(-22,9),(-34,2),(-33,-7),(-3,-11),(15,-9),(24,-1),(16,8),(2,11)],shade)
        pl([(-34,-7),(-3,-11),(8,-10),(14,-7),(-11,-5),(-31,-2)],iron)
        pl([(-3,-11),(-2,-22),(11,-23),(20,-12),(18,-5),(8,-4)],iron)
        pl([(1,-12),(1,-19),(9,-20),(15,-13),(14,-11)],deep)
        ln([(1,-20),(10,-21),(16,-13)],light)
        pl([(-25,-4),(-34,-37),(-29,-40),(-3,-4)],shade)
        ln([(-31,-36),(-14,-4)],iron,2)
        att=(reach*.71,-rise*.72);apex=(-30,-39)
        ln([apex,(att[0]-1,att[1]-3)],iron)
        ln([(-30,-37),(reach-4,-rise+1)],shade)
        if mode==0 and detail:
            # 配重拆自不同批次的铸块；司机室只让斜窗上缘反一点天光。
            pl([(-35,-8),(-24,-9),(-21,-4),(-20,3),(-32,2),(-35,0)],ox)
            pl([(-34,-5),(-25,-6),(-24,-4),(-22,2),(-32,1)],shade)
            pl([(-22,-7),(-13,-8),(-11,-4),(-11,0),(-20,1)],iron)
            pl([(0,-13),(1,-20),(9,-21),(16,-13),(14,-11),(7,-11)],deep)
            ln([(2,-19),(9,-20),(14,-14)],light)
            ln([(6,-19),(7,-12)],iron)
            pl([(15,-9),(20,-10),(21,-8),(14,-6)],iron)
        # Lattice windows are negative space. Upper chord narrows toward the pulley.
        a=(2,-4);b=(reach,-rise)
        def pos(t,dy=0):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+dy)
        ln([pos(0,-7),pos(1,-4)],shade,3);ln([a,b],iron,3)
        ln([pos(0,-8),pos(.64,-6),pos(1,-5)],light)
        for i in range(8 if mode==0 else 6):
            count=(8 if mode==0 else 6);i0=i/count;i1=(i+1)/count
            ln([pos(i0),pos((i0+i1)/2,-7+3*i0),pos(i1)],shade)
        el(reach,-rise-2,4,4,shade);el(reach,-rise-2,2,2,iron)
        drop=35 if mode==0 else 26;z=-rise+drop
        ln([(reach-2,-rise),(reach-2,z-5)],shade);ln([(reach+2,-rise),(reach+2,z-5)],iron)
        pl([(reach-3,z-7),(reach+3,z-7),(reach+4,z-3),(reach+1,z+1),(reach-2,z+1)],shade)
        if mode==0:
            # 上方共用的方形轭架把力传给深浅两组油缸。远爪先画，载荷在两组爪之间。
            def pjaw(pts,c):pl([(reach+u,z+v) for u,v in pts],c)
            def lnjaw(pts,c,w=1):ln([(reach+u,z+v) for u,v in pts],c,w)
            pjaw([(-5,-4),(-2,-6),(3,-6),(6,-3),(6,1),(2,5),(-3,4),(-6,0)],iron)
            pjaw([(-5,-3),(-1,-5),(3,-5),(5,-3),(1,-2),(-1,1),(-4,1)],light)
            # 远爪的牙咬进折板的凹处，只有爪背和根部从载荷后方露出来。
            pjaw([(2,2),(5,1),(12,5),(15,9),(14,12),(10,16),(7,18),
                  (5,17),(9,12),(10,8),(4,6)],iron)
            lnjaw([(6,3),(10,5),(13,8)],light)
            # 折弯的船壳是不规则的薄钢板，右缘卷曲，断口少了一个角。
            pjaw([(-23,10),(-20,10),(-19,13),(-16,12),(-13,12),(-12,10),(-9,11),(-2,13),(3,15),(11,15),(19,10),(22,9),
                  (22,13),(16,19),(15,21),(11,21),(9,24),(3,24),
                  (-4,22),(-7,20),(-17,19),(-17,17),(-21,17),(-23,15)],ox)
            pjaw([(-15,14),(-10,12),(-2,14),(4,16),(11,16),(19,11),(20,11),
                  (13,18),(6,20),(1,19),(-8,15)],light)
            pjaw([(1,20),(10,20),(16,17),(20,13),(14,21),(10,22),(8,24),
                  (3,24),(-3,22)],iron)
            if detail:
                pjaw([(-21,12),(-18,12),(-17,15),(-20,14)],shade)
                lnjaw([(7,21),(12,20),(14,18)],shade)
                pjaw([(-4,18),(-1,18),(1,20),(-2,20)],shade)
            # 前爪是一片厚的弯斗颊板，爪尖从左下回扣到船皮下；杆、套筒各有自己的横断面。
            pjaw([(-3,1),(0,2),(-4,8),(-6,10),(-10,8),(-11,6),(-7,5)],shade)
            lnjaw([(-1,3),(-5,7),(-8,8)],light)
            pjaw([(-10,6),(-6,8),(-8,12),(-8,15),(-5,18),(-2,19),
                  (0,19),(-2,22),(-6,21),(-12,17),(-14,12),(-13,9)],deep)
            pjaw([(-13,10),(-11,7),(-8,8),(-9,11),(-10,13),(-13,13)],iron)
            el(reach-9,z+9,1.6,1.6,light)
            el(reach+3,z+1,1.2,1.3,shade)
        else:
            pl([(reach-2,z),(reach+3,z),(reach+5,z+6),(reach+3,z+10),
                (reach-3,z+11),(reach-6,z+6),(reach-5,z+3),(reach-2,z+7),(reach+1,z+6)],shade)
        if detail:
            ln([(-20,2),(-17,4),(-12,5)],light)
            ln([(-6,ground-20),(-4,ground-29),(-3,ground-39)],iron)
            el(-30,-39,2,2,light)
    crane(123,107,130,65,0);crane(1109,117,-103,58,1)
    def tipper(x,top,scale):
        # Cradle tilted far enough to spill. The bed, tipping linkage and guide rail touch.
        t=top
        def q(k,v):return (x+k*scale,t+v*scale)
        def pl(pal,c):poly([q(k,v) for k,v in pal],c)
        def ln(pal,c,w=1):line([q(k,v) for k,v in pal],c,w)
        pl([(-42,4),(-44,-11),(-37,-12),(-36,-6),(-4,-24),(1,-26),(7,-15),
            (0,-8),(-33,7)],iron)
        pl([(-36,-6),(-4,-24),(1,-26),(2,-22),(-31,-4)],light)
        pl([(-38,-5),(-30,13),(-34,14),(-44,-8)],shade)
        for k in (-25,-11):
            ln([(k,-3-(k+27)*.5),(k+4,2-(k+27)*.5)],shade,2)
        pl([(-31,12),(-2,8),(8,4),(8,8),(-1,13),(-30,17)],shade)
        ln([(-3,10),(-10,-6)],iron,3)
        for k in (-28,-2):
            z=(fy(x+k*scale)+6-t)/scale
            pl([(k-2,12),(k+2,12),(k+4,z),(k-4,z)],shade)
        z=(fy(x-47*scale)-t)/scale
        pl([(-39,-6),(-42,3),(-41,8),(-45,10),(-44,14),(-49,17),(-52,z),
            (-45,z+2),(-41,22),(-40,15),(-36,7)],ox)
    tipper(324,133,.86);tipper(1303,133,1.15)
    # An old horizontal gantry is supported by two piers; no second copy of the big grab station.
    for x,h,s in [(572,107,1),(1527,93,1.35)]:
        for k in (0,46):
            yy=fy(x+k*s)+5
            poly([(x+(k-2)*s,h+2),(x+(k+2)*s,h+2),(x+(k+5)*s,yy),(x+(k-6)*s,yy)],shade)
        line([(x-10*s,h+2),(x+68*s,h+1)],iron,max(3,round(4*s)))
        line([(x-9*s,h),(x+68*s,h-1)],light)
        poly([(x+22*s,h),(x+25*s,h-8*s),(x+35*s,h-8*s),(x+41*s,h-4*s),(x+41*s,h)],iron)
        line([(x+33*s,h+2),(x+33*s,h+18*s),(x+36*s,h+20*s),(x+38*s,h+16*s)],shade)
    # Pressed vehicles have buckled roofs and paired wheels partly sunk into the pile.
    for j,(x,z) in enumerate([(15,1),(286,.89),(438,1.35),(874,1.15),(1042,.88),(1355,1.25),(1731,1.1)]):
        y=fy(x)-1
        def q(k,v):return (x+k*z,y+v*z)
        poly([q(-20,-2),q(-18,-6),q(-9,-7),q(-6,-13),q(1,-12),q(9,-7),
              q(16,-6),q(20,-4),q(18,1),q(-16,3)],green if j%2 else fl[2])
        poly([q(-8,-7),q(-5,-11),q(0,-11),q(5,-7)],shade)
        for k in (-12,12):
            xw,yw=q(k,1);oval(xw,yw,3*z,2.5*z,shade)
            if detail:oval(xw+.5,yw-.5,1*z,.8*z,iron)
        if detail:line([q(9,-6),q(16,-6),q(18,-5)],light)
    return ridge,far


def marshworks(p,detail):
    """旧沉淀渠里漫起了花潮。结垢的溢流堰和坍塌的洗料管之间仍能看见原来的湿地。"""
    im=blank();d=ImageDraw.Draw(im);rng=Random(90023)
    pink,leaf,steel=p.ramps(.37)
    q=[F.mix(p.air,p.lake,.20+.07*i) for i in range(10)]
    def brink(x):return 184+3*sin(x*2*pi/W*9)+2.4*cos(x*2*pi/W*17)
    for x in range(W):
        y=round(brink(x))
        d.line((x,y,x,269),fill=q[6])
        d.line((x,y,x,y+4),fill=leaf[5])
        d.line((x,y+5,x,y+14),fill=q[3])
        d.line((x,y+15,x,y+20),fill=q[5])
    # 失去供电的泵站和回流弯管。少数菌簇藏在沉淀池后，和近处钻出工房的亮色区分。
    for j,(x,h,r,rr,tilt) in enumerate([(22,47,29,16,4),(174,60,31,13,-5),(248,28,18,10,2),
            (403,72,40,22,-5),(470,34,21,7,-3),(638,64,37,20,4),(833,46,23,9,2),
            (1050,81,48,21,-9),(1120,39,21,12,-3),(1411,59,39,20,8),(1695,65,34,14,-4),(1850,28,16,10,1)]):
        if not detail and j%3==2:continue
        spr,pad=F.mushroom(p,(x,h,r,rr,tilt,-2+j%6,j%4),.51,40019+j)
        for off in (-W,0,W):im.alpha_composite(spr,(x-pad+off,round(brink(x))-spr.height+3))
    d=ImageDraw.Draw(im)
    for j,(x,w,h) in enumerate([(161,81,40),(505,126,55),(912,92,46),(1368,99,61),(1730,68,38)]):
        y=round(brink(x)); top=y-h
        # Reservoir side and broken top rim. Slant belongs to a fallen tank, not perspective.
        P(d,[(x-1,top+4),(x+6,top),(x+w-10,top+3),(x+w,top+9),(x+w-4,y),(x+3,y+4)],steel[4])
        P(d,[(x+4,top+7),(x+w*.27,top+6),(x+w*.25,y-3),(x+6,y-2)],steel[6])
        P(d,[(x+w*.67,top+10),(x+w-3,top+10),(x+w-4,y),(x+w*.68,y)],steel[3])
        P(d,[(x-2,top+3),(x+6,top-2),(x+w*.33,top-1),(x+w*.40,top+3),(x+w*.5,top+2),(x+w*.6,top-1),(x+w-6,top+2),(x+w+1,top+7),(x+w-3,top+9),(x+w*.55,top+5),(x+1,top+7)],steel[5])
        for t in (.32,.72):
            z=top+(y-top)*t
            P(d,[(x+2,z),(x+w*.4,z+2),(x+w*.72,z),(x+w-1,z+1),(x+w-1,z+3),(x+w*.34,z+4),(x+2,z+2)],steel[5])
        # Pressure return tube hung under the tank. Mouth dips into the overflow basin, with a distinct shadow.
        pts=F.cubic((x+w-4,y-17),((x+w+12,y-17),(x+w+20,y-25),(x+w+27,y-24)),
                    ((x+w+37,y-23),(x+w+37,y-18),(x+w+38,y+2)))
        L(d,pts,steel[2],6);L(d,[(a,b-1) for a,b in pts],steel[5],3)
        if detail:
            for f0 in (.38,.58,.79):
                a,b=pts[int(f0*len(pts))];L(d,[(a-1,b-3),(a+1,b+2)],steel[3],2)
            for k in range(9):
                a=x+rng.randrange(3,w-9);b=top+rng.randrange(7,max(8,h-9));le=rng.randrange(3,11)
                P(d,[(a,b),(a+3,b-1),(a+4,b+3),(a+1,b+le),(a+1,b+4)],F.mix(steel[4],pink[2],.21))
    if detail:
        # 溢流沟前缘露出污渍的垂直断面；花潮从停用的沉淀池往岸上爬。
        for v,(x,ww,yy) in enumerate([(138,135,182),(356,102,183),(555,99,185),(807,134,179),
                               (1049,136,185),(1244,102,181),(1555,147,183),(1797,84,183)]):
            zz=[(-.04,3),(.06,0),(.15,-1),(.31,0),(.48,-1),(.51,2),(.60,3),(.68,0),(.79,-1),(.95,-2),(1,0)]
            edge=[(x+t*ww,yy+h) for t,h in zz]
            P(d,edge+[(x+ww-3,yy+10),(x+.77*ww,yy+12),(x+.55*ww,yy+8),(x+.30*ww,yy+11),(x,yy+12)],steel[4])
            L(d,edge,leaf[7],2)
            for j in (1,4,7):
                a,b=edge[j];P(d,[(a,b+1),(a+7,b+1),(a+6,b+5),(a+3,b+9),(a+2,b+5)],leaf[4])
            # 软泥与水泥接壤，挡住渠下半壁。芦穗和浮叶在两岸前后长短不一。
            P(d,[(x-3,yy+8),(x+16,yy+6),(x+28,yy+9),(x+42,yy+7),(x+ww*.56,yy+10),(x+ww-2,yy+6),
                 (x+ww+3,yy+8),(x+ww*.65,yy+13),(x+ww*.3,yy+12),(x,yy+12)],leaf[5])
            for j,(rel,ht) in enumerate([(.13,18),(.22,9),(.79,13)]):
                plane=Image.new('RGBA',(960,H))
                F.thicket(plane,p,480,yy+8,22+j*3,ht+3*(v%2),9112+v*3+j,.17+j*.07)
                im.alpha_composite(plane.crop((437,yy-32,523,yy+10)),(round(x+ww*rel)-43,yy-32))
            for j in range(5):
                a=x+rng.randint(3,ww-13);b=yy+rng.randint(12,17);sz=rng.randint(4,12)
                P(d,[(a,b),(a+sz*.4,b-2),(a+sz,b-1),(a+sz*.8,b+1),(a+sz*.36,b+1)],leaf[6])
    # Scum is broken up by leaves and slow bands of reflection in the drainage channel.
    for j in range(55 if detail else 15):
        x=rng.randrange(6,W-45);y=rng.randrange(194,217);w=rng.randrange(5,39)
        P(d,[(x,y),(x+w*.28,y-1),(x+w*.42,y-2),(x+w*.61,y-1),(x+w,y-1),(x+w*.68,y+1),(x+w*.2,y+1)],q[rng.randrange(2,7)])
    return im

def build(variant,detail):
    p=F.Palette(variant);sky=F.heavens(p);ridge,far=wreck_yard(p,detail)
    middle=marshworks(p,detail);dwell=townhomes(p,detail)
    if variant=='mid':dwell=Image.fromarray(np.roll(np.asarray(dwell),-43,axis=1))
    main,front=dirty_street(p,detail)
    return dict(zip(SCROLL,(sky,ridge,far,middle,dwell,main,front)))

def townhomes(p,detail):
    """工人宿舍、分拣站和浴室。先画破壳，再种下原花潮菌，最后把断梁、窗沿和菌丝压回柄前。"""
    from PIL import Image, ImageDraw
    from random import Random
    from math import sin,cos,pi
    import numpy as np
    im=Image.new('RGBA',(1920,270));d=ImageDraw.Draw(im)
    g=p.leaf; b=p.bark; mag=p.petals; mix=F.mix
    # 苔、墙灰和油黑铁皮从花潮原色移近尘雾，红褐锈只留在穿孔的固定处。
    plaster=[mix(b[j],p.air,v) for j,v in [(2,.22),(3,.26),(4,.32),(4,.43),(5,.47),(6,.52),(6,.61)]]
    iron=[mix(b[j],g[k],t) for j,k,t in [(1,1,.36),(2,2,.48),(3,3,.52),(4,3,.44),(4,5,.31),(5,6,.34),(6,7,.30)]]
    wood=[mix(b[j],mag[k],t) for j,k,t in [(1,0,.13),(2,1,.16),(3,2,.19),(4,2,.21),(5,3,.20),(6,4,.20)]]
    cream=[mix(gg,p.air,.43) for gg in g[3:9]]
    def po(pts,c):d.polygon([(round(x),round(y)) for x,y in pts],fill=c)
    def st(pts,c,w=1):d.line([(round(x),round(y)) for x,y in pts],fill=c,width=w)
    def rc(x,y,w,h,c):
        if int(w)>0 and int(h)>0:d.rectangle((int(x),int(y),int(x+w-1),int(y+h-1)),fill=c)
    def organism(x,foot,h,r,rise,lean,slant,age,sd,fog=.14):
        spec=(x,int(h),int(r),int(rise),int(lean),int(slant),int(age))
        spr,pad=F.mushroom(p,spec,fog,sd,small=(not detail or r<10))
        im.alpha_composite(spr,(round(x-pad),round(foot-spr.height+1)))
    def slip(x,y,w,h,n):
        # 去掉一角的配给票和旧凭证，没有可辨语言。
        po([(x,y+1),(x+w-2,y),(x+w,y+2),(x+w-1,y+h-2),(x+w-5,y+h-4),(x+w-8,y+h),(x+1,y+h-1)],plaster[5])
        rc(x+2,y+3,4,4,wood[3]);st([(x+8,y+3),(x+w-3,y+3)],plaster[2])
        st([(x+3,y+h-6),(x+w-5,y+h-6)],plaster[2]);rc(x+3,y+h-4,5,1,plaster[3])
    def duct(x,y,h,seed):
        po([(x-4,y),(x-3,y-h+5),(x,y-h+2),(x+7,y-h+2),(x+8,y-h-2),(x-1,y-h-2),(x-6,y-h+1),(x-8,y-h+5),(x-8,y)],iron[2])
        st([(x-6,y-1),(x-5,y-h+4),(x-2,y-h),(x+7,y-h)],iron[5],2)
        rc(x-9,y-7,7,3,iron[1]);rc(x-8,y-7,4,1,iron[5])
    def face(x,r,w,base,idx):
        # 非等宽、非等高的旧墙板。接缝只在漆皮脱落和窗下漏痕处出现。
        po([(x,base+2),(x-1,r+5),(x+10,r-2),(x+w-8,r-3),(x+w,r+7),(x+w-1,base+3)],plaster[3])
        po([(x,r+5),(x+w*.7,r),(x+w*.81,r+6),(x+w*.29,r+14),(x+2,r+18)],plaster[2])
        po([(x,r+5),(x+9,r+3),(x+9,base-5),(x+15,base),(x,base+2)],plaster[1])
        po([(x+w-5,r+7),(x+w,r+10),(x+w,base+2),(x+w-10,base)],plaster[2])
        po([(x+1,base-10),(x+w*.24,base-6),(x+w*.41,base-10),(x+w*.66,base-9),(x+w*.86,base-15),(x+w,base-12),(x+w,base+3),(x,base+3)],plaster[1])
        for j in range(5 if detail else 2):
            rng=Random(idx*41+j);u=x+rng.randint(10,w-18); v=rng.randint(r+14,base-12)
            po([(u-2,v-1),(u+8,v-3),(u+15,v-2),(u+12,v+2),(u+8,v+2),(u+6,v+6),(u+4,v+5),(u+4,v+9),(u+2,v+8),(u+3,v+2)],plaster[rng.choice([2,4])])
        if detail:
            for j in (0,1):
                u=x+(14 if j==0 else w-20);v=base-13+(idx%3)
                for k in range(4):
                    ox=u+4*(k%2)-2*(k//2);oy=v+3*(k//2)
                    po([(ox,oy),(ox+5,oy-1),(ox+6,oy+1),(ox+2,oy+2),(ox,oy+1)],wood[3+k%2])
    def hatch(x,y,w,h,t):
        # 凿开厚度的窗墙，上沿一截旧框坠下；有的玻璃还在，有的窗后能看透。
        po([(x-3,y),(x+w,y-2),(x+w+3,y),(x+w+2,y+h+3),(x-2,y+h+3)],plaster[1])
        po([(x,y+3),(x+3,y),(x+w-1,y-1),(x+w,y+h),(x,y+h+1)],iron[0])
        if t%3==0:
            po([(x+4,y+4),(x+w-4,y+2),(x+w-4,y+h-2),(x+4,y+h-2)],(0,0,0,0))
        else:
            po([(x+4,y+3),(x+w-4,y+1),(x+w-4,y+h-2),(x+4,y+h-2)],iron[2])
            po([(x+w*.52,y+3),(x+w-4,y+2),(x+w-5,y+8),(x+w*.67,y+11),(x+w*.70,y+7),(x+w*.50,y+8)],cream[1])
        rc(x+2,y+1,2,h,wood[3])
        if t%2:st([(x+2,y+h-5),(x+w*.62,y+h-9),(x+w-1,y+h-12)],wood[2],3)
        else:st([(x+w*.42,y),(x+w*.45,y+6),(x+w*.44,y+h)],wood[2],2)
        st([(x-3,y+h+2),(x+6,y+h+1),(x+w+1,y+h)],plaster[5],2)
    def door(x,y,w,h,kind):
        po([(x-4,y+2),(x+1,y-3),(x+w-3,y-3),(x+w+3,y),(x+w+1,y+h),(x-3,y+h+1)],plaster[0])
        po([(x,y+4),(x+3,y+1),(x+w-2,y),(x+w-1,y+h),(x+1,y+h)],iron[0])
        po([(x+2,y+3),(x+5,y+1),(x+5,y+h),(x+1,y+h)],wood[3])
        po([(x+6,y+4),(x+w-4,y+2),(x+w-5,y+h-2),(x+6,y+h-2)],iron[1])
        if kind%3!=0:
            po([(x+7,y+6),(x+w-6,y+4),(x+w-6,y+h-4),(x+7,y+h-2)],iron[3])
            rc(x+9,y+9,max(4,w//3),7,iron[1]);rc(x+10,y+10,max(2,w//3-2),3,iron[5])
            st([(x+7,y+h-5),(x+w-8,y+h-16)],wood[4],3);rc(x+w-10,y+h*.6,4,2,cream[2])
        else:
            # 门板被向上生长的根掀落，仍挂在下铰上。屋内柜、吊钩和落灰的垫子。
            rc(x+5,y+h-13,w-11,2,wood[3]);rc(x+7,y+h-11,2,8,wood[2])
            po([(x+w-7,y+4),(x+w-2,y+6),(x+w-2,y+h),(x+w-10,y+h-4)],wood[3])
            po([(x+7,y+h-14),(x+12,y+h-16),(x+17,y+h-14),(x+18,y+h-12),(x+7,y+h-13)],plaster[2])
        st([(x-5,y+h+2),(x+1,y+h),(x+w+1,y+h),(x+w+5,y+h+2)],plaster[5],2)
    def fascia(x,y,w,h,n):
        po([(x,y+1),(x+w-3,y),(x+w,y+2),(x+w-1,y+h-1),(x+w-5,y+h),(x+1,y+h-1)],iron[1])
        po([(x+1,y+2),(x+w-3,y+1),(x+w-3,y+h-2),(x+w-6,y+h-2),(x+2,y+h-3)],iron[4])
        # 废料处理公司的开口环和三根计量杠，同街边桶身的压印；下边缘掉了一块漆。
        cx=round(x+8);cy=round(y+7)
        plate=mix(plaster[6],p.air,.20)
        st([(cx+4,cy-4),(cx+1,cy-5),(cx-2,cy-5),(cx-5,cy-3),(cx-6,cy-1),(cx-6,cy+1),
            (cx-4,cy+4),(cx-1,cy+5),(cx+2,cy+5),(cx+4,cy+4)],plate,2)
        for jj,hh in enumerate((3,6,4)):rc(cx-3+3*jj,cy-hh//2,1,hh,plate)
        if w>26:
            po([(x+17,y+5),(x+w-5,y+4),(x+w-6,y+6),(x+17,y+7)],iron[2])
            po([(x+17,y+9),(x+w-12,y+8),(x+w-11,y+10),(x+17,y+10)],iron[3])
        rc(x+1,y,2,2,iron[5]);rc(x+w-3,y+1,1,2,iron[0])
    def thread(x0,yy,foot,di,r,major):
        # 菌丝随潮湿的粉墙漫开。一次生长可分成扇，细丝在相邻粗束之间再次汇合。
        height=foot-yy
        if height<3:return
        span=(r.uniform(9,25) if height>34 else r.uniform(4,10));phase=r.uniform(-1,1)
        strands=r.randint(2,4) if height>35 else 2
        def path(s,t):
            f=float(s)/max(1,strands-1)-.5
            return (x0+di*(span*(.21+f*1.56)*t+sin(4*t+phase)*4*t+(4.+f*7)*sin(8*t+3*f)*t*(1-t)),yy+t*height)
        for j in range(strands):
            end=1 if j==1 else r.uniform(.48,.91)
            count=round(end*height/2)+1
            ts=np.linspace(0,end,count);route=[path(j,t) for t in ts]
            bias=r.uniform(.47,1.19)
            chord=[((1-t/end)**1.2*(major+1.2)*bias+.48) for t in ts]
            left=[(z[0]-w,z[1]) for z,w in zip(route,chord)];right=[(z[0]+w*.62,z[1]) for z,w in zip(route,chord)]
            po(left+right[::-1],g[2 if j==1 else 3])
            for a,bb in [(0,.35),(.41,.67)]:
                u=max(0,round((count-1)*a));v=min(count-1,round((count-1)*bb))
                if v-u>=2:st(left[u:v+1],g[5 if j%2 else 6],1)
            if detail:
                for k in range(r.randrange(2,5)):
                    t=min(end*.9,r.uniform(.24,.79));xx,y=path(j,t);a=r.uniform(3,9)*di*(-1 if (k+j)%3 else 1)
                    fork=[(xx,y),(xx+a*.24,y+2),(xx+a*.69,y+3),(xx+a,y+6),(xx+a+di,y+9)]
                    st(fork,g[4+j%2],1)
                    if k%2==0:st([fork[2],(xx+a*.89,y+2),(xx+a*1.18,y+2)],g[4])
                if j:
                    u=.33+.14*(j%3);a1,b1=path(j,u);a2,b2=path(j-1,u+.17)
                    st([(a1,b1),((a1+a2)*.5,b1+2),(a2,b2)],g[4])
    def washroom(x,e,base):
        # 半面墙已剥落，给狭街露出通长的废消洗台。近边留砖茬，上边留半截生锈的槽钢。
        ax=x+8;ay=e+11;floor=base-4
        def f(pt,c):po([(ax+a,ay+b0) for a,b0 in pt],c)
        def line(pt,c,w=1):st([(ax+a,ay+b0) for a,b0 in pt],c,w)
        def rr(a,b0,w,h,c):rc(ax+a,ay+b0,w,h,c)
        hh=floor-ay
        f([(0,hh),(1,29),(5,25),(3,16),(8,13),(9,4),(15,1),(60,1),(65,4),(67,17),(63,20),(67,32),(66,hh)],iron[0])
        f([(5,hh-3),(5,31),(10,25),(8,17),(12,10),(15,7),(59,6),(61,10),(61,hh-3)],iron[2])
        f([(13,9),(22,6),(60,6),(61,22),(55,21),(55,15),(35,16),(31,13),(14,14)],iron[1])
        f([(8,hh-3),(12,hh-9),(46,hh-7),(60,hh-9),(65,hh),(7,hh)],wood[3])
        # 两只高窄员工柜：敞开的窄间只有靴子、挂钩和一只旧面罩。
        fy=hh-7;cy=fy-42
        rr(39,cy,22,42,iron[1]);rr(40,cy+1,9,39,iron[3]);rr(51,cy+2,9,38,wood[0])
        f([(39,cy),(41,cy-2),(59,cy-2),(62,cy),(60,cy+2),(40,cy+2)],iron[5])
        rr(42,cy+6,5,1,iron[1]);rr(42,cy+8,4,1,iron[1]);rr(45,cy+20,2,4,cream[1])
        rr(42,cy+12,3,3,plaster[5]);rr(40,fy,2,3,iron[1]);rr(58,fy,2,3,iron[1])
        f([(60,cy+3),(64,cy+5),(65,fy+1),(60,fy-1)],iron[4]);line([(62,cy+8),(63,fy-6)],iron[5])
        # 只剩一条颈带的旧防护面罩挂在柜里。双眼镜片独立受光，偏在一侧的滤罐抵着柜门。
        rr(51,cy+3,10,36,iron[0])
        line([(52,cy+5),(56,cy+5),(58,cy+7),(58,cy+11),(55,cy+14)],iron[4])
        f([(50,cy+14),(52,cy+12),(57,cy+12),(60,cy+14),(60,cy+18),(58,cy+20),
           (57,cy+23),(54,cy+24),(51,cy+22),(50,cy+18)],plaster[3])
        f([(50,cy+14),(52,cy+13),(54,cy+14),(54,cy+17),(51,cy+17)],iron[1])
        f([(56,cy+14),(57,cy+13),(59,cy+14),(59,cy+17),(56,cy+17)],iron[1])
        rr(51,cy+14,2,1,cream[4]);rr(56,cy+14,2,1,cream[4])
        f([(53,cy+19),(55,cy+18),(57,cy+20),(56,cy+22),(53,cy+21)],iron[4])
        f([(58,cy+18),(61,cy+18),(62,cy+20),(61,cy+22),(58,cy+22),(57,cy+21)],iron[2])
        rr(59,cy+19,3,1,cream[2]);rr(59,cy+21,2,1,iron[5])
        rr(51,fy-9,9,2,wood[3])
        # 饭盒受挤后扁瘪，盒盖露出被划亮的旧铝。搭扣与提把没有破。
        f([(50,fy-4),(52,fy-6),(59,fy-6),(61,fy-5),(61,fy-2),(58,fy-1),(51,fy-1)],iron[4])
        line([(52,fy-5),(56,fy-6),(59,fy-6)],plaster[6])
        rr(55,fy-4,2,2,iron[1]);line([(53,fy-7),(54,fy-8),(57,fy-8),(58,fy-7)],iron[5])
        # 失去釉面的双槽台向左下沉，左面还有一把歪水龙头和干掉的污液垂痕。
        uy=hh-23
        rr(9,uy-18,28,12,plaster[2]);line([(10,uy-17),(24,uy-18),(34,uy-18)],plaster[4],2)
        line([(27,uy-16),(27,uy-9),(25,uy-7)],plaster[1]);line([(10,uy-11),(19,uy-10),(23,uy-11)],plaster[3])
        line([(15,uy-1),(15,uy-11),(17,uy-13),(20,uy-13),(22,uy-11),(22,uy-8)],iron[5],2)
        line([(16,uy-11),(17,uy-12),(20,uy-12)],cream[3]);rr(12,uy-7,7,1,wood[2])
        f([(8,uy+1),(13,uy),(36,uy-1),(38,uy+1),(36,uy+8),(32,uy+11),(14,uy+12),(10,uy+8)],plaster[3])
        f([(10,uy+3),(17,uy+3),(20,uy+2),(35,uy+1),(33,uy+5),(13,uy+6)],iron[3])
        f([(10,uy+5),(16,uy+6),(34,uy+4),(35,uy+7),(31,uy+9),(13,uy+10)],plaster[4])
        line([(9,uy+1),(14,uy),(27,uy),(37,uy-1)],plaster[6],2)
        f([(25,uy),(27,uy),(25,uy+4),(23,uy+5)],plaster[4])
        rr(13,uy+11,2,10,iron[1]);rr(32,uy+9,2,10,iron[1])
        line([(21,uy+10),(20,uy+14),(23,uy+16),(26,uy+15),(27,uy+11)],iron[5],2)
        f([(12,uy+6),(16,uy+6),(17,uy+8),(15,uy+14),(14,uy+11)],g[4])
        line([(14,uy+7),(15,uy+7),(15,uy+10)],g[6])
        # 薄锈皮受潮后挂在压梁下面，没有沿外缘描线。
        for ix,iy,leng in [(2,23,9),(7,10,6),(58,6,10),(64,22,8)]:
            f([(ix,iy),(ix+5,iy-1),(ix+4,iy+2),(ix+2,iy+2),(ix+1,iy+leng)],wood[4])
        line([(10,4),(16,1),(48,1),(58,0)],iron[5],2)
    def dorm(x,w,roof,base,idx,form,h,r,rise,lean,angle,age):
        rng=Random(9917+idx*213);fx=x+round(w*(.42 if form==0 else .67 if form==1 else .59))
        if form==2: fx=x+int(w*.62)
        # 送风屋、带锯齿天窗的分拣站、沉降的双坡宿舍各有独立剪影。
        e=roof
        face(x,e,w,base,idx)
        if form==0: top=[(x-5,e+6),(x+3,e-1),(x+w*.22,e-13),(x+w*.36,e-11),(fx-7,e-16),(fx+3,e-11),(x+w*.64,e-8),(x+w*.84,e-1),(x+w+6,e+1)]
        elif form==1:
            top=[(x-5,e+1),(x+1,e-3),(x+w*.19,e-21),(x+w*.23,e-21),(x+w*.24,e-5),
                 (x+w*.44,e-20),(x+w*.50,e-21),(x+w*.51,e-5),(x+w*.71,e-19),(x+w*.75,e-18),(x+w*.76,e-7),(x+w*.91,e-11),(x+w+5,e-7)]
        else: top=[(x-4,e-1),(x+2,e-14),(x+w*.19,e-17),(x+w*.26,e-13),(x+w*.48,e-15),(fx-6,e-10),(fx+7,e-9),(x+w*.74,e-6),(x+w,e-12),(x+w+4,e-2)]
        roofpts=top+[(x+w+5,e+7),(x+w*.77,e+6),(x+w*.57,e+10),(x+w*.44,e+7),(x+w*.18,e+5),(x-4,e+9)]
        po(roofpts,wood[2] if form==0 else iron[2])
        for j,(a,y) in enumerate(top[:-1]):
            a1,y1=top[j+1];st([(a,y),(a1,y1)],iron[5] if j%3 else wood[4],2)
            if form==1 and j in (0,3,6):
                po([(a+4,y-1),(a1-2,y1+4),(a1-1,e-2),(a+2,e+1)],cream[1])
        if form==1 and detail:
            # 锯齿窗被撕掉一幅铁皮，背后原有的天光和垃圾山透过折弯的桁架。
            ox=x+int(w*.26);ex=x+int(w*.46);rz=e-4
            po([(ox,rz-1),(ex-5,e-16),(ex,e-15),(ex-1,rz),(ox+3,rz+1)],(0,0,0,0))
            st([(ox+1,rz),(ex-7,e-13),(ex-5,e-15)],iron[3],2)
            st([(ox+8,rz),(ox+14,e-9),(ox+18,rz),(ex-5,e-14)],iron[2],2)
            po([(ex-5,e-18),(ex-3,e-23),(ex,e-22),(ex+2,e-19),(ex+1,e-9),(ex-1,e-10)],wood[4])
            po([(x+1,e+6),(x+16,e+6),(x+22,e+8),(x+14,e+9),(x+10,e+14),(x+8,e+10),(x,e+9)],wood[3])
        if form!=1:
            duct(x+int(w*.17),e-7,11+idx%4,idx)
        if detail:
            for j in range(5):
                xx=x+int(w*(.06+.17*j));yy=e+rng.randrange(0,4)
                st([(xx,yy),(xx+8,yy-1),(xx+12,yy-5)],iron[4])
        # 窗户、残破的门和配给窗口。
        if form==1:
            dox=x+int(w*.46); dw=29;dy=base-41
            wx=x+int(w*.15);wy=e+18;ww=int(w*.20);wh=22
            door(dox,dy,dw,base-dy,0)
            hatch(wx,wy,ww,wh,idx)
            if idx!=2 or not detail:fascia(x+w*.68,e+13,int(w*.23),14,idx)
            if detail:
                wx2=x+int(w*.68);hatch(wx2,e+34,int(w*.22),16,idx+1)
                if idx==2:
                    washroom(x,e,base)
                    wx=wx2;wy=e+34;ww=int(w*.22);wh=16
                else:slip(x+6,base-29,14,18,idx)
        elif form==2:
            dox=x+int(w*.13);dw=24;dy=base-43
            wx=x+int(w*.56);wy=e+12;ww=int(w*.28);wh=21
            if idx==1:
                dox=x+int(w*.62);dw=19;wx=x+8;wy=e+7;ww=19;wh=17
            door(dox,dy,dw,base-dy,idx);hatch(wx,wy,ww,wh,idx)
            if detail and idx==1:
                po([(wx+1,wy+2),(wx+7,wy+1),(wx+6,wy+10),(wx+2,wy+14)],cream[1])
            if detail and idx!=1: fascia(x+w*.13,e+9,24,13,idx)
        else:
            dox=x+int(w*.54);dw=25;dy=base-44
            wx=x+int(w*.13);wy=e+15;ww=int(w*.24);wh=21
            door(dox,dy,dw,base-dy,idx);hatch(wx,wy,ww,wh,idx)
            if detail and w>112:slip(x+int(w*.81),base-37,14,17,idx)
        # 第一批菌丝发在屋面破口下方，顺着墙面向两边分叉。
        fy=int(np.interp(fx,[u[0] for u in top],[u[1] for u in top]))+4
        for j,sg in enumerate(((-1,) if idx in (1,3,7) else (1,) if idx in (2,4,8) else (-1,1))):
            end=base-6-j*4;end=fy+(end-fy)*(.62 if idx in (1,3,6) else .86 if idx in (2,4) else 1.)
            thread(fx+sg*4,fy+3,end,sg,rng,3 if j==0 else 1)
        if detail:
            # 先把朝上的瓦和防水皮拱开，后画大菌身，最后遮回近边。
            po([(fx-18,fy+3),(fx-15,fy-3),(fx-23,fy-10),(fx-18,fy-11),(fx-6,fy-4),(fx+8,fy-6),(fx+19,fy-2),(fx+16,fy+3)],wood[0])
            po([(fx-19,fy+1),(fx-25,fy-8),(fx-22,fy-11),(fx-15,fy-6),(fx-11,fy+1)],iron[4])
        if idx==0 and detail:
            # 背瓦先被菌丝顶起。左侧的半片卷向屋脊，右侧防水铁皮翻出青灰的反面。
            def bankpt(pt):return [(fx+aa,fy+vv) for aa,vv in pt]
            def rf(pt,c):po(bankpt(pt),c)
            def rl(pt,c,k=1):st(bankpt(pt),c,k)
            rf([(-34,5),(-25,0),(-20,-1),(-15,-5),(-12,-11),(-7,-8),(-4,-5),(9,-6),(14,-4),(22,-1),(34,6),(21,9),(-15,9)],wood[0])
            rf([(-30,3),(-24,-1),(-17,-4),(-16,-11),(-18,-17),(-13,-14),(-9,-9),(-10,-1),(-17,4)],iron[4])
            rf([(-18,-17),(-13,-15),(-8,-10),(-8,-4),(-10,-2),(-11,-8)],wood[4])
            rl([(-28,2),(-22,-1),(-16,-4),(-15,-9)],cream[2],2)
            rf([(10,-2),(14,-6),(19,-11),(20,-14),(22,-12),(22,-8),(18,-4),(18,0),(25,4),(27,6),(18,4)],iron[4])
            rl([(14,-5),(19,-9),(20,-12)],cream[3],2)
            # 撕开之后露出的旧椽钉孔和吊着的一小段黑油纸。
            rf([(-30,4),(-26,2),(-19,5),(-21,9),(-25,7),(-28,12)],iron[1])
        organism(fx,fy+4,h,r,rise,lean,angle,age,9230+idx,.115)
        if idx==0 and detail:
            # 从屋檐前缘翘起来的瓦片遮住近处柄基。破椽压住一侧，菌根沿裂口再钻向墙面。
            rf([(-32,5),(-24,1),(-19,0),(-15,-1),(-11,-6),(-9,-8),(-8,-4),
                (-10,0),(-3,0),(3,-2),(7,-3),(10,-1),(13,-1),(17,-3),(22,-6),
                (25,-6),(23,-1),(29,2),(35,4),(22,11),(12,11),(5,13),(-5,11),(-14,10),(-24,8)],iron[1])
            rf([(-30,4),(-22,0),(-15,-1),(-11,-5),(-9,-7),(-11,0),(-14,3),(-22,5),(-26,7)],iron[4])
            rf([(-17,5),(-10,1),(-6,0),(-2,0),(2,-2),(7,-3),(8,-1),(0,3),(-4,4),(-6,7),(-12,7)],wood[3])
            rl([(-13,4),(-6,1),(-2,1),(4,-2),(7,-2)],wood[5],1)
            rf([(7,4),(12,0),(16,0),(20,-4),(24,-6),(23,-2),(19,2),(17,5),(10,7)],iron[4])
            rl([(13,1),(17,-1),(22,-5)],cream[2],2)
            rf([(-9,9),(-5,5),(-2,6),(4,3),(8,2),(4,6),(1,7),(-2,11)],g[3])
            rl([(-7,9),(-4,6),(-1,7),(4,4)],g[5])
            rf([(13,7),(18,4),(22,5),(28,3),(32,4),(25,7),(21,7),(19,10),(15,10)],wood[2])
            rl([(20,5),(24,5),(28,3)],wood[4])
        else:
            po([(fx-21,fy+3),(fx-17,fy+1),(fx-9,fy+3),(fx-3,fy+2),(fx+2,fy+4),
                (fx+8,fy+1),(fx+19,fy),(fx+23,fy+4),(fx+10,fy+7),(fx+3,fy+6),(fx-8,fy+8)],iron[1])
            st([(fx-18,fy+3),(fx-8,fy+5),(fx-3,fy+4)],iron[5],2)
            st([(fx+6,fy+4),(fx+13,fy+1),(fx+18,fy+1)],cream[2],2)
        # 窗内的菌柄被窗台遮住，长到室外的伞冠挡住后面的门框。
        foot=wy+wh+1;wx0=wx+int(ww*.43)
        if idx not in (3,5,9): organism(wx0,foot,22+(idx*3)%11,13+(idx%3)*2,7+idx%4,-4,-2,idx%3,3060+idx,.15)
        if detail:
            if idx in (0,4,6,8,10):organism(wx0+8,foot+1,14+idx%4,7,5,3,2,1,3200+idx,.16)
            elif idx in (3,5,9):
                # 半幅窗扇脱铰，底角歪出窗框。一只搪瓷水壶留在室内窗台。
                ox=wx+ww*.45
                po([(ox,wy+3),(ox+ww*.40,wy+7),(ox+ww*.34,foot+1),(ox-3,foot-4)],wood[2])
                po([(ox+2,wy+7),(ox+ww*.3,wy+10),(ox+ww*.25,foot-3),(ox,foot-7)],iron[4])
                st([(ox+1,wy+8),(ox-1,foot-7)],wood[4],2)
                po([(wx+1,foot-2),(wx+1,foot-8),(wx+4,foot-10),(wx+8,foot-9),(wx+9,foot-3)],plaster[5])
                st([(wx+2,foot-8),(wx+2,foot-12),(wx+6,foot-14),(wx+8,foot-12),(wx+8,foot-9)],iron[5])
                po([(wx+7,foot-7),(wx+11,foot-10),(wx+11,foot-8),(wx+8,foot-4)],plaster[4])
            po([(wx-2,foot+1),(wx+8,foot-1),(wx+17,foot+1),(wx+ww,foot),(wx+ww+2,foot+2),(wx+5,foot+4)],iron[2])
            st([(wx+1,foot),(wx+7,foot-1),(wx+13,foot)],g[5],2)
            if idx not in (1,3,5,9): thread(wx0-3,foot+2,min(base-3,foot+23),-1,rng,1)
        if idx==2 and detail:
            # 门牌跨在爬满丝的墙面前，破损印记不可被整束菌丝遮没。
            fascia(x+w*.73,e+14,int(w*.21),14,idx)
        # 抬起的基座把地面街道让给主角。
        po([(x-6,base+2),(x+2,base-2),(x+w*.43,base),(x+w*.61,base-2),(x+w+1,base),(x+w+6,base+3),(x+w+6,270),(x-7,270)],wood[2])
        po([(x-5,base+1),(x+5,base-2),(x+w*.43,base),(x+w*.64,base-2),(x+w-1,base),(x+w*.57,base+3),(x+2,base+4)],plaster[3])
    # 宽、檐口、菌冠成熟度的谱系随街区而变；房子之间有看得见垃圾山的空街。
    blocks=[(16,122,131,210,0,0,111,52,30,-7,4,1),(153,71,157,212,1,2,46,25,17,5,-3,0),
        (266,182,124,209,2,1,121,68,32,-13,-7,2),(518,108,145,207,3,0,73,40,28,8,4,0),
        (630,111,133,213,4,2,99,44,25,-6,6,1),(799,160,137,211,5,1,77,48,20,13,8,2),
        (1009,121,129,209,6,0,85,46,31,7,-4,1),(1139,76,153,210,7,2,54,31,15,-4,6,3),
        (1334,173,129,211,8,1,108,59,35,10,6,0),(1530,98,150,212,9,2,57,30,22,4,3,1),
        (1696,154,127,210,10,0,111,61,24,-16,9,2)]
    for row in blocks:dorm(*row)
    bank=[(x,217+round(1.8*sin(x*2*pi/384)+1.4*sin(x*2*pi/240))) for x in range(0,1921,4)]
    po(bank+[(1920,270),(0,270)],mix(b[4],g[4],.41))
    for j in range(25):
        rr=Random(j+622);xx=j*76+rr.randint(11,30);yy=222+rr.randint(-2,2)
        po([(xx-12,yy),(xx-1,yy-2),(xx+8,yy-1),(xx+17,yy-3),(xx+24,yy-2),(xx+8,yy+1),(xx-4,yy+1)],plaster[2])
    return im


def dirty_street(p,detail):
    """压实的厂街，运输留下的修补路面、倒桶、洇成片的污液和第一代花伞。"""
    import math
    from PIL import Image,ImageDraw
    main=Image.new('RGBA',(W,H)); front=Image.new('RGBA',(W,H));d=ImageDraw.Draw(main); ff=ImageDraw.Draw(front)
    rng=Random(20061)
    plum,leaf,bark=p.ramps(0)
    def pg(dr,pts,c):dr.polygon([(round(x),round(y)) for x,y in pts],fill=c)
    def ln(dr,pts,c,w=1):dr.line([(round(x),round(y)) for x,y in pts],fill=c,width=w)
    def g(x):return int(round(float(ground(x))))
    def q(l,c,h):return C(l+p.exposure*.23,c,h)
    stone=[q(l,c,h) for l,c,h in [(.207,.030,285),(.265,.029,275),(.315,.034,264),(.364,.029,255),(.428,.026,241),(.485,.027,225),(.56,.035,208),(.626,.037,198)]]
    met=[q(l,c,h) for l,c,h in [(.185,.030,278),(.253,.034,263),(.315,.038,252),(.378,.027,249),(.463,.028,239),(.554,.024,237),(.65,.025,219)]]
    rust=[q(l,ch,h) for l,ch,h in [(.292,.041,335),(.368,.052,5),(.434,.060,20),(.507,.068,29),(.577,.058,43)]]
    acid=[q(l,ch,h) for l,ch,h in [(.29,.062,186),(.421,.074,175),(.54,.093,163),(.638,.111,149),(.735,.112,138),(.832,.103,125),(.891,.072,119)]]
    # Waterlogged roadbed, puddled at the worn joints; the side of the road reveals layers of aggregate and roots.
    for x in range(W):
        y=g(x);phase=2*math.pi*x/W
        top=3+round(1.0*math.sin(phase*23)+.8*math.cos(phase*17))
        layers=[(0,H,stone[0]),(0,24+round(3*math.sin(phase*7)),stone[1]),
                (0,12+round(2*math.sin(phase*15+.8)),stone[2]),(0,top+2,stone[3]),(0,top,stone[5]),(0,0,stone[6])]
        for y0,y1,c0 in layers:ln(d,[(x,y+y0),(x,min(H,y+y1))],c0)
    # Construction joints interrupt the curb at irregular intervals; potholes expose the dark rubber bedding.
    for x in [31,161,293,416,551,654,853,939,1085,1267,1422,1516,1630,1772,1877]:
        y=g(x);wd=rng.randint(20,42);ht=rng.randint(5,12)
        pg(d,[(x-wd,y+9),(x-wd*.5,y+9),(x-wd*.24,y+6),(x+5,y+5),(x+11,y+3),
              (x+wd,y+3),(x+wd*.65,y+6),(x+10,y+8),(x-4,y+ht),(x-wd*.38,y+ht+1)],stone[1])
        ln(d,[(x+4,y+2),(x,y+5),(x-4,y+5),(x-8,y+7),(x-9,y+10),(x-15,y+12)],stone[2])
    for j in range(126 if detail else 37):
        x=rng.randint(5,W-32);y=g(x)+rng.randint(10,34);w=rng.randint(3,20)
        pg(d,[(x,y),(x+w*.4,y-2),(x+w*.76,y-2),(x+w,y),(x+w*.63,y+1)],stone[rng.choice([1,2,3])])
    def grass(im,x,y,h,n,seed,close=False):
        rr=Random(seed);ink=ImageDraw.Draw(im)
        # Reclaimed verges: reeds grow only in seams and the root end stays below the verge.
        for j in range(n):
            off=rr.randrange(-max(2,h//3),max(3,h//3)); a=x+off
            bend=rr.uniform(-1,1)*h;hh=rr.uniform(.28,1)*h;wide=max(1,hh*.135)
            tip=(a+bend,y-hh); p1=(a+bend*.21-wide,y-hh*.57); p2=(a+bend*.58,y-hh*.60)
            # Narrow grazing-angle leaves still have a continuous midrib attached to the open verge.
            if close:ln(ink,[(a,y),(a+bend*.24,y-hh*.52),tip],leaf[2],2)
            pg(ink,[(a-2,y+1),p1,(tip[0]-2,tip[1]+1),tip,p2,(a+3,y+1)],leaf[rr.choice([1,2,3]) if close else rr.choice([2,3,4,5])])
            if j%3:pg(ink,[(a,y),(a+bend*.21,y-hh*.48),tip,p2,(a+1,y+1)],leaf[rr.choice([2,3,4]) if close else rr.choice([4,5,6])])
    def spill(x,y,side,len_,seed):
        rr=Random(seed)
        # Contiguous runnel beginning underneath the bung, widening as it reaches the broken asphalt.
        lane=1 if seed%3 else -1; wide=rr.uniform(.69,1.28);turn=rr.uniform(.22,.65)
        def edge(t):return y+lane*(2.1*math.sin(3*t+turn)-2*math.sin(turn)+1.3*math.sin(5.4*t))*min(1,t*3)
        # The puddle first travels as a thin vein before pooling in one of the worn curb joints.
        spans=[(0,.5),(.08,.45),(.17,.7),(.26,.9),(.33,1.15),(.47,2.0),(.64,1.3),(.72,1.8),(.86,.75),(1,.15)]
        spans=[(t if t in (0,1) else t+rr.uniform(-.021,.021), hh*(.76+rr.random()*.49)*wide) for t,hh in spans]
        def riv(t,offset):return (x+side*len_*t,edge(t)+offset)
        def fill_tongue(points,c):pg(d,[riv(t,off) for t,off in points],c)
        fill_tongue([(t,-ht-1) for t,ht in spans]+[(t,ht+2) for t,ht in reversed(spans)],acid[0])
        fill_tongue([(t,-ht) for t,ht in spans]+[(t,ht+.15) for t,ht in reversed(spans)],acid[2])
        fill_tongue([(t,-ht+.25) for t,ht in spans[1:7]]+
                    [(t,ht*.09+.33) for t,ht in reversed(spans[1:7])],acid[3])
        if detail:
            s2=rr.uniform(.32,.49);le=rr.uniform(.15,.33)
            fill_tongue([(s2,-.72),(s2+le*.37,-1.1),(s2+le,-.5),(s2+le*.73,.21),(s2+le*.27,.45)],acid[4])
            if seed%2: fill_tongue([(.18,0),(.21,-.6),(.26,-.7),(.29,-.33),(.25,.14)],acid[5])
            # A shallow branch follows a cracked paving joint then tapers into exposed aggregate.
            s2=rr.uniform(.32,.64);sx,sy=riv(s2,1.2)
            run=rr.randint(9,23);drop=rr.randint(4,9)
            ln(d,[(sx,sy),(sx+side*2,sy+3),(sx+side*6,sy+3),(sx+side*run*.75,sy+drop),
                  (sx+side*run,sy+drop+1)],acid[1],2)
            ln(d,[(sx,sy),(sx+side*2,sy+2),(sx+side*4,sy+2)],acid[3])
    def drum(x,y,length,rad,slope,side,seed,leaks=True):
        rr=Random(seed);w=length;r=rad; ec=round(r*.44)
        # Axis along the street in side elevation. Three hoops follow the same curved section as the open head.
        crushed=leaks and seed%3==2
        def T(u,v):
            # Forklift strike indents the shell and buckles one hoop, without flattening the far heel.
            pinch=(.21+.33*math.exp(-((u/w-.65)/.21)**2))*max(0,min(1,u/w+.22)) if crushed else 0
            v1=v*(1-pinch)+r*.48*pinch
            return (x+side*(u+pinch*.19*(r-v)),y-r+v1+slope*(u/w-.55))
        def surface(points,c):pg(d,[T(u,v) for u,v in points],c)
        def contour(points,c,ww=1):ln(d,[T(u,v) for u,v in points],c,ww)
        surface([(0,-r),(w-2,-r),(w+2,-r+2),(w+ec,0),(w+2,r-1),(0,r),(-ec,2),(-ec,-2)],met[2])
        surface([(-2,-r+2),(w,-r+1),(w+2,-r*.65),(w-1,-r*.32),(0,-r*.29),(-ec,-r*.43)],met[4])
        surface([(-1,-r*.88),(w,-r*.91),(w,-r*.77),(.63*w,-r*.66),(.36*w,-r*.7),(0,-r*.67)],met[5])
        surface([(-ec*.5,r*.35),(.25*w,r*.45),(.57*w,r*.35),(.74*w,r*.56),(w,r*.42),(w,r),(0,r)],met[1])
        for j in range(4 if detail else 2):
            u=rr.uniform(.04,.83)*w; v=rr.uniform(-.52,.43)*r;a=rr.uniform(.10,.29)*w;b=rr.uniform(.20,.56)*r
            shape=[(u,v),(u+a*.3,v-b*.3),(u+a*.65,v-b*.28),(u+a*.70,v-b*.56),(u+a,v-b*.47),
                   (u+a*.86,v+b*.35),(u+a*.67,v+b*.66),(u+a*.57,v+b*.59),(u+a*.52,v+b),(u+a*.2,v+b*.52)]
            surface(shape,rust[rr.choice([1,2,3])])
        for pos in (0,.22*w,.79*w):
            shape=[(pos+.5*ec*math.cos(t),r*math.sin(t)) for t in np.linspace(-math.pi*.5,math.pi*.5,13)]
            contour(shape,met[1],3)
            contour([(u-.7,v) for u,v in shape[:7]],met[4],2)
        # Open head has a shadowed rolled rim, a corroded inner flank and a bright crescent of waste.
        face=[(w+ec*math.cos(t),r*math.sin(t)) for t in np.linspace(-math.pi,math.pi,23)]
        surface(face,met[5])
        surface([(w+.5+(ec-.8)*math.cos(t),(r-1.1)*math.sin(t)) for t in np.linspace(-math.pi,math.pi,23)],rust[2])
        sealed=not leaks or seed%3!=0
        if sealed:
            surface([(w+.5+(ec-1.2)*math.cos(t),(r-2.4)*math.sin(t)) for t in np.linspace(-math.pi,math.pi,23)],met[3])
            surface([(w-ec*.40,-.68*r),(w-.45,-.72*r),(w+ec*.19,-.48*r),(w+ec*.37,-.24*r),
                     (w+ec*.19,.13*r),(w-ec*.05,.08*r),(w-ec*.18,-.29*r)],met[4])
            # Partially torn plug plate, open slit and a liquid reflection on the lower metal.
            contour([(w-ec*.31,-r*.09),(w-ec*.14,r*.03),(w-ec*.17,r*.24),(w+ec*.22,r*.35)],met[1])
            surface([(w-ec*.22,r*.25),(w+ec*.11,r*.15),(w+ec*.47,r*.31),(w+ec*.38,r*.49),
                     (w+ec*.05,r*.54),(w-ec*.27,r*.48)],met[1])
            if leaks:
                contour([(w-ec*.20,r*.42),(w+ec*.02,r*.51),(w+ec*.32,r*.43)],acid[3])
                contour([(w-.4*ec,.62*r),(w,.72*r),(w+.5*ec,.60*r)],acid[2])
        else:
            surface([(w+1+(ec-1.1)*math.cos(t),(r-2.6)*math.sin(t)) for t in np.linspace(-math.pi,math.pi,23)],met[1])
            surface([(w-ec*.36,-r*.56),(w-ec*.1,-r*.61),(w+ec*.27,-r*.44),(w+ec*.27,-r*.1),
                     (w-ec*.04,-r*.23)],met[2])
            surface([(w-ec*.64,r*.38),(w+ec*.54,r*.35),(w+ec*.61,r*.53),(w+.3,r*.71),(w-ec*.37,r*.59)],acid[1])
            contour([(w-ec*.50,r*.46),(w+ec*.16,r*.43),(w+ec*.45,r*.40)],acid[3])
        if leaks:
            u,v=T(w+.32*ec,r*.47)
            outlet_y=g(u)+2;distance=rr.randint(34,57)
            # No blanket of green over the barrel. Distinct orange-rusted upper flange, wet inner lip, and pinhole.
            spill(u+side*2,outlet_y,side,distance,seed)
            contour([(w+.07*ec,r*.31),(w+.27*ec,r*.25),(w+.49*ec,r*.32),(w+.41*ec,r*.41)],rust[3])
            contour([(w+.09*ec,r*.42),(w+.25*ec,r*.52),(w+.45*ec,r*.43)],acid[4])
            ln(d,[(u,v),(u+side*.7,v+2),(u+side,outlet_y-2),(u+side*3,outlet_y),(u+side*7,outlet_y)],acid[2],2)
            ln(d,[(u,v+1),(u+side,v+3),(u+side,outlet_y-2),(u+side*3,outlet_y)],acid[5])
            if crushed:
                contour([(w*.59,-.68*r),(w*.64,-.16*r),(w*.77,.11*r),(w*.67,.32*r)],met[1])
                contour([(w*.62,-.67*r),(w*.68,-.21*r),(w*.76,-.09*r)],met[5])
        # Shipping firm's stencil. Smudged half hoop surrounding three vertical teeth on the largest drums.
        u=.50*w;v=-r*.08
        arc=[(u+5*math.cos(t),v+4.7*math.sin(t)) for t in np.linspace(math.pi*.25,math.pi*1.74,15)]
        contour(arc,met[5])
        for j in range(3):contour([(u-2+2*j,v-2+(j==0)),(u-2+2*j,v+2)],met[5])
    def little(x,y,hh,rad,k):
        rise=max(3,round(rad*(.7 if k%3==0 else .46)))
        spr,pad=F.mushroom(p,(x,hh,rad,rise,-2 if k%2==0 else 3,(-1,2,0)[k%3],k%3),.04,9232+k,small=True)
        main.alpha_composite(spr,(round(x-pad),round(y-spr.height+1)))
    def loading(x,w,h,j):
        y=g(x)+1;top=y-h
        # Two broad worn loading steps with open braces below one end; liftable lip reads from the side.
        for a in [x+5,x+w-8]:
            pg(d,[(a,top+4),(a+5,top+4),(a+4,y+1),(a,y+1)],met[1])
        ln(d,[(x+8,top+5),(x+22,y),(x+43,top+4)],met[3],3)
        pg(d,[(x-2,top+1),(x+4,top-1),(x+w-6,top-1),(x+w,top+1),(x+w-2,top+5),
              (x+w*.68,top+5),(x+w*.38,top+7),(x,top+6)],met[2])
        pg(d,[(x-1,top+1),(x+2,top),(x+w*.34,top-1),(x+w*.47,top),(x+w*.74,top-1),
              (x+w-5,top-1),(x+w-2,top),(x+w*.72,top+1),(x+w*.42,top+2),(x+2,top+3)],met[5])
        if detail and j in (1,3):
            pg(d,[(x-1,top+1),(x+7,top+1),(x+12,top-1),(x+16,top),(x+12,top+4),(x+4,top+6)],met[1])
            ln(d,[(x+6,top+6),(x+9,top+10),(x+8,top+18),(x+14,top+25)],met[3],3)
            ln(d,[(x+8,top+8),(x+10,top+11),(x+9,top+16)],met[5])
        a=x+w-3
        for i in range(1,4):
            ax=a+(i-1)*6;sy=top+round(h*i/4)
            pg(d,[(ax,sy),(ax+9,sy),(ax+9,sy+3),(ax+5,sy+3),(ax+5,y+1),(ax+2,y+1),(ax+2,sy+3),(ax,sy+3)],met[2])
            ln(d,[(ax,sy),(ax+8,sy)],met[4])
    for k,(x,w,h) in enumerate([(302,64,23),(879,58,35),(1334,41,18),(1657,88,26)]):
        loading(x,w,h,k)
    groups=[(82,35,13,-3,1),(422,41,14,4,-1),(685,45,13,-6,1),(994,34,11,-1,-1),
            (1209,40,15,3,1),(1457,51,15,-4,-1),(1811,32,12,5,1)]
    for k,(x,w,r,s,side) in enumerate(groups):
        y=g(x)+1
        if k in (0,3,5):
            # Crumpled sealed drum half behind the leaking unit, ends half buried in sediment.
            drum(x-side*(13+7*(k%4)),y-1,int(w*.63),int(r*.81),6,-side,884+k,False)
        grass(main,x-side*13,y+2,11+k%3*3,7,760+k)
        drum(x,y,w,r,s,side,645+k)
        sprx=x+side*(w+20+(k%3)*3)
        for j,(dd,h,rad) in enumerate([(0,19,8),(12,14,6),(-2,10,4)]):
            if k%2==0 or j<2: little(sprx+side*dd,g(sprx+side*dd)+3,h+(k%3)*2,rad,j+k)
    # Road is largely open; just a few close grass clumps encroach on the bottom corners.
    for i,(x,h) in enumerate([(18,26),(34,15),(357,16),(605,22),(623,12),(937,20),(1120,14),(1465,23),(1725,16),(1890,22)]):
        grass(front,x,271,h,8 if i%3 else 14,875+i,True)
    if detail:
        # 街缘排水口在桶下游。旧铸铁的脱落边缘和挂在凹槽里的荧光只在漏点附近出现。
        for xx in (136,383,748,954,1420,1779):
            yy=g(xx)+10
            def port(pts,c):pg(d,[(xx+a,yy+b) for a,b in pts],c)
            port([(-14,2),(-7,-2),(10,-4),(21,-5),(24,-3),(20,3),(13,7),(-7,9),(-13,6)],met[1])
            port([(-11,3),(-6,0),(9,-2),(20,-3),(16,2),(9,4),(-8,7)],stone[0])
            for j in (-6,0,6,13):
                ln(d,[(xx+j,yy+5-j*.14),(xx+j+3,yy-j*.13)],met[3],2)
            port([(-13,-8),(-7,-7),(-5,-9),(0,-8),(2,-6),(4,-1),(3,1),(2,-2),(0,-5),(-5,-6),(-8,-5)],acid[2])
            ln(d,[(xx+4,yy),(xx+6,yy+1),(xx+9,yy),(xx+11,yy-2)],acid[3])
    if detail:
        # 复用花潮湿生植物，在每道近岸水缝单独定它的倾斜、宽和高度。不平铺旧地面。
        for i,(x,y,w,h) in enumerate([(16,271,50,38),(33,272,27,17),(568,272,39,23),
                     (733,271,22,17),(1047,272,51,29),(1390,272,37,23),(1811,271,47,38)]):
            bed=Image.new('RGBA',(960,H))
            F.thicket(bed,p,480,y,w,h,6280+i,.025,False)
            spr=bed.crop((395,211,565,H))
            for off in (-W,0,W):front.alpha_composite(spr,(x-85+off,211))
    return main,front


def frame(ls,cam):
    result=Image.new('RGBA',(480,H))
    for name,sp in SCROLL.items():
        if name=='main':result.alpha_composite(F.spore_layer(cam,3.15,False,None))
        if name=='front':
            y=round(ground(cam+200))
            P(ImageDraw.Draw(result),[(186,y+2),(192,y),(204,y),(213,y+2),(206,y+3),(189,y+3)],(52,66,82))
            spr=Image.fromarray(S.chen_frame(7))
            result.alpha_composite(spr,(172,round(ground(cam+200))+1-57))
        lay=ls[name];offset=round(cam*sp)%lay.width
        src=np.take(np.asarray(lay),(np.arange(480)+offset)%lay.width,axis=1)
        result.alpha_composite(Image.fromarray(src))
    result.alpha_composite(F.spore_layer(cam,3.15,True,None))
    return result

def save(im,path,archive=False):
    if archive and path.exists():raise FileExistsError(path)
    if str(path.relative_to(R)) in json.loads((R/'art/手改清单.json').read_text())['files']: raise ValueError(path)
    path.parent.mkdir(exist_ok=True,parents=True);im.save(path)

def main():
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--thumbs',action='store_true')
    g.add_argument('--preview',action='store_true')
    g.add_argument('--review',choices=['r1_before','r1_after','r2_before','r2_after'])
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args();PV.mkdir(parents=True,exist_ok=True);(PV/'.gdignore').touch()
    if a.thumbs:
        for v in ('mid','bright'):
            save(frame(build(v,0),0),PV/'thumbs'/('thumb_'+v+'.png'),True)
        return
    ls=build('bright',1)
    if a.check:
        for k,im in ls.items():
            assert im.size==(480 if k=='sky' else W,H),(k,im.size)
            assert set(np.unique(np.asarray(im)[:,:,3]))<={0,255},k
        bad=S.check_floating({k:SimpleNamespace(a=np.asarray(im)) for k,im in ls.items()})
        assert not any(bad.values()),bad
        for cam in CAM:
            rows=check_image(np.asarray(frame(ls,cam)),'block_room')
            print(report(rows,'cam '+str(cam)))
            assert all(i['level']!='FAIL' for i in rows)
    if a.preview:
        for k,im in ls.items():save(im,OUT/(k+'.png'))
    for cam in CAM:
        im=frame(ls,cam); big=im.resize((1920,1080),Image.Resampling.NEAREST)
        if a.review:save(big,PV/'selfcheck'/f'{a.review}_cam_{cam}.png',True)
        else:
            save(im,PV/f'final_cam_{cam}.png')
            if cam==0:save(big,PV/'final_1920.png')
if __name__=='__main__':main()

