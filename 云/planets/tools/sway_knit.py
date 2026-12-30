#!/usr/bin/env python3
"""tools/sway_knit.py：哪几件挂着的东西一歪就断，断在第几行 → data/sway_knit.json，scripts/sway.gd 照着补。
斜着画的细绳、尖角，上下两行只靠一个角碰着；下半截再往旁边挪一格，角就碰不着了。这里一行一行试：往左、往右各挪一格，原来碰着的还碰不碰着。
图或者 data/maps 里的 hang 改了就重跑一遍：python3 -B tools/sway_knit.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]

def runs(row):
    e = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))); return list(zip(e[::2], e[1::2] - 1))

def weak(a):
    """a：一件的形状。返回 [行]：这一行和下一行一错开就断。"""
    out = []
    for j in range(len(a) - 1):
        up, low = runs(a[j]), runs(a[j + 1])
        if any(p[0] <= q[1] + 1 and q[0] <= p[1] + 1 and not all(p[0] <= q[1] + d + 1 and q[0] + d <= p[1] + 1 for d in (-1, 1)) for p in up for q in low): out.append(j)
    return out

def main():
    todo = {}
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("hang"), dict) and "bits" in o["hang"] and "pic" in o: todo[o["pic"]] = o["hang"]["bits"]
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for f in sorted((ROOT / "data").rglob("*.json")): 
        if '"hang"' in (s := f.read_text()): walk(json.loads(s))
    out = {}
    for pic, bits in sorted(todo.items()):
        a = np.array(Image.open(ROOT / pic.replace("res://planets/", "")).convert("RGBA"))[..., 3] > 127
        r = {str(n): w for n, b in enumerate(bits) if b["kind"] not in ("兜", "杠") for x, y, cw, ch in [map(int, b["cell"])] if (w := weak(a[y:y + ch, x:x + cw]))}
        if r: out[pic] = r
    k = "art/newlook/lianggou/踩上去会动/前藤"; a = np.array(Image.open(ROOT / (k + ".png")).convert("RGBA"))[..., 3] > 127      # 凉沟最靠前的大藤，scripts/vines.gd 用
    out[f"res://planets/{k}.png"] = {str(n): w for n, v in enumerate(json.loads((ROOT / (k + ".json")).read_text())["vines"]) for x, y, cw, ch in [v["cell"]] if (w := weak(a[y:y + ch, x:x + cw]))}
    (ROOT / "data/sway_knit.json").write_text('{"_comment": "tools/sway_knit.py 出的，别手改。图 → 第几件 → 哪几行和下一行一错开就断",\n' + ",\n".join(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(v)}" for k, v in out.items()) + "\n}\n")
    print("图", len(todo), "要补的图", len(out), "件", sum(map(len, out.values())), "行", sum(len(w) for v in out.values() for w in v.values()))
if __name__ == "__main__": main()
