"""偷窃界面和柜台上的四张脸：鼹老板、企鹅师傅、长颈鹿先生、鸮先生。
画笔还是 云/tools/beings/face_kit.py（先鼓起来，再照光分档，和砂岩星那几位是同一套），颜色换成金融街的色阶。
bust(谁, 忙) → 360×160。平时一张；忙 = 他看不见你的那一刻，每个人看不见的样子都不一样。
偷窃界面里人是活的：parts(谁, 神态, 嘴) 拆成身子、头、手三层，各动各的。神态看 POSES，嘴 0 闭 1 半开 2 张开。"""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / "tools"), str(P.parent / "tools/beings")]
import face_kit as FK_
from oscar_look import kit as MK
def R(n, a=0, b=11, k=9): return [tuple(int(v) for v in np.floor(MK.rgb(np.array([[np.interp(t, range(MK.N), MK.RAMP[MK.M[n]][:, i]) for i in range(3)]]))[0] + .5)) for t in np.linspace(a, b, k)]
RIM = R("gold", 7.5, 10, 3); WINE = R("wine", .6, 7.6); VEL = R("wine", .2, 6); GOLD = R("gold", 2, 10); GREY = R("cloth", .8, 7.4); HAIR = R("cloth", 4.4, 11); CREAM = R("cloth", 4, 11); INK = R("cloth", 0, 4.6); SPOT = R("wood", 1.4, 8.4); SKIN = R("skin", 1.6, 9.6); PINK = R("leaf", 2.6, 9.6); CLAY = R("leaf", 1.4, 9); WOOD = R("wood", 1, 9); STONE = R("stone", 1, 7.4); GLASS = R("glass", 4.6, 11); BRASS = R("copper", 2, 10); DARK = (24, 15, 24)
POSES = ("忙", "转", "看", "低", "疑", "眨", "抓")      # 看不见你、换过去的那一下、看着你、低头看包、起疑、眨眼、抓到你的手
class Cv(FK_.Cv):
    """多记一样：这一层画过哪些点（own），好把头、手从身子上揭下来。move：头自己歪、自己探"""
    def __init__(s, *a, **k): super().__init__(*a, **k); s.own = np.zeros((s.h, s.w), bool); s.cut_at = []; s.now = "身"
    def stage(s, n): s.cut_at.append((s.now, s.own.copy(), s.rid.copy(), s.idx.copy())); s.own[:] = False; s.now = n
    def move(s, dx=0, dy=0, deg=0.):
        s.dx, s.dy, s.t = dx, dy, np.radians(deg); Y, X = np.mgrid[0:s.h, 0:s.w].astype(float); X, Y = X - dx - FK_.NECK[0], Y - dy - FK_.NECK[1]; a, b = np.cos(s.t), np.sin(s.t); s.U, s.V = X * a + Y * b + FK_.NECK[0], -X * b + Y * a + FK_.NECK[1]
    def paint(s, m, *a, clip=None, **k): s.own |= m if clip is None else m & clip; return super().paint(m, *a, clip=clip, **k)
    def flat(s, m, c): s.own |= m; super().flat(m, c)
HEAD = {"忙": (0, 0, 0), "转": (0, -2, -2), "看": (0, 0, 0), "低": (2, 4, 6), "疑": (3, 1, 4), "眨": (0, 0, 0), "抓": (1, -3, -3)}      # 头往右几点、往下几点、歪几度
LOOK = {"低": (.15, .95), "疑": (-.1, .9), "抓": (0, .75)}; LID = {"低": .42, "疑": .46, "抓": 0}
def shut(c, x, y, r, skin, sq=1.0):
    """闭着的眼：眼皮盖下来，底下一道弯弯的缝"""
    m = c.mask(ring(x, y, r, r * sq)); c.paint(m, c.puff(m, .7, 1), skin, tone=-.2, rim=None, edge=0); c.line([(x - r, y + r * sq * .2), (x, y + r * sq * .75), (x + r, y + r * sq * .2)], DARK)
def look(c, p, x, y, r, at, iris, lid, skin, sq=1.0, inn=1):
    """按神态画一只眼。平时那张的数原样不动"""
    if p == "眨": return shut(c, x, y, r, skin, sq)
    eye(c, x, y, r + (p == "抓") * r * .2, LOOK.get(p, at), iris, 0 if p in LID else lid, sq)
    if not LID.get(p): return
    a = np.array([(x - r - 1, y - r * sq - 1), (x + r + 1, y - r * sq - 1)]); h = y - r * sq + 2 * r * sq * LID[p]; t = r * .3 * (p == "疑") * inn; q = [tuple(a[0]), tuple(a[1]), (x + r + 1, h - t), (x, h + r * .12), (x - r - 1, h + t)]      # 眼皮真的压下来，起疑时里头那边压得低
    m = c.mask(q, False) & c.mask(ring(x, y, r + .6, r * sq + .6)); c.paint(m, c.puff(m, .6, 1), skin, tone=.1, rim=None, edge=0, shade=None); c.line([(x - r, h + t), (x, h + r * .12), (x + r, h - t)], DARK)
