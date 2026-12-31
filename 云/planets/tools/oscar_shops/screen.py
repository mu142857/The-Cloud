"""偷窃界面和典当行柜台的样子。界面照 scripts/steal_game.gd 的数拼（960×540，一格 = 游戏里半格），框、按键、怀表、手套都是砂岩星现成的；
换掉的只有五样：背后的店、对方的半身像、包里子、东西、台词。典当行柜台沿用同一条半身像。"""
import json, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oscar_look.kit import K
from oscar_shops import book, ui, faces as FA, bags, things, reach
import math
P = Path(__file__).resolve().parents[2]; ST = P / "art/steal"
art = lru_cache(None)(lambda n: Image.open(ST / f"{n}.png").convert("RGBA")); inside = lru_cache(None)(lambda k: bags.BAG[k]().out()); icon = lru_cache(None)(things.icon); face = lru_cache(None)(FA.bust)
TEXT, DIM, WARM, WARN, OK = "#dfe8e2", "#8fa69a", "#e8b860", "#e0705a", "#8fc4a2"
# ---------------------------------------------------------------- 背后的店：472×76，压暗，只留一处亮的
def vase(c, x, y, w, h, m, l): c.poly([(x - w * .3, y), (x + w * .3, y), (x + w * .5, y - h * .45), (x + w * .34, y - h * .72), (x + w * .16, y - h * .8), (x + w * .24, y - h), (x - w * .24, y - h), (x - w * .16, y - h * .8), (x - w * .34, y - h * .72), (x - w * .5, y - h * .45)], m, l); c.poly([(x - w * .3, y), (x - w * .06, y), (x - w * .14, y - h * .45), (x - w * .08, y - h), (x - w * .24, y - h), (x - w * .16, y - h * .8), (x - w * .34, y - h * .72), (x - w * .5, y - h * .45)], m, l + 1.6); c.poly([(x + w * .1, y), (x + w * .3, y), (x + w * .5, y - h * .45), (x + w * .34, y - h * .72), (x + w * .2, y - h * .4)], m, l - 1.3)
def curtain(c, x0, x1, l, seed):
    r = np.random.default_rng(seed); x = x0; c.rect(x0, 0, x1, 76, "wine", l)
    while x < x1: w = r.integers(7, 15); c.poly([(x, 0), (x + w * .45, 0), (x + w * .3, 76), (x - 2, 76)], "wine", l + r.uniform(.6, 1.4)); c.poly([(x + w * .7, 0), (x + w, 0), (x + w - 1, 76), (x + w * .6, 76)], "wine", l - 1); x += w
