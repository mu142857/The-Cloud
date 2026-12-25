"""三个男娘的待机动画（站姿用暖管道线程那一版，ngnpc3.py）。

一个人拆成几层分别画（尾巴、腿、身子、耳朵、头），每帧只挪层：
身子随呼吸落一格，耳朵和尾巴晚两帧跟上，偶尔眨眼、抖一下耳朵；
每人一个小动作：职员打瞌睡点头再惊醒，邮差甩甩信，保养工挠头。
48 帧一个循环，125 毫秒一帧。

出图：python3 tools/cat_planet/boys/idle3.py <输出文件夹> [检查用的脸部放大图]
"""
import os, sys, math
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ngnpc3 as N
from ngnpc3 import *          # 画布、材质、head()、legs()、hand()、limb()、body()……

NF, MS, K, BG = 48, 125, 6, (172, 190, 182, 255)
EARS = HEAD[:3] + ['.' * 18] * 15
NOEAR = lambda rows: ['.' * 18] * 3 + rows[3:]
SHUT = HEAD[:10] + ["hHSSSSSSSSSSSSSSHh", "hHEEEESSSSSSEEEEHh", "hhSSSSSSSSSSSSSSSh"] + HEAD[13:]   # 闭眼：一道睫毛
WIDE = HEAD[:9] + ["hHSEEEHHSSSSHEEEHh", "hHSWIISSSSSSWIISHh", "hHSWIISSSSSSWIISHh", "hhSIiISSSSSSIiISSh"] + HEAD[13:]  # 吓醒：眼睛高一格
FACE = dict(open=HEAD, shut=SHUT, wide=WIDE, lid=HEAD_LID)


def img(c):
    return Image.fromarray(c.render())


def sheared(im, sw):
    """尾巴：越靠尖上的行横着挪得越多，花纹跟着走。"""
    a = np.array(im); o = np.zeros_like(a)
    for y in range(a.shape[0]):
        d = int(round(sw * min(1., max(0., (66 - y) / 8.))))
        o[y] = np.roll(a[y], d, axis=0)
    return Image.fromarray(o)


