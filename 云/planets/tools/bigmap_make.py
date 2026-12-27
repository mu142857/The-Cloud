#!/usr/bin/env python3
"""造一片假的大地图（30240×2800，64 块），只给 scripts/stream_selftest.gd 测边走边加载用。出在 test/bigmap/，不进仓库、不进正式数据。
七块是「槐树下」的翻版（真的能进屋、能变小物件，背景换成噪点图），十四块是坡路，下面垫着实心的土，最底下一整条地洞。
背景故意画满杂点：压不小、读得慢，比正式图更吃力，量出来的用时偏保守。
"""
import json, random, shutil
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "test/bigmap"
SRC = ROOT / "art/areas/sand_huaishu"
W, CAVE_Y, BOTTOM = 1440, 2260, 2800
#        列：0 1 2 3 4 5 6 7 8 9 10 ...
KIND = "STTSSSTSSSTTSSSSTSSST"
TOWN_Y = {1: 900, 2: 900, 6: 1300, 10: 640, 11: 640, 16: 1200, 20: 760}      # 镇子那块的顶在哪
rng = random.Random(7)
np_rng = np.random.default_rng(7)
if OUT.exists(): shutil.rmtree(OUT)

seam = [None] * (len(KIND) + 1)                                                # 每条接缝处路面有多高
for c, y in TOWN_Y.items():
    seam[c], seam[c + 1] = y + 401.9 if seam[c] is None else seam[c], y + 399.3
seam[0] = 1250.0
known = [i for i, v in enumerate(seam) if v is not None]
for a, b in zip(known, known[1:]):
    for i in range(a + 1, b): seam[i] = round(seam[a] + (seam[b] - seam[a]) * (i - a) / (b - a), 1)


