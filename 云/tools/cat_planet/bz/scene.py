"""猫娘宝宝星球 · 17 包装线（bz）装胶囊那一屏的不动的部分（打磨稿，没接进游戏）。

    python3 anim.py             出静态图、分层、动图到 art/cat_planet/bz/

这一间的主梗：猫是液体。胶囊只有小一号的，睡着的宝宝从漏斗里流进去，刚好填满。
画面从左下往右上看：
    小窝顺滑道滑下来 → 漏斗（宝宝脚朝下沉进去，从嘴底下流进胶囊）→ 软垫猫爪按耳朵
    → 一小段带子 → 黑箱（里面的事不给看）→ 管道 → 上层出口罩 → 值班员拍一下 → 上膛口（通大炮）。
墙上是手翻的大指标牌，翻牌的人趴在最后一格里睡着了。

作者 12-25 说宝宝太多会重复，「过了一段流水线就进入管道或者黑箱就可以了」，所以只留一段带子。
大炮那间（launch_bay）的过秤、扣玻璃筒留在那边，这里不画。宝宝和胶囊直接用那边的零件。

画布 720×405，地面 y=345，和大炮那间一样。人物是占位（占位人物/）。会动的东西在 anim.py。
"""
import os, sys, json, math
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'launch_bay'))
from kit import *
import baby as B

OUT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'art', 'cat_planet', 'bz'))
FLOOR = 345
T1, T2, T3 = 318, 250, 182            # 三层带面
T1X = (26, 372); T3X = (556, 702)
PITCH1, PITCH3 = 46, 30
FX = 84                                # 漏斗底下那只胶囊的左边
SLOPE = 26 / 71.                       # 滑道的坡度
ROLLERS = [(3 + k * 9, int(round(T1 - 82 - 31 + (3 + k * 9) * SLOPE))) for k in range(8)]   # 滚轮的圆心
BOX = (352, 150, 472, FLOOR)           # 黑箱
HOOD = (560, 598)                      # 第三层带子上的出口罩

WALL = ramp((.46, .035, 310), (.55, .035, 340), (.64, .035, 30), (.72, .036, 62), (.79, .036, 78), (.855, .032, 88), (.905, .026, 93), (.94, .02, 96))
TILE = ramp((.52, .035, 320), (.62, .035, 10), (.71, .036, 50), (.79, .036, 72), (.86, .032, 86), (.91, .026, 92), (.95, .018, 96))
YEL = ramp((.40, .075, 42), (.50, .10, 56), (.60, .12, 68), (.70, .135, 80), (.79, .145, 90), (.87, .13, 97), (.93, .095, 101))
CRM = ramp((.47, .05, 345), (.57, .048, 12), (.67, .046, 42), (.76, .045, 64), (.85, .042, 82), (.92, .036, 92), (.965, .022, 96))
MET = ramp((.26, .03, 280), (.33, .036, 266), (.42, .04, 252), (.52, .04, 240), (.63, .036, 228), (.75, .03, 215))
DARK = ramp((.19, .03, 300), (.24, .038, 305), (.30, .045, 312), (.37, .05, 322))
ROCK = ramp((.27, .035, 285), (.33, .04, 272), (.40, .043, 260), (.48, .045, 248), (.56, .045, 236))
BELT = ramp((.24, .025, 300), (.31, .03, 290), (.39, .03, 280), (.48, .03, 268))
PAP = ramp((.60, .04, 40), (.72, .04, 62), (.82, .04, 78), (.90, .035, 88), (.95, .025, 94))
FG = ramp((.17, .03, 295), (.21, .035, 288), (.26, .04, 280), (.32, .042, 270))
FLAP = ramp((.20, .02, 290), (.25, .025, 285), (.31, .028, 280), (.37, .03, 275))
CYAN = oklch(.86, .10, 195)
CYAND = oklch(.66, .10, 205)
WARM = oklch(.92, .09, 88)
INK = oklch(.40, .05, 300)
RED = oklch(.60, .14, 18)
PINK = oklch(.74, .11, 12)
SKIN = B.SKIN


# ---------------------------------------------------------------- 小零件（写法照 launch_bay/scene.py）
def cyl_h(L, x0, y0, x1, y1, R):
    n = y1 - y0 + 1; hi = len(R) - 1
    for k in range(n):
        f = k / max(1, n - 1)
        lv = hi - 1 if f < .12 else hi if f < .34 else hi - 1 if f < .55 else hi - 2 if f < .78 else hi - 3
        if k == n - 1 and n > 4:
            lv = hi - 2
        L.put(rect(x0, y0 + k, x1, y0 + k), R, max(0, lv))


def cyl_v(L, x0, y0, x1, y1, R, drop=0):
    n = x1 - x0 + 1; hi = len(R) - 1 - drop
    for k in range(n):
        f = k / max(1, n - 1)
        lv = hi - 1 if f < .1 else hi if f < .36 else hi - 1 if f < .58 else hi - 2 if f < .8 else hi - 3
        if k == n - 1 and n > 4:
            lv = hi - 2
        L.put(rect(x0 + k, y0, x0 + k, y1), R, max(0, lv))


