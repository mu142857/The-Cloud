"""早上通铺门口那一小堆灶火：三块石头架一片陶鏊子，上头烙着饼，大坑二坑在旁边吃早饭。在 cloud_steam 下跑 python3 -B ../云/tools/sand_town/街影/早饭火.py
出 云/art/sand_town/街影/早饭火/ 两张，都是 12 格一排、100 毫秒一格：早饭火.png（36×46，鏊子、石头、火、热气）、早饭火_光.png（104×64，加亮的，照在墙和地上）。
早饭火_试.png 是贴在街上的样子。scripts/breakfast_fire.gd 画。"""
import math, numpy as np; from PIL import Image
D='../云/art/sand_town/街影/早饭火/'; N=12; W,H=36,46; GW,GH=104,64
def 噪(i,k): v=math.sin(i*12.9898+k*78.233)*43758.5453; return v-math.floor(v)
def 椭(cx,cy,rx,ry): y,x=np.mgrid[0:H,0:W]; return ((x+.5-cx)/rx)**2+((y+.5-cy)/ry)**2
def 涂(a,m,c,al=255): a[m]=(*c,al)
def 一格(f):
    a=np.zeros((H,W,4),np.uint8); y,x=np.mgrid[0:H,0:W]; w=2*math.pi*f/N
    # 热气：三团，从饼上往上飘，循环接得上
    for k in range(3):
        t=(f/N+k/3)%1; cx=18+2.4*math.sin(2*math.pi*(t+k*.37))+t*3; cy=29-t*24; r=1.6+3.0*t
        m=椭(cx,cy,r*1.15,r)<1+.35*np.sin(x*1.3+y*1.7+k); 涂(a,m&(a[...,3]==0),(236,190,158),int(92*(1-t)**1.3)//13*13)
    # 火：几条火舌，各跳各的，都从柴上长出来
    for cx,h,p,s in ((12.5,9,0,1),(18.5,12,2.1,2),(24,8,4.0,1)):
        hh=h*(.78+.24*math.sin(w*s+p)+.10*math.sin(w*3+p*2)); lean=1.3*math.sin(w*s+p*1.7)
        u=np.clip((43-y)/hh,0,1); mid=cx+lean*u*u; half=4.3*(1-u)**.7*(1+.25*np.sin(u*5+w*s))
        for grow,c in ((1.0,(196,64,22)),(.72,(238,122,34)),(.36,(255,206,104))): 涂(a,(abs(x+.5-mid)<half*grow)&(u<(.55+.45*grow))&(y<=43),c)
    # 柴：两根，露着头，头上有炭
    for x0,y0,x1,y1 in ((5,44,20,41),(31,44,17,41)):
        for i in range(16):
            px=round(x0+(x1-x0)*i/15); py=round(y0+(y1-y0)*i/15); a[py,px]=(96,48,30,255); a[min(py+1,H-1),px]=(58,26,20,255)
            if i>8: a[py,px]=((232,104,34,255),(255,164,64,255),(188,60,24,255))[int(噪(i+x0,f//2)*3)]
    # 石头：三块，不一样大，朝火那边亮
    for cx,cy,rx,ry,dx in ((7,40.5,4.6,4.4,1),(29,40,4.9,5.0,-1),(18,43.6,3.6,2.4,0)):
        m=椭(cx,cy,rx,ry)<1.0+.12*np.sin(x*2.1+y*1.3+cx); m&=y<H
        涂(a,m,(92,50,38)); 涂(a,m&(((x+.5-cx)*dx if dx else -(y-cy))>rx*.15),(134,70,44)); 涂(a,m&(((x+.5-cx)*dx if dx else -(y-cy)*1.5)>rx*.58),(214,116,58)); 涂(a,m&(y+.5-cy>ry*.55),(62,32,27))
    # 鏊子：一片浅陶盘，底下被火舔着；上头两张饼，一张鼓着
    lit=math.sin(w*2+1)>-.1
    for r,(l,c) in enumerate(((7,(150,88,60)),(7,(104,56,41)),(9,(150,72,40) if lit else (132,62,38)),(12,(214,104,44) if lit else (190,88,40)))): a[33+r,l:36-l]=(*c,255)
    a[33,7:11]=(196,128,88,255); puff=1 if f in (4,5,6,7) else 0
    a[32,9:17]=(206,150,92,255); a[31,10:16]=(236,190,128,255); a[31,12]=(170,104,62,255)
    a[32,19:28]=(206,150,92,255); a[31,20:27]=(236,190,128,255); a[31,24]=(170,104,62,255)
    if puff: a[30,21:25]=(246,208,150,255)
    return a
def 光(f):
    y,x=np.mgrid[0:GH,0:GW]; w=2*math.pi*f/N; k=.93+.05*math.sin(w)+.035*math.sin(w*3+1.2)
    d=np.hypot((x+.5-GW/2)/(GW/2),(y+.5-(GH-14))/(GH-14))/k; d+=.045*np.sin(x*.31+y*.17)+.035*np.sin(x*.13-y*.41)
    v=np.clip(1-d,0,1)**1.5; v[y>=GH-4]*=.75; q=np.floor(v*9)/9
    return np.dstack([(q*c).round() for c in (134,62,18)]+[np.full((GH,GW),255)]).astype(np.uint8)
Image.fromarray(np.hstack([一格(f) for f in range(N)])).save(D+'早饭火.png'); Image.fromarray(np.hstack([光(f) for f in range(N)])).save(D+'早饭火_光.png')
