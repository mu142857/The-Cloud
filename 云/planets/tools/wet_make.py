#!/usr/bin/env python3
"""水：python3 -B tools/wet_make.py → data/wet.json 和 art/newlook/wet/*.png，给 scripts/wet.gd。换了水窖、水道、泉水、水帘的图要重跑，新图要导入。
遮罩 = 哪里是水、哪几格不是亮的水光，一格一位（和 tools/sun_bake.py 给暗渠出的一样），人的倒影只画在这些地方。水窖十六格，分甲乙两张。
坐标都从槐树下（home）算，凉沟的也换算过来。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

R = Path(__file__).resolve().parent.parent; OUT = R / "art/newlook/wet"; OUT.mkdir(parents=True, exist_ok=True)
J = json.loads((R / "data/maps/sand_jing.json").read_text()); G = json.loads((R / "data/maps/sand_lg.json").read_text())["gou"]; AX, AY = G["at"]
pic = lambda p: np.asarray(Image.open(R / p.replace("res://planets/", "")).convert("RGBA")).astype(int)
bright = lambda a: a[..., :3] @ np.array([.299, .587, .114]) > 78      # 天光、灯光照亮的那几道，倒影让开


def wides(o):
    if isinstance(o, dict):
        if "layer" in o and "pic" in o: yield o
        for v in o.values(): yield from wides(v)
    elif isinstance(o, list):
        for v in o: yield from wides(v)


def bits(frames, first): return sum(((f << i) for i, f in enumerate(frames[first:first + 8])), np.zeros(frames[0].shape, int)).astype(np.uint8)


# 水窖：五张并一条，水里的石头抠掉
W = [w for w in wides(J) if w["layer"] == "水窖_水"]; S = [w for w in wides(J) if w["layer"] == "水窖石头"]
x0, y0 = min(w["at"][0] for w in W), min(w["at"][1] for w in W); x1 = max(w["at"][0] + w["size"][0] for w in W); h = W[0]["size"][1]
窖 = [np.zeros((h, x1 - x0), int) for _ in range(16)]; 有水 = np.zeros((h, x1 - x0), bool)
for w in W:
    a = pic(w["pic"]); cw = w["size"][0]
    for i in range(16):
        c = a[:, i * cw:(i + 1) * cw]; q = w["at"][0] - x0; 窖[i][:, q:q + cw] = (c[..., 3] > 127) & ~bright(c); 有水[:, q:q + cw] |= c[..., 3] > 127
for w in S:
    a = pic(w["pic"]); cw, ch = w["size"]; q, r = w["at"][0] - x0, w["at"][1] - y0
    石 = np.logical_or.reduce([(a[:ch, i * cw:(i + 1) * cw, 3] > 127) if a.shape[1] > cw else (a[i * ch:(i + 1) * ch, :cw, 3] > 127) for i in range(w["cells"])])
    for y, x in zip(*np.nonzero(石)):
        if 0 <= y + r < h and 0 <= x + q < x1 - x0:
            for f in 窖: f[y + r, x + q] = 0
Image.fromarray(bits(窖, 0)).save(OUT / "窖_甲.png"); Image.fromarray(bits(窖, 8)).save(OUT / "窖_乙.png")
沿 = np.argmax(有水, 0) + y0; 窖线 = [[int(x), round(float(np.median(沿[max(x - x0 - 14, 0):x - x0 + 15])), 1)] for x in list(range(x0, x1, 48)) + [x1 - 1]]

# 水道：闸开着一张，关着高七格一张。关着的时候石头那边（闸前）的水低，另一张：盖在高水上头，水落的时候不跟着滑（"定"）。
# 三张都照画好的图里哪儿有水算，石头、木头挡着的地方自己就空出来了。改了石头或者水的图要重跑
道 = {}
前 = next(q for q in G["anim"] if q["n"] == "水道_闸前")
for q in G["anim"]:
    if q["n"] in ("水道_水面", "水道_水面_满"):
        cw, ch = q["size"]; a = pic(q["pic"]); f = [((c := a[i * ch:(i + 1) * ch])[..., 3] > 127) & ~bright(c) for i in range(8)]
        if q["when"] == "shut":                                        # 让闸前那条盖住的地方不算；闸前那条照高水的拍子走（高水一拍它走几格，几格都是水才算），水纹才接得上
            fw, fh = 前["size"]; b = pic(前["pic"]); g = [b[i * fh:(i + 1) * fh] for i in range(8)]; dy = 前["at"][1] - q["at"][1]; 盖 = np.logical_or.reduce([c[..., 3] > 127 for c in g]); 倍 = q["ms"] // 前["ms"]
            for v in f: v[dy:dy + fh, :fw][盖[:ch - dy]] = False
            水 = [(c[..., 3] > 127) & ~bright(c) & ~((c[..., 0] > c[..., 1] * 1.3) & (c[..., 0] > 25)) for c in g]      # 露出水的红石头也让开
            低 = [np.logical_and.reduce([水[(i * 倍 + k) % 8] for k in range(倍)]) for i in range(8)]
            Image.fromarray(bits([v.astype(int) for v in 低], 0)).save(OUT / "道_闸前.png")
            道["闸前"] = {"图": ["res://planets/art/newlook/wet/道_闸前.png"], "框": [前["at"][0] + AX, 前["at"][1] + AY, fw, fh], "毫秒": q["ms"], "定": True}
        n = "道_开" if q["when"] == "open" else "道_关"; Image.fromarray(bits([v.astype(int) for v in f], 0)).save(OUT / f"{n}.png")
        道[q["when"]] = {"图": [f"res://planets/art/newlook/wet/{n}.png"], "框": [q["at"][0] + AX, q["at"][1] + AY, cw, ch], "毫秒": q["ms"]}


def 淋(n, top, bottom, 几条, every, 湿, near=5):
    """从会动的图里数出水从哪几列落下来：每一列八格里有水的行数加起来，挑最多的几列"""
    q = next(q for q in G["anim"] if q["n"] == n); cw, ch = q["size"]; a = pic(q["pic"])[..., 3] > 127; s = np.zeros(cw)
    for i in range(q["cells"]): s += a[i * ch + top:i * ch + bottom].sum(0)
    out = []
    while len(out) < 几条 and s.max() > 0:
        x = int(s.argmax()); out.append(x + q["at"][0] + AX); s[max(x - near, 0):x + near + 1] = 0
    return {"名": n, "列": sorted(out), "上": q["at"][1] + AY + int(np.argmax(a[:ch].any(1))), "下": q["at"][1] + AY + ch, "隔": every, "湿": 湿}


line = [[x + AX, y + AY] for x, y in G["water"]["line"]]
data = {
    "_comment": "tools/wet_make.py 写的，别手改。scripts/wet.gd 读。坐标从槐树下算。圈 = 水圈的颜色乘多少（黑的地方圈也暗），亮从 = 这个 x 往东是露天，照原色",
    "水面": [{"名": "暗渠", "线": json.loads((R / "data/sun/taowa.json").read_text())["水面"][0], "圈": [.58, .66, .60]}, {"名": "凉沟", "线": line, "高": G["water"]["rise"], "圈": [.70, .74, .66], "亮从": 990 + AX},
           {"名": "水窖", "线": 窖线, "圈": [.62, .60, .48]}],
    "倒影": {"窖": {"图": ["res://planets/art/newlook/wet/窖_甲.png", "res://planets/art/newlook/wet/窖_乙.png"], "框": [x0, y0, x1 - x0, h], "格": W[0]["sway"], "线": 2}, "道": 道},
    "淋": [淋("水帘_一", 0, 100, 4, .55, .05), 淋("水帘_二", 0, 100, 4, .6, .05), 淋("泉水", 10, 50, 4, .11, .06, 7), 淋("水道_旧渠水", 0, 32, 1, .1, .06)],
    "盆": [[7828, 7847, 1171]],
}
(R / "data/wet.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
print(x0, x1, y0, h, 窖线[:4], [(q["名"], q["列"], q["上"], q["下"]) for q in data["淋"]])
