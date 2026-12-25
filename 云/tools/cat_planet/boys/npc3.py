"""三个主要 NPC（职员、邮差、保养工），照暖管道里占位猫娘的画法画（作者 12-25：
「其实你这里的占位猫娘画法都比现在的npc要可爱啊，按照你这里的画法修改我们的三个主要npc」）。
大头、闭着的弯眼睛、小嘴、整块头发、衣服是大块颜色。身份、颜色、职业道具沿用前几轮。
用法：python3 npc3.py 输出目录 字体
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ngkit import Mat
from ngpeople import (new, stamp, limb, body, HEADS, HAIRS, CLOTH, LEGS, SKIN, SOCK, SHOE, TICKET, stand)

LILAC = Mat(.64, .050, 292, lo=-4, hi=3)                 # 职员的头发
SLATE = Mat(.42, .035, 255, lo=-2, hi=2)
CYAN = Mat(.82, .100, 195, lo=-2, hi=2)
RED = Mat(.58, .130, 25, lo=-2, hi=2)
METAL = Mat(.68, .020, 250, lo=-3, hi=3)
DRESS = Mat(.50, .045, 212, lo=-4, hi=4)                 # 职员的背带裙
YEL, NAVY, CREAM = CLOTH['yellow'], CLOTH['navy'], CLOTH['cream']
BROWN = SHOE


def base(c, hair, cloth, legs, seed, pads=False, tail='l'):
    """身子、腿、胳膊。头和头上的东西由各人自己放。返回衣服的掩码。"""
    limb(c, [(23, 49), (19, 55), (22, 62)] if tail == 'l' else [(49, 49), (53, 55), (50, 62)], 2, hair, -1)   # 尾巴放在不拿东西的那边
    for x in (31, 37):
        m = c.rect(x, 56, x + 3, 67); c.put(m, legs, np.where(c.XX == x, 1., np.where(c.XX == x + 3, -1., 0.)))
        if legs is not SOCK: c.put(c.rect(x, 63, x + 3, 67), SOCK, np.where(c.XX == x + 3, -2., 0.))
        if pads: c.put(c.rect(x, 59, x + 3, 61), SLATE, np.where(c.YY == 59, 1., 0.))
        f = c.rect(x - 1, 68, x + 4, 70); c.put(f, SHOE, np.where(c.YY == 68, 1., np.where(c.YY == 70, -2., 0.)))
    t = c.poly([(30, 39), (41, 39), (43, 46), (44, 57), (27, 57), (28, 46)])
    body(c, t, cloth, seed)
    c.add(c.rect(27, 56, 44, 57) & t, -2.)
    return t


def arm(c, side, how, sleeve):
    x, d = (26, -1) if side == 'l' else (43, 1)
    k = -1 if d > 0 else 0
    if how == 'down':
        limb(c, [(x + 1, 41), (x + 1 + d, 53)], 3, sleeve, k); c.put(c.rect(x + d, 51, x + d + 2, 54), SKIN, k)
    elif how == 'up':
        limb(c, [(43, 41), (46, 33), (45, 25)], 3, sleeve, -1); c.put(c.rect(44, 22, 46, 25), SKIN, 0)


def head(c, hair, t):
    stamp(c, HEADS['front'], 27, 24, hair)
    c.cast(c.rect(27, 40, 44, 41), 0, 1, 1., on=t)


def clerk():
    c = new(); H = LILAC
    limb(c, [(29, 36), (26, 44), (27, 52)], 4, H, -1)                       # 身后的长发，两绺
    limb(c, [(43, 36), (45, 43), (44, 50)], 4, H, -2)
    t = base(c, H, DRESS, LEGS['dark'], 3)
    c.put(c.rect(27, 55, 44, 56) & t, YEL, 0); c.add(c.rect(27, 56, 44, 56) & t, -1.)     # 裙边一道黄
    c.put(c.poly([(32, 41), (39, 41), (36, 46), (35, 46)]), CREAM, 0)       # 白衬衫的领子
    c.put(c.rect(33, 42, 38, 42), SLATE, 0); c.put(c.rect(35, 42, 36, 42), CYAN, 1)        # 项圈和它的灯
    arm(c, 'l', 'down', CREAM)
    b = c.rect(42, 44, 50, 55); c.put(b, BROWN, np.where((c.XX == 42) | (c.YY == 44), 1., -1.))   # 记录板
    c.put(c.rect(43, 45, 49, 54), TICKET, 0)
    for y in (47, 49, 51): c.put(c.rect(44, y, 47 if y != 49 else 46, y), SLATE, 1)
    c.put(c.rect(45, 43, 47, 44), METAL, 0)
    arm(c, 'r', 'down', CREAM)
    head(c, H, t)
    c.tint(c.rect(38, 32, 43, 36), (150, 226, 226), .30)                    # 单片目镜
    c.tint(c.rect(38, 32, 43, 32) | c.rect(38, 32, 38, 36), (228, 251, 250), .35)
    c.put(c.rect(44, 33, 45, 35), SLATE, 0); c.put(c.rect(45, 34, 45, 34), CYAN, 1)
    return c


def postman():
    c = new(); H = HAIRS['ginger']
    limb(c, [(28, 35), (22, 37), (23, 45)], 3, H, -1)                       # 马尾
    c.put(c.rect(25, 35, 26, 36), RED, 0)
    t = base(c, H, NAVY, SOCK, 5, tail='r')
    c.put(c.rect(27, 55, 44, 56) & t, YEL, 0); c.add(c.rect(27, 56, 44, 56) & t, -1.)
    for y in (45, 49): c.put(c.rect(35, y, 36, y), YEL, 1)                  # 两粒扣子
    c.put(c.rect(33, 42, 38, 42), RED, 0); c.put(c.rect(35, 42, 36, 43), YEL, 1)           # 旧铃铛，不戴项圈
    s = c.line([(40, 41), (30, 53)], 2) & t; c.put(s, BROWN, 0)             # 挎包带
    bag = c.rect(24, 50, 33, 57); c.put(bag, BROWN, np.where(c.YY == 50, 2., np.where((c.YY == 57) | (c.XX == 33), -1., 1.)))
    c.put(c.rect(24, 53, 33, 53), BROWN, -1); c.put(c.rect(28, 54, 29, 55), YEL, 0)
    c.put(c.rect(27, 48, 30, 49), TICKET, 0)                                # 露出来的一封信
    arm(c, 'l', 'down', NAVY)
    arm(c, 'r', 'up', NAVY)
    c.put(c.rect(44, 26, 46, 26), YEL, 0)                                   # 袖口
    L = c.rect(42, 15, 50, 21); c.put(L, TICKET, np.where(c.YY == 21, -1., 0.))          # 举着的信
    c.put(c.rect(47, 16, 48, 17), RED, 0); c.put(c.rect(43, 18, 46, 18), SLATE, 1)
    head(c, H, t)
    c.put(c.poly([(31, 27), (40, 27), (42, 31), (29, 31)]), NAVY, np.where(c.YY <= 28, 2., 1.))   # 帽子卡在两只耳朵中间
    c.put(c.rect(29, 31, 42, 31), YEL, 0)
    c.put(c.rect(28, 32, 44, 32), NAVY, -1)
    return c


def worker():
    c = new(); H = HAIRS['ink']
    t = base(c, H, YEL, LEGS['dark'], 7, pads=True)
    c.put(c.rect(30, 39, 41, 42) & t, CREAM, 0)                             # 里面的白 T 恤，露出肩
    for x in (31, 39): c.put(c.rect(x, 39, x + 1, 43), YEL, -1)             # 两条背带
    c.put(c.rect(33, 42, 38, 42), SLATE, 0); c.put(c.rect(35, 42, 36, 42), CYAN, 1)
    c.put(c.rect(33, 47, 38, 50), YEL, -1); c.put(c.rect(34, 48, 37, 50), YEL, 1)          # 胸前的口袋
    c.put(c.rect(27, 52, 44, 52) & t, BROWN, 0)                             # 工具腰带
    arm(c, 'l', 'down', CREAM)
    for m, k in ((c.rect(46, 41, 47, 69), 0.), (c.rect(44, 35, 45, 40), 1.), (c.rect(48, 35, 49, 40), -1.), (c.rect(44, 40, 49, 41), 0.)):
        c.put(m, METAL, k)                                                  # 大扳手，杵在地上
    c.add(c.rect(47, 41, 47, 69), -2.)
    arm(c, 'r', 'down', CREAM)
    c.put(c.rect(44, 51, 47, 54), BROWN, 1)                                 # 手套攥着扳手
    c.put(c.rect(24, 51, 27, 54), BROWN, 1)
    head(c, H, t)
    c.put(c.rect(28, 29, 43, 31), SLATE, np.where(c.YY == 29, 1., 0.))      # 护目镜推在额头上
    for x in (30, 37): c.put(c.rect(x, 29, x + 4, 31), CYAN, np.where((c.YY == 29) | (c.XX == x), 1., -1.))
    c.put(c.pts([(35, 32), (36, 32), (36, 33)]), TICKET, 0)                 # 一撮白毛
    c.put(c.rect(30, 37, 31, 37), TICKET, 0)                                # 创可贴
    return c


WHO = [('发射站职员', clerk), ('邮差', postman), ('保养工', worker)]

if __name__ == '__main__':
    out, font = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    K, BG = 6, (176, 196, 190, 255)
    ims = [Image.fromarray(f().render()) for _, f in WHO] + [Image.fromarray(stand().render())]
    names = [n for n, _ in WHO] + ['暖管道的占位（对照）']
    s = Image.new('RGBA', (56 * 4, 64), BG)
    for i, im in enumerate(ims):
        s.alpha_composite(im.crop((8, 10, 64, 72)), (56 * i, 0))
    s = s.resize((s.width * K, s.height * K), Image.NEAREST)
    big = Image.new('RGBA', (s.width, s.height + 40), BG); big.alpha_composite(s)
    d = ImageDraw.Draw(big); f = ImageFont.truetype(font, 24)
    for i, n in enumerate(names): d.text(((56 * i + 28) * K, s.height + 4), n, (50, 60, 70), font=f, anchor='ma')
    big.save(os.path.join(out, '三个人_新画法_6倍.png'))
    for (n, _), im in zip(WHO, ims): im.save(os.path.join(out, f'新画法_{n}.png'))
