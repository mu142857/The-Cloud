"""大秤和它一家子（飞碟、小耳朵、滑子……）共用的：黑漆旧铁的颜色、逆光怎么打。形体用 前景/笔.py 的板子堆高低，这里只管材料和光。"""
import sys, math; from pathlib import Path
sys.dont_write_bytecode = True; TT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(TT / '前景')]
import numpy as np; from PIL import Image
import 笔; from 笔 import F, MATS, spline, noise, line1, shift, lch, 木, 陶, 酒, 席, 石, 土, 绳, 布米, 黑洞, _blur
from 底子 import clean
CLOUD = TT.parents[1]; OUT = CLOUD / 'art/sand_town/大秤'; STEAM = CLOUD.parent / 'cloud_steam'
def ramp9(stops, n=9): s = np.array(stops, float); t = np.linspace(0, len(s) - 1, n); i = np.clip(t.astype(int), 0, len(s) - 2); f = (t - i)[:, None]; return np.array([lch(*q) for q in s[i] * (1 - f) + s[i + 1] * f]).reshape(n, 3)
漆, 黄铜, 锈铁, 白铁 = (np.zeros((7, 3)) + k for k in range(4)); MATS += [漆, 黄铜, 锈铁, 白铁]
R = {id(漆): ramp9([(.196, .020, 18), (.226, .023, 20), (.262, .026, 24), (.310, .030, 28), (.375, .036, 36), (.470, .050, 48)]),      # 黑漆：不是死黑，最暗也是暖褐
     id(黄铜): ramp9([(.215, .034, 34), (.300, .052, 46), (.400, .070, 58), (.520, .086, 68), (.680, .094, 76)]),
     id(锈铁): ramp9([(.205, .042, 22), (.265, .062, 28), (.335, .080, 34), (.415, .092, 42), (.510, .092, 50)]),
     id(白铁): ramp9([(.225, .024, 22), (.300, .030, 28), (.390, .036, 36), (.495, .044, 48), (.620, .056, 60)]),      # 没上漆、磨亮的铁：秤盘、秤砣的棱
     id(布米): ramp9([(.250, .042, 24), (.340, .056, 30), (.440, .068, 40), (.560, .076, 52), (.690, .078, 62)]),
     id(席): ramp9([(.215, .040, 22), (.300, .055, 30), (.390, .068, 42), (.490, .078, 52), (.600, .084, 60)]),
     id(绳): ramp9([(.225, .040, 26), (.320, .054, 34), (.420, .066, 44), (.520, .076, 54), (.630, .082, 62)]),
     id(木): ramp9([(.200, .042, 20), (.265, .054, 26), (.340, .066, 32), (.420, .076, 38), (.510, .084, 46)]),
     id(土): ramp9([(.260, .046, 24), (.370, .062, 32), (.500, .076, 44), (.640, .082, 56), (.780, .074, 68)]),
     id(陶): ramp9([(.215, .050, 18), (.300, .078, 26), (.395, .100, 32), (.490, .108, 40), (.590, .100, 50)]),
     id(酒): ramp9([(.200, .055, 12), (.265, .084, 14), (.330, .106, 18), (.400, .117, 24), (.485, .114, 30)]),
     id(石): ramp9([(.240, .036, 24), (.330, .046, 30), (.430, .054, 38), (.540, .058, 48), (.650, .058, 58)]),
     id(黑洞): ramp9([(.165, .022, 16), (.180, .025, 18), (.200, .030, 22)])}
