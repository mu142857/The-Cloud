"""法庭。主角是当中那座法官席：桌面在头顶上。右边一只小盒子站原告，一盏灯；左边被告席从地上一排一排坐到黑里。"""
import math, numpy as np
from PIL import Image
from .look import *
from . import people as P
from . import stone as S
from oscar_terminal import hero as HE
FL, JX, PX, TOP, PIT = 230, 236, 394, 82, 238
def lamps(): return [Light(PX, 132, 3.0, 38, 20, "a", 1.0, .05, 6), Light(JX - 8, 62, 1.5, 34, 22, "a", None, 1), Light(JX + 30, -60, .8, 150, 60, "a", .8, .1), Light(PX - 40, 190, .42, 90, 40, "a")]
def back(L):
    """后墙：大到看不见顶，往上慢慢沉进黑里。右边空墙上一只搬空了的龛，龛上头一块匾摘走的印子，墙角渗水"""
    c = K(); S.face(c, 0, 0, 480, FL, 1.9, 9, 52, .3, (-1.0, .25)); x = np.arange(60); c.l[:FL, :60] += .07 * np.sin(x / 5.3 + .8) + .05 * np.sin(x / 2.3)      # 最左边那块墙：从上往下的渐变换档的地方原来是一条横直线，让它高低错开。边界藏在第一根壁柱后面
    for i, p in enumerate(([(313, 128), (324, 134), (330, 150), (326, 168), (313, 168)], [(400, 144), (416, 134), (424, 140), (424, 168), (396, 168), (392, 158)], [(195, 118), (206, 126), (204, 168), (195, 176)], [(456, 96), (470, 104), (480, 120), (480, 146), (468, 140), (456, 128)])): S.rubble(c, S.patch(c, p, i + 3), 60 + i, 20, 12)
    S.damp(c, 262, 480, 168, 26, 5, .4); S.damp(c, 0, 480, FL, 40, 6); S.crack(c, [(414, 0), (409, 18), (415, 37), (408, 58), (412, 76), (406, 92)], 4, ((2, (424, 50)), (4, (399, 86)))); S.seep(c, 411, 40, 88, 7, 3, .35); S.crack(c, [(140, 0), (146, 17), (141, 34)], 6); S.seep(c, 142, 10, 40, 5, 8, .4)
    S.ghost(c, 330, 30, 374, 47, 5); S.niche(c, 352, 66, 142, 17, 1.9, 7)
    S.ledge(c, 180, 480, FL - 14, 14, 2.2, 13, 4)                                                       # 墙脚一整条，壁柱的墩子坐在它前头
    for i, x in enumerate((60, 178, 296, 440)): S.pier(c, x, 0, FL, 17, 2.0, 30 + i, 6, 16, ((70,), (48, 120), (36, 128), (62,))[i]); S.seep(c, x + (3, -6, 5, -4)[i], (0, 0, 52, 10)[i], (60, 84, 74, 80)[i], 5, x, .4)
    S.ledge(c, 262, 480, 168, 5, 2.9, 12, 6); light(c, L, .5, 1.1, .2, cap=2.1); c.l[:FL] = np.maximum(c.l[:FL], 1.0 + .6 * np.clip(c.Y[:FL] / 110, 0, 1)); S.soften(c, 11, .75, c.box(330, 60, 374, 142)); return c
