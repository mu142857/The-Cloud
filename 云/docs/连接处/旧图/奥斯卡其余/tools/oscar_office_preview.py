"""见习律师事务所：不开游戏，用导出的图按脚本里的位置把每一步拼出来看。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_office_preview.py [zh|en|fr] [格子名…]
在 云/ 下跑。位置、对白直接从 office.gd / bench.gd / case_198.gd 里读，写进 docs/奥斯卡事务所/分步_<语言>.png。
这是拼图，不是游戏截图：主角的触手是照着画的，对话框是照 story_dialogue.gd 的尺寸画的。
"""
import json
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import oscar_office_art as art
from oscar_office_kit import H, W, over

A = art.ROOT / "planets/art/oscar/office"; S = art.ROOT / "planets/scripts/oscar_office"; J = json.loads((A / "office.json").read_text()); R, P, B = J["room"], J["people"], J["bench"]
FONT = ImageFont.truetype(str(art.ROOT / "fonts/PixelFont_ui.ttf"), 14)
LANG = {"en": 0, "zh": 1, "fr": 2}
SRC = {n: re.sub(r"\s*#[^\n\"]*$", "", (S / f"{n}.gd").read_text(), flags=re.M) for n in ("office", "bench_tape", "bench_umbrella")}


def table(name, text):
    """把 GDScript 的常量表读成 Python。"""
    a = text.index(f"const {name} := ") + len(f"const {name} := "); a = re.compile(r"[\[{]").search(text, a).start(); d = 0; q = False
    for i in range(a, len(text)):
        c = text[i]
        if c == '"': q = not q
        if q: continue
        d += c in "[{"; d -= c in "]}"
        if d == 0: break
    t = "\n".join(re.sub(r'^((?:[^"#]|"[^"]*")*)#.*$', r"\1", l) for l in text[a:i + 1].split("\n")); return json.loads(re.sub(r",(\s*[\]}])", r"\1", t.replace("PAY", "300")))


CASE = (S / "case_198.gd").read_text(); STEPS, BENCH = table("STEPS", CASE), table("BENCH", CASE)
def const(name, src="bench_tape"):
    v = re.search(rf"^const {name} := (.+)$", SRC[src], re.M).group(1); n = [int(float(x)) for x in re.findall(r"-?\d+\.?\d*", v.replace("Vector2", ""))]; return n[0] if len(n) == 1 else n
_png = {}
def png(n):
    if n not in _png: _png[n] = np.asarray(Image.open(A / f"{n}.png").convert("RGBA"))
    return _png[n]
