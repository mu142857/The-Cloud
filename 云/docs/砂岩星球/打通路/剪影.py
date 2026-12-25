#!/usr/bin/env python3
"""大喝水的、大耳朵的黑块剪影，放进真画面。先跑 cloud_steam 的 town_map.py / lianggou_look.py 截底图，再：python 剪影.py 底图文件夹 → 剪影_两台大机器.png、剪影_小耳朵和滑子.png"""
import sys, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
S = Path(sys.argv[1]); H = Path(__file__).resolve().parent
F = lambda n: ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", n)
BLACK, MID, EYE = (30, 20, 24), (58, 38, 40), (255, 206, 84)
class Body:
    def __init__(s): s.m = Image.new("L", (480, 270), 0); s.d = ImageDraw.Draw(s.m)
    def el(s, x, y, a, b): s.d.ellipse([x - a, y - b, x + a, y + b], fill=255); return s
    def po(s, *p): s.d.polygon(p, fill=255); return s
    def tube(s, pts, w0, w1):
        for i in range(61):
            t = i / 60 * (len(pts) - 1); k = min(int(t), len(pts) - 2); f = t - k; r = w0 + (w1 - w0) * i / 60
            s.el(pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f, r, r)
        return s
    def put(s, im, rim, dx, dy, face=(0, 0)):
        im.paste(BLACK, (0, 0), s.m)
        inner = ImageChops.multiply(s.m, ImageChops.offset(s.m, -dx * 7, -dy * 7)); lit = ImageChops.subtract(s.m, inner); im.paste(MID, (0, 0), lit)
        edge = ImageChops.subtract(s.m, ImageChops.offset(s.m, -dx, -dy)); im.paste(rim, (0, 0), edge)