def tower(L):
    """法官席：石头底座四级，往上全是木头，一层一层往外挑，到顶上才是桌面。侧面吊着一只篮子，状子只能吊上去"""
    c = K(); X = JX
    for i, (w, y, h) in enumerate(((56, 218, 12), (52, 208, 10), (48, 199, 9))): S.ledge(c, X - w, X + w, y, h, 3.1 - i * .1, 70 + i, 0)
    b = c.rect(X - 43, 98, X + 43, 199, "wood", 3); n = noise(270, 480, 4, 46, 3) * .7; c.l[b] += n[b]; c.nx[b] = np.select([c.X < X - 34, c.X > X + 34], [-.75, .75], 0)[b]
    for x0, x1 in ((X - 32, X - 12), (X - 9, X + 9), (X + 12, X + 32)):                                # 护壁板，凹进去一层
        for y0, y1 in ((108, 146), (152, 192)): q = c.rect(x0, y0, x1, y1, "wood", 2.2); c.l[q] += n[q]; c.shade(c.box(x0, y0, x1, y0 + 2), -1.2); c.shade(c.box(x0, y0, x0 + 1, y1), -.8); c.rect(x0, y1 - 1, x1, y1, "wood", 4.2); c.rect(x1 - 1, y0, x1, y1, "wood", 3.8)
    for i, (w, y, h, l) in enumerate(((46, 98, 4, 3.6), (50, 93, 5, 3), (55, 88, 5, 3.4), (60, TOP, 6, 4.4))): c.rect(X - w, y, X + w, y + h, "wood", l); c.ny[y:y + 1, X - w:X + w] = -1; c.shade(c.box(X - w, y + h - 1, X + w, y + h), -1.3)
    c.shade(c.box(X - 43, 102, X + 43, 108), -1.1); slab(c, X - 45, X + 45, 194, 5, 3.4, "wood", 2, 0)
    c.put(c.disc(X, 127, 8, 8), "iron", 2.6); c.round(c.disc(X, 127, 7, 7), "brass", 4, 2); c.shade(c.disc(X, 127, 4, 4), -1.6); c.rect(X - 3, 126, X + 3, 128, "brass", 6)                                                                       # 护板当中一枚铜徽，磨得看不出是谁
    c.round(c.area([(X + 47, 109), (X + 47, 101), (X + 66, TOP + 5), (X + 75, TOP + 5)]), "wood", 3.4, 2); c.rect(X + 43, 100, X + 48, 111, "wood", 3); c.nx[100:111, X + 46:X + 48] = .7; c.rect(X + 58, TOP - 1, X + 78, TOP + 5, "wood", 4); c.ny[TOP - 1, X + 58:X + 78] = -1; c.shade(c.box(X + 58, TOP + 4, X + 78, TOP + 5), -1.4)      # 挑出来的木臂，底下一根斜撑顶在柱身上
    c.rect(X + 67, TOP + 9, X + 68, 222, "bone", 3.4); c.rect(X + 80, TOP + 9, X + 81, 184, "bone", 4.6); c.round(c.disc(X + 74, TOP + 9, 7, 7), "iron", 4.4, 2); c.shade(c.disc(X + 74, TOP + 9, 4, 4), -1.6); c.put(c.disc(X + 74, TOP + 9, 1.6, 1.6), "iron", 6)      # 滑轮，绳子一头吊篮子，一头拴在地上
    [c.round(c.tube([(X + 80.5, 184), (X + 80.5 + s, 197)], 1, 1), "bone", 4.6, 1) for s in (-9, 9)]; c.round(c.area([(X + 63, 218), (X + 72, 218), (X + 70, FL), (X + 65, FL)]), "iron", 3.6, 2); c.rect(X + 62, 220, X + 73, 223, "bone", 4)
    k = c.area([(X + 70, 196), (X + 92, 196), (X + 89, 210), (X + 73, 210)]); c.round(k, "ochre", 3.6, 3); [c.shade(c.box(X + 70, y, X + 93, y + 1) & k, -1.1) for y in (200, 204, 207)]; c.rect(X + 69, 195, X + 93, 197, "ochre", 4.8); c.rect(X + 75, 190, X + 84, 196, "bone", 6.4); c.rect(X + 78, 188, X + 87, 196, "bone", 7.4); c.rect(X + 80, 191, X + 85, 192, "bone", 4)
    light(c, L, .5, 1.35, .45); return c
