"""第二段 CG「有人越狱」的图（2026-12-30）。镜头和时间在 cg2.py。
屋子、长官、趴着的狗是新画的：用大秤 / 飞碟那套笔（tools/sand_town/大秤，先堆高低再打光），所以和现成的警察、猎犬、飞碟是同一种黑漆旧铁、同一种厚玻璃黄灯。
走路的警察、飞碟直接用现成的图。屋子的混凝土是冷的（和第一段的城墙一个颜色），暖色只有灯和眼睛。
世界坐标：屋子宽 520，左墙里沿 LW，右墙里沿 RW，顶 CEIL，地 FLOOR。
"""
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/sand_town/大秤"), str(ROOT / "planets/tools")]
import numpy as np
from PIL import Image

import 底
from 底 import F, MATS, R, ramp9, 照, 亮边, 漆, 黄铜, 锈铁, 白铁, 黑洞, 绳, noise
from 画 import 壳, 缝, 铆, 掉漆, 锈水, 眼座

W, H = 480, 270
RW_ = 520                                   # 屋子这张图多宽（镜头在里头挪 0..40）
LW, RW, CEIL, FLOOR = 46, 474, 62, 218
DOOR = (362, 446, 90)                       # 门洞：左、右、顶
KNOB = (106, 176)                           # 台子上那颗红蘑菇钮的顶


def _mat(stops):
    q = np.zeros((7, 3)) + len(MATS)
    MATS.append(q)
    R[id(q)] = ramp9(stops)
    return q


砼 = _mat([(.170, .012, 215), (.215, .014, 212), (.262, .016, 208), (.312, .018, 204), (.372, .020, 200), (.450, .022, 196)])
冷铁 = _mat([(.165, .014, 225), (.215, .017, 220), (.275, .020, 214), (.345, .022, 208), (.430, .024, 200), (.560, .024, 192)])
毯 = _mat([(.190, .026, 330), (.232, .034, 335), (.280, .042, 340), (.335, .046, 345), (.400, .046, 352), (.480, .042, 5)])
屏 = _mat([(.120, .014, 210), (.150, .018, 205), (.185, .020, 200), (.230, .022, 196)])
红 = _mat([(.210, .060, 22), (.280, .100, 24), (.350, .130, 26), (.430, .150, 28), (.560, .150, 34)])
WARM_EDGE = [c.copy() for c in 亮边]
COLD_EDGE = [np.array(c, np.uint8) for c in ((138, 158, 156), (98, 118, 118), (68, 86, 88))]


def shade(s, light=(.5, -.8, .2), cold=False, **k):
    亮边[:] = COLD_EDGE if cold else WARM_EDGE
    if cold:
        k.setdefault("边", 0)
    try:
        o = 照(s, light, **k)
    finally:
        亮边[:] = WARM_EDGE
    # 贴着画布边的那一圈不是真的边，拿里头一格补上，不留断断续续的亮线
    for a, b in (((0, slice(None)), (1, slice(None))), ((-1, slice(None)), (-2, slice(None))), ((slice(None), 0), (slice(None), 1)), ((slice(None), -1), (slice(None), -2))):
        m = (o[a][:, 3] > 0) & (o[b][:, 3] > 0)
        o[a][m] = o[b][m]
    return o


def rect(s, x0, y0, x1, y1):
    return (s.X > x0) & (s.X < x1) & (s.Y > y0) & (s.Y < y1)


# ---------------------------------------------------------------- 屋子
def room():
    """后墙、顶、地、门框、管子。门洞是空的（透明），后头另外画。"""
    s = F(RW_, H, 7)
    wob = 1.4 * s.nz(26, 26, 3)
    wall = rect(s, LW - 4, CEIL - 4, RW + 4, FLOOR + 4)
    s.put(wall, 2 + 1.2 * s.nz(60, 40, 1), 砼, .02 + .13 * s.nz(70, 46, 2) + .07 * s.nz(13, 9, 5))
    # 浇墙时留下的模板：三排，错开，只在缝上暗一点
    for y in (112, 163):
        d = s.Y - y - wob * .5
        缝(s, wall, d, 1.0)
    for x, y0, y1 in ((152, CEIL, 112), (258, CEIL, 112), (206, 112, 163), (318, 112, 163), (170, 163, FLOOR), (284, 163, FLOOR)):
        m = wall & (s.Y > y0) & (s.Y < y1)
        缝(s, m, s.X - x - wob * .5, 1.0)
    # 墙皮掉了一块，露出里头粗的
    for cx, cy, rx, ry, k in ((272, 137, 20, 13, 11), (178, 90, 13, 8, 12), (338, 188, 12, 15, 13)):
        q = np.hypot((s.X - cx) / rx, (s.Y - cy) / ry) + .9 * s.nz(9, 8, k)
        s.dig(wall & (q < .8), 1.8, -.06)
        s.tint(wall & (q < .8), .16 * s.nz(3, 3, k + 40))
    # 顶上漏下来的水，一条条淌
    for x, y, n in ((98, CEIL, 34), (142, CEIL, 58), (149, CEIL, 30), (243, CEIL, 72), (249, CEIL, 40), (331, CEIL, 66), (337, CEIL, 28), (296, 112, 40)):
        q = np.abs(s.X - x - 1.4 * np.sin(s.Y * .13 + x)) < 1.6 - .9 * np.clip((s.Y - y) / n, 0, 1)
        s.tint(wall & q & (s.Y > y) & (s.Y < y + n), -.09)
    # 踢脚一带潮的，越往下越暗
    s.tint(wall, -.16 * np.clip((s.Y - 188 + 9 * s.nz(20, 8, 21)) / 30, 0, 1))
    s.tint(wall, -.14 * np.clip((84 - s.Y) / 24, 0, 1))
    # 门框：一圈厚铁，铆钉，上头一盏警报灯
    x0, x1, y0 = DOOR
    fr = rect(s, x0 - 9, y0 - 9, x1 + 9, FLOOR + 2)
    s.put(fr, 9 - .35 * np.abs(np.minimum(np.minimum(s.X - x0 + 4.5, x1 + 4.5 - s.X), s.Y - y0 + 4.5)), 冷铁, .04 + .08 * s.nz(8, 14, 8))
    掉漆(s, fr, .30, 4)
    for y in range(y0 + 8, FLOOR - 4, 21):
        for x in (x0 - 5, x1 + 5):
            铆(s, x, y, t=.16)
    for x in range(x0 + 6, x1, 18):
        铆(s, x, y0 - 5, t=.16)
    s.cut(rect(s, x0, y0, x1, FLOOR + 1))
    # 警报灯：扁的铁座，玻璃罩（亮的时候 cg2 另加光）
    cx = (x0 + x1) / 2
    s.stone(cx, y0 - 11, 9, 3, 4, 冷铁, 12, .02, 3, 0)
    s.stone(cx, y0 - 16, 6, 5, 5, 红, 13, -.06, 2.2, 0)
    # 顶上的管子：一粗一细，带箍，弯下来钻进墙
    s.tube([(LW - 10, 71), (200, 72), (352, 71), (RW + 10, 72)], 9, None, 冷铁, 14, .02, rough=.05)
    s.tube([(LW - 10, 81), (230, 81.5), (300, 81), (308, 84), (310, 92), (310, 150), (313, 157), (322, 158)], 4.6, None, 锈铁, 12, -.06)
    s.stone(322, 158, 4.4, 5.4, 3, 冷铁, 13, 0, 2.4, 0)
    for x in (84, 162, 226, 294, 352, 416, 462):
        s.put(rect(s, x - 2.6, 65, x + 2.6, 77.5), 20, 冷铁, .06)
        s.put(rect(s, x - 1.1, CEIL - 2, x + 1.1, 67), 12, 冷铁, -.08)
        铆(s, x, 71, t=.12)
    # 管箍漏水，锈淌下来
    for x, n in ((163, 15), (227, 24), (295, 12)):
        锈水(s, wall & (s.Z < 6), x, 78, n, x)
    # 通风口：铁框，四片斜的叶子
    vx, vy = 200, 100
    m = rect(s, vx - 17, vy - 8, vx + 17, vy + 9)
    s.put(m, 6, 冷铁, .0)
    s.dig(rect(s, vx - 14.5, vy - 5.5, vx + 14.5, vy + 6.5), 6, -.22)
    for j in range(4):
        s.tube([(vx - 14, vy - 4 + j * 3.2), (vx + 14, vy - 3.6 + j * 3.2)], 1.7, None, 冷铁, 5, .04)
    for x in (-15.5, 15.5):
        for y in (-6.5, 7.5):
            铆(s, vx + x, vy + y, r=.8)
    # 挂警棍的一排钩，一块铁皮钉在墙上
    m = rect(s, 324, 120, 352, 125) & (np.abs(s.Y - 122.5 - .6 * np.sin(s.X * .3)) < 2.4)
    s.put(m, 6, 锈铁, .02)
    for i, x in enumerate((328, 337, 346)):
        s.tube([(x, 123), (x + .5, 127), (x + 2, 127.5)], 1.6, None, 白铁, 9)
        s.tube([(x + 1, 127), (x + 1.4 - i, 152 - 3 * (i == 1))], 3.4, 2.8, 漆, 10, .05)
        s.tube([(x + .4, 132), (x + 2.2, 132)], 1.6, None, 黄铜, 13, -.06)
    return s


