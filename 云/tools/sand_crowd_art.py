#!/usr/bin/env python3
"""集市的路人 → art/characters/sand_crowd_01 … 18/。一套能搭配的零件：身形 BODY × 脸 FACE × 头上 HAT × 手里 HOLD × 衣服颜色，PEOPLE 里一行就是一个人。
要加人：往 PEOPLE 末尾添一行，重跑就多一张图。

每个人只有三种动作：walk 走、idle 站着看、haggle 讨价还价。颜色整体压灰压低（mute），不抢警察和章鱼；没有紫色、青绿、大红。
用法（在 云/ 下）：
  "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/sand_crowd_art.py [crowd_01 ...]
"""
import math
import sys
from functools import partial
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sand_market_folk_art as M  # noqa: E402
from sand_market_folk_art import A, K, T, near, puppet, rot, step  # noqa: E402

GRAY = np.array([150, 126, 112.])


def mute(c):
    """往自己的灰和土色里各靠一点"""
    c = np.array(c, float)
    c = c + (c.mean() - c) * .26
    return tuple(int(round(v)) for v in c + (GRAY - c) * .17)


for _n in list(A.MATS):
    A.MATS[_n] = [mute(c) for c in A.MATS[_n]]

# ===================================================================== 脸（14 宽，从眉毛往下）
FACE = {
    "plain": ["..xwdccccOoc..", "..xwdecccOocc.", "..wcdeeccdddd.", "...ccddecddd..", "...bccddaac...", "....bcccbb...."],
    "nose":  ["..xwdccccOocc.", "..xwdecccOoccc", "..wcdeeccddddd", "...ccddecddddc", "...bccddaacc..", "....bcccbb...."],
    "beard": ["..ywdccccOoc..", "..ywdecccOocc.", "..yxdeecccddd.", "..yyxddcczyxx.", "...zyyyzzyxxx.", "...zzyyyyyxx..", "....zzyyyxx..."],
    "cheek": [".xwddccccOoc..", ".xwdeeeccOoc..", ".wcdeeeecdddd.", ".ccddeeeddddd.", ".bccddddaacc..", "..bbcccccbb..."],
    "stache": ["..xwdccccOoc..", "..xwdecccOocc.", "..wcdeecczyyx.", "...ccddczyyyxx", "...bccddaacx..", "....bcccbb...."],
    "small": ["...xwdcccOoc..", "...xwdeccOocc.", "...wcdeccddd..", "....ccddaac...", ".....bccb....."],
}
# ===================================================================== 头上：0-4 用帽子的料子，B-F 用头巾的料子，v-z 头发，a-e 光头
HAT = {
    "bald":   ["....eddd......", "...eedddcc....", "..eeeddddcc..."],
    "bowl":   ["....34432.....", "...3443322....", "..344433222...", "..211111110..."],
    "felt":   ["....3332......", "....34322.....", "....34322.....", "...334322.....", "...334322.....", ".44433332222..", "..1111111100.."],
    "flat":   ["....4443332...", "44444433333222", ".2211111111100"],
    "turban": ["...FFEEED.....", ".FFEEEEDDDD...", "FFEEEDDDDDCC..", "FEEDDDDCCCCC..", ".DDDCCCCCBB..."],
    "scarf":  ["....FEED......", "..FFFEEEDD....", ".FFEEEEDDDDC..", ".FEEDDDCCCCC.."],
    "topknot": ["....zyx.......", "...zzyyx......", "....yyx.......", "...zyyyxx.....", "..zyyyyxxxw...", "..zyyyxxxwwc.."],
    "curls":  ["....zzyyx.....", "..zzzyyyxxx...", ".zzyyyyyxxxw..", "zzyyyyxxxxxww.", "zyyyxxxwwccc.."],
    "fez":    ["....3332......", "....3322......", "...22110......", "..xyyxxxww...."],
    "crop":   ["....zyyx......", "...zyyyxxw....", "..zyyyxxxwwc.."],
}


