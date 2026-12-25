"""会动的光落在东西上：旧 / 新并排。光乘在东西自己的颜色上，再按明暗的起伏折：朝着灯的面亮，背着的暗；台阶、罐子、布褶都是从画面本身认出来的。
和 scripts/cast_light.gdshaderinc 是同一套数，改一边要改另一边。灯晕.py、落光动图.py 用它。"""
import sys, importlib; from pathlib import Path; import numpy as np; from PIL import Image
这 = Path(__file__).resolve().parent; sys.path[:0] = [str(这), 'tools']
亮 = lambda c: c @ np.array([.3, .59, .11])

def 折(c, dx, dy, 细=2, 粗=5, 重=(4., 2.)):
    """c 0～1 的画面，(dx,dy) 每格朝灯的方向（长 1）。出 -1～1：比背着灯那边的邻居亮 = 朝灯的面。分七档"""
    L = 亮(c); H, W = L.shape; y, x = np.mgrid[:H, :W]
    def 远处(n): return L[np.clip(np.rint(y - dy * n).astype(int), 0, H - 1), np.clip(np.rint(x - dx * n).astype(int), 0, W - 1)]
    return np.round(np.clip((L - 远处(细)) * 重[0] + (L - 远处(粗)) * 重[1], -1, 1) * 3) / 3

def 束边(x, y, 灯口x, 灯口y, 落x, 地y, 上半, 下半):
    """飞碟光柱最外头那几格，0～1 分四档：照在近处的墙上时靠它认出光到哪儿为止。只在判定的宽窄以内；脚边收掉。和 drone_beam.gdshader 的 rim 一样"""
    s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); r = np.clip((y - 灯口y) / max(地y - 灯口y, 1), 0, 2); 宽 = 上半 + (下半 - 上半) * r; d = np.abs(x - (灯口x + (落x - 灯口x) * np.clip(r, 0, 1.2))); 里 = 宽 - d
    碎 = (lambda q: q - np.floor(q))(np.sin(np.floor(x) * 12.9898 + np.floor(y / 2) * 78.233) * 43758.5453); 里 = 里 - 碎 * 1.5
    v = s(0, 2, 里) * (1 - np.clip((lambda t: t * t * (3 - 2 * t))(np.clip((里 - 2) / (np.minimum(17, 宽 * .4) - 2), 0, 1)), 0, 1)) * (y > 灯口y) * (y <= 地y) * (1 - s(-40, -22, y - 地y)); return np.floor(v * 4 + .5) / 4
def 飞碟灯(c, m, pool, mote, 地上, 离地, 向, g, 界, 折重=.85, 边=None, 边亮=.42):
    """和 scripts/drone_beam.gdshader 同一套数。c 0～1；m、pool、mote = drone_look.py 的 beam_mask；离地 这一格在地面上头几格；向 (dx,dy) 朝灯口；g = drone_look.json 的「灯」；界 = bright"""
    L = 亮(c); 平 = np.mean([np.roll(np.roll(L, a, 0), b, 1) for a in (-2, 0, 2) for b in (-2, 0, 2)], 0); 近 = np.where(地上, 1, 1 - np.clip((np.maximum(平, L) - 界[0]) / (界[1] - 界[0]), 0, 1)); 墙 = .75 * np.clip((界[0] - np.maximum(平, L)) / .08, 0, 1); 低 = np.maximum(np.clip((78 - 离地) / 46, 0, 1) * np.floor(近 * 4 + .5) / 4, np.floor(墙 * 8 + .5) / 8)[..., None]      # 近地的全折；高处只认够暗的，那是近处的墙，留一点空气里的光
    M, P, 面 = m[..., None], pool[..., None], np.clip(1 + 折重 * 折(c, *向), .1, 2)[..., None]; 灯, 摊 = np.array(g['加'], float) / 255, np.array(g['地'], float) / 255; 灰粒 = mote[..., None] * g['屑'] / 255 * np.array([1, .85, .6])
    旧 = c * (1 - M * g['盖']) + M * 灯 + P * 摊; 照 = c * (1 - .10 * M) + c * (M * .55 + P * .6) * 面 * np.array([1, .86, .62]) * (1 - .75 * L[..., None]) + (灯 * M * .30 + 摊 * P * .35) * 面
    # 很亮的东西（白沙、石板、白布）只染颜色、不加亮：盖掉几成就补回几成；背着灯的面少一点
    很亮 = np.floor(np.clip((L - .64) / .16, 0, 1) * 4 + .5)[..., None] / 4; 盖 = M * g['盖'] + P * .30; 补 = M * 灯 + P * 摊; 染 = c * (1 - 盖) + 补 * 盖 * L[..., None] / np.maximum(亮(补)[..., None], 1e-4) * np.clip(面, .8, 1); 照 = 照 * (1 - 很亮) + 染 * 很亮
    新 = 旧 * (1 - 低) + 照 * 低; 边 = np.zeros_like(m) if 边 is None else 边; 新 = 新 + 灯 * 边[..., None] * 边亮 * 低 * (1 - 很亮); 顶 = np.maximum(亮(旧), 界[0] + .04); 新 = np.where((低 > 0) & (m + pool + 边 > 0)[..., None], 新 * np.minimum(1, 顶 / np.maximum(亮(新), 1e-4))[..., None], 新)      # 照完够亮的，不许比老办法亮
    return np.clip(旧 + 灰粒, 0, 1), np.clip(新 + 灰粒, 0, 1)

