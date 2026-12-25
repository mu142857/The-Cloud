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
    # 坐着：胯落在椅面上，大腿朝前伸出去，膝盖弯下来，小腿垂到地
    hip=(-10, 35), kn=(15, 35), an=(16, 7), far_hip=(9, 35), far_kn=(32, 35), far_an=(33, 7),
    pelvis=(0, 37, 17, 11), belly=(1, 51, 18, 15), chest=(3, 70, 23, 16),
    neck=(8, 84, 10),
    # 近的那条胳膊弯过来搂着怀里的宝宝；远的那条搭在扶手外面垂下去
    sh=(-22, 76), el=(-28, 51), wr=(-6, 51),
    far_sh=(28, 74), far_el=(42, 55), far_wr=(51, 36),
    head=(14, 93, 13, 12),
    # 围裙从腰上搭到膝盖前面
    apron=dict(n=6, top=(-12, 15), bot=(-4, 44), waist=49, hem=25),
    tail=dict(pts=((-6, 37), (-24, 36), (-36, 26), (-40, 12), (-45, 5), (-53, 4), (-58, 8)), r=(4.2, 2.4), sway=0),
)
SIT['collar_dy'] = 8
SIT['face'] = dict(G.B_['face'], mouth='w', tusk=0, tongue=False, whisker=(0, 0))
TILT = 17            # 头往后歪多少度
BIB_TOP = 74         # 围裙胸片的上沿（站姿是 90，坐下以后胸口低了 16）


def seated(B):
    """giantess.variant_b 的坐姿版：一样的毛色、围裙和画法，只是胸片上沿跟着胸口降下来。"""
    from scipy import ndimage as ndi
    f = G.Fig(G.FW, G.FH)
    G.palette(f, '灰蓝', (.84, .11, 92), (.62, .10, 25), cloth_cool=55)
    cx = B['cx']
    G.body(f, B)
    hx = cx + B['head'][0]
    f.paint(f.mask('head', 'brow') & (np.abs(f.X - hx - 2.5) < 2.2), 'pale')
    bib, skirt, tie, waist = G.apron(f, B, BIB_TOP, 12)
    f.light(tooth=(4, .13), fur=('fur', 'pale', 'dark'), seed=2)
    G.apron_detail(f, B, bib, skirt, tie, waist, BIB_TOP)
    G.stripes(f, ('tail',), n=5)
    G.finish(f, B)
    # 挂脖带被头和胳膊挡得只剩几粒的，抹掉；连成一条的留着
    strap = (f.mat == f.R('cloth2')) & (G.FLOOR - f.Y > BIB_TOP + 1)
    lab, n = ndi.label(strap, structure=np.ones((3, 3)))
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() < 9:
            f.mat[m] = f.R('fur'); f.lv[m] = 2
    return f


def tidy(img, mask, keep):
    """转过以后一格一格修：轮廓上孤零零凸出去的格削掉、凹进来的一格补上；
    毛里面跟四邻都不一样颜色的单格并到邻居里。keep 里的颜色（眼、鼻、嘴、牙、耳朵里）不动。"""
    img = img.copy(); mask = mask.copy()
    H, W = mask.shape
    for _ in range(2):
        nb = sum(np.roll(mask, s, ax) for s, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
        spur = mask & (nb <= 1)
        mask &= ~spur; img[spur] = 0
        dent = ~mask & (nb >= 3)
        for y, x in zip(*np.nonzero(dent)):
            for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                if mask[y + dy, x + dx]:
                    img[y, x] = img[y + dy, x + dx]; break
        mask |= dent
    key = img[..., 0].astype(int) * 65536 + img[..., 1].astype(int) * 256 + img[..., 2]
    kp = np.isin(key, [c[0] * 65536 + c[1] * 256 + c[2] for c in keep])
    for y, x in zip(*np.nonzero(mask & ~kp)):
        ns = [(y + dy, x + dx) for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0)) if 0 <= y + dy < H and 0 <= x + dx < W and mask[y + dy, x + dx]]
        if len(ns) >= 3 and all(key[n] != key[y, x] for n in ns):
            ks = [key[n] for n in ns]
            best = max(set(ks), key=ks.count)
            if ks.count(best) >= 2:
                img[y, x] = img[ns[ks.index(best)]]
    return img, mask


