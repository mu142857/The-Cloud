"""小奥斯卡 · 集市东岸。480×270 场景里的原尺寸层，沿用活动棚板、梯和摆件的坐标。
在 planets 下用 AI Oscar 的环境与 PYTHONPATH 运行。原画留在 art/jing。
"""
from math import pi, sin, cos
from pathlib import Path
from random import Random
import json
import numpy as np
from oscarkit.canvas import Canvas, rgba

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'art/newlook/jing/新/集'
CLAY = '311d22 452429 592e2c 683830 794336 87503d 955d47 a36a50 b57d58 c99165 dfa874 f2c38a'.split()
OAK = '1e141a 2b171b 382020 4b2722 5d3125 703f2d 8c5336 ac7148 c78b58 ecb776'.split()
BLUE = '24202b 31303b 42404a 515259 686b6b 8c8977 c9a478'.split()


def export(c, name):
    path = OUT / (name + '.png')
    protected = json.loads((ROOT.parent / 'art/手改清单.json').read_text())['files']
    assert path.relative_to(ROOT.parent).as_posix() not in protected
    assert set(np.unique(c.a[:, :, 3])) <= {0, 255}
    path.parent.mkdir(parents=True, exist_ok=True)
    c.save(path)


def plaster(c, shape, base, seed):
    """夯土层的断口、顺着雨水下来的旧灰和墙脚积尘。"""
    r = Random(seed)
    y, x = np.indices((c.h, c.w))
    mask = c.poly(shape)
    grain = np.random.default_rng(seed)
    def patches(dx, dy):
        return grain.uniform(-1, 1, (c.h//dy+1, c.w//dx+1))[y//dy, x//dx]
    wave = y + np.rint(1.7*np.sin(x/13) + np.sin(x/6) + patches(6, 4))
    val = base + patches(21, 9)*.33 + patches(7, 3)*.25 + patches(3, 2)*.11
    val += .42*np.sin(wave/6+x/49) - .5*(wave % 17 < 2)
    val -= np.clip((y-c.h+22)/12, 0, 1.5)
    for i in range(3):
        edge = mask & ~np.roll(mask, i+1, axis=1)
        val[edge] += .6
        val[mask & ~np.roll(mask, -1-i, axis=1)] -= .55
    ramp = np.array([rgba(k) for k in CLAY])
    c.a[mask] = ramp[np.rint(val[mask]).astype(int).clip(0, len(ramp)-1)]
    for _ in range(int(mask.sum()/230)):
        a, b = r.randrange(c.w), r.randrange(c.h)
        if not mask[b,a]: continue
        k = round(val[b,a]) + r.choice((-1, 1))
        for j in range(r.randint(1, 4)):
            u, v = a+r.randint(-3,3), b+j
            for i in range(u,u+r.randint(1,6)):
                if 0 <= i < c.w and v < c.h and mask[v,i]:
                    c.put(i,v,CLAY[min(10,max(1,k))])


def timber(c, x, y, w, h, k=4):
    r = Random(x*237+y)
    c.rect(x,y,x+w-1,y+h-1,OAK[k-2])
    c.rect(x,y,x+w-2,y+h-2,OAK[k])
    c.line(x,y,x+w-2,y,OAK[k+2])
    c.line(x,y+1,x,y+h-2,OAK[k+1])
    for _ in range((w+h)//6):
        a,b = r.randrange(1,w-1), r.randrange(1,h-1)
        i = r.randint(2,10)
        c.line(x+a,y+b,x+min(w-2,a+i*(w>h)),y+min(h-2,b+i*(w<=h)),OAK[k+r.choice([-1,1])])


def ring(c,x,y,r):
    for d,k in [(r+1,1),(r,7),(r-1,4),(r-2,1)]:
        c.ellipse(x,y,d,d,OAK[k])
    c.line(x-1,y-r,x+1,y-r,OAK[9])
    c.rect(x-1,y-r-2,x+1,y-r+1,OAK[5])


def warehouse():
    c = Canvas(277,100)
    y,x = np.indices((100,277))
    plaster(c,[(16,10),(118,10),(121,77),(124,100),(12,100),(14,58)],
            5.6-(x>100)*1.5-(x<26)*.85-np.clip((34-y)/7,0,3),41)
    # 两扇不等宽的柳木门，铁包角、缺口和一把旧锁。门楣后面留通气格。
    c.poly([(40,97),(43,28),(91,28),(94,98)],CLAY[2])
    c.rect(47,30,88,97,OAK[0])
    for i in range(9):
        a = 49+i*4
        c.rect(a,32,a+2,40,'9a5131' if i%3 else 'd08740')
        c.line(a,32,a+2,35,OAK[2])
        c.line(a,38,a+2,40,OAK[2])
    for i,k in enumerate((3,4,4,3,4,3,4,4)):
        a = 48+i*5
        timber(c,a,46,5,49,k)
        c.line(a,47,a+4,47,OAK[2])
    for a in [42,88]:
        timber(c,a,31,6,67,5)
    for b in [50,80]:
        for a in [47,69]:
            timber(c,a,b,18,5,4)
            for i in [2,14]: c.put(a+i,b+2,OAK[7])
    timber(c,40,41,57,6,4)
    timber(c,36,26,63,6,5)
    timber(c,39,95,58,5,4)
    c.rect(62,63,74,66,BLUE[1])
    ring(c,69,69,4)
    c.line(44,98,84,98,CLAY[8])
    # 左边的陶制漏窗与挑檐短梁
    for rad,k in [(10,4),(9,7),(8,3),(7,1)]:
        c.ellipse(28,48,rad,rad,CLAY[k])
    for a in [25,30]: c.line(a,42,a,53,OAK[5])
    c.line(22,48,34,48,OAK[4])
    timber(c,18,56,20,4)
    for a in [19,36,64,91,112]:
        c.poly([(a,17),(a+7,18),(a+14,26),(a+8,26)],CLAY[2])
        timber(c,a,14,7,7)
        c.rect(a+1,16,a+4,19,OAK[3])
    # 出挑的载重梁和斜撑，梯子单独画在 x=148
    for a,side in [(13,1),(124,1),(260,-1)]:
        c.poly([(a,37),(a+side*25,12),(a+side*30,12),(a,44)],OAK[2])
        c.line(a,37,a+side*24,13,OAK[5])
        timber(c,a,11,6,89,4)
        for b in (20,22,23,83,85): c.line(a-1,b,a+6,b,OAK[6 if b%2 else 5])
    timber(c,6,10,264,6,4)
    # 右侧的货堆罩着打结的旧帆布
    c.poly([(156,98),(161,72),(181,64),(185,49),(203,39),(237,51),(250,72),(256,100)],OAK[2])
    for pts,k in [([(159,90),(161,72),(183,60),(190,46),(203,40),(218,48),(198,74),(179,72)],6),
                  ([(191,47),(204,38),(235,49),(244,64),(229,57),(222,74),(198,73)],7),
                  ([(204,39),(214,43),(202,50),(204,66),(198,69),(197,54)],5),
                  ([(228,48),(236,50),(246,68),(243,77),(234,66),(226,76)],4)]:
        c.poly(pts,CLAY[k])
    c.polyline([(161,73),(183,60),(191,46),(203,39),(228,47)],CLAY[9])
    c.polyline([(173,67),(196,76),(220,77),(242,67)],OAK[4])
    return c
