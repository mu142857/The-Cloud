"""奥斯卡星 · 公共线。原生 480×270，整格绘制，摄影机横移。
在云/运行  "../../../AI Oscar/.venv/bin/python" -B planets/tools/oscar_visit_art.py
预览用同一套图层逐列按镜头合成，厅外不设碰撞。角色、字幕、细雨和镜面在 Godot 里叠。
"""
from pathlib import Path
import sys
from math import sin, cos, pi, sqrt
from random import Random
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / 'AI Oscar'))
from oscarkit.palette import from_lch
from oscarkit.light import Light, lit_plane, smooth_noise

OUT = ROOT / 'planets/art/oscar'
MAP = ROOT / 'art/dev_warp'
PROTECTED = json.loads((ROOT/'art/手改清单.json').read_text())['files']
FONT = ImageFont.truetype(str(ROOT/'fonts/PixelFont_ui.ttf'), 14)
rng = Random(89)
R = rng.randint
pick = rng.choice
C = [from_lch(.211+i*.026, .025+.008*sin(i*pi/19), 284-i*4.1) for i in range(20)]
W = [from_lch(.235+i*.030, .023+.050*sin(i*pi/21), 22+i*3.5) for i in range(21)]
P = [from_lch(.13+i*.032, .02+.028*sin(i*pi/19), 303+i*2.9) for i in range(20)]
V = [from_lch(.205+i*.028, .027+.01*sin(i*pi/18), 239-i*3) for i in range(19)]
rust = (143,65,44)
clear = (0,0,0,0)
def page(w,h=270):
    global im,d
    im=Image.new('RGBA',(w,h))
    d=ImageDraw.Draw(im)
    d.fontmode='1'

def b(x,y,w,h,c):
    if w>0 and h>0: d.rectangle((x,y,x+w-1,y+h-1),c)

def poly(c,*points):
    d.polygon(points,fill=c)

def l(c,*points,n=1):
    d.line(points,fill=c,width=n)

def oval(x,y,rx,ry,c):
    d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=c)

def arc(x,y,rx,ry,c,a=180,z=360,n=1):
    d.arc((x-rx,y-ry,x+rx,y+ry),a,z,fill=c,width=n)

def cord(x,y,u,v,sag,c):
    l(c,*[(i,round(y+(v-y)*t+4*sag*t*(1-t))) for i in range(x,u+1) for t in [(i-x)/(u-x)]])

def fade(a,b,t):
    return tuple(round(u+(v-u)*t) for u,v in zip(a,b))

def arch(x,y,r,h,base,c):
    oval(x,y,r,h,c)
    b(x-r,y,2*r+1,base-y+1,c)

def save(img,path):
    assert str(path.relative_to(ROOT)) not in PROTECTED
    path.parent.mkdir(exist_ok=True,parents=True)
    img.save(path)

def grade(shade=1.,pools=(),depth=0.,surface=False):
    # 用色块分出受光区，保留大面。墙上的水渍按立面拉长。
    a=np.array(im,dtype=float)
    h,w=a.shape[:2]
    y,x=np.mgrid[:h,:w]
    rgb=a[:,:,:3]
    if surface:
        # 墙、漆面和地面各自沿材质走色，不在物件四周加线。
        wall=smooth_noise(h,w,12,48,seed=731)
        stone=smooth_noise(h,w,68,5,seed=234)
        rgb+=np.round(np.where(y>203,stone,wall)*2)[...,None]*2
    rgb*=np.asarray(shade)[...,None]
    for u,v,rx,ry,hue,strength in pools:
        z=np.maximum(0.,1-((x-u)/rx)**2-((y-v)/ry)**2)**2
        z=np.round(z*6)/6
        rgb+=z[:,:,None]*np.asarray(hue)*strength
    if depth:
        sky=np.array(mist,dtype=float)[:h,:1,:3]
        rgb[:]=rgb*(1-depth)+sky*depth
    a[a[:,:,3]==0]=0
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))

def fog(mall):
    page(800)
    top,mid,low=(P[3],(186,126,105),P[2]) if mall else (C[3],(129,155,163),C[3])
    for y in range(270):
        t=min(1,y/108)
        col=fade(top,mid,t*t*(3-2*t)) if y<108 else fade(mid,low,min(1,(y-108)/93))
        b(0,y,800,1,col)
    for i in range(320):
        x,y=R(0,799),R(46,134)
        b(x,y,R(4,44),R(1,3),fade(im.getpixel((x,y))[:3],mid,.12))
    return im.copy()