# ---------------------------------------------------------------- 发射站职员
def clerk(P):
    H = HAIR_LILAC; L = {}
    c = new(); limb(c, [(CX + 7, 64), (CX + 15, 69), (CX + 18, 62), (CX + 16, 57)], 2, H, -1); L['tail'] = c
    c = new(); legs(c, STOCK); L['legs'] = c
    c = new()
    back = c.blob([(CX - 9, 44), (CX + 9, 44), (CX + 9, 54), (CX + 7, 60), (CX - 7, 60), (CX - 9, 54)])
    c.put(back, H, q2(1.2 * relief(back, 5)) - 2.)
    blouse = c.poly([(CX - 6, 47), (CX + 5, 47), (CX + 7, 56), (CX - 8, 56)]); body(c, blouse, CREAM, 1)
    skirt = c.poly([(CX - 7, 56), (CX + 6, 56), (CX + 10, 66), (CX - 11, 66)])
    c.put(skirt, TEAL, q2(1.4 * relief(skirt, 5)) - 1. * ((c.XX.astype(int) - CX) % 5 == 2))
    bib = c.rect(CX - 4, 50, CX + 3, 56); c.put(bib, TEAL, np.where(c.XX <= CX - 3, 1., np.where(c.XX >= CX + 3, -1., 0.)))
    c.put(c.rect(CX - 4, 47, CX - 3, 50) | c.rect(CX + 2, 47, CX + 3, 50), TEAL, 0)
    c.put(c.rect(CX - 7, 56, CX + 6, 56), YEL, 0); c.put(c.rect(CX - 11, 65, CX + 10, 65) & skirt, YEL, -1)
    neck_shadow(c, blouse | bib)
    c.put(c.rect(CX - 2, 47, CX + 1, 47), GOGGLE, 1); c.put(c.pts([(CX - 1, 47), (CX, 47)]), LENS, 1)
    limb(c, [(CX + 6, 48), (CX + 8, 59)], 3, CREAM, -1); hand(c, CX + 7, 58, k=-1)
    limb(c, [(HX + 1, HY + 12), (HX - 2, HY + 20), (HX - 1, HY + 30), (HX + 1, HY + 34)], 3, H, 0)
    c.put(c.rect(HX - 3, HY + 20, HX, HY + 21), YEL, 0)
    bd = c.rect(CX - 13, 54, CX - 4, 64); c.put(bd, LEATHER, np.where(c.XX == CX - 14, 1., 0.) - 1. * (c.YY == 63))
    c.put(c.rect(CX - 12, 56, CX - 5, 63), PAPER, 0); c.put(c.rect(CX - 10, 54, CX - 7, 55), STEEL, 1)
    c.put(c.rect(CX - 11, 58, CX - 8, 58) | c.rect(CX - 11, 60, CX - 7, 60), INK, 0)
    limb(c, [(CX - 7, 48), (CX - 9, 54), (CX - 6, 60)], 3, CREAM); hand(c, CX - 6, 59)
    L['body'] = c
    c = new(); head(c, EARS, H); L['ears'] = c
    c = new(); head(c, NOEAR(FACE[P['face']]), H, eye=EYE_TEAL)
    c.put(c.rect(HX, HY + 12, HX + 1, HY + 17), H, -1)
    x0, y0 = HX + 11, HY + 9
    fr = c.rect(x0, y0, x0 + 5, y0 + 4) & ~c.rect(x0 + 1, y0 + 1, x0 + 4, y0 + 3)
    c.put(fr & ~c.pts([(x0, y0), (x0 + 5, y0), (x0, y0 + 4), (x0 + 5, y0 + 4)]), LENS, -1)
    c.put(c.pts([(x0 + 6, y0 + 2), (x0 + 7, y0 + 2)]), GOGGLE, 2)
    L['head'] = c
    return L, ['tail', 'legs', 'body', 'ears', 'head']


