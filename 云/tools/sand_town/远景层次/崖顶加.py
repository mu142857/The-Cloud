"""窑坡崖顶上半截，门洞和小窑洞之间空着的那块：一道浅龛码着陶管蜂箱，下头一扇小窗，窗台搭着晒的毯子。单独一层，盖在崖上，崖那张（sand-land 的）不动。
颜色从崖和旁边的窗框、陶罐取。   python3 -B 崖顶加.py → art/sand_town/远景层次/崖顶.png、崖顶.json（at 是「槐树下」坐标）"""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image
H = Path(__file__).resolve().parent; 云 = H.parents[2]; sys.path.insert(0, str(H.parent / '凉沟')); from 铺 import rgb2lab, lab2rgb
x0, y0, w, h = 1712, 18, 124, 122; 崖 = np.asarray(Image.open(云 / 'art/sand_town/逆光/陶瓦镇/sand_yaopo/cliff.png').convert('RGBA'))[y0 + 270:y0 + 270 + h, x0 - 1440:x0 - 1440 + w]
原 = rgb2lab(崖[..., :3].reshape(-1, 3)).reshape(h, w, 3); 画 = 原.copy(); Y, X = np.mgrid[0:h, 0:w].astype(float); r = np.random.default_rng(4)
def 噪(n, 格, sd): q = np.random.default_rng(sd); k = np.r_[-格, np.cumsum(q.uniform(.4, 1.6, int(n / 格 * 3) + 9) * 格)]; return np.interp(np.arange(n), k, q.uniform(-1, 1, len(k)))
色 = lambda R, G, B: rgb2lab(np.array([[R, G, B]], np.uint8))[0]
土, 陶, 灰, 布, 条 = np.median(原.reshape(-1, 3), 0), 色(140, 86, 66), 色(132, 96, 82), 色(150, 92, 82), 色(168, 118, 88)
def 涂(m, c, L): 画[m] = c; 画[m, 0] = np.broadcast_to(L, m.shape)[m]
def 亮(m, v): 画[m, 0] += v
基 = 土[0]
# 浅龛：上沿毛的，里头越往上越暗，下头一道凿出来的台
a, b, 台 = 10, 101, 48; 顶 = 14 + 2.4 * 噪(w, 13, 1) + 1.0 * 噪(w, 5, 2) + 9 * np.clip(np.abs(X[0] - 55) / 46, 0, 1) ** 4; 龛 = (Y > 顶[None]) & (Y < 台) & (X > a + 1.6 * 噪(h, 8, 3)[:, None]) & (X < b + 1.8 * 噪(h, 9, 4)[:, None])
涂(龛, 土, 基 - .085 - .035 * (Y < 顶[None] + 6 + 2 * 噪(w, 7, 5)[None]) + .012 * (噪(h, 4, 6)[:, None] > .2)); 亮(~龛 & np.roll(龛, -1, 0), .035)
沿 = (Y >= 台) & (Y < 台 + 6 + 1.6 * 噪(w, 7, 7)[None]) & (X > a - 5) & (X < b + 5); 涂(沿, 土, 基 + .012 - .05 * (Y > 台 + 3)); 亮(沿 & (Y < 台 + 1) & (噪(w, 9, 8)[None] > -.6), .10); 亮((Y >= 台 + 6) & (Y < 台 + 9 + 2 * 噪(w, 6, 9)[None]) & (X > a) & (X < b), -.045)
def 管(cx, cy, R, l, 堵=False, 破=0.):
    """一根横躺的陶管，看见的是口：外圈一道厚边，里头用泥封着，留个小黑洞给蜂进出"""
    d = np.hypot(X - cx, (Y - cy) * 1.04) + .5 * np.interp(np.arctan2(Y - cy, X - cx), np.linspace(-np.pi, np.pi, 9), r.uniform(-1, 1, 9)); m = d < R; 涂(d < R + 1.1, 土, 基 - .13)
    涂(m, 陶, l - .045 * ((Y - cy) > R * .35)); 亮(m & (d > R - 1.2) & (Y < cy - R * .3), .06); 心 = d < R - 1.3; 涂(心, 土, l - .055 + .022 * ((Y - cy) > R * .1) + .02 * ((X - cx) > R * .3) + .035 * 堵); 亮(心 & (np.roll(心, 1, 0) == 0), -.065); 裂 = 心 & (np.abs((X - cx) * .5 + (Y - cy) + 1.2 * np.sin(X)) < .6) & (r.random() < .6); 亮(裂, -.04)
    if not 堵: 涂(np.hypot(X - cx - .5, Y - cy - 1) < 1.5, 土, 基 - .22)
    if 破: 缺 = m & (X - cx > R * .1) & (Y - cy < -R * .2); 涂(缺, 土, 基 - .15)