def brow(c, p, x, y, w, inn, col, thick=2.6):
    """眉：一道有粗细的毛。x、y 是眼睛中间往上的地方，inn 哪边是鼻子（1 右 -1 左）。起疑往里压，抓到你就飞起来"""
    d, u = {"疑": (5, 3), "低": (2.4, 1.4), "抓": (-4.6, -5)}[p]; q = [(x - inn * w, y - d * .5 + u, thick * .6), (x, y - (1.4 if p != "疑" else 0) + u, thick), (x + inn * w, y + d * .5 + u, thick * .8)]; cord(c, q if inn > 0 else q[::-1], col, -.2)
def gape(c, top, g, skin, n=(0, 1), lip=3.4):
    """张嘴：top 是嘴缝，从嘴角往嘴尖。底下掉开一道黑的，里头一截舌头，外面包一圈下嘴唇"""
    k = np.linspace(.12, 1, len(top)); low = [(x + n[0] * g * t, y + n[1] * g * t) for (x, y), t in zip(top, k)]; cord(c, [(x + n[0] * lip * .7, y + n[1] * lip * .7, lip * (.55 + .45 * t)) for (x, y), t in zip(low, k)], skin, .1)
    m = c.mask(list(top) + low[::-1], False); c.flat(m, DARK); g > 5 and c.flat(c.mask([(x + n[0] * g * t * .62, y + n[1] * g * t * .62) for (x, y), t in zip(top[1:], k[1:])] + low[:0:-1], False) & m, PINK[2]); c.line(list(top), DARK)
def shape(c, q, col, k=.68, tone=0, rough=0, rim=RIM, soft=1.35, edge=1, **o):
    m = c.mask(q); z = c.puff(m, k, soft)
    if rough: z = z + c.noise(4, 3, 33) * rough
    return c.paint(m, z, col, tone=tone, rim=rim, edge=edge, **o)
def dense(q, step=9):
    """点补密：tube 每段只取十四个点，段太长会断成一粒一粒的珠子（点线，不许有）"""
    q = np.array(q, float); a = FK_.curve(q[:, :2], False, 24); r = np.interp(np.linspace(0, len(q) - 1, len(a)), range(len(q)), q[:, 2]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T))]; n = max(len(q), int(d[-1] / step) + 1); t = np.linspace(0, d[-1], n); return [(np.interp(v, d, a[:, 0]), np.interp(v, d, a[:, 1]), np.interp(v, d, r)) for v in t]
