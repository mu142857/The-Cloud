"""天线林的保安：怕高，整个人盘在桅杆上不肯松手（占位造型，等人物线程定体格再换）。

    python3 tools/cat_planet/tx/guard.py        → /tmp/guard_6x.png（只为了放大检查）

画法用 furkit.py（从女性居民那条任务抄来的，见那个文件头）。朝右，身子在柱子左边，脸贴在柱子上，
近的那条胳膊和腿从柱子前面绕过去，远的那只手和脚从柱子右边露出指头和脚趾。
帧 FW×FH，柱子的中线在 PX，木板面在 FLOOR。柱子不在这里画，场景里先画柱子再把这一帧盖上去。
"""
import os, sys, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furkit import Fig, fur_ramp, ramp

FW, FH, PX, FLOOR = 132, 112, 92, 100


def palette(f):
    f.ramp('fur', fur_ramp(.60, .035, 262))
    f.ramp('dark', fur_ramp(.46, .04, 268))
    f.ramp('pale', fur_ramp(.88, .02, 90, cool=300))
    f.ramp('cloth', fur_ramp(.76, .105, 88, cool=40))                 # 旧了的明黄背心
    f.ramp('cap', fur_ramp(.50, .05, 255, cool=290))
    f.ramp('ink', ramp((.22, .04, 300), (.30, .05, 300), (.40, .05, 290)))
    f.ramp('pink', ramp((.52, .09, 15), (.66, .10, 18), (.76, .09, 22)))
    f.ramp('tech', ramp((.42, .07, 215), (.58, .10, 205), (.76, .11, 195), (.90, .07, 190)))
    f.ramp('bone', ramp((.70, .03, 80), (.84, .03, 88), (.94, .02, 95)))
    f.ramp('metal', ramp((.36, .03, 270), (.50, .03, 260), (.68, .03, 250), (.84, .02, 240)))