def scarf_tail(c, p, mat):
    x, h = p["head"]
    d = p["look"]
    a = p.get("sway", 0)
    c.ribbon([(x - 4 * d, h + 5), (x - 6.4, h - 1), (x - 7 - a, h - 8)], lambda t: 2.0 + .8 * t, lambda t: 2.0 + .4 * t, mat, .04)


# ===================================================================== 身形
BODY = {
    # 高瘦，袍子到地
    "tall":  dict(st=dict(lo=3, al=8.4, aw=2.5, wb=lambda t: 3.8 + 2.4 * t, wf=lambda t: 3.6 + 2.4 * t, neck=1.8, fold=((-.05, -.3, .35, .13), (.4, .5, .4, .12))), hip=(0, 20), chest=(.4, 36.6), head=(3, 37.4), v=1.8),
    # 矮胖
    "round": dict(st=dict(lw=2.8, ll=5.2, al=7.2, aw=3.0, wb=lambda t: 5.6 + 3.0 * math.sin(min(1, t * 1.25) * 2.2), wf=lambda t: 5.8 + 3.8 * math.sin(min(1, t * 1.25) * 2.0), neck=2.7, sh=(-2.8, 3.6, 4.4)), hip=(0, 11.4), chest=(0, 26.6), head=(2.4, 27), v=1.4),
    # 宽肩，结实
    "broad": dict(st=dict(lw=3.2, ll=7.4, al=8.4, aw=3.3, wb=lambda t: 6.8 - 1.6 * t, wf=lambda t: 6.4 - 1.2 * t, neck=2.8, sh=(-2.8, 3.8, 4)), hip=(0, 15.4), chest=(.4, 32.4), head=(3.2, 32.8), v=2.0),
    # 驼背的老人
    "bent":  dict(st=dict(lw=2.6, ll=6.2, al=7.4, aw=2.4, bow=2.4, wb=lambda t: 4.4 + 2.6 * math.sin(t * 2.6), wf=lambda t: 4.0 + 1.0 * math.sin(t * 2.6), neck=2.0), hip=(-1.4, 13), chest=(3.4, 26), head=(8, 24.4), v=1.1),
    # 长裙，腰细下摆大
    "skirt": dict(st=dict(lo=3, al=7.8, aw=2.4, wb=lambda t: 4.2 - 1.8 * math.sin(min(1, t * 2.2) * 3.1) + 5.2 * max(0, t - .3), wf=lambda t: 4.2 - 1.6 * math.sin(min(1, t * 2.2) * 3.1) + 5.0 * max(0, t - .3), neck=1.9), hip=(0, 18), chest=(.2, 31.4), head=(2.4, 32), v=1.6),
    # 寻常个头，短衣长裤
    "lean":  dict(st=dict(lw=2.7, ll=7.6, al=8.0, aw=2.5, wb=lambda t: 4.4 + .6 * math.sin(t * 3), wf=lambda t: 4.2 + .8 * math.sin(t * 3), neck=2.0), hip=(0, 15.6), chest=(.2, 30), head=(2.8, 30.6), v=2.0),
    # 半大孩子
    "kid":   dict(st=dict(lw=2.1, ll=4.4, al=5.6, aw=2.0, k=.8, wb=lambda t: 3.4 + 1.2 * t, wf=lambda t: 3.4 + 1.2 * t, neck=1.7, sh=(-1.4, 2, 2.6)), hip=(0, 9), chest=(0, 18.4), head=(1.8, 18.4), v=2.2),
}


# ===================================================================== 手里拿的。每样：外侧手放哪（相对胸口）、画在身后还是身前
def basket(c, x, h, m="hay", fill="leaf"):
    c.ribbon([(x - 5, h - 1), (x - 4, h + 6), (x, h + 8), (x + 4, h + 6), (x + 5, h - 1)], .8, .8, "wood", 0)
    if fill:
        for dx, dh in ((-2.6, .6), (.6, 1.4), (3, .4)):
            c.ell(x + dx, h + dh, 2.3, 2.2, fill, .1 - .1 * dx / 3)
    c.poly([(x - 6, h), (x + 6, h), (x + 4.6, h - 6.4), (x - 4.4, h - 6.4)], m, lambda X, Y: np.where(Y > h - 1.4, 4, np.where(X < x - 2, 3, np.where(X < x + 2.4, 2, 1))))


