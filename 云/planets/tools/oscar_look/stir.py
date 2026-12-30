"""会动的小东西的精灵，和预览里怎么画。真正的动法（摆、转、惯性、阵风）在 scripts/oscar_mall/stir.gd，这里只给一个差不多的样子"""
import math, numpy as np
from PIL import Image, ImageDraw
from .kit import K, rng, M
from .parts import *
from . import fx
W_REV, H_REV, N_REV = 41, 58, 8; N_POLE = 15; N_COIN = 16; H_POLE = 50
WIRE = (176, 104, 66)
def row(f, n, w, h):
    """n 格排成一行"""
    from .stage import dusk
    o = Image.new("RGBA", (w * n, h)); room(w, h); [o.paste(dusk(f(i)).image(), (i * w, 0)) for i in range(n)]; return o
def rev(i):
    """旋转门转到第几格：四扇门叶绕着当中的轴，前头的亮、后头的暗；转 90° 一圈"""
    c = K(W_REV + 4, H_REV); W, H = W_REV, H_REV; u = (xx + .5 - 2) / W; a = c.box(2, 8, 2 + W, H); c.put(a, "amber", 4.4 + np.select([u < .1, u < .24, u < .5, u < .8], [-2.4, 2.4, .4, -.8], -2.4) + yy / H); L_ = []
    for k in range(4): t = (i / N_REV + k) * math.pi / 2; L_.append((math.sin(t), 2 + W / 2 + math.cos(t) * (W / 2 - 4)))
    for d, x in sorted(L_): l = 4.4 if d < 0 else 6.4; c.rect(x, 8, x + 2, H, "copper", l); c.rect(x, 8, x + 1, H, "copper", l + 2); d > .2 and c.rect(x + (2 if x < W / 2 else -2), H - 30, x + (3 if x < W / 2 else -1), H - 20, "gold", 10); y = c.box(min(x, 2 + W / 2), 10, max(x, 2 + W / 2), H - 2); c.shade(y, .5 if d > 0 else -.4)
    c.shade(a & (u > .3) & (u < .36), 1.4); c.shade(a & (u > .84) & (u < .9), 2)
    for x, l in ((2, 7.4), (W, 3.4)): c.rect(x, 8, x + 2, H, "copper", l); c.rect(x, 8, x + 1, H, "copper", l + 2)
    c.rect(W / 2 + 1, 8, W / 2 + 3, H, "copper", 7); c.rect(2, H - 3, 2 + W, H, "copper", 5); molding(c, 0, W + 4, 0, ((2, 8, 2), (4, 5.6, 0), (2, 7, 1)), "copper", cast=2); return c
def pol(i):
    from .west import pole
    c = K(13, H_POLE); pole(c, 6, 0, H_POLE, i); return c
def coi(i):
    from .east import coin
    c = K(52, 50); w = math.cos(i / N_COIN * math.pi); coin(c, 25.5, 24.5, 23, max(.06, abs(w))); return c
def bulb(i): c = K(13, 17); globe(c, 6, 8, 4); return c
def dead(i): c = K(13, 17); c.oval(6.5, 8, 4, 4.4, "copper", 4.6); c.oval(5.4, 7, 2.4, 2.6, "copper", 6); return c
def fire(i):
    c = K(6, 9); d = (0, 1, 0, -1)[i]; h = (6, 7, 5, 6)[i]; c.rect(2, 9 - h, 4, 9, "amber", 11); c.rect(2 + d, 8 - h, 3 + d, 10 - h, "amber", 10); c.rect(1, 6, 5, 8, "amber", 9); return c