def figure():
    """返回 (rgba 朝左, 近胳膊的掩码 朝左, 换算函数 P(x, y上) → 小图里的 (列, 行), 鼻子在小图里的位置)。"""
    import math
    B = SIT
    keep, keepc = G.scouter, G.collar
    G.collar = lambda *a, **k: None                        # 项圈等头歪好以后再画，画成完整的一圈
    G.scouter = lambda *a, **k: None                       # 睡觉不戴目镜，两只眼都看得见是闭着的
    try:
        f = seated(B)
    finally:
        G.scouter, G.collar = keep, keepc
    cx, hx, hy = B['cx'], B['head'][0], B['head'][1]
    e = B['eyes']
    for ex in e[:2]:                                       # 合上眼：眼白盖掉，留一道往下弯的线
        x, y = int(round(cx + hx + ex)), int(round(G.FLOOR - hy - e[2])) + 2
        f.px([(x + a, y + b) for a in range(-1, 4) for b in range(-1, 3)], 'fur', 3)
        f.px([(x - 1, y), (x, y + 1), (x + 1, y + 1), (x + 2, y + 1), (x + 3, y)], 'ink', 0)
    mz = B['muzzle']
    nx, ny = int(round(cx + hx + mz[0])), int(round(G.FLOOR - hy - (mz[1] + mz[3] - 2.4)))
    my = ny + 4
    # 嘴张着打呼：一个黑洞，两颗小尖牙，舌头
    f.px([(nx + a, my + b) for a in range(-3, 4) for b in range(-1, 5)], 'pale', 3)
    f.px([(nx + a, my + b) for a in range(-2, 3) for b in range(0, 5) if not (abs(a) == 2 and b in (0, 4))], 'ink', 0)
    f.px([(nx - 1, my + 3), (nx, my + 3), (nx + 1, my + 3), (nx, my + 4)], 'pink', 1)
    f.px([(nx - 1, my), (nx + 1, my)], 'bone', 2)
    # 围裙口袋里的小零碎是按站姿的位置点的，坐下以后有几格落在胯上，抹掉
    box = (f.X > cx - 22) & (f.X < cx - 3) & (f.Y > G.FLOOR - 45) & (f.Y < G.FLOOR - 27)
    odd = box & ~np.isin(f.mat, [-1, f.R('fur'), f.R('dark'), f.R('cloth'), f.R('cloth2')])
    f.mat[odd] = f.R('fur'); f.lv[odd] = 2
    pit = (np.abs(f.X - (cx - 13)) <= 3) & (np.abs(f.Y - (G.FLOOR - 34)) <= 3) & (f.mat >= 0)      # 尾巴根和胯之间打光打出来的一个黑坑
    f.mat[pit] = f.R('fur'); f.lv[pit] = 3
    arm = f.mask('arm', 'forearm', 'hand', 'hand_f', 'hand_th')
    hm = f.mask('head', 'cheek', 'jaw', 'muzzle', 'brow', 'ear', 'ear2')
    im = np.array(f.rgba())
    hm &= im[..., 3] > 0
    # 把头整个往后歪：绕着脖子根转
    px_, py_ = cx + B['neck'][0], G.FLOOR - B['neck'][1] - 2
    a = math.radians(-TILT)
    H, W = im.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    dx, dy = xx - px_, yy - py_
    u = np.rint(px_ + dx * math.cos(a) + dy * math.sin(a)).astype(int)
    v = np.rint(py_ - dx * math.sin(a) + dy * math.cos(a)).astype(int)
    ok = (u >= 0) & (u < W) & (v >= 0) & (v < H)
    src = np.zeros((H, W), bool); src[ok] = hm[v[ok], u[ok]]
    out = im.copy()
    hole = hm & ~src
    out[hole] = 0
    dark = np.array(f.ramps[f.R('fur')][1])
    fill = hole & (yy > G.FLOOR - B['neck'][1] - 9)        # 头原来压着脖子的地方：补上下巴底下的暗毛
    out[fill, :3] = dark; out[fill, 3] = 255
    head_img = np.zeros_like(im); head_img[src] = im[v[src], u[src]]
    keep = [tuple(int(c) for c in col) for nm in ('ink', 'pink', 'bone', 'tech', 'metal') for col in f.ramps[f.R(nm)]]
    head_img, src2 = tidy(head_img, src, keep)
    gone = src & ~src2 & ~hole                       # 削掉的凸格底下露出原来的身子
    out[src2] = head_img[src2]
    out[gone] = im[gone]
    # 项圈：下巴底下完整的一弯金属环，正中一颗青灯
    ME, TE = f.ramps[f.R('metal')], f.ramps[f.R('tech')]
    furry = np.isin(f.mat, [f.R('fur'), f.R('dark'), f.R('pale')]) | fill
    x0, y0, r = cx + B['neck'][0] + 1, G.FLOOR - B['neck'][1] + 7, 12
    for d in range(-r, r + 1):
        ya = int(round(y0 + 3.2 * math.sqrt(max(0, 1 - (d / r) ** 2))))
        for t in range(3):
            x, y = int(x0 + d), ya + t
            if furry[y, x] and not src2[y, x] and out[y, x, 3]:
                out[y, x, :3] = ME[(3 if d < 4 else 2) if t == 0 else (2 if d < 4 else 1) if t == 1 else 0]
    lx, ly = int(x0), int(round(y0 + 3.2))
    for (a_, b_, lv) in ((0, 0, 3), (1, 0, 3), (0, 1, 2), (1, 1, 2), (-1, 0, 1), (2, 1, 1)):
        if not src2[ly + b_, lx + a_]:
            out[ly + b_, lx + a_, :3] = TE[lv]
    nose = (px_ + (nx - px_) * math.cos(-a) + (ny - py_) * math.sin(-a), py_ - (nx - px_) * math.sin(-a) + (ny - py_) * math.cos(-a))
    out = out[:, ::-1].copy()
    P = lambda x, y: (W - 1 - int(round(cx + x)), int(round(G.FLOOR - y)))
    return out, arm[:, ::-1].copy(), P, (W - 1 - int(round(nose[0])), int(round(nose[1])))


if __name__ == '__main__':
    from PIL import Image
    im, arm, P, nose = figure()
    bg = np.zeros_like(im); bg[:] = (120, 110, 130, 255)
    a = im[..., 3:4] / 255.
    out = (bg[..., :3] * (1 - a) + im[..., :3] * a).astype(np.uint8)
    Image.fromarray(out).resize((im.shape[1] * 6, im.shape[0] * 6), Image.NEAREST).save(sys.argv[1])
