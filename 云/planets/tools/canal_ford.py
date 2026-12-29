"""淘家西坡顶的浅滩。前后两堆石头仍由原近岸层遮挡。"""
import json
from math import sin, pi
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/anqu/浅滩.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
# 左上角在 (2376,-1132)。水面从右往左下降四格，下缘照坡头的踏石留出缺口。
W,H=264,28
c=Canvas(W,H*8)
for frame in range(8):
    dy=frame*H
    rng=Random(136)
    top=[6-round(i*4/(W-1)) for i in range(W)]
    near=[y+16+(2 if x<68 else 0)+round(1.4*sin(x*.057)) for x,y in enumerate(top)]
    for x,y in enumerate(top):
        for lo,hi,tone in [(y,y+1,'1f2c20'),(y+2,y+5,'101c12'),(y+6,y+10,'152118'),(y+11,near[x]-2,'1b2619'),(near[x]-1,near[x],'101a10')]:
            c.rect(x,dy+lo,x,dy+hi,tone)
    # 陶盆绿植和光井的碎影。八帧一个来回，流纹依次亮灭。
    for i in range(182):
        x=rng.randrange(W)
        y=rng.randrange(1,15)
        phase=rng.random()*2*pi+frame*pi/4
        width=rng.randrange(3,26)
        if y<10 and i%3==0:
            color=rng.choice(['132318','24301d','203020','132417'])
            width//=2
        else:
            color=rng.choice(['0e1a11','1a2117','192117','131a10','1f2a1c'])
        a=max(0,x+round(4*sin(phase)))
        b=min(W-1,a+width+round(2*sin(phase+1)))
        if b>=a: c.line(a,dy+top[a]+y,b,dy+top[a]+y,color)
    for i in range(16):
        phase=frame*pi/4+rng.random()*2*pi
        y=rng.randrange(2,14)
        x=12+rng.randrange(W-25)
        if i<7: x=83+rng.randrange(-11,10)  # 井下光柱
        if sin(phase)<-.36: continue
        x+=round(2*sin(phase+1.57))
        length=rng.randrange(2,6)+round(2*sin(phase))
        y+=dy+top[x]
        c.line(x,y,x+length,y,"876c46" if i<7 else "364a32")
        if i<7 and sin(phase)>.52: c.line(x+1,y,x+length-1,y,"c29c65")
    # 坡面冲出的浅沟。零落的水痕和卵石沿着湿泥走，别盖住石阶。
    for x in range(44,188):
        y=near[x]+dy+1
        c.rect(x,y,x,y,"34201c")
        if x in (62,63,64,73,112,113,141,142,143,160,165,166,184): c.rect(x,y-1,x,y-1,"39322a")
    for x,w in [(47,9),(58,4),(79,7),(101,4),(114,12),(150,6),(170,5)]:
        y=near[x]+dy
        c.poly([(x,y+1),(x+2,y-2),(x+w-1,y-2),(x+w+1,y+1)],"37201a")
        c.line(x+2,y-2,x+w-1,y-2,"634637")
        c.line(x+1,y-1,x+w-3,y-1,"513023")
    # 靠右的三块石头只露出干顶。和下坡第一阶相接。
    for x,y,w in [(209,6,12),(202,11,13),(193,16,14)]:
        y+=dy
        c.poly([(x,y),(x+w,y),(x+w,y+2),(x+w-2,y+3),(x-2,y+3)],"161810")
        c.line(x-1,y+1,x+w-1,y+1,"44241e")
        c.line(x,y,x+w,y,"744835")
        c.line(x+2,y,x+w-3,y,"a06e4e")
        if (frame+x)%8<5: c.line(x-4,y+3,x,y+3,"61704e")
c.save(dst)
