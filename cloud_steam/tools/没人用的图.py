#!/usr/bin/env python3
"""哪些图没人用，写成 云/docs/砂岩星球/打磨/没人用的图.md。只列，不删。
  python3 -B tools/没人用的图.py
看 art/newlook/、art/areas/sand_*、art/patrol/、art/sand_look/、art/sun_test/。几种情况：
  甲 游戏里没有一处会读，或者读进来了从来不画     乙 只有出图的脚本用     丙 只有单独打开的试验场景用     丁 只有旧样子（没开 newlook）才读
地图块里的图（地面、房子、小物件）照 fresh.py 把新旧两种样子各拼一遍，看 stream.gd 会要哪几张；别的看名字：
全路径写在脚本或者数据里，或者读那个文件夹的脚本点了它的名。名字是拼出来的（罐_%d、_傍晚、她变的）写在 MADE 里，都是看着代码写的。
新加一个 KIT 文件夹，名字又是拼出来的，会冒到「甲」里：先去看代码，真有人读就补进 MADE。"""
import json
import re
from pathlib import Path

from PIL import Image

import fresh

R = Path(__file__).resolve().parent.parent
OUT = R.parent / "云/docs/砂岩星球/打磨/没人用的图.md"
bare = lambda t: "\n".join(re.sub(r"(^|\s)#(?![0-9a-fA-F]{6}).*$", "", l) for l in t.split("\n"))      # 注释里提到不算
GD = {p.name: bare(p.read_text()) for p in (R / "scripts").glob("*.gd") if "selftest" not in p.name}
TRIAL = {"sand_look.gd", "sand_look_walker.gd", "sun_test.gd", "sun_dump.gd"}      # 只有 scenes/sand_look.tscn、sun_test.tscn 用，主场景走不到
LIVE = {n: t for n, t in GD.items() if n not in TRIAL}
JS = {p: p.read_text() for d in ("data", "art") for p in (R / d).rglob("*.json") if p != R / "data/sand_look.json"}
FULL = set(re.findall(r'"res://(art/[^"]+)"', "\n".join([*LIVE.values(), *JS.values(), *(p.read_text() for p in (R / "scenes").glob("*.tscn"))])))
MADE = [r"jar_her/水缸_她变的_[012]", r"touch/三件/.+_她变的_[012]", r"jar_line/罐_[0-4](_满|_眼)?", r"lianggou/叶帘/.+_(前|后)_(抖|晃)(_傍晚)?", r"pickings/(布叠_(一块|两块|三块)|菜摊矮桌_(空|少一把))",
        r"big_ear/风_(朝上|朝下|水帘台)_人(前|后)头", r"scale/残骸_(白天|傍晚)_亮处", r"touch/\w+/props/.+", r"(踩上去会动/\w+|lianggou/踩上去会动|lianggou/吊篮)/图", r"lianggou/吊篮/干", r"nooks/.+_傍晚", r"morning/.+", r"nest/窝_[二三四]_(前|后|空)"]


SOON = {r"box/.+": "刚放进来的盒子和板，脚本里还没提到，先别当废图"}      # 图先放进来、代码还没写到的：{r"nooks/桥墩.*": "谁正在接"}。接好了就删


def areas():
    """新、旧样子各会读哪几张地图块的图（不带 .png）"""
    got = ({}, {})
    for w in (R / "art/areas").glob("sand_*/walk.json"):
        b = w.parent.name
        for new in (0, 1):
            q, o = fresh.walk(b, bool(new)), got[new]
            for n in [l["name"] for l in q["layers"]] + ["feet"]: o[f"{b}/{n}"] = 1
            for h in q["houses"]:
                for part in ("屋身", "补瓦", "室内", "漏光", "前墙", "前景"): o[f"{b}/houses/{h.get('file', h['id'])}/{part}"] = 1
            for p in q["props"]:
                n = f"{b}/props/{p.get('file', p['id'])}"; o[n] = 1
                if new: o[n + "_光"] = 1
                if not new or p.get("house"): o[n + "_影"] = 1
    return got