def cord(c, q, col, tone=0, **o): m, z = c.tube(dense(q)); return c.paint(m, z, col, tone=tone, rim=RIM, **o)
def fold(c, q, m, v=-2): c.line(q, v, m); c.line([(x + .5, y + 1.6) for x, y in q], 1, m)
def ring(x, y, rx, ry=None, n=20): ry = ry or rx; return [(x + rx * np.cos(t), y + ry * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
def eye(c, x, y, r, look=(0, 0), iris=GOLD, lid=.0, squash=1.0, white=CREAM):
    """眼珠：眼白、虹膜两档、瞳孔、一点高光；lid 上眼皮压下来几成"""
    m = c.mask(ring(x, y, r, r * squash)); z = c.puff(m, .8, 1); c.paint(m, z, white, tone=.6, rim=None, edge=0); a, b = x + look[0] * r * .42, y + look[1] * r * .42
    for q, col in ((.62, iris[4]), (.5, iris[6]), (.3, DARK)): c.flat(c.mask(ring(a, b, r * q, r * q)) & m, col)
    c.flat(c.mask(ring(a + r * .2, b - r * .24, max(1.1, r * .15))) & m, (255, 244, 214))
    if lid: c.add(m & (c.V < y - r * squash + 2 * r * squash * lid), -3)
    top = ring(x, y, r, r * squash, 24)[12:] + [ring(x, y, r, r * squash, 24)[0]]; c.line(top, DARK); return m
def bow(c, x, y, col, s=1.0):
    for d in (-1, 1): m = shape(c, [(x, y - 3 * s), (x + d * 9 * s, y - 9 * s), (x + d * 19 * s, y - 8 * s), (x + d * 20 * s, y + 7 * s), (x + d * 9 * s, y + 7 * s), (x, y + 3 * s)], col, .7, -.2 if d < 0 else .3); fold(c, [(x + d * 4 * s, y), (x + d * 9 * s, y - 2 * s), (x + d * 14 * s, y - 3 * s)], m, -2)
    shape(c, ring(x, y, 4.4 * s, 5 * s, 10), col, .9, .4)
def tuft(c, q, col, n, seed, ln=8, tone=0):
    """一绺一绺的毛：沿着 q 走，每绺一条细长的尖"""
    r = np.random.default_rng(seed); q = np.array(q, float)
    for t in np.linspace(0, len(q) - 1.001, n): i = int(t); x, y, dx, dy = (q[i] + (q[i + 1] - q[i]) * (t - i)); L = np.hypot(dx, dy); dx, dy = dx / L, dy / L; w = r.uniform(2.6, 3.8); l = ln * r.uniform(.8, 1.25); shape(c, [(x - dy * w, y + dx * w), (x + dx * l * .6 - dy * w * .7, y + dy * l * .6 + dx * w * .7), (x + dx * l, y + dy * l), (x + dx * l * .5 + dy * w * .8, y + dy * l * .5 - dx * w * .8), (x + dy * w, y - dx * w)], col, .6, tone + r.uniform(-.4, .5), soft=.8)
def jar(c, x, y, k=1.0):
    """满姨的罐子：手捏的，肩上一圈按出来的指印，口沿缺一小块，一条旧麻绳"""
    q = lambda s: [(x + float(a.split(",")[0]) * k, y + float(a.split(",")[1]) * k) for a in s.split()]
    m = c.mask(q("-16,-34 16,-34 18,-26 34,-14 40,6 34,30 18,46 -18,46 -34,30 -40,6 -34,-14 -18,-26")); z = c.puff(m, .8, 2) + c.noise(14, 2, 4) * .8 - sum(1.8 * np.exp(-((c.U - x - d * k) / (4.4 * k)) ** 2 - ((c.V - y - (-9 + abs(d) * .1) * k) / (3.6 * k)) ** 2) for d in (-24, -12, 0, 12, 24)); c.paint(m, z, CLAY, tone=c.noise(20, 9, 6) * .5, rim=RIM, edge=1)
    c.flat(c.mask(ring(x, y - 36 * k, 15 * k, 4 * k)), DARK); cord(c, [(x - 17 * k, y - 37 * k, 3 * k), (x - 8 * k, y - 33.6 * k, 3.4 * k), (x + 8 * k, y - 33.6 * k, 3.4 * k), (x + 17 * k, y - 37 * k, 3 * k)], CLAY, .8)
    cord(c, [(x - 19 * k, y - 25 * k, 2.2), (x, y - 21 * k, 2.4), (x + 19 * k, y - 25 * k, 2.2)], WOOD, .8)
def lens(c, x, y, r, a=(-.35, .94), l=34):
    cord(c, [(x + a[0] * r, y + a[1] * r, 3), (x + a[0] * (r + 9), y + a[1] * (r + 9), 4), (x + a[0] * (r + l), y + a[1] * (r + l), 4.6)], WOOD, .3); cord(c, [(x + a[0] * r, y + a[1] * r, 3.4), (x + a[0] * (r + 6), y + a[1] * (r + 6), 3.4)], BRASS, .6)
    m = c.mask(ring(x, y, r, r, 30)); z = c.puff(m, .3, 2); c.paint(m, z, GLASS, tone=.4, rim=None, edge=0); return m
def frame(c, x, y, r):
    q = [(u, v, 2.6) for u, v in ring(x, y, r, r, 26)]; cord(c, q + q[:2], BRASS, .5)
def fingers(c, x, y, a, col, n=3, l=14, w=5.4, gap=9, nail=True):
    """搭在东西上的手指：一根根并着，a 是指头朝哪（度），爪尖浅一点"""
    t = np.radians(a); d = np.array([np.cos(t), np.sin(t)]); p = np.array([-d[1], d[0]])
    for i in range(n): b = np.array([x, y]) + p * gap * (i - (n - 1) / 2); e = b + d * (l - abs(i - (n - 1) / 2) * 2); nail and cord(c, [(*(e - d), 3), (*(e + d * 6), 1.2)], CREAM, .2); cord(c, [(*(b - d * 6), w), (*b, w), (*e, w * .82)], col, .1)
# ------------------------------------------------------------- 古董店
def mole(c, p="看", o=0):
    busy = p == "忙"; mid = p == "转"; g = (0, 4.5, 9)[o]
    m = shape(c, "42,176 50,136 72,112 104,100 156,98 196,104 226,122 246,150 250,176", WINE, .62, -.3, .4)
    for q in ("70,122 66,142 60,164", "92,112 84,136 82,166", "212,122 218,142 220,166"): fold(c, [tuple(map(float, p.split(","))) for p in q.split()], m, -1)
    v = shape(c, "124,108 190,108 186,140 178,176 134,176 126,140", GOLD, .6, -1.6, .2); [c.line([(x, 112), (x + (x - 156) * -.1, 160)], -1, v) for x in (134, 145, 167, 178)]
    for s, a in ((-1, "126,102 108,104 98,120 118,136 112,146 138,170 134,130"), (1, "188,102 206,106 214,122 198,136 204,146 180,170 182,130")): q = shape(c, a, VEL, .55, .5 if s > 0 else -.2)      # 丝绒翻领
    shape(c, "134,100 156,112 180,100 178,92 134,92", CREAM, .5, -.6); bow(c, 158, 114, STONE, .8)
    # 头：一个秃脑门连着一条往下探的长鼻子
    c.stage("头"); c.move(*HEAD[p])
    m = c.mask("98,66 100,40 116,20 142,12 166,17 180,31 186,47 198,60 214,72 219,84 210,92 186,96 164,106 134,108 110,96"); z = c.puff(m, .74, 2.6) + c.noise(3, 2.2, 8) * .5
    if not busy: z -= 4 * np.exp(-((c.U - 172) / 9) ** 2 - ((c.V - 60) / 6) ** 2)
    c.paint(m, z, GREY, tone=-.1 + c.noise(8, 5, 3) * .5, rim=RIM, edge=1)
    s = c.mask("112,26 126,10 146,8 166,12 178,28 172,34 160,30 146,34 132,32 122,40 112,42") & m; c.paint(s, z, R("leaf", 3, 9.4), tone=.2, rim=RIM, edge=0); tuft(c, [(110, 44, 4, -8), (122, 42, 5, -8), (134, 36, 6, -8), (147, 36, 7, -7), (160, 33, 8, -6), (171, 36, 9, -4)], GREY, 11, 21, 9, .3)      # 秃顶
    if o:                                                                                                     # 下巴从脸颊那儿掉下来
        shape(c, [(136, 97), (160, 97), (178, 94 + g * .7), (191, 90 + g), (194, 94 + g), (186, 100 + g), (168, 105 + g * .7), (146, 107)], GREY, .62, -.5); m = c.mask([(150, 97), (166, 97.4), (178, 95.4), (192, 91), (190, 91.6 + g), (176, 96 + g * .74), (160, 98.6 + g * .3)], False); c.flat(m, DARK); o > 1 and c.flat(m & c.mask([(160, 99.6), (174, 99), (186, 96), (190, 99), (176, 105), (162, 102)]), PINK[2])
    n = shape(c, "162,70 180,64 198,72 214,82 208,91 188,93 168,98", R("cloth", 2.4, 8.4), .6, .2, .4); [fold(c, [(178 + i * 8, 70 + i * 3), (182 + i * 7, 78 + i * 2), (180 + i * 7, 86 + i)], n, -1) for i in range(4)]
    shape(c, ring(218, 82, 9, 8, 12), PINK, .95, .3); c.line("214,85 218,87 222,84", PINK[0]); o or c.line([(150, 97), (166, 97), (186, 93)], DARK)
    tuft(c, [(104, 42, -9, -6), (99, 54, -11, -2), (99, 66, -11, 2), (103, 78, -10, 6), (110, 89, -8, 9), (120, 97, -4, 11)], HAIR, 13, 5, 15)      # 两鬓的白毛
    
    for i in range(3): c.line([(196, 86 + i * 2), (180, 92 + i * 5), (164, 94 + i * 8)], HAIR[5 - i])
    if not busy: [(look(c, p, x, y, r + (p in LID), at, GOLD, .3, GREY, 1, n), brow(c, p, x, y - 10, 9, n, INK) if p in LID else c.line(b, DARK)) for x, y, r, at, b, n in ((172, 60, 6, (.4, .2), [(163, 57), (170, 52), (179, 55)], -1), (142, 58, 5, (.5, .2), [(134, 55), (141, 51), (148, 55)], 1))]
    if not busy and not mid: lens(c, 132, 24, 13, (-.96, .2), 26); frame(c, 132, 24, 13)
    c.stage("手"); c.move()
    if mid:                                                                                                   # 放大镜举到一半
        jar(c, 242, 118, .86); lens(c, 148, 84, 19, (-.6, .8), 36); frame(c, 148, 84, 19); cord(c, [(76, 172, 17), (94, 162, 14), (112, 142, 11)], WINE, .2); cord(c, [(107, 148, 11), (114, 139, 11)], CREAM, .2); shape(c, ring(122, 128, 13, 12, 12), GREY, .8, .6); fingers(c, 122, 124, -28, GREY, 3, 10, 5, 8); cord(c, [(240, 178, 15), (246, 160, 12)], WINE, .4); fingers(c, 248, 142, 190, GREY, 3, 13, 5.5, 9)
    elif busy:
        jar(c, 260, 104, .92); g = lens(c, 170, 58, 25, (-.5, .87), 40); e = eye(c, 171, 59, 19, (.75, .3), GOLD); [c.flat(c.mask([(152 + i * 6, 44), (157 + i * 6, 42), (149 + i * 6, 60), (144 + i * 6, 62)], False) & g & ~e, (226, 236, 226)) for i in (0,)]; frame(c, 170, 58, 25)
        cord(c, [(84, 168, 17), (112, 150, 14), (138, 122, 11)], WINE, .2); cord(c, [(132, 128, 11), (140, 119, 11)], CREAM, .2); shape(c, ring(148, 108, 13, 12, 12), GREY, .8, .6); fingers(c, 148, 104, -28, GREY, 3, 10, 5, 8)
        cord(c, [(226, 178, 15), (226, 160, 13), (232, 146, 10)], WINE, .4); cord(c, [(229, 151, 10.6), (233, 143, 10)], CREAM, .2); fingers(c, 238, 132, -24, GREY, 3, 14, 5.6, 9)
    else: jar(c, 222, 132, .8); cord(c, [(250, 176, 14), (256, 156, 12)], WINE, .4); fingers(c, 252, 138, 196, GREY, 3, 12, 5.4, 9)
# ------------------------------------------------------------- 帽子店
def hat(c, x, y, w, h, tilt=0, brim=1.62, band=WINE):
    """高礼帽：y 是帽檐那条线。绒面，一条缎带"""
    q = lambda a, b: (x + a * w + tilt * b, y - b * h); m = c.mask([q(-.98, .02), q(-.94, .5), q(-1.06, 1), q(0, 1.07), q(1.06, 1), q(.94, .5), q(.98, .02), q(0, -.08)]); z = c.puff(m, .7, 2.4) + c.noise(3, 9, 5) * .5; c.paint(m, z, INK, tone=.3 + c.noise(5, 16, 9) * .35, rim=RIM, edge=1)
    s = c.mask([q(-1.0, .0), q(-.96, .22), q(0, .15), q(.96, .22), q(1.0, .0), q(0, -.07)]); c.paint(s & m, c.puff(s, .5, 1.4), band, tone=0, rim=RIM, edge=0); c.line([q(-.62, .92), q(-.56, .6), q(-.6, .3)], 2, m)
    b = [(x - w * brim, y - 5, 3), (x - w * .9, y + 3, 4.4), (x, y + 6, 4.8), (x + w * .9, y + 3, 4.4), (x + w * brim, y - 5, 3)]; cord(c, b, INK, .9); return m
def tape(c, q, w=4.4):
    """软尺：一条连着的扁带子，隔一段一道长刻度"""
    cord(c, [(x, y, w) for x, y in q], GOLD, .2); a = FK_.curve(q, False, 14); d = np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T))]
    for u in np.arange(6, d[-1] - 3, 9): i = min(len(a) - 2, np.searchsorted(d, u)); t = a[i + 1] - a[i]; t = t / (np.hypot(*t) + 1e-6); n = np.array([-t[1], t[0]]); c.line([tuple(a[i] - n * (w - 1)), tuple(a[i] + n * (0 if round(u / 9) % 3 else w - 1.4))], GOLD[1])
