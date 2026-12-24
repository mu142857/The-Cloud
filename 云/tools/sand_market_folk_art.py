#!/usr/bin/env python3
"""集市有名字的十一个人和一只鹅 → art/characters/sand_<名字>/。以后改他们只改这一个文件。名字和 docs/砂岩星球/集市.json 的 people 一致。

healer 郎中（大热天裹着厚围巾，红鼻子）、scribe 写信的（纸拖到地上）、candy 糖嫂（两个圆发髻，扛一杆糖）、teller 说书的（瘦长、扇子）、
drummer 敲鼓的（胳膊比腿粗，耳朵塞棉花）、cowman 哞叔（草帽上翘着两根枝子，像牛角）、junkman 老瘪（头上扣一口瘪锅）、pickpocket 快手（帽檐压到眼睛）、
potseller 卖罐子的（大草帽，打盹）、clothseller 卖布的（头巾一层一层）、greens 卖菜的（顶一片大叶子）、goose 没人要的鹅。
身子用下面的 puppet()：一副通用的人偶，每人一份 style（身形、衣服、头），路人 sand_crowd_art.py 也用它。

坐着的凳面离地 10 格；老瘪坐在地上。只有警察能用紫色，青绿也不用。
用法（在 云/ 下）：
  "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/sand_market_folk_art.py [名字 ...]
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sand_canal_folk_art as K  # noqa: E402
from sand_canal_folk_art import A, MID, SEAT, T, arm, cord, leg  # noqa: E402
from sand_folk_art import Cel, folds, keys, near, ramp, rot, step  # noqa: E402

A.MATS.update({
    "pale":   ramp(.58, .85, .024, 66, 92),       # 郎中的袍子：旧白
    "brick":  ramp(.40, .62, .070, 30, 50),       # 说书的长衫
    "cocoa":  ramp(.36, .59, .042, 38, 62),       # 写信的
    "sugar":  ramp(.46, .72, .110, 18, 36),       # 糖
    "iron":   ramp(.36, .62, .014, 70, 95),       # 锅、旧零件
    "leaf":   ramp(.42, .70, .072, 134, 112),
    "tan":    ramp(.44, .68, .052, 50, 72),       # 皮子、褡裢
    "beak":   ramp(.56, .78, .105, 52, 74),
})
A.NAMES[:] = list(A.MATS)
MID.clear()
MID.update({n: i + 1 for i, n in enumerate(A.NAMES)})


# ===================================================================== 通用人偶
def shut(rows):
    """闭眼：眼睛那两行，上面抹平，下面一道"""
    e = [i for i, r in enumerate(rows) if "O" in r]
    out = list(rows)
    for i in e:
        if i == e[-1]:
            k = rows[i].index("O")
            out[i] = rows[i][:k - 1] + "a" + rows[i][k:].replace("O", "a").replace("o", "a")
        else:
            out[i] = rows[i].replace("O", "c").replace("o", "c")
    return out


def wide(rows):
    """瞪眼：眼睛往上多一格"""
    e = [i for i, r in enumerate(rows) if "O" in r]
    out = list(rows)
    k = rows[e[0]].index("O")
    r = list(out[e[0] - 1])
    r[k:k + 2] = ["O", "O"]
    out[e[0] - 1] = "".join(r)
    return out


def tilt(rows):
    """整个头往后仰倒：脸朝天，头顶朝左"""
    w = max(map(len, rows))
    g = [r.ljust(w, ".") for r in rows]
    return ["".join(g[c][w - 1 - r] for c in range(len(g))) for r in range(w)]


STYLE = dict(cloth="linen", legs="slacks", shoe="wood", al=7.6, aw=2.7, ll=7.6, lw=3.0, k=1.0, bare=.55, lbare=None, sleeve=None, wb=lambda t: 5 + math.sin(t * 2.6), wf=lambda t: 5 + math.sin(t * 2.6),
             lo=None, bow=0.0, mat=None, fold=((.1, .2, .45, .13),), neck=2.2, sh=(-2, 3, 4), keys={}, dx=6, chin=0, back=None, mid=None, front=None, top=None, farfirst=False)
POSE = dict(pose="stand", hip=(0, 16), chest=(0, 31), head=(2, 33), face="ok", look=1, nhand=(4, 18, 280, "fist"), fhand=(8, 18, 280, "fist"), nside=-1, fside=-1, nfoot=(3.4, 0, 0), ffoot=(-3.6, 0, 0),
            hem=0.0, over=True)


def faces(st, face):
    r = st["heads"]
    return r[face] if face in r else {"shut": shut, "wide": wide}[face](r["ok"])


def puppet(st, p):
    """st = 这个人长什么样，p = 这一帧什么姿势。顺序：后面的东西、腿、里侧胳膊、身子、中间的东西、脖子和头、前面的东西、外侧胳膊"""
    st = {**STYLE, **st}
    p = {**POSE, **st.get("pose", {}), **p}
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    sit, cl = p["pose"] == "sit", st["cloth"]
    if p["pose"] == "sit":
        hip = (-3, SEAT + 4)
    if st["back"]:
        st["back"](c, p)
    sl = st["sleeve"] or cl
    s0, s1, dn = st["sh"]
    far = lambda: p["fhand"] and arm(c, (ch[0] + s1, ch[1] - dn), p["fhand"], sl, False, p["fside"], st["al"], st["aw"] - .2, st["k"] * .95, st["bare"])
    if st["farfirst"]:                                   # 路人：里侧的手在腿后面
        far()
    if p["pose"] == "floor":                             # 盘腿坐地上
        c.ribbon([(hip[0] + 1, 4.6), (8, 5.4), (13, 2.6)], lambda t: 3.6 - 1.2 * t, lambda t: 3.6 - 1.2 * t, st["legs"], -.24)
    elif sit:
        leg(c, (hip[0] + 2, hip[1]), p["ffoot"] if p["ffoot"][0] > 4 else (11, 0, 0), st["legs"], False, 8.0, st["lw"], st["shoe"], 1, st["lbare"])
    elif st["lo"] is None:
        leg(c, (hip[0] - 1.5, hip[1]), p["ffoot"], st["legs"], False, st["ll"], st["lw"], st["shoe"], 1, st["lbare"])
        leg(c, (hip[0] + 1.5, hip[1]), p["nfoot"], st["legs"], True, st["ll"], st["lw"] + .2, st["shoe"], 1, st["lbare"])
    else:                                               # 袍子到地，只露鞋
        for near_, f in ((False, p["ffoot"]), (True, p["nfoot"])):
            d = 0 if near_ else 1
            q = rot((f[0], f[1]), f[2])
            c.poly([q(-2.2, 4.4), q(2, 4.4), q(4.8, 1.8), q(5.2, 0), q(-2.4, 0)], st["shoe"], lambda X, Y, x=f[0]: np.where(X < x, 3, 2) - d)
    if not st["farfirst"]:
        far()
    lo = hip[1] - (4 if sit else 2 if p["pose"] == "stand" else 3) if st["lo"] is None or sit else st["lo"]
    m = st["mat"]
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - st["bow"] - (1.4 if sit else 0), (ch[1] + lo) / 2 + st["bow"] * .8), (hip[0] + p["hem"], lo)], st["wb"], st["wf"], (lambda s, t: m(s, t, MID[cl])) if m else cl, 0, folds(st["fold"]))
    if sit:
        leg(c, (hip[0] + 1, hip[1] - .3), p["nfoot"] if p["nfoot"][0] > 4 else (6.4, 0, 0), st["legs"], True, 8.2, st["lw"] + .3, st["shoe"], 1, st["lbare"])
    if p["pose"] == "floor":
        c.ribbon([(hip[0] + 1, 4), (10, 4.6), (12, 2.4), (3, 1.8)], lambda t: 3.8 - 1.7 * t, lambda t: 3.8 - 1.7 * t, st["legs"], 0)
        c.ribbon([(3, 1.8), (-1.4, 1.6)], 1.8, 1.8, st["shoe"], .1)
    if st["mid"]:
        st["mid"](c, p)
    c.ribbon([(hd[0] - 1.2, hd[1] + 2), (ch[0], ch[1] - 1.2)], st["neck"], st["neck"], "skin", -.1)
    if st["top"] and p["look"]:
        st["top"](c, p, False)
    rows = faces(st, p["face"])
    w = len(rows[0])
    dx = st["dx"] if p["look"] > 0 else w - 1 - st["dx"]
    ks = keys(**{k: v for k, v in st["keys"].items() if len(k) > 1})
    ks.update({k: v for k, v in st["keys"].items() if len(k) == 1})
    c.rows(rows, near(hd[0]) - dx, near(hd[1]) + len(rows) - 1 - st["chin"], ks, p["look"] < 0)
    if st["top"]:
        st["top"](c, p, True)
    if st["front"]:
        st["front"](c, p)
    if p["nhand"]:
        arm(c, (ch[0] + s0, ch[1] - dn), p["nhand"], sl, True, p["nside"], st["al"], st["aw"], st["k"], st["bare"], p["over"])
    return c.down(), None


def lying(st, p, extra=None):
    """平躺，头朝左、脸朝天。p：breath 呼吸、nhand 手、toe 脚尖、quilt 盖什么"""
    st = {**STYLE, **st}
    p = {**dict(breath=0.0, nhand=(1, 9, 200, "flat"), toe=0.0, quilt=None, cross=False, face="shut"), **p}
    c = Cel()
    b = p["breath"]
    if extra:
        extra(c, p, False)
    for near_, y in ((False, 3.4), (True, 2.6)):
        if near_ and p["cross"]:                        # 跷着二郎腿
            kn, an = (13, 15), (22, 12.6 + p["toe"] * .5)
            c.ribbon([(6, 4), kn, an], lambda t: st["lw"] - .7 * t, lambda t: st["lw"] - .7 * t, st["legs"], 0)
            q = rot(an, 60 + p["toe"] * 9)
            c.poly([q(-1.8, 1.4), q(1.8, 1.4), q(5.0, .4), q(5.0, -1.2), q(-2.2, -1.6)], st["shoe"], 3)
        elif p["cross"]:
            leg(c, (5, 3.4), (15, 0, 0), st["legs"], False, 9.6, st["lw"], st["shoe"], 1, st["lbare"])
        else:
            c.ribbon([(4, y), (14, y - .2), (23, y - .4)], lambda t: st["lw"] - .6 * t, lambda t: st["lw"] - .6 * t, st["legs"], 0 if near_ else -.24)
            q = rot((23, y - .4), 78 + p["toe"] * 6)
            c.poly([q(-1.8, 1.4), q(1.8, 1.4), q(4.6, .4), q(4.6, -1.2), q(-2.2, -1.6)], st["shoe"], 3 if near_ else 1)
    m = st["mat"]
    c.ribbon([(-10, 4.4), (-2, 4.6 + b * .5), (7, 3.8)], 4.4, lambda t: 3.6 + b * math.sin(t * 3.1), (lambda s, t: m(-s, t, MID[st["cloth"]])) if m else st["cloth"], 0)
    if p["quilt"]:
        c.poly([(-9, 8.6 + b * .5), (-3, 10.4 + b), (4, 9.6 + b), (12, 7.0), (18, 6.6), (22, 9.4), (25, 10), (27, 7), (27.4, 0), (-9.4, 0)], p["quilt"],
               lambda X, Y: np.where(X + (Y - 4) * .3 < -6, 4, np.clip(np.round(1.0 + Y / 3.6 - .045 * np.abs(X) + .62 * np.sin(X * .42 + Y * .55)), 0, 4)).astype(int))
    if st.get("lie"):
        st["lie"](c, p)
    rows = [""] if st.get("lie") else tilt(faces(st, p["face"]))
    ks = keys(**{k: v for k, v in st["keys"].items() if len(k) > 1})
    ks.update({k: v for k, v in st["keys"].items() if len(k) == 1})
    c.rows(rows, -9 - len(rows[0]), len(rows) - 1, ks)
    if extra:
        extra(c, p, True)
    if p["nhand"]:
        arm(c, (-8, 5.4), p["nhand"], st["sleeve"] or st["cloth"], True, 1, st["al"] * .8, st["aw"] - .3, st["k"] * .95, st["bare"])
    return c.down(), None


def band(*rules):
    """衣服上换料子：每条 (材质, 条件(s,t))"""
    def f(s, t, base):
        m = np.full(s.shape, base)
        for mat, cond in rules:
            m[cond(s, t)] = MID[mat]
        return m
    return f


# ===================================================================== 郎中：大热天裹着厚围巾，红鼻子，袍子到地
H_HEAD = [
    "....4433......",
    "...443332.....",
    "...433322.....",
    "..zyxdccccc...",
    "..zxddcccOoc..",
    "..yxdeeccOocc.",
    "..ywdeedccqqq.",
    ".FFEEEDDDDrqC.",
    "FFEEEDDDDDCCCB",
    "FEEEDDDDDCCCB.",
    ".EEDDDDDCCCBB.",
    "..DDDDCCCBB...",
]


def herb(c, x, h, a=70):
    """一把草药"""
    P = rot((x, h), a)
    for i, d in enumerate((-44, 40, -14, 14)):
        q = rot(P(3, 0), a + d)
        c.ribbon([P(-2, 0), P(3, 0), q(7 + i % 2 * 2, 0)], lambda t: .7 + 1.0 * math.sin(max(0, t - .45) * 5.6), lambda t: .7 + 1.0 * math.sin(max(0, t - .45) * 5.6), "leaf", .12 if i % 2 else -.18)


def healer_mid(c, p):
    a = p.get("tail", 0)
    x, h = p["head"]
    c.ribbon([(x - 4, h + 2), (x - 8, h - 4 + a), (x - 8.6 - a, h - 13 + a)], lambda t: 1.8 + .8 * t, lambda t: 1.8 + .8 * t, "moss", 0, lambda s, t: np.where(np.abs(t - .80) < .06, .4, 0))        # 围巾尾巴
    if p.get("herb"):
        herb(c, *p["herb"])


HEALER = dict(cloth="pale", legs="pale", shoe="cocoa", lo=3, bow=1.0, al=8.4, aw=2.8, bare=.80, k=.9, wb=lambda t: 4.6 + 3.2 * t, wf=lambda t: 4.4 + 3.4 * t, heads={"ok": H_HEAD}, mid=healer_mid,
              fold=((-.1, -.35, .3, .12), (.3, .42, .4, .12)), keys=dict(hat="cocoa", hair="hair", cloth="moss", q=("coral", 2), r=("coral", 1)),
              mat=band(("tan", lambda s, t: np.abs(t - .50) < .035)), pose=dict(hip=(0, 20), chest=(1, 36), head=(4, 35)))


def healer(**kw):
    if kw.get("pose") == "lie":
        def wet(c, p, top):
            if top:                                     # 额头上一块湿布
                c.ribbon([(-19.4, 9 + p["wet"]), (-16, 12.4 + p["wet"]), (-12.6, 12 + p["wet"])], 1.4, 1.4, "apron", .15)
        return lying(HEALER, {**dict(wet=0, quilt="hay", nhand=None), **kw}, wet)
    return puppet(HEALER, kw)


def healer_anims():
    An = {}
    base = dict(herb=(12, 26, 70), nhand=(11, 25, 60, "fist"), fhand=None)
    An["idle"] = [dict(base), dict(base, chest=(1, 35.4), head=(4, 34)), dict(base, chest=(1, 35.4), head=(4, 34), face="shut", tail=.6), dict(base, head=(5, 35), tail=-.4), dict(base, head=(3, 35), tail=.4)], True, "拿着一把草药，隔一会儿打个冷战", \
        [0, 0, 0, 1, 1, 1, 0, 0, 0, 2, 2, 3, 4, 3, 4, 2, 1, 1]
    P_ = dict(fhand=(14, 25, 20, "flat"), nhand=(11.6, 27.4, 300, "flat"), head=(5, 33.6), chest=(1.4, 35.6))
    Q_ = dict(fhand=None, nhand=(12, 38, 120, "fist"))
    An["pulse"] = [
        dict(P_), dict(P_, face="shut"), dict(P_, head=(4, 33.6), face="shut", tail=.6), dict(P_, head=(6, 33.6), face="shut", tail=-.6), dict(P_, face="wide", head=(5, 35)),
        dict(fhand=None, nhand=(3, 24, 250, "fist"), head=(4, 34), chest=(1, 35.4)),
        dict(Q_, head=(3, 36)), dict(Q_, nhand=(10, 36, 120, "fist"), head=(1.4, 37), chest=(-.4, 36.4), face="shut", tail=1.4),
        dict(fhand=(9, 22, 280, "fist"), nhand=(5, 20, 280, "fist"), head=(4, 34), face="shut", chest=(1, 35.4)),
    ], False, "招牌动作：给自己把脉，把着把着摇头，瞪眼，吞一颗药", [0, 0, 1, 1, 1, 2, 3, 2, 3, 4, 4, 4, 5, 5, 6, 7, 7, 7, 8, 8]
    L = dict(pose="lie")
    An["lie"] = [dict(L), dict(L, breath=.9), dict(L, breath=1.5, wet=.4), dict(L, breath=.9, face="ok")], True, "自己不舒服，躺着，额头上一块湿布", [0, 0, 0, 0, 1, 1, 2, 2, 2, 2, 1, 1, 0, 0, 3, 3, 3, 1]
    return An


# ===================================================================== 写信的：头发束在脑后，圆眼镜，纸从板子上一直拖到地
W_HEAD = [
    "....zyyxx.....",
    "..zzyyyxxxx...",
    ".zzyyyxxxxxw..",
    ".zyyyxxxwwccc.",
    ".zyyxxwccqqqq.",
    ".yyxwdccqcOoq.",
    ".yyxwdecqcOoq.",
    ".yxxcdeecqqqdd",
    "..xx.cddedcdd.",
    ".....bcdddaa..",
    "......bccccb..",
]


def scribe_back(c, p):
    a = p.get("tail", 0)
    x, h = p["head"]
    c.ribbon([(x - 5, h + 5), (x - 8.4, h - 1), (x - 8 - a, h - 9)], lambda t: 2.4 - 1.0 * t, lambda t: 2.4 - 1.0 * t, "dark", .06)


def scribe_mid(c, p):
    r = p.get("roll", 0)                                 # 膝上一块板，纸从前沿搭下去
    c.ribbon([(5, 17.6), (23, 18.6)], 1.0, 1.0, "wood", .1)
    c.ribbon([(7, 19.2), (22.6, 20)], .9, .9, "apron", .3)
    pts = [(22.6, 20), (24.6, 17), (24.2, 9), (25, 2.0)]
    c.ribbon(pts + ([(28 + r, 1.2), (31 + r, 2.8)] if r else [(27, 1.2)]), 1.1, 1.1, "apron", .12)


def scribe_front(c, p):
    n = p["nhand"]
    if p.get("brush"):
        P = rot(n[:2], p["brush"])
        c.pole(*P(-p.get("tailp", 3), 0), *P(8, 0), "straw")
        q = P(9, 0)
        c.ell(*q, 1.5, 1.3, "dark", 0)


SCRIBE = dict(cloth="cocoa", legs="linen", shoe="wood", al=8.0, aw=2.5, bare=.62, wb=lambda t: 4.0 + 1.6 * math.sin(t * 2), wf=lambda t: 3.8 + 1.0 * math.sin(t * 2.4), heads={"ok": W_HEAD}, back=scribe_back, mid=scribe_mid,
              front=scribe_front, neck=1.9, keys=dict(hair="dark", q=("horn", 4)), mat=band(("apron", lambda s, t: (t < .10) | (s > .45 + .5 * t))), pose=dict(pose="sit", chest=(-1.4, 31), head=(2, 31.6), brush=300, fhand=(17, 21, 10, "flat"), nhand=(12, 25, 300, "fist")))


def scribe(**kw):
    return puppet(SCRIBE, kw)


def scribe_anims():
    An = {}
    w = lambda x, h=25.6, **k: dict(nhand=(x, h, 300, "fist"), chest=(-.6, 30.4), head=(3.4, 30), **k)
    An["idle"] = [w(8.6), w(10.4, 26.4), w(12), w(13.4, 26.4), dict(w(10, 29), brush=290, head=(3, 31.4))], True, "写信，写一行抬一下手", [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4]
    ch = dict(nhand=(7.8, 30.4, 80, "fist"), brush=300, tailp=5, fhand=(17, 21, 10, "flat"))
    An["ponder"] = [
        dict(ch, head=(1.4, 33), chest=(-2, 31.6)), dict(ch, head=(1.4, 33), chest=(-2, 31.6), face="shut", tail=.4), dict(ch, nhand=(7.8, 29.8, 80, "fist"), brush=292, head=(1.4, 33), chest=(-2, 31.6), face="shut"),
        dict(ch, face="wide", head=(2.4, 32.6), nhand=(13, 31, 70, "fist"), brush=75, tailp=3),
        w(8.6, roll=1), w(13.4, 25, roll=2, tail=1), w(9.4, 26, roll=3, tail=-.6), w(14, 25.6, roll=5, tail=1),
        dict(w(14, 27, roll=6), head=(2.4, 31), face="shut"),
    ], False, "招牌动作：咬着笔杆想，想到了，一口气写完，纸越拖越长", [0, 0, 1, 1, 2, 1, 2, 1, 3, 3, 3, 4, 5, 6, 7, 4, 5, 6, 7, 6, 7, 8, 8, 8, 0]
    return An


# ===================================================================== 糖嫂：身子像个桶，两个圆发髻，扛一杆插满糖的草把子，嗓门最大
S_HEAD = [
    "...zyyyxx.....",
    ".zzyyyyxxxx...",
    ".zyyyyxxxxxw..",
    "zyyyxxxwwcccc.",
    "yyyxxwccccOoc.",
    "yyxxwdccccOocc",
    ".xxwdeeccccddd",
    ".xwcdeqqccdddd",
    "..ccddqqcdaac.",
    "..bccddddddcc.",
    "...bbccccccb..",
]
S_SHOUT = S_HEAD[:3] + ["zyyyxxxwwcccc.", "yyyxxwcccccac.", "yyxxwdccccaacc", ".xxwdeqqcccddd", ".xwcdeqqcaaadd", "..ccddecaaaaa.", "..bccddcaaaaa.", "..bbccddcaaac.", "...bbccccccc.."]


def candy_top(c, p, after):
    x, h = p["head"]
    if not after:
        for dx, d in ((3.4, -.2), (-4.4, .08)):
            c.ell(x + dx * p["look"], h + 12.4, 3.6, 3.4, "auburn", d)


def candy_front(c, p):
    x, h, a = p["stick"]
    P = rot((x, h), a)
    c.pole(*P(0, 0), *P(0, 36))
    c.ribbon([P(0, 56), P(0, 46), P(0, 36)], lambda t: 3.4 + .8 * math.sin(t * 3.1), lambda t: 3.4 + .8 * math.sin(t * 3.1), "hay", .06, lambda s, t: np.where((np.abs(t - .3) < .05) | (np.abs(t - .7) < .05), -.25, 0))
    for i, (sx, sy, m) in enumerate(((-6.6, 53, "sugar"), (6.6, 54, "beak"), (-7, 44, "beak"), (7, 45.6, "sugar"), (0, 60, "sugar"), (6.4, 38, "sugar"), (-6.2, 36.6, "sugar"))):
        q, e = P(sx * .4, sy - (2.4 if sx else 6)), P(sx, sy)
        c.ribbon([q, e], .6, .6, "wood", 0)
        c.ell(*e, 2.5, 2.4, m, .1)
    for ln in p.get("cry", ()):
        c.ribbon([ln[0], ln[1]], lambda t: .7 + .6 * t, lambda t: .7 + .6 * t, "apron", .4)


CANDY = dict(cloth="coral", legs="slacks", lw=2.4, ll=5.4, bare=.4, al=7.4, aw=3.2, k=1.0, wb=lambda t: 6.0 + 3.6 * math.sin(min(1, t * 1.3) * 2.2), wf=lambda t: 6.4 + 4.4 * math.sin(min(1, t * 1.3) * 2.0), neck=3.0,
             heads={"ok": S_HEAD, "shout": S_SHOUT}, top=candy_top, front=candy_front, keys=dict(hair="auburn", q=("coral", 3)), sh=(-3, 4, 5),
             mat=band(("apron", lambda s, t: (s > .0 - .3 * t) & (t > .2)), ("apron", lambda s, t: np.abs(t - .52) < .04)), pose=dict(hip=(0, 12), chest=(0, 27.6), head=(2, 28.4), stick=(18, 0, 0), fhand=(16.4, 24, 80, "fist"), nhand=(-4.4, 16, 210, "fist")))


def candy(**kw):
    return puppet(CANDY, kw)


def candy_anims():
    An = {}
    An["idle"] = [dict(), dict(chest=(0, 27), head=(2, 27.6)), dict(look=-1, head=(0, 28.4))], True, "一手叉腰，一手扶着糖把子，看两头有没有客人", [0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 2, 2, 2, 2, 0]
    cry = lambda k: [((13.5 + k, 38.6), (18 + k * 1.6, 41.4 + k * .4)), ((14.4 + k, 35.4), (20.4 + k * 1.6, 35.4)), ((13.5 + k, 32.2), (18 + k * 1.6, 29.6 - k * .4))]
    Y = dict(stick=(-15, 0, 3), fhand=None, nhand=(6, 28, 60, "flat"))
    An["shout"] = [
        dict(chest=(-1.6, 28.6), head=(-.4, 30), face="shut", stick=(18, 0, 0)),
        dict(chest=(-2, 29.4), head=(-1, 31), face="shut", stick=(18, 0, 0), nhand=(4, 28, 40, "flat")),
        dict(chest=(2.4, 27.4), head=(6, 27.4), face="shout", nhand=(4.6, 26.4, 82, "flat"), stick=(20, 0, 0)),
        dict(chest=(2.4, 27.4), head=(6, 27.4), face="shout", nhand=(4.6, 26.4, 82, "flat"), stick=(20, 0, 0), cry=()),
        dict(chest=(1, 27), head=(3, 27.4), face="shut"),
    ], False, "招牌动作：吸足一口气，扯开嗓子喊", [0, 0, 1, 1, 1, 2, 3, 2, 3, 2, 3, 2, 4, 4, 0]
    for i, q in ((2, 0), (3, 1.4)):
        An["shout"][0][i]["stick"] = (-14, 0, 4)
        An["shout"][0][i]["fhand"] = (12, 20, 300, "flat")
        An["shout"][0][i]["cry"] = [((a[0] + 3, a[1] - 1), (b[0] + 3, b[1] - 1)) for a, b in cry(q)]
    for i in (0, 1, 4):
        An["shout"][0][i]["stick"] = (-14, 0, 4)
        An["shout"][0][i]["fhand"] = (8, 16, 280, "flat")
    return An


# ===================================================================== 说书的：瘦长，长衫，山羊胡，一把扇子，手边高脚小几上一碗茶
L_HEAD = [
    "....2443......",
    "...2444332....",
    "..24443332....",
    "..2222111100..",
    "..xwccccyyc...",
    "..xwdccccOoc..",
    "..wcdecccOocc.",
    "...cdeecccdddd",
    "...ccddecddcd.",
    "....bccddaac..",
    ".....bcczyy...",
    ".......zyyx...",
    "........zyx...",
    "........zy....",
]
L_TALK = L_HEAD[:9] + ["....bccdaaa...", ".....bccaaz...", "......bzyyx...", "........zyx...", "........zy...."]


def fan(c, x, h, a, open_):
    """扇子：合着是一根，打开是一片"""
    P = rot((x, h), a)
    if not open_:
        c.ribbon([P(-2, 0), P(10, 0)], 1.0, 1.0, "straw", .1)
        return
    pts = [P(0, 0)] + [P(11.5 * math.cos(math.radians(q)), 11.5 * math.sin(math.radians(q))) for q in range(-52, 53, 13)]
    c.poly(pts, "apron", lambda X, Y: np.where(((np.degrees(np.arctan2(Y - h, X - x)) - a + 180) % 360 - 180 + 58) % 26 < 13, 4, 3))


def teller_mid(c, p):
    c.ribbon([(22, 19.6), (22, 9), (22, 0)], lambda t: 1.2 + 2.0 * max(0, t - .7) * 3, lambda t: 1.2 + 2.0 * max(0, t - .7) * 3, "wood", -.05)
    c.ribbon([(14.6, 20.4), (29.4, 20.4)], 1.2, 1.2, "wood", .2)
    if p.get("cup") is None:
        cup(c, 25.4, 21.6)


def cup(c, x, h):
    x, h = near(x), near(h)
    c.poly([(x - 2.6, h + 4), (x + 2.6, h + 4), (x + 1.7, h), (x - 1.7, h)], "apron", lambda X, Y: np.where(X < x - .6, 4, np.where(X > x + 1, 2, 3)))


def teller_front(c, p):
    if p.get("cup"):
        cup(c, *p["cup"])
    if p.get("fan"):
        fan(c, *p["fan"])


TELLER = dict(cloth="brick", legs="brick", shoe="cocoa", lo=3, al=9.0, aw=2.6, bare=.82, k=.92, wb=lambda t: 4.0 + 2.6 * t, wf=lambda t: 3.8 + 2.6 * t, chin=3, heads={"ok": L_HEAD, "talk": L_TALK}, mid=teller_mid, front=teller_front, neck=1.9,
              fold=((-.05, -.3, .35, .13), (.4, .5, .4, .12)), keys=dict(hat="cocoa", hair="hair"), mat=band(("apron", lambda s, t: t < .05)), pose=dict(hip=(0, 21), chest=(.4, 38.4), head=(3.4, 39)))


def teller(**kw):
    return puppet(TELLER, kw)


def teller_anims():
    An = {}
    f = lambda x, h, a, o=False, **k: dict(nhand=(x, h, a, "fist"), fan=(x + 1.4 * math.cos(math.radians(a)), h + 1.4 * math.sin(math.radians(a)), a, o), **k)
    An["idle"] = [f(8, 27, 60, face="talk"), f(8, 27, 60), f(11, 30, 30, face="talk", head=(4.4, 38.6)), f(11, 30, 30, head=(4.4, 38.6)), f(6, 29, 100, True, head=(2.4, 39.4), face="shut"), f(6, 28, 88, True, head=(2.4, 39.4), face="talk")], True, "说着书，扇子点来点去，打开扇两下", \
        [0, 0, 1, 0, 1, 2, 3, 2, 3, 2, 0, 1, 4, 5, 4, 5, 4, 1]
    D = lambda **k: dict(dict(nhand=(3, 22, 280, "fist")), **k)
    An["suspense"] = [
        f(12, 34, 40, face="talk", head=(5.4, 38), chest=(1.4, 38), fhand=(13, 30, 40, "flat")),
        f(14, 40, 75, face="talk", head=(4.4, 40), chest=(.6, 39), fhand=(14, 34, 50, "flat")),
        f(14, 41, 80, face="wide", head=(4.4, 40.4), chest=(.6, 39), fhand=(15, 36, 60, "flat")),
        f(7, 28, 60, fhand=(15.4, 24, 340, "flat")),
        D(fhand=(16.4, 23, 0, "flat"), cup=(21, 22.4), chest=(1.6, 37.6), head=(5, 38)),
        D(fhand=(11, 37, 60, "flat"), cup=(10.6, 39.6), head=(2.6, 39.4), face="shut"),
        D(fhand=(9.6, 38.6, 70, "flat"), cup=(8.6, 41.6), head=(1.4, 40.4), chest=(-.4, 38.6), face="shut"),
        D(fhand=(12, 35.4, 40, "flat"), cup=(13.6, 36.4), head=(3, 39.4)),
    ], False, "招牌动作：讲到最要紧的地方，举着扇子停住……放下，端起茶慢慢喝，喝完瞟一眼", [0, 0, 1, 1, 2, 2, 2, 2, 2, 2, 3, 3, 4, 5, 6, 6, 6, 6, 5, 7, 7, 7, 4, 3]
    return An


# ===================================================================== 敲鼓的：肩膀和胳膊大，腿细短，耳朵塞两团棉花
B_HEAD = [
    "....edddc.....",
    "..eeeddddcc...",
    ".eeeddddddcc..",
    ".FFEEEDDDDCCC.",
    ".EEEDDDDCCCCB.",
    ".cddqqccccOoc.",
    ".cdqqqqcccOocc",
    ".cddqqccccdddd",
    ".bcddddeddddd.",
    "..bcdddzyyxxc.",
    "..bbcdddddcc..",
    "...bbbccccb...",
]


def mallet(c, x, h, a, l=15):
    P = rot((x, h), a)
    c.pole(*P(-3, 0), *P(l - 2, 0))
    c.ell(*P(l, 0), 4.0, 3.6, "apron", .1, a, lambda u, v: np.where(np.abs(u + .35) < .16, -.35, 0))


def drummer_back(c, p):
    x, h = p["head"]
    a = p.get("tail", 0)
    c.ribbon([(x - 5, h + 8), (x - 10, h + 6 + a), (x - 14, h + 2 + a * 2)], lambda t: 1.1 + .5 * t, lambda t: 1.1 + .5 * t, "sugar", 0)
    if p.get("fm"):
        mallet(c, *p["fm"])


def drummer_front(c, p):
    if p.get("nm"):
        mallet(c, *p["nm"])


DRUMMER = dict(cloth="wheat", legs="slacks", lw=2.8, ll=6.0, al=9.2, aw=4.0, bare=.06, k=1.15, wb=lambda t: 8.6 - 3.6 * t + math.sin(t * 3), wf=lambda t: 8.0 - 2.4 * t + math.sin(t * 3), neck=3.6, sh=(-3.4, 4.4, 4.4), back=drummer_back, front=drummer_front,
               heads={"ok": B_HEAD}, keys=dict(hair="wood", cloth="sugar", q=("apron", 4)), mat=band(("sugar", lambda s, t: t > .84)), pose=dict(hip=(0, 13), chest=(0, 32), head=(3, 32.6)))


def drummer(**kw):
    if kw.get("pose") == "lie":
        def ex(c, p, top):
            if top:
                c.ribbon([(-23, 1.4), (-13, 1.4)], 1.4, 1.4, "straw", 0)
        return lying(DRUMMER, kw, ex)
    return puppet(DRUMMER, kw)


def drummer_anims():
    An = {}
    def h(nx, nh, na, fx, fh, fa, **k):
        q = lambda x, y, a: (x + 1.5 * math.cos(math.radians(a)), y + 1.5 * math.sin(math.radians(a)), a)
        return dict(nhand=(nx, nh, na, "fist"), nm=q(nx, nh, na), fhand=(fx, fh, fa, "fist"), fm=q(fx, fh, fa), **k)
    I = lambda d=0, **k: h(-2.4, 17 - d, 250, 12, 19 - d, 300, chest=(0, 32 - d), head=(3, 32.6 - d * 1.2), **k)
    An["idle"] = [I(), I(.7), I(.7, face="shut", tail=.6)], True, "拎着两根鼓槌，等时候", [0, 0, 0, 0, 1, 1, 1, 2, 1, 1, 0, 0]
    U1 = h(-3, 42, 118, 14, 26, 20, chest=(-1.6, 32.6), head=(1, 33.4), tail=1.4, ffoot=(-5, 0, 0), nside=1)
    S1 = h(17, 31, 8, -2, 41, 118, chest=(2.6, 31), head=(6.4, 31), tail=-1.4, ffoot=(-5, 0, -10), face="shut")
    U2 = h(12, 24, 20, -3, 42, 118, chest=(-1.6, 32.6), head=(1, 33.4), tail=1.4, ffoot=(-5, 0, 0), fside=1)
    S2 = h(-4, 41, 122, 19, 31, 8, chest=(2.6, 31), head=(6.4, 31), tail=-1.4, ffoot=(-5, 0, -10), face="shut", nside=1)
    E = dict(nhand=(-4.4, 36.4, 48, "flat"), nside=1, fhand=(12, 19, 300, "fist"), fm=(12.8, 17.7, 300), head=(4.6, 32), chest=(1.6, 31.6))
    An["drum"] = [U1, S1, U2, S2, dict(S1, tail=.6, chest=(2, 31.4), head=(5.4, 31.6)), I(), dict(E), dict(E, head=(5.6, 31), chest=(2.4, 31.2), face="wide")], False, \
        "招牌动作：抡圆了敲三下（0.3、0.8、1.4 秒落槌），敲完拿手拢着耳朵：响了没有？", [0, 0, 0, 1, 1, 2, 2, 2, 3, 3, 0, 0, 0, 0, 1, 4, 4, 5, 6, 6, 7, 7, 7, 6, 5]
    L = dict(pose="lie", nhand=(0, 9, 190, "fist"))
    An["lie"] = [dict(L), dict(L, breath=1.2), dict(L, breath=2.2, nhand=(0, 10, 190, "fist")), dict(L, breath=2.2, nhand=(0, 10, 190, "fist"), toe=1)], True, "睡午觉，肚子一鼓一鼓", [0, 0, 0, 0, 1, 1, 2, 2, 2, 3, 2, 1, 1]
    return An


# ===================================================================== 哞叔：矮壮，草帽上翘着两根枝子，像长了牛角
M_HEAD = [
    "....3443322....",
    "...444333222...",
    "...444333222...",
    "234443333322221",
    ".2111111111110.",
    "...xwccccOoc...",
    "...wcdcccOocc..",
    "...ccdeccddddd.",
    "...bcddyyxdddd.",
    "....bcyyyxxc...",
    ".....bccccb....",
]


def cowman_top(c, p, after):
    if not after:                                        # 帽子两边翘着两根弯枝子
        x, h = p["head"]
        for d, b in ((-1, .16), (1, -.02)):
            c.ribbon([(x + d * 4, h + 9), (x + d * 9, h + 10.4), (x + d * 11, h + 14), (x + d * 9.6, h + 18)], lambda t: 1.7 - 1.0 * t, lambda t: 1.7 - 1.0 * t, "straw", b)


def cowman_mid(c, p):
    a = p.get("bell", 0)                                # 胸前挂个牛铃
    x, h = p["chest"]
    c.ribbon([(x - 1, h - 1), (x + 4, h - 5), (x + 5.4 + a, h - 9)], .8, .8, "wood", 0)
    c.ribbon([(x + 5.4 + a, h - 9), (x + 5.8 + a * 1.4, h - 13.4)], lambda t: 1.4 + 1.6 * t, lambda t: 1.4 + 1.6 * t, "mustard", .1)


def cowman_front(c, p):
    if p.get("staff"):
        x0, h0, x1, h1 = p["staff"]
        c.pole(x0, h0, x1, h1)


COWMAN = dict(cloth="ox", legs="linen", shoe="skin", lw=3.2, ll=5.8, lbare=.5, al=8.8, aw=3.0, bare=.35, wb=lambda t: 6.6 + 1.0 * math.sin(t * 3), wf=lambda t: 6.0 + 2.2 * math.sin(t * 2.7), neck=2.8, dx=7, heads={"ok": M_HEAD}, mid=cowman_mid, top=cowman_top, front=cowman_front, sh=(-2.8, 3.4, 4),
              keys=dict(hat="straw", hair="wood"), sleeve="hay", pose=dict(hip=(0, 12), chest=(.6, 26.4), head=(3.2, 26.4), staff=(14, 0, 14, 25), fhand=(13, 22, 90, "fist"), nhand=(2, 14, 270, "fist")))


def cowman(**kw):
    return puppet(COWMAN, kw)


def cowman_anims():
    An = {}
    An["idle"] = [dict(), dict(chest=(.6, 25.8), head=(3.2, 25.6), bell=.4), dict(look=-1, head=(0, 26.4)), dict(look=-1, head=(0, 25.6), chest=(.6, 25.8), bell=.4)], True, "拄着棍子，过一会儿回头看看牛", [0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 2, 2, 3, 3, 3, 2, 2, 0]
    N = lambda x, h, a, **k: dict(nhand=(x, h, a, "flat"), **k)
    W = dict(look=-1, head=(-2.6, 25), chest=(-1.4, 25.8))
    An["badmouth"] = [
        N(15, 25, 60, face="shut", head=(2.4, 26.4)), N(14, 27.4, 95, face="shut", head=(4, 26.4), bell=.8), N(16, 22, 15, face="shut", head=(3, 25.6), bell=-.6),
        dict(nhand=(-10, 21, 175, "fist"), nside=1, head=(4, 26.4)), dict(nhand=(-12, 23, 170, "fist"), nside=1, head=(4, 25.6), face="shut", bell=.6),
        dict(W, nhand=(-13, 24.6, 100, "flat"), nside=1), dict(W, nhand=(-13, 24.6, 100, "flat"), nside=1, head=(-3.4, 24.4), face="shut"),
    ], False, "招牌动作：有人问价，他直摆手，拿大拇指往后一指说牛的坏话；说完又回头小声跟牛赔不是", [0, 0, 1, 2, 1, 2, 1, 0, 3, 4, 3, 4, 4, 5, 5, 6, 5, 6, 5, 6, 5, 5]
    return An


# ===================================================================== 老瘪：头上扣一口瘪锅，大胡子，盘腿坐在地上，身上挂满零碎
J_FACE = [
    "..xwwccccccc....",
    "..xwdccyyOoc....",
    "..wwddcccOocc...",
    "..ycddeeccddd...",
    "..yycddecdddde..",
    "..zyyyzzyydddc..",
    "..zzyyyyyyxxc...",
    "...zzyyyyyxx....",
    "....zyyyyxx.....",
]
J_POT = [
    "....443332......",
    "..4443333222....",
    "..44331122220...",
    "..443110122200..",
    "..444331122201..",
    ".44443333322211.",
]


def gear(c, x, h, a=0):
    """一个旧零件：带齿的圈"""
    c.ell(x, h, 3.4, 3.4, "iron", .16, a, None, lambda u, v: np.hypot(u, v) > .42)
    for q in range(0, 360, 60):
        P = rot((x, h), q + a)
        c.ribbon([P(2.6, 0), P(4.3, 0)], .8, .8, "iron", .1)


def junk_mid(c, p):
    x, h = p["chest"]
    c.ribbon([(x + 3, h - 5), (x + 4.6, h - 8), (x + 4.4, h - 12)], .7, .7, "straw", 0)
    c.ell(x + 4.4, h - 13.4, 2.1, 2.3, "mustard", .1)                          # 挂着的铜铃
    c.ell(x - 5.6, h - 7.6, 3.0, 3.0, "iron", .1, 0, None, lambda u, v: np.hypot(u, v) > .45)      # 腰上一把大钥匙
    c.ribbon([(x - 5.6, h - 10), (x - 5.6, h - 17)], .85, .85, "iron", .05)
    c.ribbon([(x - 5.6, h - 16), (x - 2.6, h - 16)], 1.0, 1.0, "iron", 0)


def junk_top(c, p, after):
    if after:
        x, h = p["head"]
        px, ph = p.get("pot", (0, 0))
        if ph > 1:                                      # 锅一掀，底下是秃的
            c.ell(x + .6, h + 8.6, 5.0, 3.6, "skin", .1)
        if p.get("gear"):
            gear(c, *p["gear"])
        d = p["look"]
        c.ribbon([(x + px - 5 * d, h + ph + 11), (x + px - 10 * d, h + ph + 12.6), (x + px - 14 * d, h + ph + 12)], lambda t: 1.0 + .5 * t, lambda t: 1.0 + .5 * t, "wood", .05)      # 锅把
        c.rows(J_POT, near(x + px) - (7 if p["look"] > 0 else 8), near(h + ph) + 14, keys(hat="iron"), p["look"] < 0)


JUNK = dict(cloth="tan", legs="linen", shoe="wood", al=7.8, aw=3.0, bare=.62, wb=lambda t: 5.4 + 3.0 * math.sin(t * 2), wf=lambda t: 5.0 + 2.6 * math.sin(t * 2.2), dx=7, heads={"ok": J_FACE}, mid=junk_mid, top=junk_top, bow=1.4,
            keys=dict(hair="hair"), sh=(-2.4, 3, 4), pose=dict(pose="floor", hip=(-4, 5), chest=(-1.4, 21), head=(3, 19.6), nhand=(8, 9, 340, "fist"), fhand=(10, 10, 340, "fist")))


def junkman(**kw):
    return puppet(JUNK, kw)


def junkman_anims():
    An = {}
    An["idle"] = [dict(), dict(chest=(-1.4, 20.4), head=(3, 18.8)), dict(chest=(-1.4, 20.4), head=(3, 18.8), face="shut"), dict(head=(3.6, 20))], True, "盘腿坐着，眼皮耷拉着，谁来都不看", [0, 0, 0, 1, 1, 2, 2, 2, 2, 1, 1, 0, 0, 3, 3, 0]
    G = lambda x, h, a=0, **k: dict(gear=(x + 3.6, h + 1, a), fhand=(x, h, 20, "fist"), nhand=(6, 8, 330, "fist"), **k)
    U = dict(nhand=(-1, 34, 80, "fist"), nside=1)
    An["stash"] = [
        dict(chest=(2, 18.6), head=(8, 15.6), fhand=(17, 4, 320, "flat"), gear=(20, 3.6, 0)),
        G(14, 14, 20), G(13, 21, 50, head=(3.6, 20)), G(13, 22, 80, head=(4, 20.4), face="wide"),
        dict(look=-1, head=(1, 19.6), fhand=(10, 15, 30, "fist"), gear=(13, 17, 80)), dict(head=(3, 19.6), fhand=(10, 15, 30, "fist"), gear=(13, 17, 80)),
        dict(U, pot=(-1, 5), fhand=(13, 28, 90, "fist"), gear=(11, 31, 80)), dict(U, pot=(-1, 5.6), fhand=(12, 28, 120, "fist"), gear=(6, 30, 90)),
        dict(nhand=(2, 33, 60, "flat"), nside=1, head=(3, 18.6), chest=(-1.4, 20.4), face="shut"), dict(nhand=(2, 36, 60, "flat"), nside=1, face="shut"),
    ], False, "招牌动作：从地上捡起个旧零件，凑近看看，左右瞧瞧，掀开锅藏在头顶上，拍两下", [0, 0, 1, 2, 2, 3, 3, 3, 4, 4, 5, 5, 6, 7, 7, 8, 9, 8, 9, 8]
    return An


# ===================================================================== 快手：半大孩子，瘦，大帽檐压到眼睛，裤兜鼓鼓的
Q_HEAD = [
    "...34433........",
    ".3444433322.....",
    ".4444333322.....",
    ".44333332222....",
    ".333332222111100",
    "..xwwcccOOoc....",
    "..xxdeccOOoc....",
    "..wcdecccccdd...",
    "...ccdddcdddd...",
    "...bccdaaaac....",
    "....bccddcb.....",
]
Q_WHISTLE = Q_HEAD[:5] + ["..xwwccOOocc....", "..xxdecOOocc....", "..wcdecccccdd...", "...ccdddcdddd...", "...bccddccaad...", "....bccddcaa...."]


def loot(c, x, h):
    """偷来的：一颗糖球"""
    c.ell(x, h, 2.4, 2.3, "sugar", .12)


def quick_mid(c, p):
    x, h = p["hip"]
    if p["pose"] != "sit":
        c.ell(x + 2.6, h - 2.6, 3.8, 3.2, "tan", .02)     # 鼓鼓的裤兜


def quick_front(c, p):
    if p.get("loot"):
        loot(c, *p["loot"])
    for ln in p.get("tune", ()):                        # 一缕口哨
        c.ribbon(ln, .7, .7, "apron", .4)


def quick_lie(c, p):
    """躺着，帽子盖在脸上"""
    c.ell(-14.6, 5.6, 5.4, 4.8, "skin", -.05)
    c.ribbon([(-19.4, 7), (-20, 3.6), (-17, 1.6)], 1.5, 1.5, "dark", 0)
    c.poly([(-20.4, 6), (-19.6, 10), (-16, 12.4), (-12, 12), (-9, 9), (-8.6, 6.2)], "mustard", lambda X, Y: np.where(Y - X * .3 > 14.6, 4, np.where(Y - X * .2 > 11, 3, 2)))
    c.ribbon([(-10, 7.4), (-5, 9.4)], .9, .9, "mustard", -.3)


QUICK = dict(lie=quick_lie, cloth="linen", legs="tan", shoe="skin", lw=2.6, ll=6.0, lbare=.62, al=7.4, aw=2.0, k=.85, bare=.5, wb=lambda t: 3.6 + .8 * t, wf=lambda t: 3.6 + .9 * t, neck=1.7, sh=(-1.4, 2, 3), heads={"ok": Q_HEAD, "whistle": Q_WHISTLE}, mid=quick_mid, front=quick_front,
             keys=dict(hat="mustard", hair="dark"), mat=band(("rust", lambda s, t: (np.abs(t - .3) < .07) | (np.abs(t - .62) < .07))), pose=dict(hip=(0, 12.4), chest=(1, 23.6), head=(3, 23), nhand=(2.4, 12, 280, "fist"), fhand=(5, 12, 280, "fist")))


def pickpocket(**kw):
    if kw.get("pose") == "lie":
        return lying(QUICK, {**dict(cross=True, nhand=(1, 8.4, 200, "fist")), **kw})
    return puppet(QUICK, kw)


def pickpocket_anims():
    An = {}
    I = dict(chest=(1.4, 22.6), head=(4, 21.6), hip=(-.6, 12))
    An["idle"] = [dict(), dict(chest=(1, 23), head=(3, 22.2)), dict(I, look=-1, head=(0, 21.6)), dict(I)], True, "手插在兜里，两边溜一眼", [0, 0, 0, 1, 1, 0, 0, 1, 1, 2, 2, 2, 3, 3, 3, 0]
    T_ = dict(hip=(3, 12), chest=(8, 21), head=(12, 19.4), nfoot=(8, 0, -30), ffoot=(-5, 0, -40))
    N = lambda k: [((13 + k, 27), (15.4 + k, 30), (18 + k, 28.4), (21 + k, 31.6))]
    An["snatch"] = [
        dict(I, look=-1, head=(0, 21.6)), dict(I),
        dict(hip=(1, 11), chest=(4, 20), head=(7.4, 18.6), nfoot=(5, 0, -20), ffoot=(-5, 0, -30), nhand=(8, 8, 320, "flat"), fhand=(13, 16, 10, "flat")),
        dict(T_, nhand=(-6, 19, 185, "flat"), fhand=(24, 20, 0, "flat")),
        dict(T_, nhand=(-6, 19, 185, "flat"), fhand=(23, 20, 0, "fist"), loot=(25.6, 21)),
        dict(hip=(-1, 12), chest=(-1.4, 23), head=(0, 23), nhand=(-9, 14, 200, "fist"), fhand=None, loot=(-11.6, 14), ffoot=(-5, 0, 0)),
        dict(nhand=(-8, 13, 220, "fist"), fhand=None, loot=(-10.4, 12.4), head=(1.6, 24.4), chest=(0, 24), face="whistle", tune=N(0)),
        dict(nhand=(-8, 13, 220, "fist"), fhand=None, loot=(-10.4, 12.4), head=(1.6, 23.8), chest=(0, 23.6), face="whistle", tune=N(2)),
    ], False, "招牌动作：左看右看，踮着脚一探手，抓了就藏到背后，抬头吹口哨装没事", [0, 0, 0, 1, 1, 0, 2, 2, 3, 4, 5, 5, 6, 7, 6, 7, 6, 7, 6, 5, 1]
    L = dict(pose="lie")
    An["lie"] = [dict(L), dict(L, breath=.6), dict(L, breath=.6, toe=1.4), dict(L, toe=2.2)], True, "帽子盖着脸，跷着腿晒太阳", [0, 0, 0, 1, 1, 2, 3, 2, 3, 2, 1, 1, 0]
    return An


# ===================================================================== 卖罐子的：大草帽像倒扣的盆，坐着打盹
O_HEAD = [
    "........3443........",
    "......34444332......",
    "....344444433322....",
    "..3444444443333222..",
    "44444333333333322221",
    ".322222111111111110.",
    "......xwccccOoc.....",
    "......wcdcccOocc....",
    "......ccdeccdddd....",
    "......bcddcdddd.....",
    ".......bczyyxc......",
    "........bccc........",
]
O_DOZE = O_HEAD[:6] + ["......ccdeccdddd....", "......bcddcdddd.....", ".......bczaaxc......", "........bccc........"]

POTS = dict(cloth="tan", legs="slacks", al=7.4, aw=2.9, bare=.5, sleeve="linen", wb=lambda t: 5.2 + 2.6 * math.sin(t * 2.2), wf=lambda t: 5.0 + 2.6 * math.sin(t * 2.4), dx=9, bow=1.0, heads={"ok": O_HEAD, "doze": O_DOZE}, keys=dict(hat="hay", hair="hair"),
            mat=band(("linen", lambda s, t: t < .12)), pose=dict(pose="sit", chest=(-.4, 28), head=(3.4, 27), nhand=(8, 18, 340, "flat"), fhand=(9, 18, 340, "flat"), face="doze"))


def potseller(**kw):
    return puppet(POTS, kw)


def potseller_anims():
    An = {}
    An["idle"] = [dict(), dict(head=(4.4, 25.4), chest=(0, 27.4)), dict(head=(5.6, 23.4), chest=(.8, 26.6)), dict(head=(4, 26), chest=(-.2, 27.6))], True, "帽檐盖着脸打盹，头一点一点", [0, 0, 0, 0, 1, 1, 2, 2, 2, 2, 2, 3, 3, 0, 0]
    C = lambda x, **k: dict(face="ok", fhand=(x, 23, 350, "flat"), **k)
    An["startle"] = [
        dict(head=(5.6, 23.4), chest=(.8, 26.6)), dict(head=(6.6, 21.6), chest=(1.6, 26)),
        dict(face="wide", head=(1.4, 30.4), chest=(-2.4, 29.4), nhand=(9, 24, 60, "open"), fhand=(12, 25, 60, "open")),
        dict(face="ok", look=-1, head=(-1, 28), chest=(-1, 28.4)), dict(face="ok", head=(4, 28)),
        C(14, head=(4.4, 27.4)), C(16.4, head=(5, 27)), C(18.4, head=(5.4, 26.6)), dict(face="shut", head=(3.4, 27)),
    ], False, "招牌动作：头一沉把自己惊醒，左右看看，伸手指一个一个数罐子，数到第三个又睡着了", [0, 0, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8]
    return An


# ===================================================================== 卖布的：头巾一层一层往上叠，搭一块披到背后，手里永远在叠布
C_HEAD = [
    ".....FFEE.....",
    "...FFFEEEDD...",
    "..FFrrqEEDDC..",
    "..FErrrqqDDC..",
    ".FEEEDDrqqqC..",
    ".EEDxwccccccc.",
    ".EEDwdccccOoc.",
    ".EDDcdeeccOocc",
    ".EDD.cddeccddd",
    ".DDC.bcddcaac.",
    ".DDC..bcccbb..",
    ".DC...........",
]


def cloth_mid(c, p):
    x, h = p["head"]
    c.ribbon([(x - 5, h + 2), (x - 7, h - 6), (x - 6.4, h - 15)], lambda t: 1.6 + 1.6 * t, lambda t: 1.6 + 1.0 * t, "mustard", .02)
    if p.get("lap", True):                              # 膝上叠好的一摞
        for i, m in enumerate(("hay", "coral", "leaf")):
            c.ribbon([(1.6, 17 + i * 2), (12.6, 16.6 + i * 2)], 1.15, 1.15, m, .12)


def cloth_front(c, p):
    if p.get("bolt"):                                   # 手里那一匹：pts 是上沿，drop 是垂多长
        pts, w = p["bolt"]
        c.ribbon(pts, w, .6, "pale", .06, lambda s, t: np.where(np.abs(s + .55) < .13, .3, 0) + .22 * np.sin(t * 13))


CLOTH = dict(cloth="moss", legs="linen", al=8.4, aw=2.5, bare=.5, wb=lambda t: 4.2 + 1.8 * math.sin(t * 2.2), wf=lambda t: 4.0 + 1.2 * math.sin(t * 2.4), neck=1.9, heads={"ok": C_HEAD}, chin=1, mid=cloth_mid, front=cloth_front, dx=6,
             keys=dict(hair="dark", cloth="mustard", q=("rust", 3), r=("rust", 4)), mat=band(("mustard", lambda s, t: t > .86)), pose=dict(pose="sit", chest=(-1, 31.4), head=(2, 32), nhand=(9, 25, 0, "fist"), fhand=(15, 26, 0, "fist")))


def clothseller(**kw):
    return puppet(CLOTH, kw)


def clothseller_anims():
    An = {}
    f = lambda nx, nh, fx, fh, w=7, **k: dict(nhand=(nx, nh, 0, "fist"), fhand=(fx, fh, 0, "fist"), bolt=([(nx + 1, nh + 1), ((nx + fx) / 2 + 1, (nh + fh) / 2), (fx + 2, fh + 1)], w), **k)
    An["idle"] = [f(8, 26, 17, 27), f(9, 28, 15, 28.4, 7, head=(2, 31.2), chest=(-1, 30.8)), f(11, 27, 13, 27.4, 6.4, face="shut"), f(8, 25, 14, 25.4, 4, look=-1, head=(-1, 32))], True, "叠着布，嘴里跟旁边的人说话", [0, 0, 0, 1, 1, 2, 2, 2, 3, 3, 3, 3, 1, 0]
    An["shake"] = [
        f(4, 34, 10, 37, 9, chest=(-2, 32), head=(.4, 33.4)),
        dict(nhand=(10, 33, 20, "fist"), fhand=(16, 34, 20, "fist"), chest=(1, 31), head=(4.4, 31), bolt=([(11, 33), (20, 38), (29, 34), (37, 37)], 7)),
        dict(nhand=(11, 31, 10, "fist"), fhand=(17, 32, 10, "fist"), chest=(1, 31), head=(4.4, 31), bolt=([(12, 31), (21, 28), (30, 32), (39, 29)], 7)),
        dict(nhand=(11, 30, 0, "fist"), fhand=(17, 31, 0, "fist"), chest=(.6, 31), head=(4, 31), face="shut", bolt=([(12, 30), (21, 27), (28, 23), (31, 17)], 6)),
        f(9, 28, 17, 29, 8), f(10, 28, 14, 28.6, 7, face="shut"), f(9, 24.6, 13, 25, 3.4),
    ], False, "招牌动作：把布往外一抖，抖成一道波，收回来三下叠好", [0, 0, 0, 1, 2, 1, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6]
    return An


# ===================================================================== 卖菜的：小小一个老人，头上顶一片大菜叶子
G_HEAD = [
    "...zyyyxx.....",
    "..zyyyxxxwcc..",
    ".zyyxxwccccc..",
    ".yyxwdccccOoc.",
    ".xxwdeeccc Ooc".replace(" ", ""),
    ".xwcddeeccdddd",
    "..bcdbddcddddd",
    "..bccdbbcaacc.",
    "...bccddddcc..",
    "....bbcccb....",
]
G_PUFF = shut(G_HEAD)[:5] + [".xwcddeedddddd", "..bcddeeeddddd", "..bccdeeeedab.", "...bccdeedcc..", "....bbcccb...."]


def greens_top(c, p, after):
    if after:                                           # 菜叶子：中间一道筋，边上起伏
        x, h = p["head"]
        d, a = p["look"], p.get("flap", 0)
        c.ribbon([(x - 11 * d, h + 5 - a), (x - 5 * d, h + 10), (x + 2 * d, h + 11), (x + 9.6 * d, h + 7.6 + a)][::d], lambda t: 1.0 + 1.9 * math.sin(t * 3.1) + 1.1 * math.sin(t * 19), lambda t: 1.6 + 2.0 * math.sin(t * 3.1) + 1.2 * math.sin(t * 16), "leaf", .04)
        c.ribbon([(x - 15 * d, h + 3 - a), (x - 11 * d, h + 5.6 - a), (x - 5 * d, h + 10.4), (x + 2 * d, h + 11.2), (x + 8 * d, h + 8.4 + a)], lambda t: .9 - .35 * t, lambda t: .9 - .35 * t, "leaf", .42)


def greens_front(c, p):
    if p.get("gourd"):
        x, h, a = p["gourd"]
        q = rot((x, h), a)
        c.ell(*q(3, 0), 3.8, 3.3, "straw", .14, a, None, lambda u, v: v < .35)
    if p.get("bite"):
        x, h = p["bite"]
        c.ribbon([(x, h), (x + 3, h + 1.4), (x + 7, h + .6)], lambda t: .6 + 1.6 * t, lambda t: .6 + 1.8 * t, "leaf", .1)
    for x, h in p.get("mist", ()):
        c.ell(x, h, 1.0 + (x * 7 + h) % 3 * .35, 1.0 + (x + h * 5) % 3 * .3, "water", .2)
    if p.get("jet"):
        x, h, n = p["jet"]
        for a in (24, 4, -18):
            q = rot((x, h), a)
            c.ribbon([q(0, 0), q(n * .6, .4), q(n, -.6)], lambda t: .6 + .8 * t, lambda t: .6 + .7 * t, "water", .2)


GREENS = dict(cloth="hay", legs="slacks", al=6.8, aw=2.6, bare=.5, lw=2.8, wb=lambda t: 5.0 + 2.2 * math.sin(t * 2.3), wf=lambda t: 4.4 + 1.6 * math.sin(t * 2.4), bow=1.6, heads={"ok": G_HEAD, "puff": G_PUFF}, top=greens_top, front=greens_front, dx=6,
              keys=dict(hair="hair"), mat=band(("linen", lambda s, t: (s > .2) & (t > .25))), pose=dict(pose="sit", chest=(1.4, 24), head=(5.4, 22.4), nhand=(10, 18, 340, "fist"), fhand=(11, 17, 340, "flat")))


def greens(**kw):
    return puppet(GREENS, kw)


def greens_anims():
    An = {}
    b = lambda x, h, **k: dict(nhand=(x, h, 60, "fist"), bite=(x + 1, h + 1.6), **k)
    An["idle"] = [b(11, 20), b(13, 23.4, face="shut"), b(11, 20, face="shut", head=(5.4, 21.6), flap=.6), b(11, 20, face="shut")], True, "自己啃着菜叶子，头上的叶子一颤一颤", [0, 0, 0, 1, 1, 2, 3, 2, 3, 2, 3, 0]
    g = lambda x, h, a, **k: dict(nhand=(x, h, 20, "fist"), gourd=(x + 1, h, a), **k)
    m2 = [(31, 31), (33, 25), (30, 19)]
    m3 = [(28, 27), (33, 30), (32, 23), (37, 26), (36, 21), (28, 22)]
    An["spray"] = [
        g(10, 18, 0), g(12, 24, 30, head=(4, 23.6), face="shut"), g(12, 25, 48, head=(3, 24.6), chest=(.6, 24.6), face="shut", flap=-1),
        g(10, 17, 0, face="puff", head=(3.6, 24.4), chest=(.4, 24.6)),
        g(9, 16, 0, face="puff", head=(8, 22), chest=(3, 23.6), jet=(16.6, 24.6, 7), flap=1.4), g(9, 16, 0, face="puff", head=(8.4, 21.6), chest=(3, 23.4), jet=(17, 24.2, 12), mist=m2, flap=-.8),
        g(9, 16, 0, face="shut", head=(7, 22), chest=(2.4, 23.6), mist=m3, flap=.8), dict(nhand=(13, 23, 150, "flat"), face="shut"),
    ], False, "招牌动作：含一大口水，鼓着腮帮子，噗地喷在菜上，抹抹嘴", [0, 0, 1, 2, 2, 2, 3, 3, 3, 4, 5, 6, 6, 7, 7, 7, 0]
    return An


# ===================================================================== 没人要的鹅
GOO = dict(body=(0, 12), tip=0.0, sx=1.0, neck=((8, 16), (10, 23), (8, 30)), head=(9, 32), beak=0, wing=0.0, eye=True, legs=((2.4, 0, 0), (-2.4, 0, 0)), tail=0.0, flipneck=False)


class Small:
    """把鹅整个缩一圈：坐标和粗细一起乘"""
    def __init__(self, c, k):
        self.c, self.k = c, k

    def w(self, f):
        return (lambda t: max(.6, f(t) * self.k)) if callable(f) else max(.6, f * self.k)

    def ribbon(self, pts, a, b, *r):
        self.c.ribbon([(x * self.k, h * self.k) for x, h in pts], self.w(a), self.w(b), *r)

    def poly(self, pts, *r):
        self.c.poly([(x * self.k, h * self.k) for x, h in pts], *r)

    def ell(self, x, h, a, b, *r):
        self.c.ell(x * self.k, h * self.k, a * self.k, b * self.k, *r)

    def eye(self, x, h):
        self.c.cell(A.FX + near(x * self.k), A.FY - near(h * self.k), "eye", 0)


def goose(**kw):
    p = {**GOO, **kw}
    c = Small(Cel(), .80)
    x, h = p["body"]
    k = p["sx"]
    for near_, (fx, fh, fa) in ((False, p["legs"][1]), (True, p["legs"][0])):
        d = 0 if near_ else 1
        c.ribbon([(x + fx * .6 + (0 if near_ else 1), h - 4), (fx, fh + 1.6)], 1.0, 1.0, "beak", 0 if near_ else -.3)
        P = rot((fx, fh), fa)
        c.poly([P(-1.4, 1.6), P(1, 1.8), P(4.8, 0), P(-1.8, 0)], "beak", 3 - d)
    hx, hh = p["head"]
    s = -1 if p["flipneck"] else 1
    P = rot((x, h), p["tip"])
    w = p["wing"]
    if w > 0:                                            # 里侧的翅膀张着
        c.poly([P(5, 3), P(3, 9 + w * 6), P(-3, 11 + w * 13), P(-9, 9 + w * 12), P(-6, 4)], "hair", 3)
    c.ell(x, h, 11.5 * k, 7.2, "apron", .08, p["tip"])
    c.poly([P(-8 * k, 4.4), P(-14.6 * k, 6.6 + p["tail"]), P(-13 * k, 1.6 + p["tail"] * .4), P(-8 * k, -2.6)], "apron", 3)
    c.ribbon(list(p["neck"]) + [(hx - s, hh)], lambda t: 3.8 - 1.9 * min(1, t * 1.5), lambda t: 3.8 - 1.9 * min(1, t * 1.5), "apron", .1)
    c.ell(hx, hh, 3.6, 3.0, "apron", .14)
    b = p["beak"]
    c.poly([(hx + 2.4 * s, hh + 1.6), (hx + 2.4 * s, hh - .4), (hx + 8 * s, hh - .4 + b), (hx + 7.6 * s, hh + .9 + b)], "beak", 3)
    c.poly([(hx + 2.4 * s, hh + .2), (hx + 2.0 * s, hh - 1.8), (hx + 6.8 * s, hh - 1.4 - b)], "beak", 1)
    if p["eye"]:
        c.eye(hx + s, hh + 1)
    if w > 0:                                            # 外侧的翅膀：前缘厚，后面三片长羽
        c.poly([P(6, 0), P(3, 7 + w * 5), P(-5, 9 + w * 12), P(-12, 9 + w * 12), P(-10, 7 + w * 8), P(-14, 6 + w * 7), P(-11, 4 + w * 4), P(-13, 2 + w * 3), P(-7, -2)], "apron", 3)
        c.ribbon([P(5, 1), P(1, 6 + w * 5), P(-7, 9 + w * 11.4)], 1.7, 1.3, "apron", .3)
        for a, b in (((-3, 5 + w * 5), (-11, 6 + w * 7)), ((-2, 2 + w * 2), (-11, 3 + w * 3.4))):
            c.ribbon([P(*a), P(*b)], .6, .6, "pale", -.2)
    else:
        c.ell(*P(-1.6 * k, 1.4), 8.0 * k, 4.4, "pale", .02, p["tip"] - 6, lambda u, v: np.where(v < -.45, -.3, 0))
    return c.c.down(), None


def goose_anims():
    An = {}
    up = dict(neck=((8, 16), (10, 24), (9, 32)), head=(10, 34.6))
    An["idle"] = [dict(), dict(up), dict(up, flipneck=True, head=(7, 34.6)), dict(neck=((8, 16), (11, 21), (4, 24)), head=(-1, 20.4), flipneck=True, eye=False), dict(neck=((8, 16), (11, 21), (4, 23.4)), head=(-2.4, 19), flipneck=True, eye=False, tail=1.2)], True, \
        "伸着脖子两头看看，低头理理毛", [0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 0, 0, 3, 4, 3, 4, 3, 4, 0, 0]
    F = dict(neck=((8, 15), (15, 18), (20, 19)), head=(24, 19.6), tip=-6, legs=((4, 0, 0), (-4, 0, 0)))
    An["honk"] = [dict(up, wing=.2, tail=1), dict(F, wing=.8, beak=1.8, tail=1.6), dict(F, wing=1.2, beak=0, head=(25, 19), tail=1), dict(F, wing=.5, beak=1.8, head=(26, 19.6))], False, "招牌动作：伸长脖子、张开翅膀，冲着人嘎嘎叫", [0, 0, 1, 2, 3, 2, 1, 2, 3, 2, 1, 1, 0, 0]
    fr = []
    for i in range(8):
        q = i / 8
        w, w2 = math.sin(2 * math.pi * q), math.sin(4 * math.pi * q)
        g = lambda ph: (lambda z: (z[0], z[1], z[2] * .7))(step(q + ph, 2.5, 8, .62, 2.6, .6))
        fr.append(dict(body=(0, 12 + .5 * w2), tip=3 * w, neck=((8, 16 + .5 * w2), (10 + .8 * w2, 23), (9 + 1.4 * w2, 30)), head=(10.4 + 1.8 * w2, 32), tail=1.2 * w, legs=(g(0), g(.5))))
    An["walk"] = fr, True, "一摇一摆地跟着走，每帧往前 2 像素（20 像素 / 秒）"
    An["turn"] = [dict(up, flipneck=True, head=(7, 34.6)), dict(up, sx=.72, neck=((4, 16), (3, 24), (0, 32)), head=(-1, 34.6), flipneck=True), dict(up, sx=.72, neck=((4, 16), (3, 24), (2, 32)), head=(2, 34.6), mirror=True), dict(mirror=True)], False, \
        "转身。最后两格已经朝左：放完再翻面", [0, 0, 1, 2, 3]
    return An


WHO = {n: globals()[n] for n in ("healer", "scribe", "candy", "teller", "drummer", "cowman", "junkman", "pickpocket", "potseller", "clothseller", "greens", "goose")}
INFO = {
    "healer": dict(note="郎中：给人看病，自己老不舒服，不抓人", works="lie 的脚底线就是床面，人从往后 26 格到往前 27 格"),
    "scribe": dict(note="写信的，不抓人", seat=SEAT, works="膝上的板子和纸画在图里，纸拖到往前 38 格"),
    "candy": dict(note="糖嫂：卖糖，嗓门最大，不抓人", works="糖把子画在图里"),
    "teller": dict(note="说书的：讲到要紧处就喝茶，不抓人", works="小几和茶碗画在图里，在脚底往前 14 到 30 格"),
    "drummer": dict(note="敲鼓的：守鼓楼，耳朵不好，不抓人", works="鼓面在脚底往前 34 格、离地 33 格左右；lie 的脚底线就是床面"),
    "cowman": dict(note="哞叔：卖牛，舍不得卖，不抓人", works="牛在他身后"),
    "junkman": dict(note="老瘪：收旧货，从来不问，不抓人", works="坐在地上。旧货布铺在脚底往前 14 格以外"),
    "pickpocket": dict(note="快手：小孩，偷东西，不抓人", works="snatch 够到往前 28 格；lie 的脚底线就是屋顶"),
    "potseller": dict(note="卖罐子的：打盹，不抓人", seat=SEAT),
    "clothseller": dict(note="卖布的：一边叠布一边说话，不抓人", seat=SEAT, works="shake 的布甩到往前 42 格"),
    "greens": dict(note="卖菜的，不抓人", seat=SEAT, works="spray 的水落在往前 20 到 40 格、离地 20 格，菜摊放那儿"),
    "goose": dict(note="没人要的鹅，谁走跟谁，不抓人", walk=20),
}
ANIMS = {n: globals()[n + "_anims"] for n in WHO}


def render(job):
    T.WHO.update(WHO)
    return T.render(job)


if __name__ == "__main__":
    K.main(WHO, ANIMS, INFO, render, "tools/sand_market_folk_art.py")
    out = A.OUT / "sand_healer" / "_preview"
    s_ = lambda n, x, an="idle", i=0, f_=False: (f"sand_{n}", x, an, i, f_)
    K.group(out / "集市_合影一.png", [s_("healer", 24), s_("scribe", 72), s_("candy", 134), s_("teller", 182), s_("drummer", 238), s_("cowman", 284), ("empire_xun_nan", 322, "idle", 0, False), ("sand_kid", 350, "idle", 0, False)], 5, 374)
    K.group(out / "集市_合影二.png", [s_("junkman", 24), s_("pickpocket", 62), s_("potseller", 104), s_("clothseller", 154), s_("greens", 208), s_("goose", 254), s_("drummer", 300, "drum", 3), s_("pickpocket", 366, "lie")], 5, 404)
