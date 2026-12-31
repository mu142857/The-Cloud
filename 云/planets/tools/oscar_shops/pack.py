"""店铺进游戏用的图：店主（会换姿势）、行情牌、背包里的小图、典当行柜台、偷窃界面。python3 -B oscar_shops/pack.py [steal]（带 steal 只出偷窃那套）
出：art/oscar/shops/ 店主.png、行情牌.png、当铺_底.png、当铺_店主.png、货_<id>.png（柜台上，一格 = 游戏里半格）；art/oscar/bag/<id>.png（24×24）；data/oscar_mall_shops.json 里的 cast。
art/oscar/shops/偷/<店>/：半身像.png（360×160 一格，一行一种神态，次序同 faces.POSES；五列：身子、手、头闭嘴、半开、张开）、手.png、包.png、店里.png。
店主一行一位：0-7 平时喘气，8、9 换过去，10-17 看不见你的时候喘气，18-25 护着包喘气（只有偷得着的三家有）。朝向、受光和路人一样画死在图里。"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image
from oscar_look import light as LI
from oscar_shops import book, people as PE, scene as SC, screen as SS, things, ui, faces as FA, grab, bags
P = Path(__file__).resolve().parents[2]; OUT = P / "art/oscar/shops"; BAG = P / "art/oscar/bag"
# 谁、x、脚底、朝哪、光从哪边、多暖；前面几位是店主（名字 = 店），麋鹿是量头的客人
CAST = [("antique", "鼹", 832, 1380, -1, "l", .7), ("hats", "企鹅", 926, 1380, 1, "l", .5), ("club", "长颈", 1808, 1380, -1, "l", .5), ("pawn", "鸮", 1594, 1590, -1, "l", .7), ("soap", "河马", 4152, 1350, -1, "l", .6), ("shoes", "蜗牛", 1686, 1590, -1, "l", .5), ("hats_客", "麋", 961, 1380, -1, "l", .5)]
CALM = 8; TURN = (.35, .7)
air = lambda i: .7 - .7 * math.cos(i / CALM * 2 * math.pi)
def keepers():
    rows = json.loads((P / "data/oscar_mall_life.json").read_text())["glow"]["rows"]; ims = []
    for _, k, x, y, f, lit, w in CAST:
        st = [(0, air(i)) for i in range(CALM)] + [(u, 0) for u in TURN] + [(1, air(i)) for i in range(CALM)] + [(2, air(i)) for i in range(CALM)]
        if k == "鸮": st = st[:-CALM] + st[:CALM]
        if k in ("河马", "蜗牛", "麋"): st = st[:CALM] + [st[0]] * (len(st) - CALM)
        ims.append([LI.rim(PE.sprite(k, u, f, lit, w, air=a), LI.warmth(rows, x, y)) for u, a in st])
    box = [im.getbbox() for r in ims for im in r]; w = max(max(48 - b[0], b[2] - 48) for b in box) * 2; h = 99 - min(b[1] for b in box); n = len(ims[0]); o = Image.new("RGBA", (w * n, h * len(ims)))
    for j, r in enumerate(ims):
        for i, im in enumerate(r): o.paste(im.crop((48 - w // 2, 99 - h, 48 + w // 2, 99)), (i * w, j * h))
    o.save(OUT / "店主.png"); tape(w, h); return {"cell": [w, h], "calm": CALM, "turn": len(TURN), "hug": CALM * 2 + len(TURN), "who": [{"id": q[0], "at": [q[2], q[3]], "top": 99 - min(im.getbbox()[1] for im in r)} for q, r in zip(CAST, ims)]}
def tape(w, h):
    """量头的软尺：绕过两只角，垂下来那头卷着。另一张：盖在人前面"""
    c = SC.K(80, 60); PE.tape(c, [(23, 28), (28, 22), (37, 18), (48, 18), (57, 22), (60, 29)]); PE.tape(c, [(23, 28), (22, 36), (24, 43), (22, 50)]); c.image().save(OUT / "软尺.png")
def guards():
    """商场保安和后门的失物台"""
    from oscar_shops import guard
    guard.desk().save(OUT / "失物台.png"); return guard.pack(OUT / "保安.png")
def boards():
    """俱乐部门楣上的行情牌，翻一次换一张"""
    L = ((("金", "+3"), ("云", "-6"), ("纸", "-9")), (("金", "+4"), ("云", "-8"), ("纸", "+1")), (("金", "+2"), ("云", "+5"), ("纸", "-9")), (("金", "+9"), ("云", "-6"), ("纸", "-2")))
    ims = [SC.board(q) for q in L]; o = Image.new("RGBA", (ims[0].width, 20 * len(ims))); [o.paste(im, (0, i * 20)) for i, im in enumerate(ims)]; o.save(OUT / "行情牌.png")
def small(im, n=24, m=22):
    """界面里的货（半格一点）缩成背包里的一格一点：一小块里取占得最多的那个颜色，不糊；占不到一半的算空"""
    a = im.crop(im.getbbox()); k = max(a.width, a.height) / m; k = max(k, 1.0); w, h = max(1, round(a.width / k)), max(1, round(a.height / k)); z = np.array(a).astype(int); o = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            q = z[int(y * a.height / h):max(int(y * a.height / h) + 1, math.ceil((y + 1) * a.height / h)), int(x * a.width / w):max(int(x * a.width / w) + 1, math.ceil((x + 1) * a.width / w))].reshape(-1, 4); on = q[q[:, 3] > 127]
            if len(on) * 2 < len(q): continue
            mid = np.median(on[:, :3], 0); o[y, x] = (*on[np.abs(on[:, :3] - mid).sum(1).argmin()][:3], 255)
    b = Image.new("RGBA", (n, n)); b.paste(Image.fromarray(o), ((n - w) // 2, (n - h + 1) // 2)); return b
def goods():
    for t in book.THINGS: im = things.icon(t); im.save(OUT / f"货_{t}.png"); small(im).save(BAG / f"{t}.png")
def counter():
    """柜台那一屏里不动的东西一张，猫头鹰两张脸各一张；字、你带来的、绒布上那件归游戏画"""
    s = SS.Screen(); s.spr(SS.back("pawn"), 4, 4); c = SS.K(296, 186); SS.counter(c, 0, 0, 296, 186); SS.cloth(c); s.spr(c.image().resize((592, 372), 0), 92, 84); s.panel(4); s.panel(392)
    for i in range(6): s.spr(SS.art("slot"), 22 + i % 2 * 26, 108 + i // 2 * 27)
    s.im.convert("RGB").save(OUT / "当铺_底.png"); A = [FA.bust("鸮", u) for u in (0, .33, .66, 1)] + [FA.bust("鸮", 0, 1), FA.bust("鸮", 0, 2), FA.bust("鸮", 0, 0, wink=True)]; o = Image.new("RGBA", (360 * len(A), 152)); [o.paste(q.crop((0, 0, 360, 152)), (i * 360, 0)) for i, q in enumerate(A)]      # 0-3 转头，4 5 张嘴，6 眨眼
    o.save(OUT / "当铺_店主.png"); SS.art("frame_top").save(OUT / "当铺_框.png")
KIND = {"antique": "鼹", "hats": "企鹅", "club": "长颈"}
def steal():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: list(ex.map(one, KIND))
def one(k):
    D = OUT / "偷" / k; D.mkdir(parents=True, exist_ok=True); o = Image.new("RGBA", (1800, 160 * len(FA.POSES)))
    for j, p in enumerate(FA.POSES):
        for m in range(3):
            L = FA.parts(KIND[k], p, m); o.paste(L[1], (720 + m * 360, j * 160)); m or [o.paste(L[a], (b * 360, j * 160)) for a, b in ((0, 0), (2, 1))]
    o.save(D / "半身像.png"); grab.sheet(k).save(D / "手.png"); bags.BAG[k]().out().save(D / "包.png"); SS.back(k).convert("RGB").save(D / "店里.png")
def main():
    OUT.mkdir(parents=True, exist_ok=True); cast = keepers(); boards(); goods(); counter(); cast["guard"] = guards(); p = P / "data/oscar_mall_shops.json"; book.write(); d = json.loads(p.read_text()); cast["shops"] = {k: {"stand": q["hero"][0], "top": q.get("top") or SC.TOPS[q["add"][q["who"]][0]]} for k, q in SC.SET.items()}; d["cast"] = cast; p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); print("ok", cast["cell"], [(q["id"], q["top"]) for q in cast["who"]])
def only_guards():
    """只重出保安：python3 -B oscar_shops/pack.py guard"""
    p = P / "data/oscar_mall_shops.json"; g = guards(); book.write(); d = json.loads(p.read_text()); d["cast"]["guard"] = g; p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); print(g)
if __name__ == "__main__": only_guards() if "guard" in sys.argv else ("steal" in sys.argv or main(), steal())