# ---------------------------------------------------------------- 邮差
def postman(P):
    H = HAIR_GINGER; L = {}; w, u = P.get('wave', (0, 0))
    c = new(); t = limb(c, [(CX - 5, 64), (CX - 13, 69), (CX - 17, 63), (CX - 15, 57)], 2, H, 0)
    c.add(t & (((c.XX + c.YY).astype(int)) % 4 == 0), -2.); L['tail'] = c
    c = new()
    pony = c.blob([(HX + 18, HY + 8), (HX + 23, HY + 9), (HX + 25, HY + 15), (HX + 22, HY + 21), (HX + 18, HY + 16)])
    c.put(pony, H, q2(1.5 * relief(pony, 3)) - 1.); c.put(c.rect(HX + 17, HY + 9, HX + 18, HY + 11), RED, 0); L['pony'] = c
    c = new(); legs(c, SKIN, top=62, sock_from=69)
    c.put(c.rect(CX - 5, 69, CX - 2, 69) | c.rect(CX + 1, 69, CX + 4, 69), YEL, -1); L['legs'] = c
    c = new()
    shorts = c.poly([(CX - 7, 57), (CX + 6, 57), (CX + 7, 64), (CX, 64), (CX - 1, 62), (CX - 2, 64), (CX - 8, 64)]); body(c, shorts, NAVY, 2)
    jacket = c.poly([(CX - 6, 47), (CX + 5, 47), (CX + 7, 58), (CX - 8, 58)]); body(c, jacket, NAVY, 3)
    c.put(c.rect(CX - 8, 57, CX + 7, 58) & jacket, LEATHER, 0); c.put(c.rect(CX - 1, 57, CX, 58), BRASS, 1)
    c.put(c.pts([(CX - 1, 51), (CX - 1, 54)]), BRASS, 1)
    neck_shadow(c, jacket)
    c.put(c.poly([(CX - 3, 47), (CX + 2, 47), (CX, 50), (CX - 1, 50)]), RED, 0)
    strap = c.line([(CX - 5, 48), (CX + 7, 60)], 2) & jacket; c.put(strap, LEATHER, -1)
    bag = c.rrect(CX + 5, 58, CX + 15, 67, 1); c.put(bag, LEATHER, q2(1.2 * relief(bag, 3)))
    c.put(c.rect(CX + 5, 58, CX + 15, 61) & bag, LEATHER, 1); c.put(c.rect(CX + 9, 61, CX + 11, 63), BRASS, 1)
    limb(c, [(CX + 6, 48), (CX + 8, 57)], 3, NAVY, -1); hand(c, CX + 7, 56, k=-1)
    limb(c, [(CX - 7, 49), (CX - 12, 48), (CX - 15 + w, 43 + u)], 3, NAVY); hand(c, CX - 16 + w, 41 + u)   # 举信的手：甩的时候小臂带着信动
    ex, ey = CX - 23 + w * 2, 35 + u
    env = c.rect(ex, ey, ex + 8, ey + 6); c.put(env, PAPER, np.where(c.YY == ey + 6, -2., 0.))
    c.put(c.line([(ex, ey), (ex + 4, ey + 3)], 1) | c.line([(ex + 8, ey), (ex + 4, ey + 3)], 1), PAPER, -2)
    c.put(c.rect(ex + 6, ey + 4, ex + 7, ey + 5), RED, 0)
    L['body'] = c
    c = new(); head(c, EARS, H); L['ears'] = c
    c = new(); head(c, NOEAR(FACE[P['face']]), H, eye=EYE_GREEN)
    dome = c.rrect(HX + 4, HY - 1, HX + 13, HY + 4, 2); c.put(dome, NAVY, q2(1.3 * relief(dome, 3)) + 1.)
    c.put(c.rect(HX + 3, HY + 4, HX + 14, HY + 5), YEL, 0)
    brim = c.rect(HX + 1, HY + 6, HX + 16, HY + 7); c.put(brim, NAVY, np.where(c.YY == HY + 6, 0., -2.))
    c.put(c.rect(HX + 8, HY + 1, HX + 9, HY + 2), BRASS, 1)
    L['head'] = c
    return L, ['tail', 'pony', 'legs', 'body', 'ears', 'head']