def penguin(c, p="看", o=0):
    busy = p == "忙"; g = (0, 4, 9)[o]
    m = shape(c, "56,176 60,140 78,114 108,98 150,94 194,98 222,116 236,142 240,176", INK, .6, .6, .4); b = shape(c, "116,104 150,98 190,104 202,132 204,176 104,176 106,132", CREAM, .55, -.3, .3)
    w = shape(c, "104,112 124,102 134,126 140,176 92,176 96,138", WINE, .6, -.1, .2); shape(c, "204,112 184,102 176,126 172,176 214,176 210,138", WINE, .6, .4, .2); fold(c, [(112, 120), (116, 144), (114, 170)], w, -1); [shape(c, ring(146, y, 3.4, 3.4, 9), BRASS, .9, .3) for y in (136, 152)]
    c.stage("头"); c.move(*HEAD[p])
    # 头：黑脑壳，白脸颊，两撮眉毛一样的黄毛
    m = c.mask("108,64 112,38 130,22 156,18 180,24 196,42 199,66 192,88 174,102 146,106 122,98 111,84"); c.paint(m, c.puff(m, .74, 2.6) + c.noise(3, 2.4, 7) * .4, INK, tone=.6 + c.noise(9, 6, 2) * .4, rim=RIM, edge=1)
    f = shape(c, "140,58 156,50 172,56 186,54 194,68 188,86 172,98 150,100 134,90 131,72", CREAM, .6, -.1, .35)
    if o: shape(c, [(172, 84), (190, 88 + g * .7), (208, 85 + g * 1.3), (217, 84 + g * 1.5), (204, 91 + g * 1.35), (186, 95 + g * .8), (173, 93)], GOLD, .6, -.9); c.flat(c.mask([(174, 83), (218, 82), (212, 83 + g * 1.35), (194, 86 + g * .8), (175, 88)], False), DARK); o > 1 and c.flat(c.mask([(178, 88), (194, 90), (206, 92), (196, 93), (182, 91)]), PINK[2])
    B = shape(c, "168,72 184,64 206,68 230,78 233,82 214,85 190,88 172,86", GOLD, .7, .5); c.line([(170, 81), (190, 81), (214, 80), (230, 82)], GOLD[0]); c.line([(192, 71), (197, 71)], GOLD[1]); o or shape(c, "172,86 192,88 212,85 204,91 186,94 174,92", GOLD, .5, -1.2)
    if busy: hat(c, 154, 62, 42, 66, 3); c.line([(150, 90), (156, 93), (163, 92)], DARK)
    else:
        for x, r in ((148, 7), (178, 6.4)): look(c, p, x, 66, r, (.5, .1), WOOD, .2, CREAM, 1, 1 if x < 160 else -1)
        k = {"疑": 5, "低": 3, "抓": -5}.get(p, 0); tuft(c, [(136, 53 - k * .3, -9, -5 - k * .8), (146, 50 + k, -8, -6 - k * .6)], GOLD, 3, 3, 13, .4); tuft(c, [(178, 50 + k, 9, -5 - k * .6), (186, 53 - k * .2, 9, -3 - k * .8)], GOLD, 3, 4, 12, .4); hat(c, *((152, 50, 36, 50, -1) if p == "转" else (150, 32, 30, 34, -4, 1.7) if p != "抓" else (151, 27, 30, 34, 5, 1.7)))
    c.stage("手"); c.move(); bow(c, 156, 112, GOLD, .86)
    # 客人：右边露出来半个麋鹿脑袋和一只角。眼睛瞟着你，可是不敢动
    if p != "独":
        for q in ("250,122 254,92 246,62 232,34 241,24 254,44 258,22 269,24 268,52 277,42 284,48 276,74 270,96 268,122", "296,122 300,98 314,76 316,48 326,44 328,66 340,52 347,58 338,82 322,102 314,126"): shape(c, q, R("skin", 3, 10), .7, .3, .5)
        shape(c, "228,180 232,142 246,120 268,110 292,112 312,124 322,146 326,180", WOOD, .7, .2, .6); shape(c, "236,122 222,108 216,112 224,130 236,138", WOOD, .7, -.4); shape(c, "314,126 330,114 338,120 328,136 318,142", WOOD, .7, .2); [(eye(c, x, 138, 8, (-.8, .1), WOOD, .35), c.line([(x - 10, 127 - k), (x, 124), (x + 10, 127 + k)], WOOD[0])) for x, k in ((260, -2), (294, 2))]
        tape(c, [(196, 132), (214, 116), (238, 107), (270, 102), (298, 107), (318, 124)]); cord(c, [(224, 176, 17), (218, 150, 15), (204, 130, 11), (192, 126, 6)], INK, 1.1)
        cord(c, [(84, 138, 17), (66, 158, 16), (62, 180, 15)], INK, .7)
    else: tape(c, [(112, 104), (106, 128), (110, 152), (106, 178)]); tape(c, [(196, 104), (204, 126), (200, 150), (206, 178)]); cord(c, [(84, 136, 17), (66, 156, 16), (62, 180, 15)], INK, .7); cord(c, [(224, 132, 15), (240, 154, 15), (244, 180, 14)], INK, 1.1)
