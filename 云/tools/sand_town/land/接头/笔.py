"""笔.py  接头的地方共用的笔：土堆、石头、方石、草、碎屑。坐标全用世界坐标，颜色从那一屏里取，不另配。"""
import json
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
def 取色(图, 镜, 框, n):
    """那块地方本来就有的颜色，按明暗取 n 个"""
    a = np.array(Image.open(图).convert('RGB')); x0, y0, x1, y1 = 框; p = a[y0 - 镜[1]:y1 - 镜[1], x0 - 镜[0]:x1 - 镜[0]].reshape(-1, 3); l = p @ (.3, .59, .11); p = p[np.argsort(l, kind='stable')]
    return [tuple(int(v) for v in p[int(q * (len(p) - 1))]) for q in np.linspace(.04, .97, n)]
class 纸:
    def __init__(s, x, y, w, h): s.x, s.y, s.w, s.h = x, y, w, h; s.a = np.zeros((h, w, 4), np.uint8); s.地 = lambda x: 1e9; s.Y, s.X = np.mgrid[y:y + h, x:x + w].astype(float)
    def 噪(s, sx, sy, k):
        g = np.random.RandomState(k).rand(int(s.h / sy) + 3, int(s.w / sx) + 3); y, x = (s.Y - s.y) / sy, (s.X - s.x) / sx; i, j = y.astype(int), x.astype(int); f, e = y - i, x - j; f, e = f * f * (3 - 2 * f), e * e * (3 - 2 * e)
        return (g[i, j] * (1 - e) + g[i, j + 1] * e) * (1 - f) + (g[i + 1, j] * (1 - e) + g[i + 1, j + 1] * e) * f
    def 放(s, m, c): s.a[m] = (*c, 255)
    def 形(s, 点):
        im = Image.new('L', (s.w * 4, s.h * 4)); ImageDraw.Draw(im).polygon([((x - s.x) * 4, (y - s.y) * 4) for x, y in 点], fill=255); return np.array(im.resize((s.w, s.h), Image.BOX)) > 127
    def 土堆(s, 地, 点, 色, k, 沉=1.6):
        """点 = [(x, 高)…]；地 = 函数 x → 地面 y。上沿碎，下沿也碎，压过地面那条直线"""
        X, Y = s.X, s.Y; 高 = np.interp(X, *zip(*点), 0, 0); 高 = np.where(高 > 0, 高 + 2.2 * (s.噪(7, 99, k) - .5) + 1.4 * (s.噪(2.6, 99, k + 1) - .5), 0); g = 地(X)
        m = (高 > .6) & (Y >= np.round(g - 高)) & (Y < g + 沉 * s.噪(5, 99, k + 2) * 2 - .3); 深 = (Y - (g - 高)) / np.maximum(高, 1); n = s.噪(6, 1.8, k + 3)
        s.放(m, 色[1]); s.放(m & (n > .52), 色[2]); s.放(m & (n < .24) & (深 > .5), 色[0]); 顶 = m & ~np.roll(m, 1, 0); s.放(顶 & (高 > 1.6) & (s.噪(5, 99, k + 4) > .34), 色[3]); s.放(顶 & (高 > 3) & (s.噪(4, 99, k + 5) > .66), 色[4]); return m
    def 石(s, x, 底, w, h, 色, k, 方=False, 歪=0, 地=None):
        """一块石头。方 = 墩子上掉下来的方石；歪 = 斜几度"""
        r = np.random.RandomState(k); cx, cy = x + w / 2, 底 - h / 2
        if 方: 点 = [(-.5, -.36), (-.34, -.5), (.40, -.5), (.5, -.30), (.5, .5), (-.5, .5)]
        else: 点 = [(np.cos(t) * .5 * r.uniform(.86, 1.06), np.sin(t) * .5 * r.uniform(.86, 1.08)) for t in np.sort(np.linspace(0, 2 * np.pi, 7, False) + r.uniform(-.28, .28, 7))]
        c, n = np.cos(np.radians(歪)), np.sin(np.radians(歪)); 世 = lambda p: (cx + p[0] * w * c - p[1] * h * n, cy + p[0] * w * n + p[1] * h * c); m = s.形([世(p) for p in 点]); m &= s.Y < (地 or s.地)(s.X) + .5      # 地面以下的不画
        u = ((s.X - cx) * c + (s.Y - cy) * n) / w; v = (-(s.X - cx) * n + (s.Y - cy) * c) / h; z = s.噪(max(3, w / 3), max(2, h / 4), k + 1)
        亮 = -v * 1.0 - u * .35 + .55 * (z - .5); s.放(m, 色[1]); s.放(m & (亮 < -.26), 色[0]); s.放(m & (亮 > .12), 色[2]); s.放(m & (亮 > .40), 色[3])
        顶 = m & ~np.roll(m, 1, 0); s.放(顶 & (u < .32) & (s.噪(4, 4, k + 2) > .32), 色[4])
        if w > 11: x0, y0 = 世((r.uniform(-.2, .2), -.45)); 裂 = np.cumsum(r.choice([0, 0, 1], 40)) * r.choice([-1, 1]); [s.点(x0 + 裂[i], y0 + i, 色[0], m) for i in range(int(h * r.uniform(.3, .5)))]
        return m
    def 点(s, x, y, c, 里=None):
        i, j = int(round(y)) - s.y, int(round(x)) - s.x
        if 0 <= i < s.h and 0 <= j < s.w and (里 is None or 里[i, j]): s.a[i, j] = (*c, 255)
    def 草(s, x, 底, 根, 色):
        """根 = [(偏, 高, 弯)…]"""
        for d, h, w in 根:
            for i in range(h): s.点(x + d + w * (i / max(h - 1, 1))**1.8, 底 - i, 色[min(len(色) - 1, i * len(色) // h)])
    def 存(s, 夹, 名, over=('main', 1)):
        yy, xx = np.nonzero(s.a[..., 3]); y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1; Path(夹).mkdir(parents=True, exist_ok=True); Image.fromarray(s.a[y0:y1, x0:x1]).save(Path(夹) / f'{名}.png')
        return dict(layer=f'接头_{名}', pic=f'res://planets/art/jing/新/接头/{名}.png', at=[int(s.x + x0), int(s.y + y0)], size=[int(x1 - x0), int(y1 - y0)], over=list(over), look='new')
