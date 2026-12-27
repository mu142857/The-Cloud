"""渠34 淤死的涵洞、渠20 丢下的石料：傍晚借一道口子漏进来的光。只有傍晚有，叠亮。不整屏提亮。
  python3 -B 渠借光.py        → 云/art/sand_town/光的三件小事/借光_*.png、借光.json
光照着哪儿不是手画的：拿「整面土」改后减「打磨前」，变了的格子就是那件东西，朝着光的棱最亮。所以石料重画了，再跑一遍就行。"""
import json; from pathlib import Path; import numpy as np; from PIL import Image
云 = Path(__file__).resolve().parents[3]; 新 = 云 / 'art/sand_town/整面土'; 旧 = 云 / 'art/sand_town/地面_新/打磨前/整面土'; 出 = 云 / 'art/sand_town/光的三件小事'
开 = lambda p: np.array(Image.open(p).convert('RGBA')).astype(float)
def 合(夹, 块, 土, x0, y0, w, h):
    a = 开(夹 / 块 / 'main.png')[y0 + 1400:y0 + 1400 + h, x0 - (3040 if 土 else 640):][:, :w]
    if 土: b = 开(夹 / '渠底土/渠底土_x3.png')[y0 + 1165:y0 + 1165 + h, x0 - 3040:][:, :w]; a = np.where(b[..., 3:] > 250, b, a)
    return a
def 糊(v, n):
    for ax in (0, 1): v = sum(np.roll(v, k, ax) for k in range(-n, n + 1)) / (2 * n + 1)
    return v
# 名: 块, 有没有另一层土, 框, 光从哪儿进, 往哪儿去, 起头半宽, 每格撒开, 够多远, 盖在第几层上, 多亮, 边多软
活 = {'涵洞': ('sand_qu_x3', True, (3930, -1090, 180, 160), (4056, -1066), (4006, -980), 5, .46, 135, 8, 122, .85),
     '石料': ('sand_qu_x1', False, (1080, -1330, 150, 110), (1090, -1306), (1180, -1282), 5, .52, 128, 2, 66, 1.15)}
色 = np.array([255, 205, 150]) / 255; 条 = []
出.mkdir(exist_ok=True)
for 名, (块, 土, (x0, y0, w, h), 起, 去, 半, 撒, 远, 层, 强, 软) in 活.items():
    a, b = 合(新, 块, 土, x0, y0, w, h), 合(旧, 块, 土, x0, y0, w, h); L = a[..., :3] @ [.299, .587, .114]; X, Y = np.meshgrid(np.arange(w) + x0, np.arange(h) + y0)
    物 = 糊(((a != b).any(-1)).astype(float), 1) > .4
    d = np.array(去, float) - 起; d /= np.hypot(*d); 沿 = (X - 起[0]) * d[0] + (Y - 起[1]) * d[1]; 横 = (X - 起[0]) * -d[1] + (Y - 起[1]) * d[0]
    抖 = (np.sin(沿 * .21 + 横 * .05) + np.sin(沿 * .083 + 2)) * 1.1                      # 边不是直的，跟着土的高低
    偏 = np.abs(横 + 抖) / (半 + np.maximum(沿, 0) * 撒); 里 = np.clip((1.15 - 偏) / 软, 0, 1); 衰 = np.clip(1 - 沿 / 远, 0, 1) ** .8 * (沿 > -2)
    光 = 里 * 衰
    朝 = np.clip(L - np.roll(np.roll(L, int(round(d[0] * 1.4)), 1), int(round(d[1] * 1.4)), 0), 0, None)     # 比迎光那边的邻居亮 = 迎光的棱
    背 = np.clip(糊(L, 3) - L, 0, None)
    棱 = np.clip(朝 / 14, 0, 1); 面 = np.clip((L - 糊(L, 5)) / 16 + .5, 0, 1)
    v = 光 * np.where(物, .10 + .26 * 面 + .64 * 棱, .07 + .08 * 面) * np.clip(1 - 背 / 14, 0, 1)
    v[L < 24] *= .15                                                                       # 黑缝里还是黑的
    v *= a[..., 3] > 250; v = np.round(v * 9) / 9                                          # 分几档，不糊
    for _ in range(3): v[sum(np.roll(np.roll(v > .06, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)) < 5] = 0     # 散点不要
    c = np.clip(v[..., None] * 色 * 强, 0, 255).round().astype(np.uint8); o = np.dstack([c, np.where(c.any(-1), 255, 0).astype(np.uint8)])
    ys, xs = np.nonzero(o[..., 3]); q = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); im = Image.fromarray(o).crop(q); im.save(出 / f'借光_{名}.png')
    条.append({'layer': '借光_晚', 'pic': f'res://planets/art/jing/新/晚/借光_{名}.png', 'at': [int(x0 + q[0]), int(y0 + q[1])], 'size': list(im.size), 'over': ['main', 层], 'look': 'new', 'add': True, 'keep': True, 'eve': True})
    print(名, im.size, '最亮', c.max(), '格', len(xs), '物', int(物.sum()))
json.dump(条, open(出 / '借光.json', 'w'), ensure_ascii=False, indent=1)
