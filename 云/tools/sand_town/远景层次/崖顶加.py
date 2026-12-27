"""窑坡崖顶，灰坑和砖拱窑中间那块素墙：一扇小窗，窗台搭着晒的毯子，边上一小盆草。单独一层，盖在崖上，崖那张（sand-land 的）不动。
上头的灰坑、硬檐是 sand-land 的，别往那儿加。颜色从崖和旁边的窗框取。   python3 -B 崖顶加.py → art/sand_town/远景层次/崖顶.png、崖顶.json（at 是「槐树下」坐标）"""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image
H = Path(__file__).resolve().parent; 云 = H.parents[2]; sys.path.insert(0, str(H.parent / '凉沟')); from 铺 import rgb2lab, lab2rgb
x0, y0, w, h = 1770, 82, 50, 60; 崖 = np.asarray(Image.open(云 / 'art/sand_town/逆光/陶瓦镇/sand_yaopo/cliff.png').convert('RGBA'))[y0 + 270:y0 + 270 + h, x0 - 1440:x0 - 1440 + w]
原 = rgb2lab(崖[..., :3].reshape(-1, 3)).reshape(h, w, 3); 画 = 原.copy(); Y, X = np.mgrid[0:h, 0:w].astype(float); r = np.random.default_rng(4)
def 噪(n, 格, sd): q = np.random.default_rng(sd); k = np.r_[-格, np.cumsum(q.uniform(.4, 1.6, int(n / 格 * 3) + 9) * 格)]; return np.interp(np.arange(n), k, q.uniform(-1, 1, len(k)))
色 = lambda R, G, B: rgb2lab(np.array([[R, G, B]], np.uint8))[0]
土, 陶, 灰, 布, 条, 绿 = np.median(原.reshape(-1, 3), 0), 色(140, 86, 66), 色(132, 96, 82), 色(150, 92, 82), 色(168, 118, 88), 色(92, 92, 50); 基 = 土[0]
def 涂(m, c, L): 画[m] = c; 画[m, 0] = np.broadcast_to(L, m.shape)[m]
def 亮(m, v): 画[m, 0] += v
u, v = 14, 14; 框 = (X >= u - 3) & (X < u + 25) & (Y >= v - 4 + .7 * 噪(w, 6, 20)[None]) & (Y < v + 24) & ~((np.abs(X - u - 11) > 11.5) & (Y < v - 1)); 涂(框, 灰, .43 - .035 * (X < u) + .02 * (噪(w, 5, 21)[None] > .2)); 亮(框 & ~np.roll(框, 1, 0), .055)
洞 = (X >= u) & (X < u + 22) & (Y >= v) & (Y < v + 21); 涂(洞, 土, 基 - .19 + .02 * (Y > v + 12)); 亮(洞 & (Y < v + 3), -.02); 扇 = 洞 & (X < u + 6); 涂(扇, 灰, .35 + .02 * ((X.astype(int) % 3) == 0)); 亮(扇 & (X == u + 5), .05)      # 半开的木窗扇
台 = (X >= u - 6) & (X < u + 28) & (Y >= v + 21) & (Y < v + 25); 涂(台, 灰, .47 - .06 * (Y > v + 22)); 亮(台 & (Y < v + 22), .06); 亮((X >= u - 4) & (X < u + 28) & (Y >= v + 25) & (Y < v + 28), -.045)
# 毯子：搭在窗台上，一半在里头。褶子是竖的，条纹跟着褶子起伏，下摆不齐
褶 = np.sin((X - u) / 1.9 + .5 * np.sin(X / 3.1)); 摆 = v + 37 + 1.6 * 褶 + 2.2 * 噪(w, 8, 30)[None]; 毯 = (X >= u + 7 + .8 * (褶 > 0)) & (X < u + 23 - .9 * (Y > v + 30)) & (Y >= v + 18) & (Y < 摆); 纹 = ((Y + 1.1 * 褶 - v) % 6 < 2.2)
涂(毯 & ~纹, 布, .50 + .030 * np.sign(np.round(褶)) - .05 * (Y > v + 26)); 涂(毯 & 纹, 条, .54 + .030 * np.sign(np.round(褶)) - .05 * (Y > v + 26)); 亮(毯 & (Y >= v + 20) & (Y < v + 22), .07); 亮(毯 & (np.abs(Y - v - 25) < 1), -.05); 亮(~毯 & np.roll(np.roll(毯, 2, 1), 2, 0) & (Y > v + 25), -.05); 亮(毯 & ~np.roll(毯, -1, 0), -.04)
盆 = (np.abs(X - u + 2) < 3.6 - .5 * (Y > v + 18)) & (Y >= v + 15) & (Y < v + 21); 涂(盆, 陶, .47 - .04 * (X < u - 2)); 亮(盆 & (Y < v + 16), .06)
for i in range(9): gx, gy = int(u - 2 + r.integers(-4, 5)), int(v + 14 - r.integers(0, 6)); 涂((np.abs(X - gx) < 1.3) & (np.abs(Y - gy) < 1), 绿, .40 + .06 * (i % 3 == 0))
改 = np.abs(画 - 原).max(2) > 1e-6; 出 = np.zeros((h, w, 4), np.uint8); 出[..., :3] = np.asarray(lab2rgb(画.reshape(-1, 3))).reshape(h, w, 3); 出[~改] = 0; 出[改, 3] = 255; D = 云 / 'art/sand_town/远景层次'
Image.fromarray(出).save(D / '崖顶.png', optimize=True); (D / '崖顶.json').write_text(json.dumps({"layer": "崖顶", "pic": "res://planets/art/jing/新/镇/崖顶.png", "at": [x0, y0], "size": [w, h], "over": ["cliff", 1], "look": "new"}, ensure_ascii=False, indent=1))
