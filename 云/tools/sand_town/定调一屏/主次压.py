"""分层压：把一张透明底的图里头合成几大块，细节只留一点点。规矩见 art/sand_town/定调一屏/主次.md，参数表见 主次/说明.md。
压(图, 合, 块, 拢, 留, 顶, 底, 亮, 彩, 杂, 往, 掺, 不低于)   图是 RGBA 的 numpy 数组，透明的地方不碰，返回新的。
  合  合成大块时看多远（像素）。越大，块越大      块  合成几档明暗（0 = 不分档）
  拢  几大块之间的差留多少（1 = 不动，0 = 一整块）  留  块里头的细节（砖缝、裂纹、窗洞）留多少
  顶 / 底  细节最多比底色亮、暗多少（OKLab 的 L）。顶 就是管亮边的：.02 等于没有亮边
  亮  整张加减多少 L      彩  彩度乘多少      杂  里头颜色的花样留多少
  往, 掺  往哪个颜色掺多少（远的往天色退）        不低于  最暗到哪（L），暗处顺着往上收，不是一刀切"""
import numpy as np
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
def lab(rgb): c = np.asarray(rgb, float) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); return np.cbrt(c @ M1.T) @ M2.T
def rgb(l): c = ((l @ np.linalg.inv(M2).T) ** 3) @ np.linalg.inv(M1).T; c = np.clip(c, 0, 1); return np.round(np.clip(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055), 0, 1) * 255).astype(np.uint8)
def 糊(v, m, r):
    """只在 m 里头平均，不把透明的地方算进去。横竖各两遍方框。"""
    r = int(r); a, b = np.where(m, v, 0.).astype(float), m.astype(float)
    def box(z, ax): z = np.moveaxis(z, ax, 0); p = np.concatenate([np.zeros((1,) + z.shape[1:]), np.cumsum(z, 0)]); n = len(z); i = np.arange(n); return np.moveaxis(p[np.minimum(i + r + 1, n)] - p[np.maximum(i - r, 0)], 0, ax)
    for _ in range(2): a, b = box(box(a, 0), 1), box(box(b, 0), 1)
    return a / np.maximum(b, 1e-9)
def 大块(L, m, 合, 块):
    """L 糊开再分成几档：一档一个平均数，边是硬的。"""
    if 块 == 0: return np.where(m, 糊(L, m, 合), 0)      # 不分档，跟着原来的深浅走（地面用）
    if 块 == 1 or 合 <= 0: return np.where(m, np.median(L[m]), 0)
    g = 糊(L, m, 合); q = np.quantile(g[m], np.linspace(0, 1, 块 + 1)[1:-1]); k = np.digitize(g, q); out = np.zeros_like(L)
    for i in range(块): z = m & (k == i); out[z] = np.median(L[z]) if z.any() else 0
    return out
def 压(a, 合=12, 块=3, 拢=.7, 留=.35, 顶=.05, 底=.08, 亮=0., 彩=1., 杂=.6, 往=None, 掺=0., 不低于=0., 只=None):
    o = np.array(a); m = o[..., 3] > 0; m = m if 只 is None else m & 只
    if not m.any(): return o
    z = lab(o[..., :3]); L = z[..., 0]; b = 大块(L, m, 合, 块); mid = np.median(L[m]); base = mid + 拢 * (b - mid)
    N = base + np.clip(留 * (L - b), -底, 顶) + 亮; ab = z[..., 1:]; am = np.median(ab[m], 0); AB = (am + 杂 * (ab - am)) * 彩
    if 不低于: N = np.where(N < 不低于 + .06, 不低于 + .06 * np.exp((N - 不低于 - .06) / .06), N)
    n = np.concatenate([N[..., None], AB], -1)
    if 往 is not None and 掺: n = n * (1 - 掺) + lab(np.array(往, float).reshape(1, 1, 3)) * 掺
    n[..., 0] = np.round(n[..., 0] * 80) / 80; o[m, :3] = rgb(n)[m]; return o      # L 收成八十分之一一档，颜色不会糊成渐变
