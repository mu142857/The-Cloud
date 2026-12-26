"""镇西。使用原飞碟的高度板、机件、材质和逆光，不改旧工程。"""
from math import sin, cos, pi, tau
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'art/newlook/west'
sys.path[:0] = [str(ROOT.parent/'云/tools/sand_town/大秤'),
                str(Path.home()/'Desktop/程序programs/AI Oscar')]
from oscarkit.pixel import save_rgba
from 画 import F, 漆, 白铁, 锈铁, 黄铜, 黑洞, 绳, 照, 壳, 帽檐, 铆, 补丁, 掉漆, 缝, 眼座, 眼, 眼皮


def cap(s, x, y, w, h, z, mat=漆, light=0):
    s.stone(x, y, w, h, min(h, w)*.67, mat, z, light, 2.45, .035)


def pipe(s, points, width, z, mat=漆, end=None):
    s.tube(points, width, end, mat, z, .035)


def dog(f):
    # 铜鼻朝地。远侧的腿先落，肩和腰各自上下动。
    s = F(108, 66, 64)
    a = f%12*tau/12
    sniff = f>=12
    y = 36+round(1.4*cos(a*2)) if not sniff else 38
    def leg(x, hind, far):
        t = a+(hind+far)*pi+hind*.46
        paw = x+10*cos(t) if not sniff else x+(-7 if far else 6)
        foot = 62-max(0, sin(t))*8 if not sniff else 62
        knee = x+(-8 if hind else 7)+(paw-x)*.47
        heel = paw+(6 if hind else -4)
        z = 2 if far else 37
        pipe(s, [(x,y),(knee,47)], 9, z, 漆, 6)
        pipe(s, [(knee,47),(heel,foot-5),(paw,foot)], 5, z+1, 锈铁, 3)
        pipe(s, [(knee+2,46),(heel+2,foot-5)], 2, z+4, 白铁)
        cap(s, knee,47,4,4,z+6)
        cap(s, paw-2,foot,6,2.7,z+4)
        if not far:
            cap(s,x,y,8,8,44)
            cap(s,x,y,4,4,50,锈铁)
            铆(s,x,y,t=.16)
    leg(42,0,1)
    leg(73,1,1)
    tip = 15+6*sin(a+.4)
    pipe(s, [(74,y),(87,29),(93,tip+3),(102,tip)], 5, 9, 漆, 1.4)
    cap(s,92,tip+5,3,4,13,锈铁)
    cap(s,57,y,26,9,16)
    cap(s,70,y-3,15,11,18,锈铁)
    cap(s,44,y-3,13,13,21)
    for i in range(3):
        x = 52+i*4
        pipe(s, [(x,y-8),(x+2,y+4)], 2.5, 32, 漆)
    pipe(s, [(36,y-9),(47,y-14),(61,y-10),(71,y-12)], 3, 32, 锈铁)
    leg(42,0,0)
    leg(73,1,0)
    x = 23
    h = y-9 if not sniff else y+5+round(3*sin(a))
    pipe(s, [(40,y),(31,h-2),(22,h)], 12, 35, 漆)
    for i in (0,1):
        b = x-3+10*i
        u = b+7+3*sin(a+i)+(6 if sniff else 0)
        pipe(s, [(b,h-5),(u,h-20+i*3)], 7, 41, 锈铁, 3)
        pipe(s, [(u-2,h-21+i*3),(u+4,h-19+i*3)], 3, 45, 黄铜)
    cap(s,x,h,14,12,46)
    cap(s,x+7,h,6,6,55,锈铁)
    铆(s,x+7,h)
    # 鼻管、两道接箍、喇叭口和短下颌，只有摄像头才有灯眼。
    n = h+(10 if sniff else 5)
    pipe(s, [(x,h+1),(14,h+4),(7,n)], 12, 53, 锈铁, 8)
    pipe(s, [(12,n-5),(14,n+4)], 3, 61, 白铁)
    pipe(s, [(6,n-5),(8,n+5)], 4, 63, 黄铜)
    pipe(s, [(8,n+6),(17,n+7),(25,h+9)], 3, 51, 漆)
    for j in range(3):
        pipe(s, [(17+j*3,h-6),(18+j*3,h-2)], 1.7, 60)
    return 照(s)