def shell():
    """墙外头的实心：屋子像从混凝土里掏出来的一格。盖在最前面。"""
    s = F(RW_, H, 19)
    e = 2.2 * s.nz(17, 13, 2)
    inn = rect(s, LW, CEIL, RW, FLOOR + 0) & (s.X > LW + e * .6) & (s.X < RW + e * .6) & (s.Y > CEIL + e * .5)
    s.put(~inn & ~((s.Y > FLOOR) & (s.X > LW) & (s.X < RW)), 30 + 1.0 * s.nz(50, 30, 1), 砼, -.12 + .10 * s.nz(60, 30, 5))
    fl = (s.Y > FLOOR) & (s.X > LW - 1) & (s.X < RW + 1)
    s.put(fl, 30 - 2.6 * np.clip((s.Y - FLOOR - 5) / 3, 0, 1), 砼, .02 + .08 * s.nz(40, 5, 6))
    s.tint(fl & (s.Y > FLOOR + 6), -.14)
    s.tint(fl & (s.Y < FLOOR + 1.2), .12)
    # 离屋子越远越黑
    far = np.maximum(np.maximum(LW - s.X, s.X - RW), np.maximum((CEIL - s.Y), (s.Y - FLOOR - 7))) / 26
    s.tint(s.M >= 0, -.20 * np.clip(far, 0, 1))
    # 里头埋着的钢筋头和裂缝
    for x, y in ((LW - 12, 120), (LW - 16, 176), (RW + 14, 104), (RW + 11, 158)):
        s.stone(x, y, 3, 3, 1.5, 锈铁, 30, -.12, 2, 0)
    for P in ([(118, 60), (114, 50), (121, 41), (117, 30)], [(300, 61), (306, 52), (301, 44)], [(210, 227), (216, 236), (211, 246), (219, 256)]):
        s.tube(P, 1.3, .8, 黑洞, 31, 0, e=0)
    return s


def door():
    """往上卷的铁门，一片一片的。画成单独一张，cg2 把它往上抽。"""
    x0, x1, y0 = DOOR
    w, h = x1 - x0, FLOOR - y0
    s = F(w, h, 23)
    s.put(s.X > -1, 3 + 2.2 * np.sin(np.pi * np.clip(np.mod(s.Y, 13) / 13, 0, 1)) ** .6, 冷铁, -.02 + .10 * s.nz(20, 6, 3))
    s.tint(np.mod(s.Y, 13) < 1.2, -.18)
    s.tint(np.abs(np.mod(s.Y, 13) - 2.2) < .7, .08)
    掉漆(s, s.M >= 0, .34, 2)
    for y in range(6, h, 26):
        for x in (4, w - 4):
            铆(s, x, y, t=.14)
    # 里头砸过来的一个鼓包，拉手，底下一条胶边
    q = np.hypot((s.X - 47) / 15, (s.Y - 52) / 12)
    s.Z += 3.4 * np.clip(1 - q, 0, 1) ** .7
    s.tint(q < .5, .06)
    s.tube([(w / 2 - 9, h - 15), (w / 2 - 8, h - 11), (w / 2 + 8, h - 11), (w / 2 + 9, h - 15)], 2.4, None, 白铁, 9, .02)
    s.put(s.Y > h - 4, 7, 黑洞, 0, 0)
    return s


# ---------------------------------------------------------------- 台子和旧屏幕
DESK_SCREENS = [(56, 94, 32, 25), (92, 94, 16, 12), (112, 94, 17, 12), (92, 110, 37, 27), (56, 123, 15, 13), (75, 123, 13, 13), (56, 140, 32, 16), (92, 141, 16, 15), (112, 141, 17, 15)]       # 有大有小。 左上角、宽、高（世界坐标）


