"""雪原 · 冻住的瀑布。指定 AI Oscar Python 运行本脚本 --thumbs 或 --preview --check。
阴天白天，冷丁香、紫灰，崖上积雪接右上方亮光，潭边云杉沿用定稿画法。
右上方的积冰跨过两级岩台，扇形冰脚压住深靛色冰潭；雪原的林缘延伸到近岸。
自选很亮稿，瀑口和冰脚错开晨。由天、山脊、远松、冰瀑与潭、岸岛、雪路到近枝，七层正侧面。
"""
from pathlib import Path
from functools import lru_cache
from random import Random
from math import sin,cos,pi
import argparse, sys, json
import numpy as np
from PIL import Image, ImageDraw
from types import SimpleNamespace
sys.path.insert(0,"/Users/jiamulin/Desktop/程序programs/AI Oscar")
import oscarkit
from oscarkit.palette import from_lch, to_lab, oklab_to_srgb
from oscarkit.checks import check_image, report
W,H=960,270
Y,X=np.mgrid[:H,:W]
R=Path(__file__).resolve().parents[1]
OUT=R/"art"/Path(__file__).stem.removesuffix("_art")
PV=OUT/"_preview"
CAM=(0,300,640)
NEAR=Image.Resampling.NEAREST
@lru_cache(maxsize=8192)
def lc(l,c,h):
    return tuple(int(n) for n in from_lch(float(l),float(c),float(h)%360))
@lru_cache(maxsize=8192)
def mix(a,b,t):
    u,v=to_lab(tuple(a)),to_lab(tuple(b))
    return tuple(int(n) for n in oklab_to_srgb((u+(v-u)*t)[None])[0])
def poly(d,points,c):
    d.polygon([(round(x),round(y)) for x,y in points],fill=c)
def stroke(d,points,c,w=1):
    d.line([(round(x),round(y)) for x,y in points],fill=c,width=w)
def tilepoly(d,points,c):
    for of in (-W,0,W):
        poly(d,[(x+of,y) for x,y in points],c)
def pack(a):
    return SimpleNamespace(a=np.asarray(a,dtype=np.uint8))
