"""抄自分支 claude/project-thread-3ifxgz 的 云/tools/cat_planet/ng/npc3.py（暖管道线程画的三个男娘站姿，定下来以它为准）。
只把 import 改成这个文件夹里的 ngkit、ngpeople；那条分支合进来以后改成直接 import。原文件的说明：


作者：「其实你这里的占位猫娘画法都比现在的npc要可爱啊，按照你这里的画法修改我们的三个主要npc」（2026-12-25）。
身份、颜色、职业道具照人物线程的小样（tools/cat_planet/boys/，PR 14）；画法照 people.py：
大圆头一格一格写、不描深色边、身子用形状搭再按垫子式打光。只是站姿小样，没有动作。

出图：python3 tools/cat_planet/ng/npc3.py
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngkit import *
import ngpeople as P
from ngpeople import limb, body, q2, SKIN, BLUSH, EARP, LASH, SOCK, SHOE

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'ng' / '_preview'
TW, TH, CX, GY = 96, 84, 48, 80                            # 小画布；中线、脚底
HX, HY = CX - 9, 30                                        # 头的左上角

HEAD = [
    "...h..........h...",
    "..hHh........hHh..",
    "..hPHh......hPHh..",
    ".hHPPHhhhhhhHPPHh.",
    ".hHHHJJJHHHHHHHHh.",
    "hHHJJJHHHHHHHHHHHh",
    "hHJJHHHHHHHHHHHHHh",
    "hHHHHHHHHHHHHHHHHh",
    "hHHHSHHHHSSHHHSHHh",
    "hHHSSSHHSSSSHSSSHh",
    "hHSEEESSSSSSEEESHh",
    "hHSWIISSSSSSWIISHh",
    "hhSIiISSSSSSIiISSh",
    ".hSbbSSSSSSSSbbSh.",
    ".hSSSSSSSmmSSSSSh.",
    "..sSSSSSSSSSSSSs..",
    "...sSSSSSSSSSSs...",
    ".....ssssssss.....",
]
HEAD_LID = HEAD[:10] + [                                   # 半睁着眼，没睡醒
    "hHSSSSSSSSSSSSSSHh",
    "hHEEEESSSSSSEEEEHh",
    "hhSIIWSSSSSSIIWSSh",
    ".hSSSSSSSSSSSSSSh.",
    ".hSSSSSSSmSSSSSSh.",
    "..sSSSSSSSSSSSSs..",
    "...sSSSSSSSSSSs...",
    ".....ssssssss.....",
]

HAIR_LILAC = Mat(.62, .050, 295, lo=-4, hi=3); HAIR_GINGER = Mat(.63, .100, 55, lo=-4, hi=3); HAIR_BLACK = Mat(.33, .028, 280, lo=-3, hi=4)
SKIN_TAN = Mat(.67, .065, 55, lo=-3, hi=2)
EYE_TEAL = Mat(.58, .075, 190, lo=-2, hi=3); EYE_GREEN = Mat(.58, .085, 145, lo=-2, hi=3); EYE_AMBER = Mat(.70, .11, 80, lo=-2, hi=3)
WHITE = Mat(.90, .016, 95, lo=-5, hi=1)
CREAM = Mat(.86, .030, 88, lo=-5, hi=2); TEAL = Mat(.56, .050, 200, lo=-4, hi=3); YEL = Mat(.78, .095, 90, lo=-5, hi=2)
NAVY = Mat(.44, .060, 258, lo=-4, hi=3); RED = Mat(.60, .12, 28, lo=-3, hi=2); LEATHER = Mat(.48, .060, 52, lo=-4, hi=3)
BRASS = Mat(.72, .090, 86, lo=-3, hi=3); STOCK = Mat(.36, .035, 295, lo=-3, hi=3); TROUS = Mat(.48, .025, 255, lo=-4, hi=3)
STEEL = Mat(.66, .020, 240, lo=-4, hi=3); GOGGLE = Mat(.34, .030, 265, lo=-2, hi=3); LENS = Mat(.78, .085, 198, lo=-2, hi=2)
PAPER = Mat(.90, .020, 95, lo=-3, hi=1); INK = Mat(.50, .030, 280, lo=-1, hi=1)


def new():
    return Lay(TW, TH)


def head(c, rows, hair, skin=SKIN, eye=EYE_TEAL):
    a = np.array([list(r) for r in rows])
    leg = dict(h=(hair, -2), H=(hair, 0), J=(hair, 2), P=(EARP, 0), S=(skin, 0), s=(skin, -2), E=(LASH, 0),
               I=(eye, 0), i=(eye, 2), W=(WHITE, 0), b=(BLUSH, 0), m=(BLUSH, -1))
    for ch, (mat, k) in leg.items():
        ys, xs = np.nonzero(a == ch)
        if len(ys): c.put(c.pts(list(zip(xs + HX, ys + HY))), mat, k)


def legs(c, mat, top=65, sock_from=None, sock=SOCK, shoe=SHOE, boot=0):
    for x in (CX - 5, CX + 1):
        m = c.rect(x, top, x + 3, GY - 3); c.put(m, mat, np.where(c.XX == x, 1., np.where(c.XX == x + 3, -1., 0.)))
        if sock_from: c.put(c.rect(x, sock_from, x + 3, GY - 3), sock, np.where(c.XX == x + 3, -2., 0.))
        f = c.rect(x - 1, GY - 2 - boot, x + 3, GY) if x < CX else c.rect(x, GY - 2 - boot, x + 4, GY)
        c.put(f, shoe, np.where(c.YY == GY - 2 - boot, 1., np.where(c.YY == GY, -2., 0.)))


def hand(c, x, y, skin=SKIN, k=0.):
    c.put(c.rect(x, y, x + 2, y + 2), skin, k)


def neck_shadow(c, on):
    c.cast(c.rect(HX, HY + 16, HX + 17, HY + 17), 0, 1, 1., on=on)


# ---------------------------------------------------------------- 发射站职员
def clerk():
    c = new(); H = HAIR_LILAC
    back = c.blob([(CX - 9, 44), (CX + 9, 44), (CX + 9, 54), (CX + 7, 60), (CX - 7, 60), (CX - 9, 54)])   # 披在背后的长发
    c.put(back, H, q2(1.2 * relief(back, 5)) - 2.)
    limb(c, [(CX + 7, 64), (CX + 15, 69), (CX + 18, 62), (CX + 16, 57)], 2, H, -1)                          # 尾巴
    legs(c, STOCK)
    blouse = c.poly([(CX - 6, 47), (CX + 5, 47), (CX + 7, 56), (CX - 8, 56)]); body(c, blouse, CREAM, 1)
    skirt = c.poly([(CX - 7, 56), (CX + 6, 56), (CX + 10, 66), (CX - 11, 66)])
    c.put(skirt, TEAL, q2(1.4 * relief(skirt, 5)) - 1. * ((c.XX.astype(int) - CX) % 5 == 2))               # 褶
    bib = c.rect(CX - 4, 50, CX + 3, 56); c.put(bib, TEAL, np.where(c.XX <= CX - 3, 1., np.where(c.XX >= CX + 3, -1., 0.)))
    c.put(c.rect(CX - 4, 47, CX - 3, 50) | c.rect(CX + 2, 47, CX + 3, 50), TEAL, 0)                         # 背带
    c.put(c.rect(CX - 7, 56, CX + 6, 56), YEL, 0); c.put(c.rect(CX - 11, 65, CX + 10, 65) & skirt, YEL, -1)  # 腰线、裙边
    neck_shadow(c, blouse | bib)
    c.put(c.rect(CX - 2, 47, CX + 1, 47), GOGGLE, 1); c.put(c.pts([(CX - 1, 47), (CX, 47)]), LENS, 1)        # 项圈和青色的坠子
    limb(c, [(CX + 6, 48), (CX + 8, 59)], 3, CREAM, -1); hand(c, CX + 7, 58, k=-1)
    # 垂到胸前的低马尾，黄发绳
    limb(c, [(HX + 1, HY + 12), (HX - 2, HY + 20), (HX - 1, HY + 30), (HX + 1, HY + 34)], 3, H, 0)
    c.put(c.rect(HX - 3, HY + 20, HX, HY + 21), YEL, 0)
    # 夹板抱在身前
    bd = c.rect(CX - 13, 54, CX - 4, 64); c.put(bd, LEATHER, np.where(c.XX == CX - 14, 1., 0.) - 1. * (c.YY == 63))
    c.put(c.rect(CX - 12, 56, CX - 5, 63), PAPER, 0); c.put(c.rect(CX - 10, 54, CX - 7, 55), STEEL, 1)
    c.put(c.rect(CX - 11, 58, CX - 8, 58) | c.rect(CX - 11, 60, CX - 7, 60), INK, 0)
    limb(c, [(CX - 7, 48), (CX - 9, 54), (CX - 6, 60)], 3, CREAM); hand(c, CX - 6, 59)
    head(c, HEAD, H, eye=EYE_TEAL)
    c.put(c.rect(HX, HY + 12, HX + 1, HY + 17), H, -1)                                                    # 马尾从耳后接下来
    # 单片镜：罩在右眼上的一小块青
    x0, y0 = HX + 11, HY + 9
    fr = c.rect(x0, y0, x0 + 5, y0 + 4) & ~c.rect(x0 + 1, y0 + 1, x0 + 4, y0 + 3)
    c.put(fr & ~c.pts([(x0, y0), (x0 + 5, y0), (x0, y0 + 4), (x0 + 5, y0 + 4)]), LENS, -1)
    c.put(c.pts([(x0 + 6, y0 + 2), (x0 + 7, y0 + 2)]), GOGGLE, 2)
    return c


# ---------------------------------------------------------------- 邮差（不肯戴设备）
def postman():
    c = new(); H = HAIR_GINGER
    tail = limb(c, [(CX - 5, 64), (CX - 13, 69), (CX - 17, 63), (CX - 15, 57)], 2, H, 0)                    # 尾巴，一圈圈深色
    c.add(tail & (((c.XX + c.YY).astype(int)) % 4 == 0), -2.)
    pony = c.blob([(HX + 18, HY + 8), (HX + 23, HY + 9), (HX + 25, HY + 15), (HX + 22, HY + 21), (HX + 18, HY + 16)])   # 侧马尾
    c.put(pony, H, q2(1.5 * relief(pony, 3)) - 1.); c.put(c.rect(HX + 17, HY + 9, HX + 18, HY + 11), RED, 0)
    legs(c, SKIN, top=62, sock_from=69)
    c.put(c.rect(CX - 5, 69, CX - 2, 69) | c.rect(CX + 1, 69, CX + 4, 69), YEL, -1)                          # 袜口一道黄
    shorts = c.poly([(CX - 7, 57), (CX + 6, 57), (CX + 7, 64), (CX, 64), (CX - 1, 62), (CX - 2, 64), (CX - 8, 64)]); body(c, shorts, NAVY, 2)
    jacket = c.poly([(CX - 6, 47), (CX + 5, 47), (CX + 7, 58), (CX - 8, 58)]); body(c, jacket, NAVY, 3)
    c.put(c.rect(CX - 8, 57, CX + 7, 58) & jacket, LEATHER, 0); c.put(c.rect(CX - 1, 57, CX, 58), BRASS, 1)  # 皮带
    c.put(c.pts([(CX - 1, 51), (CX - 1, 54)]), BRASS, 1)                                                     # 扣子
    neck_shadow(c, jacket)
    c.put(c.poly([(CX - 3, 47), (CX + 2, 47), (CX, 50), (CX - 1, 50)]), RED, 0)                              # 红领巾
    strap = c.line([(CX - 5, 48), (CX + 7, 60)], 2) & jacket; c.put(strap, LEATHER, -1)                      # 斜挎的邮包
    bag = c.rrect(CX + 5, 58, CX + 15, 67, 1); c.put(bag, LEATHER, q2(1.2 * relief(bag, 3)))
    c.put(c.rect(CX + 5, 58, CX + 15, 61) & bag, LEATHER, 1); c.put(c.rect(CX + 9, 61, CX + 11, 63), BRASS, 1)
    limb(c, [(CX + 6, 48), (CX + 8, 57)], 3, NAVY, -1); hand(c, CX + 7, 56, k=-1)
    limb(c, [(CX - 7, 49), (CX - 12, 48), (CX - 15, 43)], 3, NAVY); hand(c, CX - 16, 41)                     # 举着一封信
    env = c.rect(CX - 23, 35, CX - 15, 41); c.put(env, PAPER, np.where(c.YY == 41, -2., 0.))
    c.put(c.line([(CX - 23, 35), (CX - 19, 38)], 1) | c.line([(CX - 15, 35), (CX - 19, 38)], 1), PAPER, -2)
    c.put(c.rect(CX - 17, 39, CX - 16, 40), RED, 0)
    head(c, HEAD, H, eye=EYE_GREEN)
    # 帽子：扣在两只耳朵中间，帽檐压到刘海上
    dome = c.rrect(HX + 4, HY - 1, HX + 13, HY + 4, 2); c.put(dome, NAVY, q2(1.3 * relief(dome, 3)) + 1.)
    c.put(c.rect(HX + 3, HY + 4, HX + 14, HY + 5), YEL, 0)
    brim = c.rect(HX + 1, HY + 6, HX + 16, HY + 7); c.put(brim, NAVY, np.where(c.YY == HY + 6, 0., -2.))
    c.put(c.rect(HX + 8, HY + 1, HX + 9, HY + 2), BRASS, 1)
    return c


# ---------------------------------------------------------------- 保养工
def mechanic():
    c = new(); H = HAIR_BLACK; SK = SKIN_TAN
    limb(c, [(CX - 5, 64), (CX - 14, 66), (CX - 18, 60), (CX - 17, 55)], 2, H, 1)                            # 尾巴，白尖
    c.put(c.rect(CX - 18, 53, CX - 16, 56), WHITE, -1)
    legs(c, TROUS, shoe=LEATHER, boot=2)
    c.put(c.rect(CX - 5, 70, CX - 2, 71) | c.rect(CX + 1, 70, CX + 4, 71), GOGGLE, 1)                        # 护膝
    c.put(c.pts([(CX - 4, 70), (CX + 2, 70)]), LENS, 0)
    tee = c.poly([(CX - 7, 47), (CX + 6, 47), (CX + 7, 57), (CX - 8, 57)]); body(c, tee, WHITE, 4)
    apron = c.poly([(CX - 4, 49), (CX + 3, 49), (CX + 3, 56), (CX + 6, 56), (CX + 9, 66), (CX - 10, 66), (CX - 7, 56), (CX - 4, 56)])
    c.put(apron, YEL, q2(1.4 * relief(apron, 5)) - 1. * spots(c.XX, c.YY, 6, 5, 9, .62))                     # 围裙上有油渍
    c.put(c.rect(CX - 4, 47, CX - 3, 49) | c.rect(CX + 2, 47, CX + 3, 49), YEL, -1)
    c.put(c.rect(CX - 7, 56, CX + 6, 56), LEATHER, 0)
    pk = c.rect(CX - 3, 59, CX + 2, 63); c.add(pk & ~c.rect(CX - 2, 59, CX + 1, 62), -2.)                    # 口袋
    neck_shadow(c, tee | apron)
    c.put(c.rect(CX - 2, 47, CX + 1, 47), GOGGLE, 1); c.put(c.pts([(CX - 1, 47), (CX, 47)]), LENS, 1)
    # 一只手叉腰，一只手拄着大扳手
    limb(c, [(CX - 8, 48), (CX - 9, 51)], 3, WHITE); limb(c, [(CX - 9, 52), (CX - 12, 56), (CX - 8, 59)], 3, SK); hand(c, CX - 9, 58, SK, -1)
    limb(c, [(CX + 7, 48), (CX + 8, 51)], 3, WHITE, -1); limb(c, [(CX + 8, 52), (CX + 11, 57)], 3, SK, -1)
    sh = c.rect(CX + 12, 46, CX + 13, GY); c.put(sh, STEEL, np.where(c.XX == CX + 12, 1., -1.))
    jaw = (c.rrect(CX + 8, 37, CX + 17, 46, 3) & ~c.rect(CX + 11, 37, CX + 14, 41)); c.put(jaw, STEEL, np.where(c.XX <= CX + 9, 1., np.where(c.XX >= CX + 16, -2., 0.)))
    gl = c.rect(CX + 10, 56, CX + 14, 59); c.put(gl, LEATHER, np.where(c.YY == 56, 1., 0.))                  # 皮手套
    head(c, HEAD_LID, H, skin=SK, eye=EYE_AMBER)
    # 推到额头上的护目镜
    band = c.rect(HX + 1, HY + 5, HX + 16, HY + 7); c.put(band, GOGGLE, np.where(c.YY == HY + 5, 1., 0.))
    for x in (HX + 3, HX + 10):
        c.put(c.rect(x, HY + 4, x + 4, HY + 8), GOGGLE, 1); c.put(c.rect(x + 1, HY + 5, x + 3, HY + 7), LENS, 0); c.put(c.pts([(x + 1, HY + 5)]), LENS, 2)
    return c


def old_placeholder():
    """暖管道里现在的占位小人，对照用。"""
    src = P.stand('ash', 'teal', 'dark', arms='down', head='front', seed=7, ticket=False)
    c = new(); P.paste(c, src, CX, GY); return c


def sheet(scale=6):
    bg = (172, 190, 182)
    items = [('发射站职员', clerk()), ('邮差', postman()), ('保养工', mechanic()), ('现在的占位小人', old_placeholder())]
    gap = TW + 6
    im = Image.new('RGB', (gap * len(items) + 6, TH + 22), bg)
    f = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 12)
    d = ImageDraw.Draw(im); d.fontmode = '1'
    for i, (name, c) in enumerate(items):
        a = Image.fromarray(c.render())
        im.paste(a, (6 + i * gap, 0), a)
        w = d.textlength(name, font=f); d.text((6 + i * gap + TW / 2 - w / 2, TH + 4), name, (70, 78, 84), font=f)
        if i == 3: d.line([(6 + i * gap - 4, 8), (6 + i * gap - 4, TH + 16)], fill=(150, 168, 160))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST), items


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    im, items = sheet(6); im.save(OUT / '三个男娘_暖管道画法_6倍.png')
    for name, c in items[:3]:
        Image.fromarray(c.render()).save(OUT / f'男娘_{name}.png')
    print('ok', im.size)