def build():
    f = Fig(FW, FH); palette(f)
    P = lambda x, y: (PX + x, FLOOR - y)
    # 尾巴：吓得炸成一根瓶刷，直直地往后上方翘
    f.cap(P(-44, 12), P(-58, 20), 4, 5.5, 'fur', 'tail', -14, -14)
    f.cap(P(-58, 20), P(-72, 38), 5.5, 7, 'fur', 'tail', -14, -14)
    f.cap(P(-72, 38), P(-76, 54), 7, 4, 'fur', 'tail', -14, -14)
    # 远的那只手和脚：从柱子右边绕回来，只露指头
    for i in range(3):
        f.cap(P(9, 37 - i * 4.2), P(3, 36 - i * 4.2), 2.4, 2.1, 'fur', 'far_f', 2, 3, 1, flow=(-1, 0))
    for i in range(3):
        f.ell(P(11, 15 - i * 4.4), 2.7, 2.5, 0, 'fur', 'far_toe', 2, 1, flow=(1, .2))
    f.ell(P(8, 11), 5, 7.5, 0, 'fur', 'far_foot', 0, .7, flow=(1, .3))
    # 躯干：坐在板上，整个人往柱子上贴，背是拱的
    f.ell(P(-30, 15), 21, 14, 0, 'fur', 'pelvis', 0, .7)
    f.ell(P(-29, 32), 22, 17, 8, 'fur', 'belly', 3, .7)
    f.ell(P(-27, 51), 23, 17, 16, 'fur', 'chest', 5, .6)
    f.cap(P(-38, 60), P(-14, 63), 10, 8, 'fur', 'trap', 4, 6, .8, flow=(-.6, .8))
    # 近的腿：大腿从柱子前面横过去，小腿勾住柱子
    f.cap(P(-28, 15), P(1, 21), 13, 9.5, 'fur', 'leg', 6, 12)
    f.cap(P(1, 21), P(9, 5), 9.5, 6.5, 'fur', 'leg', 12, 10)
    f.ell(P(12, 4), 8.5, 4.6, 0, 'fur', 'leg_foot', 13, .8, flow=(1, .3))
    for i in range(3):
        f.ell(P(19 - i * 4.4, 2.4), 2.7, 2.6, 0, 'fur', 'leg_toe', 16 - i * .3, 1, flow=(1, .3))
    # 头：脸颊压在柱子上，压扁了
    hx, hy = -13, 73
    f.poly([P(hx - 12, hy + 8), P(hx - 27, hy + 9), P(hx - 14, hy + 1)], 'fur', 'ear', 9, bulge=2.5, flow=(-1, 0))      # 飞机耳，往两边压平
    f.poly([P(hx - 14, hy + 7), P(hx - 23, hy + 8), P(hx - 15, hy + 3)], 'pink', 'ear_in', 10, flow=(-1, 0))
    f.poly([P(hx + 6, hy + 10), P(hx + 2, hy + 20), P(hx + 14, hy + 9)], 'fur', 'ear2', 9, bulge=2.5, flow=(0, -1))
    f.ell(P(hx, hy), 17, 14, 0, 'fur', 'head', 12, 1.15)
    f.ell(P(hx - 13, hy - 7), 6, 7, 20, 'fur', 'cheek', 15, .8, flow=(-.6, 1))
    f.ell(P(hx + 13, hy - 6), 6.5, 8, 0, 'fur', 'cheek', 16, .8, flow=(.3, 1))                    # 被柱子挤出来的那团脸
    f.ell(P(hx + 1, hy - 7), 15, 8.5, 0, 'fur', 'jaw', 20, .75)
    f.ell(P(hx + 4, hy - 6), 7.5, 5.5, 0, 'pale', 'muzzle', 27, .7)
    # 帽子：保安的小帽，歪在两只耳朵中间
    f.ell(P(hx - 3, hy + 14), 11, 5, -8, 'cap', 'cap', 26, .8)
    f.poly([P(hx + 4, hy + 11), P(hx + 15, hy + 9), P(hx + 14, hy + 12), P(hx + 5, hy + 14)], 'cap', 'brim', 27)
    # 近的胳膊：肩、上臂往前伸，小臂从柱子前面绕过去，爪子抠在柱子右边
    sh, el, wr = (-33, 56), (-6, 41), (8, 50)
    f.cap(P(sh[0], sh[1] - 2), P(*el), 9, 8.5, 'fur', 'arm', 14, 17)
    f.ell(P(-20, 48), 11, 8, -30, 'fur', 'arm', 16.5, .75, flow=(.4, 1))
    f.ell(P(*sh), 12.5, 12, 0, 'fur', 'arm', 16, .8, flow=(-.45, .9))
    f.cap(P(*el), P(*wr), 8.5, 7.5, 'fur', 'forearm', 17, 19)
    f.ell(P(10, 53), 7.5, 6.5, 0, 'fur', 'hand', 19, .8)
    for i in range(4):
        f.cap(P(14, 58.5 - i * 3.9), P(7.5, 59.5 - i * 3.9), 2.4, 2.1, 'fur', 'hand_f', 21, 22, 1, flow=(-1, 0))
    # 背心：胸口到肚子一圈
    vest = f.mask('chest', 'belly', 'trap') & (f.Y > FLOOR - 66) & (f.Y < FLOOR - 24)
    f.paint(vest, 'cloth')
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=2)
    detail(f, P, hx, hy)
    f.tufts(('tail',), every=4, length=(2, 4), seed=5)
    f.tufts(('arm', 'forearm', 'cheek', 'jaw'), seed=3)
    return f


