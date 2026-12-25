"""主角被钩着飞、骑粮袋、坐吊篮的图：art/hero/ride.png 和 data/hero_ride.json。改了 ../云/art/sand_town/主角/_design/ride_sim.py 或者粮袋的形状就重跑：python3 -B tools/ride_make.py
每一格都裁掉空边紧挨着排，json 的 cells 里一格六个数：在图里的左、上、宽、高，贴到 184×150 画布的左、上（脚底、绳结、筐底都在画布的 (92,100)）。
不透明度 110 的像素不画出来，只告诉 hero_sun.gdshader「这里还有东西」，层和层交界的地方就不会冒亮边。
顺序（look_hero.gd 里照着数）：
  hook    20 格  0～3 咬住、开始往后荡  4～9 飞，循环  10、11 收回来  12～15 往下探，循环  16～19 踩到地、膝弯下去
  sack   110 格  剩几成 0～10 × [松着 1、松着 2、伸过去、捂住 1、捂住 2] × [袋子后面、前面]
  sit    175 格  站在哪 5 档 × 身子晚几格 -3～3 × 帽子再晚几格 -2～2
  sit_in  10 格  站在哪 × 往回缩两步的身子
  out     20 格  站在哪 × 搭在筐外的触手晃四步
  out_in  10 格  站在哪 × 往回缩两步的触手
  tumble  14 格  被吹落地：0～3 往背后仰过去再弹回来  4～7 坐住、帽子歪着  8～11 扶正  12、13 起身。画法在 tumble_sim.py
  wash    29 格  被浪卷走：0～5 打滚  6～11 够漂走的帽子  12～14 甩上石墩  15～18 趴着喘  19～28 甩水、扶帽子、起身。画法在 wash_sim.py
  sack_bowl 110 格  端着一碗面骑粮袋，排法和 sack 一样。碗不画，碗底正中在画布的 (54, 98 - 剩几成)
  sit_bowl 105 格  端着碗坐吊篮：站在哪 × 身子晚几格 -3～3 × 帽子再晚几格 -1～1，碗底在 json 的 sit_bowl_at；out_bowl 20 格 和 out 一样排"""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
C = Path(__file__).resolve().parents[1]; A = C.parent / "云/art/sand_town"; sys.path.insert(0, str(A / "主角/_design"))
from ride_sim import hook, sack, basket, sit_bowl, pad, over, H, W
from tumble_sim import tumble, N
from wash_sim import wash, N as WASH
RX = [-10, -5, 0, 5, 10]; cells, at = [], {}
def ghost(im, *near):
    """别的层盖着或者挨着的地方标成 110"""
    o = im.copy(); m = np.zeros((H, W), bool)
    for n in near: m |= n[..., 3] > 127
    o[..., 3] = np.where(im[..., 3] > 127, 255, np.where(m, 110, 0)); o[o[..., 3] == 0] = 0; o[o[..., 3] == 110, :3] = 0; return o
