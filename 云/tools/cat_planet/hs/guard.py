"""哄睡厅值班的：定稿的「高个驼背」（灰蓝毛、黄围裙），坐在呼噜椅上睡着了。

骨架、脸、毛、围裙全用 giantess.py 的 variant_b，这里只给一套坐姿的骨架数，再把眼睛合上。
返回的小图是朝左的（原件朝右，翻了一下），这样背后那盏台灯正好在她受光的一侧。
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import giantess as G

SIT = dict(G.B_)
SIT.update(
    # 坐着：胯落在椅面上，大腿朝前平伸，小腿垂到地
    hip=(-10, 35), kn=(8, 33), an=(9, 7), far_hip=(9, 35), far_kn=(25, 33), far_an=(26, 7),
    pelvis=(0, 37, 17, 11), belly=(1, 51, 18, 15), chest=(3, 70, 23, 16),
    neck=(8, 84, 10),
    # 近的那条胳膊弯过来搂着肚子上的宝宝；远的那条搭在扶手外面垂下去
    sh=(-22, 76), el=(-28, 53), wr=(-5, 53),
    far_sh=(28, 74), far_el=(38, 54), far_wr=(41, 32),
    # 头往前耷拉：打瞌睡
    head=(15, 92, 13, 12),
    apron=dict(n=6, top=(-12, 15), bot=(-8, 34), waist=49, hem=17),
    tail=dict(pts=((-6, 37), (-24, 36), (-36, 26), (-40, 12), (-45, 5), (-53, 4), (-58, 8)), r=(4.2, 2.4), sway=0),
)
SIT['face'] = dict(G.B_['face'], whisker=(7, 4))


def figure():
    """返回 (rgba 朝左, 近胳膊的掩码 朝左, 换算函数 P(x, y上) → 小图里的 (列, 行))。"""
    B = SIT
    f = G.variant_b(B)
    cx, hx, hy = B['cx'], B['head'][0], B['head'][1]
    e = B['eyes']
    for ex in e[:2]:                                       # 合上眼：眼白盖掉，留一道往下弯的线
        x, y = int(round(cx + hx + ex)), int(round(G.FLOOR - hy - e[2])) + 2
        f.px([(x + a, y + b) for a in range(3) for b in range(2)], 'fur', 3)
        f.px([(x - 1, y), (x, y + 1), (x + 1, y + 1), (x + 2, y + 1), (x + 3, y)], 'ink', 0)
    arm = f.mask('arm', 'forearm', 'hand', 'hand_f', 'hand_th')
    im = np.array(f.rgba())[:, ::-1].copy()
    W = im.shape[1]
    P = lambda x, y: (W - 1 - int(round(cx + x)), int(round(G.FLOOR - y)))
    return im, arm[:, ::-1].copy(), P


if __name__ == '__main__':
    from PIL import Image
    im, arm, P = figure()
    bg = np.zeros_like(im); bg[:] = (120, 110, 130, 255)
    a = im[..., 3:4] / 255.
    out = (bg[..., :3] * (1 - a) + im[..., :3] * a).astype(np.uint8)
    Image.fromarray(out).resize((im.shape[1] * 6, im.shape[0] * 6), Image.NEAREST).save(sys.argv[1])
