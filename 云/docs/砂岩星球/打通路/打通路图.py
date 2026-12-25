#!/usr/bin/env python3
"""打通路_图.png：五片的路，没打通和打通以后各一张，标上堵着的 17 处、大机器和七段卡时机。用 AI Oscar/.venv 的 python 跑。"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
from 路 import N, E, go
B = json.loads((H / "打通路.json").read_text()); LK = B["locks"]; CUT = {tuple(c): l["id"] for l in LK for c in l["cut"]}; ALL = {l["id"] for l in LK}
F = lambda n: ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", n); INK, RED, GOLD, OR, GREY, BLUE = (62, 36, 40), (196, 58, 40), (250, 206, 110), (214, 96, 44), (206, 190, 176), (74, 128, 92)
W, HH = 2400, 2330; im = Image.new("RGB", (W, HH), (246, 232, 212)); q = ImageDraw.Draw(im); K = .165
P = lambda x, y, o: (50 + (x + 2060) * .178, o + (y + 3100) * K)
SPOT = {"goods_stairs": (620, 230), "rope_ladder": (-148, 370), "old_tunnel": (3060, 632), "stable_door": (664, -1528), "short_well": (1540, -1230), "well_lid": (2940, -1450), "wet_wall": (3890, -1008), "ji_scale_gone": (6050, 300), "ji_cellar_open": (7412, 1194), "hatch": (6656, 410), "goods_lift": (8180, 360), "pump_gone": (4540, -1490), "lg_sluice": (5416, -1208), "ear_gone": (6695, -1615), "gully_ladder": (7440, -1310), "lg_basket": (8060, -1120), "top_bridge": (7270, -3025)}
TIME = [("一", 5000, 405), ("二", 1000, -1120), ("三", 3200, -1141), ("四", 4400, -1600), ("五", 7100, -2620), ("六", 7450, 292), ("七", 8340, 30)]
def draw(o, title, have, after):
    q.text((40, o - 70), title, font=F(34), fill=INK); a = go(B["ship"], have, CUT)
    for n in N:
        for m, w, tag in E.get(n, []):
            if abs(N[n][1] - N[m][1]) > 700 or tag == "wet_wall" and "wet_wall" not in have or abs(N[n][0] - N[m][0]) > 1700 or abs(N[n][1] - N[m][1]) > 460: continue
            on = n in a and m in a and (not tag or tag in have) and ((CUT.get((n, m)) or CUT.get((m, n))) in have or not (CUT.get((n, m)) or CUT.get((m, n))))
            q.line([P(*N[n], o), P(*N[m], o)], fill=OR if on else GREY, width=5 if on else 3)
    x, y = P(*N[B["ship"]], o); q.ellipse([x - 11, y - 11, x + 11, y + 11], fill=GOLD, outline=INK, width=2); q.text((x - 20, y + 16), "飞船", font=F(20), fill=INK)
    for l in LK:
        x, y = P(*SPOT[l["id"]], o); r = 21 if l.get("boss") else 14; c = GREY if after else (34, 26, 32) if l.get("boss") else RED
        q.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=INK, width=2); s = str(l["no"]); f = F(22 if l.get("boss") else 17); q.text((x - q.textlength(s, font=f) / 2, y - (13 if l.get("boss") else 10)), s, font=f, fill=INK if after else (255, 244, 220))
    for t, x, y in (TIME if after else []): x, y = P(x, y, o); q.rounded_rectangle([x - 15, y - 44, x + 15, y - 14], 6, fill=BLUE); q.text((x - 10, y - 40), t, font=F(20), fill=(255, 250, 236))
    for t, x, y in (("陶瓦镇", 500, 760), ("赶集路", 4500, 500), ("集市", 9500, 1060), ("暗渠", 2300, -1870), ("凉沟", 8250, -2300)): q.text(P(x, y, o), t, font=F(28), fill=(150, 104, 88))
draw(110, "没打通：从飞船只走得到橙色的", set(), False); draw(960, "打通以后：红点全变灰，绿牌子是七段卡时机", ALL, True)
q.text((40, 1720), "堵着的十七处", font=F(30), fill=INK)
for i, l in enumerate(LK):
    x, y = 40 + (i // 6) * 780, 1775 + (i % 6) * 40; q.text((x, y), f"{l['no']}　{l['name']}" + ("（大机器）" if l.get("boss") else ""), font=F(25), fill=RED if l.get("boss") else INK)
q.text((40, 2040), "七段卡时机", font=F(30), fill=INK)
for i, t in enumerate(["一　赶集路：飞碟的灯", "二　渠尾：水一阵一阵", "三　暗渠：小耳朵，趁吼声跑", "四　塌井：抢滤网", "五　葡萄桥：跟在滑子背后", "六　集市主街：跟着大缸走", "七　鼓楼绳子：滑子加飞碟"]): q.text((40 + (i // 4) * 780, 2095 + (i % 4) * 40), t, font=F(25), fill=INK)
im.save(H / "打通路_图.png"); print(im.size)