def console():
    s = F(170, H, 31)
    # 屏幕架：大大小小九台塞在一起，前后也差一点
    s.poly([(53, 91), (131, 90), (133, 160), (52, 160)], 6, 冷铁, -.10)
    for i, (x, y, w, h) in enumerate(DESK_SCREENS):
        z = 10 + (i * 5 % 3)
        d = np.maximum(np.abs(s.X - x - w / 2) - w / 2, np.abs(s.Y - y - h / 2) - h / 2)
        c = np.hypot(np.clip(np.abs(s.X - x - w / 2) - w / 2 + 2, 0, 9), np.clip(np.abs(s.Y - y - h / 2) - h / 2 + 2, 0, 9)) < 3.6
        s.put(c & (d < 1.8), z + 2.4 - .6 * np.abs(d), 冷铁 if i % 4 else 漆, .02 + .03 * (i % 3))
        g = c & (d < -.6)
        s.put(g, z + 3.1 + .5 * np.sqrt(np.clip(1 - ((s.X - x - w / 2) / w * 1.8) ** 2, 0, 1)), 屏, .02, 0)
        s.tint(g & ((s.X - x) + (s.Y - y) * .7 < 8) & ((s.X - x) + (s.Y - y) * .7 > 5), .13)            # 玻璃上斜着一道反光
        s.stone(x + w + .4, y + h - 1, 1, 1, 1, 黄铜, z + 4, .1, 2, 0)
    # 屏幕背后垂下来的线，钻进台面
    for P in ([(55, 158), (50, 166), (54, 172)], [(128, 158), (134, 165), (131, 178)], [(84, 160), (82, 166), (86, 172)]):
        s.tube(P, 2, None, 漆, 5, .02)
    # 台面：斜着的操作板，底下两条腿和一个铁柜
    s.poly([(50, 171), (137, 171), (142, 181), (46, 181)], 22, 冷铁, .05)
    s.put(rect(s, 46, 179.5, 142, 184), 26, 冷铁, .02 + .06 * s.nz(18, 4, 2))
    m, _ = 壳(s, [(184, 50), (218, 50)], [(184, 88), (218, 88)], 184, 218, 4, 12, 冷铁, -.06)
    缝(s, m, s.Y - 200)
    s.tube([(64, 193), (74, 193)], 1.8, None, 白铁, 19, .02)
    s.tube([(64, 208), (74, 208)], 1.8, None, 白铁, 19, .02)
    掉漆(s, m, .32, 3)
    s.tube([(133, 184), (134, 218)], 4.6, 5.2, 冷铁, 12, -.03)
    s.tube([(92, 206), (132, 205)], 2.4, None, 锈铁, 8, -.08)
    # 钮、拨杆、两只表
    for x, y in ((56, 175), (61, 175.5), (66, 175), (58, 178.5), (63, 178.5)):
        s.stone(x, y, 1.5, 1.2, 1, 黄铜, 27, .06, 2, 0)
    for x, a in ((75, -2), (81, 1.5), (87, -1)):
        s.tube([(x, 177), (x + a, 171)], 1.6, 2.2, 白铁, 30, .02)
    for x in (99, 109):
        s.stone(x, 175.5, 4, 3.2, 2, 白铁, 26, -.03, 2, 0)
        s.stone(x, 175.5, 2.8, 2.1, 1, 黑洞, 28, 0, 2, 0)
    # 红蘑菇钮：座子在这，帽子另画（会按下去）
    s.stone(KNOB[0], KNOB[1] + 4, 9, 3, 3, 黄铜, 28, -.03, 2.6, 0)
    s.put(rect(s, KNOB[0] - 3, KNOB[1] - 1, KNOB[0] + 3, KNOB[1] + 4), 27, 白铁, -.05)
    # 台上的剩饭：一只歪着的铁杯、一摞罐头
    s.stone(118, 169, 3.6, 2.6, 2, 白铁, 24, .0, 3, 0)
    s.put(rect(s, 114.6, 163, 121, 170), 25 - .3 * np.abs(s.X - 117.8), 白铁, .02)
    s.tube([(121, 164.5), (124, 166), (121, 168.5)], 1.2, None, 白铁, 24)
    return s


def knob():
    s = F(24, 12, 3)
    s.stone(12, 6.5, 8.6, 5, 5, 红, 4, .06, 2.3, 0)
    s.cut(s.Y > 9.5)
    return s


# ---------------------------------------------------------------- 坐的、盖的、碎东西
def crate(w, h, seed):
    s = F(w + 6, h + 4, seed)
    m = rect(s, 3 + .6 * np.sin(s.Y), 3, w + 3, h + 4)
    s.put(m, 6 - .4 * np.abs(s.X - w / 2 - 3) / w, 冷铁, -.02 + .10 * s.nz(9, 7, 2))
    s.put(m & (s.Y < 6.4), 9, 冷铁, .05)
    for x in (6, w):
        s.put(m & (np.abs(s.X - x) < 2), 8, 锈铁, -.05)
    缝(s, m, s.Y - 4 - h * .55)
    掉漆(s, m, .36, 5)
    return s


def blanket():
    """盖在狗背上的一条旧毯子，两头垂下来。"""
    s = F(76, 40, 12)
    top = lambda x: 9 + 5 * np.cos((x - 36) / 36 * 1.35) * -1 + .06 * (x - 36)
    t = top(s.X)
    hem = np.where(s.X < 40, 27 + 3 * np.sin(s.X * .55), 33 + 2.4 * np.sin(s.X * .48 + 1))
    m = (s.X > 5 + 2 * np.sin(s.Y * .3)) & (s.X < 70 - 1.6 * np.sin(s.Y * .4)) & (s.Y > t) & (s.Y < hem)
    f = np.sin(s.X * .47 + .05 * s.Y + 1.3 * s.nz(20, 30, 3))
    s.put(m, 8 + 2.2 * f - .10 * (s.Y - t), 毯, .04 + .10 * f + .08 * s.nz(12, 9, 4))
    for y in (6, 8.5):
        s.tint(m & (np.abs(hem - s.Y - y) < .9), .15)                     # 毯边上织进去的两道
    q = np.hypot((s.X - 47) / 5, (s.Y - 21) / 4.4)
    s.put(m & (np.maximum(np.abs(s.X - 47) / 5.4, np.abs(s.Y - 20) / 4.6) + .3 * s.nz(4, 4, 6) < .92), s.Z + 1.2, 绳, -.06)      # 补丁
    return s


def blanket_down():
    """掀到地上的一堆。"""
    s = F(76, 18, 13)
    for x, y, rx, ry, z in ((20, 13, 15, 5, 3), (38, 11, 17, 7, 5), (56, 13.5, 14, 4.6, 4), (30, 14.5, 20, 3.6, 7), (47, 15, 12, 3, 8)):
        s.stone(x, y, rx, ry, 4, 毯, z, .02 + .02 * (x % 5), 2.1, .10)
    s.cut(s.Y > 17)
    return s


# ---------------------------------------------------------------- 猎犬：趴着睡（件的画法照 planets/tools/west_patrol_art.dog）
def dog_lie(breath=0, wake=0.0, twitch=0):
    """头朝左，下巴搁在前爪上。breath 0/1/2：肚子鼓几格。wake 0..1：头抬起来，耳朵支起来。"""
    s = F(112, 66, 64)
    y = 50 - breath * .5
    def pipe(P, w, z, mat=漆, end=None, t=.035):
        s.tube(P, w, end, mat, z, t)
    def cap(x, y, w, h, z, mat=漆, t=0.):
        s.stone(x, y, w, h, min(h, w) * .67, mat, z, t, 2.45, .035)
    # 远侧的腿：只露一截
    pipe([(44, 54), (33, 58), (24, 61)], 6, 2, 漆, 4, -.05)
    # 尾巴绕到身子前头
    pipe([(84, 53), (97, 54), (104, 59), (96, 62.5), (84 - twitch, 62.5)], 5, 38, 漆, 1.6)
    cap(99, 58, 3.4, 4, 42, 锈铁)
    # 身子：趴下来以后更扁更长
    cap(60, y, 27, 9.4 + breath * .5, 16)
    cap(76, y + 1, 15, 11, 18, 锈铁)
    cap(46, y + .5, 13.5, 11.5, 21)
    for i in range(3):
        x = 55 + i * 4.4
        pipe([(x, y - 8 - breath * .4), (x + 2, y + 5)], 2.5, 32)
    pipe([(39, y - 9), (50, y - 11.5 - breath * .4), (63, y - 9), (74, y - 9.5)], 3, 32, 锈铁)
    # 近侧后腿：大腿一大团，小腿折回来贴着地
    cap(78, 54, 10, 8.4, 40)
    cap(78, 54, 4.6, 4.4, 47, 锈铁)
    铆(s, 78, 54, t=.16)
    pipe([(84, 58), (74, 61), (62, 61.5)], 5, 44, 锈铁, 4)
    cap(60, 62, 6, 2.7, 47)
    # 近侧前腿：往前伸平
    cap(45, 53, 7.4, 7.4, 44)
    cap(45, 53, 3.6, 3.6, 50, 锈铁)
    pipe([(44, 56), (36, 60), (22, 61.5)], 5, 45, 锈铁, 4)
    cap(18 - (twitch > 1), 62 - (twitch > 0) * .8, 6.4, 2.7, 48)
    # 头
    h = 52 - 17 * wake
    x = 24 + 1 * wake
    pipe([(43, y - 1), (34, (y + h) / 2 - 1), (x, h)], 12, 52, 漆)
    for i in (0, 1):
        b = x - 3 + 10 * i
        droop = 1 - wake
        u = b + 6 + 9 * droop
        v = h - 20 + i * 3 + 12 * droop
        pipe([(b, h - 5), (u, v)], 7, 57, 锈铁, 3)
        pipe([(u - 2 * wake - .5, v - 2), (u + 3, v + 2 * droop + 1.4)], 3, 61, 黄铜)
    cap(x, h, 14, 11.4, 62)
    cap(x + 7, h, 6, 6, 70, 锈铁)
    铆(s, x + 7, h)
    n = h + 5
    pipe([(x, h + 1), (14, h + 4), (8, n)], 12, 68, 锈铁, 8)
    pipe([(12, n - 5), (14, n + 4)], 3, 76, 白铁)
    pipe([(6.6, n - 5), (8.4, n + 5)], 4, 78, 黄铜)
    if wake > .5:
        pipe([(9, n + 6), (17, n + 7), (25, h + 9)], 3, 66)
    for j in range(3):
        pipe([(17 + j * 3, h - 6), (18 + j * 3, h - 2)], 1.7, 75)
    s.cut(s.Y > 64.4)
    return s