def box(L, x0, y0, x1, y1, R, lv, seed=0):
    L.put(rect(x0, y0, x1, y1), R, lv)
    if x1 - x0 > 2 and y1 - y0 > 2:
        gap = np.random.default_rng(seed + x0 * 7 + y0).random(W) < .2
        L.put(rect(x0, y0, x1 - 1, y0) & ~gap[None, :], R, lv + 1)
        L.put(rect(x0, y0 + 1, x0, y1 - 1), R, lv + 1)
        L.put(rect(x0 + 1, y1, x1, y1), R, lv - 1)
        L.put(rect(x1, y0 + 1, x1, y1), R, lv - 1)


def wear(L, mask, seed, k=.93, p=.72, cell=5):
    n = noise(cell, seed) + .5 * noise(cell * .4, seed + 3)
    L.shade(mask & (n > p), k, (1., .97, .98))


def px(L, x, y, rgb):
    L.flat(rect(x, y, x, y), rgb)


def rows(L, x, y, pat, key):
    """一格一格摆的小图：pat 是字符串列表，key 把字符对到颜色，'.' 是空。"""
    for j, r in enumerate(pat):
        for i, c in enumerate(r):
            if c != '.' and c != ' ':
                px(L, x + i, y + j, key[c])


DIG = {  # 9×13 的翻牌数字
    '0': ['.1111111.', '111111111', '111...111', '111...111', '111...111', '111...111', '111...111', '111...111', '111...111', '111...111', '111...111', '111111111', '.1111111.'],
    '4': ['111...111', '111...111', '111...111', '111...111', '111...111', '111111111', '111111111', '......111', '......111', '......111', '......111', '......111', '......111'],
    '2': ['.1111111.', '111111111', '......111', '......111', '......111', '.11111111', '11111111.', '111......', '111......', '111......', '111......', '111111111', '111111111'],
    '8': ['.1111111.', '111111111', '111...111', '111...111', '111...111', '.1111111.', '.1111111.', '111...111', '111...111', '111...111', '111...111', '111111111', '.1111111.'],
    '9': ['.1111111.', '111111111', '111...111', '111...111', '111...111', '111111111', '.11111111', '......111', '......111', '......111', '......111', '111111111', '.1111111.'],
    '5': ['111111111', '111111111', '111......', '111......', '111......', '11111111.', '111111111', '......111', '......111', '......111', '......111', '111111111', '.1111111.'],
    '7': ['111111111', '111111111', '......111', '......111', '.....111.', '.....111.', '....111..', '....111..', '...111...', '...111...', '...111...', '...111...', '...111...'],
}


def flap(L, x, y, ch, rgb, half_open=False):
    """一格翻牌：17×25，中间一道缝。"""
    box(L, x, y, x + 16, y + 24, FLAP, 1)
    L.put(rect(x + 1, y + 1, x + 15, y + 11), FLAP, 2)
    if ch:
        rows(L, x + 4, y + 6, DIG[ch], {'1': rgb})
        L.shade(rect(x + 1, y + 13, x + 15, y + 23), .91)
    L.put(rect(x, y + 12, x + 16, y + 12), FLAP, 0)
    px(L, x, y + 12, MET[3]); px(L, x + 16, y + 12, MET[3])
    if half_open:                       # 上半片正翻到一半：一条亮边
        L.put(rect(x + 1, y + 9, x + 15, y + 11), FLAP, 3)
        L.put(rect(x + 1, y + 8, x + 15, y + 8), PAP, 2)


def paw(L, x, y, rgb):
    for (dx, dy) in [(0, 1), (1, 0), (3, 0), (4, 1), (1, 2), (2, 2), (3, 2), (1, 3), (2, 3), (3, 3), (2, 4)]:
        px(L, x + dx, y + dy, rgb)


def arrow(L, x, y, right, rgb):
    for k in range(3):
        xx = x + (k if right else 2 - k)
        L.flat(rect(xx, y + k, xx, y + 4 - k), rgb)


def spr(path):
    return np.array(Image.open(path).convert('RGBA'))