def eye(im, x, y, r, dx=0, dy=0):
    d = ImageDraw.Draw(im); d.ellipse([x - r, y - r, x + r, y + r], fill=EYE); d.ellipse([x + dx - r // 2, y + dy - r // 2, x + dx + r // 2, y + dy + r // 2], fill=BLACK)
def girl(im, x, foot): ImageDraw.Draw(im).rounded_rectangle([x - 5, foot - 40, x + 5, foot], 4, fill=(236, 92, 76))
def pump(full, dead=False):
    im = Image.open(S / "a_ta.png").convert("RGB"); d = ImageDraw.Draw(im); h = {0: 62, 1: 84}[full] if not dead else 34; w = 78 + 10 * full if not dead else 92; cy = 196 if not dead else 214; b = Body()
    b.el(312, cy, w, h if not dead else 26); b.po((240, 244), (262, cy), (366, cy), (384, 196), (300, 222), (262, 240))
    if dead: b = Body().tube([(258, 232), (300, 214), (350, 200), (392, 182), (418, 174)], 17, 9).el(330, 200, 44, 16)      # 瘫在东边台阶上
    PIT = [(0, 0), (480, 0), (480, 160), (440, 168), (420, 182), (405, 192), (390, 204), (360, 214), (320, 227), (252, 244), (225, 244), (200, 237), (145, 218), (60, 170), (0, 160)]
    pit = Image.new("L", (480, 270), 0); ImageDraw.Draw(pit).polygon(PIT, fill=255)                         # 坑外头是土，身子露不出来
    if not dead: b.tube([(262, cy - 12), (232, 158), (206, 176), (200, 196)], 13, 9); b.tube([(200, 196), (200, 222)], 9, 10); b.po((186, 230), (190, 218), (210, 218), (214, 230))
    else: b.tube([(258, 226), (236, 226), (212, 230)], 8, 8)
    b.m = ImageChops.multiply(b.m, pit); b.d = ImageDraw.Draw(b.m)
    b.put(im, (255, 214, 150), -1, -1); top = cy - (h if not dead else 26)
    for k, ry in enumerate((.35, .68) if not dead else ()): d.arc([312 - w, cy - (h if not dead else 26) * ry, 312 + w, cy + 30], 195, 345, fill=(84, 54, 50))      # 肚皮上的箍，松了就皱
    if not dead:
        for k in range(-3, 4):                                                                                # 被顶开的桥板
            a = k * .19; x = 312 + math.sin(a * 1.6) * (w + 3); y = cy - math.cos(a * 1.6) * (h + 3); c, s_ = math.cos(a * 1.5), math.sin(a * 1.5)
            d.line([x - 11 * c, y - 11 * s_, x + 11 * c, y + 11 * s_], fill=(96, 52, 40), width=4); d.line([x - 11 * c, y - 11 * s_ - 2, x + 11 * c, y + 11 * s_ - 2], fill=(240, 190, 130))
        eye(im, 268, cy - 22, 8, -3, 3); d.rectangle([187, 226, 213, 232], fill=(150, 116, 76))                 # 滤网
        for x in range(189, 213, 4): d.line([x, 226, x, 232], fill=(60, 40, 34))
    else:
        d.line([284, 208, 294, 204], fill=(150, 116, 76), width=2)
        for x in (300, 330, 360): d.arc([x - 14, 184 - (x - 330) // 4, x + 14, 214 - (x - 330) // 4], 200, 300, fill=(84, 54, 50))
    d.ellipse([128, 184, 160, 220], fill=(92, 44, 40)); d.arc([128, 184, 160, 220], 190, 330, fill=(240, 170, 120)); girl(im, 116, 205); return im
def horn(im, path, w0, a, flat=.42, n=9, rim=(236, 240, 190), light=(1, -1), inside=True, stretch=0.):
    """喇叭花：path 从脖子到花口，a 花口半宽，flat 花口压扁多少，n 几个褶。inside = 看得见里头"""
    B = Body(); B.tube(path[:-1] + [tuple((p + q) / 2 for p, q in zip(path[-2], path[-1]))], w0, w0 * 1.15); (x0, y0), (mx, my) = path[-2], path[-1]; L = math.hypot(mx - x0, my - y0); ux, uy = (mx - x0) / L, (my - y0) / L; vx, vy = -uy, ux
    left, right = [], []
    for k in range(21):
        t = k / 20; r = w0 + (a - w0) * t ** 2.7; x, y = x0 + (mx - x0) * t, y0 + (my - y0) * t; left.append((x + vx * r, y + vy * r)); right.append((x - vx * r, y - vy * r))
    edge = []
    for k in range(120):
        f = k / 120 * math.tau; s = 1 + (.07 + stretch) * math.cos(n * f); edge.append((mx + vx * a * math.cos(f) * s + ux * a * flat * math.sin(f) * s, my + vy * a * math.cos(f) * s + uy * a * flat * math.sin(f) * s))
    B.po(*(left + right[::-1])); B.po(*edge); B.put(im, rim, *light)
    if not inside: return
    d = ImageDraw.Draw(im); tx, ty = mx - ux * a * flat * .35, my - uy * a * flat * .35
    for k in range(n):                                                                                        # 一褶一片，亮暗隔开
        m = [edge[(k * 120 // n + j) % 120] for j in range(120 // n + 2)]; h = len(m) // 2
        d.polygon([(tx, ty)] + m[:h + 1], fill=(112, 66, 58)); d.polygon([(tx, ty)] + m[h:], fill=(78, 44, 44))
    for k in range(n): p = edge[(k * 120 // n + 60 // n) % 120]; d.line([(tx, ty), p], fill=(46, 28, 32))
    d.line(edge + edge[:1], fill=rim); r = a * .24; d.ellipse([tx - r, ty - r * .8, tx + r, ty + r * .8], fill=(16, 10, 14))
def shell(im, x, y, r, light=(1, -1)):
    Body().el(x, y, r, r * .88).put(im, (236, 240, 190), *light); d = ImageDraw.Draw(im)
    for k, q in enumerate((.72, .46, .22)): d.arc([x - r * q + k, y - r * q * .88, x + r * q + k, y + r * q * .88], 30, 330, fill=(96, 62, 56), width=2 if k == 0 else 1)
def ear(state):
    im = Image.open(S / ("a_er3.png" if state == 2 else "a_er.png")).convert("RGB"); d = ImageDraw.Draw(im)
    if state < 2:                                                                                             # 趴在木楼梯中间：0 朝下听，1 朝上听姥姥家
        Body().tube([(184, 222), (208, 203), (238, 178), (270, 150)], 5, 11).put(im, (236, 240, 190), 1, -1); shell(im, 240, 148, 33)
        horn(im, [(222, 168), (206, 158), (190, 164), (152, 192)] if state == 0 else [(220, 168), (200, 152), (198, 124), (236, 88)], 7, 44); girl(im, 104, 254)
    else:                                                                                                     # 花口整个套在缸上，褶子垂下来，拔不出来
        shell(im, 236, 180, 30); Body().tube([(196, 204), (226, 204), (262, 203)], 6, 7).put(im, (236, 240, 190), 1, -1)
        d.rounded_rectangle([152, 170, 184, 209], 9, fill=(132, 66, 46)); d.line([184, 178, 184, 200], fill=(214, 140, 92))
        horn(im, [(214, 192), (200, 160), (182, 142), (168, 142), (168, 184)], 7, 27, .22, 7, inside=False)
        for x in (149, 157, 179, 187): d.line([168 + (x - 168) * .45, 166, x, 186], fill=(84, 54, 50))
        girl(im, 98, 209)
    return im
def small(state):
    """小耳朵：巴掌大，没有眼睛，一根细管吊在洞顶。0 垂着听，1 冲着响的地方竖起来，2 尖叫"""
    im = Image.open(S / "q.png").convert("RGB"); d = ImageDraw.Draw(im); R = (236, 170, 128)
    d.line([(60, 82), (96, 88), (130, 92), (170, 80), (230, 73), (300, 72)], fill=BLACK, width=3); d.line([(60, 80), (96, 86), (130, 90), (170, 78), (230, 71), (300, 70)], fill=(110, 66, 58))
    for x, y in ((90, 86), (170, 79), (240, 72)): d.rectangle([x - 2, y - 5, x + 2, y + 3], fill=(96, 58, 48))               # 管子钉在洞顶
    Body().el(130, 96, 8, 6).put(im, R, -1, -1)
    if state == 0: horn(im, [(130, 98), (132, 108), (131, 114), (128, 128)], 3, 11, .3, 7, R, (-1, -1)); girl(im, 232, 189)
    if state == 1: horn(im, [(130, 98), (128, 112), (138, 118), (160, 128)], 3, 17, .5, 7, R, (-1, -1)); girl(im, 206, 189)
    if state == 2:
        horn(im, [(130, 98), (122, 112), (136, 116), (164, 130)], 5, 23, .62, 9, R, (-1, -1), stretch=.07)
        for k, (x, y) in enumerate(((190, 136), (200, 148), (188, 152), (214, 146), (210, 162), (226, 158))): d.line([x, y, x + 9 + k, y + 4 + k // 2], fill=(214, 160, 124))   # 喷出来的灰
        girl(im, 246, 189)
    return im
def slider(state):
    """滑子：铁壳里两只轮子夹着绳，底下一只大眼睛，后脑勺是一整块铁皮。0 往右滑，1 到头转身，2 看见了"""
    im = Image.open(S / "v.png").convert("RGB"); d = ImageDraw.Draw(im); R = (250, 238, 190); x = 226; rope = 114
    if state != 1:                                                                                            # 只看前头，淡淡一片
        lay = Image.new("L", im.size, 0); ImageDraw.Draw(lay).polygon([(x + 14, 146), (x + 164, 176), (x + 164, 232), (x + 104, 232)], fill=70 if state == 0 else 120); im.paste((255, 226, 130), (0, 0), lay)
    B = Body(); B.po((x - 24, rope - 8), (x - 20, rope - 13), (x + 20, rope - 13), (x + 24, rope - 8), (x + 24, rope + 3), (x + 12, rope + 9), (x - 12, rope + 9), (x - 24, rope + 3)); drop = 0 if state < 2 else 8
    B.tube([(x, rope + 6), (x + (-3 if state == 0 else 0), rope + 16), (x, rope + 24 + drop)], 4, 5)
    if state == 1: B.el(x, 148, 14, 15).put(im, R, -1, -1); d.ellipse([x - 5, 139, x + 9, 159], fill=EYE); d.rectangle([x - 6, 138, x + 10, 149], fill=BLACK); d.line([x - 5, 149, x + 9, 149], fill=(120, 84, 60))
    else:
        B.el(x + 1, 148 + drop, 17, 16).po((x - 22, 133 + drop), (x + 6, 130 + drop), (x + 2, 166 + drop), (x - 20, 163 + drop)); B.put(im, R, -1, -1)
        for y in (138, 146, 154): d.line([x - 18, y + drop, x - 4, y + drop], fill=(84, 54, 50))               # 后脑勺的铁皮百叶，瞎的
        eye(im, x + 9, 148 + drop, 10 if state == 0 else 13, 3, 3)
    for q in (-14, 14): d.ellipse([x + q - 5, rope - 9, x + q + 5, rope + 1], fill=(120, 84, 60)); d.ellipse([x + q - 3, rope - 7, x + q + 3, rope - 1], fill=BLACK); d.point((x + q, rope - 4), fill=(220, 180, 120))   # 轮子包在铁壳里
    girl(im, {0: 172, 1: 172, 2: 316}[state], 230); return im
def sheet(P, name, note, box=None):
    W, HH = 960, 600; rows = (len(P) + 1) // 2; out = Image.new("RGB", (W * 2 + 60, HH * rows + 80), (246, 232, 212)); q = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(P): x, y = 20 + (i % 2) * (W + 20), 20 + (i // 2) * HH; q.text((x, y + 6), t, font=F(28), fill=(62, 36, 40)); out.paste((im.crop(box) if box else im).resize((960, 540), 0), (x, y + 46))
    q.text((20, HH * rows + 28), "红色小人是她的大小（10×40）。" + note, font=F(26), fill=(62, 36, 40)); out.save(H / name)
sheet([(pump(0), "大喝水的 · 吸：肚子瘪，草和泥糊在滤网上"), (pump(1), "大喝水的 · 吐：肚子鼓，桥板全被顶起来"), (pump(0, True), "大喝水的 · 清掉以后：瘫成一张皮，两边走得过去"), (ear(0), "大耳朵 · 朝下听水帘台，花口又薄又大，边上一直在抖"), (ear(1), "大耳朵 · 转上去听姥姥家，这时候可以推缸"), (ear(2), "大耳朵 · 清掉以后：花口套在响着的缸上，拔不出来")], "剪影_两台大机器.png", "只定大小、位置和怎么动，画的人从头重画。")
a, b = (60, 70, 300, 205), (120, 100, 360, 235)
E = [(small(0), a), (slider(0), b), (small(1), a), (slider(1), b), (small(2), a), (slider(2), b)]
T = ["小耳朵 · 垂着听，没有眼睛", "滑子 · 往右滑，只看前头，她跟在背后没事", "小耳朵 · 冲着响的地方竖起来，花口张开", "滑子 · 到头停一下，眼睛闭一半再转身", "小耳朵 · 醒了，花口翻开，喷一口气", "滑子 · 看见了，脖子伸长，眼睛瞪大"]
sheet([(im.crop(c), t) for (im, c), t in zip(E, T)], "剪影_小耳朵和滑子.png", "放大到两倍，看得清姿势。小耳朵的细管一路接到大喝水的。")
