"""光柱图的接头：只补头和边，不动光柱自己的颜色、宽窄、落点。sun_bake.py 和 jing_make.py 都从 open_() 拿图，两边一样。
原图是 sand-land 出的（云/art/sand_town/逆光/…/光柱.png），不改它；原图重出了（md5 对不上）就不补，照原图用，并说一声。
  两架梯子的井（镇10、36、37）  光从井筒里斜着出来，原来碰到洞顶就横着宽出去一截。现在右边从井筒的右下角一条直线拉到地上
  通风井（镇39）                光顶原来平着断在拱顶底下。现在从井口一条直线下来，井筒里往上再亮一截，一档一档暗掉
  河沟的石阶（镇33）            石阶右边那块三角光不知道哪来的，去掉
  土坑西头（镇42）              光原来到洞顶就断了，上面是一条晒白的土。土压暗了，光从地面的口子一直接下来；横跨两块，两边都补
  灯（镇38）                    三个硬圆圈换成五档、边上毛一点的"""
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image

LIT = Path(__file__).resolve().parents[2] / "云/art/sand_town/逆光"
MD5 = {"槐树下": "e8bf3dfcc787ca3139c6e526ea510f1b", "陶瓦镇/sand_yaopo": "6af4bd2aa9bc10ab13d0f236d92809e9", "陶瓦镇/sand_tukeng": "5084d0c3cab62a0e0d9d9c2de8f3821b", "陶瓦镇/sand_zhenxi": "3086cf3c56f2495e36952da23df59b81"}
GRAIN = (100, 84, 56)                                    # 钉死的灰点
LOW, HIGH = (46, 34, 19), (86, 64, 35)                   # 光柱的边、正中


def span(a, y):
    x = np.flatnonzero(a[y, :, 3] > 0); return (x[0], x[-1]) if len(x) else None


def refan(a, rows, left, right, x0, x1):
    """rows 里每一行，把 [x0, x1) 里那段光横着重新摆：左边落在 left(y)，右边落在 right(y)。档次照原来的比例走"""
    for y in rows:
        row = a[y, x0:x1].copy(); g = (row[:, :3] == GRAIN).all(1); s = np.flatnonzero(row[:, 3] > 0)
        if not len(s): continue
        for i in np.flatnonzero(g): row[i] = row[max(i - 1, s[0])] if i > s[0] else row[min(i + 1, s[-1])]          # 灰点先抹掉，摆完再点回去
        l, r = int(round(left(y))), int(round(right(y))); a[y, x0:x1] = 0; n = r - l + 1
        a[y, l:r + 1] = row[s[0] + np.minimum(((np.arange(n) + .5) * (s[-1] - s[0] + 1) / n).astype(int), s[-1] - s[0])]
        for i in np.flatnonzero(g): j = l + int((i - s[0]) * n / (s[-1] - s[0] + 1)); n * 2 > s[-1] - s[0] and a.__setitem__((y, min(max(j, l), r)), (*GRAIN, 255))


def line(y0, v0, y1, v1): return lambda y: v0 + (v1 - v0) * (y - y0) / (y1 - y0)


def wells(a, lx, ly):
    for x0, x1, corner, top, foot in ((800, 930, 842, 425, 494), (1300, 1430, 1342, 430, 492)):      # 井筒右下角 (corner, top)，foot = 地上那滩光从哪一行开始
        x0, x1 = x0 - lx, x1 - lx; y0, y1 = top - ly, foot - ly; l0, _ = span(a[:, x0:x1], y0); l1, r1 = span(a[:, x0:x1], y1)
        refan(a, range(y0, y1), line(y0, x0 + l0, y1, x0 + l1), line(y0, corner - lx, y1, x0 + r1), x0, x1)


def vent(a, lx, ly):
    x0, x1, y0, y1, wall = 2005 - lx, 2130 - lx, 492 - ly, 594 - ly, (2022 - lx, 2042 - lx); l1, r1 = span(a[:, x0:x1], y1); old = 540 - ly
    a[y0:516 - ly, x0:x1] = a[old, x0:x1]                # 拱顶到原来断头那几行先铺上同样的光，再一起摆
    for y in range(516 - ly, old): a[y, x0:x1] = a[old, x0:x1]
    refan(a, range(y0, y1), line(y0, wall[0], y1, x0 + l1), line(y0, wall[1], y1, x0 + r1), x0, x1)
    rng = np.random.default_rng(39)
    for x in range(wall[0], wall[1] + 1):                # 井筒里往上：三档，边毛一点
        j = int(rng.integers(0, 4)) if x % 3 == 0 or x == wall[0] else j
        for h, c in ((66 + j, .3), (44 - j, .6), (22 + j, 1.)): a[y0 - h:y0, x] = (*(int(round(v * c)) for v in LOW), 255)


def slope(a, lx, ly):                                    # 照 y 512 那一行的样子往上推：每往上 1 往左 .52，左 2 格边、13 格正中、9 格边
    side, mid = (34, 25, 14), (58, 42, 23); rng = np.random.default_rng(42); W = a.shape[1]
    for y in range(408, 512):
        l = int(round(3117 - (512 - y) * .52)); row = {x: mid if 2 <= x - l < 15 else side for x in range(max(l, 3066), l + 25)}
        if rng.random() < .16: row[l + 2 + int(rng.integers(0, 18))] = GRAIN
        for x, c in row.items():
            if 0 <= x - lx < W: a[y - ly, x - lx] = (*c, 255)


def lamps(a, lx, ly, at):
    H, W = a.shape[:2]; Y, X = np.mgrid[0:H, 0:W]; rng = np.random.default_rng(38); rag = rng.random((H // 2 + 1, W // 3 + 1)).repeat(2, 0).repeat(3, 1)[:H, :W] - .5
    for x, y in at:
        d = np.hypot(X - (x - lx), Y - (y - ly)); m = (d < 33) & (a[..., 3] > 0); k = np.clip(np.exp(-(d / 15.) ** 2) + .10 * rag * (d > 5), 0, 1); k = np.floor(k * 5 + .5) / 5
        a[m, :3] = np.round(np.array((94, 67, 34)) * k[m][:, None]).astype(int); a[m & (k <= 0)] = 0


FIX = {"槐树下": (wells, 0, 0), "陶瓦镇/sand_yaopo": (lambda a, x, y: (vent(a, x, y), lamps(a, x, y, LAMPS), slope(a, x, y)), 1440, -270), "陶瓦镇/sand_tukeng": (slope, 3100, 220), "陶瓦镇/sand_zhenxi": (lambda a, x, y: a.fill(0), -1960, 0)}
LAMPS = ((1671, 540), (2361, 586), (2716, 601))         # 三盏灯的火苗


def open_(f):
    f = Path(f).resolve(); im = Image.open(f).convert("RGBA"); k = next((k for k in FIX if f == LIT / k / "光柱.png"), None)
    if k is None: return im
    if hashlib.md5(f.read_bytes()).hexdigest() != MD5[k]: print(f"光柱：{k} 的原图换过了，接头没补，照原图用（tools/sun_beams.py）"); return im
    a = np.array(im); fix, x, y = FIX[k]; fix(a, x, y); return Image.fromarray(a)