def detail(f, P, hx, hy):
    I = lambda x, y: (int(round(PX + x)), int(round(FLOOR - y)))
    hm = f.mask('head', 'cheek', 'jaw') & (f.Y < FLOOR - hy + 8)
    f.lv[hm] = np.maximum(f.lv[hm], 2)
    # 眼睛死死闭着：两个尖朝里的「> <」，眼角挤出一滴泪
    for ex, sd in ((-9, 1), (5, -1)):
        x, y = I(hx + ex, hy + 2)
        f.px([(x, y - 2), (x + sd, y - 1), (x + 2 * sd, y), (x + sd, y + 1), (x, y + 2)], 'ink', 0)
        f.px([(x - sd, y - 3), (x - sd, y + 3)], 'fur', 1)
    x, y = I(hx - 12, hy - 2)
    f.px([(x, y), (x, y + 1), (x - 1, y + 1)], 'tech', 3)
    # 眉头拧着的三道纹
    for d in (-3, -1, 1):
        x, y = I(hx - 2 + d, hy + 7); f.px([(x, y), (x, y + 1)], 'fur', 2)
    # 鼻子，咬紧的牙：一排小方牙
    nx, ny = I(hx + 4, hy - 3)
    f.px([(nx - 1, ny), (nx, ny), (nx + 1, ny), (nx, ny + 1)], 'pink', 1); f.px([(nx - 1, ny)], 'pink', 2)
    my = ny + 3
    for d in range(-5, 6):
        f.px([(nx + d, my), (nx + d, my + 1)], 'bone', 2)
        f.px([(nx + d, my - 1), (nx + d, my + 2)], 'ink', 1)
    for d in (-4, -2, 0, 2, 4):
        f.px([(nx + d, my), (nx + d, my + 1)], 'ink', 2)
    f.px([(nx - 6, my), (nx - 6, my + 1), (nx + 6, my), (nx + 6, my + 1)], 'ink', 1)
    f.line((nx - 9, my - 3), (nx - 15, my - 5), 'pale', 4); f.line((nx - 9, my), (nx - 15, my + 1), 'pale', 4)       # 胡子只剩左边的，右边压在柱子上
    # 爪子：每根指头尖上一点，抠进麻绳里
    for tag in ('hand_f', 'far_f'):
        m = f.mask(tag); ys, xs = np.nonzero(m)
        for y in sorted(set(ys)):
            k = ys == y
            if (m[y - 1:y + 2, xs[k].min()].sum() >= 2) and (y % 4 == (ys.min() + 1) % 4):
                f.px([(xs[k].min(), y)], 'bone', 2)
        for y in range(ys.min(), ys.max()):                       # 指缝
            if (y - ys.min()) % 4 == 3:
                f.lv[y, :][m[y, :]] = np.maximum(f.lv[y, :][m[y, :]] - 1, 0)
    # 背心：反光条、胸牌、下摆一道暗边
    v = f.mat == f.R('cloth')
    ys, xs = np.nonzero(v)
    band = v & (np.abs(f.Y - (FLOOR - 40) - (f.X - PX + 30) * .22) < 1.6)
    f.recolor(band, 'bone'); f.lv[band] = 2
    hem = v & ~np.roll(v, -1, 0); f.lv[hem] = np.maximum(f.lv[hem] - 2, 0)
    top = v & ~np.roll(v, 1, 0); f.lv[top] = np.maximum(f.lv[top] - 1, 0)
    bx, by = I(-46, 50)
    f.px([(bx + i, by + j) for i in range(5) for j in range(4)], 'metal', 3)
    f.px([(bx + 1, by + 1), (bx + 2, by + 1), (bx + 3, by + 1)], 'tech', 2); f.px([(bx + 1, by + 2), (bx + 2, by + 2)], 'ink', 2)
    # 帽徽，帽檐底下一道影
    cx, cy = I(hx + 2, hy + 14); f.px([(cx, cy), (cx + 1, cy), (cx, cy + 1), (cx + 1, cy + 1)], 'cloth', 4)
    # 项圈的一角：下巴底下露一截，青灯在闪
    x, y = I(hx - 2, hy - 15)
    for d in range(-7, 6):
        if f.mat[y + (abs(d) > 4), x + d] >= 0: f.px([(x + d, y + (abs(d) > 4))], 'metal', 2 if d < 0 else 1)
    f.px([(x - 1, y), (x, y)], 'tech', 3)


if __name__ == '__main__':
    f = build(); im = f.rgba()
    bg = Image.new('RGBA', im.size, (226, 190, 170, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(bg); d.rectangle((PX - 6, 0, PX + 6, FH), fill=(190, 160, 120, 255)); d.rectangle((0, FLOOR + 1, FW, FLOOR + 6), fill=(215, 200, 170, 255))
    bg.alpha_composite(im); bg.resize((FW * 6, FH * 6), Image.NEAREST).save('/tmp/guard_6x.png')