# ---------------------------------------------------------------- 保养工
def mechanic(P):
    H = HAIR_BLACK; SK = SKIN_TAN; L = {}; s = P.get('scratch')
    c = new(); limb(c, [(CX - 5, 64), (CX - 14, 66), (CX - 18, 60), (CX - 17, 55)], 2, H, 1)
    c.put(c.rect(CX - 18, 53, CX - 16, 56), WHITE, -1); L['tail'] = c
    c = new(); legs(c, TROUS, shoe=LEATHER, boot=2)
    c.put(c.rect(CX - 5, 70, CX - 2, 71) | c.rect(CX + 1, 70, CX + 4, 71), GOGGLE, 1)
    c.put(c.pts([(CX - 4, 70), (CX + 2, 70)]), LENS, 0); L['legs'] = c
    c = new()
    tee = c.poly([(CX - 7, 47), (CX + 6, 47), (CX + 7, 57), (CX - 8, 57)]); body(c, tee, WHITE, 4)
    apron = c.poly([(CX - 4, 49), (CX + 3, 49), (CX + 3, 56), (CX + 6, 56), (CX + 9, 66), (CX - 10, 66), (CX - 7, 56), (CX - 4, 56)])
    c.put(apron, YEL, q2(1.4 * relief(apron, 5)) - 1. * spots(c.XX, c.YY, 6, 5, 9, .62))
    c.put(c.rect(CX - 4, 47, CX - 3, 49) | c.rect(CX + 2, 47, CX + 3, 49), YEL, -1)
    c.put(c.rect(CX - 7, 56, CX + 6, 56), LEATHER, 0)
    pk = c.rect(CX - 3, 59, CX + 2, 63); c.add(pk & ~c.rect(CX - 2, 59, CX + 1, 62), -2.)
    neck_shadow(c, tee | apron)
    c.put(c.rect(CX - 2, 47, CX + 1, 47), GOGGLE, 1); c.put(c.pts([(CX - 1, 47), (CX, 47)]), LENS, 1)
    if s is None:                                                            # 叉腰
        limb(c, [(CX - 8, 48), (CX - 9, 51)], 3, WHITE); limb(c, [(CX - 9, 52), (CX - 12, 56), (CX - 8, 59)], 3, SK); hand(c, CX - 9, 58, SK, -1)
    limb(c, [(CX + 7, 48), (CX + 8, 51)], 3, WHITE, -1); limb(c, [(CX + 8, 52), (CX + 11, 57)], 3, SK, -1)
    L['body'] = c
    c = new()
    sh = c.rect(CX + 12, 46, CX + 13, GY); c.put(sh, STEEL, np.where(c.XX == CX + 12, 1., -1.))
    jaw = (c.rrect(CX + 8, 37, CX + 17, 46, 3) & ~c.rect(CX + 11, 37, CX + 14, 41)); c.put(jaw, STEEL, np.where(c.XX <= CX + 9, 1., np.where(c.XX >= CX + 16, -2., 0.)))
    L['wrench'] = c                                                          # 扳手杵在地上，不跟着呼吸动
    c = new(); gl = c.rect(CX + 10, 56, CX + 14, 59); c.put(gl, LEATHER, np.where(c.YY == 56, 1., 0.)); L['glove'] = c
    c = new(); head(c, EARS, H, skin=SK); L['ears'] = c
    c = new(); head(c, NOEAR(FACE[P['face']]), H, skin=SK, eye=EYE_AMBER)
    band = c.rect(HX + 1, HY + 5, HX + 16, HY + 7); c.put(band, GOGGLE, np.where(c.YY == HY + 5, 1., 0.))
    for x in (HX + 3, HX + 10):
        c.put(c.rect(x, HY + 4, x + 4, HY + 8), GOGGLE, 1); c.put(c.rect(x + 1, HY + 5, x + 3, HY + 7), LENS, 0); c.put(c.pts([(x + 1, HY + 5)]), LENS, 2)
    L['head'] = c
    order = ['tail', 'legs', 'body', 'wrench', 'glove', 'ears', 'head']
    if s is not None:                                                        # 抬手挠头：画在头前面
        c = new(); limb(c, [(CX - 8, 48), (CX - 11, 47)], 3, WHITE)
        if s == 'mid':
            limb(c, [(CX - 12, 47), (CX - 15, 45), (CX - 15, 40)], 3, SK); hand(c, CX - 16, 38, SK)
        else:
            limb(c, [(CX - 12, 47), (CX - 14, 42), (CX - 11, 36 + s)], 3, SK); hand(c, CX - 11, 33 + s, SK)
        L['arm'] = c; order.append('arm')
    return L, order


