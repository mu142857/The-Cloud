"""小奥斯卡 · 住在半只青釉罐里的沙蟹。每格 34×24，前四格缩壳、探眼、出脚，余下八格横走。"""
from math import pi, sin, cos
from pathlib import Path
import json
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/west/crab.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
c = Canvas(34*4, 24*3)
for frame in range(12):
    def block(x,y,w,h,rgb):
        x += frame%4*34
        y += frame//4*24
        c.rect(x,y,x+w-1,y+h-1,rgb)
    run = frame >= 4
    phase = (frame-4)*pi/4 if run else 0
    lift = 5+round(cos(2*phase)) if run else (0,0,1,3)[frame]
    sway = round(sin(phase)) if run else 0
    dark = "421e27"
    gold = "ffb74f"
    if lift>=3:
        for side in (-1,1):
            for n in range(3):
                t = phase+pi*((side==1)+n)
                hip = 17+side*(n*3+2)
                tip = hip+round(cos(t)*2)+side*3
                knee = hip+side
                y = 22-lift+n%2
                foot = 22-max(0,round(sin(t)*3))
                block(hip-1,y,3,2,dark)
                block(knee-1,y-1,3,2,"b44527")
                block(knee,y-1,2,1,gold)
                for j in range(1,foot-y+1):
                    px = round(knee+(tip-knee)*j/(foot-y))
                    block(px-1,y+j,2,1,dark)
                    if j<foot-y: block(px,y+j,1,1,"e25a26")
    # 朝右的缺口，背光下保留一层陶胎。两道开片顺着釉面转下去。
    def glaze(x,y,w,h,rgb):
        block(x+sway,y-lift,w,h,rgb)
    glaze(7,18,17,5,dark)
    glaze(6,14,19,7,"153039")
    glaze(8,12,15,9,"1a3940")
    glaze(10,10,11,11,"255560")
    glaze(9,13,14,6,"347e7b")
    glaze(7,16,4,5,"1e454f")
    glaze(12,11,9,4,"5eb8a1")
    glaze(16,11,6,2,"a5d8b6")
    glaze(20,12,3,2,"ffe3a1")
    glaze(10,10,4,3,"1c404b")
    glaze(10,10,6,1,"b5d5ac")
    glaze(9,9,3,2,"923835")
    glaze(8,9,3,1,"ffc26e")
    glaze(13,11,1,2,"326667")
    glaze(14,13,1,2,"234955")
    glaze(12,15,2,1,"346568")
    glaze(15,13,1,2,"d7e5bd")
    glaze(7,17,16,2,"d1783b")
    glaze(9,17,13,1,"ffdb7c")
    glaze(6,16,4,1,"a65935")
    glaze(11,18,3,1,"692c2e")
    glaze(13,20,9,1,"36726b")
    glaze(18,15,4,1,"f6f2bc")
    glaze(21,14,4,8,dark)
    glaze(20,16,4,6,"6c2828")
    glaze(22,14,3,1,"fcb15e")
    if frame:
        height = 1 if frame==1 else 4 if frame==2 else 7
        for x,dy in [(25,-1),(21,0)]:
            top = 16-height+dy
            glaze(x,top,2,height+2,dark)
            glaze(x+1,top+1,1,height,"ed742f")
            glaze(x-1,top-2,4,4,dark)
            glaze(x,top-3,2,1,gold)
            glaze(x,top-2,3,2,"fff4ae")
            glaze(x+(2 if frame!=2 else 0),top-2,1,2,"251528")
        claw = 16+round(sin(phase*2))
        glaze(23,claw+1,6,4,dark)
        glaze(25,claw,5,3,"ca4324")
        glaze(25,claw,3,1,gold)
        glaze(29,claw-1,2,2,"ffaf57")
        glaze(28,claw+2,3,1,"fe7c2e")
assert set(np.unique(c.a[...,3])) == {0,255}
c.save(dst)
