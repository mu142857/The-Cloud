#!/usr/bin/env python3
"""tools/joints_move.py：会动的件，照程序的公式拼旧、新两种接法，放大 8 倍左右并排。不开 Godot。
  python3 -B tools/joints_move.py            全部重出到 云/docs/连接处/6_会动的件/
吊桥、棚子、码头那几样用 hang_sim.py 真的踩一遍；旧的公式写在各段的 old 分支里。draw_line、转图在窗口里是光滑的，旧图照光滑的画。"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[1]; NEW = ROOT / "art/newlook"; OUT = ROOT.parent / "docs/连接处/6_会动的件"; K = 8
rnd = lambda v: math.floor(v + .5) if v >= 0 else -math.floor(-v + .5)
rgba = lambda p: Image.open(p).convert("RGBA")
hexc = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


class Pad:
    """一块 w×h 像素的地方，直接放大 8 倍画。左上角是 (x, y)。"""
    def __init__(s, x, y, w, h, bg=(74, 94, 124)): s.x, s.y, s.w, s.h = x, y, w, h; s.im = Image.new("RGBA", (w * K, h * K), bg + (255,)); s.d = ImageDraw.Draw(s.im)
    def rect(s, x, y, w, h, c): x -= s.x; y -= s.y; w > 0 and h > 0 and s.d.rectangle([x * K, y * K, (x + w) * K - 1, (y + h) * K - 1], fill=tuple(c[:3]) + (255,))
    def img(s, g, x, y): g = g.resize((g.width * K, g.height * K), 0); b = Image.new("RGBA", s.im.size); b.paste(g, (int(round((x - s.x) * K)), int(round((y - s.y) * K)))); s.im = Image.alpha_composite(s.im, b); s.d = ImageDraw.Draw(s.im)
    def smooth(s, a, b, wide, c):
        """旧的 draw_line：一条光滑的斜边长条。"""
        dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1; nx, ny = -dy / n * wide / 2, dx / n * wide / 2
        s.d.polygon([((px - s.x) * K, (py - s.y) * K) for px, py in ((a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny))], fill=tuple(c) + (255,))
    def turn(s, g, heart, at, a):
        """旧的 draw_set_transform 转图：放大以后再转，边是光滑的斜线。"""
        G = g.resize((g.width * K, g.height * K), 0); c, q = math.cos(a), math.sin(a); X, Y = (at[0] - s.x) * K, (at[1] - s.y) * K; hx, hy = heart[0] * K, heart[1] * K
        b = G.transform(s.im.size, Image.AFFINE, (c, q, hx - c * X - q * Y, -q, c, hy + q * X - c * Y), 0); s.im = Image.alpha_composite(s.im, b); s.d = ImageDraw.Draw(s.im)
    # pixel_turn.gd、pixel_draw.gd
    def bar(s, a, b, thick, c):
        ax, ay, bx, by = map(rnd, (*a, *b)); flat = abs(bx - ax) > abs(by - ay); n = max(abs(bx - ax), abs(by - ay)); back = thick // 2
        for i in range(n + 1):
            u = i / max(n, 1); x, y = rnd(ax + (bx - ax) * u), rnd(ay + (by - ay) * u); s.rect(*((x, y - back, 1, thick) if flat else (x - back, y, thick, 1)), c)
    def spin(s, g, heart, at, a):
        k = rnd(a / math.tau * 32) % 32; a = k * math.tau / 32; at = (rnd(at[0]), rnd(at[1])); r = math.ceil(max(math.hypot(x - heart[0], y - heart[1]) for x in (0, g.width) for y in (0, g.height))); A = np.array(g); o = np.zeros((2 * r, 2 * r, 4), np.uint8)
        for y in range(2 * r):
            for x in range(2 * r):
                X, Y = x + .5 - r, y + .5 - r; u, v = math.floor(X * math.cos(a) + Y * math.sin(a) + heart[0]), math.floor(Y * math.cos(a) - X * math.sin(a) + heart[1])
                if 0 <= u < g.width and 0 <= v < g.height: o[y, x] = A[v, u]
        s.img(Image.fromarray(o), at[0] - r, at[1] - r)


FONT = next((ImageFont.truetype(p, 20) for p in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Medium.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc") if Path(p).exists()), ImageFont.load_default())
def sheet(name, title, tiles):
    """tiles：[(说明, 旧, 新)]。上排旧、下排新。"""
    w = sum(o.w * K + 8 for _, o, _ in tiles) + 40; h = tiles[0][1].h * K; W = Image.new("RGB", (max(w, 640), h * 2 + 76), (24, 24, 28)); d = ImageDraw.Draw(W); d.text((8, 4), title, font=FONT, fill=(255, 230, 180)); x = 40
    d.text((8, 60 + h // 2), "旧", font=FONT, fill=(240, 120, 100)); d.text((8, 68 + h + h // 2), "新", font=FONT, fill=(140, 220, 140))
    for t, o, n in tiles: d.text((x, 34), t, font=FONT, fill=(220, 220, 220)); W.paste(o.im.convert("RGB"), (x, 62)); W.paste(n.im.convert("RGB"), (x, 70 + h)); x += o.w * K + 8
    OUT.mkdir(parents=True, exist_ok=True); W.save(OUT / f"{name}.png"); print(name, W.size); return W


# ---------------------------------------------------------------- 大秤
KIT = json.loads((NEW / "scale/零件.json").read_text())["件"]
def cel(n, i): q = KIT[n]; w, h = q["格"]; g = rgba(NEW / "scale" / q["图"]); c = q["列"]; return g.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h))
def scale_bag():
    T = []
    for t, arm, i, sag in (("刚离地·沉 2", "小钩_一袋", 8, 2), ("举到头·沉 0", "小钩_一袋", 12, 0), ("举到头·沉 2", "小钩_一袋", 12, 2), ("往盘上送·沉 1", "小钩_两袋", 14, 1), ("往回放·沉 2", "小钩_两袋", 59, 2)):
        f = KIT[arm]["逐格"][i]; bag, claw = f["袋"], f["爪"]; P = []
        for new in (0, 1):
            p = Pad(bag[0] - 22, bag[1] - 46, 46, 52); p.img(cel(arm, i), KIT[arm]["at"][0], KIT[arm]["at"][1] + sag); n = "袋_一" if arm == "小钩_一袋" else "袋_两"; q = KIT[n]["心"]
            p.img(cel(n, f["歪"] + 1), bag[0] - q[0], (min(bag[1] + sag, 399) if new else bag[1]) - q[1]); q = KIT["小爪"]["心"]; p.img(cel("小爪", f["爪格"]), claw[0] - q[0], claw[1] - q[1] + sag); P.append(p)
        T.append((t, *P))
    return sheet("大秤_袋子和爪子", "大秤：身子一起一伏，爪子跟着沉，袋子原来不跟", T)
def scale_coils():
    T = []
    for t, slack, clock, prog in (("绷紧", 0, 0, 0), ("松着·往右摆", 1, .39, 0), ("松着·往左摆", 1, 1.18, 0), ("正在拽开", .5, .39, 1)):
        P = []
        for new in (0, 1):
            p = Pad(6130, 340, 40, 34); p.img(rgba(NEW / "scale/桩.png"), *KIT["桩"]["at"]); p.rect(6135, 346, 21, 6, hexc("33181a")); p.rect(6136, 347, 19, 3, hexc("83462a")); p.rect(6136, 346, 17, 1, hexc("be8050"))
            for i in range(3):
                act = i == 2; ax, ay = 6138 + 6 * i, 349; loop = 3 + (5 if act else 2) * slack
                if act: ax += rnd(prog * 7); loop += prog * 8
                tip = (ax + rnd(slack * math.sin(clock * 4 + i)), ay + rnd(loop)); f = p.bar if new else p.smooth; ink = hexc("472021")
                f((ax - 2, ay - 3), tip, 3, ink); f((ax - 1, ay - 3), tip, 2, hexc("c9763b")); f((ax + 2, ay - 3), (tip[0] + 1, tip[1]), 2, ink); f((ax + 2, ay - 3), tip, 1, hexc("ffcb79"))
                p.rect(ax - 2, ay - 1, 5, 3, ink); p.rect(ax - 2, ay - 1, 4, 2, hexc("f4a84d")); p.rect(*tip, 2, 3, hexc("b23b23")); p.rect(*tip, 1, 2, hexc("ff9950"))
            P.append(p)
        T.append((t, *P))
    return sheet("大秤_桩上三道绳", "大秤：桩上绕着的三道绳，原来是光滑斜线", T)
def turned():
    T = []; bag = cel("袋_一", 1); weed = rgba(NEW / "areas/sand_qu_x1/props/渠尾的水草堆.png")
    for t, g, heart, k in (("袋子滚·转 40 度", bag, (13, 14), 40), ("袋子滚·转 110 度", bag, (13, 14), 110), ("水草·转 45 度", weed, (17, 10), 45), ("水草·转 -67 度", weed, (17, 10), -67.5)):
        P = []
        for new in (0, 1): p = Pad(-22, -22, 44, 44); (p.spin if new else p.turn)(g, heart, (0, 0), math.radians(k)); P.append(p)
        T.append((t, *P))
    return sheet("滚着的袋子和水草", "滚着的东西：原来直接转图，边是光滑的；现在转好了落在格子上", T)

# ---------------------------------------------------------------- 大耳朵的铃、木塞
EAR = json.loads((ROOT / "data/big_ear.json").read_text()); CORDS = [(142, 100, 62), (214, 178, 118)]
def ear():
    b = EAR["bell"]; g = rgba(NEW / "junk/铜铃.png"); T = []; n = int(b["y"] - b["top"])
    for t, off in (("摆到左头", -5), ("回来路上", -2.55), ("停着", 0), ("过去路上", 2.52), ("摆到右头", 4.52)):
        P = []
        for new in (0, 1):
            p = Pad(b["x"] - 14, b["y"] - 26, 28, 44)
            for k in range(n): p.rect(b["x"] + rnd(off * (k / ((n - 1) if new else n)) ** 1.4), b["top"] + k, 1, 1, CORDS[0 if k % 4 == 0 else 1])
            p.img(g, b["x"] - 5 + rnd(off), b["y"]); P.append(p)
        T.append((t, *P))
    return sheet("大耳朵_铃和绳", "大耳朵：绳子最下面一格和铃差一格", T)
def plug():
    s = rgba(NEW / "big_ear/水塞.png"); T = []
    for t, u in (("塞着", 0), ("刚拔·弹出去", .09), ("往回荡", .26), ("再弹", .42), ("停下", 3.)):
        P = []
        for new in (0, 1):
            p = Pad(-28, -36, 56, 54); p.img(rgba(NEW / "big_ear/缸.png").crop((68, 0, 102, 40)) if u else rgba(NEW / "big_ear/缸.png").crop((0, 0, 34, 40)), 1149 - 1166 - 11, 1990 - 2023); dx = rnd(5 * min(max(u / .12, 0), 1) ** 2 * (3 - 2 * min(u / .12, 1)) + 8 * math.sin(u * 18) * math.exp(-5.5 * u)); dy = rnd(-6 * min(u / .14, 1) ** 2 * (3 - 2 * min(u / .14, 1)) - 3 * math.sin(u * 16) * math.exp(-4 * u))
            p.img(s.crop((0, 0, 16, 14)), -5, -7)
            if new: p.rect(1, -15, 5, 4, hexc("2b1a13")); p.rect(2, -14, 3, 2, hexc("8a5230")); p.rect(2, -14, 2, 1, hexc("c08040"))
            (p.bar if new else p.smooth)((3, -12), (dx + 3, dy), 1, CORDS[0]); p.img(s.crop((16, 0, 32, 14)), dx - 5, dy - 7); P.append(p)
        T.append((t, *P))
    return sheet("大耳朵_木塞绳", "水缸木塞：绳原来是光滑斜线，上头没拴东西；现在拴在缸上一个小泥耳上", T)

# ---------------------------------------------------------------- 吊篮的拉手
def lift():
    box = NEW / "lianggou/吊篮"; parts = json.loads((box / "件.json").read_text())["parts"]; A = rgba(box / "图.png"); q = json.loads((ROOT / "data/lift.json").read_text())["places"]["凉沟码头"]["bell"]; T = []
    def cut(k, i=0): x, y, w, h = parts[k]["cell"]; return A.crop((x + i * w, y, x + i * w + w, y + h))
    for t, bell, tug, lever in (("晃到左头", -36, 0, 0), ("停着", 0, 0, 0), ("晃到右头", 36, 0, 0), ("往下拉着", 30, 5, .5), ("拉到底·杆抬起", 20, 2, 1)):
        P = []
        for new in (0, 1):
            p = Pad(2594, 2192, 44, 48); (gx, gy), (a, b) = q["grip"], q["cord"]; side = rnd(bell * .03); lk = "刹车"; p.img(cut(lk, rnd(lever * (parts[lk]["cells"] - 1))), *parts[lk]["at"])
            p.bar(a, q["ends"][rnd(lever * (parts[lk]["cells"] - 1))] if new else (b[0], b[1] - rnd(lever * 6) - (tug > 2)), 1, (140, 92, 54)); p.img(cut(q["frame"]), *parts[q["frame"]]["at"]); p.bar((gx, a[1]), (gx + (side if new else 0), gy + tug), 1, (140, 92, 54))
            h = parts["铃"]["cells"] // 2; k = min(max(rnd(bell / 9), -(h // 2)), h // 2) + h // 2; p.img(cut("铃", k), q["at"][0] + parts["铃"]["at"][0], q["at"][1] + parts["铃"]["at"][1]); p.img(cut("拉手"), gx + parts["拉手"]["at"][0] + side, gy + tug + parts["拉手"]["at"][1]); P.append(p)
        T.append((t, *P))
    return sheet("吊篮_拉手和绳", "吊篮：拉手挪一格，绳子原来不挪；弯杆抬起来，拴它的绳头原来停在半空", T)

# ---------------------------------------------------------------- 晾衣绳和布
def cloth():
    m = json.loads((ROOT / "data/maps/touch_suiwapo_new.json").read_text()); A = rgba(NEW / "touch/suiwapo/图.png"); rp = next(t for t in m["things"] if t["kind"] == "绳"); cl = [t for t in m["things"] if t["kind"] == "布"]; x, y, x1 = rp["x"], rp["y"], rp["x1"]; line = rp["line"]
    n = max(4, rnd((x1 - x) / 6)); gap = (x1 - x) / n; rest = lambda at: y + line[min(max(rnd(at - x), 0), len(line) - 1)]; T = []; most = [0, 0]
    def lerp(a, at): u = min(max((at - x) / gap, 0), n - .001); return a[int(u)] + (a[int(u) + 1] - a[int(u)]) * (u - int(u))
    p, q, drawn = [0.] * (n + 1), [0.] * (n + 1), [0] * (n + 1)
    def go(sec, held):
        for _ in range(int(sec * 60)):
            for _ in (0, 1):
                h = 1 / 120; c = 150 / gap
                for i in range(1, n):
                    if i == held: q[i] = (7 - p[i]) / h * .25; continue
                    q[i] += (c * c * (p[i - 1] - 2 * p[i] + p[i + 1]) * .25 - 60 * p[i] - 2.4 * q[i]) * h
                for i in range(1, n): p[i] += q[i] * h
            for i in range(n + 1):
                if abs(p[i] - drawn[i]) >= .62: drawn[i] = rnd(p[i])
    def shot(t):
        P = []; row = lambda at: rnd(rest(at) + lerp(drawn, at))
        for new in (0, 1):
            a = Pad(x - 6, y - 4, 62, 66); ink = hexc(rp["ink"][1:]); f, was, at = x, rnd(rest(x)), x + 1
            while at <= x1 + 1:
                yy = row(at)
                if yy != was or at > x1:
                    if new: a.rect(f, was, at - f, 1, ink); a.rect(at - 1, min(was, yy) + 1, 1, abs(yy - was) - 1 if at <= x1 else 0, ink)
                    else: a.rect(f, min(was, yy), at - f, abs(yy - was), ink) if abs(yy - was) > 1 and at - f <= 1 else a.rect(f, was, at - f, 1, ink)
                    f, was = at, yy
                at += 1
            for b in cl:
                c = m["pics"][b["pic"]]["cells"][0]; g = A.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])); bx, by = b["x"] - c[4], b["y"] - c[5]
                a.img(g, bx, by + (row(b["x"]) - rnd(rest(b["x"])) if new else rnd(lerp(p, b["x"]))))
            P.append(a)
        T.append((t, *P))
    shot("没人碰"); go(1, 2); shot("扒着上头"); go(1, 4); shot("扒着中间"); go(1, 6); shot("扒着下头"); go(.12, -1); shot("刚松开")
    return sheet("晾衣绳和布", "碎瓦坡晾衣绳：布原来按没取整的绳子挪，有几帧和画出来的绳差一格；现在按画出来的那一行挪", T)

# ---------------------------------------------------------------- 老瘪的铃、井口布条、剃头摊的斜撑
def junk():
    j = NEW / "junk"; bell, knot = rgba(j / "铜铃.png"), rgba(j / "活结.png"); T = []; ROPE = (132, 98, 72)
    for t, a, done in (("停着·松一道", 0, 1), ("摆到左·松一道", -.35, 1), ("摆到右·松一道", .35, 1), ("摆到左·松两道", -.35, 2), ("摆到右·松两道", .35, 2)):
        P = []; cord = 18 + (0, 2, 6)[done]
        for new in (0, 1):
            p = Pad(-20, -2, 40, 44); f = p.bar if new else p.smooth
            for y in range(cord): p.rect(rnd(math.sin(a) * y), y, 1, 1, ROPE)
            for y in range(bell.height): p.img(bell.crop((0, y, bell.width, y + 1)), rnd(math.sin(a) * (cord + y)) - bell.width // 2, cord + y)
            for i in (0, 1):
                y = 6 + i * 7; x = rnd(math.sin(a) * y)
                if i >= done: p.img(knot.crop((0, 0, 12, 8)), x - 5, y - 2); continue
                loose = 2 + i + rnd(math.sin(a * 5)); f((x + loose, y + 3), (x + loose, y + 7), 1, hexc("d6a16d")); f((x, y), (x + loose, y + 3), 1, ROPE)
            P.append(p)
        T.append((t, *P))
    return sheet("老瘪的铃_松开的绳头", "老瘪棚里的铜铃：松开的绳头原来是光滑斜线", T)
def vane():
    T = []; ink, brass = hexc("38191a"), hexc("efac58")
    for t, wind, tm, shake in (("没风", 0, 1., 0), ("起风", .65, 1.25, 0), ("大风·上甩", 1, 2.25, 0), ("大风·下甩", 1, 2.5, 0), ("扳梯子震铃", 0, 1.42, 1)):
        P = []
        for new in (0, 1):
            p = Pad(-40, -20, 52, 58); f = p.bar if new else p.smooth
            p.rect(-8, -3, 13, 5, ink); p.rect(-7, -2, 11, 2, hexc("925339")); p.rect(-7, -3, 9, 1, hexc("dc9960")); at = (-6, 0); pts = [at]
            for i in range(12): k = .12 + wind * 2.15 + (.14 + wind * .34) * math.sin(tm * (3 + wind * 12) - i * .65); at = (at[0] - math.sin(k) * 2.6, at[1] + math.cos(k) * 2.6); pts.append(at)
            R = [(rnd(x), rnd(y)) for x, y in pts]; col = lambda i: hexc("c34224" if i < 7 or i > 8 else "ffe6a0"); left = lambda q: (q[0] - 1, q[1])
            if new:
                for i in range(12): f(R[i], R[i + 1], 6, ink)
                for i in range(12): f(R[i], R[i + 1], 4, col(i))
                for i in range(12): f(left(R[i]), left(R[i + 1]), 1, hexc("ff9951"))
            else:
                for i in range(12): f(R[i], R[i + 1], 6, ink); f(R[i], R[i + 1], 4, col(i)); f(left(R[i]), left(R[i + 1]), 1, hexc("ff9951"))
            p.rect(-7, -4, 3, 6, brass); s = rnd(math.sin(tm * 18) * (3 if shake else wind * 2)); f((0, 0), (s, 9), 2, ink)
            p.rect(s - 3, 6, 6, 6, ink); p.rect(s - 2, 7, 4, 4, hexc("ae642c")); p.rect(s - 2, 7, 2, 3, brass); p.rect(s - 4, 11, 8, 1, brass); p.rect(s - 1, 12, 2, 2, ink); P.append(p)
        T.append((t, *P))
    return sheet("井口_布条和铃", "井口旧布条、铃绳：原来一节节光滑斜块", T)
def brace():
    T = []; ink = hexc("382020")
    for t, (x0, x1) in (("左边那根", (8534 - 47, 8534 + 36)), ("右边那根", (8680 + 35, 8680 - 29))):
        P = []
        for new in (0, 1):
            a, b = (x0, 1136 + 44), (x1, 1136 + 5); p = Pad(min(x0, x1) - 8, 1134, abs(x1 - x0) + 16, 54); f = p.bar if new else p.smooth
            p.rect(a[0] - 6, a[1] - 4, 12, 9, hexc("361b1a")); p.rect(a[0] - 6, a[1] - 5, 12, 2, hexc("976346")); f(a, b, 7 if new else 6, ink); p.rect(a[0] - 1, a[1] - 1, 2, 2, hexc("d69b67")); f((a[0], a[1] - 2), (b[0], b[1] - 2), 2 if new else 1, hexc("855339"))
            p.rect(min(8534, 9999), 1136, 146, 5, hexc("6b4430")); P.append(p)
        T.append((t, *P))
    return sheet("剃头摊_斜撑", "集市剃头摊底下两根斜撑：原来是光滑斜线（板面用一块平色代替）", T)

# ---------------------------------------------------------------- 吊桥、棚子、码头、屋里挂着的：旧新两份 hang_sim 一起跑，同一个人同样地踩
OLD = "5956aefc5"
def _sim(old):
    import types
    sys.path.insert(0, str(ROOT / "tools")); p = ROOT / "tools/hang_sim.py"; src = subprocess.run(["git", "show", f"{OLD}:./tools/hang_sim.py"], cwd=ROOT, capture_output=True, text=True, check=True).stdout if old else p.read_text()
    m = types.ModuleType("hang_old" if old else "hang_new"); m.__file__ = str(p); a, sys.argv = sys.argv, ["hang_sim.py", "查"]; exec(compile(src, str(p), "exec"), m.__dict__); sys.argv = a; return m
def _paper(H, t, box):
    p = H.Paper(*box); f = H.Paper(*box); t.paint(p, f); p.a[f.ok] = f.a[f.ok]; p.ok |= f.ok; return p
def hang(names, name, title, w=52, h=44):
    from scipy import ndimage as nd
    pieces = lambda ok: nd.label(ok, np.ones((3, 3)))
    O, N = _sim(1), _sim(0); import hang_town as HT
    town = HT.load(); atlas = HT.H.ATLAS; T = []
    for n in names:
        lst = O.THINGS if any(d["name"] == n for d in O.THINGS) else town; d = next(d for d in N.THINGS + town if d["name"] == n); d = json.loads(json.dumps(d))
        for g in d.get("bits", []): g.setdefault("late", 0.)
        pair = []; keep = O.ATLAS, N.ATLAS
        if lst is town: O.ATLAS = N.ATLAS = atlas
        for H in (O, N): host = H.Host(); pair.append((H, host, H.MAKE[d["type"]](d, host)))
        P = []
        class R:
            def cell(s, c, x, y): P.append((x, y, x + c[2], y + c[3]))
            def rect(s, x, y, w, h, c): P.append((x, y, x + w, y + h))
            def px(s, x, y, c): P.append((x, y, x + 1, y + 1))
        r = R(); pair[0][2].paint(r, r); a = np.array(P); bx = int(a[:, 0].min()) - 16, int(a[:, 1].min()) - 16; box = (*bx, int(a[:, 2].max()) + 16 - bx[0], int(a[:, 3].max()) + 24 - bx[1])
        rest = _paper(O, pair[0][2], box); n0 = pieces(rest.ok)[1]; best = None; x0, x1 = d.get("x0", box[0] + 16), d.get("x1", box[0] + box[2] - 16); x = x0 - 20
        for i in range(720):
            q = i / 60; vx = 150 if q < 3 else 0 if q < 4 else -225 if q < 7 else 0 if q < 8 else 225; x = min(max(x + vx / 60, x0 - 15), x1 + 15); hit = 400. if i % 75 == 60 else 0.; g = not 50 < i % 75 < 60; F = []
            for H, host, t in pair:
                try: y = t.stand(x)
                except Exception: y = d.get("y", box[1] + box[3])
                if d["type"] == "bridge": y = t.line(x) if x0 <= x <= x1 else y
                elif d["type"] == "deck": y = t.line(x)
                elif d["type"] in ("shed", "bough"): y = d["y"]
                host.me.update(x=x, y=y, vx=vx, vy=0, ground=g, hit=hit, climb=None, jumped=False); t.step(1 / 60)
            if i % 2: continue
            F = [_paper(H, t, box) for H, _, t in pair]; lab, k = pieces(F[0].ok)
            if k <= n0: continue
            size = np.bincount(lab.ravel()); j = pieces(F[1].ok)[1]
            if j <= n0 and (best is None or k > best[0]):
                was = sorted(np.bincount(pieces(rest.ok)[0].ravel())[1:]); c = next((c for c in sorted(range(1, k + 1), key=lambda c: size[c]) if size[c] not in was), 1); ys, xs = np.where(lab == c); best = (k, F, int(xs.mean()), int(ys.mean()))
        O.ATLAS, N.ATLAS = keep
        if best is None: print("没找到断的", n); continue
        _, F, cx, cy = best; tiles = []
        for p in F:
            a = np.dstack([p.a, p.ok * 255]).astype(np.uint8); b = Pad(cx - w // 2, cy - h // 2, w, h); b.img(Image.fromarray(a), 0, 0); tiles.append(b)
        T.append((n, *tiles))
    return sheet(name, title, T) if T else None
def bridges(): return hang(["沟口的老吊桥", "葡萄桥", "菜墙到茶棚", "姥姥家到吊床"], "吊桥", "吊桥：踩陡了，绳子一截一截断开")
def sheds(): return hang(["茶棚", "盆码头", "屋里吊着_liang", "屋里吊着_yao"], "棚子_码头_屋里挂的", "茶棚压棚石、码头上的东西、屋里挂的：一沉一晃就裂开")
def umbrella():
    T = []; g = rgba(ROOT / "art/jing/前/前景_伞_动.png")
    for t, y0 in (("接口", -26), ("再往上", -120)):
        P = []
        for new in (0, 1):
            p = Pad(60, y0, 44, 52); p.img(g, 7, 0)
            if new: [p.img(g.crop((73, 5, 76, 15)), 80, y) for y in range(-365, 5, 10)]
            else: p.smooth((80, -360), (80, 2), 1, hexc("78432e")); p.smooth((81, -360), (81, 2), 1, hexc("381c18"))
            P.append(p)
        T.append((t, *P))
    return sheet("集市大伞_吊绳", "集市前景大伞：往上接的绳原来细一格、偏半格", T)
def _mend(name, box, flat):
    """torn_fix.py 还回去以前和以后，同样推到 flat 那么歪。旧的从 git 里拿。box：相对会动那张的左上角"""
    import swing, io; P = []
    get = lambda f, new: (ROOT / f).read_bytes() if new else subprocess.run(["git", "show", f"{OLD}:./{f}"], cwd=ROOT, capture_output=True, check=True).stdout
    for new in (0, 1):
        s = get("data/maps/sand_jing.json", new).decode(); d = lambda n: json.JSONDecoder().raw_decode(s, s.rindex('{"layer"', 0, s.index(f'"pic": "res://planets/art/jing/{n}.png"')))[0]; op = lambda n: Image.open(io.BytesIO(get(f"art/jing/{n}.png", new))).convert("RGBA")
        o = d(name + "_动"); p = Pad(*box); m = 30; q = json.loads(json.dumps(o["hang"]))
        for b in q["bits"]: b["at"][0] += m
        if f'"pic": "res://planets/art/jing/{name}.png"' in s: b = d(name); p.img(op(name), b["at"][0] - o["at"][0], b["at"][1] - o["at"][1])
        p.img(swing.pose(op(name + "_动"), (o["size"][0] + 2 * m, o["size"][1] + 8), q, None, 0, flat), -m, 0); P.append(p)
    return P
def torn():
    """挨着的两件切错了边，一晃裂出一条直缝"""
    J = [("灯笼·左边一对", "新/集/摊_灯笼", (32, -2, 40, 40), -1.), ("灯笼·右边一对", "新/集/摊_灯笼", (84, -2, 40, 40), 1.), ("点着的灯笼", "新/集/摊_灯笼_点着", (32, -2, 40, 40), -1.), ("席檐·葫芦上头", "前/席檐", (276, 90, 40, 40), 1.), ("晾着的两张信", "新/集/写信的晾信绳", (68, -4, 40, 40), 1.), ("草药架·右头", "新/集/药铺顶的草药架", (108, 6, 40, 40), 1.)]
    return sheet("拆错的边", "一张图拆成几件，边上几格切给了旁边那件：还回去", [(t, *_mend(n, b, f)) for t, n, b, f in J])
def _was(f, new):
    import io
    return Image.open(io.BytesIO((ROOT / f).read_bytes() if new else subprocess.run(["git", "show", f"{OLD}:./{f}"], cwd=ROOT, capture_output=True, check=True).stdout)).convert("RGBA")
def second():
    """第二轮：闸板右边的门柱、沟上板的板头、斜板底下那截搭板、吊床的绳和布角"""
    T = []; areas = {b["id"]: b["at"] for b in json.loads((ROOT / "data/maps/sand.json").read_text())["blocks"]}; X, Y = areas["sand_qu_x3"]; J = json.loads((NEW / "wet_gate.json").read_text()); P = []
    for new in (0, 1):
        p = Pad(3882, -1072, 40, 60); g = _was("art/newlook/wet_gate.png", new); L = lambda n: p.img(rgba(NEW / f"areas/sand_qu_x3/{n}.png").crop((3882 - X, -1072 - Y, 3922 - X, -1012 - Y)), 3882, -1072)
        L("cliff"); [p.img(g.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])), *J["at"][n]) for n in ("frame", "board") for c in J["cells"][n][:1]]; L("main"); P.append(p)
    T.append(("湿印子闸板右边", *P)); O, N = _sim(1), _sim(0); here = "art/newlook/踩上去会动/陶瓦镇/"; D = {t["name"]: t for t in json.loads((ROOT / here / "件.json").read_text())["things"]}
    for t, n, x, box in (("沟上板 4592，踩着", "沟上板", 4590, (4572, 386, 40, 60)), ("沟上板 4752，踩着", "沟上板", 4752, (4732, 386, 40, 60)), ("斜板底下的搭板", "搭板", None, (856, 246, 40, 60))):
        P = []
        for new in (0, 1):
            N.ATLAS = np.array(_was(here + "图.png", new)); h = N.Host(); d = N.Deck(D[n], h)
            if x:
                h.me.update(x=x, y=d.stand(x), ground=True)
                for _ in range(90): d.step(1 / 60)
            q = N.Paper(*box); q.a[:] = (74, 94, 124); d.paint(q, q); p = Pad(*box); p.img(Image.fromarray(q.a), *box[:2])
            if n == "搭板": p.img(rgba(next((NEW / "areas").glob("*/houses/pi/屋身.png"))), 586, 206)
            P.append(p)
        T.append((t, *P))
    N = _sim(0); bed = "art/newlook/lianggou/踩上去会动/图.png"; Ls = N.layers(["半腰"])
    for t, n, x, left in (("吊床1 左角，落地压到底", "吊床1", 2089, 1), ("吊床1 右角，落在边上", "吊床1", 2112, 0), ("吊床3 右角，落在边上", "吊床3", 2314, 0)):
        P = []; d = next(d for d in N.THINGS if d["name"] == n); x0 = d["x0"] - 14 if left else d["x1"] - 26
        for new in (0, 1):
            M = N if new else O; M.ATLAS = np.array(_was(bed, new)); h = M.Host(); o = M.Bridge(d, h); h.me.update(x=x, y=1524, ground=True, hit=600); low = (0,)
            for _ in range(60):
                o.step(1 / 60); h.me["hit"] = 0; e = o.at(o.p, x0 + (16 if left else 24))
                if e > low[0]: low = (e, o.p[:], o.hop[:])
            o.p, o.hop = low[1:]; q = N.scene(Ls, ["半腰"], d["x0"] - 200, 1400); o.paint(q, q); p = Pad(x0, 1490, 40, 60); p.img(Image.fromarray(q.a), d["x0"] - 200, 1400); P.append(p)
        T.append((t, *P))
    return sheet("第二轮_闸板_板头_吊床", "第二轮修的：门柱、板头、吊床绳角", T)
def snapped():
    """四座吊桥掉了一块板的口子：齐切的板头改成断茬。踩在口子边上的样子。旧的 = 第二轮提交那一版"""
    global OLD
    T = []; keep = OLD; OLD = "e988e8af7"; N = _sim(0); here = "art/newlook/lianggou/踩上去会动/"; J = [json.loads(subprocess.run(["git", "show", f"{OLD}:./{here}件.json"], cwd=ROOT, capture_output=True, check=True).stdout), json.loads((ROOT / here / "件.json").read_text())]; A = [np.array(_was(here + "图.png", new)) for new in (0, 1)]; OLD = keep
    for n, x in (("菜墙到茶棚", 1563), ("茶棚到姐妹家", 1971), ("姥姥家到吊床", 1918), ("葡萄桥", 2191)):
        for her in (0, 1) if n == "菜墙到茶棚" else (0,):
            P = []
            for new in (0, 1):
                N.ATLAS = A[new]; h = N.Host(); d = next(t for t in J[new]["things"] if t["name"] == n); o = N.Bridge(d, h); y = int(o.line(x)); box = (x - 20, y - 26, 46, 48)
                if her:
                    h.me.update(x=x - 8, y=o.line(x - 8), ground=True, hit=250)
                    for _ in range(70): o.step(1 / 60); h.me["hit"] = 0
                q, f = N.Paper(*box), N.Paper(*box); q.a[:] = (150, 170, 110); o.paint(q, f); q.a[f.ok] = f.a[f.ok]; p = Pad(*box); p.img(Image.fromarray(q.a), *box[:2]); P.append(p)
            T.append((n + ("，踩着" if her else ""), *P))
    return sheet("吊桥_掉了的那块板", "吊桥掉了一块板的口子：齐刀切改成断茬，口子里挂一截断板", T)
def hung():
    """一行行错开的布、绳头、草药、大藤：不补和补，推到同一头。"""
    sys.path.insert(0, str(ROOT / "tools")); import sway_knit as W; T = []; jobs = []
    from scipy import ndimage as nd
    cnt = lambda ok: nd.label(ok, np.ones((3, 3)))
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("hang"), dict) and "bits" in o["hang"] and "pic" in o: jobs.append((o["pic"], o["hang"]["bits"]))
            for v in o.values(): walk(v)
        elif isinstance(o, list): [walk(v) for v in o]
    walk(json.loads((ROOT / "data/maps/sand_jing.json").read_text())); jobs = dict(jobs)
    want = [("染线_动", "/前/染线_动.png", 1), ("织巢枝_动", "/织巢枝_动.png", 2), ("药铺顶草药架", "", 0), ("收摊伞架", "/收摊_伞架_动.png", 3), ("前景鱼干", "/前景_鱼干_动.png", 0)]
    for t, tail, n in want:
        if not tail: T.append((t, *_mend("新/集/药铺顶的草药架", (-8, 2, 40, 40), 1.))); continue
        pic, bits = next((k, v) for k, v in jobs.items() if k.endswith(tail) and "/晚/" not in k); b = bits[n]; x, y, w, h = map(int, b["cell"]); im = np.array(rgba(ROOT / pic.replace("res://planets/", "")))[y:y + h, x:x + w]; ok = im[..., 3] > 127; weak = set(W.weak(ok)); n0 = cnt(ok)[1]; best = None
        soft = b["kind"] == "布"; most = b["most"] + min(max(b["long"] * (.14 if soft else .09), 1.5), 7 if soft else 5)
        for amp in (1, -1, .6, -.6, .3, -.3):
            off = [math.floor(amp * most * (min(max((j - b["hold"]) / max(b["long"], 1), 0), 1) ** (1.3 if soft else 1)) + .5) for j in range(h)]; F = []
            for new in (0, 1):
                g = np.zeros((h, w + 40, 4), np.uint8)
                for j in range(h):
                    for k in ([*range(off[j - 1], off[j], 1 if off[j] > off[j - 1] else -1)] if new and j and off[j] != off[j - 1] and j - 1 in weak else []) + [off[j]]: m = ok[j]; g[j, 20 + k:20 + k + w][m] = im[j][m]
                F.append(g)
            lab, c = cnt(F[0][..., 3] > 127)
            if c > n0 and (best is None or c > best[0]): z = np.bincount(lab.ravel())[1:]; q = int(np.argsort(z)[0]) + 1; ys, xs = np.where(lab == q); best = (c, F, int(xs.mean()), int(ys.min()))
        if not best: print("没找到断的", t); continue
        P = []
        for g in best[1]: p = Pad(best[2] - 20, best[3] - 18, 40, 40); p.img(Image.fromarray(g), 0, 0); P.append(p)
        T.append((t, *P))
    return sheet("挂着的布和绳头", "挂着的细绳、草药、枝条：一歪就断的地方接住", T)
ALL = (hung, torn, second, snapped, umbrella, scale_bag, scale_coils, turned, ear, plug, lift, cloth, junk, vane, brace, bridges, sheds)

def all_in_one():
    """每张里挑坏得最明显的一格，拼成 旧新并排_8倍.png"""
    pick = [("吊桥", 3, 52), ("吊桥", 1, 52), ("棚子_码头_屋里挂的", 0, 52), ("棚子_码头_屋里挂的", 1, 52), ("挂着的布和绳头", 0, 40), ("挂着的布和绳头", 2, 40), ("集市大伞_吊绳", 0, 44), ("吊篮_拉手和绳", 4, 44), ("大秤_袋子和爪子", 0, 46), ("大耳朵_木塞绳", 1, 56), ("井口_布条和铃", 0, 52), ("老瘪的铃_松开的绳头", 4, 40), ("拆错的边", 0, 40), ("第二轮_闸板_板头_吊床", 5, 40)]
    tiles = []
    for n, i, w in pick:
        im = Image.open(OUT / f"{n}.png"); h = (im.height - 76) // 2; x = 40 + i * (w * K + 8); W = min(w * K, 416); H = 312; top = max(0, (h - H) // 2); t = Image.new("RGB", (416, H * 2 + 40), (24, 24, 28))
        t.paste(im.crop((x, 62 + top, x + W, 62 + top + min(H, h))), (0, 30)); t.paste(im.crop((x, 70 + h + top, x + W, 70 + h + top + min(H, h))), (0, 38 + H)); ImageDraw.Draw(t).text((0, 2), n.replace("_", "·"), font=FONT, fill=(255, 230, 180)); tiles.append(t)
    W = Image.new("RGB", (40 + 7 * 424, 40 + 2 * (tiles[0].height + 12)), (24, 24, 28)); d = ImageDraw.Draw(W); d.text((8, 6), "会动的件：每格上面是旧的，下面是新的，放大 8 倍", font=FONT, fill=(255, 230, 180))
    for k, t in enumerate(tiles): W.paste(t, (20 + k % 7 * 424, 40 + k // 7 * (t.height + 12)))
    W.save(OUT / "旧新并排_8倍.png"); print("旧新并排_8倍", W.size)
if __name__ == "__main__":
    names = sys.argv[1:]
    for f in ALL:
        if not names or f.__name__ in names: f()
    if not names or "all_in_one" in names: all_in_one()
