"""《云》巨菌沼泽 · 花潮  2026-12-07
"/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/fungal_codex_art.py --thumbs
同一命令换 --preview --check 写正式层、三镜头和检查结果。--review r1_before 等单独留档。
造型：潮汐冲刷的厚肉花伞，边缘卷成花瓣，菌褶透光，悬垂的菌丝结成露珠。
菌柄向水下生长成墨绿板根，顶上冒出粉羽穗，近岸有浮叶和破开的紫泥。
天光 → 远方的菌海 → 薄雾里半掩的林缘 → 对岸与水 → 大菌岛 → 步道 → 前景水草。
墨绿和品红交织，冷紫背光。主光从左上来。自选很亮档，右伞完整，给晨前方留一段透亮的水。
"""
from __future__ import annotations

import argparse
import json
import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/Users/jiamulin/Desktop/程序programs/AI Oscar")
import oscarkit
from oscarkit.canvas import Canvas  # noqa: E402
from oscarkit.checks import check_image, report  # noqa: E402
from oscarkit.palette import from_lch, oklab_to_srgb, srgb_to_oklab, to_lab  # noqa: E402

W, H, SCREEN = 960, 270, 480
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "art" / "fungal_codex"
PREVIEW = OUT / "_preview"
CHEN = ROOT / "art" / "characters" / "chen" / "chen_oscar.png"
SCROLL = {"sky": 0., "ridge": .06, "far": .18, "midfar": .38, "mid": .62, "main": 1., "front": 1.4}
CAMERAS = (0, 300, 640)
GROUND = 228
SPORE_PERIOD = 960
@lru_cache(maxsize=8192)
def lch(light, chroma, hue):
    return from_lch(round(light,4), round(chroma,4), hue % 360)


@lru_cache(maxsize=4096)
def mix(a, b, t):
    first, second = to_lab(a), to_lab(b)
    return tuple(int(v) for v in oklab_to_srgb((first + (second-first)*t)[None])[0])


def blank(width=W):
    return Image.new("RGBA",(width,H))


def xy(points):
    return [(round(x),round(y)) for x,y in points]


def poly(draw, points, color):
    draw.polygon(xy(points),fill=color)


def stroke(draw, points, color, width=1):
    draw.line(xy(points),fill=color,width=width)


def cubic(start, *segments):
    """连续曲线采样到整像素图元。每段为控制点一、控制点二和终点。"""
    path = [start]
    for a,b,end in segments:
        x,y = path[-1]
        for i in range(1,21):
            s=i/20
            q=1-s
            path.append((q**3*x + 3*q*q*s*a[0] + 3*q*s*s*b[0] + s**3*end[0],
                         q**3*y + 3*q*q*s*a[1] + 3*q*s*s*b[1] + s**3*end[1]))
    return path


def wrapped(shape, x, y, target):
    x %= W
    target.alpha_composite(shape,(x,y))
    if x + shape.width > W:
        target.alpha_composite(shape,(x-W,y))


def wrap_poly(target, points, color):
    ink = ImageDraw.Draw(target)
    for delta in (-W,0,W):
        poly(ink,((x+delta,y) for x,y in points),color)


def noise_curve(x, shift, terms):
    phase = (np.asarray(x)+shift)*(2*pi/W)
    return sum(a*np.sin(n*phase+p) for a,n,p in terms)


def ground_y(x):
    return np.floor(GROUND + noise_curve(x,0,((1.6,2,.7),(1.2,5,2.1),(.6,9,.2))) + .5).astype(int)



# 三种花潮。横向位置为菌柄落点，冠心由偏移量单独指定。
#                x    高  半径  隆起  柄偏  伞斜    成熟度
GARDENS = {
    'bright': [(30,210,90,67,-9,-9,1),(82,95,34,31,12,5,0),
               (327,160,93,49,12,-6,1),(279,51,20,20,-6,-4,0),
               (436,90,39,18,3,7,2),(512,213,89,65,7,9,1),
               (678,121,66,29,-16,-10,2),(731,83,32,43,9,7,0),
               (809,164,64,66,13,-7,0),(905,68,42,15,-9,14,3)],
    'mid': [(94,172,101,29,-26,12,2),(136,81,31,34,8,-8,0),
            (300,107,46,46,-11,-12,0),(393,223,124,62,24,22,1),(454,77,27,24,7,4,0)],
    'mint': [(12,118,62,26,24,20,3),(108,148,57,67,18,7,0),
             (260,66,33,16,-8,-3,2),(377,194,120,29,37,12,2),(328,103,36,42,-17,7,0)]
}
PRESET = 'bright'