def noise(w, h, base, spread=26):
    """2 像素一格的杂点，十二种颜色"""
    pal = np.clip(np.array(base) + np_rng.integers(-spread, spread, (12, 1)) + np_rng.integers(-8, 8, (12, 3)), 0, 255)
    im = pal[np_rng.integers(0, 12, ((h + 1) // 2, (w + 1) // 2))].repeat(2, 0).repeat(2, 1)[:h, :w]
    return np.dstack([im, np.full((h, w), 255)]).astype(np.uint8)


def save(bid, name, a):
    (OUT / bid).mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(OUT / bid / f"{name}.png")


def ground(w, h, road, base):
    """road = [(x, y), …]：路面以上透明，以下是土"""
    a = noise(w, h, base)
    top = np.interp(np.arange(w), [p[0] for p in road], [p[1] for p in road])
    a[np.arange(h)[:, None] < np.round(top)[None, :]] = 0
    return a


def front(w, h, y):
    a = np.zeros((h, w, 4), np.uint8)
    for x in range(60, w - 60, 300): a[y:y + 26, x:x + 40] = (70, 40, 50, 255)
    return a


def walk(bid, book):
    (OUT / bid).mkdir(parents=True, exist_ok=True)
    (OUT / bid / "walk.json").write_text(json.dumps(book, ensure_ascii=False))


LAY = lambda *n: [{"name": x, "speed": [1.25, 1] if x == "front" else [1, 1]} for x in n]
blocks, bridges = [], []
for c, kind in enumerate(KIND):
    x = c * W
    if kind == "T":
        bid, y = f"town{c}", TOWN_Y[c]
        shutil.copytree(SRC, OUT / bid, ignore=shutil.ignore_patterns("*.import", "sky.png", "plain.png", "正式.json"))
        for n, base in dict(cliff=(170, 110, 84), upper=None, lower=None, main=(140, 84, 66)).items():
            a = np.array(Image.open(SRC / f"{n}.png").convert("RGBA"))
            if base is None: base = (120, 120, 70)
            full = noise(a.shape[1], a.shape[0], base)
            full[a[..., 3] == 0] = 0
            save(bid, n, full)
        if c == 1: home = bid; [shutil.copy(SRC / f"{n}.png", OUT / bid) for n in ("sky", "plain")]
    else:
        bid = f"road{c}"
        l, r = seam[c], seam[c + 1]
        y = round((l + r) / 2) - 300
        at = {"L": (0, l - y), "R": (W, r - y)}
        mid = lambda px: round(l - y + (r - l) * px / W + rng.uniform(-12, 12), 1)
        pts = [at["L"], (240, mid(240)), (480, mid(480)), (720, mid(720)), (960, mid(960)), (1200, mid(1200)), at["R"]]
        up, down = pts[2], pts[4]
        top = (480, up[1] - 92)
        nodes = {"L": at["L"], "U": up, "D": down, "R": at["R"], "P0": (400, top[1]), "P": top, "P1": (580, top[1])}
        paths = [dict(a="L", b="U", kind="walk", points=pts[:3]), dict(a="U", b="D", kind="walk", points=pts[2:5]), dict(a="D", b="R", kind="walk", points=pts[4:]),
                 dict(a="P0", b="P", kind="platform", points=[nodes["P0"], top]), dict(a="P", b="P1", kind="platform", points=[top, nodes["P1"]]),
                 dict(a="U", b="P", kind="ladder", points=[up, top])]
        walk(bid, dict(size=[W, 540], spawn="L", wall_h=90, nodes=nodes, paths=paths, open_ends=["P0", "P1"], layers=LAY("cliff", "main", "front")))
        save(bid, "cliff", ground(W, 540, [(p[0], max(0, p[1] - 150)) for p in pts], (176, 116, 88)))
        save(bid, "main", ground(W, 540, pts, (140, 84, 66)))
        save(bid, "front", front(1800, 540, 500))
    blocks.append(dict(id=bid, at=[x, y]))
    # 中间垫的土，再往下是地洞
    gap = CAVE_Y - (y + 540)
    walk(f"rock{c}", dict(size=[W, gap], spawn="-", nodes={}, paths=[], layers=LAY("main")))
    save(f"rock{c}", "main", noise(W, gap, (110, 64, 60)))
    blocks.append(dict(id=f"rock{c}", at=[x, y + 540]))
    road = [(0, 380), (480, 392), (960, 372), (W, 380)]
    walk(f"cave{c}", dict(size=[W, 540], spawn="M", wall_h=90, nodes={"L": road[0], "M": road[1], "D": road[2], "R": road[3]},
                          paths=[dict(a="L", b="M", kind="walk", points=road[:2]), dict(a="M", b="D", kind="walk", points=road[1:3]), dict(a="D", b="R", kind="walk", points=road[2:])],
                          layers=LAY("cliff", "main")))
    save(f"cave{c}", "cliff", noise(W, 540, (84, 52, 60)))
    save(f"cave{c}", "main", ground(W, 540, road, (60, 38, 50)))
    blocks.append(dict(id=f"cave{c}", at=[x, CAVE_Y]))
    if c in (3, 8, 14, 19): bridges.append(dict(a=f"road{c}/D", b=f"cave{c}/D", kind="ladder"))

# 人：一个来回走、跨过 1|2 两块接缝的，几个站着的；看守在接缝左边一点，朝右看
STREET = 400
cast = dict(residents=[dict(area="town1", name="过缝", who="sand_porter", at=1380, y=STREET, **{"from": 1300, "to": 1560}, facing=1, act="hitch", times=1, idle=1),
                       dict(area="town2", name="豆子", who="sand_kid", at=896, y=STREET, facing=1, act="toss", times=2, idle=3),
                       dict(area="town2", name="大坑", who="sand_dakeng", at=280, y=STREET, facing=1, fades="mian", act="eat", times=3, idle=2),
                       dict(area="town10", name="缸婆", who="sand_counter", at=516, y=STREET, facing=-1, act="count", times=4, idle=1)],
            patrols=[dict(area="town10", name="看缝", who="sand_sentry", kind="guard", at=1400, y=STREET, facing=1)])
walk("corner", dict(size=[64, 64], spawn="-", nodes={}, paths=[], layers=[]))              # 空块，定住左上角 (0, 0)，自测里的坐标照这个算
blocks.append(dict(id="corner", at=[0, 0]))
for b in blocks: b["at"] = [b["at"][0] - 5000, b["at"][1] - 700]              # 故意用负的位置，读进来应该自动挪回去
(OUT / "map.json").write_text(json.dumps(dict(_comment="假的，只给自测用", art="res://planets/test/bigmap/", home=home, blocks=blocks, bridges=bridges, cast=cast), ensure_ascii=False, indent=1))
print(f"假大地图：{len(blocks)} 块，{len(KIND) * W}×{BOTTOM}，{sum(1 for _ in OUT.rglob('*.png'))} 张图，{sum(p.stat().st_size for p in OUT.rglob('*.png')) / 1e6:.0f} MB")
