#!/usr/bin/env python3
"""帝国警察：静止小样 → art/characters/empire_police/_preview/。三套制服方向，等作者挑，挑定了再画动作。

每套三个人：xun 巡逻的（最常见，两三个走在一起）、cha 站着查人的（一只手托查验板，一只手拿章）、guan 管事的（全星球一两个）。
  tong  直筒：帽子和高领连成一根直管子，只露一条眼睛。冷墨色，前襟一道白线。
  pi    披肩：硬三角披肩加一顶上宽下窄的平顶帽。冷紫色，披肩下边一道白边。
  ling  立领：一只敞口的硬漏斗领，后高前低，头露在外面。领子和裤子墨色，上衣冷白。

和本地人反着来：本地人是带子和椭球拼的，圆、歪；警察全用直边的面拼，竖着分三个面，没有补丁和褶子。
画布、比例、眼睛、缩小的办法借 sand_folk_art.py，那边一个字没改。帧 80×68，脚底 (36,63)，朝右，正侧面，不描边。

用法（在 云/ 下）："/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/empire_police_art.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sand_folk_art as A  # noqa: E402
from sand_folk_art import Cel, keys, ramp  # noqa: E402

OUT = A.OUT / "empire_police" / "_preview"
A.MATS.update({
    "ink":    ramp(.22, .46, .030, 285, 262),     # 冷墨：三套都有
    "white":  ramp(.62, .94, .014, 280, 240),     # 冷白：线、边、手套、纸
    "violet": ramp(.28, .54, .085, 300, 288),     # 冷紫：镇上没有别的东西是这个颜色
    "ice":    ramp(.58, .88, .018, 285, 250),     # 冷灰白的上衣
    "ihair":  ramp(.26, .44, .020, 300, 330),     # 剪得很短的黑发
})
A.NAMES[:] = list(A.MATS)
A.MID.clear()
A.MID.update({n: i + 1 for i, n in enumerate(A.NAMES)})


# ===================================================================== 公用
def planes(x0, x1, cuts, tones):
    """竖着切成几个面：左边受光，右边背光"""
    return lambda X, Y: np.array(tones)[np.digitize((X - x0) / (x1 - x0), cuts)]


def box(c, x0, x1, h0, h1, mat, tones=(3, 2, 1), cuts=(.24, .66)):
    c.poly([(x0, h1), (x1, h1), (x1, h0), (x0, h0)], mat, planes(x0, x1, cuts, tones))


def legs(c, top, mat, shoe="ink", xs=(-2.6, 1.8), bh=9):
    """两条直裤管，一双硬靴子；里侧那条暗一档"""
    for d, x in ((1, xs[1]), (0, xs[0])):
        c.poly([(x - 2.8, top), (x + 2.8, top), (x + 2.3, bh - .5), (x - 2.5, bh - .5)], mat, lambda X, Y: np.where(X < x - .6, 3, 2) - d)
        c.poly([(x - 2.6, bh), (x + 2.2, bh), (x + 2.2, 2.6), (x + 6, 1.6), (x + 6, 0), (x - 2.6, 0)], shoe,
               lambda X, Y: np.where(X < x - 1, 3, np.where(Y < 1, 1, 2)) - d)


def sleeve(c, sh, el, wr, mat, w=2.6, dim=.12, cuff=None, glove="white", fist=(0, -1.7)):
    c.ell(wr[0] + fist[0], wr[1] + fist[1], 2.1, 2.2, glove, .05)
    c.ribbon([sh, el], w, w, mat, dim)
    c.ribbon([el, wr], w, w - .3, mat, dim)
    c.ell(*el, w - .3, w - .3, mat, dim + .25)
    if cuff:
        dx, dy = wr[0] - el[0], wr[1] - el[1]
        n = max(1e-6, (dx * dx + dy * dy) ** .5)
        dx, dy = dx / n, dy / n
        c.poly([(wr[0] - dx * 1.8 - dy * w, wr[1] - dy * 1.8 + dx * w), (wr[0] - dy * w, wr[1] + dx * w),
                (wr[0] + dy * w, wr[1] - dx * w), (wr[0] - dx * 1.8 + dy * w, wr[1] - dy * 1.8 - dx * w)], cuff, 3)


def hang(c, mat, tones=(4, 3), cuts=(.45,), glove="white", cuff="white", low=24):
    """垂着的胳膊：直直一条，袖口一道边，手套"""
    c.ell(-1.4, low - 1.8, 2.1, 2.3, glove, .05)
    box(c, -4, 1, low, 41, mat, tones, cuts)
    box(c, -4, 1, low, low + 2, cuff, (4, 3), (.5,))


def desk(c, h, mat, w=2.5, sh=(3, 41), glove="white"):
    """查验板：里侧那只手从下面托着，板上一叠纸"""
    sleeve(c, sh, (4.6, h - 6), (11, h - 4.4), mat, w, -.2, glove=glove, fist=(2.2, .6))
    box(c, 9, 16, h, h + 2.2, "white", (4, 3), (.6,))
    c.poly([(5, h), (20, h), (20, h - 2), (5, h - 2)], "ink", lambda X, Y: np.where(Y > h - 1, 4, 1))


def stamp(c, x, h):
    c.poly([(x - 1, h), (x + 2, h), (x + 2, h - 3), (x - 1, h - 3)], "ink", 2)


FACE = ["wwvddcaaab.",      # 眼皮压着，一条平的
        "wvvddcOOob.",
        "wvdddccccbb",
        "vvddccccbb.",
        ".vdccbaab..",      # 嘴是平的
        ".xdcccbb..."]
OLD = ["zyxddcaaab.",
       "yxxddcOOob.",
       "xxdddccccbb",
       "xxdccbccbb.",
       ".xccbaab...",
       ".xccbbb...."]


def face(c, h=54, rows=6, old=False, x=-5):
    c.rows((OLD if old else FACE)[:rows], x, h, keys(hair="hair" if old else "ihair"))


# ===================================================================== 一、直筒
def tube(c, up=0, tall=6, old=False):
    """帽子、脸、领子一样宽，叠成一根直管子，只露一条眼睛"""
    face(c, 54 + up, 3, old)
    box(c, -6, 6, 44 + up, 52 + up, "ink", (3, 2, 1))
    box(c, -6, 6, 51 + up, 52 + up, "white", (4, 3, 2))
    box(c, -6, 6, 54.6 + up, 54.6 + up + tall, "ink", (4, 3, 2))


def tong_xun():
    c = Cel()
    legs(c, 18, "ink")
    c.poly([(-7, 45), (6, 45), (6.6, 14), (-7.4, 14)], "ink", planes(-7.4, 6.6, (.2, .64), (3, 2, 1)))
    box(c, 3, 4, 14, 45, "white", (3,), ())
    hang(c, "ink")
    tube(c)
    return c


def tong_cha():
    c = Cel()
    legs(c, 26, "ink", xs=(-2.6, 1.8))
    c.poly([(-9, 45), (7, 45), (8, 20), (-10, 20)], "ink", planes(-10, 8, (.2, .64), (3, 2, 1)))
    desk(c, 31, "ink")
    stamp(c, 13, 38)
    sleeve(c, (-1.6, 41), (-1, 32.6), (9, 35.6), "ink", 2.8, .2, "white", fist=(2.4, .6))
    tube(c)
    return c


def tong_guan():
    c = Cel()
    c.poly([(-4, 3), (9, 3), (9, 0), (-4, 0)], "ink", 0)
    c.poly([(-6, 48), (6, 48), (8, 1), (-13, 1)], "ink",
           lambda X, Y: np.where(X < -3.4 - (48 - Y) * .1, 3, np.where(X < 1, 2, 1)))
    box(c, 3, 5, 1, 47, "white", (4, 3), (.5,))
    c.poly([(-4, 45), (1, 45), (1, 36), (6, 33), (6, 27), (0, 27), (-4, 33)], "ink", lambda X, Y: np.where(X < -1, 4, 3))   # 两手揣在袖筒里
    box(c, 6, 8, 26, 34, "white", (4, 3), (.5,))
    tube(c, 3, 5, True)
    return c


# ===================================================================== 二、披肩
def plate(c, x=-7, w=16, h=56, up=3):
    """平顶帽：上宽下窄，顶上一片平板，正侧面看是个 T"""
    box(c, -5, 5.6, h - 1, h + up, "violet", (3, 2, 1))
    box(c, -5, 5.6, h - 1, h, "white", (4, 3, 2))
    c.poly([(x, h + up + 2), (x + w, h + up + 2), (x + w, h + up), (x, h + up)], "violet",
           lambda X, Y: np.where(Y > h + up + 1, 4, 1))


def cape(c, top, bot, b0, b1, mat="violet", hem=2):
    """硬三角：两条直的斜边，中间两道直折"""
    xl, xr = -4.4, 4.4
    c.poly([(xl, top), (xr, top), (b1, bot), (b0, bot)], mat,
           lambda X, Y: 4 - np.digitize((X - (xl + (b0 - xl) * (top - Y) / (top - bot))) / ((xr - xl) + ((b1 - b0) - (xr - xl)) * (top - Y) / (top - bot)), (.34, .62, .86)))
    k = hem / (top - bot)
    c.poly([(b0 + (xl - b0) * k, bot + hem), (b1 + (xr - b1) * k, bot + hem), (b1, bot), (b0, bot)], "white", planes(b0, b1, (.5,), (4, 3)))


def pi_xun():
    c = Cel()
    legs(c, 18, "violet")
    box(c, -6, 5.4, 13, 34, "violet", (2, 1, 0))
    face(c)
    cape(c, 49, 29, -11, 10)
    plate(c)
    return c


def pi_cha():
    c = Cel()
    legs(c, 20, "violet", xs=(-2.6, 1.8))
    c.poly([(-6, 46), (5, 46), (6.4, 15), (-7, 15)], "violet", planes(-7, 6.4, (.3, .7), (2, 1, 0)))
    desk(c, 31, "violet")
    stamp(c, 13, 38)
    face(c)
    sleeve(c, (1, 41), (1.4, 33), (9, 35.6), "violet", 2.5, .0, "white", fist=(2.4, .6))
    # 披肩甩到背后，只盖住后半边，一直垂到小腿
    c.poly([(-4.4, 49), (4.4, 49), (1, 38), (-3, 12), (-14, 12)], "violet",
           lambda X, Y: np.where(X < -6 - (49 - Y) * .12, 4, np.where(X < -1 - (49 - Y) * .1, 3, 2)))
    c.poly([(-13.4, 14), (-2.7, 14), (-3, 12), (-14, 12)], "white", planes(-14, -3, (.5,), (4, 3)))
    plate(c)
    return c


def pi_guan():
    c = Cel()
    face(c, 48, 6, True)
    cape(c, 43, 0, -20, 18, hem=3)
    c.poly([(3.6, 41), (5, 41), (12, 4), (10.6, 4)], "violet", 0)          # 前襟：一道直缝
    plate(c, -10, 22, 50, 3)
    return c


# ===================================================================== 三、立领
def board(c, rim=((-10, 57), (7.6, 47)), base=((5.4, 43), (-7, 43))):
    """漏斗领：敞着口，后高前低，口沿一道白边"""
    p = [rim[0], *rim[1:], *base]
    c.poly(p, "ink", lambda X, Y: np.where(X < -4.5, 3, np.where(X < 2, 2, 1)))
    c.poly([*rim, *[(x, h - 1.3) for x, h in rim[::-1]]], "white", 3)


def ling_hair(c, h=57, old=False):
    c.rows(["..xxwwwvv..", ".xxwwwwvvv.", "xxwwwwvvvvv"] if not old else ["..zzyyyxx..", ".zzyyyyxxx.", "zzyyyyxxxxx"], -5, h, keys(hair="hair" if old else "ihair"))


def ling_xun():
    c = Cel()
    legs(c, 30, "ink", bh=12)
    box(c, -7, 6, 17, 45, "ice", (4, 3, 2), (.26, .68))
    box(c, 3, 4, 17, 45, "ink", (2,), ())
    box(c, -7, 6, 17, 19, "ink", (3, 2, 1))
    hang(c, "ice", (4, 3, 2), (.3, .8), "ink", "ink", 25)
    face(c)
    ling_hair(c)
    board(c)
    return c


def ling_cha():
    c = Cel()
    legs(c, 12, "ink", xs=(-2.6, 1.8))
    c.poly([(-7, 32), (6, 32), (8, 6), (-9, 6)], "ink", planes(-9, 8, (.24, .66), (3, 2, 1)))
    box(c, -7, 6, 28, 45, "ice", (4, 3, 2), (.26, .68))
    desk(c, 31, "ice", glove="ink")
    stamp(c, 13, 38)
    sleeve(c, (-1.4, 41), (-.6, 33), (9, 35.6), "ice", 2.6, .24, glove="ink", cuff="ink", fist=(2.4, .6))
    face(c)
    c.ell(-3.6, 59.6, 3.2, 3, "ihair", .1)              # 脑后一个紧紧的髻
    ling_hair(c)
    board(c)
    return c


def ling_guan():
    c = Cel()
    c.poly([(-3, 3), (8.6, 3), (8.6, 0), (-3, 0)], "ink", 1)
    c.poly([(-7, 46), (5, 46), (6.6, 2), (-14, 1)], "ice",
           lambda X, Y: np.where(X < -4 - (46 - Y) * .14, 4, np.where(X < 2 - (46 - Y) * .02, 3, 2)))
    box(c, 3, 4, 2, 46, "ink", (2,), ())
    c.poly([(-4.4, 44), (1, 44), (-2, 33), (-9, 28), (-9, 33), (-6, 36)], "ice", 4)      # 手背在身后
    c.ell(-9, 30, 2.4, 2.3, "ink", .1)
    face(c, 54, 6, True)
    ling_hair(c, 57, True)
    board(c, ((-15, 63.6), (-3, 54), (7.6, 47)), ((5.4, 43), (-7, 41)))
    return c


SETS = {"tong": ("一_直筒", tong_xun, tong_cha, tong_guan), "pi": ("二_披肩", pi_xun, pi_cha, pi_guan), "ling": ("三_立领", ling_xun, ling_cha, ling_guan)}


# ===================================================================== 出图
def folk(n, i=0, flip=False):
    f = A.OUT / n / f"{n}.png"
    j = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
    (w, h), (ax, ay), c = j["frame"], j["anchor"], j.get("cols", 1)
    im = Image.open(f).convert("RGBA").crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h))
    return (im.transpose(Image.Transpose.FLIP_LEFT_RIGHT), w - 1 - ax, ay) if flip else (im, ax, ay)


def put(o, who, x, y, i=0, flip=False):
    """who 是警察的图，或者已有角色的名字；y 是脚踩的那一行"""
    if isinstance(who, str):
        im, ax, ay = folk(who, i, flip)
    else:
        im, ax, ay = (who.transpose(Image.Transpose.FLIP_LEFT_RIGHT), A.W - 1 - A.FX, A.FY) if flip else (who, A.FX, A.FY)
    b = im.getbbox()
    o.alpha_composite(im.crop(b), (x - ax + b[0], y - ay + b[1]))


def save(im, name, k):
    im.resize((im.width * k, im.height * k), 0).convert("RGB").save(OUT / f"{name}_{k}倍.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ".gdignore").touch()
    street = Image.open(A.ROOT / "art" / "sand_town" / "_preview" / "街景.png").convert("RGBA").crop((214, 0, 694, 270))
    three = Image.new("RGBA", (480, 336))
    for q, (key, (name, *fn)) in enumerate(SETS.items()):
        xun, cha, guan = (Image.fromarray(f().down()) for f in fn)
        for n, im in (("xun", xun), ("cha", cha), ("guan", guan)):
            im.save(OUT / f"{key}_{n}.png")
        row = Image.new("RGBA", (150, 76), (222, 200, 184, 255))
        row.paste((150, 95, 100, 255), (0, 70, 150, 76))
        for im, x in ((xun, 24), (cha, 68), (guan, 122)):
            put(row, im, x, 69)
        save(row, name + "_三个人", 8)
        o = street.copy()
        put(o, "sand_piaojie", 34, 215)
        put(o, xun, 150, 215), put(o, xun, 172, 215)
        put(o, guan, 224, 215, flip=True)
        put(o, "sand_zhengyi", 266, 215, flip=True)
        put(o, cha, 392, 215)
        o.save(OUT / f"{name}_街景.png")
        save(o, name + "_街景", 4)
        three.paste(o.crop((0, 128, 480, 240)), (0, 112 * q))
    save(three, "三套对照", 4)


if __name__ == "__main__":
    main()