class Palette:
    def __init__(self,key):
        self.key=key
        self.exposure={'bright':0,'mid':-.096,'mint':.012}[key]
        # 红伞由紫莓、胭脂过到蜜桃。叶光从冷青走到嫩黄绿。
        self.petals=[lch(v+self.exposure*.33,c,h) for v,c,h in [
            (.224,.067,300),(.301,.092,310),(.381,.119,323),(.47,.14,332),
            (.553,.164,342),(.634,.163,351),(.708,.142,359),(.787,.11,10),
            (.855,.085,29),(.916,.064,55)]]
        self.leaf=[lch(v+self.exposure*.33,c,h) for v,c,h in [
            (.163,.038,282),(.217,.037,245),(.267,.043,205),(.329,.057,188),
            (.397,.065,178),(.463,.079,168),(.54,.082,161),(.628,.087,150),
            (.71,.086,135),(.807,.072,119)]]
        self.bark=[lch(v,.04+.035*sin(j*pi/8),h) for j,(v,h) in enumerate([
            (.184,291),(.232,290),(.28,279),(.342,270),(.403,269),
            (.472,268),(.563,284),(.661,315),(.739,343)])]
        self.air={'bright':lch(.873,.042,65),'mid':lch(.75,.063,5),'mint':lch(.91,.041,133)}[key]
        self.lake=lch(.687+self.exposure,.064,167 if key=='mint' else 180)
        self.zenith={'bright':lch(.581,.078,277),'mid':lch(.403,.1,290),'mint':lch(.654,.076,212)}[key]
        self.cloud={'bright':lch(.809,.056,348),'mid':lch(.67,.1,340),'mint':lch(.86,.047,86)}[key]

    @lru_cache(None)
    def ramps(self,fog):
        return tuple([mix(c,self.air,fog) if fog else c for c in group]
                     for group in (self.petals,self.leaf,self.bark))



def heavens(p):
    im=blank(SCREEN)
    d=ImageDraw.Draw(im)
    sun={'bright':(178,67,24),'mid':(236,100,42),'mint':(218,49,19)}[p.key]
    x0,y0,r=sun
    for y in range(H):
        t=min(1,round((y/142)**.84*24)/24)
        color=mix(p.zenith,p.cloud,t*1.55) if t<.645 else mix(p.cloud,p.air,(t-.645)/.355)
        d.line((0,y,479,y),fill=color)
    # 薄纱般的光带，向太阳一侧聚拢
    a=np.array(im)
    Y,X=np.mgrid[:H,:SCREEN]
    dist=np.hypot(X-x0,Y-y0)
    for k in range(1,13):
        mask=dist<r*(4.25-k*.264)
        for y in range(max(0,y0-5*r),min(H,y0+5*r)):
            a[y,mask[y],:3]=mix(tuple(a[y,-1,:3]),lch(.955,.049,74),.028*k)
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    d.ellipse((x0-r,y0-r,x0+r,y0+r),fill=lch(.966,.05,91))
    rng=Random(575)
    for x,y,w,h in [(-10,25,112,12),(36,32,97,4),(74,81,60,3),
                    (214,54,83,7),(246,39,145,17),(388,17,128,6),
                    (0,96,185,9),(381,81,133,14)]:
        base=im.getpixel((max(0,min(479,x)),y))[:3]
        for j in range(3):
            steps=[(rng.uniform(.05,.92),rng.uniform(.03,.15),rng.uniform(.18,1)) for _ in range(5)]
            crest=[]
            for i in range(w):
                t=i/w
                m=max(s*np.exp(-((t-q)/z)**2) for q,z,s in steps)
                crest.append((x+i,y-h*(m+.24)*sin(pi*t)+j*1.4))
            poly(d,crest+[(x+w*.68,y+2+j),(x+w*.19,y+j)],mix(base,p.air,.21+.16*j))
    # 反射的日光与天空固定，水层只在平静的几小片波峰露出这一层。
    for row in range(150,227):
        d.line((0,row,479,row),fill=mix(p.air,p.lake,(row-150)/100))
        width=round(6+(row-150)*.24)
        d.line((x0-width,row,x0+width,row),fill=mix(lch(.946,.059,82),p.lake,(row-150)/110))
    return im