def seat(L, who="陆龟", frame=0, up=0.):
    """顶上那一截：高背椅、法官、一盏小灯。桌面以下看不见"""
    c = K(); X = JX - 4; c.round(c.blob([(X - 30, TOP), (X - 32, 30), (X - 24, 8), (X, 0), (X + 24, 8), (X + 32, 30), (X + 30, TOP)]), "wood", 2.2, 5); c.round(c.blob([(X - 23, TOP), (X - 25, 32), (X - 18, 14), (X, 8), (X + 18, 14), (X + 25, 32), (X + 23, TOP)]), "olive", 1.1, 5); light(c, L, .4, 1.3, .3)
    if who: person(c, P.sprite(P.JUDGES[who], **(dict(frame=frame, up=up) if who == "陆龟" else {})), X + 2, TOP + 2, L)
    d = K(); x = JX - 48; d.rect(x - 6, TOP - 3, x + 7, TOP, "brass", 5); d.rect(x, TOP - 17, x + 1, TOP - 3, "brass", 5.4); d.round(d.area([(x - 5, TOP - 22), (x + 5, TOP - 22), (x + 9, TOP - 16), (x - 9, TOP - 16)]), "iron", 4.4, 2); d.rect(x - 7, TOP - 16, x + 8, TOP - 15, "lamp", 9.6, 0)
    for i, (w, h) in enumerate(((20, 5), (17, 4), (19, 4))): d.rect(JX - 26 - w // 2 + i, TOP - 4 * i - 5, JX - 26 + w // 2 + i, TOP - 4 * i, ("bone", "hide", "bone")[i], 4.6)
    light(d, L, .5, 1.3, .4); c.over(d); return c
ROWS = [(196, 172, 110, 40, 1.0), (169, 162, 100, 37, .80), (144, 152, 100, 34, .62), (121, 142, 90, 31, .47), (100, 132, 90, 28, .35), (81, 122, 90, 25, .25), (64, 112, 90, 22, .17), (49, 102, 90, 19, .11)]
def defence(im, R, L, lift=0):
    """被告席：一排比一排高，一排比一排暗。人用作者那几张兜帽律师，全都朝着原告"""
    A = {"甲": ((9, 13, 11), (62, 70, 60), (150, 156, 132)), "乙": ((10, 9, 15), (62, 62, 80), (140, 148, 178))}[R]; lo, hi, rm = (np.array(v, float) for v in A); C = Image.open(P.g.ROOT / "art/city/hood_110.png"); S = {h: np.array(Image.open(P.g.ROOT / f"art/city/hood_{h}.png").convert("RGBA")) for h in (90, 100, 110)}; WD = {90: 66, 100: 72, 110: 79}; r = rng(21)
    for i, (y, x1, h, show, k) in list(enumerate(ROWS))[::-1]:
        o = np.array(im).astype(float); w = WD[h]; step = 21 - i * .7; x = x1 - 20 + 0.
        while x > -20:
            t = int(r.choice([0, 1, 2, 3, 5, 7], p=[.24, .22, .16, .16, .06, .16])); fr = int(r.integers(8)); s = S[h][t * h:t * h + h, fr * w:fr * w + w].astype(float); X0 = round(x - w / 2 + r.integers(-1, 2)); Y0 = y - show - lift + int(r.integers(0, 3)) - np.nonzero(s[..., 3].any(1))[0][0]; near = np.clip(1.12 - (x1 - x) / 230, .5, 1.1)
            for yy in range(max(0, Y0), min(270, y + 2)):
                q = s[yy - Y0] if yy - Y0 < h else None
                if q is None: break
                a, b = max(0, X0), min(480, X0 + w); z = q[a - X0:b - X0]; e = z[:, :1]; c = np.where(e > 248, rm, np.where(e > 190, (hi + rm) / 2, lo + (hi - lo) * np.clip((e - 30) / 146, 0, 1))) * k * near + lo * .5; m = z[:, 3] > 0; o[yy, a:b, :3][m] = c[m]
            x -= step
        im = Image.fromarray(np.clip(np.floor(o / 3 + .5) * 3, 0, 255).astype(np.uint8)); c = K(); y1 = ROWS[i - 1][0] if i else FL; l = 3.6 - (1 - k) * 2.9
        c.rect(0, y, x1, max(y1, y + 18), "wood", l - 1); c.rect(0, y - 3, x1 + 3, y + 1, "wood", l + 1); c.ny[y - 3, :x1 + 3] = -1; c.shade(c.box(0, y + 1, x1, y + 4), -1.2)
        for x in range(x1 - 30, -30, -31): c.rect(max(0, x), y + 6, x + 26, y + 20, "wood", l - 1.9); c.rect(max(0, x), y + 19, x + 26, y + 20, "wood", l)
        c.rect(x1 - 4, y - 3, x1 + 3, FL, "wood", l + .1); c.nx[y - 3:FL, x1 - 4:x1 + 3] = .7
        if not i: slab(c, 0, x1 + 2, FL - 6, 6, 3, "stone", 2, 0)
        for j, x in enumerate(range(x1 - 14, 0, -26)):
            if i < 3: c.rect(x, y - 7, x + 3, y - 3, "glass", 5.4 - i * 1.3); c.rect(x - 9, y - 5, x - 2, y - 3, "bone", 5 - i * 1.4)                                     # 每人一杯水、一叠纸
        light(c, L, .45 * k + .05, 1.3 * k, .3 * k); im.alpha_composite(c.image(SCHEME[R]))
    return im
def dock(c, L):
    """原告席：地上挖下去一格，一只到腰的小木盒，磨得发亮的扶手。计时的投币盒钉在盒边上"""
    X = PX; b = c.rect(X - 23, 217, X + 23, PIT + 2, "wood", 3.6); n = noise(270, 480, 5, 9, 4) * .6; c.l[b] += n[b]; c.nx[b] = np.select([c.X < X - 17, c.X > X + 17], [-.6, .6], 0)[b]; [c.shade(c.box(x, 217, x + 1, PIT + 2), -1.3) for x in (X - 12, X, X + 12)]
    c.rect(X - 26, 213, X + 26, 218, "wood", 5); c.ny[213:215, X - 26:X + 26] = -1; c.shade(c.box(X - 26, 217, X + 26, 218), -1.2); c.shade(c.box(X - 23, 218, X + 23, 221), -1)
    c.rect(X - 25, PIT - 1, X + 25, PIT + 2, "wood", 2.4); meter(c, X + 33, 200, .3); c.rect(X + 32, 219, X + 34, PIT, "iron", 3)
def draw(R="甲", judge="陆龟", people=True, hero_=True, frame=0):
    L = lamps(); RR = SCHEME[R]; im = Image.new("RGBA", (480, 270), (0, 0, 0, 255)); b = back(L); im.alpha_composite(S.image(b, RR)); s = seat(L, judge, frame); im.alpha_composite(s.image(RR)); im.alpha_composite(S.image(tower(L), RR)); im = defence(im, R, L) if people else im
    f = K(); floor(f, FL, 8, 1.7); f.rect(PX - 44, FL + 2, PX + 46, PIT, "stone", 1.2); f.rect(PX - 44, FL, PX + 46, FL + 2, "stone", 2.4); f.put(f.box(PX - 42, FL, PX + 44, PIT), "stone", 1.4); f.rect(PX - 42, PIT, PX + 44, PIT + 2, "stone", 3.6); f.ny[PIT, PX - 42:PX + 44] = -1; f.rect(PX - 44, FL, PX - 42, PIT, "stone", 3.2); f.rect(PX + 44, FL, PX + 46, PIT, "stone", 1.4); f.cy[:] = np.minimum(f.cy, FL + 10); light(f, L, .4, 1.1, .3, cap=1.7); im.alpha_composite(S.image(f, RR))
    g = K(); 
    for x in (452, 476): g.rect(x, 196, x + 4, FL, "wood", 2.6)                                          # 旁听席的矮栏，从这里往右
    g.rect(448, 192, 480, 197, "wood", 3.6); g.ny[192, 448:] = -1; g.rect(448, 206, 480, 209, "wood", 2.4); light(g, L, .4, 1.2, .3)
    if people:
        v = K(); person(v, P.who("stilt", True), 474, FL, L, 1.8, .5); im.alpha_composite(v.image(RR))
    im.alpha_composite(g.image(RR)); l = K(); shade_lamp(l, PX, 132); light(l, [], .3, 1, .3); im.alpha_composite(l.image(RR)); col = (156, 156, 122) if R == "甲" else (122, 136, 174); im = cone(im, PX + .5, 135, PIT, 11, 44, col, .2)
    if hero_: hero(im, HE.stand(PX, PIT - 2, True), L, R, .78)
    d = K(); dock(d, L); light(d, L, .5, 1.35, .6); im.alpha_composite(d.image(RR)); im = wetfloor(im, PIT + 2, .16, [(PX, 8, .5), (JX, 6, .16)], (1, 1, .84) if R == "甲" else (.8, .88, 1.1)); return im.convert("RGB")
