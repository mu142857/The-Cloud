#!/usr/bin/env python3
"""tools/octo_rig.py：章鱼站在地上的动作，拆成「身子的图 + 八条触手的骨架」，给 scripts/octo_rig.gd 照脚下的地面现画。

画法、姿势全用 ../云/tools/octo_art.py 的（只读，不改那边任何东西）；这里只是把它画的每一帧拦下来：
身子和眼睛存成图 art/octo/octo_body.png，触手的控制点存进 art/octo/octo_rig.json。
比 octo.png 多出来的：坡度到 45 度（台阶）、上坡往前压下坡往后坐、停下和落地后的晃、站久了摸地摸东西。
云里改了动作就重跑一次：python3 tools/octo_rig.py（要 numpy、Pillow）。"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "云/tools"))
import octo_art as o  # noqa: E402

OUT = ROOT / "art/octo"
LEVELS = {"_down3": -37, "_down2": -30, "_down1": -15, "": 0, "_up1": 15, "_up2": 30, "_up3": 37}      # 最后一级给台阶用：地面有 45～50 度，身子只歪到 37 度
CELL = (74, 64)                   # 身子图一格多大
HOLD = (42, 60)                   # 脚底在格子里的位置
COLS = 28

real_pose, RealCel = o.pose, o.Cel
rec = None                        # 正在记的那一帧
weigh = 1.0                       # 坡上身子压过去多少（0 = 照原来的姿势）


class Rec(RealCel):
    """只画身子；触手记下来"""
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        global rec
        rec = {"back": [], "front": [], "cel": self, "body": False}

    def arm(self, pts, r0=3.4, r1=0.9, dark=0, side=1, suck=True, world=False):
        rec["front" if rec["body"] else "back"].append(
            {"p": [[round(float(x), 1), round(float(h), 1)] for x, h in pts], "r": [round(float(r0), 2), round(float(r1), 2)], "k": [int(dark), int(side), int(bool(suck))]})

    def body(self, *a, **k):
        super().body(*a, **k)
        rec["body"] = True


def pose(back, front, head, bag, rx, ry, tilt, *a, **k):
    """坡上重心往坡上挪：上坡整个身子往前压、低头；下坡往后坐、压低。触手的根跟着身子走"""
    s = max(-1.1, min(1.1, k.get("slope", 0.0) / 30.0)) * weigh
    if k.get("slope", 0.0) > 33:                     # 台阶：跟前的地都到脸上了，不再往前压，把头抬起来
        dh = 5.0
        lift = lambda arm: [(x - 2.0 * f, h + dh * f) for (x, h), f in zip(arm, (1, .5, .1, 0, 0))]
        back, front = [lift(p) for p in back], [lift(p) for p in front]
        head = (head[0] - 2.0, head[1] + dh)
        k["turn"] = .06
        k["behind"] = [a for a in front if a[-1][0] > 4]     # 往上够的几条从头后面过，别挡着眼睛
        front = [a for a in front if a[-1][0] <= 4]
    elif s:
        if s > .6 and head[1] < 12:                  # 坡上压扁的时候脸贴着地，跟前那几条也从头后面过
            k["behind"] = [a for a in front if a[-1][0] > 4]
            front = [a for a in front if a[-1][0] <= 4]
        dx = (4.6 if s > 0 else 4.2) * s
        dh = -1.3 * abs(s)
        lean = lambda arm: [(x + dx * f, h + dh * f) for (x, h), f in zip(arm, (1, .55, .15, 0, 0))]
        back, front, k["behind"] = [lean(p) for p in back], [lean(p) for p in front], [lean(p) for p in k.get("behind", ())]
        head = (head[0] + dx, head[1] + dh)
        bag = (bag[0] + 1.6 * s, bag[1] - .5 * abs(s))
        tilt += .10 * s
        k["turn"] = math.radians(k["slope"]) * .16
        ry -= .5 * abs(s)
        rx += .4 * abs(s)
    return real_pose(back, front, head, bag, rx, ry, tilt, *a, **k)


o.Cel, o.pose = Rec, pose


def sit(slope, dx=0.0, dh=0.0, bag=(0.0, 0.0), fat=0.0, tilt=0.0, lid=0, look=0, ph=0.0, change=None, splay=1.0):
    """站着，但是身子歪一点、扁一点：dx/dh 头挪多少，bag 大脑袋再多甩多少，fat 正 = 压扁，splay 触手摊多开"""
    back, front = o.rest_arms(ph)
    f = lambda j, x, h: (x * (1, 1, splay, splay, splay)[j] + dx * (1, .5, .1, 0, 0)[j], h + dh * (1, .5, .1, 0, 0)[j])
    back, front = o.shift(back, f), o.shift(front, f)
    if change:
        change(back, front)
    return o.pose(back, front, (2 + dx, 17.6 + dh), (-5.5 + bag[0], 14.0 + bag[1]), 13.2 + fat, 14.6 - fat, -.30 + tilt, lid=lid, look=look, slope=slope)


def settle(i, slope):
    """停住以后：头不动了，大脑袋还往前晃过去、荡回来、再一小下。0.5 秒"""
    dx, bx, bh, fat, t = [(1.6, 2.6, -1.2, .5, .10), (.4, 1.0, -.4, .3, .04), (-1.0, -1.8, .3, -.2, -.07), (-.4, -.9, 0, 0, -.03), (.2, .6, 0, 0, .02)][i]
    return sit(slope, dx, -abs(dx) * .4, (bx, bh), fat, t, look=1 if i < 2 else 0)


def land(i, slope):
    """落地压扁（frame_land 两帧）以后：再沉一小下，再回来"""
    dh, bh, fat, t, sp = [(-2.0, -1.6, 1.1, .02, 1.05), (.6, .7, -.4, 0, 1.0)][i]
    return sit(slope, 0, dh, (0, bh), fat, t, splay=sp)


N_PAT = 10


def pat(i, slope):
    """用前面那条触手摸一摸旁边的地：抬起来，伸出去，尖拍两下，抹一下，收回来。身子往那边探一点"""
    out = [0, .5, 1, 1, 1, 1, 1, 1, .6, .15][i]
    up = [0, 7, 6, .8, 3.8, .8, .8, .8, 4, 1][i]
    far = [0, 3, 9, 10, 10, 10, 7.5, 11, 6, 1][i]

    def change(back, front):
        a = front[1]
        x = 25 + far
        to = [a[0], (13.5, 7 + up * .5), (x - 11, 3.2 + up * .9), (x - 3, 1.0 + up), (x + 2.5, (1.2 if up < 2 else 3.0) + up)]
        front[1] = [tuple(o.lerp(p, q, min(1, out * 1.6))) for p, q in zip(a, to)]
    return sit(slope, 1.8 * out, -.8 * out, (.8 * out, -.3 * out), .2 * out, .05 * out, look=1, lid=0, ph=i / N_PAT * math.tau, change=change)


def feel(i, slope):
    """摸一摸跟前的东西（缸、墙、筐）：尖伸到半高，贴着它从上往下摸两下"""
    out = [0, .5, 1, 1, 1, 1, 1, 1, .6, .15][i]
    y = [3, 12, 21, 18, 14, 17, 21, 16, 9, 2][i]

    def change(back, front):
        a = front[1]
        to = [a[0], (14, 9), (22, y * .55 + 1), (28, y - 2.5), (30.5, y + 1.5)]
        front[1] = [tuple(o.lerp(p, q, min(1, out * 1.6))) for p, q in zip(a, to)]
    return sit(slope, 2.0 * out, .2 * out, (.6 * out, 0), 0, .03 * out, look=1, ph=i / N_PAT * math.tau, change=change)


def anims():
    """名字 → [画第 i 帧的函数(坡度)]"""
    g = "c"
    s = o.smooth
    return {
        "idle": [lambda d, i=i: o.frame_idle(i, slope=d) for i in range(6)],
        "blink": [lambda d, k=k: o.frame_idle(k, lid=l, slope=d) for k, l in ((0, 1), (0, 2), (0, 1))],
        "run": [lambda d, i=i: o.run_c(i, d) for i in range(6)],
        "run_start": [lambda d, i=i: o.frame_start(i, g, d) for i in range(3)],
        "run_stop": [lambda d, i=i: o.frame_stop(i, g, d) for i in range(2)],
        "settle": [lambda d, i=i: settle(i, d) for i in range(5)],
        "jump_crouch": [lambda d: o.frame_crouch(d)],
        "jump_land": [lambda d, i=i: o.frame_land(i, d) for i in range(2)],
        "land_rest": [lambda d, i=i: land(i, d) for i in range(2)],
        "pat": [lambda d, i=i: pat(i, d) for i in range(N_PAT)],
        "feel": [lambda d, i=i: feel(i, d) for i in range(N_PAT)],
    }


def main():
    cells, seen, frames, table = [], {}, [], {}
    for name, fns in anims().items():
        globals()["weigh"] = .5 if name.startswith("run") else 1.0            # 跑起来 run_c 自己已经会压、会坐，再加一半就够
        for lv, deg in LEVELS.items():
            row = []
            for fn in fns:
                fn(float(deg))
                a = rec["cel"].a
                ys, xs = np.nonzero(a[..., 3])
                x0, y0 = o.FX - HOLD[0], o.FY - HOLD[1]
                assert xs.min() >= x0 and xs.max() < x0 + CELL[0] and ys.min() >= y0 and ys.max() < y0 + CELL[1], (name, lv, xs.min(), xs.max(), ys.min(), ys.max())
                cut = a[y0:y0 + CELL[1], x0:x0 + CELL[0]] if y0 >= 0 else np.pad(a, ((-y0, 0), (0, 0), (0, 0)))[:CELL[1], x0:x0 + CELL[0]]
                key = cut.tobytes()
                if key not in seen:
                    seen[key] = len(cells)
                    cells.append(cut.copy())
                row.append(len(frames))
                frames.append({"b": seen[key], "back": rec["back"], "front": rec["front"]})
            table[name + lv] = row
    rows = -(-len(cells) // COLS)
    sheet = np.zeros((rows * CELL[1], COLS * CELL[0], 4), np.uint8)
    for i, c in enumerate(cells):
        y, x = i // COLS * CELL[1], i % COLS * CELL[0]
        sheet[y:y + CELL[1], x:x + CELL[0]] = c
    # 图里存的不是颜色，是「第几号色」× 20（0 透明，1～5 皮肤从暗到亮，6 7 吸盘，8 9 眼白，10 瞳孔）：游戏里要按光重新上色
    pal = [None, *o.RAMP, o.SUCK, o.SUCK_D, o.EYE, o.EYE_D, o.PUPIL]
    num = np.zeros(sheet.shape[:2], np.uint8)
    for i, c in enumerate(pal[1:], 1):
        num[(sheet[..., 3] > 0) & np.all(sheet[..., :3] == c, axis=-1)] = i * 20
    assert ((num > 0) == (sheet[..., 3] > 0)).all()
    Image.fromarray(num).save(OUT / "octo_body.png", optimize=True)
    (OUT / "octo_rig.json").write_text(json.dumps({
        "_comment": "tools/octo_rig.py 出的，别手改。p = 触手的五个控制点（离脚底的前后、离地多高），r = 根和尖的粗细，k = [远排, 吸盘在哪侧, 有没有吸盘]，b = 身子图第几格",
        "cell": CELL, "hold": HOLD, "cols": COLS, "colors": pal[1:], "anims": table, "frames": frames}, ensure_ascii=False, separators=(",", ":")))
    print(len(frames), "帧，", len(cells), "个身子，图", sheet.shape[1], "×", sheet.shape[0], "，", (OUT / "octo_rig.json").stat().st_size // 1024, "KB")


main()
