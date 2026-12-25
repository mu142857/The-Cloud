"""镇上新前景：她一路走过去被每一件挡多少（挡 = 盖住她身子的比例；前景比路快四分之一）。python3 -W ignore -B 走挡.py"""
import json, sys, numpy as np; from pathlib import Path; from PIL import Image; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import 看镇上 as K
D = K.夹; J = json.loads((D / '位置.json').read_text()); 人 = K.屏(31)['人']; xs = np.where(人)[1]; X0 = xs.min(); 人 = 人[:, X0:xs.max() + 1]; 路 = K.Z.路
for q in J['件']:
    m = np.array(Image.open(D / q['图']))[..., 3] > 0; b = []
    for cx in range(q['ref'] - 600, q['ref'] + 600, 2):
        V = np.interp(cx + 200, [p[0] for p in 路], [p[1] for p in 路]) - 203; x, y = round(q['at'][0] - cx - (cx - q['ref']) * .25), round(q['at'][1] - V); o = np.zeros((270, 480), bool); xa, ya, xb, yb = max(x, 0), max(y, 0), min(x + m.shape[1], 480), min(y + m.shape[0], 270)
        if xa < xb and ya < yb: o[ya:yb, xa:xb] = m[ya - y:yb - y, xa - x:xb - x]
        b.append((o[:, X0:X0 + 人.shape[1]] & 人).sum() / 人.sum())
    print(f"{q['图'][:-4]}  最多挡 {max(b):.0%}  挡过三成的路 {2 * sum(v > .3 for v in b)} 格  挡过半的路 {2 * sum(v > .5 for v in b)} 格")