def skyline(mall):
    # 两层楼的中间留一条亮缝。监楼很远，窗洞密，越远越轻。
    page(800)
    for tier in range(2):
        x=-18
        while x<790:
            w=R(22,52)+tier*18
            y=R(-38,53)+tier*22
            if 268<x<441: y+=43
            col=P if mall else C
            t=7-tier*3
            b(x,y,w,204-y,col[t])
            b(x+w-7,y,7,190-y,col[t-2])
            b(x-1,y,w+2,2,col[t-1])
            b(x+4,y-6,w//3,6,col[t])
            b(x+7,y-R(10,25),1,27,col[t-1])
            if mall:
                for k in range(4):
                    b(x+k*3,y-k*5,w-k*6,5,col[t])
                b(x+w//2,y-43,1,37,W[13])
                b(x+w//2-1,y-29,3,14,col[t])
            for j in range(y+4,176,6+tier*2):
                b(x,j-1,w,1,col[t+1])
                for i in range(x+2,x+w-5,5+tier):
                    c=col[t-1] if R(0,3) else col[t]
                    if R(0,13 if mall else 43)==0: c=W[14] if mall else C[15]
                    b(i,j,2+tier,3+tier,c)
            x+=w+R(3,22)+tier*12
    y=np.arange(270)[:,None]
    return grade(.55+.4*np.exp(-((y-90)/64)**2),depth=.63 if not mall else .48)

def tower(x,y,s):
    # 向外挑出的环形岗楼。筒体、绕塔的栏杆与梯道共用圆心。
    for i in range(-s,s+1):
        z=i/s
        dy=round(5*(1-z*z))
        k=3 if z<-.76 else 5 if z<-.4 else 4 if z<.15 else 3 if z<.7 else 2
        b(x+i,y+dy,1,185-y,C[k])
        if (i+s)%8==0:b(x+i,y+dy,1,185-y,C[k+1])
        for j in (23,44,65,86):
            b(x+i,y+j+dy,1,2,C[1])
            b(x+i,y+j+dy-1,1,1,C[6])
            if i%9 in (1,2,3): b(x+i,y+j+dy+7,1,7,C[1])
    b(x-2,y-61,3,40,C[3])
    b(x-11,y-41,24,1,C[4])
    b(x+10,y-47,1,22,C[3])
    b(x-1,y-61,2,2,rust)
    for i in range(3):
        b(x-12+i*6,y-31-i*3,5,10,C[3])
    poly(C[2],(x-s-15,y-22),(x-s,y-29),(x+s,y-29),(x+s+16,y-22))
    for j in range(-s-11,s+12):
        u=round(4*(1-(j/(s+11))**2))
        b(x+j,y-21+u,1,20,C[2])
        b(x+j,y-17+u,1,10,C[8] if j%10 not in (0,1) else C[3])
        if -18<j<-4 and j%10 not in (0,1): b(x+j,y-16+u,1,6,W[13])
        b(x+j,y-5+u,1,5,C[4])
    for j,k in [(-22,6),(-20,2),(-7,3),(0,2),(3,6),(5,1)]:
        arc(x,y+j,s+16,5,C[k],0,180,2)
    for j in range(-s-16,s+17,5):
        b(x+j,y-8+round(5*sqrt(max(0,1-(j/(s+16))**2))),1,11,C[3])
    for j in (-s-9,s+8):
        b(x+j-2,y+6,6,2,C[16])
        l(C[2], (x+j,y+9),(x+j//2,y+20),n=2)
    b(x-s-6,y+8,1,90,C[3])
    b(x-s-2,y+8,1,90,C[3])
    for j in range(y+8,161,4):b(x-s-6,j,5,1,C[3])

def prison():
    page(960)
    for x,y,w in [(-3,10,149),(167,61,82),(288,-16,139),(425,85,65),(645,63,151),(812,-10,153)]:
        b(x,y,w,180-y,C[4])
        b(x,y,w,2,C[8])
        for j in range(y+5,171,11):
            for i in range(x+2,x+w-6,8):
                b(i,j,6,7,C[2])
                b(i+1,j+1,4,4,C[6] if R(0,18) else C[11])
                b(i+3,j,1,6,C[4])
            b(x,j+8,w,1,C[8])
        b(x,y,5,188,C[3])
        b(x+w-6,y,6,187,C[2])
    tower(222,85,15)
    tower(552,82,22)
    tower(770,100,14)
    for i in (0,5,13):
        cord(395,51+i,540,38+i,23,C[4])
        cord(562,45+i,763,58+i,18,C[5])
    for y in (137,141,145):
        b(0,y,960,1,C[4])
    for x in range(0,960,11): b(x,137,1,9,C[4])
    b(0,146,960,19,C[2])
    b(0,146,960,1,C[8])
    for x in range(0,960,75):
        b(x,151,9,49,C[3])
        l(C[3],(x,166),(x+15,151),n=3)
        b(x+24,149,6,1,C[11])
    y=np.arange(270)[:,None]
    return grade(.62+.42*np.exp(-((y-101)/53)**2),[(538,70,34,20,W[15],.22)],.26,True)

def exchange():
    page(960)
    for x,y,w in [(0,40,55),(70,56,46),(280,53,41),(340,28,68),(420,9,84)]:
        for k in range(4):
            b(x+k*6,y-k*8,w-k*12,174,P[4])
        b(x+w//2,y-50,1,39,W[14])
        for j in range(x+6,x+w,6):
            b(j,y,2,104,P[7])
            for v in range(y+2,153,7):b(j,v,2,3,pick([W[12],W[9],P[4]]))
    for i in range(3):cord(40,16+i*8,360,44+i*5,27,P[3])
    b(0,125,580,60,P[3])
    return grade(depth=.17)

def railings():
    page(1200)
    for x in range(-3,1200,51):
        b(x,161,50,43,C[4])
        b(x,161,50,2,C[9])
        b(x,163,50,2,C[1])
        b(x+2,166,5,28,C[1])
        l(C[3],(x+5,161),(x+5,143),(x,137),n=2)
        for k in range(6):
            u=x+k*9
            arc(u,152,6,7,C[4],0,359)
    for j in (140,146,156): b(0,j,1200,1,C[3])
    return grade(surface=True)

def post(x,y,h,w=18):
    # 柱头和柱身共用朝左的反光面。
    for a,c in [(0,5),(2,7),(5,5),(w//2,3),(w-4,2)]:
        b(x+a,y,w-a,h,C[c])
    for j in (y+3,y+h-32,y+h-6):
        b(x-2,j,w+4,5,C[3])
        b(x-2,j,w//2,4,C[5])
        b(x-2,j,w-1,1,C[7])
        for i in (x+2,x+w-4): b(i,j+2,2,1,C[6])

def ribs(x,y,r,h):
    # 拱背是一个有厚度的铸铁面。沿弧线换面，右半部接窗光。
    for a,z,t in [(180,222,3),(222,286,4),(286,326,5),(326,360,6)]:
        arc(x,y,r,h,C[t],a,z,14)
    arc(x,y,r-10,h-10,C[2],180,285,4)
    arc(x,y,r-11,h-11,C[8],288,360,3)
    arc(x,y,r-1,h-1,C[6],190,255,2)
    for i in (2,5,9,13,16):
        t=pi*(1+(i+1)/20)
        u=x+round((r-6)*cos(t))
        v=y+round((h-6)*sin(t))
        b(u,v,2,2,C[3]); b(u,v,1,1,C[7])

def window(x,y,r,h):
    arch(x,y,r,h,166,clear)
    for k in range(-r+22,r,46):
        top=y-int(h*sqrt(1-(k/r)**2))
        b(x+k,top,3,169-top,C[5]); b(x+k+2,top,1,169-top,C[8])
        for j in (y,145): b(x+k-1,j,5,7,C[3])
    for j in (y,145,165):
        b(x-r,j,r*2,3,C[4]); b(x-r,j,2*r,1,C[8])
    ribs(x,y,r+13,h+13)
    b(x-r,168,2*r,31,C[2])
    b(x-r,168,2*r,5,C[5])
    b(x-r,173,2*r,3,C[3])
    for u in range(x-r+2,x+r-20,53):
        b(u,178,49,17,C[3])

def glyph(x,y,s,scale,c):
    data={'0':[14,17,17,17,17,17,14],'1':[4,12,4,4,4,4,14],
          '2':[14,17,1,6,8,16,31],'3':[30,1,1,14,1,1,30],
          '4':[2,6,10,18,31,2,2]}
    for ch in s:
        for j,row in enumerate(data[ch]):
            for k in range(5):
                if row&(16>>k):b(x+k*scale,y+j*scale,scale,scale,c)
        x+=7*scale

def wings(x,y):
    # 公司的小翅章
    for s in (-1,1):
        for i in range(3):
            l(W[8-i],(x+s*6,y-3+i*3),(x+s*(19-i*4),y-3+i*3))
    for r,c in [(6,W[6]),(5,C[2]),(3,W[10]),(2,C[3])]:
        oval(x,y,r,r,c)

def clock(x,y,r,mall):
    oval(x,y+2,r+3,r+3,W[4])
    oval(x,y,r+3,r+3,W[8])
    arc(x,y,r+3,r+3,W[12],184,287,2)
    oval(x,y,r,r,W[14] if mall else C[14])
    arc(x,y,r,r,W[12] if mall else C[11],182,315,3)
    for j in range(12):
        t=pi*j/6
        l(C[3],*[(x+round(cos(t)*n),y+round(sin(t)*n)) for n in [r-4,r-(8 if j%3==0 else 6)]])
    l(C[1],(x-8,y-6),(x,y),(x+10,y-11),n=2)
    oval(x,y,2,2,W[5]);b(x,y,1,1,W[13])

def panel(x,y,w,h):
    d.rounded_rectangle((x,y,x+w,y+h),radius=4,fill=C[2])
    d.rounded_rectangle((x,y,x+w-2,y+h-3),radius=4,fill=C[4])
    b(x+4,y,w-9,2,C[7])
    poly(C[5],(x+4,y+2),(x+w//3,y+2),(x+w//3-13,y+h-4),(x+3,y+h-4))
    for i in [x+5,x+w-7]:
        for j in (y+5,y+h-7): b(i,j,2,1,W[10])

def station(mall):
    # 候车棚和铁轨在车后，车走了还能看见对岸。
    window(176,94,193,96)
    for k in range(4): b(0,175+k*6,378,2,C[k+2])
    for j in [0,6]:
        cord(-3,4+j,236,10+j,24,C[2])
    for x in [61,211]: b(x,0,3,46,C[1])
    panel(36,37,200,35)
    b(74,44,1,22,W[7]);glyph(45,48,'02' if mall else '04',2,W[14])
    l(W[12],(209,53),(223,53),(217,49));l(W[12],(223,53),(217,57))
    b(287,0,5,31,C[1]);b(288,0,1,31,C[6])
    clock(289,48,22,mall)
    post(367,0,205,21)
    for j in range(3):
        b(384+j*4,72,3,120,C[1])
        b(384+j*4,72,1,120,C[4])
    b(350,150,13,55,C[1]);b(350,151,13,1,C[6])
    for j,col in enumerate((C[3],V[13],C[2])):
        oval(356,158+j*10,4,4,C[0]);oval(356,158+j*10,2,2,col)

def folders(x,y,w,h):
    for i in range(0,h-7,12):
        j=x
        while j<x+w-7:
            k=R(2,5)
            t=R(2,6)
            m=R(0,3)
            col=pick((V,W,C,W))
            b(j,y+i+m,k,11-m,col[t])
            b(j,y+i+3+m,k-1,2,col[t+3])
            b(j,y+i+8,k-1,1,col[t+2])
            j+=k+1
        b(x-3,y+i+11,w+3,2,C[0]);b(x-3,y+i+10,w+3,1,W[5])

def lamp(x,y):
    b(x-1,0,2,y-8,C[1])
    b(x-4,y-11,9,6,C[2])
    oval(x,y,8,5,W[13]);oval(x,y,5,4,W[18])
    poly(C[3],(x-13,y),(x-7,y-6),(x+6,y-6),(x+13,y))
    b(x-12,y,25,1,W[8]);b(x-6,y-5,6,1,C[6])

def office():
    # 深凹票亭。登记员的衣摆藏在台面以后。
    arch(516,91,117,79,203,C[3])
    ribs(516,91,117,79)
    arch(516,95,99,67,178,W[1])
    for x in [423,467,565]:
        folders(x,84,44,67)
    for i in range(4):
        for j in range(3):
            x=500+i*16;y=95+j*13
            b(x,y,15,12,W[4]);b(x+3,y+2,9,4,W[7]);b(x+4,y+8,7,1,W[2])
    for x in range(419,612,4):b(x,59,2,16,C[1])
    for x in (404,614):post(x,90,115)
    b(422,153,191,47,W[2])
    for i in range(6):
        x=424+i*31
        b(x,160,30,34,W[3])
        b(x,160,2,34,W[5])
        b(x+2,160,28,4,W[2])
    b(421,194,192,5,W[4])
    for x in [448,580]:
        b(x,76,5,78,C[2]);b(x+1,76,1,78,W[8])
    lamp(488,97)
    panel(437,46,158,29)
    b(427,150,178,4,W[3]);b(422,153,191,5,C[1]);b(420,153,195,1,W[10])
    for x,y in [(427,124),(586,100)]:
        b(x,y,19,25,W[9])
        for k in range(5):b(x+2,y+5+k*3,R(4,15),1,W[5])
        b(x+8,y,3,2,rust)
    # 台灯和传声孔
    l(W[7],(554,151),(568,124),(559,117),n=2)
    poly(V[6],(548,122),(554,113),(561,115),(565,125))
    l(W[14],(548,122),(564,125))
    b(552,124,9,1,W[19])
    for k in range(9):b(461+R(-2,2),150-k*2,26+R(0,4),2,W[R(4,10)])
    wings(518,179)
    # 取号机，纸头向下卷起
    post(633,0,204,20)
    for x in [658,664]:
        l(C[3],(x,0),(x,91),(x+9,103),(x+9,128),n=3)
        l(C[6],(x,0),(x,91),(x+9,103),(x+9,128))
    d.rounded_rectangle((667,122,703,205),5,fill=C[1])
    d.rounded_rectangle((669,123,699,202),4,fill=V[3])
    b(669,129,1,67,V[6]);b(699,130,3,67,C[0])
    b(672,131,24,13,C[0]);glyph(679,134,'03',1,W[15])
    b(671,151,26,5,C[1]);b(674,155,19,1,W[9])
    poly(W[14],(678,155),(691,155),(690,162),(693,167),(679,167),(677,163))
    for j in [157,159,162]:b(680,j,7,1,W[8])
    for j in (178,181,184,187):b(674,j,20,1,C[1])
    oval(685,119,3,3,rust);b(679,121,13,2,C[1])

def seat(x,y):
    for k in (x+9,x+94):
        l(C[1],(k+4,y-27),(k,y-10),(k-5,y),n=4)
        l(C[4],(k+4,y-27),(k,y-10),(k-5,y))
        b(k-9,y,12,2,C[1])
    for i in range(7):
        v=y-40+i*4
        b(x,v,106,4,W[3 if i<5 else 4])
        b(x,v,106,3,W[4 if i<5 else 6])
        b(x,v,106,1,W[6 if i<5 else 8])
        for j in range(8):b(x+R(1,98),v,5,1,W[R(4,7)])
    for k in (x,x+52,x+103):
        b(k,y-25,3,14,C[1])
        b(k-1,y-27,5,3,C[2]);b(k-1,y-27,5,1,C[8])
        arc(k+1,y-23,4,5,C[2])

def bouquet():
    # 花纸、麻绳、折出来的花瓣。小小的一块旧红色。
    poly(W[9],(828,164),(838,158),(877,187),(872,191))
    poly(W[6],(828,164),(861,181),(873,191),(843,185))
    poly(W[11],(839,160),(853,158),(867,184))
    l(W[14],(844,164),(867,184))
    l(rust,(861,181),(858,187),n=2)
    for i in range(18):
        x,y=R(820,852),R(145,171)
        l(V[4],(x,y),(847,169))
        poly(V[R(4,7)],(x,y),(x+6,y+3),(x+10,y+12))
    for x,y in [(834,154),(844,159),(830,165),(840,166),(826,157),(851,152)]:
        oval(x,y,4,3,(85,42,45))
        for i in range(9):
            b(x+R(-4,3),y+R(-4,1),R(2,4),2,pick([(124,59,54),(179,91,74),(152,72,66),W[12]]))
        b(x,y-3,3,1,W[16])
    poly(W[15],(849,168),(858,165),(860,171),(851,174))

def kiosk():
    # 商业城：带卡卡币浮雕的铜质行情机。
    b(389,0,93,205,P[1])
    for x in range(391,480,6):b(x,0,2,199,W[3])
    for i in [0,4,8]:
        arc(434,78,44+i,44+i,W[6-i//4])
    for u in [401,467]:
        b(u,0,2,41,W[5]);b(u-2,15,6,5,W[8])
    wings(434,17)
    b(396,107,76,95,C[1])
    for r,t in [(39,1),(37,6),(35,2),(33,8),(31,4),(26,9),(25,4)]:
        oval(434,77,r,r,W[t])
    for j in range(36):
        t=j*pi/18
        b(433+round(cos(t)*29),76+round(sin(t)*29),2,2,W[10])
    for u,c in [(2,W[1]),(0,W[12])]:
        l(c,(426+u,62),(426+u,92),n=4)
        l(c,(444+u,62),(426+u,77),(444+u,92),n=4)
        for j in [62,92]: b(422+u,j,11,2,c);b(440+u,j,9,2,c)
    b(402,118,65,54,W[6]);b(403,119,63,52,C[1])
    for j in range(6):
        for x in range(406,437,4):
            b(x,123+j*8,3,4,pick([C[5],C[8],C[6]]))
        for x in range(445,464,4):
            b(x,123+j*8,2,4,V[9] if j%3 else rust)
    wings(434,186)
    b(390,198,90,8,C[1])

def phone(x,i):
    # x 为隔间中轴，远端玻璃后的空椅和第二只听筒低两档。
    arch(x,86,65,53,204,C[3])
    ribs(x,86,65,53)
    arch(x,91,49,41,172,C[3])
    for k in range(-43,45,11):
        b(x+k,91,2,70,C[2])
    for y in (93,122,149):b(x-48,y,97,2,C[2])
    b(x-48,96,96,1,C[6])
    # 玻璃那头的椅背
    d.rounded_rectangle((x+5,129,x+29,156),radius=4,fill=C[2],outline=C[4])
    b(x+10,132,15,2,C[3])
    b(x+36,109,6,22,C[2])
    for j in [109,127]:b(x+34,j,9,5,C[2])
    # 玻璃后方的远廊，旧防护膜上成片的斜反光。
    for u in range(-44,45,15):
        b(x+u,97,11,3,C[6 if i==1 else 9])
        b(x+u,100,11,2,C[5])
        b(x+u,150,10,2,C[2])
    for k,width in [(-4,9),(9,2),(40,4)]:
        for j in range(90,154):
            x0=k-(j-90)//2
            for m in range(max(-47,x0),min(47,x0+width)):
                old=im.getpixel((x+m,j))[:3]
                b(x+m,j,1,1,fade(old,C[13],.10))
    # 玻璃后有深廊，椅背在另一道灯下。
    for j in range(99,152):
        for k in range(-43,44):
            u=k+(j-97)*.28
            if -12<u<27 and i!=1:
                tint=.22 if u<18 else .09
                b(x+k,j,1,1,fade(im.getpixel((x+k,j))[:3],V[10],tint))
    for k in (4,30):
        b(x+k,131,1,20,C[6])
    l(C[7],(x+4,131),(x+6,128),(x+27,128),(x+30,131))
    if i==2:
        # 留在椅背上的围巾
        poly(W[5],(x+17,126),(x+21,126),(x+25,130),(x+26,150),(x+20,150),(x+20,133))
        for j in [134,145,148]:b(x+21,j,5,1,W[8])
    # 气孔、玻璃压条和刻痕
    for k in range(-4,5):
        for v in range(-4,5):
            if k*k+v*v<17:b(x+k*2,124+v*2,1,1,C[1])
    for y in (87,155,158,187,200):
        b(x-49,y,99,4,C[1]); b(x-49,y,99,1,C[7])
    if i==2:
        for j in (146,142,136,131,123,119,115,104):
            b(x+27,j,R(6,11),1,W[11])
        l(W[13],(x+28,101),(x+30,98),(x+32,101))
    # 黑胶螺旋线和带厚度的旧听筒
    d.rounded_rectangle((x-45,105,x-22,148),3,fill=V[3])
    b(x-44,106,19,39,V[6]);b(x-39,110,11,4,C[0])
    for j in range(4):
        for k in range(3):
            u=x-39+k*4;v=122+j*4
            b(u,v,3,3,C[2]);b(u,v,2,2,C[9])
    for j in (116,141):
        b(x-40,j,13,1,C[2])
    cord(x-31,147,x-14,143,9,C[0])
    for j in range(6):b(x-21+2*j,155-j*2,1,3,C[1])
    if i==1:
        poly(W[8],(x+13,122),(x+33,120),(x+35,146),(x+16,148))
        for j in range(5): l(W[5],(x+17,127+j*3),(x+30,126+j*3))
        poly(W[6],(x+29,139),(x+38,140),(x+37,151),(x+28,150))
        b(x+21,122,4,2,rust)
    if i==3:
        b(x+29,61,6,5,C[0]);b(x+30,62,4,3,V[5])
        b(x+15,150,20,5,W[8])
        l(W[4],(x+16,150),(x+24,153),(x+33,150))
    # 听筒中间拱起，露出挂钩和金属背板。靠上那只喇叭接一段高光。
    for offset,col in [(2,(87,56,64)),(0,(111,48,41) if i!=3 else (143,59,42))]:
        u=x-19+offset
        poly(col,(u-3,110),(u+4,111),(u+8,117),(u+8,135),(u+3,142),
             (u-3,142),(u,134),(u+2,131),(u+2,119),(u-3,116))
        for j in [109,136]:
            d.rounded_rectangle((u-6,j,u+2,j+7),2,fill=col)
            b(u-6,j+1,2,6,C[2] if offset else W[6])
            if offset==0:
                b(u-4,j,5,1,(199,116,82))
                b(u-4,j+6,4,2,(83,41,38))
    l((175,84,64),(x-18,110),(x-13,116),(x-13,131))
    b(x-13,117,1,3,(214,135,93))
    for k in range(6):
        b(x-31+k*3,146+(k*(5-k)),2,1,C[6])
    panel(x-24,52,48,27)
    glyph(x-11,59,'0'+str(i),2,W[13] if i!=3 else W[16])
    b(x-27,85,55,2,C[15] if i!=1 else C[7])
    b(x-51,161,102,36,C[2])
    for j in (166,194): b(x-48,j,96,1,C[4])
    for j in range(10): b(x-22+j*5,174,2,9,C[1])
    b(x-54,153,110,4,C[1]);b(x-54,153,110,1,V[10])
    for u in (x-48,x+44):
        for y in (88,151,162,192):
            b(u,y,3,2,C[0]);b(u,y,2,1,C[7])
    b(x-47,162,95,2,C[0])
    # 固定圆凳
    oval(x+8,204,17,3,C[0])
    b(x+3,181,10,22,C[1]);b(x+4,181,2,21,C[4]);b(x+10,181,1,20,C[3])
    oval(x+8,201,10,2,C[3]);oval(x+8,180,19,4,C[0])
    b(x-11,176,39,5,W[2]);oval(x+8,175,19,3,W[6])
    arc(x+8,175,19,3,W[10],180,345)
    b(x-10,178,8,1,W[4])

def utility():
    # 右侧封口，红色搪瓷牌下是老管道。右边无门。
    post(1354,0,207,25)
    for x in [1389,1401,1424]:
        b(x,0,10,203,C[1]); b(x+3,0,3,203,C[4]);b(x+3,0,1,203,C[6])
        for j in (23,78,174):
            b(x-2,j,14,9,C[2]);b(x-2,j,14,1,C[5])
    panel(1385,95,45,54)
    oval(1407,116,13,13,(130,49,39))
    b(1398,114,19,5,W[14])
    b(1395,135,25,1,W[8]);b(1399,138,17,1,W[8])

def platform(w,mall):
    y,x=np.mgrid[:270,:w]
    sources=[Light(307,142,50,radius=73)]
    if mall:
        sources.append(Light(431,82,60,radius=128))
    else:
        sources.extend([Light(501,140,48,radius=91),Light(810,82,60,power=1.8,radius=150)])
        sources.extend(Light(u,97,58,radius=87) for u in (1035,1165,1295))
    floor=lit_plane(y>=203,C[4],normal=(0,-1,0),lights=sources,center=.55,
                    step=.029,gain=.127,noise=smooth_noise(270,w,80,6,seed=212),noise_amp=.94)
    im.alpha_composite(Image.fromarray(floor))
    for j in [204,217,232,258]:
        for k in range(0,w,93):
            t=im.getpixel((k,j))[:3]
            b(k,j,92,1,fade(t,C[1],.35))
            b(k+j%13,j-4,1,4,fade(t,C[1],.29))
    b(0,212,356,2,W[8])
    b(0,218,w,1,C[7])
    # 灯在水磨石上铺开的几条浮光。
    for u,t,rx in [(309,W,37),(443,W,31),(497,W,53),(707,V,17),(812,C,101),(1020,C,27),(1165,V,46),(1293,V,63)]:
        if u>=w: continue
        for y in range(208,218):
            for x in range(u-rx,min(w,u+rx)):
                k=(1-abs(x-u)/rx)*(.55 if y in (210,216) else 1)
                b(x,y,1,1,fade(im.getpixel((x,y))[:3],t[10],.64*k))
        for i in range(23):
            b(u+R(-rx//2,rx//2),R(212,218),R(1,8),1,t[R(5,8)])
    for x in range(0,w,5):
        b(x,208,2,1,C[7] if x>358 else C[2])
    for i in range(w//2):
        x=R(0,w);y=R(211,268)
        b(x,y,R(1,7),1,fade(im.getpixel((min(w-1,x),y))[:3],C[pick([2,5,7])],.45))
    for x,rx in [(373,25),(513,125),(685,18),(844,69),(1043,29),(1174,29),(1303,29),(1400,55)]:
        oval(x,207,rx,2,C[3])

def hall(mall):
    w=480 if mall else 1440
    page(w)
    # 小奥斯卡的分档布光。墙面与地面分开，反光在地上横向展开。
    sources=[Light(152,42,105,radius=174)]
    if mall:
        sources.append(Light(435,72,60,radius=72))
    else:
        sources.extend([Light(488,97,86,radius=100), Light(810,96,115,radius=175)])
        sources.extend(Light(u,89,48,power=.64,radius=74) for u in (1035,1165,1295))
    y,x=np.mgrid[:270,:w]
    wall=lit_plane(y<205,C[3],lights=sources,gain=.18,step=.033,center=.33,
                   noise=smooth_noise(270,w,23,74,seed=85),noise_amp=.76)
    im.paste(Image.fromarray(wall))
    station(mall)
    pools=[(291,49,43,43,W[12],.11),(161,65,177,72,C[7],.10)]
    if mall:
        kiosk()
        pools.extend([(433,75,82,111,W[14],.24),(430,139,35,39,V[11],.1)])
    else:
        window(808,103,164,82)
        b(628,93,42,110,C[2])
        office()
        seat(790,205)
        bouquet()
        post(950,0,206,22)
        for i in range(3):
            x=1035+i*130
            phone(x,i+1)
            post(x-64,84,119,13)
            pools.append((x,109,55,78,C[15],(.13,.25,.34)[i]))
            pools.append((x,86,44,11,V[16],(.05,.18,.28)[i]))
        utility()
        # 顶部平行的细管与挂架
        for j,t in [(9,4),(14,3),(18,5)]:
            b(962,j,437,2,C[t]);b(965,j+2,437,1,C[0])
        for x in (976,1102,1234,1363):
            b(x,5,6,46,C[1]);b(x+1,6,1,38,C[4])
            b(x-4,22,14,4,C[2]);b(x-4,23,14,1,C[5])
        for y in [0,5,9]:
            cord(882,11+y,1102,8+y,24,C[1])
            cord(1102,8+y,1366,11+y,17,C[1])
        for u in (1035,1165,1295):
            pools.append((u,186,56,48,V[11],.10))
        pools.extend([(486,111,88,60,W[17],.27),(558,138,34,29,W[15],.38),
                      (516,55,98,54,W[13],.1),(684,141,28,42,W[9],.13),
                      (836,166,87,60,V[12],.10)])
    platform(w,mall)
    # 水渍顺着接缝落下。大半留给暗面。
    for x in (400,633,958,1099,1232,1369):
        for i in range(17):
            u=x+R(-12,12);j=R(30,197)
            for v in range(j,min(199,j+R(4,34))):
                if 0<=u<w and im.getpixel((u,v))[3]:
                    b(u,v,1,1,fade(im.getpixel((u,v))[:3],C[1],.35))
    light=.91+.11*np.exp(-((y-102)/78)**2)
    light+=.12*np.exp(-((y-212)/6)**2)
    if not mall:
        # 大窗把冷光投到两旁的立柱和石地上。
        pools.extend([(797,103,198,155,(68,108,128),.24),(813,228,182,91,V[10],.20)])
    return grade(light,pools,surface=True)

def coach():
    # 保持母星列车的门洞锚点，重新绘制弧形车顶、搪瓷腰线、车窗和吊环。
    page(400,132)
    d.rounded_rectangle((0,1,399,121),10,fill=V[3])
    for y,k,x in [(2,6,9),(3,8,6),(6,7,3),(10,5,2),(12,4,1),(15,6,1)]:
        b(x,y,400-2*x,3,V[k])
    for y,k,h in [(17,6,46),(63,7,7),(70,5,16),(86,4,20),(106,3,9)]:
        b(1,y,398,h,V[k])
    b(1,67,398,2,W[10])
    for x in range(9,393,47):
        b(x,70,1,36,V[4])
        for j in (72,103): b(x-1,j,2,1,V[6])
    for x in [80,127,174,221,268]:
        d.rounded_rectangle((x-2,24,x+38,61),4,fill=V[8])
        d.rounded_rectangle((x-2,23,x+38,59),4,fill=W[5])
        b(x,25,37,24,W[8])
        b(x+1,26,35,5,W[12])
        b(x+1,26,24,2,W[15])
        b(x,31,37,5,W[10])
        for k in [6,17,28]:
            b(x+k,29,1,9,W[2]);arc(x+k,39,2,3,W[2],0,359)
        if x in (127,174,268):
            u=x+(25 if x==127 else 11)
            oval(u,44,5,5,W[1])
            poly(W[1],(u-8,58),(u-6,48),(u,44),(u+8,49),(u+12,58))
            arc(u,44,5,5,W[6],190,260)
        if x==80:
            poly(W[2],(x+4,58),(x+5,51),(x+13,44),(x+18,39),(x+23,40),(x+25,46),(x+25,58))
            l(W[8],(x+6,51),(x+17,39),(x+20,39))
        m=3+(x*3)%10
        for j in [m,m+6]:
            l(W[7],(x+j,55),(x+j+9,46))
        b(x+1,57,34,1,W[6])
    for x in (24,318):
        b(x-5,16,46,100,V[4]);b(x-3,19,42,95,V[7])
        b(x-2,20,40,94,V[3])
        b(x,22,36,91,W[5])
        for k in (23,25,31,66,71,93,101,110):
            b(x,k,36,3,W[9 if k<28 else 3])
        for k in (3,20):
            b(x+k,34,13,29,C[1]);b(x+k+1,35,11,26,C[4])
        b(x+17,33,2,61,W[2])
        if x>300:
            for k in [0,18]:
                b(x+k,22,17,91,V[3]);b(x+k+2,28,13,39,C[1]);b(x+k+4,30,9,34,W[7])
                b(x+k+4,48,9,15,W[4])
        else:
            b(x,28,36,2,W[16])
            b(x+2,112,33,1,W[14])
    wings(195,88)
    b(10,116,380,11,C[0])
    for x in (30,294):
        b(x,117,69,3,C[3]); b(x+6,121,50,2,C[2])
    b(1,97,3,5,rust)
    y,x=np.mgrid[:132,:400]
    shade=.92+.14*np.exp(-((y-34)/40)**2)+.08*np.cos((x-69)/56)
    return grade(shade,[(43,42,43,95,W[17],.23),(44,109,30,10,W[16],.33)],surface=True)

def closeup(mall):
    page(480 if mall else 1776)
    for x in (370,846,1332,1688):
        # 不封顶，吊索仅从局部伸入镜头。
        for i in (0,6):
            cord(x-93,-9,x+65,-4,17+i,C[2])
        b(x,0,12,14,C[2])
        l(C[2],(x+7,21),(x+36,-2),n=4)
        b(x+3,0,4,22,C[3])
    for x in (-8,1710):
        b(x,258,71,6,C[2]);b(x,258,71,2,C[5])
        for u in (x+3,x+62):
            b(u,253,6,17,C[2]);b(u,253,5,2,C[5])
    return im.copy()

def previews(mall, layers):
    # 在每个候选取景点分别采样。供设计稿审图，不替代 Godot 截图。
    width=480 if mall else 1440
    def camera(left, seconds=None):
        page(480)
        for name,rate,img in layers:
            if name=='front': continue
            shift=round(left*rate)
            im.alpha_composite(img,(-shift,0))
            if name=='mid' and not mall:
                # 对照 oscar_hall 的探照灯初始位置。
                if seconds is not None:
                    for i in range(18):
                        u=round((i*960/18+13-2.5*seconds)%960)-shift
                        if not -10<=u<=490:continue
                        frame=int(8*(seconds/1.74+i*.31))%8
                        im.alpha_composite(people[frame,i%10],(u-7,135))
                end=431 if seconds is None else 431+round(51*sin(seconds*.42))
                for j in range(4):
                    f=Image.new('RGBA',im.size)
                    w=33-6*j
                    ImageDraw.Draw(f).polygon([(519-shift,89),(524-shift,89),(end+w-shift,165),(end-w-shift,165)],(189,214,227,14))
                    im.alpha_composite(f)
                if seconds is not None:
                    f=Image.new('RGBA',im.size)
                    brush=ImageDraw.Draw(f)
                    for j in range(480):
                        y=int((j*147.735 + seconds*114)%194)-10
                        u=int((j*401.843+y*.2)%960)-shift
                        if 0<u<480:
                            brush.line((u,y,u+1,y+6),fill=(181,196,201,19))
                    im.alpha_composite(f)
            if name=='stage':
                im.alpha_composite(car.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(-46-left,85))
                d.text((142-left,54),'商业城' if mall else '探监区',font=FONT,fill=W[15],anchor='mm')
                if not mall:
                    d.text((516-left,60),'探监登记',font=FONT,fill=W[15],anchor='mm')
                    guard=Image.open(ROOT/'art/characters/empire_cha/empire_cha.png').convert('RGBA')
                    im.alpha_composite(guard.crop((0,0,80,42)).transpose(Image.Transpose.FLIP_LEFT_RIGHT),(495-left,111))
        # 模拟场景的局部镜面，仅供选图。
        a=np.asarray(im).copy()
        for step in range(1,52):
            mirror=a[round(219-step*(1+.018*step)),:,:3]
            a[218+step,:,:3]=np.clip(a[218+step,:,:3]*(.56+.0053*step)+mirror*np.array([.78,.86,.97])*(.49-.006*step),0,255)
        shot=Image.fromarray(a)
        shot.alpha_composite(layers[-1][2],(-round(left*layers[-1][1]),0))
        return shot.convert('RGB')
    loc='central' if mall else 'visit'
    strip=Image.new('RGB',(width,270))
    for x in range(0,width,480):
        strip.paste(camera(x),(x,0))
    save(strip,OUT/(loc+'.png'))
    if not mall:
        # 单独保留候见厅在镜头正中的原生画面。
        save(camera(280).resize((1440,810),Image.Resampling.NEAREST),ROOT/'planets/docs/奥斯卡探监区_登记.png')
        save(camera(577).resize((1440,810),Image.Resampling.NEAREST),ROOT/'planets/docs/奥斯卡探监区_候见厅.png')
    save(camera(0 if mall else 577).resize((160,90),Image.Resampling.BOX),MAP/('home__oscar_'+loc+'.png'))
    return camera

def build(mall):
    global mist
    rng.seed(301 if mall else 794)
    mist=fog(mall)
    loc='central' if mall else 'visit'
    layers=[('sky',0,mist),('far',.21,skyline(mall)),
            ('mid',.50,exchange() if mall else prison())]
    if not mall:layers.append(('fence',.74,railings()))
    layers.extend([('stage',1,hall(mall)),('front',1.32,closeup(mall))])
    for name,_,img in layers:save(img,OUT/loc/(name+'.png'))
    return previews(mall,layers)

def pan(camera):
    """仅用于逐层横移检查。不开引擎，不触碰存档。"""
    global people
    tex=Image.open(ROOT/'art/city/hood_11.png').convert('RGBA')
    people={}
    for i in range(8):
        for k in range(10):
            a=np.array(tex.crop((i*14,k*11,i*14+14,k*11+11)))
            a[:,:,:3]=a[:,:,:3].astype(float)*np.array([84,98,104])/255
            people[i,k]=Image.fromarray(a[:,::-1])
    frames=[]
    for step in range(201):
        stops=[(0,0),(11,0),(60,280),(70,280),(116,575),(136,575),(186,960),(200,960)]
        for (a,x),(b,y) in zip(stops,stops[1:]):
            if a<=step<=b:
                u=(step-a)/(b-a)
                pos=round(x+(y-x)*u*u*(3-2*u))
                break
        frame=camera(pos,step*.06)
        if step==0:
            atlas=Image.new('RGB',(480,270*5))
            for i,p in enumerate([0,274,480,575,960]):atlas.paste(camera(p),(0,270*i))
            palette=atlas.quantize(256)
        frames.append(frame.quantize(palette=palette,dither=Image.Dither.NONE))
    frames[0].save(ROOT/'planets/docs/奥斯卡探监区_横移预览.gif',save_all=True,
                   append_images=frames[1:],duration=60,loop=0,optimize=False,disposal=1)

if __name__=='__main__':
    car=coach()
    save(car,OUT/'coach.png')
    visit=build(False)
    central=build(True)
    if '--pan' in sys.argv:pan(visit)

    if '--proof' in sys.argv:
        # 按原生视口检查前后景，并与冰脉城的室内光对照。
        proof=Image.new('RGB',(968,826),C[1])
        reference=Image.open(ROOT/'art/snow_spindle/_preview/final_cam_玻璃廊.png')
        for n,shot in enumerate([central(0),visit(0),visit(275),reference,visit(577),visit(960)]):
            proof.paste(shot,((n%2)*488,(n//2)*278))
        proof.resize((1936,1652),Image.Resampling.NEAREST).save('/tmp/oscar_proof.png')

