"""车里的人。兜帽律师用作者的 art/home_train/passengers.png（只读，像素形状一格不改），这里只把他画好的十二档灰读成档位，
好让棚顶的灯和车外的灯照得到他们；坐对面的左右翻过来。报纸、伞、公文包、行李另画。"""
import math, numpy as np
from PIL import Image
from .kit import *
from . import shell as S
PASS = np.array(Image.open(ROOT / "art/home_train/passengers.png").convert("RGBA"))
GREY = np.array([hx(q) for q in SRC["robe"].split()])
CELL = {"公文包": (78, 106), "手机": (108, 150), "拄杖": (170, 216), "手机二": (234, 278), "背包": (330, 360), "摊手": (390, 432)}
_c = {}
def behind(c):
    """玻璃里映出来的是后背：兜帽里那团黑补成布"""
    o = c.l.copy(); b = (c.k > .1) & (c.k < .14) & (c.m == M["robe"]); o[b] = 5.0 - np.clip((c.X % 7) / 7, 0, 1)[b]; return o
def lawyer(who, f=0, flip=False, nod=0, tone=0.):
    """一位律师，返回 104 高的小画板。nod：头往前掉几格（打瞌睡）"""
    key = (who, f % 16, flip, nod, tone)
    if key in _c: return _c[key]
    a, b = CELL[who]; p = PASS[:, (f % 16) * 480 + a:(f % 16) * 480 + b]
    if nod:                                                                  # 打瞌睡：兜帽往前、往下掉，脖子以下不动
        q = p.copy(); n = 31; q[:n + 2] = 0; h = p[:n]
        for y in range(n): dx = round(nod * (1 - y / n) * 1.6); Y = y + round(nod * .9); src = h[y]; row = np.roll(src, dx, 0); on = row[:, 3] > 0; q[Y][on] = row[on]
        for y in range(n, n + 3): on = p[y, :, 3] > 0; q[y][on] = p[y][on]
        p = q
    c = K(b - a, 104); on = p[..., 3] > 0; d = ((p[..., None, :3].astype(int) - GREY) ** 2).sum(-1); lv = d.argmin(-1).astype(float); blue = on & (p[..., 2].astype(int) > p[..., 0].astype(int) + 20)
    c.round(on, "robe", 3, 4, contact=False); c.l[on] = (lv * .74 + 1.0 + tone)[on]; face = on & (lv <= 1) & (c.Y < 40); c.k[on] = .85; c.k[face] = .12; c.l[face] = .4; c.nx[on] *= .9
    top = on & ~np.roll(on, 1, 0); c.ny[top] = -1; c.put(blue, "rain", 8.4, 0)
    if flip: c.flip()
    _c[key] = c; return c
def place(o, c, x, y=128): o.over(c, x, y); m = np.zeros((o.h, o.w), bool); return o
def newspaper(c, x, y, t=0.):
    """摊开的报纸：两面朝着他自己，我们看见外面这一页。t 0→1 翻一页"""
    b = c.round(c.area([(x - 11, y + 1), (x - 1, y - 1), (x + 10, y), (x + 11, y + 23), (x, y + 25), (x - 10, y + 24)]), "paper", 5.6, 2, .9); c.shade(b & (c.X > x), -.8); c.shade(c.path([(x, y), (x, y + 24)]), -1.4)
    c.shade(c.box(x - 8, y + 3, x - 2, y + 6), -2.2, "paper"); c.shade(c.box(x - 8, y + 8, x - 2, y + 15), -1.0, "paper"); c.shade(c.box(x - 8, y + 17, x - 2, y + 21), -.7, "paper"); c.shade(c.box(x + 2, y + 3, x + 8, y + 11), -1.7, "paper"); c.shade(c.disc(x + 5, y + 6, 2, 2), 1.4, "paper"); c.shade(c.box(x + 2, y + 13, x + 8, y + 21), -.8, "paper")
    if 0 < t < 1:
        u = math.cos(t * math.pi); X = x + 11 * u; q = c.round(c.area([(x, y), (X, y - 4 * math.sin(t * math.pi)), (X + 1, y + 21 - 3 * math.sin(t * math.pi)), (x, y + 24)]), "paper", 7.2, 2, .9); c.shade(q & (abs(c.X - X) < 2), .8)
    c.round(c.tube([(x + 11, y + 15), (x + 17, y + 19)], 2.4, 3.4), "robe", 4.6, 2)                      # 右边这只手的袖口：接到身子上，手和人之间不漏窗光
    for h in ((x - 9, y + 13), (x + 9, y + 14)): c.round(c.disc(*h, 2.2, 2.4), "robe", 7, 1)
