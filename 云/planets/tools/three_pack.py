#!/usr/bin/env python3
"""三件能变的小物件（倒扣的糖锅、立着的卷毯、桥上的驮鞍）装进游戏：python3 -B tools/three_pack.py，换了图就重跑，再 --import。
读 ../art/sand_town/大秤_小件/三件/（云/tools/sand_town/大秤/三件.py 交 出的），写
  art/newlook/touch/{jishi,ganji}/图.png、props/<名>.png    碰了歪的几格；平时那张，town.gd 当小物件
  art/newlook/touch/三件/<名>_她变的_{0,1,2}.png           她变出来的样子，带破绽
  data/maps/touch_{jishi,ganji}.json                      摆在哪，写法看 scripts/touch.gd。手感在 data/touch.json 的「铜锅、卷毯、驮鞍」
  audio/sfx/pan_bong.wav、saddle_shake.wav                合成的"""
import json, wave
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parent.parent; S = R / "../art/sand_town/大秤_小件/三件"; D = json.loads((S / "三件.json").read_text())
BLOCKS = {b["id"]: b["at"] for b in json.loads((R / "data/maps/sand.json").read_text())["blocks"]}
KIND = {"倒扣的糖锅": "铜锅", "立着的卷毯": "卷毯", "桥上的驮鞍": "驮鞍"}
SOIL = {"jishi": ["#c9a583", "#a97f66", "#6e4a40"], "ganji": ["#8a5f49", "#6b4438", "#452a26"]}
def pack(name, block):
    out = R / f"art/newlook/touch/{name}"; (out / "props").mkdir(parents=True, exist_ok=True); at = BLOCKS[block]; pics, things, row, y = {}, [], [], 1
    for n, q in D.items():
        if q["块"] != block: continue
        w, h = q["画布"]; fx, fy = q["脚底"]; st = Image.open(S / f"{n}_歪.png"); k = q["每边几格"]; cells, x, tall = [], 1, 0
        for i in range(2 * k + 1):
            f = st.crop((w * i, 0, w * i + w, h)); b = f.getbbox(); f = f.crop(b); row.append((f, x, y)); cells.append([x, y, f.width, f.height, fx - b[0], fy - b[1]]); x += f.width + 1; tall = max(tall, f.height)
        y += tall + 1; one = Image.open(S / f"{n}.png"); b = one.getbbox(); one.crop(b).save(out / f"props/{n}.png"); c = cells[k]
        assert one.crop(b).tobytes() == row[-k - 1][0].tobytes(), n
        pics[n] = {"cells": cells, "mid": k, "roll": 0, "turns": 1, "tight": c[2] - 6, "high": c[3], "stand": [c[4], c[5]], "shards": []}
        for i in range(3): p = R / "art/newlook/touch/三件"; p.mkdir(parents=True, exist_ok=True); Image.open(S / f"{n}_她变的_{i}.png").save(p / f"{n}_她变的_{i}.png")
        things.append({"kind": KIND[n], "pic": n, "x": q["x"] - at[0], "y": q["y"] - at[1], "prop": n, "add": True, "turns_to": f"touch/三件/{n}_她变的"})
    sheet = Image.new("RGBA", (max(a + f.width for f, a, _ in row) + 1, y)); [sheet.paste(f, (a, b)) for f, a, b in row]; sheet.save(out / "图.png"); xs, ys = [t["x"] for t in things], [t["y"] for t in things]
    j = {"_comment": "tools/three_pack.py 生成，不要手改。写法看 scripts/touch.gd", "id": name, "block": block, "pic": f"res://planets/art/newlook/touch/{name}/图.png", "props": f"res://planets/art/newlook/touch/{name}/", "dust": False,
         "rect": [min(xs) - 60, min(ys) - 80, max(xs) - min(xs) + 120, max(ys) - min(ys) + 160], "soil": [[xs[0], *SOIL[name]]], "pics": pics, "things": things}
    (R / f"data/maps/touch_{name}.json").write_text(json.dumps(j, ensure_ascii=False, indent=1) + "\n"); print(name, sheet.size, [(t["pic"], t["x"], t["y"]) for t in things])
def save(n, x, top):
    x = x * np.minimum(1, np.arange(len(x))[::-1] / 1300) * np.minimum(1, np.arange(len(x)) / 40); x = x / np.abs(x).max() * top
    with wave.open(str(R / f"audio/sfx/{n}.wav"), "wb") as w: w.setparams((1, 2, 44100, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
def sounds():
    r = np.random.default_rng(3); t = np.arange(int(44100 * 1.1)) / 44100; T = 2 * np.pi * t
    # 扣着的大铜锅：闷闷的一声「哐」，锅沿在石头上又磕了两下
    one = lambda s, k: np.where(t >= s, k * sum(a * np.sin(2 * np.pi * f * (t - s)) * np.exp(-np.maximum(t - s, 0) / d) for f, a, d in ((186, 1, .28), (311, .7, .2), (497, .45, .13), (842, .3, .07), (1460, .18, .03))), 0)
    save("pan_bong", one(0, 1) + one(.19, .4) + one(.33, .22), .6)
    # 驮鞍：木架子咯噔一下，小铜铃跟着响几声
    y = .8 * np.sin(T * 210) * np.exp(-t / .03) + .5 * np.sin(T * 610) * np.exp(-t / .015)
    for k in range(6): s = .05 + k * .1 + r.uniform(-.02, .02); u = np.maximum(t - s, 0); y += (t >= s) * .55 * .75 ** k * (np.sin(2 * np.pi * 2100 * u) + .5 * np.sin(2 * np.pi * 3420 * u)) * np.exp(-u / .06)
    save("saddle_shake", y, .5)
pack("jishi", "sand_ji_s2"); pack("ganji", "sand_ganji"); sounds()