暖 = {id(漆): ramp9([(.205, .034, 20), (.245, .046, 24), (.295, .058, 28), (.350, .070, 34), (.420, .078, 40)])}      # 地上反上来的暖光照着的那一面
亮边 = [np.array(c, np.uint8) for c in ((236, 178, 116), (206, 142, 92), (160, 104, 72))]
def 照(s, 光=(.50, -.80, .20), 底=.10, 亮=.66, 天=.20, 面=.15, 反=.30, 边=1., 沉=0., 档=9, 细=()):
    """逆光：太阳在右后上方。朝上朝右的面吃光，正面靠天光，朝下的面吃地上反上来的暖光，凹处沉下去；最外头朝太阳的边断断续续一条亮。"""
    噪 = getattr(s, '噪', None); 噪 = 造噪(s) if 噪 is None else 噪
    m = s.M >= 0; H = np.where(m, s.Z, s.Z[m].min() - 5); p = np.pad(H, 1, 'edge'); gx, gy = np.clip((p[1:-1, 2:] - p[1:-1, :-2]) / 2, -3, 3), np.clip((p[2:, 1:-1] - p[:-2, 1:-1]) / 2, -3, 3); n = np.sqrt(1 + gx * gx + gy * gy)
    nx, ny, nz = -gx / n, -gy / n, 1 / n; l = np.array(光) / np.linalg.norm(光); d = np.clip(nx * l[0] + ny * l[1] + nz * l[2], 0, 1); up = np.clip(-ny, 0, 1); lo = np.clip(ny * .92 + nz * .22 - nx * .1, 0, 1)
    f = np.where(m, s.Z, s.Z[m].min()); ao = np.clip((_blur(f, 3) - f) / 5, 0, 1) * .15 + np.clip((_blur(f, 9) - f) / 12, 0, 1) * .12
    v0 = 底 + 亮 * d ** 1.35 + 天 * up + 面 * nz ** 2 - ao; b = 反 * lo ** 1.2 * np.clip(.35 + s.Y / 252, .4, 1); v = v0 + b + s.T + .045 * 噪[0] - 沉 * np.clip(s.Y / 252 - .4, 0, 1)
    i = np.clip(np.floor(v * 档), 0, 档 - 1).astype(int); 铁 = m & np.isin(s.M, [MATS_(漆)]) ; 平 = _blur(铁 * 1., 1) > .99; i = np.where(平, clean(np.where(m, i, 0), 1, m, 4), i); i = np.where(m, 并(i, m), 0); 热 = (b > .10) & (b > (v0 - 底) * .8); 热 = _blur(热 * 1., 1) > .5
    o = np.zeros((s.h, s.w, 4), np.uint8)
    for j, q in enumerate(MATS):
        w = m & (s.M == j)
        if not w.any(): continue
        r = R.get(id(q)); r = np.repeat(q, 2, 0)[:9] if r is None else r; r = np.asarray(r); o[w, :3] = r[i[w]]
        if id(q) in 暖: k = w & 热; o[k, :3] = 暖[id(q)][i[k]]
    o[m, 3] = 255; Hh = np.where(m, s.Z, -60)
    if 边:
        跳 = Hh - shift(Hh, 0, 1, -60); 顶 = m & ((跳 > 7)); 侧 = m & (Hh - shift(Hh, -1 if 光[0] > 0 else 1, 0, -60) > 9); 外顶 = m & ~shift(m, 0, 1, False); 外侧 = m & ~shift(m, -1 if 光[0] > 0 else 1, 0, False)
        k = 噪[1] * s.E * 边; a = (外顶 & (k > .34)) | (外侧 & (k > .50)); c = ((顶 & ~外顶) & (k > .50)) | ((侧 & ~外侧) & (k > .66)); a = 长(a); c = 长(c)
        t = 噪[2]; o[c, :3] = 亮边[2]; o[a, :3] = 亮边[1]; o[a & 外顶 & (t > .42), :3] = 亮边[0]; 细绳 = np.isin(s.M, [MATS_(绳), MATS_(席)]); o[(a | c) & 细绳, :3] = 亮边[2]; o[a & 细绳 & 外顶 & (t > .42), :3] = 亮边[1]
    return o
造噪 = lambda s: np.stack([s.nz(22, 13, 77), noise(s.w, s.h, 15, 9, s.seed + 5), noise(s.w, s.h, 9, 7, s.seed + 8)])      # 花纹跟着东西走，转起来不会闪
# ---- 动起来用的大一圈的画布：左边多 60，上边多 30（局部坐标还是 5930,150 起）
左, 上, 宽, 高 = 60, 30, 310, 284
def _取(角, 心, 移, 整=True):
    """大画布上每一格对着原来那张板的哪一格。角：度，正的 = 顺时针。"""
    y, x = np.mgrid[0:高, 0:宽] + .5; x = x - 左 - 心[0] - 移[0]; y = y - 上 - 心[1] - 移[1]; a = math.radians(角); c, k = math.cos(a), math.sin(a); u, v = x * c + y * k + 心[0], -x * k + y * c + 心[1]; return (np.floor(u).astype(int), np.floor(v).astype(int)) if 整 else (u, v)
