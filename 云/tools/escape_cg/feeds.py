"""监控墙上的画面（第二段 CG 用，2026-12-30）。
每一块小屏幕 = 一个星球的真图层（art/ 里那几层，按各自的视差挪），取一块 264×141 缩成 88×47，再过一遍监控的颜色和扫描线。
不用 art/dev_warp 的缩略图：那里头有主角和按键提示，这会儿他刚跑，别的星球还没他的影子。
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SW, SH, K = 88, 47, 3                        # 小屏幕多大，缩几倍
F = dict(sky=0, deep=0, distant=.03, ridge=.06, far=.18, midfar=.38, mid=.62, shore=.8, water=.9, main=1, kelp=1, head=1, near=.8,
         front=1.4, spires=.1, high=.05, back=.0, streaks=.3, mist=.5, mid_far=.38, mid_near=.8)
STD = "sky ridge far midfar mid main front".split()

# 名字: (文件夹, 哪几层, 取景框左边 x, 取景框顶 y, 镜头一秒挪几格)。x 是主层的坐标
CAMS = {
    "城": ("city", STD, 180, 84, 9),
    "森林": ("forest", STD, 330, 118, 7),
    "河岸": ("river_city/river_bank", "../common/sky mid_far mid mid_near main front".split(), 560, 112, 8),
    "市集": ("river_city/market", "../common/sky far mid main front".split(), 620, 96, -8),
    "金楼": ("../docs/奥斯卡星旅游手册/07_商业城_喷泉和金楼.png", [], 98, 22, 8),
    "法务街": ("../docs/奥斯卡星旅游手册/08_法务部.png", [], 57, 84, 6),
    "水底": ("underwater", "deep distant far midfar head main".split(), 300, 96, 6),
    "云": ("cloud", "sky high far midfar mid near main".split(), 200, 90, 9),
    "小镇": ("cloud_town", "../cloud/sky ../cloud/far ../cloud/midfar deck_far town_far town_back town_main".split(), 700, 104, -8),
    "芦苇": ("reed_field", "sky bigtrees main".split(), 700, 96, 8),
    "雪原": ("snowfield", STD, 260, 104, 8),
    "冰瀑": ("snowfield_icefall", STD, 420, 80, -7),
    "日光房": ("snow_solarium", STD, 1500, 470, 9),
    "菌甲": ("fungal_claude", ["sky", "distant", "ridge", "far", "midfar", "mid", "main", "front"], 300, 96, 8),
    "菌乙": ("fungal_codex", STD, 480, 100, -8),
    "菌筏": ("fungal_raftloft", "back main".split(), 110, 70, 5),
    "峡谷": ("canyon", ["sky", "distant", "ridge", "far", "midfar", "mid", "main", "front"], 280, 90, 9),
    "砂岩": ("../planets/docs/砂岩星折跃机/整屏_傍晚_1倍.png", [], 112, 92, 8),
    "法院": ("../docs/奥斯卡星旅游手册/11_星球最高法院.png", [], 272, 60, 6),
    "地铁": ("../docs/奥斯卡星旅游手册/05_地铁.png", [], 12, 98, 8),
    "风梯": ("canyon_windstairs", STD, 1180, 440, 8),
    "猫屋": ("cat_planet/bh", STD, 380, 100, 8),
    "猫室": ("cat_planet/dm", "back mid main".split(), 300, 90, -7),
    "发射": ("cat_planet/pk", "sky far mid main".split(), 260, 90, 8),
    "列车": ("home_train", "sky far_land trees".split(), 200, 70, 40),
}
FY = dict(town_far=.38, town_back=.8, town_main=1, deck_far=.3, bigtrees=.7, far_land=.3, trees=1.0)


class Cam:
    def __init__(self, name):
        folder, names, self.x, self.y, self.v = CAMS[name]
        self.L = []
        self.reach = 60
        if not names:                                                # 整屏的图（奥斯卡星、砂岩星）：取景框避开主角站的地方
            im = Image.open(ROOT / "art" / folder).convert("RGB")
            if im.width > 480:
                im = im.resize((480, 270), Image.NEAREST)
            self.L.append((np.dstack([np.array(im), np.full((270, 480), 255)]).astype(np.float32), 1.0))
            self.reach = 40
        for n in names:
            a = np.array(Image.open(ROOT / "art" / folder / (n + ".png")).convert("RGBA")).astype(np.float32)
            a[..., :3] *= a[..., 3:] / 255
            n = n.split("/")[-1]
            self.L.append((a, FY.get(n, F.get(n, 1.0))))
        self.h = max(a.shape[0] for a, _ in self.L)

    def shot(self, t, SW=SW, SH=SH, K=K, dx=0):
        """t 秒时的画面，SH×SW×3，0..255。屏幕多大都行，取景的中心不变；dx：同一个地方另一个机位，往旁边挪多少。"""
        w, h = SW * K, SH * K
        x0, y0 = self.x + dx + (88 * 3 - w) // 2, self.y + (47 * 3 - h) // 2
        # 摄像头来回摇：到头停一下再往回
        p = (t * abs(self.v) / self.reach) % 2
        p = p if p < 1 else 2 - p
        p = p * p * (3 - 2 * p) * self.reach * (1 if self.v > 0 else -1)
        o = np.zeros((h, w, 3), np.float32)
        for a, f in self.L:
            H, W = a.shape[:2]
            x = int(round(x0 * f if W > 480 or len(self.L) == 1 else 240 - w / 2)) + int(round(p * f))
            top = y0 if H == 270 or f > .99 else int(y0 * H / self.h)
            top = max(0, min(top, H - h))
            ys = np.clip(np.arange(top, top + h), 0, H - 1)
            xs = np.arange(x, x + w) % W
            c = a[ys][:, xs]
            o = o * (1 - c[..., 3:] / 255) + c[..., :3]
        return o.reshape(SH, K, SW, K, 3).mean((1, 3))


@lru_cache(None)
def tube_mask(SH, SW):
    yy, xx = np.mgrid[0:SH, 0:SW]
    v = 1 - .42 * np.clip(np.hypot((xx - SW / 2) / SW * 1.7, (yy - SH / 2) / SH * 1.7) - .45, 0, 1)
    return (v * np.where(np.arange(SH) % 2 == 0, 1.05, .86)[:, None])[..., None]


def cctv(f, k=.34, gain=1.0):
    """监控的颜色：掉一半饱和，压一点冷，暗处抬起来；分十二档，不留平滑过渡。"""
    g = f @ np.array((.3, .59, .11), np.float32)
    f = f * (1 - k) + g[..., None] * np.array((.86, 1.03, 1.04), np.float32) * k
    lo = np.percentile(g, 3)                                         # 雾大、发白的画面把底子压下去，不然缩小了看不清
    f = np.maximum(f - max(0, lo - 22) * .75, 0)
    med = np.percentile(np.maximum(g - max(0, lo - 22) * .75, 0), 85)
    f = f * np.clip(150 / max(med, 26), .8, 2.3) * gain
    f = (f * .92 + 10) * tube_mask(*f.shape[:2])
    return np.clip(np.floor(f / 14) * 14 + 6, 0, 255)


if __name__ == "__main__":
    import sys
    n = list(CAMS)
    o = Image.new("RGB", (6 * 274, 4 * 150))
    for i, k in enumerate(n):
        a = Image.fromarray(cctv(Cam(k).shot(1.0)).astype(np.uint8)).resize((SW * 3, SH * 3), 0)
        o.paste(a, (i % 6 * 274, i // 6 * 150))
    o.save(sys.argv[1])