def cell(n, info, i): w, h = info["cell"]; c = info["cols"]; a = png(n); return a[i // c * h:i // c * h + h, i % c * w:i % c * w + w]
def fade(a, k=1.0, tint=(1, 1, 1)): a = a.astype(float).copy(); a[..., :3] *= tint; a[..., 3] *= k; return a.astype(np.uint8)


def blend(o, a, x, y):
    x, y = int(round(x)), int(round(y)); h, w = a.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(o.shape[1], x + w), min(o.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x].astype(float); k = s[..., 3:] / 255; o[y0:y1, x0:x1] = o[y0:y1, x0:x1] * (1 - k) + s[..., :3] * k


def type_(o, x, y, s, c):
    """y 是字脚，和 draw_string 一样。"""
    im = Image.new("L", (o.shape[1], 40)); ImageDraw.Draw(im).text((int(round(x)), 20), s, font=FONT, fill=255, anchor="ls"); m = np.asarray(im) > 127; y0 = int(round(y)) - 20
    for r in range(40):
        if 0 <= y0 + r < o.shape[0]: o[y0 + r][m[r]] = c
wide = lambda s: FONT.getlength(s)
def hexc(s): s = s.lstrip("#"); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- 屋子

def facing(z, dx):
    """坐着时朝哪边，照 office.gd 和 body.gd 现在写的算：_sit_down() 定一个，body.follow() 补没补上决定它用不用得上。没补上就还是进门时朝左的那边。"""
    s = (art.ROOT / "planets/scripts/oscar_office/body.gd").read_text(); rule = re.search(r"func _sit_down.*?\tface = (-?1) if dx == 0\.0 else (-?1)", SRC["office"], re.S)
    if not re.search(r"if carry:\s+facing = face", s): return -1
    return int(rule[1]) if dx == 0 else int(rule[2])


HOOD = re.search(r'HOOD := "(\w)"', (art.ROOT / "planets/scripts/oscar_robe.gd").read_text())[1]


def hero(o, x, foot, pose=None, face=1, lit=True, walk=0, amt=None, legs=None, grip=None, robe=False):
    """pose 是 hero.png 的 [行, 格]，没有就用平时走路那张。grip：一条触手翻过桌沿去够哪儿，照 body.gd 的 _limp。robe 穿着律师袍。"""
    a = np.zeros((H, W, 4), np.uint8); sit = foot < 228; root = foot - 18
    if legs is None:
        legs = [[(-9, 0), (-15, 8), (-18, 17), (-14, 24)], [(7, 0), (11, 9), (8, 18), (12, 25)], [(-2, 0), (-4, 9), (-7, 17), (-5, 26)], [(9, 0), (16, 8), (17, 17), (21, 22)], [(-7, 0), (-13, 8), (-20, 16), (-26, 21)], [(2, 0), (3, 9), (1, 18), (4, 27)]] if sit else [[(-8, 0), (-19, 8), (-24, 16), (-36, 17)], [(8, 0), (17, 8), (20, 16), (30, 17)], [(-3, 0), (-9, 9), (-12, 16), (-20, 17)], [(8, 0), (22, 7), (28, 16), (39, 17)], [(-6, 0), (-13, 9), (-15, 16), (-26, 17)], [(3, 0), (8, 8), (12, 16), (19, 17)]]
    if not sit: legs = [[p[0], (p[0][0] * 1.15, 8), *[(a, max(b, 11 + 2 * j)) for j, (a, b) in enumerate(p[1:])]] for p in legs]      # 下摆里那一截不许往外拐，照 Hero._bend
    if sit and robe: legs = [[(a * .7, b + 5) if b < 10 else (a, b + 3) for a, b in p] for p in legs]      # 袍子长一截，触手从更低的地方出来
    for i, p in enumerate(legs): art.tentacle(a, [(x + dx * face, min(227, root + dy)) for dx, dy in p], 4.2, 1.1, i < 2)
    a[..., :3] = a[..., :3] * ((.64, .60, .66) if sit else (1, 1, 1))
    low = robe and sit and pose; hem = int(foot + 4 if low else foot - (7 if robe else 13)); a[:hem] = 0
    if grip:
        r0, g0 = np.array((x + 9 * face, root), float), np.array(grip, float); c1, c2 = r0 + (24 * face, 16), g0 + (-36 * face, -22); b = np.zeros_like(a)
        way = [tuple(r0), (170, 201), (176, 187), (190, 182), (212, 183), (230, 186), (242, 185), tuple(g0)] if sit else [tuple((1 - t) ** 3 * r0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * g0) for t in np.linspace(0, 1, 12)]      # 坐着：翻过桌角，从电话后头绕过去，照 body.gd 的 PATH
        art.tentacle(b, way, 3.3, .7, False); b[..., :3] = b[..., :3] * (.64, .60, .66); m = b[..., 3] > 0; a[m] = b[m]
    if robe and not pose: pose = (0, walk)
    if pose: c = art.pic(f"planets/art/oscar/robe/robe{'_sit' if low else ''}_{HOOD}.png" if robe else "planets/art/hero/hero.png")[pose[0] * 76:pose[0] * 76 + 76, pose[1] * 80:pose[1] * 80 + 80]; top = foot - 70
    else: c = art.pic("art/characters/hero/hero_small.png")[:72, walk * 80:walk * 80 + 80]; top = foot - 66
    if face < 0: c = c[:, ::-1]
    x0 = int(x) - (38 if face > 0 else 41); blend_px(a, c, x0, int(top)); d = 238 - x; k = max(0, 1 - np.hypot(d, 172 - (foot - 30)) / 150) * 2 if lit else 0
    k = np.full(a.shape[:2], min(1, k) if amt is None else amt); over(o, art.hero_light(a, k, (int(np.sign(d)), 0)))


def blend_px(a, c, x, y):
    for r in range(c.shape[0]):
        for q in range(c.shape[1]):
            if c[r, q, 3] > 127 and 0 <= y + r < a.shape[0] and 0 <= x + q < a.shape[1]: a[y + r, x + q] = c[r, q]


def street(o, lang, passer=None):
    blend(o, png("street"), -8, 0)
    for n, w, h, row, x, y, lo, hi, rim, left in ((90, 66, 90, 1, 384, 214, (26, 33, 34), (54, 63, 64), (92, 106, 106), 1), (90, 66, 90, 5, 446, 214, (26, 33, 34), (54, 63, 64), (92, 106, 106), 0), (90, 66, 90, 0, 600, 214, (26, 33, 34), (54, 63, 64), (92, 106, 106), 1), (110, 79, 110, 2, 404, 226, (7, 11, 12), (26, 32, 34), (70, 82, 84), 1), (110, 79, 110, 9, 474, 226, (7, 11, 12), (26, 32, 34), (70, 82, 84), 0)):
        s = art.pic(f"art/city/hood_{n}.png")[row * h:row * h + h, (row * 3 % 8) * w:(row * 3 % 8) * w + w]; g = s[..., 0].astype(float); lo, hi, rim = (np.array(v, float) for v in (lo, hi, rim))
        c = np.where((g > 190)[..., None], rim, lo + (hi - lo) * np.clip((g - 30) / 146, 0, 1)[..., None]); c = np.dstack([c, s[..., 3]]).astype(np.uint8); blend(o, c[:, ::-1] if left else c, x - w / 2, y - h)
    if passer is not None: inf = P["passer"]; blend(o, cell("passer", inf, passer // 7 % inf["n"]), passer - inf["foot"][0], 202 - inf["foot"][1])
    blend(o, cell("glass", dict(cell=[130, 112], cols=1), LANG[lang]), 346, 54)


def scene(lang="zh", lit=True, sway=0, door=0, client=None, spot=335, heap=None, who=None, dx=0, tilt=0, slide=False, trainee=None, slats=0, papers=0.0, pull=False, phone=0, drawer=0, near=True, cam=0, kind="pelican", gift=False, passer=None, hook=True, clerk=None, empty=False, form=None, badge=None):
    """hook 公用律师袍还挂在墙上；empty 椅子上没人；form 桌上那张入职的纸（0 没印，1 印过了）；clerk (画好的一张, "seat"|"front") 招聘的人。client: (动作, 第几格)；who: hero() 的参数，加一个 z：back 走在桌子后头、seat 坐着、front 在最前面。"""
    o = np.zeros((H, W, 3)); i = {0: 1, -4: 2, -8: 3, 4: 4, 8: 5}[sway] if lit else 0; on = int(lit); t = (1, 1, 1) if lit else (.42, .5, .52); at = lambda n: R[n]["at"]
    street(o, lang, passer); blend(o, cell("back", R["back"], i), 0, 0); [blend(o, cell("hook", J["hire"]["hook"], i), *J["hire"]["hook"]["at"])] if not hook else 0; blend(o, cell("blinds", R["blinds"], on * 5 + slats), *at("blinds"))
    for n, p in enumerate(R["sheets"]["at"]): blend(o, cell("sheets", R["sheets"], n * 18 + on * 9 + int(np.clip(4 + round(papers * (1 + .3 * np.sin(n * 2)) / .09), 0, 8))), *p)
    blend(o, cell("tube", R["tube"], on * 7 + 3 + tilt), *at("tube")); blend(o, cell("door", R["door"], door), *at("door"))
    if door: blend(o, fade(png("spill"), door / 4), *at("spill"))
    a = P[kind]["acts"]; shift = round(spot - P["pelican"]["seat"]) if client and client[0] != "walk" and kind == "pelican" else 0; shade = dict(pelican="shade_client", hedgehog="shade_hedgehog")[kind]
    if gift: blend(o, fade(png("gift"), 1, t), *P["gift"]["at"])
    if who and who.get("z") == "seat" and dx == 0 and lit: blend(o, png("shade_hero"), -round(sway * .8), 0)
    if client and client[0] not in ("walk", "sit", "down") and lit and abs(spot - 335) < 40: blend(o, png(shade), shift - round(sway * .8), 0)
    if trainee: inf = P["trainee"]; blend(o, cell("trainee", inf, trainee[1]), 590 - trainee[0] - inf["foot"][0], 228 - inf["foot"][1])
    who = who and ({"face": facing(who["z"], dx)} if who.get("z") == "seat" else {}) | who; st = lambda: blend(o, fade(cell("stool", R["stool"], round(dx / 8) + (30 if slide else 0)), 1, t), 155 + dx - R["stool"]["off"], R["stool"]["top"]); h = lambda: hero(o, **{k: v for k, v in who.items() if k != "z"}, lit=lit)
    if not dx and not slide: st()
    if empty: blend(o, cell("hire_stool", J["hire"]["stool"], 0), *J["hire"]["stool"]["at"])
    if who and who["z"] == "back": h()
    blend(o, cell("desk", R["desk"], i), *at("desk")); s = ("Trainee", "见习律师", "Stagiaire")[LANG[lang]]; type_(o, 248 - wide(s) / 2, 216, s, (29, 37, 38) if lit else (18, 25, 26))
    if drawer: blend(o, cell("drawer", R["drawer"], on * 3 + drawer - 1), *at("drawer"))
    blend(o, cell("phone", R["phone"], on * 3 + phone), *at("phone")); blend(o, cell("lamp", R["lamp"], (7 if lit else 6) if pull else i), *at("lamp"))
    if heap is not None: blend(o, fade(cell("heap", R["heap"], heap), 1, t), *at("heap"))
    if form is not None: blend(o, cell("form", J["hire"]["form"], form), *J["hire"]["form"]["at"])
    if badge is not None: blend(o, cell("badge", J["hire"]["badge"], badge), *J["hire"]["badge"]["at"])
    if clerk is not None and clerk[1] == "seat": over(o, clerk[0])
    if who and who["z"] == "seat" and not dx: h(); blend(o, cell("phone", R["phone"], on * 3 + phone), *at("phone"))
    blend(o, cell("chair", R["chair"], on), at("chair")[0] + shift, at("chair")[1])
    if client: inf = P[kind]; q = a[client[0]]; blend(o, fade(cell(kind, inf, q[0] + client[1] % q[1]), 1, t), spot - inf["foot"][0], 228 - inf["foot"][1])
    if dx or slide: st()
    if who and (who["z"] == "front" or dx) and who["z"] != "back": h()
    if clerk is not None and clerk[1] == "front": over(o, clerk[0])
    if near: blend(o, cell("near", R["near"], on), -round(cam * .12), 186)
    return o[:, cam:cam + 480].copy()


# ---------------------------------------------------------------- 字

def label(o, s, y, c="#ffe1a2", x=240, left=None):
    w = int(np.ceil(wide(s))) + 20; x0 = int(round(x - w / 2)) if left is None else left; o[y:y + 22, max(0, x0):x0 + w] = o[y:y + 22, max(0, x0):x0 + w] * .08 + np.array((16, 25, 31)) * .92; type_(o, x0 + 10, y + 16, s, hexc(c)); OUT.append((s, x0, x0 + w))
OUT = []


def wrap(s, most=196):
    if wide(s) <= most: return [s]
    out = [""]; parts = re.findall(r"\S+\s*", s) if " " in s and not re.search("[一-鿿]", s) else list(s)
    for p in parts:
        if wide((out[-1] + p).rstrip()) > most and out[-1]: out.append("")
        out[-1] += p
    return [q.rstrip() for q in out]


def say(o, who, s, x, y, lang):
    name = {"client": ("Client", "客户", "Client"), "self": ("You", "你", "Vous")}[who][LANG[lang]]; ls = wrap(s); w = int(max([wide(q) for q in ls] + [wide(name)])) + 14; h = 9 + 18 + 18 * len(ls); x0 = int(np.clip(round(x - w / 2), 6, 474 - w)); y0 = int(np.clip(y - 5 - h, 4, 230 - h))
    b = o[y0:y0 + h, x0:x0 + w]; b[:] = b * .22 + np.array((5, 13, 10)) * .78; e = np.array((128, 153, 140))
    for q in (b[0], b[-1], b[:, 0], b[:, -1]): q[:] = q * .65 + e * .35
    type_(o, x0 + 7, y0 + 17, name, hexc("#c48fb4") if who == "self" else hexc("#e8b860"))
    for i, q in enumerate(ls): type_(o, x0 + 7, y0 + 35 + i * 18, q, hexc("#dfe8e2"))
    for i in range(3): o[y0 + h + i, int(np.clip(x, x0 + 5, x0 + w - 6)) - 2 + i:int(np.clip(x, x0 + 5, x0 + w - 6)) + 3 - i] = (12, 20, 17)
    OUT.append((s, x0, x0 + w))


def menu(o, lines, sel):
    w = max(wide(q) for q in lines)
    for i, q in enumerate(lines):
        y = 196 + i * 18; x = int(240 - w / 2); b = o[y - 1:y + 17, x - 14:int(x + w + 6)]; b[:] = b * .25 + np.array((5, 13, 10)) * .75; type_(o, x, y + 13, q, hexc("#f2f4ee") if i == sel else hexc("#8fa69a")); type_(o, x - 11, y + 13, "▸", hexc("#c48fb4") if i == sel else (20, 28, 26))
    OUT.append((max(lines, key=wide), 240 - w / 2 - 14, 240 + w / 2 + 6))


# ---------------------------------------------------------------- 桌面近景：照 bench.gd 的 _draw 走一遍

C = {n: const(n) for n in ("TAPE_Y", "LEFT", "TAIL", "TOP_RECEIPT", "HOME", "PILE", "SCRAPS", "CARD", "TERMS", "COUPON", "BEAK", "MOUTH", "BILL", "WAGE")}
INK, FADED = hexc("29303a"), hexc("6d6a5c")


def bench(lang="zh", out=None, scroll=0.0, pasted=0, fly=(), bit=None, torn=False, hand=None, pinch=False, card=0, page=None, cap=0, limit=0, mark=0.0, coupon=None, out2=0.0, beak=None, beak_x=0, roll=None, hint=None, slips=None, corners=None):
    g = LANG[lang]; o = np.zeros((H, 480, 3)); o[:] = np.asarray(Image.open(A / "table.png").convert("RGB")); put = lambda n, x, y, i=0: blend(o, cell(n, B[n], i), x, y); T = lambda x, y, s, c, room=None: (type_(o, x, y, s, c), OUT.append((s, x, x + wide(s), room)))
    U, LONG = B["unit"], B["long"]; out = LONG if out is None else out; w = lambda k: BENCH[k][g]
    if slips:
        put("scraps", 6, 196, 5); (bx, by), (wx, wy) = C["BILL"], C["WAGE"]; put("bill", bx, by); T(bx + 9, by + 20, w("bill"), INK); T(bx + 9, by + 128, w("bill_sum"), INK, bx + 150)
        if slips > 1: put("wage", wx, wy + (slips - 2)); T(wx + 9, wy + 20 + slips - 2, w("wage"), INK, wx + 92); T(wx + 9, wy + 45 + slips - 2, w("wage_sum"), INK, wx + 92); put("wing", wx + 62, wy + 12 + slips - 2)
    else:
        if pasted: put("scraps", *C["SCRAPS"], int(np.clip(pasted / 14 if pasted > 6 else (0 if pasted < 2 else 1), 0, 5)))
        left = 99 - pasted
        if left > 1: put("stack", *C["PILE"], int(np.clip(np.ceil(left / 99 * 5) - 1, 0, 4)))
        if left: put("receipt", *C["TOP_RECEIPT"], pasted % 3 + 3 * torn)
        tx, ty = C["TERMS"]; put("terms", tx, ty); T(tx + 9, ty + 18, w("terms"), INK)
        for k, y, v in (("cap", B["term_rows"][0], cap), ("limit", B["term_rows"][1], limit)):
            if v:
                ww = (wide(w(k)) + 8) * v
                for r in range(15):
                    a = round(tx + 5 + ((1, 0, 2, 0, 1)[r % 5] if r < 4 or r > 11 else 0)); b = round(tx + 7 + ww - 3 * abs(r - 7) / 7); q = o[ty + y + r - 1, a:b]; q[:] = q * .36 + np.array((250, 204, 87)) * .64
            T(tx + 10, ty + y + 12, w(k), INK if v else FADED, tx + 134)
        if coupon: x, y = C["COUPON"] if coupon is True else coupon; put("coupon", x, y); T(x + 9, y + 18, w("coupon"), hexc("3b2c14"), x + 96)
        cx, cy = C["CARD"]; put("card", cx, cy, card)
        if card == 0:
            n = min(pasted, 99) * 99; s = (w("saved"), f"{n:,}") if page is None else [q[g] for q in BENCH["pages"][page]]; T(cx + 13, cy + 53, s[0], (145, 163, 140), cx + 116); T(cx + 13, cy + 68, s[1], (201, 226, 194), cx + 116)
        ax, ay = C["LEFT"] - scroll, C["TAPE_Y"]; tall = B["tape_h"] + 4; tape = png("tape"); blend(o, tape[:tall, :int(out)], ax, ay)
        if out > 96: T(ax + 10, ay + 16, w("tape"), INK)
        if out >= LONG: T(ax + LONG - 40, ay + 16, "9,999", INK)
        if roll is not None: put("roll", ax + out - 20, ay - 2, roll * 4 + int(out / 9) % 4)
        sy = ay + B["tape_h"] - 1
        for i in range(pasted): put("stub", ax + i * U, sy, i % 4)
        if out2:
            f = ax + LONG; stop = f + out2
            if beak is not None: stop = min(stop, C["MOUTH"])
            if stop > f:
                blend(o, tape[tall:tall * 2, :int(stop - f)], f, ay)
                if stop - f > 110: T(f + 14, ay + 16, w("renew"), INK)
        if mark and not out2:
            x, y = int(ax + 99 * U + 1), int(sy + 3); ww = int(9999 / 99 * U - 99 * U - 2); pen = hexc("d8d2bd"); o[y - 1:y + 4, x] = pen; o[y + 4, x:x + 13] = pen; o[y + 5, x + 13:x + ww] = pen; o[y - 1:y + 5, x + ww - 1] = pen; T(x + round((ww - wide("198")) / 2), y + 19, "198", pen)
        for i, k in fly: k = k * k * (3 - 2 * k); hx, hy = C["HOME"]; put("stub", hx + (ax + i * U - hx) * k, hy + (sy - hy) * k - 30 * np.sin(k * np.pi), i % 4)
        if bit: blend(o, np.full((20, U, 4), (5, 9, 10, 92), np.uint8), bit[0] + 3, bit[1] + 5); put("stub", *bit)
        if hand: put("hand", hand[0] - 20, hand[1] - 11, int(pinch))
        if corners:
            x0, y0, x1, y1 = corners
            for x in (x0, x1):
                for y in (y0, y1): c = hexc("#ffe1a2"); a = slice(x, x + 6) if x == x0 else slice(x - 5, x + 1); b = slice(y, y + 6) if y == y0 else slice(y - 5, y + 1); o[y, a] = c; o[b, x] = c
    if beak is not None: put("beak", C["BEAK"][0] + beak_x, C["BEAK"][1], beak)
    blend(o, png("pool"), 0, 0)
    if hint: label(o, hint[g] if isinstance(hint, (list, tuple)) else hint, 4)
    return o


# ---------------------------------------------------------------- 每一步

def shots(lang):
    g = LANG[lang]; END = C["LEFT"] + B["long"] - C["TAIL"]; asks = next(s for s in STEPS if s[0] == "ask")[1]; seat = lambda pose=(10, 0), **k: dict(x=155, foot=208, pose=pose, z="seat", **k); wx = P["pelican"]["walk"]; side = lambda pose=(13, 0): dict(x=371, foot=208, pose=pose, z="seat"); D = (4, 0); HINT = lambda k: [json.loads(m) for m in re.findall(r"row_text\((\[[^\]]+\])\)", SRC["bench_tape"]) if k in m][0]; TIP = lambda k: [json.loads(m) for m in re.findall(r"row_text\((\[[^\]]+\])\)", SRC["office"]) if k in m][0]
    def talk(o, row):
        say(o, row[1], row[2][g], *((151, 144) if row[1] == "self" else (305, 131)), lang)
        return o

    def dialogue(rows, number, heap):
        for i, row in enumerate(rows):
            mine = row[1] == "self"
            pose = tuple(row[3]) if mine and len(row) > 3 else (10, 0)
            client = ("idle0", 2) if mine else ("talk0", 1)
            o = scene(who=seat(pose), client=client, heap=heap, cam=4, **L)
            tag = number if i == 0 else f"{number}.{i + 1}"
            yield f"{tag} {('主角' if mine else '客户')}　{row[2][1]}", talk(o, row)

    def action(key):
        return next(row for row in STEPS if row[0] == "say" and len(row) > 3 and row[3] == key)

    def tip(o, k): label(o, TIP(k)[g], 238); return o
    L = dict(lang=lang); T = B["tape_h"]
    yield "01 推门进来", tip(scene(lit=False, door=3, papers=-.2, cam=160, who=dict(x=572, foot=228, face=-1, walk=9, z="back"), **L), "走")
    yield "02 坐到桌后，灯还没开", tip(scene(lit=False, who=seat(), cam=4, **L), "开灯")
    yield "03 拽灯绳", scene(who=seat(grip=(248, 184)), pull=True, sway=0, cam=4, **L)
    yield "04 客户进门", scene(who=seat(), door=4, papers=-.25, client=("walk", 9), spot=335 + wx[9], cam=120, **L)
    yield "05 走过来", scene(who=seat(), client=("walk", 38), spot=335 + wx[38], cam=4, **L)
    yield "06 坐下", scene(who=seat((10, 3)), client=("sit", 4), sway=4, cam=4, **L)
    yield "07 从喉囊里掏凭据", scene(who=seat(), client=("take", 7), heap=0, sway=-4, cam=4, **L)
    table_at = STEPS.index(["bench"])
    yield from dialogue(STEPS[1:table_at], "08", 0)
    yield "09 拉开纸带", bench(lang, out=92, roll=0, hand=(136, 86), pinch=True, hint=HINT("拉开"))
    yield "10 自己滚远了", bench(lang, out=900, scroll=C["LEFT"] + 900 - 338, roll=1)
    yield "11 亲手撕", bench(lang, bit=(80, 228), torn=False, hand=(91, 242), pinch=True, hint=HINT("撕下"))
    yield "12 亲手贴", bench(lang, pasted=1, torn=True, bit=(58, 112), hand=(69, 126), pinch=True, cap=1, hint=HINT("贴到"))
    yield "13 剩下的哗啦排上去", bench(lang, pasted=47, scroll=C["LEFT"] + 46 * 16 - C["TAIL"] + 48, fly=[(47, .92), (48, .72), (49, .5), (50, .3), (51, .12)], cap=1, hint=HINT("快一点"))
    yield "14 停在尾巴上，空两截", bench(lang, pasted=99, scroll=END, cap=1, page=1, coupon=True, hand=(78, 232), pinch=True)
    yield "15 翻过会员卡，全打穿了", bench(lang, pasted=99, scroll=END, cap=1, limit=1, mark=1, card=5, coupon=True, hint=HINT("抬头"))
    yield from dialogue(STEPS[table_at + 1:STEPS.index(action("fret"))], "15a", 1)
    yield "16 问怎么办", talk(scene(who=seat(), client=("fret", 3), heap=1, cam=4, **L), action("fret"))
    o = scene(who=seat(), client=("idle0", 2), heap=1, cam=4, **L); menu(o, [a[0][g] for a in asks], 0); yield "17 三个答复", o
    yield "18 选「续卡」：又展开一条", bench(lang, pasted=99, scroll=END + 700, cap=1, limit=1, page=2, out2=962, roll=1)
    yield "19 客户的嘴伸进来，吸回去", bench(lang, pasted=99, scroll=END + 120, cap=1, limit=1, page=0, out2=1616, beak=4)
    yield "20 吞下去了", bench(lang, pasted=99, scroll=END, cap=1, limit=1, page=1, beak=9)
    o = scene(who=seat(), client=("talk0", 3), heap=1, cam=4, **L); say(o, "client", asks[1][1][1][g], 305, 131, lang); yield "21 选「再买两瓶」", o
    yield "22 选「别续卡」", talk(scene(who=seat((13, 4)), client=("roar", 3), heap=1, cam=4, **L), action("roar"))
    o = scene(who=seat((10, 4)), client=("idle0", 4), heap=1, drawer=3, sway=4, cam=4, **L); label(o, "+300 元" if lang == "zh" else "+300", 148, "#d5dfd6", x=201); yield "23 抽屉弹开，三百", o
    yield "24 我只到手三百", talk(scene(who=seat((24, 2)), client=("idle0", 6), heap=1, cam=4, **L), action([24, 2]))
    yield "25 两张单子并排", bench(lang, slips=2)
    yield "26 把椅子搬过来", talk(scene(who=seat(), client=("wave", 3), heap=3, cam=4, **L), action("wave"))
    yield from dialogue(STEPS[STEPS.index(action("wave")) + 1:STEPS.index(["chair"])], "26a", 3)
    yield "27 推椅子", tip(scene(dx=80, slide=True, sway=4, tilt=1, who=dict(x=187, foot=228, pose=(29, 7), z="front"), client=("idle0", 2), heap=3, cam=0, **L), "推椅子")
    yield "28 借过", scene(dx=184, slide=True, sway=-4, who=dict(x=291, foot=228, pose=(29, 8), z="front"), client=("hitch", 3), spot=330, heap=3, cam=52, **L)
    yield "29 挤着坐下，灯晃一下", scene(dx=216, sway=8, tilt=-2, who=side((13, 1)), client=("squeeze", 2), spot=327, heap=3, cam=112, **L)
    yield "30 安静一会儿", scene(dx=216, who=side(), client=("squeeze", 9), spot=327, heap=3, cam=112, **L)
    yield "31 下一位见习律师停在门口", scene(dx=216, door=4, papers=-.2, who=side((21, 7)), client=("turn", 2), spot=327, heap=3, trainee=(28, 2), cam=160, **L)
    yield "32 可以起身走了", scene(dx=216, door=4, who=dict(x=470, foot=228, face=1, walk=9, z="back"), client=("squeeze", 5), spot=327, heap=3, trainee=(28, 0), cam=160, **L)


def main():
    lang = next((a for a in sys.argv[1:] if a in LANG), "zh"); want = [a for a in sys.argv[1:] if a.isdigit()]; out = next((a[6:] for a in sys.argv[1:] if a.startswith("--out=")), str(art.DOC / f"分步_{lang}.png"))
    pick = [(n, o) for n, o in shots(lang) if not want or n[:2] in want]; k = 2 if len(pick) > 2 else 4; cols = 4 if len(pick) > 9 else 2 if len(pick) > 1 else 1; w, h = 480 * k, 270 * k + 26; im = Image.new("RGB", (cols * (w + 8), -(-len(pick) // cols) * (h + 8)), (12, 14, 16)); d = ImageDraw.Draw(im)
    for i, (n, o) in enumerate(pick): x, y = i % cols * (w + 8), i // cols * (h + 8); im.paste(Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).resize((w, 270 * k), 0), (x, y + 24)); d.text((x + 4, y + 4), n, font=FONT, fill=(220, 214, 190))
    im.save(out); bad = [q for q in OUT if (len(q) > 3 and q[3] and q[2] > q[3] - 3) or (len(q) < 4 and (q[1] < 0 or q[2] > 480))]
    print(len(pick), "格；出框的字：", [(q[0], round(q[1]), round(q[2]), q[3] if len(q) > 3 else 480) for q in bad] or "没有")


if __name__ == "__main__": main()