def main():
    old, new = areas(); no, tool, trial, dated, soon = [], [], [], [], []
    crowd = re.compile(r"sand_crowd_(0[1-9]|1[0-8])$")
    book = "\n".join([*LIVE.values(), (R / "data/world.json").read_text(), *(t for p, t in JS.items() if "patrol" not in str(p))])
    for p in sorted((R / "art").rglob("*.png")):
        r = str(p.relative_to(R)); k = r[4:-4]
        if r.startswith("art/sand_look/"): trial.append((r, "scenes/sand_look.tscn")); continue
        if r.startswith("art/sun_test/"): trial.append((r, "scenes/sun_test.tscn")); continue
        if r in FULL or r[:-4] in FULL: continue
        if r.startswith("art/newlook/areas/"):
            if k[len("newlook/areas/"):] not in new: no.append((r, "新样子的地图块里没有这一张"))
        elif r.startswith("art/areas/sand_"):
            n = k[len("areas/"):]
            if n in new and not (R / f"art/newlook/areas/{n}.png").exists(): continue      # 新图没画，新样子也还用这张
            if n in old or n in new: dated.append((r, "新图盖住了" if n in new else "新样子里没有这件"))
            else: no.append((r, "新旧两种样子的地图块里都没有"))
        elif r.startswith("art/patrol/"):
            who = p.parent.name
            if crowd.match(who) or f'"{who}"' in book or f"/{who}/" in book: continue
            (tool if any(f"patrol/{who}" in t.read_text() and f'"{p.name}"' in t.read_text() for t in (R / "tools").glob("*.py")) else no).append((r, "没有一条居民、没有脚本叫它"))
        elif r.startswith("art/newlook/"):
            if p.parent.name == "nooks" and f'"{p.stem}"' in (R / "data/nooks.json").read_text(): continue
            if w := next((v for m, v in SOON.items() if re.fullmatch(m, k[len("newlook/"):])), ""): soon.append((r, w)); continue
            if any(re.fullmatch(m, k[len("newlook/"):]) for m in MADE): continue
            host = [t for t in LIVE.values() if f"res://{p.parent.relative_to(R)}/" in t]
            if not any(f'"{p.stem}"' in t or f'"{p.stem}.png"' in t for t in host): no.append((r, "读这个文件夹的脚本没点它的名"))
    size = lambda rs: sum((R / q[0]).stat().st_size for q in rs) / 1024
    def rows(rs, say={}): return ["| 图 | 多大 | 为什么 |", "|---|---|---|"] + [f"| `{q}` | {(R / q).stat().st_size / 1024:.1f} KB，{'×'.join(map(str, Image.open(R / q).size))} | {say.get(Path(q).stem, w)} |" for q, w in rs]
    WHY = {"闸绳": "`big_scale.gd` 开场把 `零件.json` 里的全读进来，但没有一行画它：带绳的闸用的是 `木闸_带绳`。删的时候 `零件.json` 里那一条也要删，不然开场读不到图会报错", "盘上的缸": "同样是读进来了没人画：秤盘上的缸画的是 `过桥的水缸`。也要连 `零件.json` 那一条一起删", "sand_cong_素": "葱爷只画在吊桥那卷动画里，`tools/locks_make.py` 读的是不带「_素」的那张，这张没人碰"}
    L = ["# 没人用的图", "", "sand-build 列的，2026-12-25。只列，一张没删。`python3 -B tools/没人用的图.py` 重跑就更新，别手改。", "",
         "| 哪一种 | 几张 | 多大 | 能不能删 |", "|---|---|---|---|",
         f"| 甲 没人读，或者读进来不画 | {len(no)} | {size(no):.0f} KB | 能，每张看清「为什么」再删 |",
         f"| 正在接，先别动 | {len(soon)} | {size(soon):.0f} KB | 不能 |",
         f"| 乙 只有出图的脚本用 | {len(tool)} | {size(tool):.0f} KB | 不能直接删，要先挪到 `云/` 再改脚本里的路径 |",
         f"| 丙 只有单独打开的试验场景用 | {len(trial)} | {size(trial):.0f} KB | 试验场景不要了，就连场景、脚本一起删 |",
         f"| 丁 只有旧样子才读 | {len(dated)} | {size(dated):.0f} KB | 要你定：旧样子还留不留 |", "",
         "大小是硬盘上的 PNG。旁边的 `.import` 和 `.godot/imported/` 里那份没算进来，删图的时候要一起删。", "",
         "## 甲 没人读，或者读进来不画", "", *(rows(no, WHY) if no else ["没有。"]), "",
         "## 正在接，先别动", "", *([soon[0][1] + "。", ""] + [f"- `{q}`" for q, _ in soon] if soon else ["没有。"]), "",
         "## 乙 只有出图的脚本用", "", *(rows(tool) if tool else ["没有。"]), "",
         "`sand_cong` 是葱爷放吊桥绳子那几格，`tools/locks_make.py` 把它画进 `locks/top_bridge.png`，游戏里读的是画好的那张。", "",
         "## 丙 只有单独打开的试验场景用", "", "主场景走不到，编辑器里单独打开 `.tscn` 才会读。", ""]
    for d, say in (("art/sand_look", "定稿颜色的试走。跟着它走的还有 `scenes/sand_look.tscn`、`scripts/sand_look*`、`data/sand_look.json`。它归别人管，删之前要问"), ("art/sun_test", "太阳光的小场地。`sun_selftest.gd`、`sun_dump.gd` 也靠它跑，太阳光还在改的时候别删")):
        q = [t for t in trial if t[0].startswith(d + "/")]; L.append(f"- `{d}/`：{len(q)} 张，{size(q):.0f} KB。{say}。")
    L += ["", "## 丁 只有旧样子才读", "",
          "先说清楚两件事：", "",
          "- `scenes/main.tscn` 现在默认还是旧样子（`newlook = false`），新样子要开 `scenes/sand_new.tscn` 或者加 `--newlook`。旧样子一天不关，这些就一天不能删。",
          "- `tools/newlook_art.py` 拿旧图的大小核对新图，旧图一删它就不认了。要删，先把大小改成从别处读。`walk.json` 新样子也在用，不能跟着删。", "",
          "「盖住了」= 有同名的新图，新样子读新的。「没有这件」= 新样子把它藏了、换成跨块的大图，或者是照旧光画的影子。", "",
          "| 块 | 几张 | 多大 | 盖住了 | 新样子里没有这件 |", "|---|---|---|---|---|"]
    by = {}
    for q in dated: by.setdefault(q[0].split("/")[2], []).append(q)
    for b, rs in sorted(by.items(), key=lambda x: -size(x[1])): L.append(f"| `{b}` | {len(rs)} | {size(rs):.0f} KB | {sum(w.startswith('新图') for _, w in rs)} | {sum(not w.startswith('新图') for _, w in rs)} |")
    L += ["", "<details><summary>一张一张的名字</summary>", ""]
    for b, rs in sorted(by.items()):
        L += [f"**`art/areas/{b}/`**", ""]
        for w in ("新图盖住了", "新样子里没有这件"):
            n = [f"`{q[len('art/areas/') + len(b) + 1:]}` {(R / q).stat().st_size / 1024:.1f}" for q, v in rs if v == w]
            if n: L += [f"- {w}（KB）：" + "、".join(n)]
        L.append("")
    L += ["</details>", ""]
    OUT.write_text("\n".join(L)); print(f"甲 {len(no)} 正在接 {len(soon)} 乙 {len(tool)} 丙 {len(trial)} 丁 {len(dated)}"); print(*no, *tool, sep="\n")


main()
