#!/usr/bin/env python3
"""光和空气用的图，全照 data/air.json 烘出来，放 art/air/。改了数据或者原图就重跑，再 --import：
  python3 tools/air_bake.py
  cloud.png   云影：灰度 - 128 = 往云里走了几像素（负的是离云还有多远）。四边接得上        dust.png  沙尘，扁的，越亮越浓，已经摊匀
  skyline.png 对面崖顶的轮廓，早上、傍晚太阳照到哪为止
  spots.png   树下的光斑：R = 离斑心多近，G = 每个斑自己的节拍。四边接得上
  puff.png    一团烟从小到散，一行 8 格，两行（烟、汽）
  <图>_<段>.png 天和云，照「天」换颜色
  shade_<块>.png  上面 R 的 1/8 大小，灰度 = 荫多深。脚本问「这一点暗不暗」时查它（air.gd 的 shade_at）
  motes.json  光尘能从光束里哪些点冒出来：块 → 段 → [[x, y, 1 边 / 2 芯], …]
  light_<块>.png  这一块里不动的明暗，四段从上到下叠成一张。R = 128 不变、往上越来越暗、往下比周围亮；G = 灯照到多亮，255 = 自己发光的窗和火；B = 光束，1 边 2 芯（存成 100 / 200）
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parent.parent
A = json.loads((ROOT / "data/air.json").read_text())
OUT = ROOT / "art/air"
PARTS = ["morning", "noon", "afternoon", "evening"]
AT = {b["id"]: b["at"] for b in json.loads((ROOT / "data/maps/sand.json").read_text())["blocks"]}
NEUTRAL = 128


def fbm(w, h, sx, sy, seed, rough=1.7):
    """四边接得上的噪声，大小约 sx × sy，摊匀成 0～1"""
    r = np.random.default_rng(seed)
    fy, fx = np.meshgrid(np.fft.fftfreq(h) * sy, np.fft.fftfreq(w) * sx, indexing="ij")
    k = (0.35 + fx ** 2 + fy ** 2) ** (-rough)
    k[0, 0] = 0
    a = np.fft.ifft2(np.fft.fft2(r.standard_normal((h, w))) * k).real
    return (np.argsort(np.argsort(a.ravel())).reshape(h, w) + 0.5) / a.size


def noise(xx, yy, size, seed):
    t = fbm(512, 512, size, size, seed, 1.5)
    return t[yy.astype(int) % 512, xx.astype(int) % 512]


def save(a, name):
    Image.fromarray(a.astype(np.uint8)).save(OUT / name, optimize=True)


def tiles():
    big = fbm(1536, 768, 640, 430, 41, 1.9) + (fbm(1536, 768, 46, 30, 42, 1.3) - .5) * .055
    on = big > np.quantile(big, .64)
    for flip in (False, True):                                # 小岛、小洞都不要，只留大片
        m = np.tile(on ^ flip, (3, 3))
        lab, n = nd.label(m)
        small = np.bincount(lab.ravel()) < 30000
        on = ((m & ~small[lab])[768:1536, 1536:3072]) ^ flip
    t = np.tile(on, (3, 3))[768 - 160:1536 + 160, 1536 - 160:3072 + 160]
    sd = nd.distance_transform_edt(t) - nd.distance_transform_edt(~t)
    save(np.clip(128 + sd[160:-160, 160:-160], 1, 255), "cloud.png")
    save(fbm(768, 256, 210, 22, 7, 1.25) * 255, "dust.png")
    # 早上、傍晚照得到太阳的地方，下沿就是它：对面崖顶的影子，宽而缓，一级一级的，没有尖角（尖的像贴上去的剪影）
    r = np.random.default_rng(31)
    top = fbm(1024, 8, 260, 9999, 31, 2.2)[0]
    top = (top - top.min()) / np.ptp(top)
    top = np.floor(top * 9) / 9
    save(np.tile(np.round(top * 255), (2, 1)), "skyline.png")
    n = 512
    r = np.random.default_rng(9)
    yy, xx = np.mgrid[0:n, 0:n]
    best, phase = np.zeros((n, n)), np.zeros((n, n))
    thick = fbm(n, n, 90, 70, 12)
    for _ in range(2300):
        cx, cy = r.uniform(0, n, 2)
        if thick[int(cy), int(cx)] < 0.42: continue
        rad = r.choice([2.4, 3.4, 5.0, 7.0, 9.5], p=[.28, .3, .22, .13, .07])
        dx, dy = (xx - cx + n / 2) % n - n / 2, (yy - cy + n / 2) % n - n / 2
        dx = dx - dy * 0.45                                   # 顺着太阳拉长
        v = 1 - np.hypot(dx / rad, dy / rad / 1.35)
        on = v > best
        best[on] = v[on]
        phase[on] = r.integers(0, 256)
    save(np.dstack([best * 255, phase, np.zeros((n, n))]), "spots.png")


def puffs():
    """一团从小到大再散开：几个圆叠起来，左上亮、右下暗，三档；散的时候一块块地没"""
    cell, cols = 40, 8
    im = np.zeros((cell * 2, cell * cols, 4), np.uint8)
    yy, xx = np.mgrid[0:cell, 0:cell] + 0.5
    for row, tones in enumerate((((236, 224, 214), (206, 190, 186), (170, 154, 160)), ((255, 252, 244), (240, 232, 224), (218, 208, 206)))):
        for k in range(cols):
            r = np.random.default_rng(70 + row * 10)
            big = 3.0 + k * 2.0
            top, m = np.full((cell, cell), -99.0), np.zeros((cell, cell), bool)
            for a, d, s in zip(r.uniform(0, 6.28, 7), r.uniform(0, 1, 7) ** .6, r.uniform(.38, .62, 7)):
                cx, cy, q = 20 + np.cos(a) * d * big * .62, 20 + np.sin(a) * d * big * .42, big * s
                u, v = (xx - cx) / q, (yy - cy) / q
                on = u * u + v * v < 1
                lit = -(u * .5 + v * .75) + np.sqrt(np.clip(1 - u * u - v * v, 0, 1)) * .5
                top = np.where(on, np.maximum(top, lit + .12 * (d < .5)), top)
                m |= on
            gone = fbm(cell, cell, 9, 6, 90 + row) < max(0, (k - 3) * .19)
            m &= ~gone
            m = nd.binary_opening(m, np.ones((2, 2))) if k > 1 else m
            t = np.where(top > .55, 0, np.where(top > .02, 1, 2))
            o = im[row * cell:(row + 1) * cell, k * cell:(k + 1) * cell]
            for i, c in enumerate(tones): o[m & (t == i)] = (*c, 255)
    Image.fromarray(im).save(OUT / "puff.png", optimize=True)


def skies():
    """天和云换颜色。天：像素多的几个颜色从上到下对着「带」换；云：越亮的颜色越靠近云的亮面"""
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
    for layer, spec in A["天"]["层"].items():
        f = ROOT / f"art/areas/sand_huaishu/{layer}.png"
        if not f.exists(): f = ROOT.parent / f"云/art/sand_town/背景/{layer}.png"      # 还没接进来的先用原稿
        im = np.array(Image.open(f).convert("RGBA")).astype(int)
        s, solid = im[..., :3], im[..., 3] > 0
        colors, count = np.unique(s[solid], axis=0, return_counts=True)
        row = {tuple(c): np.median(np.nonzero((s == c).all(2) & solid)[0]) for c in colors}
        bands = [] if layer.startswith("云") else sorted([tuple(c) for c, n in zip(colors, count) if n > 4000], key=row.get)
        cloud = sorted([tuple(c) for c in colors if tuple(c) not in bands], key=sum)
        for part in PARTS:
            to, o = A["天"].get(part), im.copy()
            if to:
                for c in map(tuple, colors):
                    m = (s == c).all(2) & solid
                    o[m, :3] = rgb(to["带"][min(bands.index(c), 7)]) if c in bands else rgb(to["云"][1]) + (rgb(to["云"][0]) - rgb(to["云"][1])) * (cloud.index(c) / max(1, len(cloud) - 1))
            save(o, f"{spec['图']}_{part}.png")


def tree(spec, box, X, Y, slope, seed):
    """树冠顺着太阳往下扫：底下一大片荫。边上碎成一簇一簇的叶影，中间漏几束光"""
    x0, y0, w, h = box
    im = np.array(Image.open(ROOT / f"art/areas/{spec['块']}/{spec['层']}.png").convert("RGBA")).astype(int)
    bx, by = AT[spec["块"]]
    im = im[y0 - by:y0 - by + h, x0 - bx:x0 - bx + w]
    a, b, c, d = spec["框"]
    crown = (im[..., 3] > 128) & (im[..., 1] >= im[..., 0]) & (X >= a) & (X < c) & (Y >= b) & (Y < d)
    crown = nd.binary_closing(crown, np.ones((5, 5)))
    lab, n = nd.label(crown)
    crown = lab == 1 + np.argmax(nd.sum(crown, lab, range(1, n + 1)))
    ground = spec["地"]
    pad = 400                                                   # 往左右多留，免得斜着扫出框
    big = np.pad(crown, ((0, 0), (pad, pad)))
    seen, sweep = np.zeros(big.shape, bool), np.zeros(big.shape, bool)
    first = np.full(big.shape[1] + 1200, -1)                    # 斜着的每一列，最早在哪一行碰到树冠
    depth = np.zeros(big.shape)
    for y in range(h):
        u = np.arange(big.shape[1]) - np.floor(slope * y).astype(int) + 600
        hit = big[y] & (first[u] < 0)
        first[u[hit]] = y
        sweep[y] = first[u] >= 0
        depth[y] = np.where(sweep[y], y - first[u], 0)
    sweep, depth = sweep[:, pad:-pad], depth[:, pad:-pad]
    d = nd.distance_transform_edt(np.pad(sweep, 1, mode="edge"))[1:-1, 1:-1]
    leaf = noise(X + 0.0, Y + 0.0, 15, seed) * .65 + noise(X, Y, 7, seed + 1) * .35
    k = np.where(d > 3 + leaf * 26, 1.0, np.where(d > leaf * 17, .62, 0))
    k[~sweep] = 0
    under = nd.binary_dilation(crown, np.ones((3, 3)))
    k = np.where(under, np.where(depth > 44 + leaf * 26, .42, np.where(depth > 30 + leaf * 26, .2, 0)), k)
    k = np.where(~under & (depth < 74), np.minimum(1, k * 1.12), k)
    k = np.where(Y > ground + 6, 0, np.where(Y > ground + 3, k * .6, k))      # 影子落在石板边上就停，不往土的剖面里渗
    # 光束
    beam = np.zeros(k.shape)
    r = np.random.default_rng(seed + 5)
    u = X - slope * (Y - y0)
    inside = u[sweep & (np.abs(Y - ground + 30) < 2) & (d > 20)]
    lo, hi = inside.min(), inside.max()
    for i in range(spec["缝"]):
        c = lo + (hi - lo) * (i + .5 + r.uniform(-.32, .32)) / spec["缝"]
        wide = [5, 10, 3.5, 7][i % 4]
        off = np.abs(u - c)
        on = sweep & ~crown & (Y < ground + 3) & (depth > 10)
        beam[on & (off < wide)] = np.maximum(beam[on & (off < wide)], 1)
        beam[on & (off < wide * .5)] = 2
        k[on & (off < wide)] *= .86
        k[(np.abs(Y - ground) < 4) & (off < wide * 1.3)] = 0
    return k, beam


def starts(beam, x0, y0, seed):
    """光束里随便挑 48 个点，往上飘 9 像素还在光里的才要"""
    ok = beam > 0
    for d in (4, 9): ok[d:] &= beam[:-d] > 0
    ok[:9] = False
    for d in (-2, 2): ok &= np.roll(beam, d, 1) > 0
    ys, xs = np.nonzero(ok)
    if not len(xs): return []
    return [[int(xs[i] + x0), int(ys[i] + y0), int(beam[ys[i], xs[i]])] for i in np.random.default_rng(seed).choice(len(xs), min(48, len(xs)), False)]


def lights():
    motes = {}
    for block, spec in A["图"].items():
        x0, y0, w, h = spec["框"]
        Y, X = np.mgrid[y0:y0 + h, x0:x0 + w]
        glow = np.zeros((h, w))
        rough = noise(X, Y, 12, 33)
        lamps = [l for l in A["灯"] if l["块"] == block]
        emit = np.zeros((h, w), bool)
        if "火" in spec:
            im = np.array(Image.open(ROOT / f"art/areas/{block}/{spec['火']['层']}.png").convert("RGBA")).astype(int)
            bx, by = AT[block]
            im = im[y0 - by:y0 - by + h, x0 - bx:x0 - bx + w]
            fire = (im[..., 3] > 128) & (im[..., 0] > 215) & (im[..., 2] < 95) & (im[..., 0] - im[..., 2] > 140)
            emit |= fire
            lab, n = nd.label(nd.binary_dilation(fire, np.ones((5, 5))))
            for cy, cx in nd.center_of_mass(fire, lab, range(1, n + 1)): lamps.append({"在": [cx + x0, cy + y0], "远": spec["火"]["远"], "强": 1.0})
        for l in lamps:
            d = np.hypot(X - l["在"][0], (Y - l["在"][1]) * 1.12) / l["远"] + (rough - .5) * .08
            v = np.ceil(np.clip(1 - d, 0, 1) * 4) / 4 * l.get("强", 1.0)
            glow = np.maximum(glow, v)
            if "窗" in l: a, b, c, e = l["窗"]; emit |= (X >= a) & (X < c) & (Y >= b) & (Y < e)
        if "树" in spec: glow[Y > spec["树"]["地"] + 4] = 0                         # 不往土的剖面里照
        out, small = [], []
        for part in PARTS:
            P = A["时段"][part]
            k, beam = np.zeros((h, w)), np.zeros((h, w))
            if "树" in spec and P["斑"] > 0: k, beam = tree(dict(spec["树"], 块=block), spec["框"], X, Y, P["斜"], 21)
            for s in A["荫"]:
                if s["块"] != block or part not in s["段"]: continue
                m = Image.new("1", (w, h))
                ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in s["多边"]], fill=1)
                m = np.array(m)
                k = np.maximum(k, np.where(m, s["深"], 0))
            motes.setdefault(block, {})[part] = starts(beam, x0, y0, 5)
            small.append(np.clip(k[:h // 8 * 8, :w // 8 * 8], 0, 1).reshape(h // 8, 8, w // 8, 8).mean((1, 3)) * 255)
            red = np.clip(NEUTRAL + np.round(k * 127), 0, 255)
            out.append(np.dstack([red, np.where(emit, 255, np.round(glow * 200)), beam * 100]))
        save(np.vstack(out), f"light_{block}.png")
        save(np.vstack(small), f"shade_{block}.png")
        print(f"light_{block}.png", w, h * 4)
    (OUT / "motes.json").write_text(json.dumps(motes, separators=(",", ":")))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    tiles(); puffs(); skies(); lights()