def shelf(c, x0, x1, y): c.rect(x0, y, x1, y + 3, "wood", 4.4); c.rect(x0, y, x1, y + 1, "wood", 6.6); c.dim(x0, y + 3, x1, y + 7, -1)
def back(k):
    c = K(472, 76)
    if k == "antique":
        c.rect(0, 0, 472, 76, "wood", 2.2); c.lamp(330, 10, 170, 90, 1.3, .3, ("wood",)); curtain(c, 0, 34, 2.4, 1); curtain(c, 440, 472, 2, 2)
        for x0, x1, y in ((34, 170, 34), (34, 200, 70), (266, 440, 26), (250, 440, 66)): shelf(c, x0, x1, y)
        for x, y, w, h, m, l in ((58, 34, 16, 24, "stone", 5), (84, 34, 22, 18, "leaf", 4.6), (112, 34, 13, 28, "stone", 6), (60, 70, 26, 28, "leaf", 4), (96, 70, 18, 22, "stone", 4.6), (290, 26, 16, 18, "leaf", 5), (318, 26, 20, 22, "stone", 6), (352, 26, 14, 17, "leaf", 5.4), (412, 26, 20, 20, "stone", 5), (348, 66, 28, 30, "stone", 6), (386, 66, 18, 24, "leaf", 5), (418, 66, 22, 28, "stone", 5)): vase(c, x, y, w, h, m, l)
    elif k == "hats":
        c.rect(0, 0, 472, 76, "amber", 1.4); c.lamp(120, -6, 150, 90, 1.6, 0, ("amber",)); c.lamp(400, -6, 120, 90, 1.4, 0, ("amber",)); r = np.random.default_rng(5)
        for y in (36, 73): shelf(c, 0, 472, y); [(lambda x, w, h, m, l: (c.poly([(x - w, y - h), (x + w, y - h), (x + w * .9, y - 3), (x - w * .9, y - 3)], m, l), c.poly([(x - w, y - h), (x - w * .4, y - h), (x - w * .4, y - 3), (x - w * .9, y - 3)], m, l + 1.6), c.rect(x - w * .92, y - 7, x + w * .92, y - 4, "wine" if m != "wine" else "cloth", 4), c.poly([(x - w * 1.7, y - 4), (x + w * 1.7, y - 4), (x + w * 1.3, y), (x - w * 1.3, y)], m, l + .8)))(x + r.integers(-5, 6), r.integers(8, 12), r.integers(12, 24), ("cloth", "wine", "stone", "wood")[r.integers(4)], r.uniform(2, 3.6)) for x in range(24, 472, 46)]
    elif k == "club":
        c.rect(0, 0, 472, 76, "stone", 3); c.poly([(0, 0), (150, 0), (118, 76), (0, 76)], "stone", 3.8); c.poly([(300, 0), (472, 0), (472, 76), (330, 76)], "stone", 2.4)
        for x in (24, 436): c.rect(x, 0, x + 26, 76, "stone", 4.4); [c.rect(x + d, 0, x + d + w, 76, "stone", l) for d, w, l in ((0, 4, 6.6), (4, 5, 5.6), (13, 4, 3.6), (20, 6, 2.6))]
        c.rect(278, 7, 372, 29, "copper", 4.4); c.rect(278, 7, 372, 8, "copper", 8); c.rect(278, 27, 372, 29, "copper", 2.6); c.rect(280, 9, 370, 27, "wine", 1); c.lamp(325, 29, 80, 40, 1.2, .3, ("stone",))
    else:
        c.rect(0, 0, 472, 76, "amber", 1.2); c.lamp(110, 0, 150, 100, 1.4, 0, ("amber",)); c.lamp(380, 0, 130, 100, 1.2, 0, ("amber",))
        for x0, x1, y in ((0, 180, 40), (280, 472, 40), (0, 180, 74), (280, 472, 74)): shelf(c, x0, x1, y)
        for x, y, w, h, m, l in ((30, 40, 16, 24, "stone", 4), (62, 40, 24, 16, "wood", 4), (98, 40, 14, 28, "copper", 5), (40, 74, 26, 26, "stone", 4), (84, 74, 18, 24, "leaf", 4), (310, 40, 18, 24, "copper", 5), (346, 40, 14, 18, "stone", 4), (392, 40, 24, 28, "stone", 4), (330, 74, 22, 24, "leaf", 4), (380, 74, 16, 26, "copper", 5), (426, 74, 26, 26, "stone", 4)): vase(c, x, y, w, h, m, l)
        for x in range(6, 472, 22): c.rect(x, 0, x + 2, 76, "copper", 3.4); c.rect(x, 0, x + 1, 76, "copper", 6)                                          # 铜栅栏，猫头鹰在栅栏外头
    im = c.image()
    if k == "club": [(ui.text(im, 285 + i * 43, 23, n, "#ffc97a"), ui.text(im, 301 + i * 43, 23, v, "#efc98a" if v[0] == "+" else "#c1543f")) for i, (n, v) in enumerate((("金", "+3"), ("纸", "-9")))]
    a = np.array(im).astype(float); a[..., :3] = a[..., :3] * .62 + np.array([20, 14, 26]) * .38; return Image.fromarray(a.astype(np.uint8)).resize((944, 152), 0)
SAY = {"antique": 324, "hats": 338, "club": 386, "pawn": 324}; EDGE = 466                      # 说话框从哪开始（半身像右边）；最右到哪（再过去就是外框）
def say_box(k, busy, words):
    """→ (x, y, 宽, 几行)。整个留在外框里头：宽最多 EDGE - x，三语都按这个折"""
    x = SAY[k] if k != "hats" or busy else 324; L = ui.fold(words, min(EDGE - x - 14, {"hats": 124, "pawn": 116}.get(k, 140))); return x, 8 if len(L) > 1 else 14, max(map(ui.wide, L)) + 14, L