def watch(f):
    s = F(74,132,61)
    # 路边一根歪杆，双脚抱石，后面垂下一股松线。
    for side in (-1,1):
        x = 36+side*16
        pipe(s, [(x,127),(36+side*10,101),(36,71)], 5, 5, 锈铁)
        cap(s,x,127,10,4,10)
    pipe(s, [(36,129),(36,94),(39,81),(36,41)], 8, 14)
    for y in (116,81,54):
        cap(s,36,y,7,3,20,锈铁)
    pipe(s, [(29,39),(17,50),(18,65),(30,78),(36,79)], 2, 12, 绳)
    pipe(s, [(26,39),(23,54),(32,67),(35,77)], 2, 13, 绳)
    cap(s,36,49,11,6,21)
    u = (f-3)/3 if f<=6 else [-.75,-.5,0,-.4,-.85][f-7]
    x,y = 34+round(5*u),32
    pipe(s, [(x+5,18),(x+4,9),(x-6,5)], 2, 8)
    cap(s,x-6,5,2,2,12,黄铜)
    cap(s,x+17,y-6,9,10,19,锈铁)
    cap(s,x,y-3,21,17,25)
    帽檐(s,15,x-24,x+22,7,39)
    眼座(s,x,y,14,58)
    opening = [1,1,.93,.94,1,.95,.92,.45,.12,0,.12,.36][f]
    眼皮(s,x,y,11.5,opening,70)
    for j in range(3):
        cap(s,x+19,24+j*4,2.7,1.3,39,黄铜 if f>=9 and j<=f-9 else 漆)
    base = 照(s)
    glass = 眼((u,.56),cx=x,cy=y,r=9.8,比=.63)[:132,:74]
    visible = (glass[...,3]>0)&(s.Z<70)
    base[visible] = glass[visible]
    return base


def carrier(f):
    # 左低右高，弯桅挂着电线。船腹的三对滑门和三个投放点逐一对应。
    s = F(336,114,77)
    X,Y = s.X,s.Y
    pipe(s, [(58,53),(57,34),(61,15),(55,8)], 3, 3)
    pipe(s, [(50,22),(68,21)], 2, 6, 锈铁)
    pipe(s, [(60,18),(105,31),(155,25),(219,12)], 1.5, 2, 绳)
    pipe(s, [(222,38),(219,12),(221,4)], 3, 4)
    cap(s,221,4,3,2,8,黄铜)
    for x in (116,133,150):
        pipe(s, [(x+4,47),(x,19)], 10, 5, 锈铁, 7)
        cap(s,x,19,6,3,13)
    hull,u = 壳(s,[(35,123),(42,81),(54,40),(67,9),(78,50),(91,94)],
                  [(35,222),(42,253),(54,286),(67,326),(78,291),(91,240)],35,92,19,9)
    for i in range(-5,6):
        缝(s,hull,(u-i*.17)*140+.25*(Y-62))
    掉漆(s,hull,.45,4)
    cabin,v = 壳(s,[(20,186),(27,163),(44,139),(53,125)],
                  [(20,216),(28,234),(44,255),(53,267)],20,54,18,21)
    s.Z[cabin] += (1.3*s.nz(28,14,7))[cabin]
    缝(s,cabin,Y-35+v*v*3)
    for i in range(-2,3):
        缝(s,cabin,(v-i*.34)*55)
    补丁(s,cabin,[(219,33),(240,36),(244,48),(217,45)],锈铁,.05)
    for x in (221,230,238):
        铆(s,x,38)
    帽檐(s,27,166,232,6,41)
    for i in range(6):
        x = 171+i*7
        s.poly([(x,35),(x+5,35),(x+3,40),(x-2,40)],47,黑洞)
    pipe(s, [(142,46),(123,43),(95,44),(82,50),(57,49)], 8, 37, 锈铁)
    for x in (61,76,96,109):
        pipe(s, [(x,41 if x>80 else 45),(x-1,54)], 3, 45)
    for x in (44,262):
        cap(s,x+13,65,31,16,28,锈铁)
        for i in range(7):
            a = x-6+i*6
            pipe(s, [(a,55),(a+4,73)], 3, 39)
    帽檐(s,56,6,330,14,45)
    for i in range(3):
        x = 113+i*55
        cap(s,x,82,29,19,22)
        mouth = (abs(X-x)<23)&(Y>71)&(Y<100)
        s.put(mouth,42,黑洞,-.08)
        # 上卷门随开度退进梁后，左右液压臂向外张开。
        gap = (0,12,27)[f%3] if f//3==i else 0
        for k in range(0,26-gap,5):
            pipe(s, [(x-21,73+k),(x+21,73+k)], 5, 46, 锈铁 if k==20 else 漆)
        for side in (-1,1):
            a = x+side*21
            b = a+side*gap*.26
            pipe(s, [(a,71),(b,98)], 6, 54, 锈铁)
            pipe(s, [(a,83),(b,98)], 3, 59, 白铁)
            cap(s,b,99,4,4,62)
            铆(s,b,99)
            pipe(s, [(b,99),(b-side*6,102-gap*.29)], 3, 60)
    for x in (49,282):
        pipe(s, [(x,78),(x+1,89),(x-3,96)], 2, 7, 绳)
        cap(s,x-3,97,4,5,11,锈铁)
    return 照(s)


def sheet(name, frames, cols):
    rows = [np.hstack(frames[i:i+cols]) for i in range(0,len(frames),cols)]
    save_rgba(np.vstack(rows), OUT/(name+'.png'))


if __name__=='__main__':
    OUT.mkdir(exist_ok=True, parents=True)
    sheet('hound',[dog(i) for i in range(24)],6)
    sheet('watch',[watch(i) for i in range(12)],6)
    sheet('carrier',[carrier(i) for i in [0,1,2,4,5,7,8,0]],2)