def umbrella(c, x, y0, y1, l=3.6, m="robe", w=4):
    """收起来的湿伞：褶子一条亮一条暗，尖上滴水"""
    q = c.round(c.area([(x - 1, y0 + 8), (x + 2, y0 + 8), (x + w, y0 + 18), (x + w - 1, y1 - 14), (x + 1, y1 - 3), (x, y1 - 3), (x - w + 1, y1 - 14), (x - w, y0 + 18)]), m, l, 2); c.shade(q & c.path([(x - 1, y0 + 10), (x - 2, y1 - 12)]), 1.6); c.shade(q & c.path([(x + 1, y0 + 10), (x + 2, y1 - 12)]), -1.4); c.rect(x - w + 1, y0 + 26, x + w, y0 + 28, m, l - 1.6)
    c.rect(x, y1 - 4, x + 1, y1, "iron", 7); c.rect(x, y0 + 2, x + 1, y0 + 9, "iron", 6)
    c.round(c.tube([(x + .5, y0 + 4), (x + .5, y0 - 2), (x + 3, y0 - 5), (x + 6, y0 - 3), (x + 6, y0)], 1.3, 1.2, 14), "leather", 4.2, 1)
def briefcase(c, x, y, w=26, h=17, m="leather", l=3.6):
    q = c.round(c.area([(x, y - h + 1), (x + 1, y - h), (x + w - 1, y - h), (x + w, y - h + 1), (x + w, y), (x, y)]), m, l, 3); n = noise(c.h, c.w, 7, 5, x); c.shade(q & (n > .3), .6); c.shade(q & (n < -.3), -.6); c.shade(c.box(x, y - h + 6, x + w, y - h + 7), -1.5); c.shade(c.box(x, y - h + 7, x + w, y - h + 8), .8)
    for u in (.24, .7): c.rect(x + w * u, y - h + 5, x + w * u + 3, y - h + 9, "brass", 6)
    c.line([(x + w * .36, y - h), (x + w * .38, y - h - 4), (x + w * .62, y - h - 4), (x + w * .64, y - h)], m, l - .6, 2); c.shade(c.box(x, y - 2, x + w, y) & q, -.8)
DRIP = (327, 161, 213)                                                      # 挂在椅背铜把手上的伞：x、伞柄、伞尖。伞尖离地十来格，水往下滴
def hook(c, x, y):
    """窗间柱上的铜钩：一块小底板，钩子从伞柄弯头底下托住"""
    c.rect(x - 1, y - 6, x + 3, y - 1, "brass", 4.6); c.l[y - 6, x - 1:x + 3] += 1.4; c.rect(x, y - 1, x + 2, y + 3, "brass", 5.4); c.rect(x - 1, y + 2, x + 3, y + 4, "brass", 6.2); c.rect(x + 2, y, x + 3, y + 2, "brass", 7)
def crowd(f, t):
    """法务部这一车。f：晃到第几格；t：第几秒"""
    o = K(S.W, S.H); nod = [0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 3, 1, 0, 0][int(t * 4) % 16]; page = ((t * .9) % 4.2)
    put = lambda who, x, flip=False, n=0, tone=0.: o.over(lawyer(who, f, flip, n, tone), x, 128)
    put("公文包", 106, False, 0, -.4); umbrella(o, 54, 176, 227); put("摊手", 49)
    put("手机", 216, False, 0, .2); put("拄杖", 266, True, nod)
    put("手机二", 467, True); newspaper(o, 471, 156, page if page < 1 else 0)
    put("背包", 594); put("手机", 638, True)
    briefcase(o, 224, 227, 25, 16); umbrella(o, *DRIP, 3.4); hook(o, DRIP[0] + 3, DRIP[1] - 4)
    briefcase(o, 662, 227, 24, 17, "leather", 3); return o

def near_left(c, law=True):
    """近景左边：背对我们坐的一位，靠背顶上一根木条，搭着他的伞。只露肩和兜帽，暗，边上吃一点灯"""
    if law:
        b = c.round(c.blob([(28, 270, 1), (24, 246), (32, 228), (46, 219), (56, 215), (70, 215), (82, 220), (97, 230), (104, 248), (102, 270, 1)]), "robe", 3.0, 7, .8); n = noise(c.h, c.w, 7, 26, 5); c.shade(b & (n > .25), .7); c.shade(b & (n < -.25), -.8)
        for p in ([(44, 226), (40, 246), (42, 270)], [(84, 226), (90, 246), (88, 270)], [(63, 222), (62, 248), (64, 270)]): q = c.path(p, 2, True) & b; c.shade(q, -1.2); c.shade(np.roll(q, 2, 1) & ~q & b, .8)
        h = c.round(c.blob([(47, 224), (46, 206), (50, 194), (58, 187), (66, 186), (74, 191), (79, 202), (80, 216), (77, 225), (63, 229)]), "robe", 3.6, 6, .8); c.shade(h & (n > .2), .6); 
        for p, w_ in (([(58, 190), (54, 200), (56, 214), (52, 224)], 2), ([(70, 191), (75, 204), (71, 218), (76, 226)], 2), ([(63, 206), (61, 216), (64, 228)], 1)): q = c.path(p, w_, True) & h; c.shade(q, -1.2); c.shade(np.roll(q, -w_, 1) & h & ~q, .9)      # 布从头顶往两肩垂下来的褶，不对称
        c.shade(h & (c.X > 70) & (c.Y < 210), .9); c.shade(h & (c.Y > 219), -1.0); c.shade(b & ~h & c.disc(63, 226, 23, 5), -1.1)
    else: briefcase(c, 40, 241, 46, 24, "canvas", 3.0); briefcase(c, 96, 241, 28, 15, "wine", 2.6)      # 别的车上：两只箱子，没有人挡着
    back(c, 4, 142, (4, 142))
    if law: umbrella(c, 122, 226, 300, 3.0, "robe", 6)
