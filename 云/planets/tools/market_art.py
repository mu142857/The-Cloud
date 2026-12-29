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


def arch(c, x, y, radius, floor, color):
    c.ellipse(x,y,radius,radius,color)
    c.rect(x-radius,y,x+radius,floor,color)


def arch_stones(c,x,y,r,w,n,base):
    rng = Random(y)
    def point(i,d):
        a = pi*(i/n-1)
        return x+round(d*cos(a)),y+round(d*sin(a))
    for i in range(n):
        d = r+w+rng.choice((0,0,1)) + (4 if i == n//2 else 0)
        k = base + rng.choice((0,0,-1,1)) + (1 if i>n*.6 else 0)
        a,b = point(i,r),point(i,d)
        u,v = point(i+1,r),point(i+1,d)
        c.poly([a,b,v,u],CLAY[k])
        c.polyline([a,b,v],CLAY[k-2])
        c.line(*a,*u,CLAY[k+1])
        c.line(*point(i+.08,d-1),*point(i+.65,d-1),CLAY[k+2])
        if i%3 == 0:
            c.line(*point(i+.42,r+1),*point(i+.61,r+3),CLAY[k-1])


def tower():
    c = Canvas(317,362)
    y,x = np.indices((c.h,c.w))
    l = 61-y/15
    val = (6.3 + np.sin((x+y/15)/44)*.6 - np.clip((x-196-y/13)/15,0,1.7)
           + np.clip((l+18-x)/14,0,1.3) - (abs(x-93+y/17)<4)*.7
           - (y<36)*1.5 - np.clip((201-y)/13,0,1.2)*(y>175))
    plaster(c,[(61,2),(247,2),(255,152),(264,244),(269,316),(274,362),
               (34,362),(45,241),(53,106)],val,612)
    # 从残缺的抹灰下露出的陶砖
    r = Random(30)
    for cx,cy in [(78,307),(213,256),(197,101),(104,157),(126,52),(90,346),(231,315)]:
        for j in range(5):
            for i in range(-1,2):
                if abs(i) + abs(j-2) > r.randrange(2,5): continue
                a,b = cx+i*10+j%2*5,cy+j*4
                k = r.choice((4,5,6))
                c.rect(a,b,a+8,b+2,CLAY[k])
                c.line(a+2,b,a+7,b,CLAY[k+1])
                c.line(a,b+3,a+8,b+3,CLAY[3])
    # 传声窗和屋檐，木梁托住两侧梯台
    for a in range(81,245,24):
        arch(c,a,26,6,34,CLAY[7])
        arch(c,a+1,27,5,34,CLAY[2])
        c.line(a+3,26,a+3,34,CLAY[4])
        timber(c,a-7,34,16,3)
    for b,a,w in [(1,45,215),(175,46,222)]:
        timber(c,a,b,w,8,5)
        for u in range(a+11,a+w-5,18):
            c.poly([(u,b+7),(u+7,b+7),(u+13,b+17),(u+7,b+17)],CLAY[3])
            timber(c,u,b+5,7,8,4)
            c.put(u+2,b+7,OAK[7])
    for a,b,way in [(0,192,1),(316,158,-1)]:
        end = a+way*62
        c.poly([(a+way*11,b+4),(a+way*20,b+4),(end,b+33),(end,b+40)],OAK[2])
        c.line(a+way*15,b+4,end,b+36,OAK[5])
        timber(c,min(a,a+way*89),b,90,6)
        timber(c,min(end,end-way*10),b+31,11,7)
    for a,b in [(106,81),(172,137),(206,62),(92,212),(224,217)]:
        arch(c,a,b,9,b+25,CLAY[4])
        arch(c,a,b,6,b+24,CLAY[1])
        c.rect(a+2,b,a+5,b+23,CLAY[5])
        c.line(a-3,b,a-3,b+23,CLAY[3])
        timber(c,a-11,b+24,24,5,5)
    # 风化的双层门洞，背后直接透出本关的天光
    x,y=157,315
    for d,k in [(51,4),(48,6),(38,3),(35,5),(32,2),(29,1)]:
        arch(c,x,y,d,361,CLAY[k])
    arch_stones(c,x,y,37,12,15,6)
    for side in [-1,1]:
        a=x+(37 if side>0 else -49)
        for j in range(4):
            b=y+12*j
            c.rect(a,b,a+12,b+10,CLAY[5+(j%2)+(side>0)])
            c.line(a,b,a+11,b,CLAY[7])
            c.line(a+1,b+1,a+1,b+8,CLAY[8])
        timber(c,a-3,y-4,19,6)
        c.rect(a-3,351,a+15,361,CLAY[4])
        c.line(a-3,351,a+15,351,CLAY[7])
    arch(c,150,335,15,361,CLAY[3])
    arch(c,150,335,13,361,(0,0,0,0))
    for j in range(7):
        a,b = 157+j*5,355-j*4
        c.rect(a,b,186,361,CLAY[3])
        c.line(a,b,a+4,b,CLAY[6])
    # 绳帘和铜坠只装在门楣上方，留出可攀的墙面
    timber(c,125,210,64,5)
    for a,w,h in [(129,13,27),(144,22,38),(168,16,21)]:
        for i in range(w):
            end=214+h-abs(i-w//2)//2
            k = (2,3,3,3,2,2,1,2)[i%8]
            c.line(a+i,215,a+i,end,BLUE[k])
            c.put(a+i,end-3,OAK[7])
            if i%3 == 1: c.line(a+i,end,a+i,end+2,OAK[6])
        u=a+w//2
        c.polyline([(u-4,223),(u,218),(u+4,223),(u,228),(u-4,223)],BLUE[5])
        c.put(u,223,OAK[8])
    return c


def old_gate():
    c = Canvas(166,179)
    y,x = np.indices((179,166))
    plaster(c,[(1,179),(6,71),(13,19),(21,12),(36,9),(44,2),(61,4),
               (91,14),(97,32),(91,46),(72,43),(59,61),(57,179)],
            6-(x<17)*1.6-(x>48)*1.1-(y>58)*.45,20)
    plaster(c,[(116,179),(126,124),(127,86),(133,70),(144,73),(148,88),
               (155,92),(164,163),(166,179)],6-(x>142)*1.6,81)
    for a,b,w in [(8,48,53),(6,91,51),(120,111,37),(117,151,46)]:
        c.rect(a,b,a+w,b+3,CLAY[4])
        c.line(a,b,a+w,b,CLAY[7])
    for i in range(5): timber(c,15+i*7,118,7,61,3+i%2)
    for b in (112,141,169): timber(c,10,b,45,6,4)
    ring(c,38,145,4)
    arch(c,37,69,7,83,CLAY[3])
    arch(c,38,70,5,83,CLAY[1])
    timber(c,29,82,15,4)
    for b in (27,34):
        c.poly([(46,b),(151,b+32),(151,b+37),(46,b+6)],OAK[2])
        c.line(47,b,149,b+32,OAK[7])
        c.line(48,b+2,149,b+34,OAK[4])
    for a in (53,62,132,136,140):
        b = 26+round(.31*(a-46))
        c.line(a,b,a-1,b+15,OAK[7])
        c.line(a+1,b,a,b+15,OAK[5])
    c.polyline([(47,39),(66,55),(89,64),(117,70),(134,68)],OAK[3])
    return c


if __name__ == '__main__':
    export(warehouse(),'棚架_仓棚')
    export(tower(),'鼓楼')
    export(old_gate(),'东口旧车门')
