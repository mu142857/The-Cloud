"""土坑和后头两张坡（坡/后二、后一）傍晚的另一张图：分冷暖。背光面红褐、李子色，朝太阳的坡沿一道暖亮，越往坑底越暗。
颜色直接画成最后看见的（叠上去的这张 dusk 写 [1, 1, 1]，底下那张的 dusk 不动，早上还要用），中午那张不动，傍晚按几成叠上去。
python3 -B 土坑傍晚.py   → art/sand_town/傍晚走一遍/后二_晚.png、后一_晚.png、坑底_晚.png 和 土坑.json（接进 sand_jing.json 的 wide 用）"""
import json; import numpy as np; from pathlib import Path; from PIL import Image; from scipy.ndimage import gaussian_filter as G, zoom, label, binary_closing
根 = Path(__file__).resolve().parents[4]; 坡 = 根 / '云/planets/art/jing/新/坡'; O = 根 / '云/art/sand_town/傍晚走一遍'
阶 = np.array([0, .12, .26, .40, .54, .66, .78, .90, 1.])
后一色 = np.array([(30, 11, 13), (44, 16, 18), (62, 24, 25), (82, 34, 32), (106, 48, 40), (146, 72, 48), (192, 104, 58), (232, 152, 82), (250, 192, 118)], float)
后二色 = np.array([(58, 23, 26), (74, 31, 33), (93, 41, 39), (114, 53, 46), (136, 67, 53), (166, 88, 62), (204, 118, 70), (236, 160, 90), (250, 196, 124)], float)
def 噪(h, w, 高, 宽, 种):
    r = np.random.default_rng(种).random((h // 高 + 3, w // 宽 + 3)); z = zoom(r, (高, 宽), order=1)[:h, :w]; return (z - z.mean()) / z.std()
def 上色(s, 色, 种):
    """一档一档的色块，档和档之间照横着的笔触咬进去，不糊"""
    h, w = s.shape; n = 22; q = np.clip(np.floor(s * n + .5 + .55 * 噪(h, w, 2, 7, 种) + .35 * 噪(h, w, 1, 3, 种 + 1)) / n, 0, 1); return np.stack([np.interp(q, 阶, 色[:, i]) for i in range(3)], -1)
def 底子(a):
    A = a[..., 3] > 0; h, w = A.shape; Y = np.arange(h)[:, None]; L = a[..., :3].astype(float) @ [.3, .59, .11]
    m = G(A * 1., 9); 细 = np.where(A, L - G(L * A, 9) / np.maximum(m, .01), 0); 顶 = np.where(A.any(0), A.argmax(0), h); return A, L, 细 / 22, 顶, Y - 顶[None]
def 沿(A, D, 种, 宽):
    """坡沿的暖亮：最外一两格最亮，往里一小条次亮，宽窄跟着地形走，有的地方断掉"""
    h, w = A.shape; k = np.interp(np.arange(w), np.arange(0, w + 13, 13), np.random.default_rng(种).random(len(np.arange(0, w + 13, 13)))); 里 = 宽 * (.35 + 1.1 * k)[None]; return D < 1.5, (D < 里) & (D >= 1.5), np.clip(1 - D / (里 * 3.2), 0, 1)
def 强(w, 种):
    """亮边一段强一段弱"""
    r = np.random.default_rng(种).random(w // 23 + 3); return np.clip(np.interp(np.arange(w), np.arange(len(r)) * 23, r) * 1.6 - .5, -.6, 1)[None]
def 收(a, rgb, 混, 亮):
    """留一点原来瓦片、陶罐自己的色相"""
    c = a[..., :3].astype(float); g = c.mean(-1, keepdims=True) + 1; 偏 = c / g; 偏 = 偏 / np.maximum(偏[a[..., 3] > 0].mean(0), .01); o = a.copy(); o[..., :3] = np.clip(rgb * (1 + np.where(亮, .12, 混)[..., None] * (偏 - 1)), 0, 255).round(); return o
def 连(m, 斜, 长, 少):
    """把一粒一粒的亮点顺着一个方向接成段：斜 = 横走一格往下几格，长 = 隔几格以内算连着，少 = 不到这么宽的不要"""
    k = np.zeros((长 * 2 + 1,) * 2, bool); i = np.arange(-(长 // 2), 长 // 2 + 1); k[长 + np.round(i * 斜).astype(int), 长 + i] = True
    m = np.pad(m, 长 * 2); m = binary_closing(m, k)[长 * 2:-长 * 2, 长 * 2:-长 * 2]; b, n = label(m, np.ones((3, 3))); o = np.zeros_like(m)
    for j in range(1, n + 1):
        x = np.nonzero(b == j)[1]
        if x.max() - x.min() + 1 >= 少: o |= b == j
    return o
砖带 = [(506, 119, 553, 93, 7, .62), (511, 131, 546, 110, 5, .56), (508, 141, 527, 130, 4, .52), (588, 104, 622, 138, 8, .53), (634, 148, 662, 176, 6, .50)]
def 后二():
    a = np.array(Image.open(坡 / '后二.png').convert('RGBA')); A, L, 细, 顶, D = 底子(a); h, w = A.shape; Y, X = np.mgrid[:h, :w]
    矮 = A[64:, 563:586]; D[:, 563:586] = np.arange(h)[:, None] - (64 + 矮.argmax(0))[None]          # 旗子底下那截坡顶：不从旗子算起，从坡沿算起
    s = .43 + .16 * np.clip(细, -1.4, 1.6) - .17 * np.clip(D / 190, 0, 1) - .10 * np.clip((Y - 150) / 150, 0, 1)
    堆 = (X > 485) & (X < 762) & (D >= 0) & (Y < np.interp(X, [485, 510, 560, 620, 700, 762], [120, 160, 205, 226, 240, 236]))
    脊 = np.interp(Y, [60, 120, 165, 215, 240], [566, 566, 562, 625, 640]) + 2.6 * 噪(h, w, 5, 9, 72)[:, :1] + 1.6 * 噪(h, w, 2, 9, 73)[:, :1]; 左 = 堆 & (X < 脊); 右 = 堆 & ~左
    s += np.where(左, .03, 0) + np.where(右, -.07, 0)
    # 砖堆：背光那面沉下去，砖头一块块还是原来的棱角，只把明暗压到六成、最亮的削平，不再一粒一粒地闪。
    # 光只落成几条连着的亮带，顺着堆势走：带 = [起 x, 起 y, 到 x, 到 y, 厚, 亮]，带里的砖一起亮，砖缝还是暗的
    s += np.where(堆, -.16 * np.clip(细, -1.4, 1.6) + .125 * np.clip(细, -1.4, .75), 0); 亮带 = np.zeros((h, w)); 边 = 噪(h, w, 2, 6, 71)
    for x0, y0, x1, y1, 厚, 亮 in 砖带:
        u = (X - x0) / (x1 - x0); 中 = y0 + (y1 - y0) * u - 2.5 * np.sin(np.pi * u) + .8 * 边; 半 = 厚 / 2 * np.clip(np.sin(np.pi * np.clip(u, 0, 1)), 0, 1) ** .4; 在 = (u >= 0) & (u <= 1) & (abs(Y - 中) <= 半); 亮带 = np.where(在, np.maximum(亮带, 亮), 亮带)
    s = np.where((亮带 > 0) & 堆 & (D > 3), np.maximum(s, 亮带 + .09 * np.clip(细, -1.6, .8)), s)
    楼 = (X > 346) & (X < 474) & (Y < 93); s += np.where(楼, -.05, 0); 门 = (X > 397) & (X < 426) & (Y > 49) & (Y < 91) & (L < 95); s = np.where(门, .02, s)
    外, 里, 晕 = 沿(A, D, 31, 7); 旗 = (X > 563) & (X < 586) & (Y < 64); 晕 = np.where(楼, 晕 * .5, 晕); s = s + .16 * 晕
    s = np.where(里 & ~旗 & ~(楼 & (D > 3)), np.maximum(s, .74 + .06 * np.clip(细, -1, 1)), s); s = np.where(外 & ~旗, .88 + .12 * 强(w, 61), s)
    台 = A & (np.roll(L, 1, 0) < L - 4) & (np.roll(L, -3, 0) < L - 10) & ~堆 & ~楼 & (D > 6); 台 = (连(台, .25, 11, 18) | 连(台, 0, 7, 18)) & A; s = np.where(台, np.maximum(s, .68), s)      # 坎子朝天那一线
    return 收(a, 上色(np.clip(s, 0, 1), 后二色, 41), .55, (外 | 里) & ~旗)
def 后一():
    a = np.array(Image.open(坡 / '后一.png').convert('RGBA')); A, L, 细, 顶, D = 底子(a); h, w = A.shape; Y, X = np.mgrid[:h, :w]
    s = .30 + .17 * np.clip(细, -1.4, 1.8) - .20 * np.clip(D / 110, 0, 1); 架 = (X > 640) & (X < 706) & (Y > 122) & (Y < 219) | (X > 818) & (X < 836) & (Y < 205); 缸 = (X > 354) & (X < 450) & (Y > 48) & (Y < 98); 罐 = (X > 510) & (X < 580) & (Y > 138) & (Y < 202)
    s += np.where(缸, .06, 0) + np.where(罐, .02, 0); s = np.where(缸 & (L < 48), .02, s)
    外, 里, 晕 = 沿(A, D, 32, 6); 物 = 架 | 缸 | 罐; s = s + .20 * np.where(物, 晕 * .7, 晕); s = np.where(里 & ~架, np.maximum(s, np.where(物, .62, .74) + .06 * np.clip(细, -1, 1)), s); s = np.where(外 & ~架, .86 + .14 * 强(w, 62), s)
    左亮 = 架 & A & ~np.roll(A, 1, 1); s = np.where(架, np.where(左亮, .72, .14), s)
    return 收(a, 上色(np.clip(s, 0, 1), 后一色, 43), .5, 外 | 里)
def 坑底():
    """土坑后墙（sand_tukeng/cliff）：太阳照不进去。上沿还有一点暖，往下转成李子色，坑底最暗。左边老窑的屋子有灯，不动。画的是乘傍晚颜色之前的"""
    a = np.array(Image.open(根 / '云/planets/art/newlook/areas/sand_tukeng/cliff.png').convert('RGBA')); h, w = a.shape[:2]; Y, X = np.mgrid[:h, :w]; c = a[..., :3].astype(float); g = (c @ [.3, .59, .11])[..., None]
    左 = np.interp(np.arange(h), [170, 172, 270, 276, 300, 398, 420, 470, 510, 560], [12, 14, 68, 134, 140, 200, 250, 280, 308, 320])[:, None]; 坑 = (a[..., 3] > 0) & (X >= 左) & (Y >= 176)
    d = np.clip((Y - 176) / 300 + .035 * 噪(h, w, 3, 26, 51) + .02 * 噪(h, w, 2, 8, 52), 0, 1); d = np.floor(d * 12) / 12; k = np.interp(d, [0, .08, .25, .55, 1], [.92, .78, .66, .54, .44])[..., None]; 紫 = np.interp(d, [0, .1, .4], [0, .40, .78])[..., None]
    o = np.zeros_like(a); 李 = g * [1.50, .72, .76]; o[..., :3] = np.clip((c * (1 - 紫) + 李 * 紫) * k, 0, 255).round(); o[..., 3] = 坑 * 255; o[~坑] = 0; return o
if __name__ == '__main__':
    for n, f in (('后二', 后二), ('后一', 后一), ('坑底', 坑底)): Image.fromarray(f()).save(O / f'{n}_晚.png')
    W = {w['pic'].split('/jing/')[1]: w for w in json.loads((根 / '云/planets/data/maps/sand_jing.json').read_text())['wide']}      # 要加进 wide 的三条：[跟在哪张后面, 整条]
    单 = [[n, {**W[f'新/坡/{n}.png'], 'layer': f'{n}_晚', 'pic': f'res://planets/art/jing/新/晚/坡_{n}.png', 'dusk': [1, 1, 1], 'eve': True}] for n in ('后二', '后一')] + [['后一', {'layer': '坑底_晚', 'pic': 'res://planets/art/jing/新/晚/坡_坑底.png', 'at': [3100, 220], 'size': [940, 560], 'over': ['cliff', 1], 'look': 'new', 'eve': True}]]
    (O / '土坑.json').write_text(json.dumps(单, ensure_ascii=False, indent=1))