def flag(i): c = K(24, 100); banner(c, 3, 2, 96, 18, "wine", 4); return c
TAPE = (("卡卡币", "+12"), ("金", "-3"), ("云", "+5"), ("木", "-8"), ("石", "+1"), ("茶", "+7"), ("表", "-2"), ("铜", "+9"), ("纸", "+4"), ("盐", "-1"), ("雨", "-9"), ("灯", "-5"))
def tape():
    """行情带：一整条连着的字，头尾接得上"""
    w = 780; c = room(w, 13); x = 8
    for n, v in TAPE: q = len(n) * 12; text(c, n, x + q // 2, 0, "gold", 7.6, 12, 0); x += q + 6; q = len(v) * 7; text(c, v, x + q // 2, 0, "amber" if v[0] == "+" else "leaf", 9.6 if v[0] == "+" else 7.4, 12, 0); x += q + 22
    fx.note("w", x, 0); return c.image().crop((0, 0, min(w, x), 13))
def ball3():
    """典当行门口的三只金球：两只在上，一只在下"""
    c = K(27, 28); c.rect(13, 0, 14, 5, "copper", 5); c.rect(4, 5, 23, 7, "copper", 5.6); c.rect(4, 5, 23, 6, "copper", 9)
    for x, y in ((6, 13), (21, 13), (13.5, 21)): c.oval(x, y, 5, 5, "gold", 5.4); c.oval(x - 1, y - 1, 3.6, 3.6, "gold", 7.4); c.oval(x - 1.6, y - 2, 1.6, 1.6, "gold", 10.6)
    c.rect(13, 7, 14, 16, "copper", 5); return c
def watch():
    c = K(27, 28); c.rect(13, 0, 14, 5, "gold", 6); c.oval(13.5, 6, 2.6, 2.4, "gold", 7); c.oval(13.5, 17, 9, 9, "gold", 5.4); c.oval(12.8, 16.2, 8, 8, "gold", 8); c.oval(13.5, 17, 6.4, 6.4, "amber", 9.4); c.line([(13, 17), (13, 12)], "wood", 1); c.line([(13, 17), (16, 18)], "wood", 1); return c
def sheets():
    s = {"旋转门": row(rev, N_REV, W_REV + 4, H_REV), "彩筒": row(pol, N_POLE, 13, H_POLE), "币": row(coi, N_COIN, 52, 50), "挂灯": row(bulb, 1, 13, 17), "灭灯": row(dead, 1, 13, 17), "火苗": row(fire, 4, 6, 9), "旗": row(flag, 1, 24, 100), "行情带": tape(), "三球": row(lambda i: ball3(), 1, 27, 28), "怀表": row(lambda i: watch(), 1, 27, 28)}; fx.FX.clear(); return s
def place(F):
    """给 life.json 的摆放：按种类分好"""
    o = {}
    for q in F: o.setdefault(q[0], []).append(q[1:])
    return o
def paint(o, S, F, cx, cy, t, top=False):
    d = ImageDraw.Draw(o); cut = lambda n, i, w: S[n].crop((i * w, 0, i * w + w, S[n].height))
    def put(im, x, y):
        if -im.width < x < 480 and -im.height < y < 270: o.alpha_composite(im.crop((max(0, -x), max(0, -y), im.width, im.height)), (max(0, x), max(0, y)))
    for q in F:
        k, x, y = q[0], q[1] - cx, q[2] - cy
        if (k == "needle") != top: continue
        if not (-400 < x < 500 and -120 < y < 290): continue
        ph = q[1] * .37 % 6.28
        if k == "drop": s = math.sin(t * 2.2 + ph) * .06; n = q[3] + 5; X = x + round(math.sin(s) * n); d.line((x, y, X, y + q[3]), fill=WIRE); put(S["挂灯"], X - 6, y + n - 8)
        elif k == "sign": put(S[q[3]], x - 13 + round(math.sin(t * 1.7 + ph)), y)
        elif k == "flame": put(cut("火苗", int(t * 7 + ph) % 4, 6), x - 1, y - 9)
        elif k == "revolve": put(cut("旋转门", int(t * 3 + ph) % N_REV, W_REV + 4), x - 2, y)
        elif k == "pole": put(cut("彩筒", int(t * 9) % N_POLE, 13), x - 6, y)
        elif k == "coin": put(cut("币", int(t * 4 + 1) % N_COIN, 52), x - 25, y - 24)
        elif k == "cloth": put(S["旗"].crop((0, 0, 24, 100)), x - 3, y - 2)
        elif k == "ticker":
            w = S["行情带"].width; a = int(t * 24) % w; u = 0; im = Image.new("RGBA", (q[3], 13))
            while u < q[3]: im.alpha_composite(S["行情带"].crop((a, 0, w, 13)), (u, 0)) if u < q[3] else None; u += w - a; a = 0
            put(im, x, y)
        elif k == "steam":
            r = rng(q[1]); 
            for i in range(5): u = (t * .5 + i / 5 + r.random() * .05) % 1; s = 3.4 * math.sin(math.pi * min(1, u * 1.1)); X = x + math.sin(u * 5 + ph) * 3 * u + (i % 2) * 2; s > 1 and d.ellipse((X - s, y - 4 - u * 26 - s * .7, X + s, y - 4 - u * 26 + s * .7), fill=((150, 128, 132), (128, 108, 116), (104, 88, 98))[min(2, int(u * 3))])
        elif k == "glint" and int(t * 3 + ph * 5) % 9 == 0: d.point([(x, y), (x + 1, y), (x - 1, y), (x, y - 1), (x, y + 1)], fill=(255, 236, 178))
        elif k == "needle": u = math.pi * .82; d.line((x, y, x + math.cos(u) * 15, y - math.sin(u) * 15), fill=(78, 22, 36), width=2)
    return o