# ---------------------------------------------------------------- 灯眼（照 画.眼 的画法，按半径整个放大）
GLASS = np.array([(70, 36, 26), (122, 62, 30), (178, 98, 34), (222, 144, 48), (246, 186, 78), (255, 222, 132), (255, 242, 196)])


def glass(w, h, cx, cy, r, look=(0, 0), shrink=1.0, power=1.0):
    """一盏厚玻璃的灯。look 往哪看（-1..1），shrink 瞳孔开多大，power 灯多亮（暗的时候只剩底下两三档）。"""
    k = r / 15.4
    o = np.zeros((h, w, 4), np.uint8)
    Y, X = np.mgrid[0:h, 0:w] + .5
    dx, dy = X - cx, Y - cy
    d = np.hypot(dx, dy)
    m = d < r
    px, py = cx + look[0] * 5.6 * k, cy + look[1] * 5.6 * k
    q = np.hypot(X - px, Y - py) / k
    n = noise(w, h, max(2, int(6 * k)), max(2, int(6 * k)), 5) - .5
    v = 5.3 - 4.4 * np.clip(d / r, 0, 1) ** 3 + .9 * np.clip(dy / r, 0, 1) - 1.7 * np.clip(-dy / r, 0, 1) ** 1.4 + .6 * n
    v -= .9 * (np.abs(d - r * .74) < .7 * max(1, k * .5))
    if k > 2:                                                        # 大特写：一圈圈磨出来的细纹、玻璃里的气泡
        v -= .55 * (np.abs(d - r * .60) < .9) + .45 * (np.abs(d - r * .88) < 1.1)
        fibre = np.sin(np.arctan2(Y - py, X - px) * 46 + 3 * n)
        v += .42 * np.where((q > 7.4) & (q < 11), fibre, 0)
    v -= 1.6 * np.clip(1 - (q - 7) / 3, 0, 1)
    v = v * power - (1 - power) * .4
    i = np.clip(np.round(v), 0, 6).astype(int)
    o[m, :3] = GLASS[i[m]]
    o[m, 3] = 255
    a = np.arctan2(Y - py, X - px)
    R0 = 6.8
    blade = np.mod(a + q * .16, math.pi / 3)
    o[m & (q < R0), :3] = (52, 30, 26)
    o[m & (q < R0) & (blade < .20 / max(1, k * .55)) & (q > 2.4 * shrink), :3] = (104, 60, 38)
    if k > 2:
        o[m & (q < R0) & (blade > .55) & (q > 2.4 * shrink), :3] = (66, 38, 30)
        o[m & (q < R0) & (q > R0 - .5), :3] = (30, 17, 17)
    o[m & (q < R0) & (q > R0 - 1.1) & (a < -.2) & (a > -1.9), :3] = (150, 86, 44)
    o[m & (q < 2.9 * shrink), :3] = (22, 13, 15)
    if power > .5:
        ang = np.arctan2(dy, dx)
        o[m & (d > r - 4.6 * k) & (d < r - 2.2 * k) & (np.abs(ang + .62) < .34), :3] = (255, 250, 226)
        o[m & (d > r - 4.2 * k) & (d < r - 2.8 * k) & (np.abs(ang - 2.4) < .24), :3] = (255, 236, 176)
    return o


# ---------------------------------------------------------------- 长官：正面。站直了比屋子还高，只能低着头
BW, BH, BX, BY = 300, 250, 150, 236          # 画布、身子正中、脚底


def _fist(s, x, y, z, k=1.0, grab=0):
    """铁拳。grab：扒着门框，四根指头横过来。"""
    s.stone(x, y, 11 * k, 10 * k, 8, 漆, z, .06, 2.6, .03)
    for j in range(4):
        if grab:
            s.tube([(x + grab * 4 * k, y - 8 * k + j * 5.2 * k), (x - grab * 6 * k, y - 8 * k + j * 5.4 * k), (x - grab * 11 * k, y - 7 * k + j * 5.2 * k)], 5.4 * k, 4.4 * k, 漆, z + 8 - j * .3, .07)
            铆(s, x - grab * 1 * k, y - 8 * k + j * 5.3 * k, r=.9, t=.16)
        else:
            s.tube([(x - 8 * k + j * 5.2 * k, y + 2 * k), (x - 8 * k + j * 5.0 * k, y + 9 * k)], 5.2 * k, 4.4 * k, 漆, z + 7, .05)