def h_basket(c, p, x, h, front):
    if front:
        basket(c, x + 6, h - 9.4)


def h_eggs(c, p, x, h, front):
    if front:
        X, H = x + 8.4, h - 6                            # 一个浅篮子，不带提手
        for dx, dh in ((-3.4, .8), (0, 1.8), (3.2, .8)):
            c.ell(X + dx, H + dh, 2.2, 2.4, "pale", .16 - .04 * dx)
        c.poly([(X - 6.6, H), (X + 6.6, H), (X + 4.2, H - 4.4), (X - 4, H - 4.4)], "straw", lambda A_, Y: np.where(Y > H - 1.4, 4, np.where(A_ < X, 3, 2)))


def h_sack(c, p, x, h, front):
    if not front:                                        # 肩上搭个袋子，坠在背后
        c.ribbon([(x + 3, h - 3), (x - 4, h + .4), (x - 9, h - 5), (x - 9.4, h - 13)], lambda t: 1.6 + 4.8 * t ** 1.3, lambda t: 1.6 + 3.4 * t ** 1.3, "linen", .06, lambda s, t: np.where(np.abs(t - .28) < .03, -.3, 0))


def h_roll(c, p, x, h, front):
    if not front:                                        # 里侧肩上一卷席子，头在前面
        c.ribbon([(x - 14, h - .6), (x + 13, h + 2.4)], 3.1, 3.1, "hay", .02, lambda s, t: np.where((np.abs(t - .26) < .025) | (np.abs(t - .72) < .025), -.34, 0))
        c.ell(x + 13, h + 2.4, 1.4, 3.0, "straw", -.15)


def h_jar(c, p, x, h, front):
    if front:                                            # 头上顶一只罐子
        x, h = p["head"]
        h += p["_top"]
        c.poly([(x - 3.2, h + 13.4), (x + 4.2, h + 13.4), (x + 4.2, h + 11.8), (x + 2.4, h + 11.4), (x + 2.6, h + 9.4), (x + 6.4, h + 7.4), (x + 7, h + 4.4), (x + 5, h + 1.4), (x + 3, h - .6), (x - 2, h - .6), (x - 4, h + 1.4), (x - 6, h + 4.4), (x - 5.4, h + 7.4), (x - 1.6, h + 9.4), (x - 1.4, h + 11.4), (x - 3.2, h + 11.8)], "glaze",
               lambda X, Y: np.where((Y > h + 11.8) | (np.abs(Y - h - 6.4) < .6), 4, np.where(X < x - 2.4, 4, np.where(X < x + 1.4, 3, np.where(X < x + 4, 2, 1)))))


def h_stick(c, p, x, h, front):
    if front:
        c.pole(p["nhand"][0], p["nhand"][1] + 4, p["nhand"][0] + p.get("lean", 0), 0)


def h_hen(c, p, x, h, front):
    if front:                                            # 胳膊底下夹只鸡
        q = p.get("peck", 0)
        X, H = x + 5, h - 11
        c.ribbon([(X - 5, H + 1), (X - 9, H + 4.4)], lambda t: 2.4 - .8 * t, lambda t: 2.4 - .8 * t, "ox", 0)
        c.ell(X, H, 6.0, 4.2, "pale", .05, 8, lambda u, v: np.where(v < -.4, -.25, 0))
        c.ribbon([(X + 3.6, H + 1), (X + 6.4, H + 5 + q)], 1.8, 1.8, "pale", .1)
        c.ell(X + 6.8, H + 6.4 + q, 2.0, 1.9, "pale", .15)
        c.ribbon([(X + 5.4, H + 8.4 + q), (X + 7.6, H + 8.6 + q)], .9, .9, "rust", 0)
        c.ribbon([(X + 8.4, H + 6.2 + q), (X + 10.4, H + 5.6 + q)], .7, .6, "straw", .1)