def mushroom(p,spec,fog,seed,small=False):
    """伞面和伞腹共用同一圈波瓣。柄顶嵌入伞腹，柄侧沿弧形中轴分光带。"""
    x,h,r,rise,lean,tilt,age=spec
    rng=Random(seed)
    P,G,B=p.ramps(fog)
    pad=r+abs(lean)+5
    b=pad+lean
    w=2*pad+1
    ybase=h+4
    sheet=Canvas(w,ybase+1)
    yy,xx=np.mgrid[:ybase+1,:w]
    u=np.clip((xx-b)/r,-1,1)
    inside=(abs(xx-b)<=r)
    q=np.sqrt(1-u*u)
    phase=rng.uniform(0,6)
    groove=np.sin(u*(12+age*3)+phase+.6*np.cos(u*11))+.47*np.cos(u*37)
    angle=tilt*u
    roll=(age>=2)*(.32*np.sin(6*u+phase)+.86*(u*u-.5))
    lip=8+rise+angle+rise*roll*.38+min(r*.015,2)*groove
    crown=(1-u*u)**(.55 if age==1 else .451 if age==0 else .48)
    bulge=crown*(1-.127*u-.035*np.sin(5*u+phase))
    top=lip-rise*bulge
    if age>=2:
        top+=rise*q*(.58*np.exp(-((u+.08)/.33)**2)+.1)
    thick=max(2,r*(.224 if age!=0 else .182))
    if age==0:
        lip+=q*rise*.12
        top-=rise*.06*q
    lower=lip+thick*q
    center=round(lip[0,b])
    collar=center+thick*.7
    length=max(1,ybase-collar)
    v=np.clip((yy-collar)/length,0,1)
    curve=b-lean*(v*v*(3-2*v))+np.sin(v*pi)*r*.055*np.sign(lean)
    radius=max(1.4,r*(.146 if age==1 else .119 if age==0 else .134))
    radius=radius*(.75+.29*v+.69*(1-v)**8+1.15*v**8)
    a=(xx-curve)/radius
    stem=(abs(a)<=1)&(yy>=center-3)
    def paint(mask,pal,tone):
        sheet.a[mask,:3]=np.array(pal)[np.clip(np.rint(tone[mask]),0,len(pal)-1).astype(int)]
        sheet.a[mask,3]=255
    ridge=np.sin(16*a+v*4+np.cos(9*v+phase))+.64*np.cos(27*a+v*9)
    value=2.75+2.72*np.maximum(0,1-abs(a+.45)*1.66)+.36*ridge-1.8*(1-v)**4-2*v**5
    paint(stem,B,value)
    paint(stem&(a>.43+.08*ridge),G,value-.12)
    if fog<.5 and r>25:
        # 水痕始于较暗的旧沟，棱上断续见光。切向的苔叶在向阳侧积得厚。
        cracks=Random(seed+611)
        for i in range(9):
            off=cracks.uniform(-.82,.76)
            h0=cracks.uniform(.18,.79)
            t0=(v-h0)/cracks.uniform(.06,.34)
            path=off+.05*np.sin(15*v+i)+.14*t0
            lane=(a-path)*radius
            slot=stem&(t0>=0)&(t0<1)
            paint(slot&(abs(lane)<.85*(1-t0)),B,value-1.2)
            paint(slot&(abs(lane+.94)<.59*(1-t0)),B,value+.82)
        for py in (.33,.57,.78,.91):
            row=int(collar+length*py)
            off=int(curve[row,0]-radius[row,0]*cracks.uniform(.42,.93))
            width=round(cracks.uniform(.31,.74)*radius[row,0])
            for j in range(width):
                px=off+j
                y0=row+round(1.7*sin(j*.85+py)+.32*j)
                for k in range(cracks.randrange(2,7)):
                    if y0+k<=ybase and stem[y0+k,px]:
                        sheet.put(px,y0+k,G[max(2,(6 if j%4!=0 else 5)-k)])

    paint(stem&(a<-.61+ridge*.07),G,value+.5)
    # 带反射光的放射状菌褶，生长方向从柄肩向外展开
    gills=inside&(yy>=lip-.8)&(yy<=lower)
    t=(yy-lip)/np.maximum(1,thick*q)
    # 同一条褶沿弧形伞腹从外沿流向柄侧；侧边逐渐减弱，避免欠采样。
    axis=np.clip((yy-lip)/thick,0,1)
    fan=u*(1+.87*axis)+.05*np.sin(4*u+phase)*axis
    flutes=np.cos(24*fan+1.17*np.sin(8*fan+phase)+phase)
    contrast=np.clip(1.36-abs(u)*1.25,.06,1)
    glow=2.68+2.28*(1-abs(u))-.94*t+.3*np.sin(7*u)
    glow+=contrast*(.68*flutes-.49*(flutes<-.54))
    paint(gills,P,glow)
    cap=inside&(yy>=top)&(yy<=lip+.4)
    depth=(yy-top)/np.maximum(lip-top,1)
    folds=np.sin(u*12+depth*2+phase)+.5*np.sin(u*28+phase)
    light=6.9-2.82*depth-1.87*u+.13*folds+.105*groove
    light-=.58*(age>=2)+.55*(age==3)
    light+=.36*np.sin(yy*.38+np.sin(u*11+phase))*(depth>.53)
    paint(cap,P,light)
    paint(cap&(yy>=lip-max(1,.039*r)*(1+.37*groove)),P,light+1.46)
    if fog<.5 and r>=18:
        # 露斑贴着弧面生长，边缘破成小群。避开伞底和水平的图案列。
        for j in range(round(r*.144)):
            s=rng.uniform(-.88,.79)
            cx=round(b+r*s)
            dist=lip[0,cx]-top[0,cx]
            cy=round(top[0,cx]+rng.uniform(.24,.84)*dist)
            radius=rng.uniform(.018,.06)*r
            for z in range(rng.choice([1,2,3])):
                xx0=cx+rng.randrange(-3,4)*z
                yy0=cy+rng.randrange(-2,3)*z
                rx=max(1,radius/(z*1.8+1))
                ry=max(1,rx*.63)
                mask=cap&(((xx-xx0)/rx)**2+((yy-yy0-(xx-xx0)*s*.33)/ry)**2<1)
                paint(mask,P,light+np.where(yy<yy0,1.82,1.1))
        # 扩开的柄肩过渡到褶根
        neckstart=lip+thick*(.51+.24*abs(a))+.036*r*np.sin(2*a)
        neck=(yy>=neckstart)&(yy<=lower+thick*.9)&stem
        bounce=np.clip(1-(yy-neckstart)/(.89*thick),0,1)
        paint(neck,B,value+.29+1.52*bounce)
        # 用伞腹色包住柄顶，沿弯曲的管束下渗，打断平切的蓝紫色接口。
        edge=neck&(bounce>.12)
        for f in (.25,.50,.75,1.0):
            strip=edge&(np.ceil(bounce*4)==f*4)
            if strip.any():
                lab=srgb_to_oklab(sheet.a[strip,:3])
                sheet.a[strip,:3]=oklab_to_srgb(lab+(to_lab(P[4])-lab)*f*.78)
        if r>=40:
            # 伞缘悬垂的菌丝，沿同一花瓣长短成组，末端挂凝露
            for spot in rng.sample([-.88,-.74,-.61,-.42,.31,.48,.66,.82],k=4):
                bunch=rng.uniform(.11,.34)*r
                for j in range(rng.randrange(2,5)):
                    px=round(b+r*spot)+j*3
                    sy=int(lower[0,px])-2
                    ey=sy+round(bunch*rng.uniform(.45,1.4))
                    last=px
                    for row in range(sy,min(ey,ybase)):
                        dx=px+round((row-sy)**2*.0027)
                        if last!=dx:
                            sheet.put(last,row,P[3 if j%2 else 4])
                        last=dx
                        if not sheet.a[row,dx,3]:
                            sheet.put(dx,row,P[3 if j%2 else 4])
                            if row-sy<4: sheet.put(dx+1,row,P[3])
                            if row==ey-1:
                                sheet.put(dx,row,P[8])
                                sheet.put(dx-1,row,P[6])
                                sheet.put(dx,row-1,P[6])
                                if j%2==0: sheet.put(dx,row+1,P[5])
    if r>38 and fog<.2:
        # 近看能看到外翻的薄唇透出一段段暖光，避开已风干的老片。
        shine=(np.sin(12*u+phase)+.48*np.cos(29*u)+.3*np.sin(45*u))
        rim=cap&(yy>=lip-1.1)&(shine>.23)&(abs(u)<.97)
        paint(rim,P,light+2.61)
    result=Image.fromarray(sheet.a)
    return result,pad