# ---------------------------------------------------------------- 时间
def pose(who, i):
    br = lambda k: 1 if (k % 16) >= 8 else 0
    P = dict(b=br(i), hd=br(i), ear=br(i - 2), tail=round(2 * math.sin(2 * math.pi * (i - 3) / 24)),
             face='lid' if who == 2 else 'open', twitch=None)
    if who == 0:                                                             # 职员：眼皮打架，头一点一点，掉下去，吓醒
        if i in (5,): P['face'] = 'shut'
        if 18 <= i <= 33:
            P['face'] = 'shut'; P['hd'] = P['b'] + (0, 0, 1, 1, 2, 2, 1, 1, 2, 2, 3, 3, 3, 4, 4, 4)[i - 18]
            P['ear'] = P['hd'] - (1 if i in (20, 22, 26, 28) else 0)
        if i in (34, 35): P.update(face='wide', hd=-1, ear=-2 if i == 34 else -1)
        if i == 36: P.update(hd=0, ear=-1)
        if i == 42: P['twitch'] = 'r'
    elif who == 1:                                                           # 邮差：甩甩信
        if i in (9, 40): P['face'] = 'shut'
        if i in (13, 14): P['twitch'] = 'l'
        if 22 <= i <= 33: P['wave'] = ((1, -1), (2, -1), (1, 0), (0, 0), (-1, 1), (0, 0))[(i - 22) % 6]
    else:                                                                    # 保养工：挠头，舒服得闭眼
        if i in (7,): P['face'] = 'shut'
        if i in (21, 38): P['scratch'] = 'mid'
        if 22 <= i <= 37: P['scratch'] = (0, 0, 1, 1)[(i - 22) % 4]; P['face'] = 'shut' if i >= 24 else 'lid'
        if i in (27, 28, 33): P['twitch'] = 'l'
    return P


FIG = [('发射站职员', clerk), ('邮差', postman), ('保养工', mechanic)]
_cache = {}


def frame(who, i):
    P = pose(who, i)
    key = (who, P['face'], P.get('wave'), P.get('scratch'))
    if key not in _cache:
        L, order = FIG[who][1](P); _cache[key] = ({k: img(v) for k, v in L.items()}, order)
    L, order = _cache[key]
    out = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    for k in order:
        im = L[k]
        if k == 'tail': out.paste(sheared(im, P['tail']), (0, 0), sheared(im, P['tail']))
        elif k in ('legs', 'wrench'): out.paste(im, (0, 0), im)
        elif k in ('body', 'glove', 'arm'): out.paste(im, (0, P['b'] if k != 'arm' else P['hd']), im)
        elif k in ('head', 'pony'): out.paste(im, (0, P['hd']), im)
        elif k == 'ears':
            out.paste(im, (0, P['hd']), im)                                  # 垫一层，耳朵晚到的时候不露缝
            for side, box in (('l', (0, 0, CX, TH)), ('r', (CX, 0, TW, TH))):
                e = im.crop(box); out.paste(e, (box[0], P['ear'] + (1 if P['twitch'] == side else 0)), e)
    return out


if __name__ == '__main__':
    outdir = sys.argv[1]; os.makedirs(outdir, exist_ok=True)
    box = (18, 24, 76, 84); w = box[2] - box[0]; h = box[3] - box[1]
    frames = []
    for i in range(NF):
        c = Image.new('RGBA', (w * 3 + 8, h + 6), BG)
        for k in range(3): c.alpha_composite(frame(k, i).crop(box), (4 + w * k, 2))
        frames.append(c.resize((c.width * K, c.height * K), Image.NEAREST).convert('RGB'))
    frames[0].save(os.path.join(outdir, '三个男娘_待机_6倍.gif'), save_all=True, append_images=frames[1:], duration=MS, loop=0)
    for k, (name, _) in enumerate(FIG):                                      # 每人一条透明底的帧条，一帧 96×84
        s = Image.new('RGBA', (TW * NF, TH), (0, 0, 0, 0))
        for i in range(NF): s.paste(frame(k, i), (TW * i, 0))
        s.save(os.path.join(outdir, f'待机_{name}.png'))
    if len(sys.argv) > 2:
        picks = (0, 5, 12, 20, 24, 28, 31, 34, 36, 42); Z = 10; fb = (30, 24, 70, 62)
        chk = Image.new('RGBA', ((fb[2] - fb[0]) * len(picks), (fb[3] - fb[1]) * 3), BG)
        for k in range(3):
            for j, i in enumerate(picks): chk.alpha_composite(frame(k, i).crop(fb), ((fb[2] - fb[0]) * j, (fb[3] - fb[1]) * k))
        chk.resize((chk.width * Z, chk.height * Z), Image.NEAREST).save(sys.argv[2])
    print('ok', frames[0].size)
