"""街上本来就有的罐子、筐、箱子、袋子，还有桥底下摊子上吊的东西：她碰一下会晃。python3 -B tools/touch_street.py [看]，换了图就重跑，再 --import。
读 art/newlook/areas/<块>/props/（先跑 tools/newlook_art.py），写
  art/newlook/touch/街/<块>.png                 晃的样子：歪着的几格，底下那一行不动；摊子是架子不动、只有吊着的荡
  data/maps/touch_街_<块>.json                  哪几件；摆在哪不写，游戏里照它现在的位置（touch_things.gd 的 follow），别人挪了不用重跑
  data/maps/sand_new.json 的 touch              登记
手感是 data/touch.json 里「街_」开头的那几条。响声不惊动警察（far 0）：街上这么多，跑一趟他们会一直回头。她撞不倒、踩不碎，不改玩法。
不收：石头、土堆、柴垛、梯子这些本来就该不动的；能被搬走的（carry）；脚本自己在管的（SKIP）；touch_*.json 里已经有的。"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
import fresh
R = Path(__file__).resolve().parent.parent
SKIP = {"大缸", "大缸_收", "水铺的大缸", "粮袋", "水槽", "渠尾的木盆", "渠尾的水草堆", "掉在路上的罐", "沟里的筐", "绳盘", "菜摊矮桌", "瓦罐堆_小", "菜窖_亮着的墙洞", "岔渠底_罐口", "烤饼的炉子", "旧坯架", "车棚顶的筐", "墩台二的木箱", "破车架下的筐"}
STILL = "石 泥 土 柴 梯 垫 苔 藤 浮木 木桩 门板 船 贝壳 床 冰砖 草窝 摇绳 横过来 大叶子 枕头 屋顶晾坯架 晒着的 凳 木头 渠边的木板 摊_".split()
KINDS = [("街_袋", "袋 行李 草料 草捆 席 羊毛 布堆 被 吊床 衣裳 干草 叶子 瓜 葱 菜台 摘下来的菜"), ("街_筐", "筐 篓 背筐"), ("街_叠", "瓦 坯 碗架 罐堆 缸片"), ("街_木", "箱 桶 盆 桌 碗柜 伞筒 鸟笼架 轮子 旧书 一堆"), ("街_罐", "罐 缸 茶 炉")]
# 摊子：[画法, [[左, 上, 右, 下, 拴在哪一行, 歪到头挪几格], …]]，像素照那张图自己的
STALLS = {"摊_剃头": ["街_吊", [[35, 14, 60, 54, 14, 4], [73, 10, 91, 49, 10, 3]]], "摊_木廊里的面": ["街_吊布", [[17, 17, 33, 49, 18, 3], [33, 17, 50, 50, 18, 3], [50, 17, 67, 49, 18, 3]]],
          "摊_挂铺鸟笼": ["街_吊", [[13, 2, 27, 21, 2, 2], [30, 3, 51, 32, 3, 3], [53, 2, 67, 26, 2, 2]]], "摊_旧货布二": ["街_吊布", [[5, 5, 16, 16, 6, 2], [15, 8, 26, 20, 8, 2], [25, 8, 36, 17, 8, 2], [35, 7, 46, 18, 7, 2], [45, 4, 54, 14, 5, 2]]],
          "摊_缝补": ["街_吊布", [[10, 3, 65, 44, 4, 4]]], "摊_船上拆的": ["街_吊", [[16, 5, 46, 35, 5, 3], [57, 5, 84, 38, 5, 3], [84, 3, 98, 29, 3, 2]]]}
STALLS["摊_挂铺鸟笼_收"] = STALLS["摊_挂铺鸟笼"]      # 晌午罩着布，还是那三只
MOST = {k: v["most"] for k, v in json.loads((R / "data/touch.json").read_text()).items() if isinstance(v, dict) and v.get("type") == "jar"}


def lean(a, k):
    h, w = a.shape[:2]; p = abs(k) + 1; o = np.zeros((h, w + 2 * p, 4), np.uint8)
    for y in range(h): d = round(k * (1 - y / max(h - 1, 1))); o[y, p + d:p + d + w] = a[y]
    return o, p


def swing(a, parts, t):
    """架子不动，吊着的从拴着的那行往下越来越歪。t = -1～1"""
    out, p = np.pad(a, ((0, 0), (6, 6), (0, 0))), 6
    cut = [(q, a[q[1]:q[3], q[0]:q[2]].copy()) for q in parts]
    for l, top, r, b, *_ in parts: out[top:b, p + l:p + r] = 0
    for (l, top, r, b, hold, most), im in cut:
        low = np.flatnonzero(im[..., 3].any(1))[-1] + top
        for y in range(top, b):
            d = round(most * t * min(max((y - hold) / max(low - hold, 1), 0), 1)); row = im[y - top]; k = row[:, 3] > 0; at = np.flatnonzero(k) + p + l + d; out[y, at] = row[k]
    return out, p


def kind(n):
    if n in STALLS: return STALLS[n][0]
    if n in SKIP or n.endswith("_收") and n not in ("小缸_收",) or any(s in n for s in STILL) and n not in ("装泥的麻袋", "短井脚的泥筐", "歇脚井脚的泥筐", "井边的泥筐", "泥筐一", "泥筐二", "坑沿的土筐", "坑底的土筐", "菜台二的土筐", "通铺门口的泥桶", "扔在洞里的泥桶", "水坎边的罐"): return None
    end = {"筐": "街_筐", "篓": "街_筐", "罐": "街_罐", "缸": "街_罐", "桶": "街_木", "盆": "街_木", "箱": "街_木", "袋": "街_袋", "瓦": "街_叠"}      # 先看最后一个字：「葱家的水缸」是缸不是葱
    return end.get(n.rstrip("一二三四")[-1]) or next((k for k, w in KINDS if any(s in n for s in w.split())), None)


def register():
    """写进 sand_new.json 的 touch：街上的小物件、街上的草（tools/touch_grass.py）、长凳（tools/touch_bench.py）、踩得动的（tools/touch_tread.py），照大地图里块的次序"""
    order = [b["id"] for b in fresh.blocks(True)]; names = [f"res://planets/data/maps/{f.name}" for k in ("街", "草", "凳", "踩") for f in sorted((R / "data/maps").glob(f"touch_{k}_*.json"), key=lambda f: order.index(f.stem.split("_", 2)[2]))]
    f = R / "data/maps/sand_new.json"; s = f.read_text(); j = json.loads(s); line = ' "touch": ' + json.dumps(names, ensure_ascii=False) + ",\n"
    old = [l for l in s.split("\n") if l.startswith(' "touch":')]
    s = s.replace(old[0] + "\n", line) if old else s.replace(' "blocks":', line + ' "blocks":', 1); assert json.loads(s) == {**j, "touch": names}; f.write_text(s)


def main():
    have = {(d["block"], t["prop"]) for f in (R / "data/maps").glob("touch_*.json") if not f.name.startswith(("touch_街", "touch_草", "touch_凳", "touch_踩")) for d in [json.loads(f.read_text())] for t in d["things"] if "prop" in t}
    (R / "art/newlook/touch/街").mkdir(parents=True, exist_ok=True); names, left, n_all, film = [], [], 0, {}
    for f in (R / "data/maps").glob("touch_街_*.json"): f.unlink()
    for b in fresh.blocks(True):
        pics, things, row, boxes, y, x, tall = {}, [], [], [], 1, 1, 0
        for p in fresh.walk(b["id"], True)["props"]:
            n = p["id"]; f = R / f"art/newlook/areas/{b['id']}/props/{p.get('file', n)}.png"
            if p["zone"] == "indoor" or p.get("carry") or p.get("house") or (b["id"], n) in have: continue
            k = kind(n)
            if k is None or not f.exists(): left.append(f"{b['id'][5:]}/{n}"); continue
            a = np.array(Image.open(f).convert("RGBA")); h, w = a.shape[:2]
            if "cut" in p: a[np.arange(h)[:, None] >= np.array((p["cut"] + [h] * w)[:w])[None]] = 0      # 斜路上埋在土里的那截
            a[a[..., 3] == 0] = 0; low = np.flatnonzero(a[..., 3].any(1)); foot = low[-1] + 1; base = np.flatnonzero(a[max(foot - 3, 0):foot, :, 3].any(0)); fx = int(base[0] + base[-1] + 1) // 2; m = MOST[k]; cells = []
            body = a[low[0]:foot]
            if k == "街_缸" or k == "街_罐" and h > 34: k = "街_缸"; m = MOST[k]                         # 大的重
            for i in range(-m, m + 1):
                if n in STALLS: c, pad = swing(a, STALLS[n][1], i / m); top = 0
                else: c, pad = lean(body, i); top = low[0]
                im = Image.fromarray(c); q = im.getbbox(); im = im.crop(q)
                if x + im.width + 1 > 1024: x, y, tall = 1, y + tall + 1, 0
                row.append((im, x, y)); cells.append([x, y, im.width, im.height, int(pad + fx - q[0]), int(foot - top - q[1])]); x += im.width + 1; tall = max(tall, im.height)
                film.setdefault(n, []).append((im, cells[-1]))
            pics[n] = {"cells": cells, "mid": m, "roll": 0, "turns": 1, "tight": int(base[-1] - base[0] + 1), "high": int(foot - low[0]), "stand": [fx, int(foot)], "shards": []}
            things.append({"kind": k, "pic": n, "prop": n, "key": n, "follow": True}); boxes.append((p["at"][0] + fx, p["at"][1] + foot))
        if not things: continue
        sheet = Image.new("RGBA", (max(u + im.width for im, u, _ in row) + 1, max(v + im.height for im, _, v in row) + 1))
        for im, u, v in row: sheet.paste(im, (u, v))
        sheet.save(R / f"art/newlook/touch/街/{b['id']}.png"); xs, ys = zip(*boxes); n_all += len(things); names.append(f"res://planets/data/maps/touch_街_{b['id']}.json")
        (R / names[-1].removeprefix('res://planets/')).write_text(json.dumps({"_comment": "tools/touch_street.py 生成，不要手改", "id": "街_" + b["id"], "block": b["id"], "pic": f"res://planets/art/newlook/touch/街/{b['id']}.png", "props": "", "dust": False, "rect": [int(min(xs)) - 120, int(min(ys)) - 120, int(max(xs) - min(xs)) + 240, int(max(ys) - min(ys)) + 180],
            "soil": [[0, "#a97f66", "#8a5f49", "#6b4438"]], "pics": pics, "things": things}, ensure_ascii=False) + "\n")
        print(b["id"], sheet.size, " ".join(f"{t['prop']}〔{t['kind'][2:]}〕" for t in things))
    register()
    print(f"共 {n_all} 件，{len(names)} 块\n不收：" + "、".join(left)); return film


if __name__ == "__main__": main()