def back(c, x0, x1, knobs=()):
    """近处一排长椅的靠背，背面朝我们：木框、镶板、顶上磨圆的横条"""
    c.rect(x0, 247, x1, 270, "wood", 2.8, .8); grain_ = noise(c.h, c.w, 30, 2.6, 7); q = c.box(x0, 247, x1, 270); c.shade(q & (grain_ > .25), .9); c.shade(q & (grain_ < -.3), -.9); big = noise(c.h, c.w, 46, 11, 17); c.shade(q & (big > .2), .8); c.shade(q & (big < -.3), -.6)
    c.round(c.box(x0, 240, x1, 247), "wood", 3.6, 3, .9); c.shade(c.box(x0, 241, x1, 243) & (noise(c.h, c.w, 19, 9, 8) > .1), 1.0); c.shade(c.box(x0, 247, x1, 249), -1.2)
    for x, w in ((x0 + 17, 5), (x0 + 61, 7), (x0 + 104, 4), (x0 + 171, 6), (x0 + 236, 5)):
        if x + w < x1 - 6: c.rect(x, 249, x + w, 270, "wood", 3.2, .8); c.shade(c.box(x, 249, x + 1, 270), 1.0); c.shade(c.box(x + w, 249, x + w + 2, 270), -.9)
    for x, y, n in ((x0 + 33, 253, 14), (x0 + 81, 259, 19), (x0 + 122, 256, 11), (x0 + 199, 254, 17)): s_ = c.path([(x, y), (x + n, y + 3)]) & q; c.shade(s_, 1.0)      # 箱子角划的
    for e in knobs: q = c.box(e - 3, 246, e + 4, 270); c.round(q, "wood", 3.2, 2, .9); c.round(c.disc(e + .5, 243, 5, 5), "brass", 4, 3, .9)
def near_right(c, law=True):
    """近景右边：贴着镜头的一根立杆，再过去一排靠背，上头搁着谁的公文包和帽子"""
    c.round(c.box(340, -4, 346, 274), "brass", 2.6, 2, .8); c.shade(c.box(340, 120, 344, 186), .9); c.shade(c.box(340, 134, 343, 170), .8); c.round(c.box(337, 44, 349, 50), "brass", 3, 2, .8)      # 箍离远处那根横杆远一点，镜头一动不会和它错成两截；x 340 是量过的：主角坐长椅三个座位（366、392、418），镜头停下来杆都在他右边，不压着人，也不劈开右边那位的报纸
    briefcase(c, 498, 241, 40, 25, "leather", 2.6); back(c, 446, 760, (446,))
    q = c.round(c.area([(456, 238), (462, 235), (490, 235), (494, 237), (494, 239), (490, 241), (462, 241)]), "wine", 3.2, 2, .9); c.shade(q & c.path([(460, 238), (492, 238)]), -1.2); c.round(c.tube([(494, 238), (504, 238), (508, 236), (507, 232)], 1.4, 1.3, 14), "wood", 4, 1)      # 平放着的伞：矮，不挡门口的脚
    if not law: return
    b = c.round(c.blob([(508, 270, 1), (506, 248), (514, 232), (530, 222), (548, 219), (562, 224), (578, 234), (584, 250), (582, 270, 1)]), "robe", 3.0, 7, .8); c.round(c.blob([(529, 228), (528, 210), (533, 199), (541, 193), (550, 194), (557, 201), (560, 214), (558, 228), (544, 232)]), "robe", 3.5, 6, .8)
    h = c.disc(544, 212, 17, 21); n = noise(c.h, c.w, 7, 26, 15); c.shade(b & (n > .25), .7); c.shade(b & (n < -.25), -.8)
    for p, w_ in (([(538, 195), (533, 207), (537, 220), (531, 232)], 2), ([(549, 195), (554, 208), (550, 222), (557, 232)], 2), ([(522, 232), (518, 248), (520, 270)], 2), ([(566, 230), (572, 248), (569, 270)], 2), ([(545, 234), (543, 252), (546, 270)], 2)): q = c.path(p, w_, True) & (c.m == M["robe"]) & (h | b); c.shade(q, -1.2); c.shade(np.roll(q, w_, 1) & (h | b) & ~q & (c.m == M["robe"]), .9)
    back(c, 446, 760, (446,))