# ---------------------------------------------------------------- 后墙
def L_back():
    L = Layer('back')
    # 顶上一条凿出来的岩顶，和大炮那间接得上
    idx, val, seam = facets(60, 5, sx=.6)
    L.put(rect(0, 0, W, 34), ROCK, 1.6 + val * 1.2 - YY / 30)
    L.shade(seam & rect(0, 0, W, 34), .9)
    # 墙：上半刷白，下半贴瓷砖
    L.put(rect(0, 35, W, FLOOR), WALL, 5.6 - (YY - 35) / 260 + noise(70, 2) * .5 + XX / 900)
    L.put(rect(0, 35, W, 37), WALL, 2)
    L.put(rect(0, 38, W, 38), WALL, 3)
    wear(L, rect(0, 39, W, 205), 11, .965, 1.0, 14)
    # 瓷砖墙裙
    WY = 206
    t = rect(0, WY, W, FLOOR)
    L.put(t, TILE, 4.6 - (YY - WY) / 90 + noise(60, 8) * .5 + XX / 900)
    seamx = ((XX.astype(int) + 7) % 24 == 0); seamy = ((YY.astype(int) - WY) % 16 == 0)
    odd = (((YY.astype(int) - WY) // 16) % 2 == 1)
    seamx2 = ((XX.astype(int) + 19) % 24 == 0)
    L.shade(t & (seamy | np.where(odd, seamx2, seamx)), .9, (1., .97, 1.0))
    r = np.random.default_rng(3)
    for _ in range(26):                 # 几块颜色不一样的、补过的砖
        cx = r.integers(0, 30) * 24 - 7; cy = WY + r.integers(0, 9) * 16
        if ((cy - WY) // 16) % 2:
            cx -= 12
        m = rect(cx + 1, cy + 1, cx + 23, cy + 15) & t
        if r.random() < .5:
            L.shade(m, .955, (1., .985, .97))
        else:
            L.lit(m, (255, 250, 236), .25)
    L.put(rect(0, WY - 3, W, WY - 1), YEL, 4); L.put(rect(0, WY - 3, W, WY - 3), YEL, 5); L.put(rect(0, WY, W, WY), TILE, 1)
    wear(L, rect(0, WY - 3, W, WY - 1), 5, .88, .45, 6)
    # 顶上的管子
    cyl_h(L, 0, 44, W, 53, CRM)
    for x in (70, 214, 372, 500, 655):
        cyl_v(L, x, 42, x + 4, 55, YEL)
    L.shade(rect(0, 54, W, 58), .9)
    cyl_h(L, 0, 20, W, 25, MET)
    return L


def board(L):
    """手翻的大指标牌。"""
    X, Y = 262, 42
    # 吊杆
    for x in (X + 20, X + 176):
        L.put(rect(x, 26, x + 2, Y), MET, 2); L.put(rect(x, 26, x, Y), MET, 4)
    L.shade(rect(X + 6, Y + 6, X + 204, Y + 96), .86)                 # 牌子在墙上的影子
    box(L, X, Y, X + 196, Y + 88, CRM, 4, 3)
    L.put(rect(X + 2, Y + 2, X + 194, Y + 86), CRM, 5)
    wear(L, rect(X, Y, X + 196, Y + 88), 21, .95, .95, 7)
    L.put(rect(X, Y + 84, X + 196, Y + 88), YEL, 3); L.put(rect(X, Y + 84, X + 196, Y + 84), YEL, 5)
    for (bx, by) in [(X + 3, Y + 3), (X + 193, Y + 3)]:
        px(L, bx, by, MET[2]); px(L, bx, by - 1, CRM[6])
    # 第一行：本月已发（一只小胶囊 + 勾）
    ry1, ry2 = Y + 8, Y + 46
    ix = X + 12
    L.put(rrect(ix, ry1 + 3, ix + 12, ry1 + 22, 2), MET, 4); L.flat(rect(ix + 2, ry1 + 7, ix + 10, ry1 + 18), B.GLASS_L)
    L.put(rect(ix, ry1 + 3, ix + 12, ry1 + 5), YEL, 4); L.put(rect(ix, ry1 + 20, ix + 12, ry1 + 22), YEL, 3)
    for (dx, dy) in [(16, 14), (17, 15), (18, 16), (19, 15), (20, 14), (21, 13), (22, 12), (23, 11)]:
        px(L, ix + dx, ry1 + dy, CYAND); px(L, ix + dx, ry1 + dy + 1, CYAND)
    # 第二行：合同还差（一卷纸 + 负号）
    L.put(rect(ix, ry2 + 3, ix + 12, ry2 + 22), PAP, 3); L.put(rect(ix + 12, ry2 + 3, ix + 12, ry2 + 22), PAP, 1)
    cyl_h(L, ix - 1, ry2 + 1, ix + 13, ry2 + 4, PAP)
    for k, w in enumerate((8, 6, 8, 5, 7)):
        L.flat(rect(ix + 2, ry2 + 7 + k * 3, ix + 2 + w, ry2 + 7 + k * 3), INK)
    paw(L, ix + 6, ry2 + 17, RED)
    L.flat(rect(ix + 16, ry2 + 12, ix + 23, ry2 + 13), RED)
    fx = X + 46
    for k, ch in enumerate('00428'):
        flap(L, fx + k * 20, ry1, ch, oklch(.93, .03, 95))
    # 第二行最后一格没牌子：翻牌的人趴在里面睡着了
    red = oklch(.74, .12, 20)
    for k, ch in enumerate('0957'):
        flap(L, fx + k * 20, ry2, ch, red)
    hx, hy = fx + 80, ry2
    L.put(rect(hx, hy, hx + 16, hy + 24), DARK, 0); L.put(rect(hx + 1, hy + 1, hx + 15, hy + 9), DARK, 1)
    L.put(rect(hx, hy + 24, hx + 16, hy + 24), CRM, 2)
    return (hx, hy)


def flipper(L, hx, hy):
    """翻牌的人：小个子，下巴搁在格子沿上睡着了，一只手垂在外面，手里还捏着下一张牌。"""
    H1, H2, H3 = oklch(.40, .05, 40), oklch(.52, .06, 50), oklch(.63, .06, 58)       # 栗色头发
    key = {'h': H2, 'H': H1, 'l': H3, 's': SKIN[3], 'S': SKIN[2], 'd': SKIN[1], 'e': B.EYE, 'p': PINK, 'i': oklch(.80, .07, 12),
           'w': oklch(.88, .03, 90), 'W': oklch(.76, .04, 70), 'z': CYAND}
    head = [
        '..h.........h..',
        '.hih.......hih.',
        '.hiihhhhhhhiih.',
        '.hhhhlllllhhhh.',
        'hhhllhhhhhllhhh',
        'hhhhhhhHhhhhhhh',
        'HhhsshhhHhssshH',
        'HhsssssssssssHH',
        'HssessssssessH.',
        '.sseeesseeess..',
        '.spssssdssssp..',
        '..ssssddssss...',
    ]
    rows(L, hx + 1, hy + 11, head, key)
    # 胳膊：一只垫在下巴底下，一只垂到格子外面
    L.flat(rect(hx + 1, hy + 22, hx + 15, hy + 23), key['w']); L.flat(rect(hx + 1, hy + 23, hx + 15, hy + 23), key['W'])
    ax = hx + 11
    L.flat(rect(ax, hy + 23, ax + 3, hy + 30), key['w']); L.flat(rect(ax + 3, hy + 24, ax + 3, hy + 30), key['W'])
    # 手里捏着的牌：「2」
    cx, cy = ax - 6, hy + 33
    box(L, cx, cy, cx + 14, cy + 18, FLAP, 2)
    rows(L, cx + 3, cy + 3, DIG['2'], {'1': oklch(.74, .12, 20)})
    L.flat(rect(ax, hy + 31, ax + 3, hy + 35), SKIN[3]); L.flat(rect(ax, hy + 35, ax + 3, hy + 35), SKIN[1]); L.flat(rect(ax + 3, hy + 31, ax + 3, hy + 34), SKIN[2])


def stairs(L):
    """牌子右后面：从澡堂下来的楼梯，只看得见底下几级。"""
    x0 = 480
    L.put(rect(x0 + 8, 35, x0 + 58, 112), DARK, 1.2 + noise(20, 4) * .6)          # 楼梯洞
    L.put(rect(x0 + 8, 35, x0 + 58, 40), DARK, 0)
    for k in range(7):
        sx = x0 + 52 - k * 7; sy = 62 + k * 8
        L.put(rect(sx - 8, sy, x0 + 58, sy + 1), CRM, 4 - k * .15); L.put(rect(sx - 8, sy + 2, x0 + 58, sy + 7), CRM, 2.4)
    L.lit(rect(x0 + 30, 35, x0 + 58, 70), (255, 240, 205), .22)                    # 上头澡堂漏下来的暖光
    box(L, x0 + 4, 31, x0 + 62, 35, CRM, 4, 7)
    cyl_v(L, x0 + 4, 35, x0 + 8, 118, CRM, 1); cyl_v(L, x0 + 58, 35, x0 + 62, 118, CRM, 1)
    box(L, x0, 118, x0 + 66, 122, MET, 3, 8)                                         # 平台
    L.shade(rect(x0 + 6, 123, x0 + 72, 128), .88)
    # 扶手
    L.put(line([(x0 + 8, 100), (x0 + 50, 52)], 1), YEL, 4)
    for k in range(4):
        sx = x0 + 12 + k * 11
        L.put(rect(sx, 96 - k * 12, sx, 117), MET, 3)
    # 一缕热气
    for (sx, sy, n) in [(x0 + 40, 44, 5), (x0 + 47, 50, 4), (x0 + 34, 52, 3)]:
        L.lit(rect(sx, sy, sx + n, sy + 1), (255, 255, 250), .5)
    # 一条湿浴巾搭在扶手上
    T = ramp((.62, .07, 215), (.74, .06, 210), (.84, .045, 205))
    L.put(rect(x0 + 18, 87, x0 + 24, 104), T, 1); L.put(rect(x0 + 18, 87, x0 + 19, 104), T, 2); L.put(rect(x0 + 18, 96, x0 + 24, 97), T, 0)
    px(L, x0 + 21, 107, CYAN); px(L, x0 + 21, 112, CYAND)


def rack(L):
    """胶囊库：一柜子空胶囊，全是一个尺寸。旁边一张尺码表。"""
    X, Y = 12, 66
    L.shade(rect(X + 5, Y + 5, X + 131, Y + 101), .87)
    box(L, X, Y, X + 126, Y + 96, CRM, 3, 2)
    emp = B.capsule(None)
    for r in range(2):
        yy = Y + 5 + r * 46
        L.put(rect(X + 3, yy, X + 123, yy + 40), DARK, 2.2 - noise(30, 6 + r) * .5)
        L.put(rect(X + 3, yy, X + 123, yy + 3), DARK, 0.6)
        for c in range(5):
            if (r, c) in ((1, 3),):
                continue
            L.paste(emp, X + 6 + c * 24, yy + 4)
        L.shade(rect(X + 3, yy, X + 123, yy + 40) & (XX > X + 80 + r * 10) & (YY < yy + 14 - r * 4), .9)
        L.put(rect(X + 3, yy + 41, X + 123, yy + 42), CRM, 5)
        for c in range(5):                                  # 每格一张小标签，写的都一样
            lx = X + 12 + c * 24
            L.put(rect(lx, yy + 41, lx + 9, yy + 44), PAP, 4); L.flat(rect(lx + 2, yy + 42, lx + 4, yy + 43), INK); px(L, lx + 6, yy + 43, INK)
    wear(L, rect(X, Y, X + 126, Y + 96), 31, .92, .55, 6)
    # 尺码表：大、中、小三只，大和中划掉了
    px0, py0 = 150, 70
    L.shade(rect(px0 + 2, py0 + 2, px0 + 56, py0 + 62), .9)
    L.put(rect(px0, py0, px0 + 54, py0 + 60), PAP, 3.4 + noise(12, 9) * .5)
    L.put(rect(px0, py0 + 60, px0 + 54, py0 + 60), PAP, 1); L.put(rect(px0 + 54, py0, px0 + 54, py0 + 60), PAP, 2)
    px(L, px0 + 27, py0 + 2, RED); px(L, px0 + 26, py0 + 2, RED)
    for k, (w, h) in enumerate(((16, 30), (13, 24), (10, 18))):
        cx = px0 + 5 + (0, 18, 34)[k]; cy = py0 + 44 - h
        L.put(rrect(cx, cy, cx + w, cy + h, 3), PAP, 1)
        L.put(rrect(cx + 1, cy + 1, cx + w - 1, cy + h - 1, 2), PAP, 4)
        L.put(rect(cx + 1, cy + 1, cx + w - 1, cy + 3), YEL, 4); L.put(rect(cx + 1, cy + h - 3, cx + w - 1, cy + h - 1), YEL, 3)
        if k < 2:
            L.put(line([(cx - 1, cy + 2), (cx + w + 1, cy + h - 2)], 2), np.array([RED]), 0)
            L.put(line([(cx + w + 1, cy + 2), (cx - 1, cy + h - 2)], 2), np.array([RED]), 0)
        else:
            paw(L, cx + 3, cy + 7, RED)
    for k, w in enumerate((40, 28)):
        L.flat(rect(px0 + 6, py0 + 50 + k * 4, px0 + 6 + w, py0 + 50 + k * 4), INK)
    L.put(poly([(px0 + 47, py0 + 60), (px0 + 54, py0 + 60), (px0 + 54, py0 + 53)]), PAP, 1)       # 卷起来的角


def lamps(L):
    for x in (118, 236, 676):
        L.put(rect(x, 26, x, 40), MET, 2)
        L.put(poly([(x - 7, 47), (x + 8, 47), (x + 4, 40), (x - 3, 40)]), YEL, 3); L.put(rect(x - 6, 46, x - 2, 46), YEL, 5)
        L.flat(rect(x - 3, 48, x + 3, 49), WARM)


def supports(L):
    """第三层后面的走台（值班员站的地方）和底下的腿。"""
    for x in (62,):
        L.put(rect(x, T1 + 8, x + 2, FLOOR), MET, 3)
    L.shade(rect(554, T3 + 2, 706, T3 + 14), .86)
    box(L, 548, T3 - 9, 700, T3 - 5, MET, 3, 4)
    for x in range(552, 700, 6):
        L.put(rect(x, T3 - 4, x + 2, T3 - 3), MET, 1)
    for x in (556, 692):
        L.shade(rect(x + 5, T3 + 12, x + 7, FLOOR), .9)
        L.put(rect(x, T3 - 4, x + 2, FLOOR), MET, 2); L.put(rect(x, T3 - 4, x, FLOOR), MET, 3)
    L.put(line([(557, T3 + 60), (600, T3 + 12)], 1), MET, 2); L.put(line([(692, T3 + 60), (650, T3 + 12)], 1), MET, 2)


def breech(L):
    """上膛口：右墙上一个圆口，里面是炮膛那边的亮。"""
    cx, cy = 704, T3 - 22
    L.put(rect(668, T3 - 62, W, T3 + 22), CRM, 4.2 - (XX - 668) / 40)
    L.put(rect(668, T3 - 62, 669, T3 + 22), CRM, 6); L.put(rect(668, T3 + 20, W, T3 + 22), YEL, 3); L.put(rect(668, T3 - 62, W, T3 - 60), YEL, 4)
    wear(L, rect(668, T3 - 62, W, T3 + 22), 44, .92, .5, 5)
    L.put(disc(cx, cy, 31), MET, 2); L.put(ring(cx, cy, 29, 31), MET, 4)
    L.put(disc(cx, cy, 26), YEL, 3); L.put(ring(cx, cy, 24, 26) & (YY < cy), YEL, 5)
    hole = disc(cx, cy, 22)
    L.put(hole, ramp((.80, .07, 215), (.88, .06, 205), (.94, .04, 195), (.975, .02, 190)), 3.6 - np.hypot(XC - cx - 8, YC - cy) / 9)
    for k in range(8):
        a = math.radians(k * 45 + 22)
        bx, by = int(cx + 28.5 * math.cos(a)), int(cy + 28.5 * math.sin(a))
        if bx < W:
            px(L, bx, by, MET[1]); px(L, bx, by - 1, MET[5])
    # 口子上面一盏青灯和一块编号牌
    L.put(rect(686, T3 - 74, 700, T3 - 66), DARK, 1); L.flat(rect(688, T3 - 72, 691, T3 - 68), CYAN); L.flat(rect(694, T3 - 72, 698, T3 - 68), DARK[3])
    return hole


def ticket(L):
    """右下墙上：取号机。带子上的胶囊哪儿也去不了，号还是要取的。"""
    X, Y = 646, 236
    L.shade(rect(X + 3, Y + 3, X + 47, Y + 45), .88)
    box(L, X, Y, X + 44, Y + 42, CRM, 4, 5)
    L.put(rect(X, Y, X + 44, Y + 3), YEL, 4); L.put(rect(X, Y, X + 44, Y), YEL, 6)
    L.put(rect(X + 5, Y + 8, X + 39, Y + 22), DARK, 1)
    for k, ch in enumerate('0429'):
        g = {'0': '111101101101111', '4': '101101111001001', '2': '111001111100111', '9': '111101111001111'}[ch]
        for i, c in enumerate(g):
            if c == '1':
                gx, gy = i % 3, i // 3
                L.flat(rect(X + 8 + k * 8 + gx * 2, Y + 10 + gy * 2, X + 9 + k * 8 + gx * 2, Y + 11 + gy * 2), CYAN)
    L.put(rect(X + 14, Y + 28, X + 30, Y + 30), DARK, 0)
    L.put(rect(X + 16, Y + 30, X + 28, Y + 52), PAP, 4); L.put(rect(X + 28, Y + 30, X + 28, Y + 52), PAP, 2)
    L.put(poly([(X + 16, Y + 53), (X + 28, Y + 53), (X + 28, Y + 56), (X + 22, Y + 53), (X + 19, Y + 56)]), PAP, 3)
    for k, w in enumerate((8, 5, 8)):
        L.flat(rect(X + 18, Y + 35 + k * 4, X + 18 + w, Y + 35 + k * 4), INK)
    paw(L, X + 20, Y + 47, RED)
    px(L, X + 38, Y + 33, CYAN); L.put(disc(X + 8.5, Y + 34.5, 3.2), YEL, 3); px(L, X + 7, Y + 33, YEL[6])
    wear(L, rect(X, Y, X + 44, Y + 42), 71, .92, .7, 5)


# ---------------------------------------------------------------- 带子
def belt(L, x0, x1, y, right, seed):
    """带子：铆钉是会动的，在 anim.py 里画。"""
    L.put(rect(x0, y, x1, y + 6), BELT, 1)
    L.put(rect(x0, y, x1, y), BELT, 3); L.put(rect(x0, y + 1, x1, y + 1), BELT, 2); L.put(rect(x0, y + 6, x1, y + 6), BELT, 0)
    for xe in (x0, x1):
        L.put(disc(xe + .5, y + 3.5, 5), MET, 2); L.put(disc(xe + .5, y + 3.5, 2.2), MET, 4)
    box(L, x0 + 6, y + 7, x1 - 6, y + 11, CRM, 4, seed)
    for x in range(x0 + 30, x1 - 20, 60):
        arrow(L, x, y + 7, right, YEL[2])
    wear(L, rect(x0, y + 7, x1, y + 11), seed, .9, .5, 5)


def L_line():
    L = Layer('line')
    belt(L, T3X[0], T3X[1], T3, True, 3)
    belt(L, T1X[0], T1X[1], T1, True, 1)
    for x in (150, 250, 330):
        L.put(rect(x, T1 + 12, x + 2, FLOOR), MET, 3); L.put(rect(x, T1 + 12, x, FLOOR), MET, 4)
    return L


def strips(L, x0, x1, y0, y1, seed):
    """胶条帘子：一条一条，长短不齐。"""
    r = np.random.default_rng(seed)
    R = ramp((.42, .04, 235), (.52, .045, 228), (.62, .045, 222), (.72, .04, 215))
    for x in range(x0, x1, 4):
        ln = y1 - r.integers(0, 4)
        L.put(rect(x, y0, x + 2, ln), R, 2); L.put(rect(x, y0, x, ln), R, 3); L.put(rect(x + 2, y0, x + 2, ln), R, 1)
        L.put(rect(x + 3, y0, x + 3, y1), DARK, 0)


def L_over(place):
    """压在胶囊前面的东西：漏斗和机架、黑箱、出口罩、上膛口的帘子。"""
    L = Layer('over')
    fx = FX; cx = fx + 11
    # 机架
    L.put(rect(fx - 22, T1 - 122, fx - 19, T1 + 6), MET, 3); L.put(rect(fx - 22, T1 - 122, fx - 22, T1 + 6), MET, 4)
    L.put(rect(fx + 36, T1 - 122, fx + 39, T1 + 6), MET, 2)
    box(L, fx - 26, T1 - 126, fx + 78, T1 - 121, CRM, 4, 2)
    L.put(rect(fx + 74, T1 - 120, fx + 76, T1 + 6), MET, 2)
    # 漏斗
    top, neck = T1 - 82, T1 - 52
    for k in range(neck - top + 1):
        f = k / (neck - top)
        hw = 24 - 17 * f ** 1.25
        m = rect(cx - hw, top + k, cx + hw, top + k)
        t = (XC - cx) / max(1, hw)
        L.put(m, CRM, 5.6 - (t + 1) * 1.5)
    L.put(rect(cx - 25, top - 3, cx + 25, top), YEL, 4); L.put(rect(cx - 25, top - 3, cx + 25, top - 3), YEL, 6)
    L.put(rect(cx - 7, neck, cx + 7, neck + 14), CRM, 4); cyl_v(L, cx - 7, neck, cx + 7, neck + 14, CRM)
    L.put(rect(cx - 8, neck + 12, cx + 8, neck + 14), YEL, 3)
    wear(L, rect(cx - 25, top, cx + 25, neck + 14), 15, .92, .5, 5)
    paw(L, cx - 2, top + 10, YEL[3])
    place.append(dict(件='漏斗', 口沿=[cx - 25, top - 3, cx + 25, top], 嘴底=[cx, neck + 14]))
    # 左边的滚轮滑道：一排能转的滚轮（辐条在 anim.py 里画），尽头一块挡块
    L.put(poly([(0, top - 28), (cx - 24, top - 2), (cx - 24, top), (0, top - 24)]), MET, 2)
    L.put(line([(0, top - 28), (cx - 24, top - 2)], 1), MET, 4)
    for (rx, ry) in ROLLERS:
        L.put(disc(rx + .5, ry + .5, 3.2), MET, 3); L.put(disc(rx + .5, ry + .5, 2.2), CRM, 5)
    L.put(rect(cx - 27, top - 12, cx - 24, top - 1), YEL, 3); L.put(rect(cx - 27, top - 12, cx - 27, top - 1), YEL, 5)
    L.put(rect(cx - 28, top - 13, cx - 24, top - 12), MET, 2)
    L.put(rect(18, top - 20, 20, T1 + 6), MET, 3)
    place.append(dict(件='滑道', 滚轮=[list(r) for r in ROLLERS], 挡块=[cx - 27, top - 12], 说明='托盘压着滚轮滚下来，前沿撞到挡块，绕前沿翻起来'))
    Lx = Layer('box')
    # ---- 黑箱：胶囊进去以后的事不给看
    x0, y0, x1, y1 = BOX
    Lx.put(rrect(x0, y0, x1, y1 + 8, 10) & (YY <= y1), CRM, 4.6 - (XX - x0) / 60)
    cyl_v(Lx, x0, y0 + 10, x0 + 7, y1, CRM); cyl_v(Lx, x1 - 7, y0 + 10, x1, y1, CRM, 2)
    Lx.put(rrect(x0, y0, x1, y0 + 20, 10) & (YY <= y0 + 3), CRM, 6)
    for yy in (y0 + 24, y1 - 30):
        Lx.put(rect(x0, yy, x1, yy + 3), YEL, 4); Lx.put(rect(x0, yy, x1, yy), YEL, 6); Lx.put(rect(x0, yy + 3, x1, yy + 3), YEL, 2)
    Lx.put(rect(x0, y1 - 5, x1, y1), MET, 2); Lx.put(rect(x0, y1 - 5, x1, y1 - 5), MET, 4)
    # 进口：一个黑洞口，挂着胶条
    ex0, ey0, ex1, ey1 = x0, T1 - 44, x0 + 16, T1
    Lx.put(rect(ex0, ey0, ex1 + 8, ey1), DARK, 0)
    Lx.put(rect(ex0, ey0 - 3, ex1 + 10, ey0 - 1), YEL, 3); Lx.put(rect(ex1 + 9, ey0 - 1, ex1 + 10, ey1), YEL, 2)
    strips(Lx, ex0 + 4, ex1 + 8, ey0, ey1 - 2, 5)
    # 两只黑的圆窗（里面什么也看不见）和一排小灯在 anim.py 里闪
    for (wx, wy) in [(x0 + 50, y0 + 58), (x0 + 88, y0 + 58)]:
        Lx.put(disc(wx, wy, 13), MET, 2); Lx.put(ring(wx, wy, 11, 13) & (YY < wy), MET, 4)
        Lx.put(disc(wx, wy, 10), DARK, 0.4 + (XX - wx) / 14)
        Lx.lit(line([(wx - 6, wy - 2), (wx - 2, wy - 6)], 1), (200, 220, 235), .5)
    # 表
    gx, gy = x0 + 100, y0 + 124
    Lx.put(disc(gx, gy, 9), MET, 3); Lx.put(disc(gx, gy, 7), PAP, 4)
    for a in (-150, -90, -30):
        px(Lx, int(gx + 5.5 * math.cos(math.radians(a))), int(gy + 5.5 * math.sin(math.radians(a))), INK)
    # 检修门和铆钉
    Lx.shade(rect(x0 + 40, y0 + 112, x0 + 84, y0 + 112) | rect(x0 + 40, y0 + 112, x0 + 40, y0 + 160) | rect(x0 + 84, y0 + 112, x0 + 84, y0 + 160) | rect(x0 + 40, y0 + 160, x0 + 84, y0 + 160), .84)
    Lx.put(rect(x0 + 78, y0 + 132, x0 + 80, y0 + 140), MET, 3)
    for yy in range(y0 + 34, y1 - 34, 22):
        for xx in (x0 + 11, x1 - 12):
            px(Lx, xx, yy, CRM[2]); px(Lx, xx, yy - 1, CRM[6])
    wear(Lx, rect(x0, y0, x1, y1), 91, .95, 1.0, 9)
    Lx.shade(rect(x0, y0, x1, y1) & (XX > x1 - 26), .93)
    # 烟囱：顶上一根短管，冒汽
    cyl_v(Lx, x0 + 22, y0 - 20, x0 + 33, y0 + 2, CRM, 1); Lx.put(rect(x0 + 20, y0 - 23, x0 + 35, y0 - 20), YEL, 4); Lx.put(rect(x0 + 20, y0 - 23, x0 + 35, y0 - 23), YEL, 6)
    # 箱子右边的管道，通到第三层的出口罩
    cyl_h(L, x1 - 2, T3 - 40, HOOD[0] + 4, T3 - 4, CRM)
    for x in (x1 + 14, x1 + 52):
        cyl_h(L, x, T3 - 42, x + 4, T3 - 2, YEL)
    wear(L, rect(x1, T3 - 40, HOOD[0], T3 - 4), 55, .93, .6, 6)
    L.put(rect(x1 + 34, T3 - 3, x1 + 36, FLOOR), MET, 2)
    # 出口罩
    hx0, hx1 = HOOD
    L.put(rrect(hx0, T3 - 46, hx1, T3 + 4, 6) & (YY <= T3 - 1), CRM, 4.4)
    cyl_v(L, hx0, T3 - 40, hx0 + 5, T3 - 1, CRM)
    L.put(rect(hx0, T3 - 46, hx1, T3 - 43), YEL, 4); L.put(rect(hx0 + 3, T3 - 46, hx1 - 3, T3 - 46), YEL, 6)
    L.put(rect(hx1 - 12, T3 - 40, hx1, T3 - 1), DARK, 0)
    strips(L, hx1 - 11, hx1 + 1, T3 - 40, T3 - 3, 8)
    wear(L, rect(hx0, T3 - 46, hx1, T3), 61, .92, .55, 5)
    # 上膛口的帘子（胶囊从它后面进去）
    cx2, cy2 = 704, T3 - 22
    strips(L, 682, 720, cy2 - 21, T3 - 2, 12)
    L.cut(L.al & ~disc(cx2, cy2, 22) & (XX >= 680) & (YY < T3))
    place.append(dict(件='黑箱', 框=list(BOX), 进口=[ex0, ey0, ex1 + 8, ey1], 烟囱口=[x0 + 27, y0 - 24]))
    place.append(dict(件='出口罩', x0=hx0, x1=hx1))
    return L, Lx


def L_folk():
    L = Layer('folk')
    g = spr(os.path.join(OUT, '占位人物', '值班员_高个驼背.png'))
    L.paste(g, 546, 33)             # 站在走台上，右手落在最后一只胶囊顶上
    return L


def L_clerk():
    L = Layer('clerk')
    c = spr(os.path.join(OUT, '占位人物', '质检员_职员.png'))
    L.paste(c, 500, FLOOR - 56 + 1)
    return L


def L_floor():
    L = Layer('floor')
    L.put(rect(0, FLOOR, W, H), TILE, 3.6 - (YY - FLOOR) / 22 + noise(50, 12) * .5)
    L.put(rect(0, FLOOR, W, FLOOR), TILE, 6); L.put(rect(0, FLOOR + 1, W, FLOOR + 1), TILE, 4)
    L.put(rect(0, FLOOR + 6, W, FLOOR + 7), YEL, 3)
    wear(L, rect(0, FLOOR + 6, W, FLOOR + 7), 9, .8, .2, 7)
    for x in range(-10, W, 48):
        L.shade(line([(x, FLOOR + 9), (x - 14, H)], 1), .9)
    return L


def L_front():
    L = Layer('front')
    # 左下：一车空胶囊的剪影
    L.put(rect(0, 372, 96, H), FG, 1); L.put(rect(0, 372, 96, 373), FG, 3)
    for x in range(4, 90, 18):
        L.put(rrect(x, 352, x + 14, 374, 4), FG, 1.4); L.put(rect(x + 2, 352, x + 12, 353), FG, 3)
    L.put(rect(96, 360, 98, H), FG, 2)
    # 右下：纸箱
    L.put(rect(610, 376, W, H), FG, 1); L.put(rect(610, 376, W, 377), FG, 3)
    L.put(rect(640, 358, 700, 376), FG, 1.5); L.put(rect(640, 358, 700, 359), FG, 3); L.put(rect(668, 359, 670, 376), FG, 0)
    paw(L, 650, 364, FG[3])
    # 中间：排队用的栏杆和绳子（虽然带子上的胶囊哪儿也去不了）
    for x in (300, 392):
        L.put(rect(x, 366, x + 3, H), FG, 1); L.put(rect(x - 2, 364, x + 5, 366), FG, 2); L.put(rect(x - 1, 363, x + 4, 363), FG, 3)
    P = [(303, 370), (325, 380), (347, 384), (369, 380), (392, 370)]
    L.put(curve(P, 2), ramp((.30, .08, 15), (.38, .10, 18)), 0)
    return L


def shadows(back, line_al):
    """带子和胶囊落在后墙上的影子：往右下错开，硬边。"""
    sh = np.zeros_like(line_al)
    sh[5:, 6:] = line_al[:-5, :-6]
    back.shade(sh & ~line_al, .88)


def build():
    """返回 (底下几层, 压在胶囊前面的一层, 黑箱单独一层（它会抖）, 最前面几层, 位置)。会动的东西都在 anim.py 里画。"""
    place = []
    back = L_back()
    lamps(back)
    rack(back)
    hx, hy = board(back)
    flipper(back, hx, hy)
    place.append(dict(件='翻牌人睡的那一格', x=hx, y=hy))
    breech(back)
    supports(back)
    ticket(back)
    line_ = L_line()
    over, boxl = L_over(place)
    folk = L_folk()
    clerk = L_clerk()
    shadows(back, line_.al | over.al | boxl.al)
    for x in (118, 236, 676):
        back.glow(x, 50, (44, 28, 14), (255, 244, 214), (.07, .08, .10))
    floor = L_floor()
    fl_sh = np.zeros((H, W), bool)
    fl_sh[FLOOR + 2:FLOOR + 5, 20:480] = True
    floor.shade(fl_sh, .9)
    front = L_front()
    return [back, floor, folk, line_], over, boxl, [clerk, front], place


if __name__ == '__main__':
    import anim
    anim.main_()