# ------------------------------------------------------------- 俱乐部门口
def spots(c, m, L):
    """长颈鹿的斑：不齐的大块，角是圆的，跟着脖子走；(x, y, 大小)"""
    r = np.random.default_rng(6)
    for x, y, k in L: n = r.integers(5, 7); t = np.sort(np.linspace(0, 6.28, n, endpoint=False) + r.uniform(-.3, .3, n)); q = c.mask([(x + np.cos(u) * k * r.uniform(.8, 1.2), y + np.sin(u) * k * r.uniform(.75, 1.05)) for u in t]) & m & (c.rid == c.rix(SKIN)); c.rid[q] = c.rix(SPOT); c.idx[q] = np.clip(c.idx[q] - 1, 0, 8)
def giraffe(c, p="看", o=0):
    busy = p == "忙"; g = (0, 4, 8.5)[o]
    m = shape(c, "46,178 52,142 74,120 106,110 160,108 200,116 226,136 236,178", WOOD, .6, -1, .5); [fold(c, q, m, -1) for q in ([(78, 126), (70, 150), (68, 174)], [(206, 126), (214, 150), (214, 174)])]
    c.stage("头"); c.move(*((0, -9, -4) if p == "转" else HEAD[p]))
    if busy:                                                                                                  # 整条脖子伸直，下巴朝天，眼睛只看牌子
        n = c.mask("112,140 116,108 120,80 126,56 144,44 162,56 166,82 170,110 178,140"); c.paint(n, c.puff(n, .74, 2.4) + c.noise(3, 3, 6) * .4, SKIN, tone=.1, rim=RIM, edge=1); spots(c, n, ((126, 98, 9), (150, 84, 10), (158, 108, 11), (131, 76, 7.6), (138, 116, 7), (120, 84, 4), (166, 92, 5), (143, 68, 5)))
        shape(c, "118,54 98,58 84,70 92,74 112,70 124,64", SKIN, .7, -.6); shape(c, "114,58 100,62 92,69 104,68", PINK, .5, -1)          # 耳朵贴到后面
        for x, y in ((112, 28), (122, 20)): cord(c, [(x + 12, y + 14, 4), (x - 4, y + 4, 3.6), (x - 12, y, 5.6)], WOOD, .2)
        h = c.mask("116,56 116,36 130,24 150,22 172,16 196,4 214,-4 226,2 226,16 212,28 192,42 172,56 150,66 130,66"); c.paint(h, c.puff(h, .74, 2.4) + c.noise(3, 2, 6) * .4 - 3 * np.exp(-((c.U - 154) / 9) ** 2 - ((c.V - 36) / 6) ** 2), SKIN, tone=.35, rim=RIM, edge=1); spots(c, h, ((130, 46, 8), (139, 58, 5), (152, 58, 6), (168, 44, 5), (134, 30, 5), (120, 56, 3.6)))
        shape(c, "188,10 206,-2 222,-4 230,8 220,22 204,32 192,28", R("skin", 5, 11), .6, .3); gape(c, [(178, 39), (192, 33), (208, 24), (220, 15)], g * .9, SKIN, (.5, .86)) if o else c.line([(222, 14), (208, 24), (190, 34), (176, 40)], DARK); c.line([(214, 3), (218, 5)], DARK); eye(c, 154, 35, 8, (.55, -.85), WOOD, .0); tuft(c, [(147, 30, 3, -9), (158, 27, 5, -8)], INK, 3, 2, 7, .8)
    else:
        n = c.mask("112,140 114,112 118,90 134,78 160,80 170,96 174,116 180,140"); c.paint(n, c.puff(n, .74, 2.4), SKIN, tone=0, rim=RIM, edge=1); spots(c, n, ((126, 106, 7), (152, 106, 8), (166, 100, 5)))
        for a, b in (((132, 34), (126, 10)), ((156, 32), (160, 8))): cord(c, [(*a, 4), (*b, 3.4)], SKIN, .2); shape(c, ring(b[0], b[1], 6, 5, 10), WOOD, .9, .2)
        for q in ("122,46 100,36 84,40 94,54 118,58", "166,42 186,32 198,36 188,48 170,54"): shape(c, q, SKIN, .7, -.3)
        h = c.mask("116,56 120,38 140,28 162,34 174,50 190,64 210,72 216,86 206,96 184,98 160,96 136,88 120,74"); c.paint(h, c.puff(h, .74, 2.4) + c.noise(3, 2, 6) * .4, SKIN, tone=.2, rim=RIM, edge=1); spots(c, h, ((126, 70, 6), (138, 80, 7), (154, 82, 6), (149, 37, 5), (127, 52, 4), (166, 72, 3.6)))
        shape(c, "180,68 202,68 216,80 212,94 194,98 180,92", R("skin", 5, 11), .6, .2); gape(c, [(172, 91), (184, 92.4), (197, 91.4), (209, 87.6)], g, R("skin", 5, 11)) if o else c.line([(170, 91), (190, 92), (208, 88)], DARK); [c.line([(x, 76), (x + 4, 77)], DARK) for x in (198, 206)]
        e = {"疑": 6, "低": 5, "抓": -2}.get(p, 0)                                                            # 睫毛跟着眼皮走
        for x in (142, 166): look(c, p, x, 56, 8 if x < 150 else 7, (.4, -.8) if p == "转" else (.5, .3), WOOD, .35, SKIN, 1, 1 if x < 150 else -1); p in LID and brow(c, p, x, 40, 9, 1 if x < 150 else -1, SPOT, 2.4); tuft(c, [(x - 5, 61, -3, 8), (x + 6, 61, 4, 7)] if p == "眨" else [(x - 5, 49 + e, -3, -9), (x + 6, 49 + e, 4, -8)], INK, 3, 2, 6, .8)
    c.stage("手"); c.move()
    # 围巾绕两圈，手里攥着今天的单子
    s = shape(c, "98,118 122,104 152,112 176,104 194,118 186,136 150,142 108,136", WINE, .7, .2, .3); [fold(c, q, s, -2) for q in ([(104, 122), (130, 124), (160, 122), (188, 118)], [(110, 131), (140, 134), (180, 128)])]
    s = shape(c, "112,132 134,134 132,160 128,180 104,180 108,156", WINE, .65, 0, .3); fold(c, [(118, 140), (118, 160), (114, 178)], s, -1)
    shape(c, "196,140! 236,130! 244,172! 204,178!", CREAM, .3, .1); [c.line([(204, 147 + i * 8), (234 - i * 4, 140 + i * 8)], CREAM[3]) for i in range(4)]; cord(c, [(260, 178, 13), (252, 162, 12), (240, 154, 9)], WOOD, -.4); fingers(c, 238, 154, 190, SKIN, 3, 9, 4.8, 8, False)
