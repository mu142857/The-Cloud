"""店开门以后的一屏：用导出的成品（oscar_look/replay.py 那套公式）拼，店主换进「路人」那张表里，所以站位、倒影、前后都和游戏一样。
python3 -B oscar_shops/scene.py → docs/奥斯卡商业城/店铺/第一步/"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image
from oscar_look import replay as RP
from oscar_look.kit import K
from oscar_shops import people as PE, ui, book
P = Path(__file__).resolve().parents[2]; OUT = P.parent / "docs/奥斯卡商业城/店铺/第一步"; HERO = Image.open(P / "art/hero/hero.png").convert("RGBA")
class Mall(RP.Game):
    def __init__(s):
        super().__init__(); s.sheet = Image.open(RP.A / "路人.png").convert("RGBA"); s.n0 = None; s.stand0 = list(s.d["people"]["stand"]); s.main0 = s.main.copy()
        q = s.p; s.p = lambda n: s.sheet if n == "路人" else q(n)
    def cast(s, drop=(), add=()):
        """drop：画里这些位置的路人先请走；add：[(图 96×100, x, y)]"""
        H = s.d["people"]; w, h = H["cell"]; I, c = H["idle"], H["cols"]; st = [q for q in s.stand0 if not any(abs(q[1] - x) < 6 and abs(q[2] - y) < 14 for x, y in drop)]
        base = Image.open(RP.A / "路人.png").convert("RGBA"); r0 = base.height // h; rows = math.ceil(len(add) * I / c) + 1; s.sheet = Image.new("RGBA", (base.width, (r0 + rows) * h)); s.sheet.paste(base, (0, 0)); k = math.ceil(r0 * c / I)
        for im, x, y in add:
            for i in range(I): n = k * I + i; s.sheet.paste(im.crop((21, 13, 75, 99)), (n % c * w, n // c * h))
            st.append([k, x, y]); k += 1
        s.d["people"]["stand"] = st
def hero(cell=(0, 0), face=1): im = HERO.crop((cell[0] * 80, cell[1] * 76, cell[0] * 80 + 80, cell[1] * 76 + 76)); return im if face > 0 else im.transpose(Image.FLIP_LEFT_RIGHT)
def board(words):
    """俱乐部门楣上的行情牌：和交易所那条是同一种，深酒红底、铜框，字能翻"""
    W = 132; c = K(W, 20); c.rect(0, 0, W, 20, "copper", 4.4); c.rect(0, 0, W, 1, "copper", 8); c.rect(0, 18, W, 20, "copper", 2.6); c.rect(0, 1, 1, 18, "copper", 6.6); c.rect(W - 1, 1, W, 18, "copper", 3); c.rect(2, 2, W - 2, 18, "wine", 1); c.rect(2, 2, W - 2, 4, "wine", .2); im = c.image()
    for i, (n, v) in enumerate(words): ui.text(im, 9 + i * 41, 15, n, "#e6ad63"); ui.text(im, 9 + i * 41 + 16, 15, v, "#efc98a" if v[0] == "+" else "#c1543f")
    return im
S = book.SHOPS
# 主角站哪、朝哪；请走谁；谁站哪（名、忙不忙、x、y、朝哪、光从哪边、多暖）
SET = {
 "antique": dict(hero=(801, 1380), face=1, drop=[(838, 1380)], add=[("鼹", 0, 832, 1380, -1, "l", .7), ("企鹅", 0, 926, 1380, 1, "l", .5), ("麋", 0, 961, 1380, -1, "l", .5)], who=0),
 "hats": dict(hero=(893, 1380), face=1, drop=[(838, 1380)], add=[("企鹅", 1, 926, 1380, 1, "l", .6), ("麋", 0, 961, 1380, -1, "l", .6), ("鼹", 1, 832, 1380, -1, "l", .7)], who=0, tape=1),
 "club": dict(hero=(1838, 1380), face=-1, drop=[(1642, 1478)], add=[("长颈", 1, 1808, 1380, -1, "l", .5)], who=0, board=1),
 "pawn": dict(hero=(1562, 1590), face=1, drop=[(1588, 1590), (1642, 1478)], add=[("鸮", 0, 1594, 1590, -1, "l", .7), ("蜗牛", 0, 1688, 1590, -1, "l", .5)], who=0),
 "soap": dict(hero=(4116, 1350), face=1, drop=[], add=[("河马", 0, 4152, 1350, -1, "l", .6)], who=0),
 "member": dict(hero=(4480, 1450), face=-1, drop=[], add=[], at=(4452, 1450), top=54),
 "canteen": dict(hero=(3362, 1590), face=1, drop=[], add=[], at=(3392, 1590), top=81),
 "shoes": dict(hero=(1716, 1590), face=-1, drop=[(1588, 1590), (1642, 1478)], add=[("蜗牛", 0, 1686, 1590, -1, "l", .5), ("鸮", 0, 1594, 1590, -1, "l", .7)], who=0),
 "auction": dict(hero=(3972, 1170), face=1, drop=[], add=[], at=(4001, 1170), top=106)}
TOPS = {"鼹": 48, "企鹅": 68, "长颈": 88, "鸮": 56, "河马": 62, "蜗牛": 62, "犀": 66}
G = None
def shot(k, t=3.0, busy=None, cell=(0, 0), q=None, front=True, tape_=True):
    """→ (一屏, 镜头, 对方在屏幕上的 x、脚、头顶)"""
    global G; G = G or Mall(); q = {**SET[k], **(q or {})}; add = []
    for i, (n, b, x, y, f, lit, w) in enumerate(q["add"]): b = busy if busy is not None and i == q.get("who") else b; add.append((PE.sprite(n, bool(b), f, lit, w), x, y))
    G.cast(q["drop"], add); G.main = G.main0.copy()
    if q.get("board"): G.main.alpha_composite(board((("金", "+3"), ("云", "-6"), ("纸", "-9"))), (1752 - 66, 1209))
    if q.get("tape") and tape_:                                                                                      # 软尺：从左边翅膀尖绕过两只角，再垂下来
        c = K(80, 60); PE.tape(c, [(23, 28), (28, 22), (37, 18), (48, 18), (57, 22), (60, 29)]); PE.tape(c, [(23, 28), (22, 36), (24, 43), (22, 50)]); q["prop"] = (c.image(), 914, 1300)
    G.hero = hero(cell, q["face"]); hx, hy = q["hero"]; cx, cy = q.get("cam") or G.cam(hx, hy); im = G.view(cx, cy, (hx, hy) if not q.get("nohero") else None, t, front)
    if "prop" in q: a, x, y = q["prop"]; im = im.convert("RGBA"); im.alpha_composite(a, (x - cx, y - cy)); im = im.convert("RGB")
    x, y = q["at"] if "at" in q else q["add"][q["who"]][2:4]; top = q.get("top") or TOPS[q["add"][q["who"]][0]]; return im, (cx, cy), (x - cx, y - cy, y - cy - top)
def save(im, n, big=4): OUT.mkdir(parents=True, exist_ok=True); im.save(OUT / f"{n}_1倍.png"); im.resize((im.width * big, im.height * big), 0).save(OUT / f"{n}_{big}倍.png")
NAME = {"antique": "古董店", "hats": "帽子店", "club": "俱乐部", "pawn": "典当行", "soap": "洗澡水", "member": "会员柜台", "canteen": "食堂", "shoes": "擦鞋", "auction": "拍卖行"}
def opened(k): im, _, (x, y, _t) = shot(k); ui.tag(im, x, y, book.MENU["hint"][0]); return im
def options(k, pick, lang=0): s = S[k]; im, _, (x, y, t) = shot(k, busy=0 if k != "club" else 0); ui.menu(im, x, y, [book.MENU[m][lang] for m in s["menu"]], pick); ui.bubble(im, x, t - 3, s["hello"][lang], 204); return im
def trade(k, t, lang=0, money=300, words="hello"):
    s = S[k]; g = book.THINGS[t]; im, _, (x, y, top) = shot(k, busy=0); W = book.WORDS; ui.goods(im, x, y, Image.open(P / f"art/oscar/bag/{t}.png"), g["name"][lang], f"{g['tag']:,}", W["buy"][lang], W["back"][lang], len(s["sell"]) > 1, money < g["tag"]); words and ui.bubble(im, x, top - 3, s[words][lang], 204); ui.purse(im, f"{W['money'][lang]}  {money:,}"); return im
if __name__ == "__main__":
    import os
    z = sys.argv[1:] or list(SET); o = Image.new("RGB", (3 * 484, 274 * -(-len(z) // 3)))
    for i, k in enumerate(z): o.paste(opened(k), (i % 3 * 484, i // 3 * 274))
    o.resize((o.width * 2, o.height * 2), 0).save(os.environ["S"] + "/sc.png")