def say_check():
    """三家偷窃界面和柜台，会放进框里的每一句、三种语言：右边不过 EDGE，高不出这一条（最多四行）"""
    bad = []
    for k in SAY:
        q = book.SHOPS[k]; st = q.get("steal", {}); A = [q["sold"], q["offer"]] if k == "pawn" else [st["blind"], st["ask"]["q"], *[o[1] for o in st["ask"]["opts"]]] if k in ("antique", "hats", "club") else []
        for t in A:
            for w in t: x, y, W, L = say_box(k, True, w.format(tag="9,999", pawn=300)); (x + W > EDGE or len(L) > 4 or max(map(ui.wide, L)) + 14 > EDGE - x) and bad.append((k, w, x + W, len(L)))
    return bad
def game_face(k, pose, mouth):
    """游戏里用的那张 半身像.png 拼出来的：身子、头、手，次序同 bust.gd"""
    a = Image.open(P / f"art/oscar/shops/偷/{k}/半身像.png"); y = FA.POSES.index(pose) * 160; o = Image.new("RGBA", (360, 160)); [o.alpha_composite(a.crop((c * 360, y, c * 360 + 360, y + 160))) for c in (0, 2 + mouth, 1)]; return o
class Screen:
    """im：960×540 的图；t：480×270 的字，最后放大两倍盖上去"""
    def __init__(s): s.im = Image.new("RGBA", (960, 540), "#0b0b0e"); s.t = Image.new("RGBA", (480, 270)); s.d = ImageDraw.Draw(s.im)
    def spr(s, a, x, y): s.im.alpha_composite(a, (max(0, round(x * 2)), max(0, round(y * 2))))
    def mid(s, a, x, y, shadow=True):
        if shadow: q = Image.new("RGBA", a.size, (13, 5, 15, 115)); q.putalpha(a.getchannel("A").point(lambda v: v * 115 // 255)); s.im.alpha_composite(q, (round((x + 1.5) * 2 - a.width / 2), round((y + 2) * 2 - a.height / 2)))
        s.im.alpha_composite(a, (round(x * 2 - a.width / 2), round(y * 2 - a.height / 2)))
    def rect(s, x, y, w, h, c):
        q = Image.new("RGBA", (round(w * 2), round(h * 2)), c); s.im.alpha_composite(q, (round(x * 2), round(y * 2)))
    def box(s, x, y, w, h, edge="#ba8a3e"): s.rect(x, y, w, h, "#442e20"); s.rect(x + .5, y + .5, w - 1, h - 1, edge); s.rect(x + 1, y + 1, w - 2, h - 2, "#0a1415")
    def text(s, w, x, y, c=TEXT, al="l", big=False, shadow=True):
        f = ui.BIG if big else ui.FONT; x -= {"l": 0, "c": ui.wide(w, f) / 2, "r": ui.wide(w, f)}[al]; b = y + (26 if big else 13); [ui.text(s.t, x, b + d, w, q, f) for d, q in ((1, "#030505"), (0, c))[not shadow:]]
    def panel(s, x): s.spr(art("panel_side"), x, 84)
    def out(s): a = s.im.copy(); a.alpha_composite(s.t.resize((960, 540), 0)); return a.convert("RGB")
    def strip(s, k, who, busy, name, words, bar=None, bust=161, pose=None):
        """上面一条：店、半身像、名牌、说话框"""
        s.spr(back(k), 4, 4); q = Image.new("RGBA", (944, 152)); q.alpha_composite((game_face(k, *pose) if pose else face(who, busy)).crop((0, 0, 360, 152)), (bust * 2, 0)); s.spr(q, 4, 4); s.spr(art("frame_top"), 4, 4)
        x, y, w, L = say_box(k, busy, words); s.box(x, y, w, 3 + 15 * len(L)); s.words = (x, y, w)
        for i in range(12): v = y + 3 + 15 * len(L) - 1 + i * .5; u = x + 9 - i * .5; b = 6 - i * .5; s.rect(u - .5, v, b + 1, .5, "#ba8a3e"); b > .6 and s.rect(u, v, b - .5, .5, "#0a1415")
        for i, l in enumerate(L): s.text(l, x + 7, y + 1 + 15 * i)
        w = ui.wide(name) + 14; s.box(14, 58, w, 17); s.text(name, 21, 59)
        if bar is not None: e = 14 + w; s.box(e + 1, 58, 163 - e, 17); s.text("走神", e + 6, 59); b = e + 6 + 28 + 5; W = 160 - b; s.box(b - 1, 62, W + 2, 9, WARN if bar < .35 else "#ba8a3e"); s.rect(b, 63, round(W * bar), 7, "#5f9a7c"); s.rect(b, 63, round(W * bar), 1.5, OK)
def sleeve(s, q, a, i):
    """袖子顺着手走的路，手套绕着手腕转"""
    c = FA.Cv(960, 540); FA.cord(c, [(x * 2, y * 2, 11) for x, y in q], ["#17302c", "#1f423a", "#2b5648", "#38705a", "#4c8a6c", "#6aa886"], -.2); g = c.out(); g.paste((0, 0, 0, 0), (0, 530, 960, 540)); s.im.alpha_composite(g)
    t = art("新/glove").crop((i * 40, 0, i * 40 + 40, 38)); b = Image.new("RGBA", (96, 96)); b.alpha_composite(t, (28, 48 - 28)); b = b.rotate(-(a + 90), 0, center=(48, 48)); x, y = q[-1]; s.im.alpha_composite(b, (round(x * 2 - 48), round(y * 2 - 48)))
def key(s, x, y, w, l): s.spr(art("key" if w < 20 else "key_wide"), x, y); s.text(l, x + w / 2, y - 2.5, "#3a2c34", "c", False, False)
def route(k, to, gone=(), far=1.0):
    """真打得中的一条路：从所有能打中 to 的角度里取当中那条，走到 far 成"""
    A = sorted(d for b, d in reach.scan(k, gone).get(to) if b == min(q[0] for q in reach.scan(k, gone)[to])); run = [[A[0]]]
    for a in A[1:]: run[-1].append(a) if a - run[-1][-1] < .3 else run.append([a])
    r = max(run, key=len); P_ = reach.trace(k, math.radians(r[len(r) // 2]), gone)[0]; L = [math.dist(a, b) for a, b in zip(P_, P_[1:])]; left = sum(L) * far; o = [(240, 284), P_[0]]
    for (a, b), l in zip(zip(P_, P_[1:]), L):
        n = max(1, int(min(left, l) / 12)); u = min(1, left / l); o += [(a[0] + (b[0] - a[0]) * u * i / n, a[1] + (b[1] - a[1]) * u * i / n) for i in range(1, n + 1)]; left -= l
        if left <= 0: break
    (ax, ay), (bx, by) = o[-2:]; d = math.degrees(math.atan2(by - ay, bx - ax)); w = [q for q in o if math.dist(q, o[-1]) > 13 or q[1] > 257]; return w, d
def steal(k, took=(), hand=None, held=None, sec=46, bar=.86, opts=True, said=None, pose=None, grip=None):
    q = book.SHOPS[k]["steal"]; s = Screen(); sh = book.SHOPS[k]; s.strip(k, sh["kind"], True, sh["who"][0], said or q["blind"][0], bar, pose=pose)
    if opts: s.box(10, 6, 164, 50); [(s.rect(11.5, 8.5 + 15.5 * i, 161, 15, "#2f4a40") if i == 0 else 0, s.text(o[0][0], 20 if i == 0 else 17, 8 + 15.5 * i, TEXT if i == 0 else "#c0cfc4")) for i, o in enumerate(q["ask"]["opts"])]
    s.spr(inside(k), 92, 84); s.panel(4); s.panel(392)
    # 包口那排拉链
    s.rect(92, 265, 296, 5, "#2e2228"); [s.spr(art("zip_tooth_a" if i % 2 else "zip_tooth_b"), 92 + i * 3, 265 + i % 2) for i in range(98) if abs(92 + i * 3 - 240) > 12]; s.rect(228, 265, 24, 5, "#0b0b0e")
    for n, (x, y) in zip(q["things"], q["spots"]):
        if n not in took and n != held: s.mid(icon(n), x, y)
    r = hand or ([(240, 284), (240, 258)], -90, 0); a = r[1]; sleeve(s, r[0], a, r[2])
    if held: x, y = r[0][-1]; t = np.radians(a); s.mid(icon(held), x + np.cos(t) * 17, y + np.sin(t) * 17, False); g = art("新/glove").crop((80, 0, 120, 26)); b = Image.new("RGBA", (96, 96)); b.alpha_composite(g, (28, 20)); b = b.rotate(-(a + 90), 0, center=(48, 48)); s.im.alpha_composite(b, (round(x * 2 - 48), round(y * 2 - 48)))
    if grip:                                                                                                   # 他伸进来的手（_draw_reach）：中心在哪、第几格；攥住了就摆着挣脱的提示
        x, y, f = grip; t = Image.open(P / f"art/oscar/shops/偷/{k}/手.png").crop((f * 160, 0, f * 160 + 160, 480)); X, Y = round((x - 40) * 2), round((y - 26 - 198) * 2); up = max(0, 172 - Y); t = t.crop((0, up, 160, 480)); d = Image.new("RGBA", t.size, (13, 5, 15, 0)); d.putalpha(t.getchannel("A").point(lambda v: v * 115 // 255)); s.im.alpha_composite(d, (X + 6, Y + up + 6)); s.im.alpha_composite(t, (X, Y + up))
        if f == 2:                                                                                             # _draw_tug
            X, Y = x + (-58 if x > 240 else 58), min(max(y - 26, 108), 230); s.box(X - 30, Y - 20, 60, 50); s.text("挣脱！", X, Y - 19, WARM, "c"); key(s, X - 19, Y, 16, "←"); key(s, X + 3, Y, 16, "→"); [s.rect(X - 24 + 7 * i, Y + 20, 6, 3, OK if i < 3 else "#3a2c34") for i in range(7)]; s.rect(X - 24, Y + 25, 30, 1, WARM)
    # 左边的键
    y = 94; key(s, 11, y, 16, "←"); key(s, 28, y, 16, "→"); s.text("瞄准", 48, y - 1); s.text("飞着也能偏", 46, y + 17, DIM, "c"); s.text("Shift 微调", 46, y + 32, DIM, "c"); y += 59; key(s, 20, y, 52, "空格"); s.text("出手", 46, y + 17, TEXT, "c"); y += 45; key(s, 11, y, 16, "↑"); key(s, 28, y, 16, "↓"); s.text("接话", 48, y - 1); s.text("回车马上说", 46, y + 17, DIM, "c"); s.text("X 收手", 46, y + 36, DIM, "c")
    # 右边：怀表、秒、偷到的
    s.spr(art("watch"), 416, 89); T = q["rule"]["time"][0]; cx, cy = 434, 112; [s.rect(cx + np.sin(b) * 9.5, cy - np.cos(b) * 9.5, .5, .5, WARM) for i in range(30) if i * T / 30 < sec for b in [(i + .5) / 30 * 6.283]]; b = sec / T * 6.283; [s.rect(round((cx + np.sin(b) * h) * 2) / 2, round((cy - np.cos(b) * h) * 2) / 2, 1 if h < 4 else .5, 1 if h < 4 else .5, TEXT) for h in np.arange(0, 8, .5)]; s.rect(cx - 1, cy - 1, 2, 2, WARM)
    s.text(str(sec), 434, 127, TEXT, "c", True); s.text(f"偷到  {len(took)} / 6", 434, 184, DIM, "c")
    for i in range(6): x, y = 399 + i % 3 * 24, 204 + i // 3 * 25; s.spr(art("slot"), x, y); i < len(took) and s.mid(fit(icon(took[i]), 38), x + 11, y + 11, False)
    return s.out()
def fit(a, n):
    """格子 44 见方，太大的裁成缩小一半的不好看：大件用整数倍缩，别的照原样"""
    return a if max(a.size) <= n else a.resize((round(a.width * n / max(a.size)), round(a.height * n / max(a.size))), 0)
def counter(c, x0, y0, x1, y1):
    """典当行柜台：正面看，木台面一道厚沿，上面铺一块旧绒布。东西摆在绒布上，光从左上那盏灯来"""
    c.rect(x0, y0, x1, y1, "wood", 2); c.lamp((x0 + x1) / 2 - 30, y0 - 20, 190, 130, 1.5, .3, ("wood",)); c.rect(x0, y0 + 112, x1, y0 + 119, "wood", 5.6); c.rect(x0, y0 + 112, x1, y0 + 113, "wood", 8.4); c.rect(x0, y0 + 119, x1, y0 + 123, "wood", 1); c.rect(x0, y0 + 123, x1, y1, "wood", 3)
    for y, L in ((y0 + 42, ((26, 0, 5), (62, 1, 4), (102, 2, 5), (150, 3, 4), (196, 0, 4), (232, 4, 5), (270, 1, 5))), (y0 + 94, ((22, 4, 4), (58, 3, 5), (96, 0, 5), (142, 1, 4), (190, 2, 4), (226, 3, 4), (268, 0, 5)))):      # 没人来赎的，一件挂一张纸签
        c.dim(x0, y - 38, x1, y, -.7); c.rect(x0, y, x1, y + 4, "wood", 4.6); c.rect(x0, y, x1, y + 1, "wood", 6.6); c.dim(x0, y + 4, x1, y + 9, -1)
        for x, n, l in L:
            if n == 0: vase(c, x, y, 20, 28, "stone", l - 1)
            elif n == 1: vase(c, x, y, 24, 18, "leaf", l - 1)
            elif n == 2: c.poly([(x - 12, y), (x + 12, y), (x + 11, y - 24), (x, y - 32), (x - 11, y - 24)], "wood", l - .4); c.poly([(x - 12, y), (x - 5, y), (x - 4, y - 28), (x - 11, y - 24)], "wood", l + 1); c.oval(x, y - 17, 7, 7, "cloth", 6.4); c.oval(x + 1, y - 16.4, 6, 6, "cloth", 5.4); c.line([(x, y - 17), (x, y - 21)], "cloth", 1); c.line([(x, y - 17), (x + 3, y - 15)], "cloth", 1)
            elif n == 3: c.poly([(x - 14, y), (x + 14, y), (x + 14, y - 13), (x - 14, y - 14)], "wine", l - 1); c.poly([(x - 14, y), (x - 6, y), (x - 6, y - 13.6), (x - 14, y - 14)], "wine", l + .6); c.line([(x - 14, y - 9), (x + 14, y - 8)], "copper", 4); c.line([(x - 4, y - 14), (x - 3, y - 18), (x + 4, y - 18), (x + 5, y - 14)], "copper", 5)
            else: c.poly([(x - 8, y - 5), (x + 8, y - 5), (x + 7, y - 22), (x - 7, y - 22)], "cloth", l - 1.6); c.poly([(x - 8, y - 5), (x - 3, y - 5), (x - 3, y - 22), (x - 7, y - 22)], "cloth", l); c.rect(x - 8, y - 9, x + 8, y - 6, "wine", 4); c.poly([(x - 15, y - 5), (x + 15, y - 5), (x + 11, y), (x - 11, y)], "cloth", l - .8)
            c.poly([(x + 6, y - 9), (x + 12, y - 8), (x + 11, y - 1), (x + 5, y - 2)], "cloth", 6.6); c.line([(x + 4, y - 14), (x + 8, y - 9)], "wine", 5)
    c.rect(x0, y0 + 112, x1, y0 + 119, "wood", 5.6); c.rect(x0, y0 + 112, x1, y0 + 113, "wood", 8.4)
    for i, (a, b) in enumerate(((x0 + 8, x0 + 92), (x0 + 102, x0 + 194), (x0 + 204, x1 - 8))): c.rect(a, y0 + 130, b, y1 - 6, "wood", 2); c.rect(a, y0 + 130, b, y0 + 131, "wood", .6); c.rect(a, y1 - 7, b, y1 - 6, "wood", 5); m_ = (a + b) / 2; c.poly([(a + 4, y0 + 134), (a + (b - a) * .5, y0 + 134), (a + (b - a) * .3, y1 - 10), (a + 4, y1 - 10)], "wood", 3); c.rect(m_ - 9, y0 + 140, m_ + 9, y0 + 149, "copper", 4); c.rect(m_ - 9, y0 + 140, m_ + 9, y0 + 141, "copper", 7); c.rect(m_ - 7, y0 + 142, m_ + 7, y0 + 148, "cloth", 7); c.line([(m_ - 5, y0 + 145), (m_ + 3, y0 + 145)], "cloth", 3); c.oval(m_, y0 + 158, 4, 3.6, "gold", 5); c.oval(m_ - 1, y0 + 157, 2.4, 2, "gold", 8)
def cloth(c): c.poly([(58, 100), (238, 101), (252, 117), (246, 122), (150, 119), (50, 122), (44, 117)], "wine", 3); c.poly([(58, 100), (150, 100), (130, 119), (50, 122), (44, 117)], "wine", 4.6); c.line([(44, 117), (50, 121), (150, 118), (246, 121), (252, 117)], "gold", 5); c.poly([(200, 101), (238, 101), (252, 117), (246, 121), (214, 119)], "wine", 2)
def pawn(bag, pick, sold=False, money=300):
    """柜台：左边是你带来的（一格一样），当中是绒布上那件，标价划掉、写上他肯给的；右边是钱"""
    q = book.SHOPS["pawn"]; n = bag[pick]; t = book.THINGS[n]; s = Screen(); s.strip("pawn", "鸮", sold, q["who"][0], q["sold"][0] if sold else q["offer"][0].format(tag=f"{t['tag']:,}", pawn=t["pawn"]))
    c = K(296, 186); counter(c, 0, 0, 296, 186); cloth(c); im = c.image(); s.spr(im.resize((592, 372), 0), 92, 84); s.panel(4); s.panel(392)
    a = icon(n); a = a.resize((a.width * 2, a.height * 2), 0)
    if not sold: s.im.alpha_composite(a, (round(240 * 2 - a.width / 2), round(198 * 2 - a.height + 4)))
    # 左：带来的
    s.text("带来的", 46, 90, DIM, "c")
    for i in range(6): x, y = 22 + i % 2 * 26, 108 + i // 2 * 27; s.spr(art("slot"), x, y); (i < len(bag) and not (sold and i == pick)) and s.mid(fit(icon(bag[i]), 38), x + 11, y + 11, False)
    x, y = 22 + pick % 2 * 26, 108 + pick // 2 * 27; [s.rect(*r, WARM) for r in ((x - 1, y - 1, 24, 1), (x - 1, y + 22, 24, 1), (x - 1, y, 1, 22), (x + 22, y, 1, 22))]
    key(s, 21, 196, 16, "←"); key(s, 38, 196, 16, "→"); s.text("换", 60, 195); key(s, 21, 215, 16, "E"); s.text("卖", 44, 214); key(s, 21, 234, 16, "X"); s.text("走开", 44, 233)
    # 当中：名字、标价、他给的
    s.box(150, 90, 180, 37); s.text(t["name"][0], 240, 92, TEXT, "c")
    if sold: s.text(f"卖了 {t['pawn']} 元", 240, 108, WARM, "c")
    else: w1, w2 = f"标价  {t['tag']:,}", f"他给 {t['pawn']}"; W = ui.wide(w1) + 14 + ui.wide(w2); x = 240 - W / 2; s.text(w1, x, 108, DIM); n = ui.wide(f"{t['tag']:,}"); a = x + ui.wide(w1) - n; s.rect(a - 1, 115.5, n + 2, .5, WARN); s.text(w2, x + ui.wide(w1) + 14, 108, WARM)
    if sold: [s.mid(icon("small_change"), 226 + i * 13, 190 - (i == 1) * 3) for i in range(3)]
    s.text("钱", 434, 96, DIM, "c"); s.text(f"{money + (t['pawn'] if sold else 0):,}", 434, 110, TEXT, "c", True); sold and s.text(f"+{t['pawn']}", 434, 140, WARM, "c"); s.text("地铁", 402, 176, DIM); s.text("30 起", 466, 176, TEXT, "r"); s.text("小样", 402, 194, DIM); s.text("100", 466, 194, TEXT, "r"); s.text("会员", 402, 212, DIM); s.text("9,999", 466, 212, TEXT, "r")
    return s.out()
def shot(k):
    if k == "antique": g = ("price_tags", "shop_bell"); return steal(k, g, (*route(k, "man_jar", g, .84), 0), None, 41, .72)
    if k == "hats": g = ("tape", "deposit", "ribbon"); return steal(k, g, (*route(k, "top_hat", g, .72), 2), "top_hat", 23, .58)
    g = ("small_change", "hanky"); return steal(k, g, (*route(k, "gold_watch", g, .86), 0), None, 34, .9)
BAG = ["man_jar", "top_hat", "gold_watch", "hat_pin", "stock"]
VIEW = {k: (lambda k=k: shot(k)) for k in ("antique", "hats", "club")}
if __name__ == "__main__":
    import os
    o = Image.new("RGB", (1930, 1640)); L = [f() for f in VIEW.values()] + [pawn(BAG, 0), pawn(BAG, 0, True)]
    for i, a in enumerate(L): o.paste(a, (i % 2 * 970, i // 2 * 550))
    o.save(os.environ["S"] + "/st.png")