def 起伏(x, y, w, h):
    """一团团的浓淡 0～1，w、h 一团多大。跟着地方走，不跟着灯走"""
    X, Y = np.floor(x), np.floor(y); u, v = X / w, Y / h; i, j = np.floor(u), np.floor(v); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    r = lambda p, q: (lambda s: s - np.floor(s))(np.sin(p * 12.9898 + q * 78.233) * 43758.5453)
    return (r(i, j) * (1 - a) + r(i + 1, j) * a) * (1 - b) + (r(i, j + 1) * (1 - a) + r(i + 1, j + 1) * a) * b

def 沿(c, dx, dy):
    """暗东西朝灯的那道边：自己暗，往灯那边一格就亮了。0～1"""
    L = 亮(c); H, W = L.shape; y, x = np.mgrid[:H, :W]; q = lambda n: L[np.clip(np.rint(y + dy * n).astype(int), 0, H - 1), np.clip(np.rint(x + dx * n).astype(int), 0, W - 1)]
    return np.clip((np.maximum(q(1), q(2)) - L - .07) * 9, 0, 1)

def 点灯(c, g, 灯, 远=66, 色=(1., .62, .30), 强=1., 心=11, 地=22, 角=(0, 0), 跳=1.):
    """一盏挂着的灯。c 没有这盏灯的画面；g 原来那张圆光；灯 (x,y)。灯心那一小团和脚下那一摊用原来的图，中间那个圆球换成照得远、淡、只落在凸处的光"""
    Y, X = np.mgrid[:c.shape[0], :c.shape[1]]; vx, vy = 灯[0] - X, 灯[1] - Y; r = np.hypot(vx, vy * 1.12); n = np.maximum(np.hypot(vx, vy), 1); L = 亮(c)
    面 = np.clip(1 + 1.1 * 折(c, vx / n, vy / n), .1, 2.2); 近 = np.clip(1.5 - r / 心, 0, 1); 底下 = np.clip((-vy - 地) / 6, 0, 1)
    k = np.clip(1 - r / 远 + (起伏(X + 角[0], Y + 角[1], 11., 4.) - .5) * .28, 0, 1) ** 1.5; k = np.ceil(k * 7) / 7 * 跳
    落 = k * (L * 2.1 * 面 + .035) + k * 沿(c, vx / n, vy / n) * .30
    return 落[..., None] * 强 * np.array(色) + g * np.maximum(近 * .85, 底下 * np.clip(.35 + 1.9 * L * 面, 0, 1.3))[..., None]