def h_pots(c, p, x, h, front):
    if front:                                            # 一串小罐子
        n = p["nhand"]
        a = p.get("sway", 0)
        c.ribbon([(n[0], n[1]), (n[0] + a * .5, n[1] - 11)], .7, .7, "wood", 0)
        for i, m in enumerate(("clay", "glaze", "clay")):
            c.ell(n[0] + a * .2 * i, n[1] - 3.4 - i * 4.2, 2.7, 2.2, m, .08)


def h_bread(c, p, x, h, front):
    if front:
        n = p["nhand"]
        c.ell(n[0] + 1.6, n[1] + 2.4, 4.6, 2.1, "wheat", .26, 24)


def h_cloth(c, p, x, h, front):
    if front:                                            # 小臂上搭一块布
        c.ribbon([(x + 3, h - 10), (x + 3.4, h - 16), (x + 3, h - 21)], lambda t: 3.0 + .4 * math.sin(t * 5), lambda t: 3.2 + .6 * math.sin(t * 5), p["_c2"], .06, lambda s, t: np.where(np.abs(s) < .2, -.18, 0) + np.where(np.abs(t - .86) < .05, .3, 0))


# 名字: (画法, 走路时外侧手, 站着时外侧手)。None = 甩手 / 垂着
HOLD = {
    "none": (None, None, None), "back": (None, None, (-6, -15, 200, "fist")), "arms": (None, None, (6, -9, 20, "fist")),
    "basket": (h_basket, (5, -9.4, 350, "fist"), (5, -9.4, 350, "fist")), "eggs": (h_eggs, (7, -6, 0, "flat"), (7, -6, 0, "flat")),
    "sack": (h_sack, (5.6, -7, 110, "fist"), (5.6, -7, 110, "fist")), "roll": (h_roll, (12, -2, 80, "fist"), (12, -2, 80, "fist")),
    "jar": (h_jar, None, None), "stick": (h_stick, (9, -11, 60, "fist"), (9, -11, 60, "fist")), "hen": (h_hen, (7, -12, 0, "flat"), (7, -12, 0, "flat")),
    "pots": (h_pots, (5, -13, 280, "fist"), (5, -13, 280, "fist")), "bread": (h_bread, (7, -4, 60, "fist"), (7, -4, 60, "fist")), "cloth": (h_cloth, (6, -9, 0, "fist"), (6, -9, 0, "fist")),
}

# ===================================================================== 名单：身形、脸、头上、手里、衣服、裤子、帽子/头巾、头发、说明
PEOPLE = [
    ("tall", "beard", "turban", "back", "linen", "linen", "tan", "wood", "高个，缠头，背着手逛"),
    ("round", "cheek", "scarf", "basket", "cocoa", "slacks", "wheat", "dark", "胖，包头巾，挎一篮菜"),
    ("broad", "stache", "bald", "sack", "tan", "slacks", "tan", "dark", "光头大个，背袋子"),
    ("bent", "nose", "felt", "stick", "moss", "linen", "cocoa", "hair", "驼背老人，毡帽，拄棍"),
    ("skirt", "plain", "topknot", "cloth", "peach", "peach", "wheat", "auburn", "高髻，胳膊上搭着布"),
    ("lean", "plain", "crop", "roll", "wheat", "slacks", "wheat", "dark", "扛席子的"),
    ("kid", "small", "curls", "bread", "hay", "linen", "hay", "auburn", "爆炸头小孩，啃饼"),
    ("skirt", "small", "scarf", "jar", "ox", "ox", "pale", "dark", "头上顶罐子"),
    ("lean", "nose", "flat", "hen", "slacks", "tan", "straw", "wood", "平顶宽帽，夹着一只鸡"),
    ("tall", "nose", "fez", "arms", "wheat", "wheat", "ox", "hair", "瘦高老头，小圆帽，抄着手"),
    ("round", "beard", "bowl", "pots", "moss", "cocoa", "hay", "wood", "胖胡子，提一串小罐"),
    ("bent", "small", "scarf", "eggs", "linen", "ox", "moss", "hair", "驼背老太太，捧一篮蛋"),
    ("broad", "beard", "flat", "none", "ox", "linen", "wheat", "dark", "大个，宽帽，空着手"),
    ("kid", "small", "bowl", "none", "ox", "slacks", "straw", "dark", "戴大人帽子的小孩"),
    ("lean", "stache", "turban", "basket", "clay", "linen", "pale", "wood", "白缠头，小胡子，挎篮子"),
    ("tall", "plain", "curls", "cloth", "cocoa", "cocoa", "wheat", "hair", "花白卷发，高个，搭着布"),
    ("round", "plain", "topknot", "bread", "hay", "ox", "hay", "wood", "矮胖，扎髻，边走边吃"),
    ("skirt", "cheek", "curls", "arms", "tan", "tan", "tan", "dark", "大卷发，抱着胳膊"),
]
C2 = ("clay", "wheat", "hay", "linen", "moss")
WHO, ANIMS, INFO = {}, {}, {}