def thicket(im,p,x,y,w,h,seed,fog=0,front=False):
    rng=Random(seed)
    P,G,B=p.ramps(fog)
    pad=int(w*.5+h*.8)+8
    spr=Image.new('RGBA',(pad*2,h*2+8))
    d=ImageDraw.Draw(spr)
    base=h*2+4
    def leaf(cx,cy,a,b,height,width,c):
        path=cubic((cx,cy),((cx+a*.22,cy-height*.52),(cx+a*.56,cy-height*1.09),(cx+a,cy-height*b)))
        edge=[(px+width*sin(i*pi/20)**.83,py+abs(a)*.09*sin(i*pi/20)) for i,(px,py) in enumerate(path)]
        poly(d,path+edge[::-1],c)
        stroke(d,path,c)
        return path
    for i in range(int(.55*w)+3):
        u=rng.uniform(-1,1)
        f=(1-.71*u*u)*rng.uniform(.48,1.09)
        cx=pad+u*w*.48
        cy=base
        high=max(4,h*f)
        a=high*rng.uniform(-.93,1.05)
        val=rng.choice([2,3,4,4,5,6,7])-(2 if front else 0)
        if i>w*.39: val=max(0,val-2)
        if i%8==0 and not front:
            path=leaf(cx,cy,a*.44,1.1,high*1.12,1.2,G[4])
            tx,ty=path[-1]
            length=max(3,high*.27)
            for j in range(4):
                v=j/4
                ex=tx+a*.09*v
                ey=ty-length*v
                poly(d,[(ex-1,ey),(ex-2,ey-2),(ex+a*.05,ey-length*.52),(ex+1,ey-1)],P[min(8,4+j)])
        else:
            path=leaf(cx,cy,a,rng.uniform(.43,1.07),high,rng.uniform(1.45,3.5),G[val])
            if val>=4 and h>13:
                stroke(d,path[7:17],G[val+1])
    wrapped(spr,round(x)-pad,round(y)-base,im)


def place(im,p,spec,foot,fog,seed):
    body,pad=mushroom(p,spec,fog,seed)
    wrapped(body,spec[0]-pad,foot-body.height+1,im)