def add(k, im): at.setdefault(k, [len(cells), 0]); cells.append(im); at[k][1] += 1
one = lambda q: ghost(over(pad(), *q.values()))
P = math.pi
for q in [hook("起", 0, pull=3), hook("起", 1.5, pull=1), hook("起", 3, "飞", .35), hook("起", 4, "飞", .7)] + [hook("飞", i*P/3) for i in range(6)] + [hook("飞", 0, "放", .4), hook("飞", 1, "放", .75)] + [hook("放", i*P/2) for i in range(4)] + [hook("放", 1, "踩", .55, -6), hook("踩", 0, sink=2), hook("踩", 0, sink=7), hook("踩", 1, sink=5)]: add("hook", one(q))
J = json.loads((A / "集市/吊粮袋/袋子.json").read_text()); bags = Image.open(A / "集市/吊粮袋/袋子.png").convert("RGBA"); bw, bh = J["size"]; kx, ky = J["knot"]; across = bags.width // bw
shapes = []
for n in range(11):
    i = min(range(len(J["bags"])), key=lambda i: abs(J["bags"][i]["left"] - n / 10)); b = J["bags"][i]; bag = pad(); c = np.array(bags.crop((i % across * bw, i // across * bh, i % across * bw + bw, i // across * bh + bh))); y, x = 100 - ky, 92 - kx; k = min(bh, H - y); bag[y:y + k, x:x + bw] = c[:k]
    shapes.append(bag)
    for hold, ph in ((0, 0.), (0, 1.6), (.5, .8), (1, 0.), (1, 1.6)):
        q = sack(n / 10, ph, hold, tuple(b["hole"]), b["wide"] / 2); front = over(pad(), q["袋前"], q["绳前"]); add("sack", ghost(q["袋后"], bag, front)); add("sack", ghost(front, bag, q["袋后"]))
for rx in RX:
    out0 = basket(0, 0, 0., rx)["筐外"]
    for lag in range(-3, 4):
        for hat in range(-2, 3): add("sit", ghost(basket(lag, hat, 0., rx)["筐里"], out0))
for rx in RX:
    for p in (.35, .75): q = basket(0, 0, 0., rx, 0., p); add("sit_in", ghost(q["筐里"], q["筐外"]))
for rx in RX:
    for i in range(4): q = basket(0, 0, i*P/2, rx); add("out", ghost(q["筐外"], q["筐里"]))
for rx in RX:
    for p in (.35, .75): q = basket(0, 0, 0., rx, 0., p); add("out_in", ghost(q["筐外"], q["筐里"]))
for i in range(N): add("tumble", tumble(i))
for i in range(WASH): add("wash", wash(i))
for n in range(11):                                                # 端着碗骑粮袋：接在最后，前头的顺序不变
    i = min(range(len(J["bags"])), key=lambda i: abs(J["bags"][i]["left"] - n / 10)); b = J["bags"][i]; bag = shapes[n]
    for hold, ph in ((0, 0.), (0, 1.6), (.5, .8), (1, 0.), (1, 1.6)): q = sack(n / 10, ph, hold, tuple(b["hole"]), b["wide"] / 2, True); front = over(pad(), q["袋前"], q["绳前"]); add("sack_bowl", ghost(q["袋后"], bag, front)); add("sack_bowl", ghost(front, bag, q["袋后"]))
for rx in RX:                                                      # 端着碗坐吊篮
    out0 = basket(0, 0, 0., rx, bowl=True)["筐外"]
    for lag in range(-3, 4):
        for hat in range(-1, 2): add("sit_bowl", ghost(basket(lag, hat, 0., rx, bowl=True)["筐里"], out0))
for rx in RX:
    for i in range(4): q = basket(0, 0, i*P/2, rx, bowl=True); add("out_bowl", ghost(q["筐外"], q["筐里"]))
box = []
for im in cells: ys, xs = np.nonzero(im[..., 3]); box.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else (0, 0, 1, 1))
WIDE = 1024; x = y = row = 0; place = [None] * len(cells)
for i in sorted(range(len(cells)), key=lambda i: box[i][1] - box[i][3]):      # 高的先排
    w, h = box[i][2] - box[i][0], box[i][3] - box[i][1]
    if x + w > WIDE: x, y, row = 0, y + row, 0
    place[i] = [x, y, w, h, box[i][0], box[i][1]]; x += w; row = max(row, h)
sheet = np.zeros((y + row, WIDE, 4), np.uint8)
for im, (x, y, w, h, l, t) in zip(cells, place): sheet[y:y + h, x:x + w] = im[t:t + h, l:l + w]
Image.fromarray(sheet).save(C / "art/hero/ride.png")
(C / "data/hero_ride.json").write_text(json.dumps({"_说明": "tools/ride_make.py 出的，别手改", "first": {k: v[0] for k, v in at.items()}, "rx": RX, "sit_bowl_at": [list(map(int, sit_bowl(rx))) for rx in RX], "cells": [[int(v) for v in p] for p in place]}, ensure_ascii=False))
print(sheet.shape, at, "边上碰到画布边的", sum(b[0] == 0 or b[1] == 0 or b[2] == W or b[3] == H for b in box))
