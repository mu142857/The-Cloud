"""土坑和后头两张坡（坡/后二、后一）傍晚的另一张图：分冷暖。背光面红褐、李子色，朝太阳的坡沿一道暖亮，越往坑底越暗。
颜色直接画成最后看见的（接的时候这两层的 dusk 写 [1, 1, 1]），中午那张不动，傍晚按几成叠上去。
python3 -B 土坑傍晚.py   → art/sand_town/傍晚走一遍/后二_晚.png、后一_晚.png"""
import numpy as np; from pathlib import Path; from PIL import Image; from scipy.ndimage import gaussian_filter as G, zoom, minimum_filter1d
根 = Path(__file__).resolve().parents[4]; 坡 = 根 / 'cloud_steam/art/jing/新/坡'; O = 根 / '云/art/sand_town/傍晚走一遍'
阶 = np.array([0, .12, .26, .40, .54, .66, .78, .90, 1.])
后一色 = np.array([(34, 13, 17), (50, 20, 25), (70, 29, 34), (92, 41, 44), (118, 56, 52), (152, 76, 56), (198, 110, 64), (240, 166, 94), (255, 206, 136)], float)
后二色 = np.array([(66, 29, 37), (82, 37, 44), (102, 48, 54), (122, 61, 64), (142, 75, 72), (170, 93, 74), (208, 124, 78), (242, 172, 102), (255, 210, 142)], float)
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
def 收(a, rgb, 混, 种):
    """留一点原来瓦片、陶罐自己的色相"""
    c = a[..., :3].astype(float); g = c.mean(-1, keepdims=True) + 1; 偏 = c / g; 偏 = 偏 / np.maximum(偏[a[..., 3] > 0].mean(0), .01); o = a.copy(); o[..., :3] = np.clip(rgb * (1 + 混 * (偏 - 1)), 0, 255).round(); return o
def 后二():
    a = np.array(Image.open(坡 / '后二.png').convert('RGBA')); A, L, 细, 顶, D = 底子(a); h, w = A.shape; Y, X = np.mgrid[:h, :w]
    s = .43 + .16 * np.clip(细, -1.4, 1.6) - .17 * np.clip(D / 190, 0, 1) - .10 * np.clip((Y - 150) / 150, 0, 1)
    堆 = (X > 485) & (Y > np.interp(X, [485, 500, 545, 620, 700, 760], [96, 128, 170, 212, 236, 236]) - 70) & (X < 762) & (D >= 0) & (Y < np.interp(X, [485, 510, 560, 620, 700, 762], [120, 160, 205, 226, 240, 236]))
    脊 = np.interp(Y, [60, 120, 165, 215, 240], [566, 566, 562, 625, 640]); 左 = 堆 & (X < 脊); 右 = 堆 & ~左
    s += np.where(左, .03, 0) + np.where(右, -.07, 0) + np.where(堆, .55 * np.exp(-np.clip(D, 0, 99) / 20) * np.clip(细, 0, 1.3), 0)      # 砖堆：背光那面沉下去，只有靠脊的几层砖头接着光
    楼 = (X > 346) & (X < 474) & (Y < 93); s += np.where(楼, -.05, 0); 门 = (X > 397) & (X < 426) & (Y > 49) & (Y < 91) & (L < 95); s = np.where(门, .02, s)
    外, 里, 晕 = 沿(A, D, 31, 7); 旗 = (X > 563) & (X < 584) & (Y < 66); 晕 = np.where(楼, 晕 * .5, 晕); s = s + .16 * 晕
    s = np.where(里 & ~旗 & ~(楼 & (D > 3)), np.maximum(s, .66 + .06 * np.clip(细, -1, 1)), s); s = np.where(外 & ~旗, .93, s)
    台 = A & (np.roll(L, 1, 0) < L - 4) & (np.roll(L, -3, 0) < L - 10) & ~堆 & ~楼 & (D > 6); s = np.where(台, np.maximum(s, .68), s)      # 坎子朝天那一线
    return 收(a, 上色(np.clip(s, 0, 1), 后二色, 41), .55, 1)
def 后一():
    a = np.array(Image.open(坡 / '后一.png').convert('RGBA')); A, L, 细, 顶, D = 底子(a); h, w = A.shape; Y, X = np.mgrid[:h, :w]
    s = .30 + .17 * np.clip(细, -1.4, 1.8) - .20 * np.clip(D / 110, 0, 1); 架 = (X > 640) & (X < 706) & (Y > 122) & (Y < 219) | (X > 818) & (X < 836) & (Y < 205); 缸 = (X > 354) & (X < 450) & (Y > 48) & (Y < 98); 罐 = (X > 510) & (X < 580) & (Y > 138) & (Y < 202)
    s += np.where(缸, .06, 0) + np.where(罐, .02, 0); s = np.where(缸 & (L < 48), .02, s)
    外, 里, 晕 = 沿(A, D, 32, 6); 物 = 架 | 缸 | 罐; s = s + .20 * np.where(物, 晕 * .7, 晕); s = np.where(里 & ~架, np.maximum(s, np.where(物, .56, .64) + .06 * np.clip(细, -1, 1)), s); s = np.where(外 & ~架, .92, s)
    左亮 = 架 & A & ~np.roll(A, 1, 1); s = np.where(架, np.where(左亮, .72, .14), s)
    return 收(a, 上色(np.clip(s, 0, 1), 后一色, 43), .5, 2)
if __name__ == '__main__':
    for n, f in (('后二', 后二), ('后一', 后一)): Image.fromarray(f()).save(O / f'{n}_晚.png')