def 转(s, 角=0., 心=(0, 0), 移=(0, 0)):
    """把一张板连高低带材料一起转过去，转完再打光：受光的面会跟着变，不是转一张画好的图。
    高低和深浅在同一块面里是匀着取的（隔着台阶不混），不然斜着的面会冒出一排条纹。"""
    U, V = _取(角, 心, 移, False); u, v = np.floor(U).astype(int), np.floor(V).astype(int); 在 = (u >= 0) & (u < s.w) & (v >= 0) & (v < s.h); u, v = np.clip(u, 0, s.w - 1), np.clip(v, 0, s.h - 1); o = object.__new__(F); o.k = 1.; o.up = 上; o.w, o.h, o.seed, o.n = 宽, 高, s.seed, 0; o.Y, o.X = np.mgrid[0:高, 0:宽] + .5; o.X -= 左; o.Y -= 上
    Z0, T0, M0 = s.Z[v, u], s.T[v, u], s.M[v, u]; z, t = Z0, T0
    if 角 % 90:
        a0, b0 = np.floor(U - .5).astype(int), np.floor(V - .5).astype(int); fa, fb = U - .5 - a0, V - .5 - b0; z = t = w = 0
        for da in (0, 1):
            for db in (0, 1): a, b = np.clip(a0 + da, 0, s.w - 1), np.clip(b0 + db, 0, s.h - 1); q = (fa if da else 1 - fa) * (fb if db else 1 - fb) * ((s.M[b, a] >= 0) & (np.abs(s.Z[b, a] - Z0) < 1.8)) + 1e-9; z = z + q * np.where(np.abs(s.Z[b, a] - Z0) < 1.8, s.Z[b, a], Z0); t = t + q * np.where(np.abs(s.Z[b, a] - Z0) < 1.8, s.T[b, a], T0); w = w + q
        z, t = z / w, t / w; z = np.where(M0 >= 0, z, Z0); k = (M0 >= 0) & 在; g = lambda q: _blur(np.where(k, q, 0), 1) / np.maximum(_blur(k * 1., 1), 1e-6); zz = g(z); z = np.where(k & (np.abs(zz - z) < .7), zz, z)
    o.Z = np.where(在, z, -99.); o.M = np.where(在, M0, -1); o.T = np.where(在, t, 0); o.E = np.where(在, s.E[v, u], 1); o.噪 = 造噪(s)[:, v, u]; return o
def 转图(a, 角=0., 心=(0, 0), 移=(0, 0)):
    a = np.asarray(a); u, v = _取(角, 心, 移); 在 = (u >= 0) & (u < a.shape[1]) & (v >= 0) & (v < a.shape[0]); o = a[np.clip(v, 0, a.shape[0] - 1), np.clip(u, 0, a.shape[1] - 1)].copy(); o[~在] = 0; return o
def 点(p, 角, 心, 移): a = math.radians(角); x, y = p[0] - 心[0], p[1] - 心[1]; return x * math.cos(a) - y * math.sin(a) + 心[0] + 移[0], x * math.sin(a) + y * math.cos(a) + 心[1] + 移[1]
MATS_ = lambda q: next(i for i, k in enumerate(MATS) if k is q)
def 长(t, n=3): c = np.pad(t * 1, 2); h, w = t.shape; return t & (sum(c[2 + j:2 + j + h, 2 + i:2 + i + w] for i in (-1, 0, 1) for j in (-1, 0, 1)) >= n)
def 并(i, m):
    for _ in range(2): p = np.pad(i, 1, 'edge'); N = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]); i = np.where(m & ((N == i).sum(0) == 0), np.round(np.sort(N, 0)[1:3].mean(0)).astype(int), i)
    return i
def 掉漆(s, m, 多=.5, seed=0):
    """棱上、缝边上的漆先掉：露出锈。凸起来的地方多，凹进去的地方少。"""
    凸 = s.Z - _blur(np.where(s.M >= 0, s.Z, s.Z.max() * 0 - 5), 2); q = m & (s.nz(7, 5, 60 + seed) + .10 * np.clip(凸, -2, 3) > .50 - .30 * 多); q = _blur(q * 1., 1) > .45; q &= m; s.put(q, s.Z - .5 * 0, 锈铁, .02); return q
def 锈水(s, m, x, y, 长_, seed=0):                        # 铆钉、缝底下淌下来的一道锈
    s.tint(m & (np.abs(s.X - x - .6 * np.sin(s.Y * .3 + seed)) < .8) & (s.Y > y) & (s.Y < y + 长_), .05)
def 铆(s, x, y, z=None, r=1.15, t=.10):
    q = np.hypot(s.X - x, s.Y - y) < r; q &= s.M >= 0
    if q.any(): s.Z[q] += 1.6; s.T[q] += t; k = shift(q, 0, 1, False) & ~q & (s.M >= 0); s.T[k] -= .10