x = 19.
for i, (R, l, 堵) in enumerate(((6.6, .50, 0), (5.6, .455, 0), (7.1, .515, 1), (6.2, .47, 0), (5.2, .50, 0))): 管(x + R, 台 - R + .4, R, l, 堵); x += 2 * R + r.uniform(.2, 1.4)
for cx, cy, R, l, 堵, 破 in ((31, 28.5, 5.8, .485, 0, 0), (44, 28, 5.2, .46, 0, 0), (57.5, 27.5, 6.1, .50, 0, 1)): 管(cx, cy, R, l, 堵, 破)
板 = (np.abs(Y - (21.4 + .035 * (X - 37))) < 1.3) & (X > 22) & (X < 53); 涂(板, 灰, .47 - .06 * (Y > 21.6 + .035 * (X - 37))); 石 = (((X - 41) / 5.2) ** 2 + ((Y - 17.6) / 2.9) ** 2 < 1); 涂(石, 土, 基 + .05 - .05 * (X < 39) - .03 * (Y > 18.5)); 亮(石 & ~np.roll(石, 1, 0), .05)      # 顶上压一块板、一块石头
罐 = (np.abs(X - 88) < np.interp(Y, [35, 36.5, 38, 41, 44, 48], [2.6, 2.6, 4.6, 5.9, 5.2, 3.2])) & (Y > 35) & (Y < 台); 涂(罐, 陶, .45 + .035 * (X > 88) - .04 * (X < 85)); 口 = 罐 & (Y < 37); 亮(口, .07); 涂((np.abs(X - 88) < 3.6) & (Y > 33.5) & (Y < 35.5), 灰, .52)      # 接蜜的罐子，口上扎着布
# 小窗
u, v = 72, 78; 框 = (X >= u - 3) & (X < u + 25) & (Y >= v - 4 + .7 * 噪(w, 6, 20)[None]) & (Y < v + 24) & ~((np.abs(X - u - 11) > 11.5) & (Y < v - 1)); 涂(框, 灰, .43 - .035 * (X < u) + .02 * (噪(w, 5, 21)[None] > .2)); 亮(框 & ~np.roll(框, 1, 0), .055)
洞 = (X >= u) & (X < u + 22) & (Y >= v) & (Y < v + 21); 涂(洞, 土, 基 - .19 + .02 * (Y > v + 12)); 亮(洞 & (Y < v + 3), -.02); 扇 = 洞 & (X < u + 6); 涂(扇, 灰, .35 + .02 * ((X.astype(int) % 3) == 0)); 亮(扇 & (X == u + 5), .05)      # 半开的木窗扇
台2 = (X >= u - 6) & (X < u + 28) & (Y >= v + 21) & (Y < v + 25); 涂(台2, 灰, .47 - .06 * (Y > v + 22)); 亮(台2 & (Y < v + 22), .06); 亮((X >= u - 4) & (X < u + 28) & (Y >= v + 25) & (Y < v + 28), -.045)
# 毯子：搭在窗台上，一半在里头。褶子是竖的，条纹跟着褶子起伏，下摆不齐
褶 = np.sin((X - u) / 1.9 + .5 * np.sin(X / 3.1)); 摆 = v + 37 + 1.6 * 褶 + 2.2 * 噪(w, 8, 30) [None]; 毯 = (X >= u + 7 + .8 * (褶 > 0)) & (X < u + 23 - .9 * (Y > v + 30)) & (Y >= v + 18) & (Y < 摆); 纹 = ((Y + 1.1 * 褶 - v) % 6 < 2.2)
涂(毯 & ~纹, 布, .50 + .030 * np.sign(np.round(褶)) - .05 * (Y > v + 26)); 涂(毯 & 纹, 条, .54 + .030 * np.sign(np.round(褶)) - .05 * (Y > v + 26)); 亮(毯 & (Y >= v + 20) & (Y < v + 22), .07); 亮(毯 & (np.abs(Y - v - 25) < 1), -.05); 亮(~毯 & (np.roll(np.roll(毯, 2, 1), 2, 0)) & (Y > v + 25), -.05); 亮(毯 & ~np.roll(毯, -1, 0), -.04)
盆 = (np.abs(X - u - 1 + 3) < 3.6 - .5 * (Y > v + 18)) & (Y >= v + 15) & (Y < v + 21); 涂(盆, 陶, .47 - .04 * (X < u - 2)); 亮(盆 & (Y < v + 16), .06)
绿 = 色(92, 92, 50)
for i in range(9): gx, gy = int(u - 2 + r.integers(-4, 5)), int(v + 14 - r.integers(0, 6)); m = (np.abs(X - gx) < 1.3) & (np.abs(Y - gy) < 1); 涂(m, 绿, .40 + .06 * (i % 3 == 0))
# 踩着上去的脚窝：从龛的左下斜着往下
for i, (cx, cy) in enumerate(((6, 57), (17, 88))): m = ((X - cx) / 3.6) ** 2 + ((Y - cy) / 2.4) ** 2 < 1; m &= Y < cy + 1.5; 亮(m, -.10); 亮((np.abs(X - cx) < 3.) & (Y.astype(int) == cy + 2), .045)
改 = np.abs(画 - 原).max(2) > 1e-6; 出 = np.zeros((h, w, 4), np.uint8); 出[..., :3] = np.asarray(lab2rgb(画.reshape(-1, 3))).reshape(h, w, 3); 出[~改] = 0; 出[改, 3] = 255; D = 云 / 'art/sand_town/远景层次'
Image.fromarray(出).save(D / '崖顶.png', optimize=True); (D / '崖顶.json').write_text(json.dumps({"layer": "崖顶", "pic": "res://art/jing/新/镇/崖顶.png", "at": [x0, y0], "size": [w, h], "over": ["cliff", 1], "look": "new"}, ensure_ascii=False, indent=1))