def boss(lid=1.0, bow=0.0, look=(0, .3), shrink=1.0, power=1.0, grab=False, light="door", arms=True, tilt=0.0):
    """lid 眼皮开多大 0..1；bow 头往下低几格；look 看哪；grab 左手扒住门框。返回 (图, 眼睛中心)。"""
    s = F(BW, BH, 41)
    cx, fy = BX, BY
    # 腿：两根柱子，靴子像铁砧
    for sd in (-1, 1):
        s.tube([(cx + sd * 20, fy - 52), (cx + sd * 23, fy - 26), (cx + sd * 22, fy - 6)], 26, 22, 漆, 4, -.04)
        s.stone(cx + sd * 23, fy - 28, 12, 9, 6, 漆, 12, .04, 3, 0)
        s.stone(cx + sd * 25, fy - 6, 17, 8, 7, 漆, 14, .02, 3, 0)
        s.poly([(cx + sd * 25 - 18, fy - 3), (cx + sd * 25 + 18, fy - 3), (cx + sd * 25 + 19, fy), (cx + sd * 25 - 19, fy)], 22, 黑洞)
    # 裙甲：四层压着，越往下越宽
    top = fy - 104 + bow * .35
    for j in (3, 2, 1, 0):
        b = top + 42 + j * 13
        w = 40 + j * 4
        m, u = 壳(s, [(b, cx - w + 5), (b + 10, cx - w), (b + 23, cx - w - 1)], [(b, cx + w - 5), (b + 10, cx + w), (b + 23, cx + w + 1)], b, b + 23 - 2.2 * (j == 3), 14, 22 - j * 3, 漆, -.02)
        s.tint(m & (s.Y > b + 19), -.10)
        s.tint(m & (s.Y > b + 17.4) & (s.Y < b + 19) & (u > -.4), .13)
        缝(s, m, (u - .02 * j) * 46)
        掉漆(s, m & (s.Y > b + 14), .30, j)
        for k in (-.78, -.5, .5, .78):
            铆(s, cx + k * w, b + 14, t=.15)
    # 胸甲
    m, u = 壳(s, [(top - 14, cx - 30), (top + 4, cx - 48), (top + 26, cx - 45), (top + 50, cx - 34)], [(top - 14, cx + 30), (top + 4, cx + 48), (top + 26, cx + 45), (top + 50, cx + 34)], top - 14, top + 50, 22, 34, 漆, .0)
    缝(s, m, u * 47)
    缝(s, m, s.Y - top - 34 + 7 * u * u)
    掉漆(s, m, .28, 9)
    for j in range(5):
        s.dig(m & (np.abs(np.abs(s.X - cx) - 25) < 8) & (np.abs(s.Y - top - 38 - j * 2.6) < .7), 2, -.16)
    # 监狱长的一大串钥匙，挂在脖子上，沉甸甸地坠着
    s.tube([(cx - 32, top + 2), (cx - 20, top + 19), (cx, top + 27), (cx + 20, top + 19), (cx + 32, top + 2)], 2.6, None, 黄铜, 58, .02, twist=4)
    ky = top + 30
    ring = np.abs(np.hypot(s.X - cx, s.Y - ky) - 6.4) < 1.3
    s.put(ring, 62, 黄铜, .06)
    for a, n in ((-34, 17), (-13, 21), (6, 19), (28, 16)):
        r = math.radians(a)
        x0, y0 = cx + 6.4 * math.sin(r), ky + 6.4 * math.cos(r)
        x1, y1 = x0 + n * math.sin(r), y0 + n * math.cos(r)
        s.tube([(x0, y0), (x1, y1)], 2.0, None, 黄铜, 64, .04)
        for t in (.74, .93):
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            s.tube([(px, py), (px + 4 * math.cos(r), py - 4 * math.sin(r))], 1.7, None, 黄铜, 65, .02)
    # 胳膊
    hands = []
    if arms:
        for sd in (-1, 1):
            sx, sy = cx + sd * 60, top + 8
            if grab and sd < 0:
                ex, ey, hx, hy = sx - 12, sy + 36, cx - 54, sy + 6
            else:
                ex, ey, hx, hy = sx + sd * 10, sy + 36, sx + sd * 2, sy + 72
            z = 40 if not (grab and sd < 0) else 74
            s.tube([(sx, sy), ((sx + ex) / 2 + sd * 2, (sy + ey) / 2), (ex, ey)], 21, 18, 漆, z - 6, -.01)
            s.tube([(ex, ey), (hx, hy)], 20, 16, 漆, z, .03)
            壳(s, [(ey - 12, ex - 8), (ey - 3, ex - 13 - (sd < 0) * 2), (ey + 11, ex - 9)], [(ey - 12, ex + 8), (ey - 3, ex + 13 + (sd > 0) * 2), (ey + 11, ex + 9)], ey - 12, ey + 11, 9, z + 5, 漆, .03)
            s.tint((np.abs(s.X - ex - sd * 2) < .8) & (np.abs(s.Y - ey) < 9) & (s.Z > z + 6), .12)
            s.tint((np.abs(s.X - ex) < 11) & (np.abs(s.Y - ey - 9.6) < .9) & (s.Z > z + 4), -.12)
            ux, uy = hx - ex, hy - ey
            q = math.hypot(ux, uy)
            ux, uy = ux / q, uy / q
            for t in (.45, .72):
                px, py = ex + (hx - ex) * t, ey + (hy - ey) * t
                s.tube([(px - uy * 8, py + ux * 8), (px + uy * 8, py - ux * 8)], 3, None, 锈铁, z + 9, .0)
            _fist(s, hx, hy + (4 if not (grab and sd < 0) else 0), z + 8, 1.0, -1 if grab and sd < 0 else 0)
    # 肩：三片叠着的铁，边上一排钉
    for sd in (-1, 1):
        for j in (2, 1, 0):
            x = cx + sd * (47 + j * 8)
            y = top - 5 + j * 9
            m = s.stone(x, y, 31 - j * 3, 17 - j, 13, 漆, 50 - j * 4, .02, 2.5, .03)
            s.tint(m & (s.Y > y + 7 - j), -.08)
        for a in (-.9, -.4, .1, .6):
            铆(s, cx + sd * (47 + 25 * math.sin(a)), top + 7 * math.cos(a), r=1.3, t=.2)
        s.tube([(cx + sd * 66, top - 15), (cx + sd * 74, top - 24), (cx + sd * 76, top - 35)], 8, 2, 白铁, 58, .0)
        s.tube([(cx + sd * 50, top - 19), (cx + sd * 54, top - 26), (cx + sd * 55, top - 32)], 6, 2, 白铁, 58, -.03)
    # 头
    hx, hy = cx + tilt, top - 26 + bow
    # 后脑一排排气管，像一把扇子
    for j, (a, n) in enumerate(((-32, 27), (-19, 34), (-6, 37), (6, 37), (19, 34), (32, 27))):
        r = math.radians(a)
        p0 = (hx + 22 * math.sin(r), hy - 20)
        p1 = (hx + (24 + n) * math.sin(r) * 1.1, hy - 20 - n * math.cos(r))
        s.tube([p0, p1], 6.4, 5.4, 锈铁, 48, -.02)
        s.tube([(p1[0] - 3.4 * math.cos(r), p1[1] - 3.4 * math.sin(r) + 1), (p1[0] + 3.4 * math.cos(r), p1[1] + 3.4 * math.sin(r) + 1)], 3, None, 黄铜, 54, .0)
    m, u = 壳(s, [(hy - 38, hx - 20), (hy - 30, hx - 33), (hy - 8, hx - 42), (hy + 14, hx - 45), (hy + 30, hx - 42), (hy + 40, hx - 34)],
              [(hy - 38, hx + 20), (hy - 30, hx + 33), (hy - 8, hx + 42), (hy + 14, hx + 45), (hy + 30, hx + 42), (hy + 40, hx + 34)], hy - 39, hy + 40, 30, 66, 漆, .02)
    缝(s, m & (s.Y < hy - 20), u * 41)
    缝(s, m, s.Y - hy - 26 + 5 * u * u)
    掉漆(s, m, .26, 3)
    # 下巴上一排出气的缝
    for j in range(-4, 5):
        s.dig(m & (np.abs(s.X - hx - j * 4.6) < 1.1) & (s.Y > hy + 28) & (s.Y < hy + 34 - abs(j) * .5), 3, -.2)
    for a in (-.86, .86):
        for y in (-12, 2, 16):
            铆(s, hx + a * 40, hy + y, r=1.3, t=.18)
    er = 23.0
    ex, ey = hx, hy + 2
    眼座(s, ex, ey, er + 7, 96)
    # 眉骨：压在灯上头的一根粗铁
    bz = 114
    s.tube([(ex - 39, ey - 20), (ex - 26, ey - 25), (ex - 12, ey - 21), (ex, ey - 16), (ex + 12, ey - 21), (ex + 26, ey - 25), (ex + 39, ey - 20)], 10, None, 漆, bz, .06)
    for a, v in ((-31, -24), (-17, -23.4), (17, -23.4), (31, -24)):
        铆(s, ex + a, ey + v, r=1.3, t=.2)
    d = np.hypot(s.X - ex, s.Y - ey)
    hole = d < er + .8
    lidy = ey - er + 2 * er * (1 - lid) * .94 - 1 + .08 * (s.X - ex) * 0
    q = (d < er + 2) & (s.Y < lidy - 2.4 * (1 - ((s.X - ex) / er) ** 2) * (lid - .4))
    if lid < .985:
        s.put(q, 104 + 7 * np.sqrt(np.clip(1 - (d / (er + 2)) ** 2, 0, 1)), 漆, .02)
        s.tint(q & (s.Y > lidy - 4 - 2.4 * (1 - ((s.X - ex) / er) ** 2) * (lid - .4)), .11)
        s.tint(q & (np.abs(s.Y - lidy + 11) < .8), -.10)
    kw = dict(door=dict(light=(.05, -.95, -.12), 底=.0, 亮=.60, 天=.22, 面=.05, 反=.10, 边=1.35),
              room=dict(light=(-.62, -.62, .42), 底=.05, 亮=.62, 天=.20, 面=.12, 反=.24, 边=1.1))[light]
    o = shade(s, **kw)
    g = glass(BW, BH, ex, ey, er, look, shrink, power)
    see = (g[..., 3] > 0) & hole & (s.Z < 100)
    o[see] = g[see]
    return o, (ex, ey, er)