def water(p):
    im=blank()
    rng=Random(334)
    d=ImageDraw.Draw(im)
    for y in range(147,H):
        v=min(1,(y-147)/85)
        tone=mix(p.air,p.lake,round(v*13)/13)
        d.line((0,y,W,y),fill=tone)
        for j in range(rng.randrange(2,8)):
            x=rng.randrange(W)
            length=rng.randrange(4,39)
            c=mix(tone,p.bark[5] if j%2 else p.air,.12 if y<186 else .17)
            wrap_poly(im,[(x,y),(x+length,y),(x+length*.28,y+(j%3==2))],c)
    for i in range(95):
        x=rng.randrange(W)
        y=151+round(rng.random()**1.9*69)
        span=rng.randint(4,23)
        c=mix(p.lake,p.air,.86-.47*(y-150)/75)
        wrap_poly(im,[(x-span,y),(x,y-1),(x+span*.42,y),(x+1,y)],c)
    return im


def skims(im,p,y,seed):
    """只有露出水面的地方断开倒影，留大段静水。"""
    rng=Random(seed)
    P,G,B=p.ramps(.07)
    for i in range(115):
        x=rng.randrange(W)
        row=y+rng.randrange(2,224-y)
        if im.getpixel((x,row))[3]:
            color=mix(p.air,p.lake,min(1,(row-140)/89))
            w=rng.randrange(3,17)
            wrap_poly(im,[(x-w*.44,row),(x+w*.72,row),(x,row+(i%5==0))],color)
    if y>170:
        for x,row in [(45,199),(103,211),(271,193),(336,199),(465,210),
                      (522,196),(630,212),(754,207),(883,203),(936,219)]:
            for i in range(rng.randint(3,7)):
                dx=x+rng.randrange(-23,24)
                dy=row+rng.randrange(-6,7)
                w=rng.randrange(4,14)
                wrap_poly(im,[(dx-w,dy),(dx+w,dy+1),(dx+w//2,dy+2),(dx-w//3,dy+2)],G[3])
                wrap_poly(im,[(dx-w,dy),(dx-2,dy-2),(dx+w,dy),(dx+1,dy),(dx+4,dy+1),(dx-w*.7,dy+1)],G[rng.randint(5,7)])
                if i==1:
                    for k in [-1,1,0]:
                        poly(ImageDraw.Draw(im),[(dx-2,dy),(dx+3*k,dy-4+(k!=0)),(dx+2,dy)],P[6 if k else 8])
    return im


def mirror(im,p,line,limit,tint):
    a=np.array(im)
    rng=Random(line*41)
    for j in range(1,limit+1):
        k=line+j
        dx=round(sin(.76*j)+sin(.14*j)*1.5+rng.uniform(-.032,.032)*j)
        row=np.roll(a[line-j],dx,axis=0)
        m=row[:,3]>0
        strength=round((tint+.25*j/limit)*9)/9
        row[m,:3]=oklab_to_srgb(srgb_to_oklab(row[m,:3])*(1-strength)+to_lab(p.lake)*strength)
        a[k,m]=row[m]
    return Image.fromarray(a)


def distant(p,layer):
    im=blank()
    rng=Random(81+layer)
    y=148+layer*2
    for j in range(42 if layer==0 else 20):
        x=rng.randrange(W)
        h=round((60+31*cos(x*.018)+20*sin(x*.031))*rng.uniform(.44,1.2))
        if layer: h=round(h*.8)
        h=max(h,14)
        r=round(h*rng.uniform(.233,.55))
        place(im,p,(x,h,r,round(r*rng.uniform(.37,.8)),rng.randint(-5,6),rng.randrange(-4,5),rng.randrange(3)),y,.824 if not layer else .681,850+j)
    for x in range(0,W,18):
        thicket(im,p,x,y,36,rng.randint(6,22),x+39,.72 if not layer else .56)
    # 雾吞掉长柄的下端
    a=np.array(im)
    for y0 in range(93,150):
        f=round(.34*((y0-93)/57)**1.4*8)/8
        mask=a[y0,:,3]>0
        a[y0,mask,:3]=oklab_to_srgb(srgb_to_oklab(a[y0,mask,:3])*(1-f)+to_lab(p.air)*f)
    return Image.fromarray(a)


def stone(im,p,x,y,w,h,fog,seed):
    P,G,B=p.ramps(fog)
    rng=Random(seed)
    # 玄武泥岩，根侧的小面见紫光，薄苔盖住朝上的面
    dx=rng.uniform(-.19,.11)
    dy=rng.uniform(-.22,.09)
    shape=[(-.56,0),(-.43,-.48+dy),(-.29+dx*.5,-.73),(-.16+dx,-1),
           (.19+dx,-.93+dy),(.29+dx*.5,-.8+dy),(.38,-.71+dy),(.54,-.25),(.55,0)]
    def slab(points,color):
        wrap_poly(im,[(x+u*w,y+v*h) for u,v in points],color)
    slab(shape,B[1])
    slab(shape[:5]+[(.04,-.56),(-.13,-.49),(-.3,-.15),(-.56,0)],B[3])
    slab(shape[2:6]+[(.04+dx,-.69),(-.2+dx*.3,-.58)],G[5])
    if w>19:
        slab([shape[3],shape[4],(.13+dx,-.86+dy),(-.13+dx,-.83)],G[6])
        slab([(.14+dx,-.81),(.22+dx,-.62),(.12+dx,-.43),(.16+dx,-.19),
              (.06+dx,-.43),(.17+dx,-.64)],B[0])
        slab([(.27,-.45),(.44,-.4),(.43,-.32),(.28,-.30)],B[2])
    slab([(-.37,-.48),(-.21,-.81),(-.15,-.81),(-.2,-.61)],G[6])
    for j in range(round(w*.19)):
        a=rng.uniform(-.21,.23)
        slab([(a,-.81),(a+.08,-.84),(a+.05,rng.uniform(-.72,-.43))],G[rng.choice([3,4])])


def island(p,group,y,fog,seed):
    im=blank()
    rng=Random(seed)
    P,G,B=p.ramps(fog)
    for i,s in enumerate(group):
        x,h,r,*_=s
        w=max(19,int(r*(.44 if x in (327,512) else .68)))
        # 不规则苔洲
        crest=[(x+k,y-(1-(k/w)**2)*(6+2*sin(k*.25)+rng.random()*1.4)) for k in range(-w,w+1)]
        wrap_poly(im,crest,G[2])
        place(im,p,s,y-2,fog,seed+31*i)
        if h>=100:
            for side in (-1,1):
                stone(im,p,x+side*int(w*.55),y-1,int(w*.62),rng.randrange(9,18),fog,i)
                thicket(im,p,x+side*w*.55,y-4,round(w*.67),rng.randrange(12,29),seed+57*i+side,fog)
        thicket(im,p,x+w*.1,y-1,max(24,round(r*.69)),min(21,round(h*.13)),seed+53*i,fog)
        if fog<.2:
            for j in range(rng.randrange(2,5)):
                r2=rng.randrange(4,12)
                px=x+rng.randint(-int(w*.83),int(w*.83))
                place(im,p,(px,rng.randint(16,36),r2,round(r2*.67),rng.randrange(-4,6),rng.randrange(-2,3),j%2),y-3,fog,seed+j*123)
        # 水线随石脚断续升降；根脚阴面和亮水唇分别画。
        shoreline=[(x-w-3,y)]
        for k in range(-w,w+1):
            shoreline.append((x+k,y-round(1.4+sin(k*.192)+.64*cos(k*.44))))
        wrap_poly(im,shoreline+[(x+w+4,y)],G[1])
        for j in range(4):
            u=x+round((j-1.5)*w*.53)+rng.randint(-4,4)
            width=rng.randint(5,14)
            stone(im,p,u,y,width,rng.randint(3,7),fog,seed+j+i)
            if j!=2:
                wrap_poly(im,[(u-width*.6,y),(u-1,y-1),(u+width*.25,y)],G[5])
    return skims(mirror(im,p,y,225-y,.23 if fog<.2 else .43),p,y,seed)


def bank(p,front=False):
    im=blank()
    rng=Random(741 if front else 723)
    d=ImageDraw.Draw(im)
    P,G,B=p.ramps(0)
    if front:
        for x in [16,57,328,413,481,705,738,921]:
            thicket(im,p,x,271,rng.randrange(55,128),rng.randint(23,48),x*12,0,True)
        return im
    # 可走的泥炭脊有深浅不一的水坑，切面有老根和渗水层。
    for x in range(W):
        y=int(ground_y(x))
        depth=round(6+2*sin(x*2*pi/96)+1.6*cos(x*2*pi/40)+rng.random())
        d.line((x,y,x,H),fill=B[0])
        d.line((x,y,x,y+depth+7+round(3*sin(x*pi/40))),fill=B[1])
        d.line((x,y,x,y+depth),fill=G[3])
        d.line((x,y,x,y+int(depth*.6)),fill=G[5])
        d.line((x,y,x,y+int(depth*.18)),fill=G[6])
    for i in range(197):
        x=rng.randrange(W)
        y=int(ground_y(x))
        length=rng.randrange(4,29)
        z=rng.choice([2,3,4,7,9,13,18,23,31])
        shade=rng.choice([G[4],G[6],G[7]]) if z<6 else rng.choice([B[1],B[2],G[2]])
        wrap_poly(im,[(x,y+z),(x+length*.75,y+z-1),(x+length,y+z),(x+4,y+z+1)],shade)
    # 剖面中的旧根向下交叉，有一半埋进紫泥，短小的暖色泥块只在上端。
    earth=Random(740)
    for x in range(0,W,21):
        x+=earth.randint(-6,6)
        y=int(ground_y(x))
        z=earth.randint(6,10)
        sign=earth.choice([-1,1])
        length=earth.randint(13,37)
        span=earth.randint(8,22)
        path=cubic((x,y+z),((x+sign*length*.45,y+z+1),(x+sign*length*.32,y+span+z-6),
                             (x+sign*length,y+z+span)))
        wrap_poly(im,path+[(a,b+3*(1-j/20)) for j,(a,b) in reversed(list(enumerate(path)))],B[2])
        wrap_poly(im,[(x-6,y+z),(x+4,y+z-2),(x+10,y+z),(x+1,y+z+3)],B[3])
        wrap_poly(im,[(x-7,y+z),(x-3,y+z-1),(x+2,y+z)],G[4])
    for x in [9,62,118,304,365,433,565,674,750,921]:
        y=int(ground_y(x))
        stone(im,p,x,y+1,rng.randint(17,44),rng.randint(8,19),0,x)
        thicket(im,p,x-14,y+2,rng.randrange(37,68),rng.randint(19,40),x*12)
        for i in range(rng.randint(1,3)):
            a=x+rng.choice([-1,1])*rng.randint(6,32)
            r=rng.randrange(4,14)
            place(im,p,(a,rng.randint(15,34),r,round(r*.73),rng.randrange(-4,5),rng.randrange(-2,3),i%3),int(ground_y(a))+1,0,x*9+i)
        thicket(im,p,x+18,y+3,25,10,x+25)
        if x in (62,365,565,921): stone(im,p,x+9,y+2,28+x%13,12+x%7,0,x)
    return im


def build(p):
    lake=water(p)
    group=[(128,61,34,16,2,4,2),(242,77,28,29,-3,4,0),(373,84,54,17,3,-8,2),
           (510,124,56,25,-9,-6,1),(607,55,29,13,9,1,2),(784,98,64,25,4,-5,2),(907,137,42,47,-8,6,0)]
    # 水岸之间有一道可透出远草的浅滩。远处芦叶的倒影只剩短小的暗影。
    rng=Random(207)
    for x in range(0,W,7):
        y=149+round(1.4*sin(x*.12)+1.5*cos(x*.048))
        c=mix(p.air,p.leaf[5],rng.uniform(.18,.34))
        w=rng.randint(7,26)
        wrap_poly(lake,[(x-w,y-1),(x-2,y-3),(x+5,y-2),(x+w,y),(x,y+1)],c)
    # 稀疏小波细短，固定太阳的亮纹不跟着岛漂。下层芦苇至 150 行结束。
    ripples=Random(648)
    pixels=np.asarray(lake).copy()
    for j in range(370):
        y=152+int(ripples.random()**1.65*62)
        x=ripples.randint(0,W-1)
        length=ripples.randint(2,11)
        pixels[y,np.arange(x,x+length)%W]=0
    lake=Image.fromarray(pixels)
    lake.alpha_composite(island(p,group,164,.47,523))
    return dict(sky=heavens(p),ridge=distant(p,0),far=distant(p,1),midfar=lake,
                mid=island(p,GARDENS[p.key],181,.035,1280),main=bank(p),front=bank(p,True))

def spore_hash(i, n):
    return ((i+11)*15427 + (n+7)*29453 + (i+3)*(n+5)*7243 + (i+1)**2*239) % 65521 / 65521


def spore_layer(cam,t,foreground,p):
    """与场景脚本相同的种子和轨迹，PNG 只画固定时刻。"""
    layer=blank(SCREEN)
    ink=ImageDraw.Draw(layer)
    first,n,k=(48,25,1.13) if foreground else (0,48,.63)
    for i in range(first,first+n):
        phase=spore_hash(i,3)*2*pi
        x=round((spore_hash(i,0)*SPORE_PERIOD+t*(3+spore_hash(i,4)*5)+
                 4.4*sin(t*.58+phase)-cam*k)%SPORE_PERIOD)
        y=round(18+(spore_hash(i,1)*184-t*(1.6+2.6*spore_hash(i,2))+
                    4.8*sin(t*.72+phase))%184)
        pulse=.5+.5*sin(t*1.16+phase*3)
        golden=i%6==0
        if (foreground or golden) and pulse>.63:
            ink.rounded_rectangle((x-2,y-2,x+2,y+2),radius=1,fill=(255,171,147,38))
            ink.point(((x-1,y),(x+1,y),(x,y+1),(x,y-1)),fill=(255,195,148,123))
        body=(('#fff6af' if pulse>.63 else '#e9c484') if golden else
              ('#fff1c7' if pulse>.63 else '#e6b5bc'))
        ink.point((x,y),fill=body)
    return layer


@lru_cache(maxsize=1)
def chen_idle():
    with Image.open(CHEN) as sprite:
        return sprite.convert("RGBA").crop((7*68,0,8*68,60))


def compose(layers,p,cam,chen_x=200,t=3.15):
    frame=blank(SCREEN)
    for name,speed in SCROLL.items():
        if name=="main":
            frame.alpha_composite(spore_layer(cam,t,False,p))
        if name=="front" and chen_x is not None:
            y=int(ground_y(cam+chen_x))
            ink=ImageDraw.Draw(frame)
            poly(ink,((chen_x-14,y+2),(chen_x-8,y),(chen_x+4,y),(chen_x+13,y+2),
                      (chen_x+6,y+3),(chen_x-11,y+3)),(52,66,82))
            frame.alpha_composite(chen_idle(),(chen_x-28,y-56))
        layer=layers[name]
        offset=round(cam*speed)
        if speed:
            layer=Image.fromarray(np.roll(np.asarray(layer),-offset,axis=1)[:,:SCREEN])
        frame.alpha_composite(layer)
    frame.alpha_composite(spore_layer(cam,t,True,p))
    return frame


def check_layers(layers):
    for name,layer in layers.items():
        assert layer.size==((SCREEN if name=="sky" else W),H),name
        alpha=np.asarray(layer.getchannel("A"))
        assert np.any(alpha) and set(np.unique(alpha))<={0,255},name
        if name in ("sky","main"):
            assert np.all(alpha[-1]==255),name


def unrooted(sprite, foot_row):
    """四邻接泛洪。整株连到脚底；只有一个斜角相接也要报出来。"""
    mask=np.asarray(sprite.getchannel("A"))>0
    reachable=mask.copy()
    reachable[:foot_row]=False
    while True:
        pad=np.pad(reachable,1)
        next_pixels=mask & (reachable|pad[2:,1:-1]|pad[:-2,1:-1]|pad[1:-1,2:]|pad[1:-1,:-2])
        if np.array_equal(reachable,next_pixels):
            return int(np.sum(mask & ~reachable))
        reachable=next_pixels


def check_floating(p):
    failures=[]
    for spec in GARDENS[p.key]:
        sprite,_=mushroom(p,spec,.035,1280+31*GARDENS[p.key].index(spec))
        n=unrooted(sprite,sprite.height-1)
        if n: failures.append((spec[0],n))
    return failures


def check_banks(layers):
    # 从各层真实水线与地面泛洪，左右相接。水下的反射及浮叶允许断开。
    from collections import deque
    counts={}
    for name,line in dict(ridge=148,far=150,midfar=147,mid=181,main=232,front=269).items():
        a=np.array(layers[name].getchannel("A"))[:line+1]>0
        q=deque((line,int(i)) for i in np.flatnonzero(a[line]))
        while q:
            y,x=q.popleft()
            if not a[y,x]: continue
            a[y,x]=False
            for j in range(max(0,y-1),min(line,y+1)+1):
                for i in ((x-1)%W,x,(x+1)%W):
                    if a[j,i]: q.append((j,i))
        counts[name]=int(a.sum())
    print("水线以上悬空像素",counts)
    assert not any(counts.values())


def save(image,path,scale=1):
    protected=json.loads((ROOT/"art"/"手改清单.json").read_text(encoding="utf-8"))["files"]
    if path.relative_to(ROOT).as_posix() in protected:
        raise ValueError(f"禁止覆盖手改图 {path}")
    path.parent.mkdir(parents=True,exist_ok=True)
    if scale!=1:
        image=image.resize((image.width*scale,image.height*scale),Image.Resampling.NEAREST)
    image.save(path)


def preview(layers,p,target,prefix="final",scale=1):
    for cam in CAMERAS:
        image=compose(layers,p,cam)
        save(image,target/f"{prefix}_cam_{cam}.png",scale)
        if prefix=="final" and cam==0:
            save(image,target/"final_1920.png",4)


def main():
    parser=argparse.ArgumentParser(description="生成巨菌沼泽的独立视差层与 Python 叠图")
    parser.add_argument("--thumbs",action="store_true")
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--review",choices=("r1_before","r1_after","r2_before","r2_after"))
    args=parser.parse_args()
    PREVIEW.mkdir(parents=True,exist_ok=True)
    (PREVIEW/".gdignore").touch()
    if args.thumbs:
        for key in GARDENS:
            palette=Palette(key)
            layers=build(palette)
            check_layers(layers)
            # 原始选稿和源代码留在 thumbs/，后续试色用另一组取景，不能覆盖选稿证据。
            save(compose(layers,palette,35),PREVIEW/"thumbs"/"revisit"/f"thumb_{key}.png")
        return
    palette=Palette(PRESET)
    layers=build(palette)
    check_layers(layers)
    if args.review:
        folder=PREVIEW/"selfcheck"
        if (folder/f"{args.review}_cam_0.png").exists():
            raise FileExistsError("已归档的自查不允许覆写，请换新的轮次目录")
        preview(layers,palette,folder,args.review,4)
        return
    for key,layer in layers.items():
        save(layer,OUT/f"{key}.png")
    if args.preview:
        preview(layers,palette,PREVIEW)
    if args.check:
        check_banks(layers)
        detached=check_floating(palette)
        print("菌体悬空：",detached)
        assert not detached
        for cam in CAMERAS:
            result=check_image(np.asarray(compose(layers,palette,cam)),"block_room")
            print(report(result,f"cam {cam}"))
            assert all(row["level"]!="FAIL" for row in result)


if __name__=="__main__":
    main()