def look_of(i):
    b, f, hat, hold, cloth, legs, cap, hair, note = PEOPLE[i]
    B = BODY[b]
    rows = HAT[hat] + FACE[f]
    draw, wh, ih = HOLD[hold]

    def back(c, p):
        if hat == "scarf":
            scarf_tail(c, p, cap)
        if draw:
            draw(c, p, *p["chest"], False)

    def front(c, p):
        if draw:
            draw(c, p, *p["chest"], True)
    mats = [((lambda s, t: np.abs(t - .52) < .04), "wood"), ((lambda s, t: t > .88), "tan"), ((lambda s, t: t < .10), "linen"), ((lambda s, t: s > .30), "wheat"), None][i % 5]
    st = dict(B["st"], farfirst=True, cloth=cloth, legs=legs, shoe=("wood", "cocoa", "skin")[i % 3], heads={"ok": rows}, back=back, front=front, keys=dict(hat=cap, cloth=cap, hair=hair), bare=(.55, .8, .4)[i % 3],
              mat=M.band((mats[1], mats[0])) if mats and mats[1] != cloth else None)
    return st, B, wh, ih, len(rows)


def person(i, **kw):
    st, B, wh, ih, n = look_of(i)
    return puppet(st, {**kw, "_top": n, "_c2": C2[i % 5]})


