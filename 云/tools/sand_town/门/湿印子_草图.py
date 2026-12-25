"""第 7 处湿印子的半页草图：真画面上叠 sand-key 的闸板，水沟、水帘、湿印子是示意。不开 Godot。python3 -B 湿印子_草图.py 出图.png"""
import sys, json
from pathlib import Path
OUT = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.argv = ["x"]
import 六刻 as S
from 洞口她 import 她
import numpy as np
from PIL import Image, ImageDraw, ImageFont
A = Path(__file__).resolve().parents[3] / "art/sand_town"; K = A / "暗渠整段/待审/闸板"; P = json.loads((K / "位置.json").read_text()); 读 = lambda p: Image.open(p).convert("RGBA")
水 = [(24, 40, 36), (38, 62, 54), (70, 100, 86), (150, 178, 160)]; 泥 = [(44, 20, 18), (74, 38, 30), (104, 60, 44)]
def 贴(im, cam, a, x, y): im.paste(a, (round(x - cam[0]), round(y - cam[1])), a)
def 人(im, cam, x, y, flip, c=0): a = Image.fromarray(她(c, flip)); 贴(im, cam, a, x - 92, y - 101)
def 沟(im, cam, 到):
    """岔渠底路边那条浅水沟，3702～3874。到 = 水流到哪（从右往左），右边是有水的"""
    px = im.load(); r = np.random.default_rng(3)
    for x in range(3722, 3874):
        X = x - cam[0]; Y = -1007 - cam[1]; e = int(1.2 * np.sin(x * .21) + .8 * np.sin(x * .07)); 湿 = x >= 到
        for j in range(5):
            if 湿: c = 水[3] if j == 0 and (x + int(6 * np.sin(x * .13))) % 31 < 6 else 水[2] if j < 2 and (x // 6) % 3 else 水[1] if j < 3 else 水[0]
            else: c = 泥[2] if j == 0 else 泥[0] if (x + (j // 2) * 5) % 17 < 1 or j == 4 else 泥[1]
            px[X, Y + j + (e if j == 4 else 0)] = c
        if 湿 and x - 到 < 4: px[X, Y] = 水[3]
def 渠(抬, 流=None, k=0, 到=9999, 她在=None, 手=False):
    cam = [3560, -1200]; im = BG[1].copy(); a = 读(K / "洞框.png"); 贴(im, cam, a, *P["洞框"]["镇"]); 沟(im, cam, 到)
    b = 读(K / "闸板.png"); 贴(im, cam, b, 3874, -1038 - 抬)
    if 抬 == 0: 贴(im, cam, 读(K / "渗水.png").crop((k * 52, 0, k * 52 + 52, 36)), *P["渗水"]["镇"])
    if 她在: 人(im, cam, *她在)
    if 手:
        for i in range(61): t = i / 60; q = [(1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip((3872, -1030), (3884, -1026), (3891, -1038 - 抬 + 29))]; w = 3 if t < .6 else 2; im.paste((196, 100, 66), (round(q[0] - cam[0]), round(q[1] - cam[1]), round(q[0] - cam[0]) + w, round(q[1] - cam[1]) + w))
    if 流 is not None: 贴(im, cam, 读(K / "涌水.png").crop((流 * 104, 0, 流 * 104 + 104, 40)), *P["涌水"]["镇"])
    return im.crop((120, 60, 380, 215))
def 坑(帘, 印, 珠=False, 梯=0, 她在=None):
    cam = [3320, 420]; im = BG[0].copy(); px = im.load()
    for y in range(556, 634):                                                 # 湿印子：洞底往下一道一道淌开，下头散
        for x in range(3530, 3594):
            t = (y - 556) / 78; m = abs(x - 3561 - 3 * np.sin(y * .12)) < 9 + 13 * t + 3 * np.sin(x * .9 + y * .2); X, Y = x - cam[0], y - cam[1]
            if m and 印: c = px[X, Y]; k = 1 - 印 * (.58 - .12 * ((x // 4 + y // 23) % 3 == 0) - .16 * t); px[X, Y] = (int(c[0] * k), int(c[1] * (k + .06 * 印)), int(c[2] * (k + .05 * 印)))
    if 帘:                                                                     # 水帘：洞口让一层水盖住，一道一道往下淌，底下在台子边上垂几滴
        g = np.random.default_rng(6); 深 = g.integers(0, 3, 14); 长 = g.integers(5, 16, 14); 起 = g.integers(536, 552, 14)
        for y in range(530, 561):
            for x in range(3538, 3584):
                X, Y = x - cam[0], y - cam[1]
                if ((x - 3561) / 21) ** 2 + (min(0, y - 552) / 18) ** 2 >= 1 or sum(px[X, Y]) > 330: continue
                n = (x - 3538) // 3 % 14; 亮 = (x - 3538) % 3 == 1 and 起[n] <= y < 起[n] + 长[n]; px[X, Y] = 水[3] if 亮 and y - 起[n] < 3 else 水[2] if 亮 or y > 557 else 水[1] if 深[n] else 水[0]
        for x, n in ((3547, 4), (3553, 2), (3562, 6), (3571, 3), (3577, 5)): [px.__setitem__((x - cam[0], 563 - cam[1] + q), 水[2 if q < n - 1 else 3]) for q in range(n)]
    if 梯:
        q = next(d for d in H["locked"] if d["name"] == "坑壁梯"); g = lambda c: T.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])); 高 = round(75 * 梯); L = Image.new("RGBA", (60, 110)); o = (q["side_at"][0] - 10, q["side_at"][1] - 5)
        for c, at in [(q["side"], q["side_at"])] + [(z["cell"], z["at"]) for z in q["rungs"]]: a = g(c); L.paste(a, (at[0] - o[0], at[1] - o[1]), a)
        L = L.crop((0, round((1 - 梯) * 80), 60, 110)); 贴(im, cam, L, *o)
    if 珠:
        r = np.random.default_rng(8)
        for _ in range(26): x, y = 3561 + r.normal() * 11, 596 + r.random() * 34; d = 水[3] if r.random() < .5 else (200, 220, 204); [px.__setitem__((round(x - cam[0]), round(y - cam[1]) + j), d) for j in range(int(r.integers(1, 4)))]
    if 她在: 人(im, cam, *她在)
    return im.crop((110, 60, 370, 215))
BG = [S.shot([3320, 420]), S.shot([3560, -1200])]; HD = A / "踩上去会动/陶瓦镇"; H = json.loads((HD / "件.json").read_text()); T = 读(HD / "图.png")
崖 = 读(next((HD / "抠好的").rglob("sand_tukeng/cliff.png"))); 框 = (3530, 540, 3594, 640); 块 = 崖.crop(tuple(v - (3100, 220)[i % 2] for i, v in enumerate(框))); BG[0].paste(块, (框[0] - 3320, 框[1] - 420), 块)      # 梯子收起来了的那张
格 = [("1 土坑：别处全干，就这一块湿着，水盖住洞", 坑(1, 1)), ("2 敲一下：渗一串水珠，别处只掉灰", 坑(1, 1, 珠=True, 她在=(3594, 632, True))), ("3 岔渠底：板缝朝那面墙渗水，路边一条干沟", 渠(0, k=2, 她在=(3790, -1010, False))), ("4 站在左边往右伸，钩住缺口往上抬，水先涌出来", 渠(25, 流=6, 到=3812, 她在=(3862, -1010, False), 手=True)),
     ("5 涌完了，水顺着干沟慢慢往左走", 渠(28, 到=3790, 她在=(3820, -1010, True))), ("6 一沟水，以后一直流；洞空了", 渠(28, 到=3702)), ("7 土坑这头：水没了，露出洞，湿印子慢慢变浅", 坑(0, .55)), ("8 她头一回钻出来，把梯子放下去", 坑(0, .3, 梯=1, 她在=(3561, 561, False)))]
F = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 20); W = Image.new("RGB", (2 * 790, 4 * 501), (24, 16, 14)); D = ImageDraw.Draw(W)
for i, (t, a) in enumerate(格): x, y = i % 2 * 790, i // 2 * 501; D.text((x + 6, y + 4), t, (240, 220, 190), font=F); W.paste(a.resize((780, 465), 0), (x, y + 32))
W.save(OUT); print(W.size)