# ---------------------------------------------------------------- 越过所有人头顶的那条胳膊
# ---- 手（12-30 作者：「大机器人的手有问题」，重画）。一只手 = 一块手背、四根三节的指头、一根两节的拇指；
#      指头和指头之间一定留一道黑缝，每个关节一颗轴，指尖是磨亮的铁。角度：180 朝左，90 朝下。
_REACH = dict(pa=182, f=[(23, 9.5, 158, 146, 132), (27, 3.2, 176, 164, 148), (26, -3.6, 194, 182, 166), (21, -10, 215, 202, 186)], th=(8, 13, 122, 146))
_PRESS = dict(pa=166, f=[(24, 4, 132, 94, 90), (20, 7, 118, 48, -30), (12, 8, 112, 44, -30), (4.5, 8.5, 106, 40, -30)], th=(6, 1, 168, 128))
_LEN = [(13, 11, 10.5), (13, 10, 8), (12.5, 9.5, 7.5), (11, 8, 6.5)]


def _pose(k):
    m = lambda a, b: a + (b - a) * k
    return dict(pa=m(_REACH["pa"], _PRESS["pa"]), f=[tuple(m(a, b) for a, b in zip(p, q)) for p, q in zip(_REACH["f"], _PRESS["f"])],
                th=tuple(m(a, b) for a, b in zip(_REACH["th"], _PRESS["th"])))


def _chain(b, angs, lens):
    P = [b]
    for a, n in zip(angs, lens):
        P.append((P[-1][0] + n * math.cos(math.radians(a)), P[-1][1] + n * math.sin(math.radians(a))))
    return P


def _base(w, pa, u, v):
    c, n = math.cos(math.radians(pa)), math.sin(math.radians(pa))
    return w[0] + u * c + v * n, w[1] + u * n - v * c


def _plate(s, a, b, w0, w1, z, h=4.0, ch=1.8, tone=.05, mat=None, gap=True):
    """一块方铁壳：从 a 到 b，两头宽 w0、w1，四边磨出斜口。gap：压在别的东西上的时候，周围留一道黑缝（悬空的边不留）。"""
    a, b = np.array(a, float), np.array(b, float)
    n = max(1e-6, float(np.hypot(*(b - a))))
    c, d = (b - a) / n
    u = (s.X - a[0]) * c + (s.Y - a[1]) * d
    v = np.abs(-(s.X - a[0]) * d + (s.Y - a[1]) * c)
    hw = (w0 + (w1 - w0) * np.clip(u / n, 0, 1)) / 2
    e = np.minimum(np.minimum(u, n - u), hw - v)
    e = np.minimum(e, (np.minimum(u, n - u) + hw - v - ch) * .75)            # 切掉四个角
    if gap:
        s.put((e > -1.3) & (s.Z > -50), z - .5, 黑洞, 0, 0)
    m = e > 0
    s.put(m, z + h * np.clip(e / 2.2, 0, 1) + .8 * np.clip(1 - v / np.maximum(hw, 1), 0, 1), 漆 if mat is None else mat, tone)
    return m


def _finger(s, P, w, z, tone=.05):
    """一根指头：一节节方铁壳，节和节之间露一截细轴，指尖包一块白铁。"""
    n = len(P) - 1
    s.tube(P, w * .62, w * .5, 漆, z - 1, -.12, e=0)
    for j in range(n - 1, -1, -1):
        a, b = np.array(P[j]), np.array(P[j + 1])
        u = (b - a) / max(1e-6, np.hypot(*(b - a)))
        w0, w1 = w * (1 - .10 * j), w * (1 - .10 * j - .06)
        if j == n - 1:
            _plate(s, a + u * .9, b, w0, w1 * .84, z, 3.4, 1.2, tone)
            _plate(s, b - u * 3.4, b + u * .6, w1 * .92, w1 * .66, z + 2.4, 2.4, 1.2, .0, 白铁, False)
        else:
            _plate(s, a + u * (.9 if j else -1), b - u * .7, w0, w1, z + (n - j) * .6, 3.6, .9, tone + .02 * (j == 0))


def draw_hand(s, wr, k, z=26):
    """wr 手腕，k 0 张开够过去 → 1 食指戳下去、其余三根蜷起来。"""
    q = _pose(k)
    B = lambda u, v: _base(wr, q["pa"], u, v)
    for j in (3, 2, 1):                                                  # 小指在最里头，食指最靠外
        u, v, *a = q["f"][j]
        _finger(s, _chain(B(u, v), a, _LEN[j]), 9.0 - .4 * j, z + (3 - j) * 2 * k, .02 - .10 * k)
    wd = 1 - .20 * k
    _plate(s, B(-5, 0), B(6, 0), 17, 19 * wd, z + 11, 5, 2, .0)                    # 腕口
    _plate(s, B(4, 0), B(27 - 3 * k, 0), 21 * wd, 27 * wd, z + 14, 5, 5, .04)      # 手背
    _plate(s, B(7, -1.5), B(20, -1.5), 11 * wd, 15 * wd, z + 19, 3, 3, .10)       # 手背上再压一块甲
    for u, v in ((9.5, -1.5), (18, -5.5 * wd), (18, 2.5 * wd)):
        铆(s, *B(u, v), r=1.0, t=.2)
    _plate(s, B(-7.5, 0), B(-4, 0), 20, 20, z + 18, 2.5, 1, .0, 锈铁)
    u, v, *a = q["f"][0]
    _finger(s, _chain(B(u, v), a, _LEN[0]), 9.8, z + 15 + 6 * k, .07)
    u, v, a, b = q["th"]
    _finger(s, _chain(B(u, v), (a, b), (12, 10)), 10, z + 24, .06)


