#!/usr/bin/env python3
"""造一张能绕圈、能往里走的小地图，只给 scripts/ring_selftest.gd 用。出在 test/ringmap/，不进仓库、不进正式数据。
近的一圈四块：镇 路 路 镇（两头的镇子接成一圈，接缝上街面、上街、地下三层都要接得上）；远的一圈三块路。
路口三个：一个旁边什么都没有，一个离梯子只有 12 像素，一个就在一扇门的正门口。"""
import json, random, shutil
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT, SRC, W = ROOT / "test/ringmap", ROOT / "art/areas/sand_huaishu", 1440
if OUT.exists(): shutil.rmtree(OUT)
rng = np.random.default_rng(3)
walk = lambda bid, book: ((OUT / bid).mkdir(parents=True, exist_ok=True), (OUT / bid / "walk.json").write_text(json.dumps(book, ensure_ascii=False)))
LAY = [{"name": n, "speed": [1.25, 1] if n == "front" else [1, 1]} for n in ("main", "front")]


def road(bid, l, r, base, seed):
    """一块坡路：l、r 是两头路面在这一块里的高度"""
    q = random.Random(seed)
    pts = [(0, l)] + [(x, round(l + (r - l) * x / W + q.uniform(-14, 14), 1)) for x in (240, 480, 720, 960, 1200)] + [(W, r)]
    U, D = pts[2], pts[4]
    G = (492, round(U[1] + (pts[3][1] - U[1]) * 12 / 240, 2))
    top = (480, U[1] - 92)
    nodes = {"L": pts[0], "U": U, "G": G, "D": D, "R": pts[-1], "P0": (400, top[1]), "P": top, "P1": (580, top[1])}
    paths = [dict(a="L", b="U", kind="walk", points=pts[:3]), dict(a="U", b="G", kind="walk", points=[U, G]), dict(a="G", b="D", kind="walk", points=[G] + pts[3:5]), dict(a="D", b="R", kind="walk", points=pts[4:]),
             dict(a="P0", b="P", kind="platform", points=[nodes["P0"], top]), dict(a="P", b="P1", kind="platform", points=[top, nodes["P1"]]), dict(a="U", b="P", kind="ladder", points=[U, top])]
    walk(bid, dict(size=[W, 540], spawn="L", wall_h=90, nodes=nodes, paths=paths, open_ends=["P0", "P1"], layers=LAY))
    a = np.zeros((540, W, 4), np.uint8)
    pal = np.clip(np.array(base) + rng.integers(-22, 22, (10, 1)), 0, 255)
    a[..., :3] = pal[rng.integers(0, 10, (68, W // 8))].repeat(8, 0)[:540].repeat(8, 1)
    a[..., 3] = 255
    a[np.arange(540)[:, None] < np.round(np.interp(np.arange(W), [p[0] for p in pts], [p[1] for p in pts]))[None, :]] = 0
    Image.fromarray(a).save(OUT / bid / "main.png")
    f = np.zeros((540, 1800, 4), np.uint8)
    for x in range(60, 1740, 300): f[505:530, x:x + 40] = (70, 40, 50, 255)
    Image.fromarray(f).save(OUT / bid / "front.png")


blocks = []
for k, bid in ((0, "town0"), (3, "town3")):
    shutil.copytree(SRC, OUT / bid, ignore=shutil.ignore_patterns("*.import", "正式.json"))
    blocks.append(dict(id=bid, at=[k * W, 0]))
road("road1", 399.3, 420, (140, 84, 66), 1); road("road2", 420, 401.9, (150, 96, 70), 2)
blocks += [dict(id="road1", at=[W, 0]), dict(id="road2", at=[2 * W, 0])]
for k in range(3):                                                                # 远的一圈：自己一套坐标，故意用负的
    road(f"far{k}", 300, 300, (190, 140, 110), 10 + k)
    blocks.append(dict(id=f"far{k}", at=[k * W - 700, -300], ring="far"))
cast = dict(residents=[dict(area="town0", name="豆子", who="sand_kid", at=120, y=400, facing=1, act="toss", times=2, idle=3),
                       dict(area="town3", name="过缝", who="sand_porter", at=1380, y=400, **{"from": 1330, "to": 1430}, facing=1, act="hitch", times=1, idle=1)],
            patrols=[dict(area="town3", name="看缝", who="sand_sentry", kind="guard", at=1400, y=400, facing=1)])
(OUT / "map.json").write_text(json.dumps(dict(_comment="假的，只给自测用", art="res://planets/test/ringmap/", home="town0", rings={"": dict(wrap=True), "far": dict(wrap=True, home="far1")}, blocks=blocks,
    roads=[dict(a="road1/D", b="far1/D"), dict(a="road2/G", b="far2/G"), dict(a="town0/缸婆家门口", b="far0/D")], cast=cast), ensure_ascii=False, indent=1))
print(f"绕圈的假地图：{len(blocks)} 块")