def person_anims(i):
    st, B, wh, ih, _ = look_of(i)
    (hx, hh), (cx, ch), (dx, dh) = B["hip"], B["chest"], B["head"]
    al = B["st"]["al"]
    at = lambda s, x=0, h=0: s and (cx + x + s[0], ch + h + s[1], s[2], s[3])
    low = ch - B["st"].get("sh", (0, 0, 4))[2] - al * 1.72              # 手垂着的高度
    hang = lambda x, h=0, d=-1.6: (cx + x + d, low + h, 275, "fist")
    pos = lambda x=0, h=0, hx_=0, hh_=0, **k: dict(hip=(hx, hh), chest=(cx + x, ch + h), head=(dx + x * 1.2 + hx_, dh + h * 1.1 + hh_), **k)
    I = lambda x=0, h=0, a=0, b=0, **k: pos(x, h, a, b, **{**dict(nhand=at(ih, x, h) or hang(x, h), fhand=hang(x, h, 3)), **k})
    An = {}
    # 站着看：呼吸、探头看摊子、回头看一眼。每人起头不同，站一排不会一起动
    seq = [0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2, 3, 3, 0, 0, 1, 1, 1, 4, 4, 4, 4, 0, 1]
    k = 0 if i % 3 == 0 else (6 if i % 3 == 1 else 13)
    An["idle"] = [I(), I(0, -.7, sway=.4), I(1.6, -.8, 1.4, -.6, peck=1), I(1.6, -.8, 1.4, -1.2, face="shut"), I(-.3, 0, -1.6, 0, look=-1, peck=-1)], True, "站着看：探头瞧瞧，回头看一眼", [0, 0] + seq[k + 2:] + seq[:k + 2]
    # 讨价还价：伸出手比个数，对方不肯，摇头摆手，扭头要走，又回来
    f = lambda x, h, a, s="flat": (cx + x + max(0, dx - cx - 2.6), ch + h, a, s)
    An["haggle"] = [
        I(1.2, -.3, .4, 0, fhand=f(13, -5, 40)), I(1.2, -.3, .8, -.6, fhand=f(14.4, -8, 0), peck=1), I(-1, .3, -1, .4, fhand=f(10, 0, 95), face="wide"),
        I(-.6, 0, -1.4, 0, look=-1, fhand=f(9, -9, 60)), I(-.6, 0, .6, 0, face="shut", fhand=f(9, -9, 60)), I(1.8, -1, 1, -1, fhand=f(12, -10, 10, "fist"), peck=-1),
    ], True, "讨价还价：伸手比价，瞪眼，摇头，凑近再磨一句", ([0, 0, 1, 0, 1, 1, 2, 2, 2, 3, 3, 4, 4, 3, 3, 5, 5, 5, 1, 0], [0, 0, 2, 2, 4, 3, 4, 3, 0, 1, 0, 1, 5, 5, 5, 5, 0], [0, 0, 1, 1, 5, 5, 5, 2, 2, 4, 4, 3, 3, 3, 3, 0, 1, 0])[i % 3]
    fr, v = [], B["v"]
    for j in range(8):
        q = j / 8
        w, w2 = math.sin(2 * math.pi * q), math.cos(4 * math.pi * q)
        g = lambda ph: (lambda z: (z[0], z[1], z[2] * .6))(step(q + ph, v, 8, .60, 2.2, .8))
        b = .55 * -w2
        lean = 1.0 if v > 1.5 else .4
        sw = 3.4 * math.cos(2 * math.pi * q) * (al / 8)
        nh = at(wh, lean, b)
        if nh and PEOPLE[i][3] == "stick":
            nh = (nh[0] + 1.6 * math.cos(2 * math.pi * q), nh[1], nh[2], nh[3])
        fr.append(pos(lean, b, 0, .2 * w2, nfoot=g(0), ffoot=g(.5), nhand=nh or hang(lean - sw, b + abs(sw) * .22), fhand=hang(lean + sw, b + abs(sw) * .22, 2.4), sway=w, peck=.7 * w2, lean=1.6 * math.cos(2 * math.pi * q), hem=-.5 * w))
    An["walk"] = fr, True, f"走路，每帧往前 {v} 像素（{round(v * 10)} 像素 / 秒）"
    return An


for _i, _p in enumerate(PEOPLE):
    _n = f"crowd_{_i + 1:02d}"
    WHO[_n], ANIMS[_n] = partial(person, _i), partial(person_anims, _i)
    INFO[_n] = dict(note=f"路人：{_p[8]}。不挡路，不抓人", walk=round(BODY[_p[0]]["v"] * 10))


def render(job):
    T.WHO.update(WHO)
    return T.render(job)


if __name__ == "__main__":
    K.main(WHO, ANIMS, INFO, render, "tools/sand_crowd_art.py")
    out = A.OUT / "sand_crowd_01" / "_preview"
    row = lambda a, xs, an, fr: [(f"sand_crowd_{a + j:02d}", x, an, fr(j), bool(j % 4 == 2)) for j, x in enumerate(xs)]
    xs = [26 + 44 * j for j in range(9)]
    K.group(out / "路人_一到九.png", row(1, xs, "idle", lambda j: 0), 4, 440)
    K.group(out / "路人_十到十八.png", row(10, xs, "idle", lambda j: 0), 4, 440)