def grip(t):
    """扒住门框的四根指头：从门洞里绕出来，一根一根搭上去。t 秒；画布 48×56，门边在 x=32。"""
    s = F(48, 56, 5)
    _plate(s, (39, 3), (40, 53), 15, 15, 2, 4, 4, -.05)                        # 门边后头露出来的手背
    for j, (n, dy) in enumerate(((19, -2.0), (22.5, -.8), (21.5, .6), (16.5, 2.2))):
        g = min(1.0, max(0.0, (t - .05 * (3 - j)) / .09))
        y = 8 + j * 12.6
        up = (1 - g) * 6
        x1 = 34 - n * .42
        P = [(40, y), (x1 + 3 * (1 - g), y + dy * .4 - up), (34 - n - 3 + 11 * (1 - g), y + dy + 1.0 - up * 2.2)]
        _finger(s, P, 11.2 - (j == 3) * 1.4, 14, .07)
        _plate(s, (33, y - .3 - up * .3), (43, y), 10.8, 11.6, 22, 4, 2.4, .10)     # 指根的方节，正卡在门边上
        铆(s, 38, y, r=1.1, t=.22)
    return s


SHOULDER, ELBOW = (383, 196), (355, 131)


def long_arm(t, press=0.0):
    """t 0..1：上臂从他肩膀抬起来，肘架在门口，前臂从肘里一节一节抽出去，越过所有人头顶。返回图和指尖。"""
    s = F(RW_, H, 47)
    k = t * t * (3 - 2 * t)
    hk = min(1.0, max(0.0, (t - .62) / .38))                             # 快到了才收成戳的手势
    hk = hk * hk * (3 - 2 * hk)
    end = np.array((KNOB[0] + 1., KNOB[1] - 4.5 + press * 4))
    q = _pose(1.0)
    u, v, *a = q["f"][0]
    off = np.array(_chain(_base((0, 0), q["pa"], u, v), a, _LEN[0])[-1])
    w1 = end - off
    w0 = np.array((336., 124.))
    wr = w0 + (w1 - w0) * k - np.array((0, 13 * math.sin(math.pi * k)))
    ex, ey = ELBOW
    # 上臂
    _plate(s, (388, 212), (380, 184), 32, 27, 24, 6, 7, .0)
    for x_, y_ in ((373, 198), (383, 189), (376, 207)):
        铆(s, x_, y_, r=1.2, t=.2)
    _plate(s, (379, 190), (ex + 9, ey + 24), 21, 19, 18, 5, 2, .0)
    _plate(s, (ex + 10, ey + 28), (ex + 2, ey + 5), 19, 18, 21, 5, 2, .03)
    # 前臂：一节套一节，套筒口有一圈亮边；伸得越长抽出来的节越多
    P = np.array(底.spline([(ex, ey), ((ex + wr[0]) / 2 + 4, min(ey, wr[1]) - 5 * math.sin(math.pi * min(1, k + .1)) + 2), tuple(wr)], 1.0))
    n = 1 + int(round(4 * k))
    for j in range(n - 1, -1, -1):
        A0, A1 = int((len(P) - 1) * j / n), int((len(P) - 1) * (j + 1) / n)
        w = 18.5 - 1.4 * j
        seg = [tuple(p) for p in P[A0:A1 + 1:max(1, (A1 - A0) // 4)]] + [tuple(P[A1])]
        s.tube(seg, w, w - .6, 漆, 20 + (n - j) * 1.5, .03 - .012 * j)
        d = P[A1] - P[max(0, A1 - 3)]
        d = d / max(1e-6, np.hypot(*d))
        c = P[A1]
        for o, th, mt, tn in ((-1.6, 4.2, 锈铁, .0), (.6, 1.6, 白铁, .02)):
            h_ = w / 2 + 1.4
            s.tube([(c[0] + d[0] * o - d[1] * h_, c[1] + d[1] * o + d[0] * h_), (c[0] + d[0] * o + d[1] * h_, c[1] + d[1] * o - d[0] * h_)], th, None, mt, 34 + (o > 0), tn)
    # 肘：一块切了角的方甲，和胳膊一个颜色
    _plate(s, (ex + 9, ey + 11), (ex - 8, ey - 9), 23, 23, 36, 6, 7, .05)
    _plate(s, (ex + 4, ey + 5), (ex - 3, ey - 3), 9, 9, 44, 2, 2.6, -.04)
    铆(s, ex + .5, ey + 1, r=1.5, t=.2)
    draw_hand(s, wr, hk)
    return s, end


# ---------------------------------------------------------------- 大特写：整屏一张脸
FX, FY, FR = 240, 128, 84


def face(lid, frown=0.0):
    """frown 眉骨往中间压几成。只画铁的部分；玻璃和眼珠 cg2 每帧另画。返回 (图, 露出玻璃的那块)。"""
    s = F(W, H, 53)
    # 头盔：正中一条脊，两边往后收
    u = (s.X - 240) / 300
    s.put(s.X > -1, 10 + 60 * np.sqrt(np.clip(1 - u * u, 0, 1)) - .03 * np.abs(s.Y - 120), 漆, .00 + .07 * s.nz(60, 40, 1) + .05 * s.nz(14, 10, 2))
    a = s.M >= 0
    for x, k in ((46, 34), (434, -34)):                                  # 两边的侧甲板
        d = s.X - x - k * ((s.Y - 128) / 150) ** 2
        缝(s, a, d, 3)
        缝(s, a, d - 2, 2)
        side = (d < 0) if k > 0 else (d > 0)
        s.dig(a & side, 5, -.03)
        for y in range(14, 270, 28):
            铆(s, x + k * ((y - 128) / 150) ** 2 + (10 if k > 0 else -10), y, r=2.6, t=.14)
    # 出气的格栅
    for j in range(-7, 8):
        x = 240 + j * 15
        y0 = 238 + .05 * j * j
        m = (np.abs(s.X - x) < 4.2) & (s.Y > y0)
        s.dig(m, 9, -.24)
        s.tint((np.abs(s.X - x - 5) < 1) & (s.Y > y0), .10)
    掉漆(s, a & ((np.abs(s.X - 240) > 196) | (s.Y > 224) | (s.Y < 14)), .42, 7)
    掉漆(s, a & (np.abs(np.hypot(s.X - FX, s.Y - FY) - FR - 30) < 9), .30, 8)
    for sd in (-1, 1):                                                   # 两边从后脑绕过来的软管
        s.tube([(240 + sd * 226, -10), (240 + sd * 214, 70), (240 + sd * 219, 150), (240 + sd * 236, 280)], 17, None, 漆, 52, .02, twist=0)
        for y in range(-4, 280, 9):
            x = 240 + sd * np.interp(y, [-10, 70, 150, 280], [226, 214, 219, 236])
            s.tint((np.abs(s.Y - y - .25 * sd * (s.X - x)) < 1.1) & (np.abs(s.X - x) < 9), -.12)
        for y in (40, 206):
            x = 240 + sd * np.interp(y, [-10, 70, 150, 280], [226, 214, 219, 236])
            s.tube([(x - 11, y - 2), (x + 11, y + 2)], 9, None, 黄铜, 58, -.04)
    # 三道旧爪痕，斜着穿过左脸
    for j in range(3):
        L = [(66 + j * 15, 26 + j * 5), (84 + j * 14, 78), (92 + j * 14, 128 + j * 9)]
        s.tube(L, 2.6, .8, 锈铁, s.Z.max() - 6, .10, e=0)
    # 灯座
    d = np.hypot(s.X - FX, s.Y - FY)
    s.put(d < FR + 26, 88 - .10 * np.abs(d - FR - 16), 漆, .03 + .05 * s.nz(20, 16, 5))
    缝(s, d < FR + 26, d - FR - 15, 2.4)
    s.put(d < FR + 9, 92 - .5 * np.abs(d - FR - 5), 黄铜, -.02 + .10 * s.nz(16, 10, 6))
    s.tint((d < FR + 9) & (d > FR + 7.4), -.12)
    for q in np.linspace(0, 2 * math.pi, 17)[:-1] + .2:
        铆(s, FX + (FR + 20.5) * math.cos(q), FY + (FR + 20.5) * math.sin(q), r=3.0, t=.13)
    for q in np.linspace(0, 2 * math.pi, 33)[:-1]:
        s.tint(np.hypot(s.X - FX - (FR + 5) * math.cos(q), s.Y - FY - (FR + 5) * math.sin(q)) < 1.1, -.18)
    s.dig(d < FR, 60, -.3)
    # 眼皮：上头两片，压着往下关；下头一片窄的
    for z, y_, k in ((100, FY - FR - 6 + 2 * FR * (1 - lid) * .5, 1), (108, FY - FR - 6 + 2 * FR * (1 - lid) * .96, 0)):
        edge = y_ + 10 * (1 - ((s.X - FX) / FR) ** 2) * (1 - 1.4 * lid) + .05 * (s.X - FX)
        q = (d < FR + 1) & (s.Y < edge)
        s.put(q, z + 22 * np.sqrt(np.clip(1 - (d / (FR + 12)) ** 2, 0, 1)), 漆, .02 + .05 * s.nz(24, 12, 9 + k))
        s.tint(q & (s.Y > edge - 5), .08)
        s.tint(q & (s.Y > edge - 1.4), -.12)
        s.tint(q & (np.abs(s.Y - edge + 6.4) < .9), -.10)
        for x in (-48, -16, 16, 48):
            铆(s, FX + x, y_ + 10 * (1 - (x / FR) ** 2) * (1 - 1.4 * lid) + .05 * x - 13, r=2.2, t=.14)
    low = FY + FR - 8 - 16 * (1 - lid)
    e2 = low - 9 * ((s.X - FX) / FR) ** 2 * -1 * -1
    q = (d < FR + 1) & (s.Y > low + 8 * ((s.X - FX) / FR) ** 2 * -1 + 4)
    s.put(q, 98 + 18 * np.sqrt(np.clip(1 - (d / (FR + 12)) ** 2, 0, 1)), 漆, .0)
    # 眉骨
    B = np.array([(92, 92), (136, 44), (194, 22), (240, 20), (286, 22), (344, 44), (388, 92)], float)
    A = np.array([(80, 62), (134, 38), (192, 44), (240, 62), (288, 44), (346, 38), (400, 62)], float)
    P = B + (A - B) * frown
    s.tube(P, 34, None, 漆, 126, .03, rough=.03)
    s.tube(P + (0, -9), 3, None, 白铁, 141, -.05, e=0)
    for x, y in P:
        铆(s, x, y + 4, r=3.4, t=.16)
    see = (d < FR) & (s.Z < 60)
    o = shade(s, light=(.35, -.62, .60), 底=-.02, 亮=.52, 天=.22, 面=.08, 反=.26, 边=1.1)
    return o, see


# ---------------------------------------------------------------- 现成的图
def sheet(rel, w, h, cols, i):
    im = np.array(Image.open(ROOT / rel).convert("RGBA"))
    y, x = i // cols * h, i % cols * w
    return im[y:y + h, x:x + w].copy()


class Cop:
    """走路的警察：现成的动作表。"""
    def __init__(self, name):
        p = ROOT / ("planets/art/patrol/%s/%s" % (name, name))
        self.im = np.array(Image.open(str(p) + ".png").convert("RGBA"))
        self.d = json.loads(Path(str(p) + ".json").read_text())
        self.w, self.h = self.d["frame"]
        self.ax, self.ay = self.d["anchor"]

    def cell(self, i, flip=False):
        c = self.d["cols"]
        a = self.im[i // c * self.h:i // c * self.h + self.h, i % c * self.w:i % c * self.w + self.w]
        return a[:, ::-1] if flip else a

    def frame(self, anim, t):
        """t 秒时放到第几格（100 毫秒一格）。不循环的停在最后一格。"""
        f = self.d["anims"][anim]["frames"]
        k = int(t * 10 + 1e-6)
        return f[k % len(f)] if self.d["anims"][anim]["loop"] else f[min(k, len(f) - 1)]


class Drone:
    """飞碟：机身（眼窝空的）+ 眼 + 眼皮。kind None 是大飞碟，其余 望 / 窑 / 虫 / 壳。"""
    def __init__(self, kind=None):
        base = "planets/art/newlook/drone/" if kind is None else "art/sand_town/飞碟四只/%s/" % kind
        rd = lambda p: np.array(Image.open(ROOT / p).convert("RGBA"))
        self.body, self.lids, self.eye = rd(base + "机身.png"), rd(base + "眼皮.png"), rd("planets/art/newlook/drone/眼.png")

    def draw(self, spin=0, lean=3, lid=4, eye=4, row=0):
        """lid 0 睁满 … 4 全闭；lean 0..6 歪哪边，3 是正的。"""
        g = lambda im, x, y: im[y * 86:y * 86 + 86, x * 124:x * 124 + 124]
        o = np.zeros((86, 124, 4), np.uint8)
        for a in (g(self.eye, eye, row), g(self.body, spin % 4, lean), g(self.lids, lid, lean) if lid else None):
            if a is not None:
                m = a[..., 3] > 0
                o[m] = a[m]
        return o


if __name__ == "__main__":                       # 看图：python3 -B art2.py 输出目录
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bg = np.zeros((H, RW_, 4), np.uint8) + np.array((40, 44, 48, 255), np.uint8)
    def put(d, a, x, y):
        h, w = a.shape[:2]
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, d.shape[1]), min(y + h, d.shape[0])
        c = a[y0 - y:y1 - y, x0 - x:x1 - x]
        m = c[..., 3] > 0
        d[y0:y1, x0:x1][m] = c[m]
    cold = dict(cold=True, 底=.12, 亮=.50, 天=.18, 面=.22, 反=.10)
    c = bg.copy()
    put(c, shade(room(), **cold), 0, 0)
    put(c, shade(door(), **cold), DOOR[0], DOOR[2])
    put(c, shade(console(), **cold), 0, 0)
    put(c, shade(knob()), KNOB[0] - 12, KNOB[1] - 6)
    put(c, shade(shell(), **cold), 0, 0)
    put(c, shade(dog_lie()), 180, FLOOR - 64)
    put(c, shade(blanket()), 216, FLOOR - 34)
    Image.fromarray(c).resize((RW_ * 3, H * 3), 0).save(out / "屋.png")
    c = np.zeros((BH, BW * 3, 4), np.uint8) + np.array((40, 44, 48, 255), np.uint8)
    put(c, boss(1.0, 0, (0, .3))[0], 0, 0)
    put(c, boss(.35, 8, (-.6, .6), grab=True)[0], BW, 0)
    put(c, boss(.8, 4, (-.9, .5), light="room")[0], BW * 2, 0)
    Image.fromarray(c).resize((BW * 6, BH * 2), 0).save(out / "长官.png")
    f, see = face(.72, 1)
    g = glass(W, H, FX, FY, FR, (0, .1), .8)
    f[see] = g[see]
    Image.fromarray(f).resize((W * 3, H * 3), 0).save(out / "脸.png")
    c = bg.copy()
    for i, t in enumerate((0, .5, 1)):
        put(c, shade(long_arm(t)[0], light=(-.6, -.6, .4)), 0, (i - 1) * 60)
    put(c, shade(dog_lie(0, 1)), 10, 190)
    Image.fromarray(c).resize((RW_ * 3, H * 3), 0).save(out / "胳膊.png")