# ------------------------------------------------------------- 典当行
def owl(c, u=0, o=0, wink=False):
    """u：0 看着你，1 整个头转到后面；中间是转到一半，脸顺着圆盘往右边过去"""
    turn = np.radians(u * 112); H = lambda x: 156 + 62 * np.sin(min(np.pi / 2, np.arcsin(np.clip((x - 156) / 62, -1, 1)) + turn)); P2 = lambda q: [(H(float(a)), float(b)) for a, b in (v.split(",") for v in q.split())]
    m = shape(c, "44,178 50,138 74,114 112,102 160,100 204,108 230,130 240,178", STONE, .6, -.2, .4); [fold(c, q, m, -1) for q in ([(76, 124), (66, 148), (66, 174)], [(212, 122), (220, 146), (220, 172)])]
    b = shape(c, "116,112 156,106 194,112 198,140 192,178 118,178 112,140", CREAM, .5, -.7, .3)
    for j in range(3): [shape(c, [(x + d - 5, 121 + e + j * 14), (x + d + 5, 122 + e + j * 14), (x + d + 1, 131 + e + j * 14)], WOOD, .5, .6 - abs(x - 156) / 40, rim=None) for x in range(126 + j % 2 * 7, 190, 14) for d, e in [((x * 7 + j * 5) % 7 - 3, (x * 3 + j) % 5 - 2)]]
    for q in ("118,108 100,114 100,140 116,178 90,178 78,130 98,108", "192,108 208,114 208,140 194,178 222,178 230,134 212,110"): shape(c, q, STONE, .55, .7)
    # 头：一整个圆盘，两只耳羽
    for q in ("100,46 92,14 104,16 128,32", "184,32 208,14 218,14 212,46"): shape(c, q, WOOD, .7, .1, .4)
    m = c.mask("92,66 98,40 120,26 156,22 192,26 212,42 218,68 210,94 186,110 156,114 124,110 100,94"); sc, tt = c.scales(9, 1.3, 5, 1, 1.3); c.paint(m, c.puff(m, .7, 2.6) + sc * .7, WOOD, tone=tt * .5, rim=RIM, edge=1)
    if u:                                                                                                     # 后脑勺：一层一层的羽毛，两只耳羽中间一个旋
        for j, (y, w, n) in enumerate(((44, 36, 6), (58, 46, 7), (72, 50, 8), (86, 46, 7), (100, 34, 5))):
            for i, x in enumerate(np.linspace(156 - w, 156 + w, n) + np.random.default_rng(j).uniform(-4, 4, n)): y += (-3, 2, 3, -2)[(i + j) % 4]; shape(c, [(x - 7, y - 6), (x + 7, y - 6), (x + 4, y + 7), (x, y + 11), (x - 4, y + 7)], WOOD, .6, -.6 + (x - 156) / 60 + (i + j) % 2 * .7, soft=.9)
    if u < 1:
        for x in (128, 184):
            q = [(H(a), b) for a, b in ring(x, 66, 30, 32, 18)]
            if max(a for a, _ in q) - min(a for a, _ in q) < 7: continue
            d = shape(c, q, R("skin", 4, 11), .42, -.2); [c.line([(H(x + np.cos(t) * 21), 66 + np.sin(t) * 22), (H(x + np.cos(t) * 29), 66 + np.sin(t) * 30)], -1, d) for t in np.linspace(0, 6.28, 22)]
        for x, k in ((128, .3), (184, -.1)):
            if u == 0 and wink: shut(c, x, 66, 17, R("skin", 3, 10))
            elif u == 0: eye(c, x, 66, 17, (k, .5), GOLD, .34)
            elif H(x + 14) - H(x - 14) > 12: eye(c, (H(x + 14) + H(x - 14)) / 2, 66, (H(x + 14) - H(x - 14)) / 2 + 1, (.4, .5), GOLD, .34, 17 / ((H(x + 14) - H(x - 14)) / 2 + 1))
        if u == 0: q = [(u_, v, 2) for u_, v in ring(184, 66, 20, 20, 24)]; cord(c, q + q[:2], BRASS, .7); cord(c, [(203, 74, 1.5), (212, 96, 1.4), (208, 122, 1.5), (196, 136, 1.4)], BRASS, .8)
        for q in ("104,44 122,42 146,54 144,60 122,50", "208,44 190,42 166,54 168,60 190,50"): v = P2(q); max(a for a, _ in v) - min(a for a, _ in v) > 6 and shape(c, v, WOOD, .6, .3)
        if o: g = (0, 5, 10)[o]; shape(c, [(150, 82), (162, 82), (161, 92 + g), (156, 98 + g), (151, 92 + g)], GOLD, .7, -1.4); c.flat(c.mask([(152, 84), (160, 84), (159, 90 + g * .8), (156, 93 + g * .8), (153, 90 + g * .8)]), DARK)
        k = 14 * np.sin(turn); shape(c, [(H(148), 68), (H(156) + k * .3, 62), (H(164) + k * .7, 68), (H(163) + k, 82), (H(156) + k, 94), (H(149), 82)], GOLD, .8, .2); u == 0 and c.line([(156, 68), (157, 78)], 2)
    # 圆礼帽
    h = shape(c, "116,28 120,10 138,-2 174,-2 192,10 196,28", STONE, .7, -.9, .3); c.line([(118, 24), (156, 27), (194, 24)], STONE[0], h); cord(c, [(100, 28, 3), (126, 32, 4), (156, 33, 4), (186, 32, 4), (212, 28, 3)], STONE, -.3)