def guarded(im,path,archive=False):
    if archive and path.exists():
        raise FileExistsError(f"保留已有选稿或自查：{path}")
    if str(path.relative_to(R)) in json.loads((R/"art/手改清单.json").read_text())["files"]:
        raise ValueError(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    im.save(path)

import snowfield_art as S
def frame(ls,cam):
    # 静态预览取飘雪的一帧。后层在雪岸和晨的后面，前层在树前，与场景节点次序一致。
    base=S.compose(ls,cam,chen_x=cam+200,chen_frame_i=7)
    rng=np.random.default_rng(2026); t=3.
    main=np.roll(ls['main'].a,-int(round(cam)),axis=1)[:,:480,3]!=0
    fr=np.roll(ls['front'].a,-int(round(cam*1.4)),axis=1)[:,:480,3]!=0
    cover=main|fr
    char=S.chen_frame(7); sy=int(round(S.ground_y(cam+200)))+1-57
    cover[sy:sy+char.shape[0],172:172+char.shape[1]]|=char[:,:,3]!=0
    for n,size,lo,hi,k,L in ((70,1,9,16,.8,S.MODE['flake'][0]),(24,2,20,32,1.3,S.MODE['flake'][1])):
        for _ in range(n):
            x0,y0,sp,ph=(rng.uniform(0,z) for z in (500,280,1,2*pi))
            xx=round((x0-5*t+3*sin(t*.7+ph)+1.5*sin(t*1.9+ph*2)-cam*k)%500-10)
            yy=round((y0+t*(lo+sp*(hi-lo)))%280-5)
            for y in range(max(0,yy),min(270,yy+size)):
                for x in range(max(0,xx),min(480,xx+size)):
                    if size==1 and cover[y,x]: continue
                    base[y,x]=S.rgba(S.col(L,raw=True))
    return Image.fromarray(base)
def floating(ls):
    return S.check_floating(ls)


def schist(variant,stage):
    """风口边露出的板岩。顶边手排，前一层岩唇的阴影落在后一层的破面上。"""
    yy,xx=np.mgrid[:270,:960]
    rng=Random(91224)
    h0=175+1.4*np.sin(np.arange(960)*2*np.pi/96)+1.1*np.sin(np.arange(960)*2*np.pi/40)
    arr=np.zeros((270,960,4),np.uint8)
    basal=yy>=h0
    arr[basal]=(*lc(.647,.032,297),255)
    img=Image.fromarray(arr)
    tops=np.rint(h0).astype(int)
    # 以主瀑源头为局部原点，前角伸在空谷上方。图层随镜头移动，冰帘和支撑它的岩唇同层。
    main_shift=-41 if variant=='mid' else 0
    for index,(ax,ay,kx,ky) in enumerate([(355+main_shift,49+(variant=='mid')*2,1,1),
                                           (775,78,.77,.80)]):
        def loc(px,py): return (round(ax+kx*px), round(ay+ky*py))
        def coords(pts): return [loc(a,b) for a,b in pts]
        def draw(d,pts,c): poly(d,coords(pts),c)
        def line(d,pts,c):stroke(d,coords(pts),c)
        pal=[lc(l,.034+(j in [1,2])*.009,284+3.7*j) for j,l in enumerate(
            (.29,.35,.398,.448,.50,.549,.596,.644,.695))]
        snow=[S.col(v,raw=True) for v in (.55,.617,.688,.755,.805,.854,.887)]
        ridgepts=[(-195,138),(-164,126),(-153,117),(-138,115),(-124,103),(-110,97),
               (-107,87),(-85,84),(-78,75),(-63,72),(-60,63),(-46,59),(-49,51),
               (-41,45),(-34,39),(-38,32),(-32,25),(-20,19),(-23,12),(-11,9),(-7,2),(0,0),
               (3,0),(15,-1),(32,-4),(47,-12),(60,-14),(72,-9),(88,-7),(94,-4),
               (106,1),(109,8),(117,12),(116,19),(133,28),(127,39),(138,49),
               (146,69),(142,77),(151,84),(155,94),(172,99),(167,107),(187,116),
               (201,138)]
        if index:
            ridgepts=[(x,y+(4*sin(x*.065+.8) if abs(x)>25 else 0)) for x,y in ridgepts]
        ridgepts=coords(ridgepts)
        shape=Image.new('1',(960,270));md=ImageDraw.Draw(shape)
        md.polygon(ridgepts+[(ridgepts[-1][0],269),(ridgepts[0][0],269)],fill=1)
        mask=np.asarray(shape).astype(bool)
        # Local turbulence in the split planes, with elongated facets in foliation direction.
        u=(xx-ax)/kx; v=(yy-ay)/ky
        noise=S.vnoise(270,960,16,41,np.random.default_rng(21+index))
        broad=S.vnoise(270,960,29,61,np.random.default_rng(37+index))
        tilt=u*.16-v*.65
        normals=1.16*np.sin((u+v*.39)/23+3*broad)+.61*np.cos((u*.21-v*.82)/18+noise*2)
        levels=3.87+normals+.65*noise+.35*broad
        rock=np.zeros_like(arr);rock[mask,:3]=np.array(pal)[np.clip(np.rint(levels[mask]),0,8).astype(int)]
        rock[mask,3]=255
        form=Image.fromarray(rock);fd=ImageDraw.Draw(form)
        # Large cleaved buttresses; roof of each recess is dark, snow stays only on exposed benches.
        slabs=[
          ([(-132,111),(-107,90),(-85,88),(-74,79),(-50,72),(-31,68),(-48,88),(-76,97),(-85,106),(-111,113)],4),
          ([(-104,110),(-79,99),(-69,92),(-36,79),(-7,77),(-27,88),(-52,99),(-79,107)],2),
          ([(-62,68),(-28,46),(-2,40),(13,35),(43,32),(23,46),(6,48),(-12,61),(-18,66),(-49,75)],2),
          ([(-49,46),(-32,37),(-12,32),(8,21),(43,15),(34,21),(2,38),(-15,41),(-33,54)],4),
          ([(-20,63),(0,53),(23,50),(48,35),(74,32),(68,43),(48,53),(39,59),(15,62),(-1,70)],1),
          ([(32,98),(42,83),(65,64),(72,51),(94,41),(86,55),(90,62),(77,80),(67,86),(52,100)],3),
          ([(65,22),(83,12),(99,10),(108,17),(92,22),(96,26),(74,34),(54,37)],6),
          ([(89,72),(100,58),(109,54),(125,40),(131,34),(127,51),(120,57),(116,68),(109,68),(96,84)],2),
          ([(88,92),(104,81),(115,82),(122,75),(141,67),(130,87),(108,99),(95,101),(78,113)],4),
          ([(126,88),(138,77),(149,74),(144,87),(133,100),(137,103),(116,113)],6),
          ([(-81,118),(-52,108),(-41,101),(-9,96),(-4,89),(25,84),(5,101),(-23,112),(-49,115),(-61,124)],4)]
        for pts,j in slabs:
            if index:
                pts=[(x,y+.09*x+3*cos(x*.063+index)) for x,y in pts]
            draw(fd,pts,pal[j])
        # An irregular stepped apron on the lower flank. Each drift has a visible underside and soft upper bank.
        shelves=[
          (-153,116,51,8),(-104,86,43,9),(-61,66,77,9),(-42,42,30,5),
          (-25,17,46,9),(14,42,43,5),(40,76,27,6),(58,95,47,7),
          (86,28,40,6),(106,62,32,7),(126,89,45,10),(-99,113,54,5),
          (-29,103,54,6),(143,109,33,7)]
        if not stage: shelves=shelves[::2]
        for j,(sx,sy,ww,depth) in enumerate(shelves):
            if index:
                sx+=rng.randrange(-7,8);sy+=rng.randrange(-4,5)
            rise=rng.uniform(.10,.25)
            edge=[]
            for jx in range(ww+1):
                t=jx/ww
                edge.append((sx+jx,sy-jx*rise-1.4*sin(pi*t)-1.1*sin(pi*3*t+sy*.21)))
            lo=[(x,y+depth*(.51+.29*sin(t*.119)) *max(0.,sin(pi*t/ww))**.54) for t,(x,y) in enumerate(edge)]
            shadow=[(x-1,y+max(1,depth*.69)*max(0.,sin(pi*k/ww))**.9) for k,(x,y) in enumerate(lo)]
            draw(fd,lo+shadow[::-1],pal[1 if j%3 else 2])
            draw(fd,edge+lo[::-1],snow[2 if j%3 else 1])
            cut=int(ww*rng.uniform(.11,.29)); cut2=int(ww*rng.uniform(.72,.97))
            upper=edge[cut:cut2]
            lower=[(x,y+1+depth*.17*sin(pi*k/(len(upper)-1))) for k,(x,y) in enumerate(upper)]
            draw(fd,upper+lower[::-1],snow[4 if j%3 else 3])
        if stage:
            # Fine, discontinuous fissures stay within each fracture face. Some retain a short bright lip.
            for j in range(74):
                sx=rng.uniform(-145,158); sy=rng.uniform(12,128); w=rng.uniform(4,19)
                path=[(sx,sy),(sx+w*.28,sy-.13*w),(sx+w*.45,sy-.14*w),
                      (sx+w*.76,sy-.34*w),(sx+w,sy-.40*w)]
                if j%3==1:
                    path=[(x-w*.13*(k/4), y+(k/4)**2*w*.83) for k,(x,y) in enumerate(path)]
                px,py=loc(sx,sy)
                if not mask[py,px]:continue
                c=form.getpixel((px,py))[:3]
                line(fd,path,mix(c,pal[1],.48))
                if j%3==0:line(fd,[(x,y-.9) for x,y in path[1:4]],mix(c,pal[7],.47))
        # Snowcap follows the actual cut silhouette (including its overhangs) rather than a drawn rim.
        masked=np.array(form);masked[~mask]=0
        xmin,xmax=ridgepts[0][0],ridgepts[-1][0]
        for x in range(xmin,xmax+1):
            if not mask[:,x].any(): continue
            y=int(np.argmax(mask[:,x]))
            tops[x]=min(tops[x],y)
            uv=(x-ax)/kx
            thick=max(1,round(ky*(3.9+2.4*sin(uv*.074+.52)+1.2*cos(uv*.139))))
            for k in range(thick):
                if mask[y+k,x]:
                    c=(snow[5] if k<thick*.39 else snow[3] if k<thick*.69 else snow[2])
                    masked[y+k,x]=(*c,255)
        img.alpha_composite(Image.fromarray(masked))
    branches=S.Layer();branches.a=np.array(img)
    wood=S.tree_pals(.132,.324,nf=4,ns=5,span_f=.089,span_s=.151)
    for i,(x,h) in enumerate([(24,12),(52,16),(67,23),(82,12),(143,15),(155,19),
            (192,14),(207,25),(218,18),(235,26),(248,18),(263,11),
            (388,17),(397,26),(412,33),(423,20),(434,35),(449,28),(463,19),
            (471,26),(483,17),(504,19),(523,13),(578,14),(602,12),
            (654,25),(668,19),(687,16),(812,18),(829,28),(841,20),(858,29),(873,18),
            (887,20),(928,17),(943,11)]):
        if 185<=x<=523:x+=main_shift
        if not stage and i%3==2:continue
        h=max(11,h+int(3*sin(i*2.4)))
        obj=S.snow_tree(h,max(3,round(h*rng.uniform(.17,.23))),11021+i,*wood,
              detail=1,kind='fir' if i%3 else 'spruce',load=1.2+.32*(i%3),lean=rng.randrange(-2,3),vary=.79)
        branches.paste(obj,x-obj.shape[1]//2,tops[x]-obj.shape[0]+3)
    return Image.fromarray(branches.a)



def frozen_pool(escarpment,variant,stage):
    """镜影和崖同速，受压翘起的近岸冰板随中景移动。"""
    surface=escarpment.convert('RGBA')
    source=np.asarray(surface)
    pixels=source.copy()
    height,width=pixels.shape[:2]
    xx=np.arange(width)
    cx=276 if variant=='bright' else 235
    cold=[lc(l,c,h) for l,c,h in ((.345,.041,284),(.412,.047,286),(.469,.043,282),(.526,.043,281),
           (.576,.039,284),(.624,.034,283),(.677,.034,286),(.721,.031,289),(.774,.023,292))]
    silver=lc(.851,.025,314)
    def wrapdist(x,x0): return (x-x0+width/2)%width-width/2
    phase=2*np.pi*xx/width
    contact=(np.exp(-(wrapdist(xx,cx)/59)**4)+.9*np.exp(-(wrapdist(xx,741)/32)**4))
    shore=180+np.rint(1.25*np.sin(phase*5+.7)+.72*np.cos(phase*17)-1.1*contact).astype(int)
    sky=S.col(.77,raw=True)
    # 倒影比原物短，冰下的暗部沉入深水，银白冰足在岸边保留少量亮面。
    default=np.asarray(cold,np.uint8)
    for j in range(int(shore.min()),height):
        depth=j-shore
        sel=depth>=0
        greenlight=.55*np.exp(-(wrapdist(xx,cx+29)/157)**2)
        val=4.1+greenlight+.43*np.sin(phase*2+.5)-.015*np.clip(depth,0,49)
        color=default[np.clip(np.rint(val),0,8).astype(int)].copy()
        if stage:
            # 冰面平整，无流动波浪。褪淡的映像被两小片薄霜截断。
            disp=np.rint((np.sin(depth*.38+.48*np.sin(phase*6))*.70
                         +np.sin(depth*.13+phase*2)*.31)*np.minimum(1,depth/20)).astype(int)
            sx=(xx+disp)%width
            sy=np.clip(shore[sx]-1-np.rint(np.maximum(depth,0)*2.62).astype(int),0,height-1)
            reflected=source[sy,sx,:3].copy()
            reflected[source[sy,sx,3]==0]=sky
            trans=np.clip(.64-.018*np.maximum(0,depth),.035,.64)
            trans=np.rint(trans*11)/11
            color=np.rint(color*(1-trans[:,None])+reflected*trans[:,None]).astype(np.uint8)
            # 水汽落在平整潭冰表面，冻成一块半透明的霜片，边缘有进有退。
            a=wrapdist(xx,cx+6)
            skyfrost=(abs(a)<84)&(depth>11+.068*a+2.0*np.sin(a*.07))&(depth<16+.046*a+1.4*np.sin(a*.15))
            density=(.28+.13*np.cos(a*.064))[:,None]
            color[skyfrost]=np.rint((1-density[skyfrost])*color[skyfrost]+density[skyfrost]*np.array(cold[6]))
            # 倒影色团在冰下，不另用细白线围湖。
            shade=(depth<2)&(contact>.28)
            color[shade]=np.rint(.68*color[shade]+.32*np.array(cold[1]))
        pixels[j,sel,:3]=color[sel]
        pixels[j,sel,3]=255
    back=Image.fromarray(pixels); ink=ImageDraw.Draw(back)
    # 冻结喷溅在邻近落点最醒目，潭心安静。几块银面边缘参差，避免点划线波纹。
    for x,y,w,h in [(cx+22,185,30,2),(cx-42,190,14,1),(cx+65,195,12,1),
                    (740,186,21,2),(793,193,9,1),(55,183,18,2),
                    (516,187,37,1),(581,198,19,1),(898,195,25,1)]:
        tilepoly(ink,[(x-w*.65,y),(x-w*.26,y-h),(x+w*.15,y-h),(x+w*.45,y-1),
                       (x+w,y),(x+w*.22,y+h*.38),(x-w*.35,y+.4)],mix(cold[5],silver,.36))
    if stage:
        # 少数冻结时的长裂面，一侧较深，另一侧受天光；埋在下面的岔线对比更轻。
        cracks=[[(85,216),(101,211),(121,212),(141,205),(158,203),(178,198)],
                [(388,212),(411,207),(427,209),(453,201),(481,200)],
                [(587,207),(613,211),(628,209),(646,213)],
                [(784,216),(800,210),(826,211),(848,206),(873,207)]]
        for j,path in enumerate(cracks):
            a,b=path[1:3]
            stroke(ink,path,cold[3])
            stroke(ink,[(a[0],a[1]+1),(b[0]-2,b[1]+1)],cold[6])
            if j in (0,3):
                tail=path[-2]
                stroke(ink,[tail,(tail[0]+6,tail[1]+3),(tail[0]+16,tail[1]+4)],cold[4])
    # y>=231 的连接藏在可走的雪堤后。三个薄冰岬从这条岸线探入湖水。
    near=Image.new('RGBA',(width,height));ni=ImageDraw.Draw(near)
    slabpal=[lc(.49,.036,283),lc(.577,.04,281),lc(.643,.03,285),lc(.709,.031,296),
             lc(.763,.027,291),lc(.825,.024,304)]
    for x,y,w,h in [(18,216,86,18),(469,215,120,21),(859,211,91,24)]:
        profile=[(-.65,.67),(-.47,.40),(-.39,.45),(-.20,.15),(.01,.21),(.115,.06),
                 (.26,.12),(.33,.22),(.57,.25),(.67,.47),(.83,.52),(.91,.74)]
        top=[(x+u*w,y+v*h) for u,v in profile]
        tilepoly(ni,top+[(x+.96*w,height),(x-.71*w,height)],slabpal[2])
        tilepoly(ni,top+[(x+.77*w,y+h*.86),(x+.14*w,y+h*.60),(x-.33*w,y+h*.74)],slabpal[0])
        tilepoly(ni,top[1:10]+[(x+.47*w,y+h*.42),(x+.13*w,y+h*.35),(x-.27*w,y+h*.55)],slabpal[3])
        tilepoly(ni,top[4:10]+[(x+.41*w,y+h*.24),(x+.18*w,y+h*.21)],slabpal[4])
        if stage:
            # 轻雪只堆在破口朝上的肩部。
            tilepoly(ni,[(x-.16*w,y+h*.26),(x-.04*w,y+h*.12),(x+.037*w,y+h*.13),
                         (x+.12*w,y+h*.22),(x+.03*w,y+h*.28)],slabpal[5])
    if stage:
        # 薄冰斜插进岬角。下沿连入被雪岸挡住的近冰，轮廓有一道暗裂。
        top=[(499,223),(512,218),(519,217),(524,215),(530,215),(542,210),(556,208),(553,211),(548,214)]
        poly(ni,top+[(540,219),(531,221),(514,226),(505,227)],slabpal[4])
        poly(ni,[(505,227),(521,221),(528,219),(534,220),(548,214),(556,208),
                 (553,216),(547,219),(541,220),(526,225),(518,228),(509,230)],slabpal[1])
        poly(ni,[(509,228),(529,224),(546,219),(552,217),(544,222),(531,226),
                 (524,232),(505,239)],slabpal[2])
    return back,near


def curve_table(keys,t):
    """成组截面定义冰流在崖阶上越流、折落和铺展开的路线。"""
    a=np.asarray(keys,float)
    q=np.clip(t,0,1)*(len(keys)-1); i=np.minimum(q.astype(int),len(keys)-2); v=(q-i)[...,None]
    x0,x1,x2,x3=a[np.maximum(0,i-1)],a[i],a[i+1],a[np.minimum(i+2,len(a)-1)]
    return x1+.5*v*((x2-x0)+v*(2*x0-5*x1+4*x2-x3+v*(-x0+3*x1-3*x2+x3)))


# (中心 x、中心 y、半宽、右岸下切、中央拱起)。两个岩槛使凝固的水在侧视图中形成三级落差。
UPPER=[(377,48,12,-2,1),(362,49,20,-3,3),(350,55,27,-3,5),
       (348,71,26,-5,0),(345,85,24,-1,1),(338,94,35,0,3),(324,97,46,-3,5)]
LOWER=[(330,94,27,-3,3),(317,96,40,-5,3),(298,101,46,-5,5),
       (289,111,45,-5,6),(286,126,42,1,1),(285,145,41,6,1),
       (278,157,49,4,4),(268,165,57,0,7),(260,173,68,2,5),(258,179,72,2,2)]
RILL=[(781,78,9,-1,1),(773,80,12,-1,2),(769,93,12,1,2),(766,115,11,3,0),
      (760,129,16,2,3),(751,135,22,0,2),(746,147,20,-2,3),
      (745,162,20,-1,1),(736,174,31,2,3),(735,179,35,0,2)]


def iced_flume(im,keys,dx,dy,seed,stage):
    """先画整张帘，逐个冰肋追踪同一批水流在曲面上的走向。颜色不向 RGB 白色插值。"""
    rng=Random(seed)
    pal=[lc(l,c,h) for l,c,h in ((.31,.052,285),(.386,.063,283),(.449,.065,279),
              (.514,.063,274),(.584,.058,269),(.65,.050,261),(.711,.042,258),
              (.768,.033,254),(.821,.023,259),(.864,.019,276),(.897,.015,292),(.922,.016,304))]
    nt=143 if stage else 61; nu=119 if stage else 57
    t=np.linspace(0,1,nt+1)
    midx,midy,w,slant,arch=curve_table(keys,t).T
    v=t[:,None]; u=np.linspace(-1,1,nu+1)[None,:]
    s=seed*.021
    # 每条肋都沿着水走。分岔和汇入发生在各自的层段，不能从瀑口工整划到潭面。
    flow=u+.032*np.sin(v*9+u*5+s)+.023*np.cos(v*19+u*6+s)
    phase=flow*(7.44*pi)+1.39*np.sin(5.83*flow+s)+.57*np.sin(12.8*flow+1.4)
    rib=(np.cos(phase)+.34*np.sin(phase*2-.85)+.14*np.cos(phase*3+.3))
    x=midx[:,None]+dx+w[:,None]*(u+.025*np.sin(7*v+s+u*6)*(.34+abs(u)))
    y=midy[:,None]+dy+u*slant[:,None]+(u**2-1)*arch[:,None]+(1.5*np.sin(9*u+4*v)+.7*np.cos(17*u+3*v))*(.45+.63*v)
    ledge=np.clip(1-abs(np.gradient(midy))/np.maximum(.01,abs(np.gradient(midx))+.40),0,1)[:,None]
    body=5.53+1.22*u+.82*np.sin(2.1*u+v*2+s)+.39*np.cos(v*9+3*u)
    envelope=.75+.32*np.cos(4*v+5*u)+.21*np.sin(8*v-2*u)
    lum=body+envelope*(1.24*rib+.56*np.sin(phase+.78))
    lum+=ledge*(2.15+.34*np.cos(phase))
    if stage:
        # Thick transparent ice is darker where it hugs the rock. Fractured flow bands catch brief splinters of light.
        lum-=.75*np.maximum(0,np.cos(v*10+s+u*2))*(np.cos(phase)<-.46)
        lum+=1.24*(np.sin(phase+.48)>.84)*np.maximum(0,np.sin(v*14+6*u+s))**.7
        # 纵向冰肋有一部分封在壳里，只在裂隙和弧面边沿发亮。
        rough=.77*np.sin(v*13.8+u*6.4+s)+.55*np.sin(v*28+u*11+s)
        window=np.exp(-((u+.14+.11*np.sin(v*8))/.34)**4)*np.exp(-((v-.50)/.25)**4)
        lum=lum*(1-.60*window)+(3.4+rough)*.60*window
        plates=np.sin(phase*1.53+.65*np.sin(v*31+u*13)+.8*rough)
        lum+=.74*np.sign(plates)*np.maximum(0,np.cos(10*v+5*u+s))
        lum+=.32*np.sin(24*v+u*3+np.cos(phase))*(.4+ledge)
    ids=np.clip(np.rint(lum),0,len(pal)-1).astype(int)
    pts=np.stack((np.rint(x),np.rint(y)),axis=-1).astype(int).tolist()
    d=ImageDraw.Draw(im)
    # Merge horizontally contiguous same-colour cells so the frozen body has no mesh seams.
    for j in range(nt):
        left=0
        for right in range(1,nu+1):
            if right==nu or ids[j,left]!=ids[j,right]:
                d.polygon([tuple(q) for q in (pts[j][left:right+1]+pts[j+1][left:right+1][::-1])],
                          fill=pal[ids[j,left]])
                left=right
    if stage:
        # Parts of compressed ice fronts are sheared off in shallow, curved slabs.
        for k in range(21):
            j=rng.randrange(5,nt-5)
            if not (ledge[j,0]>.39 or j>nt*.83): continue
            start=rng.randrange(4,nu-13);end=min(nu-1,start+rng.randrange(5,22))
            edge=[tuple(pt) for pt in pts[j][start:end]]
            tone=int(np.median(ids[j,start:end]))
            d.line(edge,fill=pal[max(3,tone-2)])
            d.line([(x,y+1) for x,y in edge[len(edge)//3:]],fill=pal[min(10,tone+1)])


def ice_teeth(im,base,seed):
    d=ImageDraw.Draw(im); rng=Random(seed)
    for x,y,w,h in base:
        skew=rng.choice([-2,-1,0,1]);h*=rng.uniform(.84,1.12)
        poly(d,[(x-w,y-2),(x+w,y-1),(x+w*.72,y+h*.29),(x+skew,y+h),
                (x-w*.69,y+h*.54)],lc(.54,.061,277))
        poly(d,[(x+.3,y),(x+w*.77,y-1),(x+w*.49,y+h*.47),(x+skew,y+h-1)],lc(.80,.034,264))


def ice_detail(im,dx=0,dy=0):
    """加在冰层、雪崖叠合之前。局部透出底色并保留冰里的纵向光。"""
    from PIL import Image, ImageDraw
    from random import Random
    dx,dy=int(dx),int(dy)
    rng=Random(90071)
    # The backing ice remains visible through the crust. Pencil-width highlights occur only at broken facets.
    colors=[lc(l,c,h) for l,c,h in ((.46,.047,277),(.53,.044,270),(.62,.043,258),
                                    (.70,.04,246),(.755,.029,242),(.82,.024,236),
                                    (.868,.018,244),(.907,.011,256))]
    def tint(points,index,alpha,*,clip=False,line=False):
        p=[(int(x+dx),int(y+dy)) for x,y in points]
        x1=min(x for x,y in p);y1=min(y for x,y in p);x2=max(x for x,y in p)+1;y2=max(y for x,y in p)+1
        if x1<0 or y1<0 or x2>im.width or y2>im.height:return
        reg=im.crop((x1,y1,x2,y2)); ma=Image.new('L',reg.size);d=ImageDraw.Draw(ma)
        pts=[(x-x1,y-y1) for x,y in p]
        if line:d.line(pts,fill=alpha,width=1)
        else:d.polygon(pts,fill=alpha)
        if clip:
            import numpy as np
            a=np.asarray(reg); rgb=a[:,:,:3].astype(int)
            ice=(rgb[:,:,2]>rgb[:,:,0]+9)&(rgb[:,:,1]>rgb[:,:,0]+1)&(a[:,:,3]>0)
            ma=Image.fromarray((np.asarray(ma)*ice).astype('uint8'))
        cg=Image.new('RGBA',reg.size,tuple(colors[index])+(255,));cg.putalpha(ma)
        im.alpha_composite(cg,(x1,y1))
    # Tenuous flags and the stepped, detached edges of the thinner upper shell.
    for points,col,a in [
        ([(325,56),(329,52),(334,51),(332,56),(329,60),(329,68),(328,70),(326,64)],5,128),
        ([(340,61),(345,56),(342,72),(340,79),(338,82),(339,74)],4,122),
        ([(345,87),(351,78),(356,75),(355,81),(349,87),(348,90),(344,92)],5,140),
        ([(364,58),(369,51),(367,66),(363,76),(362,77)],5,100),
        ([(257,112),(266,105),(277,103),(274,107),(269,111),(266,115),(261,117)],5,133),
        ([(281,113),(290,105),(295,105),(292,112),(286,118),(282,127),(280,128)],4,130),
        ([(304,115),(313,103),(318,103),(316,109),(309,121),(307,131),(305,134)],5,102),
        ([(249,131),(255,125),(259,123),(257,133),(255,140),(249,146),(247,146),(250,138)],4,130),
        ([(269,141),(279,132),(282,132),(280,139),(272,148),(262,152),(267,146)],5,146),
        ([(299,134),(304,128),(304,136),(299,144),(296,146)],6,94),
        ([(313,141),(319,133),(322,133),(320,144),(318,149),(314,156),(312,155)],3,143),
        ([(229,161),(244,153),(253,152),(250,156),(240,163),(231,166)],4,133),
        ([(276,156),(286,149),(294,147),(289,153),(280,158),(278,161),(273,162)],5,114)]:
        tint(points,col,a,clip=True)
    # On the intermediate lip a few veils grow in front of the rock. Gaps are visible between plates.
    for x,y,w,drop,lean in [(342,95,7,12,-1),(352,94,4,7,0),(360,93,5,9,-1),(367,92,4,5,0),(334,98,4,5,0)]:
        tint([(x,y),(x+w-1,y-1),(x+w-1,y+drop//2),(x+lean+1,y+drop),(x+lean,y+drop-1)],2,194)
        tint([(x+1,y),(x+w-2,y-1),(x+w-3,y+drop//2),(x+lean+1,y+drop-2)],5,182)
        tint([(x+w-2,y),(x+w-2,y+drop//3)],7,155,line=True)
    # Brittle transverse cracks branch only once; reflected light kisses the upper edge of selected fragments.
    for chain in [[(328,65),(332,63),(336,64),(338,62)],[(350,81),(353,79),(357,80),(360,78)],
                  [(250,117),(257,115),(261,117),(268,114),(272,114)],
                  [(273,138),(279,138),(286,134),(291,135),(296,132)],
                  [(305,150),(309,148),(315,149),(319,146),(323,146)],
                  [(245,158),(252,155),(259,156),(264,153)]]:
        tint(chain,1,135,clip=True,line=True)
        tint([(x,y-1) for x,y in chain[1:4]],7,183,clip=True,line=True)
    tint([(285,135),(286,131),(288,129)],1,102,clip=True,line=True)
    # Accretion at the foot, where sheets snap and overlap. Each individual block is drawn from three faces.
    def shard(x,y,w,h,tilt):
        A=(x,y);B=(x+int(.32*w)+tilt,y-h);C=(x+int(.68*w)+tilt,y-h+1);D=(x+w,y-2)
        E=(x+int(.47*w),y-int(.57*h));F=(x+int(.39*w),y+1)
        tint([A,B,C,E],5,rng.randrange(155,205));tint([A,E,F],3,202)
        tint([E,C,D,F],2,rng.randrange(160,208))
        if w>11:
            tint([B,C,(E[0]+1,E[1]-1)],6,145)
            if w%2:tint([A,(A[0]+3,A[1]-1),(E[0]-2,E[1])],4,108)
    for part in [(198,178,14,4,-1),(209,177,15,7,-1),(219,175,20,8,2),(232,177,12,5,1),
                 (248,175,16,6,-2),(254,177,18,9,3),(268,178,12,6,-2),
                 (293,176,17,7,-1),(300,178,15,6,3),(314,178,14,4,1),
                 (190,179,9,3,-1),(224,178,13,4,2),(279,178,9,4,2)]:
        shard(*part)
    return im


def ice_edge(im,back,dx,dy):
    """破开的冰帘里露出背岩，悬冰只在根部相连；朝右的碎面结着白霜。"""
    def pts(p):return [(x+dx,y+dy) for x,y in p]
    mask=Image.new('L',im.size,0); md=ImageDraw.Draw(mask)
    window=[(303,137),(307,124),(310,120),(314,119),(317,118),(320,114),(326,113),
            (334,107),(340,108),(342,151),(335,156),(327,149),(320,150),(312,155),(305,155)]
    md.polygon(pts(window),fill=255)
    im.paste(back,(0,0),mask)
    d=ImageDraw.Draw(im)
    def face(p,c):poly(d,pts(p),c)
    pal=[lc(l,c,h) for l,c,h in [(.43,.052,283),(.52,.061,275),(.61,.050,267),
                                 (.707,.045,263),(.798,.035,258),(.872,.022,267),(.92,.014,292)]]
    # Ceiling widens at the pillar, then splinters into thin lantern-blue knives.
    for x,y,w,h,lean in [(306,122,5,24,-2),(312,116,6,30,-2),(317,114,4,18,-1),
                           (321,111,6,26,-1),(328,108,4,19,-1),(332,104,3,10,-1)]:
        face([(x-w//2,y-3),(x+w//2+1,y-2),(x+w//2,y+h*.36),(x+lean,y+h),
              (x-1+lean,y+h*.89),(x-w//2-1,y+h*.47)],pal[2])
        face([(x+1,y),(x+w//2+1,y-2),(x+w//2,y+h*.38),(x+lean,y+h-1)],pal[4])
        if w>=5: face([(x+w//2,y),(x+w//2+1,y),(x+w//2,y+h*.29),(x+w//2-1,y+h*.24)],pal[5])
    # A narrow frozen feeder vanishes into the snow bank upstream of the curved lip.
    face([(368,48),(376,45),(383,45),(387,42),(397,40),(405,37),(414,37),
          (407,40),(398,42),(390,46),(379,48),(373,51)],pal[2])
    face([(372,47),(383,44),(391,41),(399,40),(407,37),(411,37),(408,39),
          (397,42),(390,44),(379,46)],pal[4])
    face([(379,49),(388,47),(394,45),(405,42),(410,39),(405,43),(401,44),
          (392,46),(389,48),(382,51),(377,51)],S.col(.818,raw=True))
    # Fallen plates can be flat enough to disappear edge-on under the surface.
    face([(255,175),(260,170),(272,164),(277,163),(278,165),(270,173),(266,177)],pal[3])
    face([(257,174),(262,169),(273,164),(276,164),(271,168),(258,175)],pal[5])
    face([(258,175),(271,168),(277,164),(275,169),(267,175),(261,177)],pal[2])
    face([(279,176),(292,170),(300,170),(299,172),(288,177)],pal[4])
    face([(281,177),(291,174),(300,170),(298,175),(287,178)],pal[1])
    # Fractured outcrops further right remain part of the cliff. Local snow follows the slab strike.
    tones=[lc(.397,.039,287),lc(.484,.043,293),lc(.549,.036,299),S.col(.72,raw=True),S.col(.824,raw=True)]
    for x,y,w,h in [(370,158,53,17),(404,151,34,9),(346,169,31,8)]:
        A=[(x,y+3),(x+int(w*.16),y-2),(x+int(w*.39),y-3),(x+int(w*.60),y-6),
           (x+int(w*.77),y-6),(x+w-3,y-9),(x+w,y-8),(x+w-4,y-3),
           (x+int(w*.71),y+1),(x+int(w*.51),y+1),(x+int(w*.36),y+4),(x+5,y+5)]
        face(A+[(x+9,y+h*.62)],tones[0]); face(A,tones[2])
        face(A[1:6]+[(x+int(w*.67),y-4),(x+int(w*.41),y-1),(x+int(w*.26),y)],tones[3])
        face(A[3:6]+[(x+int(w*.82),y-5),(x+int(w*.66),y-5)],tones[4])


def cascade_art(variant,stage):
    dx=-41 if variant=='mid' else 0;dy=2 if variant=='mid' else 0
    im=schist(variant,stage)
    rock_back=im.copy()
    # Hanging remnants lie behind the surviving overflow. Light breaks across their thin edges.
    ice_teeth(im,[(x+dx,y+dy,w,h) for x,y,w,h in [
        (324,53,4,27),(328,51,5,36),(333,50,3,19),(366,52,6,47),(373,50,3,36),
        (305,97,5,29),(313,96,4,42),(321,95,5,35),(331,95,6,33),(341,96,3,17),
        (250,104,3,22),(254,104,4,41)]],7781)
    iced_flume(im,UPPER,dx,dy,109,stage)
    iced_flume(im,LOWER,dx,dy,403,stage)
    iced_flume(im,RILL,0,0,286,stage)
    if stage:
        ice_detail(im,dx,dy)
        ice_edge(im,rock_back,dx,dy)
    return im


def build(variant,stage):
    S.set_mode('day');S.set_pal('lilac')
    sky=S.sky();ridge=S.mountains();far=S.build_far()
    if variant=='mid': sky.a[...,:3]=np.rint(sky.a[...,:3]*.92).astype(np.uint8)
    esc=cascade_art(variant,stage)
    back,skin=frozen_pool(esc,variant,stage)
    mid,main,front=banks(variant,stage)
    skin.alpha_composite(mid)
    return dict(sky=sky,ridge=ridge,far=far,midfar=pack(back),mid=pack(skin),main=pack(main),front=pack(front))


def banks(variant,stage):
    """冰潭边的岩鼻在雪下接成半岛；在主冰帘和晨前后各留一段完整的冰面。"""
    import numpy as np
    from PIL import Image, ImageDraw
    import snowfield_art as S
    rng=np.random.default_rng(87631)
    W,H=960,270
    mid,main,front=(S.Layer() for _ in range(3))
    gy=lambda x: int(round(float(S.ground_y(x))))
    def paste(layer, spr, x, y):
        layer.paste(spr,int(x)-spr.shape[1]//2,int(y)-spr.shape[0]+1)
    def rock(l,x,y,w,h,sd,st,sn,cap):
        paste(l,S.snowy_rock(w,h,sd,st,sn,cap),x,y)
    def anchoredtree(layer,x,y,h,r,sd,kind,pals,lean=0,bend=0,load=1):
        spr=S.snow_tree(h,r,sd,*pals,detail=1 if stage==0 else 2,kind=kind,load=load,
                        vary=.86,ragged=.22,bend=0,lean=lean,shade_low=.8)
        paste(layer,spr,x,y)
    def colored_shape(layer,pts,c):
        # 只分配物体周围的小画布，必要时越过平铺边界。
        xx=[int(round(z[0])) for z in pts]; yy=[int(round(z[1])) for z in pts]
        x0,x1,y0,y1=min(xx),max(xx),min(yy),max(yy)
        obj=Image.new("RGBA",(x1-x0+1,y1-y0+1)); ink=ImageDraw.Draw(obj)
        ink.polygon([(x-x0,y-y0) for x,y in zip(xx,yy)],fill=tuple(c)+(255,))
        layer.paste(np.asarray(obj),x0,y0)

    # 树根所在的三个岬角在水面上各有一条明暗交界；林外大段空潭。
    moss=S.lramp(.119,.279,5,dh=-8); stone=S.lramp(.105,.254,5,dh=-9)
    cap=S.lramp(.30,.535,5)
    wood=S.tree_pals(.101,.295,span_f=.09,span_s=.173,L_bark=.108)
    xs=np.arange(W,dtype=float)
    def peninsula(xx):
        z=np.full(np.asarray(xx).shape,238.,dtype=float)
        for cx,w,h in [(57,118,40),(487,71,33),(890,98,47)]:
            q=((np.asarray(xx)-cx+480)%W-480)/w
            z-=h*np.maximum(0,1-abs(q)**1.73)**2
        return z+1.2*np.sin(np.asarray(xx)*np.pi/20)+.75*np.cos(np.asarray(xx)*np.pi/8)
    tops=peninsula(xs).round().astype(int)
    for x in range(W):
        y=tops[x]
        mid.a[y:,x]=S.rgba(moss[2])
        mid.a[y:y+3,x]=S.rgba(cap[4])
        mid.a[y+3:y+5,x]=S.rgba(cap[2])
        mid.a[y+5:y+8,x]=S.rgba(moss[3])
    for x,h,r,sd,kind,lean,bend in [
            (44,90,21,42117,"spruce",-3,4),(84,90,18,42120,"fir",3,1),
            (19,43,10,42123,"fir",1,4),(477,95,18,42125,"spruce",3,3),
            (515,41,9,42126,"fir",0,3),(902,88,19,42128,"fir",-1,-3),
            (871,58,16,42129,"spruce",2,-1)]:
        anchoredtree(mid,x,tops[x]+2,h,r,sd,kind,wood,lean,bend)
    for i,(x,w,h) in enumerate([(99,24,7),(78,13,5),(462,23,10),(526,16,6),(865,26,12),(847,13,5)]):
        rock(mid,x,tops[x]+2,w,h,50041+i,moss,cap,.9)
    S.fade(mid,lambda y:.13+.075*np.clip((y-140)/65,0,1),steps=10)

    # 积雪路沿向右上受光，阴面露出冰碛石和局部的压实旧雪。
    S.snow_bank(main,S.ground_y,.515,.416,.236,rng,depth=34,ripples=0)
    for i in range(83 if stage else 21):
        x=int(rng.integers(0,W)); y=gy(x)+int(rng.integers(3,37))
        w=int(rng.integers(5,29)); h=int(rng.choice([1,1,2,3]))
        k=min(1,(y-gy(x))/36)
        L=.416-.17*k
        colored_shape(main,[(x-w,y+1),(x-2,y-h),(x+w*.3,y-h*.8),(x+w,y),(x+3,y)],
                      S.col(L+float(rng.choice([-.022,.021,.033]))))
    for x,h,r,sd,kind,lean,bend,wt in [
            (24,237,48,48401,"spruce",-4,6,1.3),
            (57,140,22,48407,"fir",-6,2,1.19),
            (412,123,25,48403,"fir",4,7,.94),
            (888,153,31,48404,"ghost",3,-3,1.6)]:
        anchoredtree(main,x,gy(x)+2,h,r,sd,kind,S.tree_pals(.070,.286,span_f=.100,span_s=.207),lean,bend,wt)
        depth=2+r//8
        colored_shape(main,[(x-r*.93,gy(x)+3),(x-4,gy(x)),(x+6,gy(x)-1),
                            (x+r*.64,gy(x)+2),(x+6,gy(x)+depth)],S.col(.358))
    for i,(x,w,h,capfactor) in enumerate([
            (45,28,11,1.3),(129,19,7,.77),(154,10,4,1.1),(349,34,16,.91),
            (368,14,5,.9),(575,24,10,1.3),(701,28,12,1.52),(719,9,4,1.15),(933,21,8,.89)]):
        rock(main,x,gy(x)+2,w,h,58011+i,stone,cap,capfactor)
    if stage:
        for i,(x,h) in enumerate([(53,12),(143,7),(341,14),(382,7),(582,12),(704,9),(817,7),(944,13)]):
            paste(main,S.grass_tuft(33004+i,n=3+i%4,hmax=h),x,gy(x)+2)
    if stage:
        bark=[S.col(v) for v in (.093,.139,.211,.279)]
        # 半埋在脚下的枝干，一段断口露在积雪外，两根折枝穿出树皮。
        for at,yy in [(87,249),(676,252)]:
            def twig(p,c):colored_shape(main,[(at+x,yy+y) for x,y in p],c)
            twig([(-21,-2),(-16,-4),(-3,-2),(7,-2),(13,0),(22,0),(15,3),(4,3),(-7,1),(-18,1)],bark[1])
            twig([(-13,-4),(-6,-3),(-7,-8),(-11,-12),(-13,-15),(-11,-14),(-7,-11),(-3,-8),(-2,-3)],bark[2])
            twig([(3,0),(10,-5),(13,-10),(14,-10),(13,-5),(9,-1),(7,1)],bark[0])
            twig([(-21,-2),(-16,-4),(-12,-4),(-9,-3),(-5,-3),(-4,-1),(-13,-2)],S.col(.48))
            twig([(4,2),(12,0),(16,-1),(21,0),(25,2),(17,2),(12,3)],S.col(.391))
    # 背光近岸只从画面下沿探入；冰底冲开的一道碎岩沟从右向左被雪覆住。
    fps=S.lramp(.047,.148,4,dh=-6); fcap=S.lramp(.17,.36,5)
    for j,(x,w,h) in enumerate([(64,62,18),(91,26,9),(281,26,8),(526,71,26),(563,31,17),
                                    (774,53,16),(789,36,10),(933,48,18)]):
        rock(front,x,271,w,h,89433+j,fps,fcap,.95 if j%3 else 1.4)
    if stage:
        for i,(x,h) in enumerate([(86,23),(101,14),(535,26),(573,16),(783,17),(927,22)]):
            spr=S.grass_tuft(71001+i,n=4+i%3,hmax=h)
            m=spr[:,:,3]>0; spr[m,:3]=fps[2]
            paste(front,spr,x,270)
    return tuple(Image.fromarray(a.a) for a in (mid,main,front))
def main():
    ap=argparse.ArgumentParser()
    group=ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--thumbs",action="store_true")
    group.add_argument("--preview",action="store_true")
    group.add_argument("--review",choices=("r1_before","r1_after","r2_before","r2_after"))
    ap.add_argument("--check",action="store_true")
    args=ap.parse_args()
    PV.mkdir(parents=True,exist_ok=True)
    (PV/".gdignore").touch()
    if args.thumbs:
        for variant in ("mid","bright"):
            ls=build(variant,0)
            guarded(frame(ls,0),PV/"thumbs"/f"thumb_{variant}.png",True)
        return
    ls=build("bright",1)
    if args.check:
        for k,layer in ls.items():
            assert layer.a.shape==(H,480 if k=="sky" else W,4),k
            assert set(np.unique(layer.a[...,3]))<={0,255},k
        issues=floating(ls)
        assert not any(issues.values()),issues
        for cam in CAM:
            rows=check_image(np.array(frame(ls,cam).convert("RGBA")),"block_room")
            print(report(rows,f"cam {cam}"))
            assert all(row["level"]!="FAIL" for row in rows)
    if args.preview:
        for k,layer in ls.items():
            guarded(Image.fromarray(layer.a),OUT/f"{k}.png")
    for cam in CAM:
        im=frame(ls,cam)
        if args.review:
            guarded(im.resize((1920,1080),NEAR),PV/"selfcheck"/f"{args.review}_cam_{cam}.png",True)
        else:
            guarded(im,PV/f"final_cam_{cam}.png")
            if cam==0: guarded(im.resize((1920,1080),NEAR),PV/"final_1920.png")
if __name__=="__main__": main()

