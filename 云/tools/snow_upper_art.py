"""雪原星冰城的矿工住区。阴天的光从右上方通风竖井落下，唯一暖色来自矿灯。
由冰顶内壁、远承柱、竖井折梯、通风总管、凿冰住舱、运矿巷道到近景机脚，正侧面、可横移 1920 像素。
指定 Python 运行 --thumbs，--review 或 --preview --check。初稿两档，正式稿用很亮的通风井方案。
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

def depth(variant,detail):
    """冰井的日光从右上通风竖井渗进来；看得见下一层的人行折梯和放矿笼。"""
    import math
    from PIL import Image, ImageDraw
    rr=Random(42805)
    shade=0 if variant=='bright' else -.079
    def ic(l,h=300,c=.031):
        return C(l+shade,c,h)
    def pp(d,points,col):
        d.polygon([(round(x),round(y)) for x,y in points],fill=col)
    def ll(d,points,col,w=1):
        d.line([(round(x),round(y)) for x,y in points],fill=col,width=w)
    def box(d,x0,y0,x1,y1,c):
        d.rectangle((int(x0),int(y0),int(x1),int(y1)),fill=c)
    # Thick ice seen from underneath. Broad opaque prisms transmit the ambient lilac of the surface.
    sky=Image.new('RGBA',(480,270),ic(.70,305));sd=ImageDraw.Draw(sky)
    yy,xx=np.mgrid[:270,:480]
    diffuse=np.exp(-((xx-319-.25*(100-yy))/120)**2)
    bk=.624+.128*diffuse+.057*np.exp(-((yy-148)/107)**2)+.016*np.cos((xx+yy*.28)*.052)
    ids=np.clip(np.rint((bk-.60)/.021).astype(int),0,12)
    table=np.asarray([ic(.60+j*.021,289+j*2,.025+.0006*j) for j in range(13)],np.uint8)
    core=np.ones((270,480,4),np.uint8)*255;core[:,:,:3]=table[ids]
    sky=Image.fromarray(core); sd=ImageDraw.Draw(sky)
    # Steep mineral foliations, aligned with compression in the far ice, almost lost in the haze.
    for x,y,w,h in [(31,66,23,78),(80,117,9,49),(118,28,19,60),(178,110,11,43),
                       (237,73,10,51),(307,101,19,68),(330,20,33,88),(411,104,15,63),(465,34,21,85)]:
        idx=int(ids[min(269,y+h//3),x]);c=table[max(0,idx-1)]
        pp(sd,[(x,y),(x+w*.45,y+h*.18),(x+w*.56,y+h*.47),(x+w,y+h*.74),
               (x+w*.88,y+h),(x+w*.41,y+h*.72),(x+w*.23,y+h*.41)],tuple(c))
    ridge=Image.new('RGBA',(W,H));rd=ImageDraw.Draw(ridge)
    # The far rock pillars continue past the frame, from bedrock up to the ceiling. Long sides are chipped.
    def pillar(cx,w,seed):
        r=Random(seed); left=[];right=[]
        for y in [-8,11,35,57,68,90,104,141,164,189,218,245,275]:
            waist=.91-.33*math.sin(max(0,y)/270*math.pi); offset=math.sin(y*.019+seed%11)*w*.19
            left.append((cx+offset-w*.5*waist+r.uniform(-2,2),y))
            right.append((cx+offset+w*.5*waist+r.uniform(-2,2),y))
        pp(rd,left+right[::-1],ic(.574,297,.036))
        mid=[(a[0]+(b[0]-a[0])*r.uniform(.48,.67),a[1]) for a,b in zip(left,right)]
        pp(rd,mid+right[::-1],ic(.642,305,.034))
        edge=[(a[0]+(b[0]-a[0])*r.uniform(.72,.94),a[1]) for a,b in zip(left,right)]
        pp(rd,edge+right[::-1],ic(.685,310))
        for a,b in [(2,4),(5,7),(9,11)]:
            p=mid[a];q=right[b]
            pp(rd,[p,mid[b],(q[0]-3,q[1]-3),(right[a][0]-1,right[a][1]+5)],ic(.655,306))
    for i,(x,w) in enumerate([(39,61),(330,36),(452,67),(721,83),(1007,100),(1197,60),(1380,40),(1576,85),(1809,52)]):
        pillar(x,w,8239+32*i)
    # Rim galleries behind the inhabited wall. Occasional widened recesses receive freight cages.
    for x,y,w,gh in [(20,119,164,9),(305,105,191,10),(624,101,146,11),(970,145,113,8),
                      (1191,86,219,9),(1560,139,159,9),(1755,99,81,8)]:
        ge=ic(.556,297);light=ic(.663,304);mist=ic(.615,298)
        pp(rd,[(x,y),(x+w,y),(x+w-5,y+gh),(x+4,y+gh),(x-2,y+4)],mist)
        ll(rd,[(x,y),(x+w-1,y)],light,2)
        for gx in [x+9,x+w//2+6,x+w-9]:
            ll(rd,[(gx,y+gh),(gx+3,y+gh+19),(gx+17,y+gh)],ge,2)
        # The first/last wall pier carries the distant gallery.
        box(rd,x+6,y+gh,x+9,269,mist)
        for gx in range(x+13,x+w-2,27):
            ll(rd,[(gx,y-7),(gx,y-1)],mist)
        ll(rd,[(x+13,y-7),(x+w-4,y-7)],mist)
    far=Image.new('RGBA',(W,H));fd=ImageDraw.Draw(far)
    # Upper and lower collar anchor a different set of steel towers in the ice. Stairs are orthographic.
    for ii,(x,w,y0) in enumerate([(119,143,91),(474,101,111),(798,137,75),(1136,113,96),(1526,128,113),(1750,95,83)]):
        r=Random(32256+ii)
        rail=ic(.521,293,.037); steel=ic(.478,289,.04); frost=ic(.650,310,.029);beam=ic(.575,301)
        # A thin stepped spine beside the winding escape stair falls all the way down the mine.
        box(fd,x,y0-13,x+4,269,beam);box(fd,x+3,y0-11,x+4,269,rail)
        box(fd,x+w-2,y0-5,x+w+1,269,beam)
        ll(fd,[(x+4,y0+11),(x+13,y0+2),(x+28,y0+2)],beam,2)
        for floor in range(4):
            y=y0+floor*35
            if y>269:break
            ax=x+7 if floor%2==0 else x+w-11
            direction=1 if floor%2==0 else -1
            n=10 if w>110 else 8; step=(w-37)/n
            nodes=[(ax,y)]
            for k in range(n):
                ex=ax+direction*(k+1)*step
                ey=y+round(29*(k+1)/n)
                nodes.append((ex,nodes[-1][1]));nodes.append((ex,ey))
            bx=nodes[-1][0];end=bx+direction*13
            pp(fd,nodes+[(end,y+29),(end,y+34),(bx,y+34),(ax,y+5)],steel)
            ll(fd,nodes,frost)
            ll(fd,[(ax,y-9),(bx,y+20),(end,y+20)],rail)
            for k in [0,round(n*.4),round(n*.73),n]:
                sx=ax+direction*k*step;sy=y+round(29*k/n)
                ll(fd,[(sx,sy-9),(sx,sy)],rail)
            ll(fd,[(bx,y+29),(end,y+29)],frost,2)
            # Cross-beams from each landing into the rock-side runner.
            anchor=x+w if direction==1 else x+2
            ll(fd,[(end,y+30),(anchor,y+30),(anchor,y+33),(bx,y+33)],beam,2)
            ll(fd,[(end,y+33),(anchor,y+43),(anchor,y+33)],steel)
        # Headframe hung in the throat; one suspended ore cage, with sloping ore pocket and counterweight.
        cx=x+w-21 if ii%2==0 else x+14
        cy=(y0+17+ii*14)%110+22
        box(fd,cx-2,0,cx,cy+6,rail)
        ll(fd,[(cx+10,0),(cx+10,cy+46)],beam)
        pp(fd,[(cx-8,cy+4),(cx,cy-2),(cx+6,cy+4),(cx+7,cy+6),(cx-8,cy+6)],steel)
        box(fd,cx-8,cy+6,cx-6,cy+24,rail);box(fd,cx+5,cy+6,cx+7,cy+24,rail)
        pp(fd,[(cx-7,cy+19),(cx-2,cy+17),(cx+1,cy+20),(cx+4,cy+18),(cx+6,cy+23),
               (cx+4,cy+27),(cx-4,cy+27),(cx-8,cy+24)],steel)
        if detail:
            ll(fd,[(cx-4,cy+7),(cx-4,cy+19)],beam)
            ll(fd,[(cx+1,cy+7),(cx+1,cy+19)],beam)
            ll(fd,[(cx-7,cy+22),(cx+5,cy+22)],frost)
            box(fd,cx+9,cy+37,cx+12,cy+47,rail)
    return sky,ridge,far
def ducts(variant,detail):
    """顶冰、包铁送风总管及回风轮。检修段泄下的冷凝水在电缆最低处冻结。"""
    from math import sin,cos,pi
    from random import Random
    import numpy as np
    from PIL import Image,ImageDraw
    rng=Random(641730)
    im=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(im)
    def col(v,h=299,c=.034):
        return C(v-(.048 if variant=='mid' else 0),c,h)
    def ramp(vals,h0=276,h1=315,c=.033):
        return [col(v,h0+(h1-h0)*i/(len(vals)-1),c) for i,v in enumerate(vals)]
    ice=ramp((.43,.507,.583,.639,.699,.749,.796,.835,.869),280,320,.033)
    metal=ramp((.25,.308,.379,.446,.506,.574,.635,.703,.764),282,309,.031)
    glaze=ramp((.49,.586,.656,.721,.779,.834,.883),269,300,.035)
    def poly(pts,c):
        d.polygon([(round(x),round(y)) for x,y in pts],fill=c)
    def line(pts,c,w=1):
        d.line([(round(x),round(y)) for x,y in pts],fill=c,width=w)
    def oval(x,y,a,b,c):
        d.ellipse((round(x-a),round(y-b),round(x+a),round(y+b)),fill=c)
    wave=lambda x,k:sin((x%W)*2*pi/W*k)
    def edge(x):
        return 16+5*wave(x,4)+3.2*wave(x,13)+3.4*wave(x,23)+1.3*wave(x,41)
    def pipe(x):
        return 30+6*wave(x,3)-2.7*wave(x,7)+.9*wave(x,17)
    def cable(a,b,dep,offset,z):
        return [(x,pipe(x)+offset+dep*4*t*(1-t)+z*t+1.2*sin(pi*3*t))
                for x in range(a,b+1) for t in [(x-a)/(b-a)]]
    # The ice plate sits behind the fittings. It never clears the upper border.
    xs=np.arange(W)
    ribs=[(x,edge(x)) for x in range(-1,W+1)]
    poly([(-1,-1),(W+1,-1)]+ribs[::-1],ice[4])
    for k,z in [(2,0),(4,-2),(6,-5)]:
        rr=[(x,edge(x)+z+1.4*wave(x+8*k,18)) for x in range(-1,W+1)]
        poly([(-1,-1),(W+1,-1)]+rr[::-1],ice[k])
    for k in range(51 if detail else 19):
        x=rng.randrange(4,W-40); y=edge(x)-rng.randint(6,14)
        w=rng.randrange(11,56);h=rng.randrange(2,6)
        poly([(x,y),(x+w*.3,y-h),(x+w*.68,y-h),(x+w,y-h-3),
              (x+w*.70,y-1),(x+w*.25,y+1)],ice[5 if k%3 else 7])
        if detail and k%4==0:
            line([(x+w*.5,y-1),(x+w*.38,y+1),(x+w*.32,y+5),(x+w*.20,y+8)],ice[3])
    # Run cables behind the duct. Each loop returns into a clamp, paired cables hang at a different sag.
    anchors=[-19,111,282,439,582,798,933,1114,1287,1422,1587,1750,1901,2031]
    for j,(a,b) in enumerate(zip(anchors,anchors[1:])):
        dep=(23,34,15,27,19,10,31,22,26,15,35,17,23)[j]
        path=cable(a,b,dep,7,1); braid=cable(a,b,dep*.69,7,-2)
        line(path,metal[1],3);line(braid,metal[2],2)
        if detail:
            e=int(len(path)*.83);s=int(len(path)*.57)
            line([(x,y-1) for x,y in path[s:e]],glaze[3],2)
            line(braid[len(path)//5:len(path)//3],metal[5])
        if detail:
            # 围着缆线底部结冻。来风面仍露出粗黑护套，冰壳的厚度向最低点聚集。
            jj=j%12; n=len(path)
            hinge=max(range(int(n*.24),int(n*.77)),key=lambda i:path[i][1])
            span=(19,26,37,18,17,16,28,14,31,21,25,16)[jj]
            lo=max(1,hinge-span);hi=min(n-2,hinge+span//2)
            body=path[lo:hi]
            th=(5,4,7,4,5,2,4,3,5,3,4,2)[jj]
            def sect(i):
                t=i/max(1,len(body)-1);return max(0,1-abs(t-.61)/(.61 if t<.61 else .39))**.63
            top=[(x,y-(1.5+.7*sin(i*.41))*sect(i)) for i,(x,y) in enumerate(body)]
            toe=[(x,y+(1+.29*cos(.29*i))*th*sect(i)) for i,(x,y) in enumerate(body)]
            poly(top+toe[::-1],glaze[2])
            poly(top+[(x,y+2.1*sect(i)) for i,(x,y) in enumerate(body)][::-1],glaze[4])
            line(top[len(top)//4:2*len(top)//3],glaze[5])
            dims=([(0.43,2,5),(0.68,4.5,16),(.78,2,9)] if jj in (0,2,6,8) else
                  [(0.31,2.5,9),(.59,3,6)] if jj in (3,7,10) else [(0.6,2.2,5)])
            for t,wd,hh in dims:
                if jj==2:hh+=4
                x,y=toe[min(len(toe)-1,round(t*len(toe)))]
                poly([(x-wd,y-2),(x+wd*.72,y-2),(x+.34*wd,y+hh*.50),
                      (x-.75,y+hh),(x-1.6,y+hh*.83),(x-wd,y+hh*.29)],glaze[2])
                poly([(x+wd*.12,y-2),(x+wd*.72,y-2),(x+wd*.33,y+hh*.48),
                      (x-.75,y+hh-1),(x-.60,y+hh*.39)],glaze[4])
        elif j%3!=1:
            n=int(len(path)*.6);x,y=path[n]
            poly([(x-3,y),(x+2,y),(x,y+8)],glaze[3])
    # Suspension irons actually bite the upper ice and run to the air main.
    for j,a in enumerate([12,111,245,317,438,582,726,800,935,1062,1114,1287,1422,1587,1684,1750,1872]):
        y=pipe(a)
        poly([(a-5,4),(a+4,2),(a+3,y-5),(a-2,y-3)],metal[3])
        poly([(a+1,3),(a+4,2),(a+3,y-7),(a+1,y-7)],metal[5])
        line([(a+1,7),(a+3,7)],metal[2],2)
    # Round main. Changes in radius and in the direction of the stamped casing are kept quiet.
    def tube(x):
        return 10.7+1.6*wave(x,3)+.75*wave(x,11)
    f=np.array([pipe(x) for x in xs]);r=np.array([tube(x) for x in xs])
    # Flat bands in one continuous tube, with a thin downward-facing, almost violet reflection.
    for x in range(W):
        y=f[x]; z=r[x]
        for a,b,k in [(-1,-.81,4),(-.81,-.56,6),(-.56,-.17,5),(-.17,.24,4),(.24,.58,3),(.58,.82,2),(.82,1,1)]:
            d.line([(x,round(y+z*a)),(x,round(y+z*b))],fill=metal[k])
    # Sheet-metal mating collars alternate with a much broader patched boot. Their profiles bow on the cylinder.
    for j,x in enumerate([25,81,142,213,287,353,406,474,557,621,715,803,888,956,1022,1081,1177,1242,1325,1396,1469,1539,1610,1699,1785,1856]):
        y,r=pipe(x),tube(x);w=5 if j%5 else 9
        poly([(x-3,y-r),(x+w-1,y-r-2),(x+w+2,y-r*.32),(x+w+2,y+r*.43),
              (x+w-1,y+r+2),(x-2,y+r+1),(x+1,y+r*.45),(x+1,y-r*.40)],metal[2])
        poly([(x-2,y-r-1),(x+w-1,y-r-2),(x+w,y-r*.71),(x,y-r*.50)],metal[7])
        poly([(x,y-r*.51),(x+w,y-r*.71),(x+w+1,y+r*.14),(x+1,y+r*.21)],metal[5])
        if detail:
            line([(x+w+1,y+r*.2),(x+w,y+r*.6),(x+w-2,y+r*.88)],metal[4])
            line([(x+2,y-r*.36),(x+3,y-r*.36)],metal[3])
    def ice_patch(x,y,wide,h):
        p=[(x,y),(x+wide*.22,y-2),(x+wide*.34,y-2.2),(x+wide*.49,y-1.1),
           (x+wide*.64,y-1.9),(x+wide,y-1),(x+wide*.85,y+1),(x+wide*.67,y+h*.37),
           (x+wide*.62,y+h*.34),(x+wide*.58,y+h*.81),(x+wide*.54,y+h),
           (x+wide*.49,y+h*.31),(x+wide*.32,y+h*.42),(x+wide*.24,y+2)]
        poly(p,glaze[3])
        if detail:
            poly(p[:7]+[(x+wide*.61,y+1),(x+wide*.31,y+.5)],glaze[5])
            line([(x+wide*.56,y+2),(x+wide*.54,y+h*.7)],glaze[4])
    for x,w,dep in [(57,23,7),(178,48,8),(346,31,6),(533,57,12),(761,27,5),(976,50,7),
                    (1205,58,13),(1470,32,5),(1667,34,7),(1822,38,11)]:
        ice_patch(x,pipe(x)-tube(x)*.71,w,dep)
    def intake(cx,cy,rx,ry,angle):
        # Bolt-on scroll housing is a pear-shaped pressing with a square discharge on the right.
        poly([(cx-rx-7,cy-ry*.33),(cx-rx*.7,cy-ry-4),(cx+rx*.22,cy-ry-6),
              (cx+rx*.71,cy-ry-3),(cx+rx+12,cy-ry-2),(cx+rx+18,cy-ry+3),
              (cx+rx+15,cy-ry+13),(cx+rx-1,cy-ry+14),(cx+rx+1,cy+4),
              (cx+rx*.59,cy+ry*.88),(cx+rx*.09,cy+ry+4),(cx-rx*.68,cy+ry+1),
              (cx-rx-5,cy+ry*.48)],metal[2])
        poly([(cx-rx-5,cy+2),(cx-rx*.77,cy-ry+2),(cx-rx*.41,cy-ry-3),
              (cx+rx*.48,cy-ry-4),(cx+rx+12,cy-ry-1),(cx+rx+15,cy-ry+4),
              (cx+rx*.51,cy-ry+4),(cx-rx*.6,cy+4)],metal[5])
        # Ring sections make it read as an open duct rather than a clockface.
        oval(cx,cy,rx,ry,metal[5]);oval(cx-.5,cy+.6,rx-2,ry-2,metal[1])
        oval(cx+1,cy+1,rx-4,ry-4,metal[0])
        for j in range(5):
            def polar(rad,ang):
                return cx+cos(ang)*rad*(rx-5),cy+sin(ang)*rad*(ry-5)
            t=angle+j*2*pi/5
            p=[polar(.17,t),polar(.59,t+.06),polar(.91,t+.36),polar(.95,t+.61),
               polar(.87,t+.78),polar(.59,t+.62),polar(.35,t+.43),polar(.15,t+.35)]
            poly(p,metal[3 if j%3 else 4])
            if detail:poly(p[:5]+[polar(.82,t+.5),polar(.51,t+.29)],metal[5 if j in (1,3) else 4])
        oval(cx,cy,rx*.20,ry*.20,metal[2]);oval(cx+.6,cy-.8,rx*.12,ry*.12,metal[5])
        if detail:
            for t in [.25,1.48,2.66,3.76,5.02]:
                x,y=cx+rx*.955*cos(t),cy+ry*.955*sin(t)
                d.point((round(x),round(y)),fill=metal[7])
        if detail:
            # 铰接半罩偏在左侧，机轴由右下方轴承座托住。不能把护罩画成遮满叶轮的格子。
            big=cx in (95,1578)
            bx=cx+(2 if big else -3);by=cy+(1 if big else 2)
            def xy(p):
                return [(cx+u*rx,cy+v*ry) for u,v in p]
            if big:
                # 外挡条下沉处有一条背光面，两端逐渐变宽，嵌回铸铁圈。
                guard=xy([(-.89,-.54),(-.69,-.55),(-.44,-.29),(-.33,.06),
                          (-.39,.28),(-.60,.57),(-.65,.73),(-.83,.54),(-.57,.22),(-.51,.02),(-.63,-.22)])
                poly([(x+1,y+2) for x,y in guard],metal[1]); poly(guard,metal[4])
                line(guard[:4],metal[6],1)
                brace=xy([(.00,.02),(.17,.12),(.67,.48),(.86,.52),(.80,.65),(.62,.58),(.09,.20)])
                poly(brace,metal[4]);line(brace[1:4],metal[6])
            else:
                # 小型排风机采用上下扁轴承带，进气口只有两面护板。
                for xx in (-.49,.47):
                    v=xy([(xx-.05,-.85),(xx+.03,-.83),(xx+.22,-.50),
                          (xx+.27,.42),(xx+.12,.8),(xx+.02,.77),(xx+.15,.38),(xx+.11,-.44)])
                    poly(v,metal[3]);line(v[1:4],metal[6])
            # 轴盖受光从上方偏右擦过，轴心的柱销偏一侧；圆盘的平面稍向左下沉。
            oval(bx,by,rx*.235,ry*.255,metal[1]);oval(bx+.4,by-.7,rx*.20,ry*.20,metal[4])
            poly([(bx-3,by-2),(bx,by-4),(bx+3,by-2),(bx+4,by),(bx+1,by-1),(bx-1,by)],metal[6])
            oval(bx-1,by+1,1.6,1.55,metal[2])
            # 外侧检修锁仍搭在管嘴上，折边积霜。纵短圆柱是铰链，不是第二只轮子。
            sx=cx+rx*.91;sy=cy-ry*.48
            poly([(sx-1,sy-4),(sx+7,sy-6),(sx+9,sy-3),(sx+7,sy+4),
                  (sx+2,sy+5),(sx,sy+2)],metal[2])
            line([(sx+2,sy-6),(sx+6,sy-7),(sx+7,sy-4),(sx+5,sy)],metal[6],2)
            poly([(sx+2,sy-1),(sx+8,sy-3),(sx+6,sy+3),(sx+3,sy+3)],metal[4])
            poly([(sx+4,sy-2),(sx+9,sy-3),(sx+8,sy-1),(sx+7,sy+4),(sx+6,sy+1)],glaze[4])
            if big:
                poly(xy([(-1.18,.13),(-1.04,.07),(-.97,.34),(-1.07,.48),(-1.16,.39)]),metal[4])
                line(xy([(-1.17,.1),(-1.08,.07),(-1.05,.27)]),metal[6])
        ice_patch(cx-rx*.76,cy-ry*.77,rx*.99,ry*.54)
    # An elbow feeds the face-on turbine. Other openings differ in mouth size and type.
    for cx,cy,rx,ry,t in [(95,53,27,23,-.8),(646,54,23,20,1.2),(1190,54,15,14,.27),(1578,49,28,21,-1.9)]:
        yy=pipe(cx+24)
        poly([(cx+11,cy-ry+1),(cx+13,yy-9),(cx+33,yy-9),(cx+40,yy+5),
              (cx+24,yy+8),(cx+21,cy-ry+11)],metal[3])
        intake(cx,cy,rx,ry,t)
    # Field-repaired insulated coupling; a mineral bloom partly buries the original clamp.
    for j,x in enumerate([328,859,1354,1790]):
        y=pipe(x); ww=32 if j%2==0 else 24; h=tube(x)
        poly([(x,y-h+1),(x+ww-3,y-h),(x+ww+2,y-h*.3),(x+ww,y+h*.55),
              (x+ww-4,y+h),(x+2,y+h-1),(x-2,y+h*.2)],metal[4])
        for k in (3,ww-6):
            line([(x+k,y-h),(x+k+4,y-h*.22),(x+k+4,y+h*.35),(x+k+1,y+h)],metal[2],2)
        if detail:
            poly([(x+8,y-h*.69),(x+ww-7,y-h*.55),(x+ww-5,y-h*.27),(x+12,y-h*.29)],metal[6])
    return im

def homes(variant,detail):
    """依山势凿出的矿工住舱。窑口按各处基岩单独开凿，走道借用从矿井拆来的钢梁。"""
    from PIL import Image, ImageDraw
    from random import Random
    from math import sin,cos,pi
    import numpy as np
    im=Image.new("RGBA",(1920,270))
    q=0 if variant=="bright" else -.062
    def k(v,h=305,c=.033):
        return C(max(.09,min(.94,v+q)),c,h)
    # 日光在冰背后散开；金属和凿口往冷紫走，布衣吸光。
    ice=[k(v,284+44*i/9,.031+(.007 if i<4 else 0)) for i,v in enumerate((.335,.40,.456,.50,.548,.591,.632,.685,.742,.801))]
    steel=[k(v,282+i*4,.033) for i,v in enumerate((.268,.322,.397,.451,.512,.573,.638,.708))]
    frost=[k(v,283+i*8,.025) for i,v in enumerate((.57,.64,.708,.775,.833))]
    cloth=[k(v,296+3*i,.04) for i,v in enumerate((.255,.307,.366,.435,.489,.56,.619))]
    warm=[C(v,c,h) for v,c,h in ((.404,.047,57),(.56,.073,63),(.72,.098,77),(.837,.077,84))]
    def fp(d,pts,c):d.polygon([(round(x),round(y)) for x,y in pts],fill=c)
    def ln(d,pts,c,w=1):d.line([(round(x),round(y)) for x,y in pts],fill=c,width=w)
    def re(d,x,y,w,h,c):d.rectangle((int(x),int(y),int(x+w-1),int(y+h-1)),fill=c)
    def coat(d,x,y,ht,seed,light):
        r=Random(seed); t=ht/29.; lean=r.randrange(-2,3)
        def p(z):return [(x+round((a+lean*b/27)*t),y+round(b*t)) for a,b in z]
        tone=cloth if not light else [steel[1],steel[2],steel[3],steel[4],ice[5],ice[6],ice[7]]
        # 挂点、折下来的兜帽、露出内里的下摆，以及没有填充的两只袖子。
        ln(d,p([(0,-4),(0,-1),(-3,1)]),steel[0])
        fp(d,p([(-3,0),(2,-1),(5,2),(7,3),(8,7),(10,16),(8,18),(5,15),(5,21),(7,26),(3,27),(0,26),(-2,28),(-7,26),(-5,17),(-7,15),(-9,17),(-11,16),(-8,6),(-7,3)]),tone[1])
        fp(d,p([(-2,0),(2,0),(4,3),(2,6),(-1,7),(-4,4)]),tone[5])
        fp(d,p([(-5,4),(-2,7),(0,7),(-2,16),(-2,24),(-6,25),(-5,18),(-5,13),(-7,15),(-7,11)]),tone[3])
        fp(d,p([(1,6),(4,4),(6,5),(6,10),(8,15),(6,14),(4,11),(3,17),(5,24),(2,25),(0,20)]),tone[4])
        if detail:
            ln(d,p([(3,8),(2,14),(3,18)]),tone[5])
            fp(d,p([(-6,11),(-3,12),(-3,15),(-5,15)]),tone[5])
            ln(d,p([(-4,22),(-2,21),(-1,23)]),tone[0])
    def lamp(d,x,y):
        ln(d,[(x+4,y-7),(x+2,y-8),(x-1,y-7),(x-1,y)],steel[1],2)
        fp(d,[(x-4,y+1),(x-3,y-1),(x+1,y-2),(x+4,y+1),(x+3,y+4),(x+1,y+6),(x-3,y+5)],steel[0])
        fp(d,[(x-2,y+1),(x+2,y+1),(x+2,y+4),(x,y+5),(x-2,y+4)],warm[1])
        re(d,x-1,y+1,2,3,warm[3]);re(d,x+1,y+2,1,2,warm[2])
        ln(d,[(x-3,y+1),(x-1,y),(x+2,y)],steel[5])
    def sign(d,x,y,kind):
        # 以矿晶和一双托矿的掌形作为公司印记。粮票是打孔的图形小票，无语言依赖。
        if kind==0:
            fp(d,[(x,y+1),(x+18,y),(x+18,y+18),(x+14,y+19),(x,y+17)],steel[2])
            fp(d,[(x+2,y+2),(x+16,y+1),(x+16,y+16),(x+13,y+17),(x+2,y+16)],ice[7])
            fp(d,[(x+9,y+3),(x+12,y+6),(x+8,y+10),(x+6,y+7)],steel[3])
            fp(d,[(x+3,y+8),(x+8,y+11),(x+15,y+6),(x+14,y+10),(x+9,y+14),(x+5,y+13)],steel[2])
        else:
            fp(d,[(x,y),(x+17,y),(x+16,y+15),(x+13,y+13),(x+9,y+16),(x,y+15)],ice[8])
            re(d,x+2,y+2,4,4,steel[4]);ln(d,[(x+8,y+3),(x+13,y+3)],steel[3])
            re(d,x+2,y+8,9,2,steel[4]);re(d,x+1,y+11,6,1,steel[5])
            re(d,x+12,y+9,3,4,ice[6]);re(d,x+2,y,2,1,steel[2])
    def bay(d,cx,fy,w,hh,seed,kind,lit):
        cutaway=bool(detail and kind==2 and seed==93)
        if cutaway:
            w+=25;hh+=2
        r=Random(seed); x=cx-w//2; y=fy-hh; s=r.randint(1,4)
        hole=[(x-4,fy),(x-4,y+17),(x-2,y+11),(x+4,y+4),(x+10,y+1),(x+w-9,y-1),(x+w-3,y+3),(x+w+2,y+12),(x+w+3,fy)]
        rim=[(x-9,fy+2),(x-8,y+18),(x-6,y+10),(x+1,y+1),(x+8,y-4),(x+w-11,y-6),(x+w,y-2),(x+w+5,y+6),(x+w+8,y+17),(x+w+6,fy+2)]
        if kind==1:
            # 这户的窑顶塌过。工人削平凿口，横架一根回收的坑木，门扇只装进右侧半扇。
            rim=[(x-9,fy+2),(x-7,y+11),(x-3,y-5),(x+4,y-6),(x+w-3,y-8),
                 (x+w+4,y-6),(x+w+7,y+7),(x+w+6,fy+2)]
            hole=[(x-4,fy),(x-3,y+8),(x,y-1),(x+w-3,y-3),(x+w+1,y+4),(x+w+2,fy)]
        fp(d,rim,ice[3]); fp(d,hole,ice[0])
        fp(d,[(x-3,y+17),(x+2,y+9),(x+8,y+5),(x+5,y+12),(x+2,y+18),(x+2,fy-2),(x-4,fy)],ice[5])
        fp(d,[(x+w-4,y+7),(x+w+1,y+12),(x+w+3,fy),(x+w-3,fy-2)],steel[1])
        fp(d,[(x+1,y+14),(x+7,y+4),(x+12,y+2),(x+w-8,y+1),(x+w-4,y+6),(x+10,y+7)],steel[2])
        fp(d,[(x+2,y+15),(x+8,y+8),(x+w-8,y+6),(x+w-3,y+12),(x+w-2,fy-1),(x+2,fy-1)],steel[0])
        # 家家入口不同。有一户门扇半掩，可以看到矮床和折过的毯子。
        if cutaway:
            # 抽掉一道回收门板露出半间屋：空床贴着冰壁，床外仅够放一盏灯和一只杯。
            def F(pt,c):fp(d,[(x+a,fy+b) for a,b in pt],c)
            def T(pt,c,wide=1):ln(d,[(x+a,fy+b) for a,b in pt],c,wide)
            def R(a,b,ww,hh,c):re(d,x+a,fy+b,ww,hh,c)
            reflected=C(.415+q,.038,356); spill=C(.482+q,.051,30)
            F([(4,-35),(9,-42),(27,-45),(41,-42),(46,-37),(47,-9),(5,-7)],steel[2])
            F([(5,-30),(9,-36),(12,-37),(13,-16),(11,-10),(6,-9)],steel[1])
            F([(9,-41),(23,-44),(42,-42),(43,-38),(29,-38),(18,-35),(10,-36)],steel[1])
            F([(31,-21),(38,-28),(43,-25),(46,-18),(46,-9),(29,-8)],reflected)
            F([(37,-17),(40,-22),(43,-20),(46,-15),(44,-10),(33,-9)],spill)
            # 冷面的墙柜板只留一道磨亮的托条。
            R(12,-35,18,2,steel[3]);R(13,-33,2,2,steel[1]);R(27,-33,2,2,steel[1])
            F([(15,-36),(15,-39),(18,-40),(20,-38),(21,-36)],steel[4])
            # 床柱脚落到室内地坪。薄褥压住床板，补过的毯子翻出背面。
            F([(4,-7),(18,-9),(38,-9),(48,-7),(53,-3),(6,-3)],steel[3])
            T([(7,-26),(7,-7)],steel[4],2)
            F([(8,-16),(31,-17),(35,-15),(34,-12),(8,-12)],steel[1])
            R(9,-12,2,5,steel[4]);R(31,-12,3,6,steel[2])
            F([(8,-20),(13,-22),(23,-20),(34,-20),(36,-17),(33,-15),(8,-15)],cloth[5])
            F([(8,-21),(9,-24),(12,-25),(17,-24),(18,-22),(16,-21),(12,-20)],ice[7])
            F([(17,-21),(22,-23),(28,-21),(33,-22),(36,-20),(35,-15),(32,-14),
               (29,-16),(25,-14),(19,-14),(18,-16)],cloth[3])
            F([(18,-21),(22,-22),(26,-21),(23,-19),(22,-16),(19,-15)],cloth[5])
            F([(26,-19),(30,-20),(32,-17),(29,-15),(26,-16)],ice[6])
            T([(27,-18),(30,-19)],ice[7])
            T([(9,-15),(15,-16),(19,-15)],steel[4])
            # 独立矿灯：金属提梁、火芯、双底座和门槛上的小片反光。
            F([(33,-7),(38,-9),(43,-9),(47,-7),(41,-6),(35,-6)],C(.503+q,.055,50))
            T([(36,-12),(36,-16),(38,-18),(40,-17),(40,-13)],steel[4])
            R(35,-13,7,2,steel[1]);R(36,-11,5,4,warm[1]);R(37,-11,2,3,warm[3]);R(40,-10,1,3,warm[2]);R(35,-7,7,2,steel[1])
            # 搪瓷杯挂在床头钉上，杯口亮、杯底暗，杯耳透出墙色。
            R(6,-32,1,3,steel[4]);R(7,-30,5,1,ice[8]);R(7,-29,5,4,ice[6]);R(8,-25,3,1,steel[3])
            T([(12,-29),(14,-29),(14,-27),(12,-26)],ice[6])
            # 向右拉开的门板很薄，只在开口投下一条冷影。
            F([(48,-39),(w-4,-40),(w-3,-5),(48,-5),(46,-11)],steel[3])
            T([(49,-35),(49,-12)],steel[5]);R(47,-19,2,3,steel[1])
        elif kind==2:
            re(d,x+5,fy-14,w-12,3,steel[3]);re(d,x+6,fy-11,2,9,steel[2])
            fp(d,[(x+8,fy-16),(x+16,fy-17),(x+22,fy-14),(x+24,fy-12),(x+7,fy-13)],cloth[3])
            fp(d,[(x+w-11,y+8),(x+w-5,y+10),(x+w-4,fy-2),(x+w-12,fy-4)],steel[3])
        else:
            left=x+4+(3 if kind==1 else 0)
            pane=[(left,fy-3),(left,y+15),(left+4,y+9),(x+w-8,y+7),(x+w-5,y+10),(x+w-5,fy-3)]
            fp(d,pane,steel[2+int(kind==1)])
            fp(d,[(left+1,y+15),(left+5,y+10),(x+w-9,y+8),(x+w-8,y+12),(left+5,y+15)],steel[4])
            ln(d,[(left+3,y+18),(left+3,fy-5)],steel[1])
            if hh>=35 and w>=22:
                re(d,left+6,y+13,max(4,w//3),7,steel[1])
                re(d,left+7,y+14,max(3,w//3-2),4,steel[3]);re(d,left+7,y+14,3,2,steel[5])
                if detail:
                    ln(d,[(left+5,fy-11),(left+11,fy-14),(left+16,fy-13)],steel[4])
                    re(d,x+w-12,fy-15,4,2,steel[6]);re(d,left+2,fy-8,3,2,steel[1])
        # 磨圆的冰槛和门楣上内亮外暗的凿痕。
        fp(d,[(x-8,fy+1),(x+4,fy-3),(x+w-4,fy-3),(x+w+6,fy),(x+w+4,fy+3),(x-7,fy+4)],ice[2])
        fp(d,[(x-7,fy),(x+3,fy-3),(x+w-5,fy-3),(x+w,fy-1),(x+4,fy)],ice[7])
        ln(d,[(x+4,y+1),(x+10,y-3),(x+w-10,y-5),(x+w-4,y-3)],ice[7],2)
        if kind==1:
            fp(d,[(x-5,y-3),(x+3,y-5),(x+w-3,y-7),(x+w+3,y-5),(x+w+2,y),(x+4,y+2),(x-5,y+3)],steel[2])
            fp(d,[(x-4,y-3),(x+3,y-5),(x+w-3,y-7),(x+w+1,y-6),(x+w-5,y-4),(x+4,y-2)],ice[6])
            ln(d,[(x+2,y+4),(x+3,y+11),(x+1,y+16)],steel[1],2)
            re(d,x+w-5,y-3,2,2,steel[5])
        if lit:
            # 灯笼只照得到门内侧切面、半块冰檐和脚边。用低彩度的灰粉过渡，不铺圆晕。
            lx=x+w+4;ly=y+13
            ember0=C(.522+q,.036,357);ember1=C(.591+q,.045,30);ember2=C(.65+q,.057,51)
            fp(d,[(lx-6,ly-4),(lx+3,ly-6),(lx+7,ly-3),(lx+9,ly+2),(lx+6,ly+10),
                  (lx+9,ly+17),(lx+5,ly+20),(lx+1,ly+12),(lx-2,ly+10),(lx-4,ly+4)],ember0)
            fp(d,[(lx-3,ly-2),(lx+1,ly-4),(lx+4,ly-3),(lx+6,ly+1),(lx+4,ly+7),
                  (lx+1,ly+10),(lx-1,ly+5)],ember1)
            fp(d,[(lx-7,ly+4),(lx-4,ly+2),(lx-4,ly+10),(lx-6,ly+17),(lx-7,ly+18)],ember1)
            fp(d,[(lx-6,ly+3),(lx-4,ly+2),(lx-5,ly+9),(lx-6,ly+11)],ember2)
            fp(d,[(lx-14,fy-1),(lx-9,fy-3),(lx-4,fy-3),(lx-1,fy-2),(lx-6,fy-1)],ember0)
            lamp(d,lx,ly)
    def window(d,x,y,w,h,seed):
        rng=Random(seed)
        fp(d,[(x-3,y+h),(x-2,y+4),(x+2,y-1),(x+w-3,y-2),(x+w,y),(x+w+2,y+h)],ice[3])
        fp(d,[(x,y+h-2),(x,y+4),(x+3,y+1),(x+w-1,y),(x+w-1,y+h-2)],steel[1])
        fp(d,[(x+2,y+5),(x+4,y+3),(x+w-3,y+2),(x+w-3,y+h-2),(x+2,y+h-2)],steel[3])
        fp(d,[(x+w*.5,y+3),(x+w-4,y+2),(x+w-3,y+5),(x+w*.66,y+h-3),(x+w*.44,y+h-2)],ice[6])
        re(d,x+w//2,y+2,2,h-2,steel[2]);ln(d,[(x-2,y+h),(x+3,y+h-1),(x+w,y+h-1)],ice[8],2)
    def landing(d,a,b,y):
        fp(d,[(a-3,y),(a+10,y-1),(b-3,y-1),(b+2,y+1),(b-2,y+6),(a+2,y+6)],steel[2])
        ln(d,[(a+1,y),(a+12,y-1),(b-4,y-1)],ice[7],2)
        for x in (a+9,b-7):
            fp(d,[(x-2,y+5),(x+3,y+5),(x+2,y+16),(x-1,y+19)],steel[2])
            ln(d,[(x+2,y+12),(x+8,y+6)],steel[3],2)
    def stairs(d,x,y,n,sgn):
        pts=[(x,y)]
        for i in range(n):
            xx=x+sgn*6*(i+1); yy=y+i*4;pts += [(xx,yy),(xx,yy+4)]
        fp(d,pts+[(xx,yy+10),(x,y+8)],steel[2])
        for i in range(n):
            xx=x+sgn*6*i; yy=y+i*4
            ln(d,[(xx,yy),(xx+sgn*5,yy)],ice[7 if i%4 else 6])
        for j in (0,n//2,n):
            xx=x+sgn*6*j;yy=y+j*4;ln(d,[(xx,yy-11),(xx,yy+1)],steel[3],2)
        ln(d,[(x,y-11),(x+sgn*n*6,y+n*4-11)],steel[4],2)
    clusters=[(13,147,79,0),(253,211,65,1),(535,174,93,2),(793,149,57,3),(1049,200,83,4),(1338,166,65,5),(1571,193,96,6),(1818,83,98,7)]
    for xx,ww,top,idx in clusters:
        rng=Random(17590+idx*169);x0=xx-14;x1=xx+ww+22
        obj=Image.new('RGBA',(x1-x0,270));d=ImageDraw.Draw(obj)
        a=14; w=ww
        knots=[(-.05,199),(-.028,183),(-.015,169),(.024,150),(.031,132),(.065,122),(.083,106),(.13,102),(.148,88),
               (.22,85),(.26,77),(.30,75),(.35,66),(.43,64),(.47,60),(.55,62),(.58,67),(.64,69),(.69,73),(.72,81),
               (.80,82),(.85,92),(.88,108),(.925,112),(.94,132),(.97,139),(1.01,164),(1.03,192),(1.07,216)]
        surf=[(a+u*w,top+(v-60)*(215-top)/156+rng.randrange(-4,5)) for u,v in knots]
        # 每个住区来自不同一截冰壁，断裂和交叠决定切开的断面，避免整齐的拱顶外形。
        if idx%3==1:
            surf=[(x,y-(14 if x>a+w*.71 else 0)+int(11*max(0,1-abs(x-(a+w*.42))/(w*.23)))) for x,y in surf]
        elif idx%3==0:
            surf=[(x,y-13*max(0,1-abs(x-(a+w*.21))/(w*.19))+7*max(0,1-abs(x-(a+w*.59))/(w*.27))) for x,y in surf]
        else:
            surf=[(x,y-16*max(0,1-abs(x-(a+w*.81))/(w*.19))+5*sin(x*.063)) for x,y in surf]
        shape=surf+[(a+w*1.07,270),(a-w*.05,270)]
        fp(d,shape,ice[5]);mask=obj.getchannel('A').copy()
        # 大块乳白的冰顺着上方风口向右上斜。凿去外壳后露出带灰的颗粒层。
        rp=[(x,y+int(rng.uniform(5,13))) for x,y in surf]
        fp(d,surf+rp[::-1],ice[8])
        for j in range(22):
            ox=rng.uniform(-.10,1.04)*w+a;oy=rng.uniform(top,210);rw=rng.uniform(12,41);rh=rng.uniform(16,46)
            fp(d,[(ox,oy+rh),(ox+rw*.12,oy+rh*.5),(ox+rw*.60,oy+rh*.14),(ox+rw*.82,oy),(ox+rw,oy-3),(ox+rw*.80,oy+rh*.47),(ox+rw*.3,oy+rh*.91)],ice[rng.choice([4,5,6,6,7])])
        # 阴湿的壁脚与岩根逐级收进地面，保住一截净面。
        fp(d,[(a-10,185),(a+w*.17,202),(a+w*.43,196),(a+w*.56,202),(a+w*.72,198),(a+w+12,180),(a+w+16,270),(0,270)],ice[4])
        if detail:
            for j in range(16):
                sx=rng.uniform(a,a+w);sy=rng.uniform(top+7,191);lens=rng.randint(7,19)
                chain=[(sx,sy),(sx-2,sy+3),(sx-1,sy+6),(sx-5,sy+lens)]
                ln(d,chain,ice[4]);ln(d,[(x+1,y) for x,y in chain[:2]],ice[7])
        if detail:
            # 岩壁截面透出的乳状冰眼、矿层和车凿留下的扇形刀口，都顺着岩性而走。
            for kx in range(7):
                ox=rng.uniform(a+7,a+w-20);oy=rng.uniform(top+8,184)
                if not mask.getpixel((min(mask.width-1,max(0,int(ox))),round(oy))):continue
                lw=rng.randint(6,16);hh=rng.randint(3,9)
                fp(d,[(ox,oy+hh),(ox+2,oy+3),(ox+lw-5,oy+1),(ox+lw,oy-1),(ox+lw-3,oy+3),(ox+4,oy+hh)],ice[6])
                ln(d,[(ox+3,oy+3),(ox+lw-5,oy+1),(ox+lw-1,oy)],ice[7])
            for kx in range(3):
                ox=rng.uniform(a,a+w);oy=rng.uniform(top+14,176)
                ln(d,[(ox-4,oy+7),(ox+3,oy+4),(ox+10,oy+3),(ox+16,oy),(ox+24,oy-1)],ice[4],2)
        obj.putalpha(mask)
        # 按岩块的实际长度分配门窗。上廊和下廊从来不在同一水平线上。
        if ww>=110:
            upper=top+61;lower=206-(idx%3)*4
            bay(d,a+int(w*.46),upper,22+idx%4,35+idx%5,idx,idx%3,False)
            window(d,a+int(w*.61),upper-27,17,13,idx)
            landing(d,a+int(w*.26),a+int(w*.81),upper+2)
            bay(d,a+int(w*.25),lower,27+(idx%2)*4,47+(idx%3)*2,idx+92,(idx+1)%3,idx%2==0)
            if w>157:
                bay(d,a+int(w*.74),lower-5,w//7,46+(idx%3)*2,idx+15,idx%3,idx%2==1)
            else: window(d,a+int(w*.71),lower-37,20,16,idx+3)
            if detail:
                # 门楣上的补缀挡风板。铆钉只在受力角落出现，板片倾斜程度各不相同。
                px=a+int(w*.25)-(28+(idx%2)*4)//2-4; py=lower-(47+(idx%3)*2)-4
                if idx%3!=1:
                    fp(d,[(px-5,py+2),(px+4,py-4),(px+16,py-5),(px+24,py-6),(px+38,py-5),(px+39,py-2),(px+30,py),(px+14,py-1),(px+3,py+2)],steel[2])
                    fp(d,[(px-2,py),(px+4,py-4),(px+24,py-6),(px+33,py-5),(px+26,py-3),(px+9,py-2)],frost[1])
                    ln(d,[(px+1,py+2),(px+1,py+5),(px+4,py+7)],steel[3],2)
                # 回收的配电盒和一根用布包起来的电线，爬过凿口到门外的矿灯。
                bx=a+int(w*.13);by=lower-25
                if idx%2==0:
                    re(d,bx-3,by-3,8,10,steel[2]);re(d,bx-1,by-2,5,7,steel[4]);re(d,bx,by,3,2,steel[1])
                    ln(d,[(bx,by-3),(bx-1,py+8),(bx+2,py+4),(px+4,py+1)],steel[2],2)
            if idx in (1,3,5):
                stairs(d,a+int(w*.82),upper+2,min(8,(lower-upper)//4),1)
            elif idx in (0,2,6):stairs(d,a+int(w*.26),upper+2,min(8,(lower-upper)//4),-1)
            if idx in (0,1,2,3,5,6):
                sg=1 if idx in (1,3,5) else -1
                start=a+int(w*(.82 if sg==1 else .26));nst=min(8,(lower-upper)//4)
                ex=start+6*nst*sg;ey=upper+2+4*nst
                # 梯脚嵌进地面的维修支柱，梯底有一个可站的小平台。
                landing(d,ex-7,ex+8,ey+1)
                fp(d,[(ex-5,ey+5),(ex-1,ey+6),(ex+1,219),(ex-3,225)],steel[2])
                ln(d,[(ex+3,ey+6),(ex-3,ey+19)],steel[3],2)
                ln(d,[(ex-2,ey+8),(ex-1,219)],steel[4])
            cy=lower-42;cx=a+int(w*(.47 if idx!=4 else .5))
            ln(d,[(cx-8,cy-6),(cx+6,cy-3),(cx+22,cy-4),(cx+29,cy-7)],steel[2],1)
            re(d,cx-10,cy-8,3,3,steel[1]);re(d,cx+28,cy-9,3,3,steel[1])
            coat(d,cx+1,cy,26+idx%7,idx+110,idx%2)
            if w>=162:coat(d,cx+18,cy+1,20+(idx%4),idx+409,not idx%2)
            if detail and idx in (0,1,3,6):
                sx=a+int(w*.63)
                sign(d,sx,lower-21,0 if idx in (1,6) else 1)
            if detail and idx in (0,4,6):
                # 门口的小架子，一对靴子一只在上，一只塞在长凳下面。
                bx=a+int(w*.29);by=lower+4
                re(d,bx,by-5,18,3,steel[3]);re(d,bx+2,by-2,2,5,steel[2]);re(d,bx+15,by-2,2,5,steel[2])
                fp(d,[(bx+7,by-12),(bx+11,by-12),(bx+11,by-7),(bx+15,by-6),(bx+14,by-5),(bx+6,by-6)],cloth[1])
        else:
            bay(d,a+int(w*.53),205,26,48,idx,1,False)
            window(d,a+int(w*.28),top+43,20,13,idx)
        im.alpha_composite(obj,(x0,0))
    d=ImageDraw.Draw(im)
    # 贴近岩根的薄积冰连接所有住舱，中央的豁口留着，透出下一层矿井。
    u=[(x,222+round(2*sin(x*2*pi/320)+2*cos(x*2*pi/240))) for x in range(0,1921,3)]
    fp(d,u+[(1920,270),(0,270)],ice[4])
    for j in range(27):
        x=21+j*70+int(9*sin(j*3));y=225+round(2*sin(x*2*pi/320)+2*cos(x*2*pi/240))
        fp(d,[(x-12,y),(x-3,y-3),(x+3,y-2),(x+16,y-4),(x+24,y-3),(x+9,y+1),(x-5,y+1)],ice[6])
    return im

def frozen_roots(house):
    # 冰盖承重处和宅背连在一起，断口把远处的井道框在冰里。
    im=blank()
    for i,(x,w,lean) in enumerate([(44,63,26),(408,33,-22),(527,77,54),(898,52,-27),(1170,39,11),(1490,64,-40),(1800,35,19)]):
        obj=Image.new('RGBA',(w+126,253));d=ImageDraw.Draw(obj);r=Random(11180+i)
        ys=[-2,12,25,42,53,60,72,85,98,117,140,159,180,211,246]
        edges=[];edgesR=[]
        for j,y in enumerate(ys):
            z=y/242;center=56+w/2+lean*(z-.45)+6*sin(i*.6+z*6)
            span=w*(.37+.39*(1-z)**2+.062*sin(z*9+.6*i))
            edges.append((center-span+r.uniform(-3.8,3.8),y))
            edgesR.append((center+span+r.uniform(-3.8,3.8),y))
        cols=[C(.45+j*.047,.036,281+j*4) for j in range(10)]
        P(d,edges+edgesR[::-1],cols[3]);ma=obj.getchannel('A')
        def rib(frac):return [(a+(b-a)*(frac+.05*sin(j*.69+i)),y) for j,((a,y),(b,_)) in enumerate(zip(edges,edgesR))]
        for frac,cl in [(.18,4),(.48,5),(.63,6),(.78,7)]:P(d,rib(frac)+edgesR[::-1],cols[cl])
        for j in (2,5,7,10):
            a,b=edges[j];a2,b2=edgesR[j]
            P(d,[(a-3,b+6),(a+(a2-a)*.3,b+2),(a+(a2-a)*.67,b-2),(a2,b-8),(a2,b-5),(a+(a2-a)*.55,b+5),(a+8,b+7)],cols[6])
        obj.putalpha(ma);im.alpha_composite(obj,(round(x-w/2-54),0))
    im.alpha_composite(house);return im


def roadway(variant,detail):
    main=blank();front=blank();d=ImageDraw.Draw(main);f=ImageDraw.Draw(front)
    rng=Random(19227)
    ice=[S.col(i,raw=True) for i in (.30,.39,.51,.60,.685,.765,.825,.865)]
    metal=[C(l,.028,280+i*5) for i,l in enumerate((.22,.282,.345,.411,.478,.554,.619,.712))]
    # 擦得发亮的一层路冰盖在旧矿道上，底部剖面露出承梁、冻结的回水和嵌在冰里的片岩。
    for x in range(W):
        y=round(ground(x))
        h=round(5+1.3*sin(x*.038)+sin(x*.11))
        d.line((x,y,x,269),fill=ice[2])
        d.line((x,y,x,y+h),fill=ice[5])
        d.line((x,y,x,y+1),fill=ice[6])
        y2=y+round(13+2*sin(2*pi*x/W*15)+1.7*sin(2*pi*x/W*49))
        d.line((x,y+h+1,x,y2),fill=ice[4])
        d.line((x,y2+1,x,269),fill=ice[1])
    def face(x,y,points,colour):P(d,[(x+a,y+b) for a,b in points],colour)
    for j in range(155 if detail else 45):
        x=rng.randrange(W);y=round(ground(x))+rng.randrange(6,36);w=rng.randrange(8,49);sl=rng.choice([-1,1])
        tone=2 if y>244 else 4
        face(x,y,[(0,0),(w*.21,-1),(w*.41,-1),(w*.76,-4*sl),(w,-4*sl),(w*.66,1),(w*.25,2)],ice[tone+rng.choice([0,0,1])])
    # 每隔一段钢道露出冰面。局部凿掉的地基能看见斜撑和矿渣，仍有连续可行走的路面。
    for x,w in [(40,121),(521,102),(763,169),(1230,75),(1504,138),(1808,59)]:
        y=round(ground(x))+10
        face(x,y,[(0,7),(13,0),(31,-1),(63,2),(w-8,0),(w,5),(w-11,18),(w-46,24),(15,22)],metal[1])
        for q in range(10,w-13,26):
            face(x+q,y,[(0,18),(15,3),(20,2),(4,20)],metal[3])
        face(x,y,[(3,5),(18,1),(w-5,0),(w-7,3),(22,5)],metal[5])
    def stagewalk(x,w,h,steps):
        y=round(ground(x));t=y-h
        # 带磨损的钢板平台，踏步宽度和晨的一步相称。空隙保留侧视形状。
        for a in (x+7,x+w-10):
            d.rectangle((a,t+5,a+4,y),fill=metal[1])
            L(d,[(a+3,t+6),(a+3,y)],metal[3])
        L(d,[(x+10,y-3),(x+32,t+6),(x+w-10,t+6)],metal[2],3)
        P(d,[(x-2,t+1),(x+5,t-2),(x+w-2,t-1),(x+w+2,t),(x+w,t+6),(x+6,t+7)],metal[3])
        P(d,[(x,t),(x+14,t-3),(x+26,t-2),(x+w-4,t-2),(x+w+2,t),(x+w-8,t+2),(x+12,t+2)],ice[5])
        if detail:
            face(x,t,[(11,-1),(w*.34,-2),(w*.52,-1),(w*.45,1),(17,2)],metal[6])
            face(x,t,[(w*.56,1),(w*.68,0),(w*.81,1),(w*.74,3),(w*.53,3)],metal[4])
            face(x,t,[(w-15,2),(w-5,1),(w-4,5),(w-9,6),(w-15,5)],metal[5])
            d.point((x+w-7,t+3),fill=metal[1])
        for i in range(steps):
            a=x+w+i*12;b=t+round((i+1)*h/(steps+1));depth=4 if i else 5
            d.rectangle((a-1,b,a+13,b+depth),fill=metal[3])
            L(d,[(a-1,b),(a+13,b)],ice[5],2)
            L(d,[(a+6,b+depth),(a+15,min(y,b+12))],metal[2],3)
        L(d,[(x+w-2,t+6),(x+w+steps*12,y-1)],metal[2],3)
    for x,w,h,k in [(50,72,27,3),(362,74,36,3),(933,68,32,3),(1322,104,39,4),(1722,61,23,2)]: stagewalk(x,w,h,k)
    # 公司矿斗：磨钝的滚轮、铆接的有斜度的钢壳、两道压条。一斗矿已装箱送走。
    def cart(x,y,w,loaded):
        for a in (x+8,x+w-8):
            d.ellipse((a-4,y-7,a+4,y+1),fill=metal[0]);d.ellipse((a-2,y-5,a+2,y-1),fill=metal[3])
        P(d,[(x-2,y-23),(x+w+3,y-22),(x+w-4,y-6),(x+7,y-6)],metal[2])
        P(d,[(x-2,y-23),(x+w+3,y-22),(x+w,y-18),(x+1,y-18)],metal[5])
        P(d,[(x+5,y-17),(x+w-3,y-17),(x+w-7,y-10),(x+10,y-10)],metal[3])
        if detail and not loaded:
            face(x,y,[(-2,-23),(2,-25),(w*.32,-25),(w*.50,-22),(w*.67,-23),(w+2,-23),(w-1,-18),(4,-18)],metal[1])
            face(x,y,[(4,-22),(w*.34,-23),(w*.53,-20),(w-3,-22),(w-6,-19),(w*.45,-17),(7,-18)],metal[0])
            face(x,y,[(7,-17),(w*.48,-14),(w*.58,-12),(w-6,-15),(w-9,-10),(12,-10)],metal[2])
            L(d,[(x+w*.54,y-14),(x+w*.67,y-15),(x+w*.74,y-17)],metal[5])
        if loaded:
            for j in range(8):
                a=x+3+j*(w-8)/8;h=rng.randrange(4,12)
                face(a,y-23,[(0,1),(1,-h*.6),(5,-h),(10,-h*.45),(13,1)],ice[rng.choice([0,1,2])])
                face(a,y-23,[(1,-h*.6),(5,-h),(8,-h*.7),(6,-h*.5)],ice[4])
        for a in (x+7,x+w-9):
            face(a,y,[(0,-21),(3,-20),(5,-8),(3,-8)],metal[4])
        # 矿业标记是同一块钢板上镂出的断冠和矿晶。
        for i,h in enumerate((2,4,3)):d.rectangle((x+w//2-4+i*3,y-16-h,x+w//2-3+i*3,y-16),fill=ice[4])
        face(x+w//2,y-14,[(-4,-1),(4,-1),(0,3)],ice[4])
    for x,w,load in [(296,41,True),(723,39,False),(1166,47,True),(1557,37,False)]:
        y=round(ground(x))
        L(d,[(x-14,y-1),(x+w+14,y-1)],metal[3],2);cart(x,y-2,w,load)
    if detail:
        # 穿到通风井的爬梯与风管独立，它在近壁的凿孔里通出画面顶边。
        for xx,end in [(19,216),(1076,199),(1861,215)]:
            P(d,[(xx-6,0),(xx+19,0),(xx+16,6),(xx+10,10),(xx-3,7)],metal[0])
            for k in (0,12):
                L(d,[(xx+k,0),(xx+k,91),(xx+k+1,123),(xx+k+1,end)],metal[2],3)
                L(d,[(xx+k+1,9),(xx+k+1,90)],metal[5])
            for y0 in range(7,end-1,9):
                skew=int(y0>111); L(d,[(xx+skew,y0),(xx+12+skew,y0-1)],metal[3],2)
                if y0%3==1:L(d,[(xx+3+skew,y0),(xx+11+skew,y0-1)],ice[5])
            for y0 in (53,109,172):
                P(d,[(xx-2,y0),(xx-6,y0-2),(xx-8,y0-5),(xx-6,y0-7),(xx-2,y0-4),(xx+14,y0-4),(xx+16,y0-2)],metal[3])
            P(d,[(xx-4,end-1),(xx+19,end-2),(xx+23,end+2),(xx+20,end+4),(xx+2,end+5)],metal[4])
            L(d,[(xx+2,end+3),(xx+2,round(ground(xx)))],metal[2],3)
        # 公共配给龛。缺角的票纸和一大一小的碗用图形表达，避开多语种标语。
        for bx,by in [(154,185),(681,183),(1467,181)]:
            P(d,[(bx-2,by-2),(bx+23,by-3),(bx+26,by),(bx+24,by+22),(bx,by+24)],metal[2])
            P(d,[(bx,by),(bx+21,by-1),(bx+22,by+16),(bx+18,by+18),(bx+17,by+15),(bx+12,by+19),(bx+8,by+16),(bx+4,by+19),(bx,by+16)],ice[5])
            P(d,[(bx+3,by+5),(bx+13,by+4),(bx+11,by+8),(bx+7,by+10),(bx+4,by+8)],metal[2])
            L(d,[(bx+6,by+11),(bx+10,by+11)],metal[3])
            L(d,[(bx+16,by+4),(bx+19,by+4)],metal[4],2)
            L(d,[(bx+15,by+8),(bx+19,by+8)],metal[4])
            L(d,[(bx+4,by+22),(bx+4,round(ground(bx)))],metal[3],3)
            L(d,[(bx+20,by+20),(bx+20,by+27),(bx+5,by+33)],metal[3],2)
    # 近景的法兰和固定在下方机座上的斜管只框底角，绝不遮整条路。
    for j,(x,w,h) in enumerate([(9,55,23),(585,80,16),(995,66,26),(1402,47,18),(1800,85,17)]):
        P(f,[(x-7,270),(x,270-h*.57),(x+10,270-h),(x+19,270-h-1),(x+30,263),(x+w,264),(x+w+6,270)],metal[0])
        P(f,[(x+1,270-h*.56),(x+10,270-h),(x+19,270-h-1),(x+26,257),(x+15,270-h+4)],metal[3])
        L(f,[(x+20,260),(x+15,253),(x+12,253)],metal[1],2)
    return main,front

def build(variant,detail):
    S.set_mode('day');S.set_pal('lilac')
    sky,ridge,far=depth(variant,detail)
    top=ducts(variant,detail);house=homes(variant,detail);main,front=roadway(variant,detail)
    if detail:top=frozen_roots(top)
    if variant=='mid': house=Image.fromarray(np.roll(np.asarray(house),59,axis=1))
    return dict(zip(SCROLL,(sky,ridge,far,top,house,main,front)))

def frame(ls,cam):
    result=Image.new('RGBA',(480,H))
    for name,sp in SCROLL.items():
        if name=='front':
            spr=Image.fromarray(S.chen_frame(7))
            result.alpha_composite(spr,(172,round(ground(cam+200))+1-57))
        lay=ls[name];offset=round(cam*sp)%lay.width
        src=np.take(np.asarray(lay),(np.arange(480)+offset)%lay.width,axis=1)
        result.alpha_composite(Image.fromarray(src))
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