WHO = {"鼹": mole, "企鹅": penguin, "长颈": giraffe, "鸮": owl}
def bust(who, busy=False, o=0, **k):
    c = Cv(360, 160); WHO[who](c, busy, o, **k) if who == "鸮" else WHO[who](c, busy if isinstance(busy, str) else "忙" if busy else "看", o); return c.out()
def parts(who, p, o=0):
    """→ 身子、头、手 三张。头压在身子上的影子留在身子那张里"""
    c = Cv(360, 160); WHO[who](c, p, o); c.stage("完"); L = c.cut_at; o_ = []
    for i, (n, own, rid, idx) in enumerate(L):
        a, b = c.rid.copy(), c.idx.copy(); below = rid.copy(), idx.copy()
        for _, m, r, q in reversed(L[i + 1:]): a[m], b[m] = -1, 0                                                  # 上面几层盖住的地方，回到这一层自己画的
        hide = np.logical_or.reduce([m for _, m, _, _ in L[i + 1:]] + [np.zeros_like(own)]); a[hide], b[hide] = below[0][hide], below[1][hide]; a[~own] = -1; s_ = c.rid, c.idx; c.rid, c.idx = a, b; o_.append(c.out()); c.rid, c.idx = s_
    return o_
if __name__ == "__main__":
    from PIL import Image; import os
    A = [w for w in WHO if w != "鸮"]; o = Image.new("RGB", (7 * 360, len(A) * 320), (58, 48, 58))
    for j, n in enumerate(A):
        for i, p in enumerate(POSES):
            for k, m in enumerate((0, 1 + i % 2)): [o.paste(q, (i * 360, (j * 2 + k) * 160), q) for q in parts(n, p, m)]
    o.save(os.environ["S"] + "/fc.png"); o = Image.new("RGB", (4 * 360, 160), (58, 48, 58)); [o.paste(q, (i * 360, 0), q) for i, q in enumerate((bust("鸮"), bust("鸮", 0, 1), bust("鸮", 0, 2), bust("鸮", 0, 0, wink=True)))]; o.save(os.environ["S"] + "/fo.png")
