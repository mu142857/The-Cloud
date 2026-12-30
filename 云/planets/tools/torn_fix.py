"""tools/torn_fix.py：挨着的两件按框切开时，边上几格切给了旁边那件，一晃就裂出一条直缝。这里把它们还回去，静止时一格都不变。
jing_make.py 重出 sand_jing.json 以后跑一遍，再跑 sway_knit.py：python3 -B tools/torn_fix.py   （改过的 hang 里有 "mended": true，不会改第二遍）"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
def block(x0, y0, x1, y1): return [(x, y) for y in range(y0, y1) for x in range(x0, x1)]
# move：(从第几件, 到第几件（"still" = 不动的那张）, 格子)，格子按这一层静止时的坐标；fill：(第几件, [(格子, 照哪一格的颜色)])，补被前面挡着的；order：谁先画
LAMP = {"move": [(3, 1, block(47, 7, 48, 14)), (1, 3, block(46, 15, 47, 18)), (5, 6, [(103, 13), (103, 14), (103, 15), (104, 15), (103, 16), (104, 16)])],
        "fill": [(1, [((47, 14), (46, 14)), ((46, 15), (45, 15))]), (6, [((103, 10), (102, 10)), ((103, 11), (102, 11)), ((103, 12), (102, 12)), ((104, 13), (103, 13)), ((104, 14), (103, 14))])],
        "order": [0, 1, 2, 3, 4, 6, 5]}      # 右边那对：小的在前，大的先画
JOBS = {"新/集/摊_灯笼_动": LAMP, "新/集/摊_灯笼_点着_动": LAMP,
        "前/席檐_动": {"move": [(4, 3, block(285, 104, 288, 106) + block(300, 104, 303, 107))]},
        "新/集/写信的晾信绳_动": {"move": [(3, 4, block(85, 7, 86, 17))]},
        "新/集/药铺顶的草药架_动": {"move": [(0, "still", block(3, 24, 10, 32)), (10, "still", block(128, 29, 130, 32))], "still": "新/集/药铺顶的草药架"}}

def lay(bits, size, at=(0, 0)):
    a = np.zeros((size[1] + 60, size[0] + 60, 4), np.uint8)
    for b, px in bits:
        for (x, y), c in px.items(): a[y, x] = c
    return a

def pack(sizes):
    wide = max(max(w for w, _ in sizes), int(sum(w * h for w, h in sizes) ** .5) + 8); out = [None] * len(sizes); x = y = tall = right = 0
    for i in sorted(range(len(sizes)), key=lambda i: -sizes[i][1]):
        w, h = sizes[i]
        if x + w > wide: x = 0; y += tall; tall = 0
        out[i] = (x, y); x += w; tall = max(tall, h); right = max(right, x)
    return out, (right, y + tall)

def main():
    f = ROOT / "data/maps/sand_jing.json"; s = f.read_text(); D = json.JSONDecoder()
    for name, job in JOBS.items():
        i = s.index(f'"pic": "res://planets/art/jing/{name}.png"'); start = s.rindex('{"layer"', 0, i); o, end = D.raw_decode(s, start); hang = o["hang"]
        if hang.get("mended"): print("改过了", name); continue
        p = ROOT / f"art/jing/{name}.png"; im = np.array(Image.open(p).convert("RGBA")); bits = []
        for b in hang["bits"]:
            x, y, w, h = b["cell"]; X, Y = b["at"]; bits.append((dict(b), {(X + i, Y + j): im[y + j, x + i].copy() for j in range(h) for i in range(w) if im[y + j, x + i, 3]}))
        old = lay(bits, o["size"]); gone = {}; n = 0
        for a, b, cells in job.get("move", []):
            for c in cells:
                if c in bits[a][1]: (gone if b == "still" else bits[b][1])[c] = bits[a][1].pop(c); n += 1
        for a, cells in job.get("fill", []):
            for c, like in cells: assert c not in bits[a][1]; bits[a][1][c] = bits[a][1][like]
        bits = [bits[k] for k in job.get("order", range(len(bits)))]; new = lay(bits, o["size"])
        for (x, y), c in gone.items(): new[y, x] = c
        assert (old == new).all(), name + " 静止时变了"
        if gone:
            q = ROOT / f"art/jing/{job['still']}.png"; j = s.index(f'"pic": "res://planets/art/jing/{job["still"]}.png"'); base = D.raw_decode(s, s.rindex('{"layer"', 0, j))[0]["at"]; still = np.array(Image.open(q).convert("RGBA"))
            for (x, y), c in gone.items(): z = (o["at"][1] + y - base[1], o["at"][0] + x - base[0]); assert not still[z][3]; still[z] = c
            Image.fromarray(still).save(q)
        for b, px in bits:                      # 框重新量：只往外长，不缩，拴着的那一行还在原来的地方
            X, Y = b["at"]; x0 = min(X, *(x for x, _ in px)); assert min(y for _, y in px) >= Y
            b["at"] = [x0, Y]; b["cell"] = [0, 0, max(x for x, _ in px) + 1 - x0, max(y for _, y in px) + 1 - Y]
        at, size = pack([(b["cell"][2], b["cell"][3]) for b, _ in bits]); sheet = np.zeros((size[1], size[0], 4), np.uint8)
        for (b, px), (x, y) in zip(bits, at):
            b["cell"][:2] = [x, y]
            for (i, j), c in px.items(): sheet[y + j - b["at"][1], x + i - b["at"][0]] = c
        Image.fromarray(sheet).save(p); hang["bits"] = [b for b, _ in bits]; hang["mended"] = True; text = s[start:end]
        for key, v in (("sheet", list(size)), ("hang", hang)):
            if f'"{key}": ' in text: k = text.index(f'"{key}": ') + len(key) + 4; text = text[:k] + json.dumps(v, ensure_ascii=False) + text[k + D.raw_decode(text[k:])[1]:]
        assert json.loads(text) == {**o, **({"sheet": list(size)} if "sheet" in o else {})}; s = s[:start] + text + s[end:]; print("还回去", n, "格", name, size)
    json.loads(s); f.write_text(s)
if __name__ == "__main__": main()
