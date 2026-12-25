"""晒台上躺着晒太阳的大个子（占位：体格和毛色等人物线程定稿）。侧面看，头在左、脚在右。

画法用 furkit（从人物线程 PR 15 抄来的一份，免得两边互相等）：身体是一堆有厚度的胶囊和椭球，
先算高度再分级上色。每个人一帧 190×140，躺的那条线在第 BASE 行；尾巴、垂下去的手可以低过这条线。
    back()   仰着，肚皮朝天：肚皮是鼓的，踩上去会弹
    front()  趴着，脸埋在垫子里：后背是平路，尾巴竖着慢慢甩
"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furkit import Fig, fur_ramp, ramp

FW, FH, BASE, OX = 190, 140, 84, 16

COATS = {
    '橘':  dict(fur=(.66, .135, 58), dark=(.50, .12, 42), pale=(.90, .035, 85)),
    '灰蓝': dict(fur=(.60, .035, 262), dark=(.46, .04, 268), pale=(.88, .02, 90)),
    '奶咖': dict(fur=(.74, .06, 72), dark=(.52, .07, 50), pale=(.92, .025, 90)),
    '黑白': dict(fur=(.44, .02, 285), dark=(.36, .025, 290), pale=(.90, .02, 90)),
}


def palette(f, coat, cloth, cloth2=(.80, .03, 85), cloth3=(.46, .05, 255), cool=270):
    c = COATS[coat]
    f.ramp('fur', fur_ramp(*c['fur'])); f.ramp('dark', fur_ramp(*c['dark'])); f.ramp('pale', fur_ramp(*c['pale'], cool=300))
    f.ramp('cloth', fur_ramp(*cloth, cool=cool)); f.ramp('cloth2', fur_ramp(*cloth2, cool=280)); f.ramp('cloth3', fur_ramp(*cloth3, cool=280))
    f.ramp('ink', ramp((.22, .04, 300), (.30, .05, 300), (.40, .05, 290)))
    f.ramp('pink', ramp((.52, .09, 15), (.66, .10, 18), (.76, .09, 22)))
    f.ramp('tech', ramp((.42, .07, 215), (.58, .10, 205), (.76, .11, 195), (.90, .07, 190)))
    f.ramp('bone', ramp((.70, .03, 80), (.84, .03, 88), (.94, .02, 95)))
    f.ramp('hat', fur_ramp(.82, .12, 92, cool=40))
    f.ramp('metal', ramp((.36, .03, 270), (.50, .03, 260), (.68, .03, 250), (.84, .02, 240)))


def P(x, y):
    """x 从头顶往脚数，y 从躺的那条线往上数。"""
    return (OX + x, BASE - y)


def paw(f, c, r, tag, z, down=True):
    """垂着（或者搭着）的大手：一块厚掌加四根粗指头。"""
    x, y = c
    f.ell((x, y), r, r * .9, 0, 'fur', tag, z, .8)
    sp = (2 * r - 3) / 3
    for i in range(4):
        fx = x + (i - 1.5) * sp
        ln = r * (.6 - .12 * abs(i - 1.5))
        f.cap((fx, y + r * .6), (fx, y + r * .6 + ln), sp * .62, sp * .56, 'fur', tag + '_f', z + 1.5, z + 1, 1, flow=(0, 1))
    f.paws = getattr(f, 'paws', []) + [(x, y, r, sp, tag)]


def paw_lines(f):
    for x, y, r, sp, tag in getattr(f, 'paws', []):
        m = f.mask(tag + '_f')
        for i in range(3):
            gx = int(round(x + (i - 1) * sp))
            col = m & (f.X == gx) & (f.Y > y + r * .7)
            f.lv[col] = np.maximum(f.lv[col] - 2, 0)


def sole(f, c, tag, z):
    """脚底板朝着我们：一块大肉垫，上头三颗小的。打光以后再点粉色（beans）。"""
    x, y = c
    f.ell((x, y), 6.5, 9.5, 0, 'fur', tag, z, .7, flow=(0, -1))
    for i, dx in enumerate((-4.2, 0, 4.2)):
        f.ell((x + dx, y - 9.5 + abs(dx) * .25), 2.6, 2.8, 0, 'fur', tag + '_toe', z + 1, 1, flow=(0, -1))
    f.soles = getattr(f, 'soles', []) + [(int(round(x)), int(round(y)))]


def beans(f):
    for x, y in getattr(f, 'soles', []):
        f.px([(x + dx, y + dy) for dx in range(-2, 3) for dy in range(0, 4) if not (abs(dx) == 2 and dy in (0, 3))], 'pink', 1)
        f.px([(x - 1, y), (x, y), (x - 2, y + 1)], 'pink', 2)
        for dx in (-4, 0, 4):
            yy = y - 9 + (1 if dx else 0)
            f.px([(x + dx, yy), (x + dx, yy + 1)], 'pink', 1); f.px([(x + dx, yy)], 'pink', 2)


def tail(f, pts, r0=4.2, r1=2.6, z=-14):
    n = len(pts) - 1
    for i in range(n):
        f.cap(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n, 'fur', 'tail', z, z)


# ---------------------------------------------------------------- 仰着
def back(coat='橘', cloth=(.52, .075, 235), dress='overalls', arm='belly', hat=True, knee=True, tail_pts=None, seed=1, mouth=True):
    f = Fig(FW, FH); palette(f, coat, cloth)
    tail(f, tail_pts or [P(104, 4), P(107, -12), P(103, -26), P(108, -38), P(113, -42)])
    # 远的那条腿
    if knee:
        f.cap(P(108, 22), P(131, 43), 12, 9.5, 'fur', 'far_leg', -6, -5); f.cap(P(131, 43), P(146, 9), 9.5, 7, 'fur', 'far_shin', -5, -6)
        f.ell(P(153, 5), 9, 4.6, 0, 'fur', 'far_foot', -3, .8, flow=(1, .2))
        for i in range(3): f.ell(P(160 - i * 4.4, 3.4), 2.7, 2.6, 0, 'fur', 'far_toe', -1, 1)
    else:
        f.cap(P(108, 22), P(140, 20), 12, 9, 'fur', 'far_leg', -6, -5); f.cap(P(140, 20), P(160, 16), 9, 7, 'fur', 'far_shin', -5, -6)
        sole(f, P(166, 20), 'far_sole', -4)
    # 近的那条腿：平放，脚底板竖着朝我们
    f.cap(P(106, 15), P(138, 12), 13, 9.5, 'fur', 'leg', 3, 4); f.cap(P(138, 12), P(160, 9), 9.5, 7.5, 'fur', 'shin', 4, 3)
    sole(f, P(168, 13), 'sole', 6)
    # 躯干：胯、肚皮（最高的一座山）、胸
    f.ell(P(103, 20), 17, 19, 0, 'fur', 'pelvis', 0, .7)
    f.ell(P(74, 30), 31, 30, 0, 'fur', 'belly', 3, .7)
    f.ell(P(43, 24), 23, 22, 0, 'fur', 'chest', 5, .6)
    f.cap(P(22, 19), P(31, 21), 12, 13, 'fur', 'neck', 6, 7, .8)
    for (x, y, a, b, d) in ((27, 30, 7, 5, 30), (25, 9, 7, 5, -20), (30, 20, 6, 8, 0)):       # 脖子一圈鬃毛
        f.ell(P(x, y), a, b, d, 'fur', 'mane', 9, .7, flow=(-.8, .4))
    # 头：后脑勺枕着，脸朝天
    hz = 12
    f.poly([P(4, 30), P(-9, 37), P(1, 16)], 'fur', 'ear', hz - 3, bulge=2.5, flow=(-1, 0))
    f.poly([P(2.5, 28), P(-5.5, 33.5), P(1, 19.5)], 'pink', 'ear_in', hz - 2, flow=(-1, 0))
    f.ell(P(14, 20), 15, 15.5, 0, 'fur', 'head', hz, 1.15)
    f.ell(P(8, 8), 8, 6, 20, 'fur', 'cheek', hz + 4, .8, flow=(-.6, .8))
    f.ell(P(20, 31), 9, 6.5, 0, 'fur', 'jaw', hz + 8, .75)
    f.ell(P(18, 35.5), 7.5, 5, 0, 'pale', 'muzzle', hz + 15, .7)
    # 近的那条胳膊
    if arm == 'belly':                                      # 上臂贴着身子，小臂搭上肚皮
        f.cap(P(40, 30), P(55, 10), 10.5, 9, 'fur', 'arm', 9, 10); f.ell(P(40, 31), 12, 11, 0, 'fur', 'arm', 11, .8, flow=(-.4, .9))
        f.cap(P(55, 10), P(74, 36), 9.5, 7.5, 'fur', 'forearm', 16, 22)
        x, y = P(78, 41); f.ell((x, y), 9, 7.5, -35, 'fur', 'hand', 25, .8)
    else:                                                   # 垂到窝顶外头去
        f.cap(P(40, 28), P(50, 4), 10.5, 9, 'fur', 'arm', 9, 10); f.ell(P(40, 30), 12, 11, 0, 'fur', 'arm', 11, .8, flow=(-.4, .9))
        f.cap(P(50, 4), P(53, -20), 9.5, 7.5, 'fur', 'forearm', 11, 12)
        paw(f, P(53, -27), 8.5, 'hand', 13)
    # 衣服
    X, Y = f.X - OX, BASE - f.Y
    if dress == 'overalls':
        m = f.mask('pelvis', 'leg', 'far_leg') | (f.mask('shin', 'far_shin') & ((X < 152) if not knee else (Y > 14) | (X < 150)))
        if knee: m = f.mask('pelvis', 'leg', 'far_leg') | (f.mask('shin') & (X < 152)) | (f.mask('far_shin') & (Y > 16))
        m |= f.mask('belly') | (f.mask('chest') & (X > 44 + np.abs(Y - 30) * .9))
        f.paint(m, 'cloth')
        f.paint(f.mask('chest', 'mane') & (np.abs(X - 38 - (Y - 30) * .3) < 2.2) & (Y > 30), 'cloth')        # 背带
        f.paint((f.mask('shin') & (X >= 148) & (X < 152)) | (f.mask('far_shin') & (Y > 16) & (Y <= 20)), 'cloth2')     # 卷起来的裤脚
    elif dress == 'tshirt':                                  # 小一号的短袖盖不住肚皮，底下是短裤
        f.paint((f.mask('chest', 'arm') & (X < 72)) | (f.mask('belly') & (X < 64 + (Y - 30) * .15)), 'cloth')
        f.paint(f.mask('belly') & (X >= 62 + (Y - 30) * .15) & (X < 64 + (Y - 30) * .15), 'cloth2')
        f.paint(f.mask('arm') & (X > 46 + (30 - Y) * .2), 'fur')
        f.paint(f.mask('pelvis', 'leg', 'far_leg') & (X > 97) & (X < 128), 'cloth3')
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=seed)
    f.tufts(('cheek', 'mane', 'belly', 'forearm', 'arm', 'tail'), seed=seed)
    paw_lines(f); beans(f)
    # 脸：闭着的眼是一道往下弯的线；鼻子在最上头；嘴张着，舌头尖搭在外面
    hm = f.mask('head', 'cheek', 'jaw'); f.lv[hm] = np.maximum(f.lv[hm], 2)
    px = lambda pts, mat, lv: f.px([(OX + a, BASE - b) + tuple(c) for a, b, *c in pts], mat, lv)
    if not hat:
        px([(7, 25), (8, 26), (9, 27), (10, 27), (11, 26)], 'ink', 1)                 # 眼
        px([(8, 27), (9, 28), (10, 28)], 'fur', 2)
        px([(11, 31), (12, 33), (11, 35)], 'fur', 2)                                    # 额头三道纹
    px([(17, 40), (18, 40), (19, 40), (18, 39)], 'pink', 1); px([(17, 40)], 'pink', 2)
    if mouth:
        px([(23, 38), (24, 37), (25, 36), (25, 35), (24, 34)], 'ink', 1)
        px([(26, 36), (27, 36), (26, 35), (27, 35), (28, 35)], 'pink', 2); px([(28, 35)], 'pink', 1)
        px([(23, 39), (23, 40)], 'bone', 2)                                              # 一颗龇出来的牙
    for (a, b, c, d) in (((22, 41, 27, 45), (23, 39, 29, 41)) if hat else ((13, 38, 7, 43), (22, 41, 27, 45))):           # 胡子朝天
        f.line(P(a, b), P(c, d), 'pale', 4)
    if hat:                                                   # 安全帽扣在脸上，只露出鼻子和嘴
        x, y = f.X - OX, BASE - f.Y
        dome = (((x - 10) / 12.5) ** 2 + ((y - 32) / 10.5) ** 2 < 1) & (y >= 32)
        ys, xs = np.nonzero(dome); f.px(list(zip(xs, ys)), 'hat', 3)
        u = -(x - 10) * .62 + (y - 32) * .78
        f.lv[dome & (u > 5.5)] = 4; f.lv[dome & (u > 8.2)] = 5; f.lv[dome & (u < 0)] = 2; f.lv[dome & (u < -4)] = 1
        f.lv[dome & (np.abs(x - 10) < .8) & (y > 34)] = 2                       # 帽顶的筋
        f.px([(OX + a, BASE - 31) for a in range(-5, 25)], 'hat', 3); f.px([(OX + a, BASE - 30) for a in range(-4, 24)], 'hat', 1)
        f.px([(OX + a, BASE - 31) for a in range(-5, 3)], 'hat', 4)
    # 项圈
    for b in range(10, 35):
        a = 30 - round(((b - 22) / 12) ** 2 * 3)
        if f.mat[BASE - b, OX + a] >= 0: px([(a, b), (a + 1, b)], 'metal', 2 if b > 26 else 1)
    px([(30, 27), (31, 27), (30, 26), (31, 26)], 'tech', 3)
    # 衣服上的缝和口袋
    c = f.mat == f.R('cloth')
    if dress == 'overalls':
        f.line(P(56, 30), P(56, 50), 'cloth', 1, clip=c & f.mask('belly'))                                                                                   # 围兜的上沿
        f.line(P(98, 4), P(98, 38), 'cloth', 1, clip=c)                                                                                                         # 裤腰
        px([(55, 44), (55, 43)], 'metal', 3)
        px([(a, b) for a in range(84, 91) for b in range(22, 28)], 'cloth2', 2); px([(a, 28) for a in range(84, 91)], 'cloth2', 3); px([(84, 24), (86, 22), (88, 22), (90, 24), (90, 26)], 'cloth', 1)   # 肚皮上的补丁                                                                                                                      # 背带扣
        f.px([(OX + 118, BASE - 22), (OX + 119, BASE - 22), (OX + 118, BASE - 21), (OX + 119, BASE - 21), (OX + 120, BASE - 21)], 'cloth2', 2) if not knee else None  # 膝盖上的补丁
    return f


# ---------------------------------------------------------------- 趴着
def front(coat='灰蓝', cloth=(.84, .11, 92), seed=2, arm='hang', tail_pts=None):
    f = Fig(FW, FH); palette(f, coat, cloth, cool=55)
    tail(f, tail_pts or [P(112, 36), P(120, 52), P(113, 66), P(119, 78), P(126, 80)], z=-2)
    # 腿平伸着，两只脚底板朝后上方
    f.cap(P(100, 15), P(134, 12), 12, 9, 'fur', 'far_leg', -6, -5); f.cap(P(134, 12), P(156, 14), 9, 7, 'fur', 'far_shin', -5, -6)
    sole(f, P(160, 22), 'far_sole', -4)
    f.cap(P(100, 13), P(136, 10), 13, 9.5, 'fur', 'leg', 3, 4); f.cap(P(136, 10), P(160, 9), 9.5, 7.5, 'fur', 'shin', 4, 3)
    sole(f, P(168, 13), 'sole', 6)
    # 躯干：屁股最高，后背是一道缓坡
    f.ell(P(96, 22), 21, 22, 0, 'fur', 'rump', 2, .7)
    f.ell(P(62, 19), 33, 18.5, 0, 'fur', 'back', 3, .7)
    f.ell(P(38, 20), 22, 19, 0, 'fur', 'shoulder', 5, .6)
    for (x, y, a, b, d) in ((24, 30, 8, 5, 20), (22, 22, 6, 8, 0)):
        f.ell(P(x, y), a, b, d, 'fur', 'mane', 9, .7, flow=(-.8, .4))
    # 头：脸埋进垫子，只看得见后脑勺、压扁的腮和两只耳朵
    hz = 12
    f.poly([P(3, 26), P(0, 42), P(12, 31)], 'fur', 'ear', hz - 3, bulge=2.5, flow=(0, -1))
    f.poly([P(4.5, 28), P(2, 38.5), P(10, 31)], 'pink', 'ear_in', hz - 2, flow=(0, -1))
    f.poly([P(14, 30), P(19, 44), P(26, 29)], 'fur', 'ear2', hz + 1, bulge=2.5, flow=(0, -1))
    f.ell(P(13, 16), 15, 15, 0, 'fur', 'head', hz, 1.15)
    f.ell(P(8, 5), 10, 5.5, 0, 'fur', 'cheek', hz + 4, .8, flow=(-.8, .5))
    # 胳膊
    if arm == 'hang':
        f.ell(P(40, 22), 13, 12, 0, 'fur', 'arm', 11, .8, flow=(-.3, .9))
        f.cap(P(40, 18), P(44, 2), 10.5, 9, 'fur', 'arm', 9, 10); f.cap(P(44, 2), P(45, -20), 9.5, 7.5, 'fur', 'forearm', 11, 12)
        paw(f, P(45, -27), 8.5, 'hand', 13)
    else:                                                   # 垫在下巴底下
        f.ell(P(40, 20), 13, 12, 0, 'fur', 'arm', 11, .8, flow=(-.3, .9))
        f.cap(P(40, 14), P(24, 5), 10, 8.5, 'fur', 'arm', 9, 12); f.cap(P(24, 5), P(2, 4), 8.5, 7, 'fur', 'forearm', 16, 17)
        f.ell(P(-5, 5), 8, 6.5, 0, 'fur', 'hand', 18, .8)
    X, Y = f.X - OX, BASE - f.Y
    # 围裙从后面看只有两根带子：脖子上一根，腰上一根，腰上打个结
    f.paint(f.mask('back', 'rump', 'shoulder') & (np.abs(X - 74) < 2.2), 'cloth')
    f.paint(f.mask('shoulder', 'mane', 'back') & (np.abs(X - 30 - (Y - 20) * .15) < 1.6), 'cloth')
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=seed)
    f.tufts(('cheek', 'mane', 'arm', 'forearm', 'tail', 'rump'), seed=seed)
    paw_lines(f); beans(f)
    hm = f.mask('head', 'cheek'); f.lv[hm] = np.maximum(f.lv[hm], 2)
    px = lambda pts, mat, lv: f.px([(OX + a, BASE - b) for a, b in pts], mat, lv)
    px([(71, 39), (72, 40), (73, 41), (70, 40), (70, 41), (75, 39), (76, 40), (77, 40), (77, 41), (76, 41)], 'cloth', 4)       # 蝴蝶结
    px([(73, 39), (74, 39), (73, 38), (74, 38)], 'cloth', 2); px([(72, 37), (71, 36), (76, 37), (77, 36)], 'cloth', 3)
    for b in range(8, 34):
        a = 28 - round(((b - 20) / 13) ** 2 * 3)
        if f.mat[BASE - b, OX + a] >= 0 and f.mat[BASE - b, OX + a] != f.R('cloth'): px([(a, b), (a + 1, b)], 'metal', 2 if b > 24 else 1)
    px([(4, 33), (5, 32)], 'fur', 2)
    return f


if __name__ == '__main__':
    from PIL import Image
    fs = [back(), back('奶咖', (.60, .10, 22), 'tshirt', arm='hang', hat=False, knee=False, seed=4), front(), front('黑白', (.62, .09, 150), seed=5, arm='chin')]
    sheet = Image.new('RGBA', (FW * 2, FH * 2), (226, 214, 190, 255))
    for i, f in enumerate(fs):
        im = f.rgba(); sheet.alpha_composite(im, ((i % 2) * FW, (i // 2) * FH))
    sheet.resize((FW * 8, FH * 8), Image.NEAREST).save('/tmp/st/sleepers_x4.png')
