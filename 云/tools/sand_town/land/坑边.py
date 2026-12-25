"""土坑两边、坑底下的土（陶瓦镇/sand_tukeng/main，镇 3100～4040、y 500～780）。原来坑后墙是灰、褐、红好几层，到了石阶两边全变成一种暗红。
现在坑后墙的灰土层穿过石阶接进两边，往远处走着走着变薄、变暗；底下再跟一条细的黄褐土；左边是从前挖过又填回去的一个旧坑，填的是碎砖碎陶；坑底那片紫红收成同一套土层。
石阶、走的线、车轮、木头、光斑不动。在 洞底.py、磨土.py 赶、赶物.py 之后跑，从 地面_新/打磨前/坑边/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石, 土层; from pathlib import Path
from 地底 import 涂色; from 渠土 import 糊
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/逆光/陶瓦镇/sand_tukeng/main.png'; O = CL / '云/art/sand_town/地面_新/打磨前/坑边/sand_tukeng/main.png'; BX, BY = 3100, 220
def 画():
    if not O.exists(): O.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(F, O)
    A = np.array(Image.open(O).convert('RGBA')); x0, y0, x1, y1 = 3100, 500, 4040, 780; s = np.s_[y0 - BY:y1 - BY, x0 - BX:x1 - BX]; B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = A[s]; 原 = B.a.copy(); X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; lab = KG.rgb2lab(B.a[..., :3]); l0 = lab[..., 0]
    阶 = np.zeros(ok.shape, bool)
    for (xa, ya), (xb, yb) in (((3356, 634), (3412, 744)), ((3531, 744), (3590, 634)), ((3632, 630), (3742, 466))): t = np.clip((Y - ya) / (yb - ya), 0, 1); c = xa + t * (xb - xa); 阶 |= (np.abs(X - c) < 17) & (Y > min(ya, yb) - 8) & (Y < max(ya, yb) + 5)
    面 = np.full(x1 - x0, 9999.); 列 = X[0]; 面 = np.interp(列, [3100, 3290, 3356, 3412, 3531, 3590, 3634], [628, 628, 634, 744, 746, 634, 630]); 走 = Y < 面[None] + np.where((X > 3356) & (X < 3412) | (X > 3531) & (X < 3590), 4, 24); 走 &= X < 3640
    木 = ((X > 3300) & (X < 3480) & (Y > 722) & (Y < 772) | (X > 3578) & (X < 3800) & (Y > 640) & (Y < 712)) & (l0 > .315); 木 = grow(木, 1)
    m = ok & ~阶 & ~走 & ~木 & (l0 < .42) & ((Y > 560) | (X > 3690)) & ~((X > 3764) & (X < 3888) & (Y > 524) & (Y < 612)); m2 = m & (X < 3900)
    def 灰层(c, 厚, l, a, b, 远, sd):
        d = Y - c - 5 * wave(X, 83, sd) - 2 * wave(X, 21, sd + 1) - 2.4 * (cellrand(np.floor((X + 3 * wave(Y, 7, sd + 2)) / 17.), 0 * X, sd + 3) - .5); h = 厚 * np.clip(1.08 - 远, 0, 1) ** .7 * (1 + .3 * wave(X, 47, sd + 4)); q = m & (d > 0) & (d < h) & (h > 2.5); u = d / np.maximum(h, 1)
        v = l - .050 * np.clip(远, 0, 1) + .020 * (d < 1.6) * (bn(X, 0 * Y, 23, 9, sd + 5) > -.3) - .018 * (u > .62 + .2 * wave(X, 19, sd + 6)) - .012 * (bn(X, Y, 33, 3, sd + 7) > .25) + .012 * (bn(X, Y, 21, 5, sd + 8) > .38); 裂 = (np.mod(X + .35 * d + 14 * cellrand(np.floor(X / 53.), 0 * X, sd + 9), 53.) < 1.2) & (u < .5 + .4 * cellrand(np.floor(X / 53.), 0 * X, sd + 10)); v = v - .035 * 裂
        涂色(B, q, v, a, b); 崖石.调(B, m & (d >= h) & (d < h + 3 + 2 * bn(X, 0 * Y, 13, 9, sd + 11)) & (h > 2.5), -.030); return q
    左 = X < 3470; 远 = np.where(左, np.maximum((3345 - X) / 330., 1.1 - np.clip((X - 3112) / 46., 0, 1.1)), (X - 3580) / 300.); 坑里 = (X > 3412) & (X < 3531)
    c = np.where(左, 650 + .07 * (3345 - X), 640 + .05 * (X - 3580)); 灰层(np.where(坑里, 900, c), 34, .350, .040, .024, 远, 7401)
    c = np.where(左, 712 + .05 * (3345 - X), 706 + .10 * (X - 3580)); 灰层(np.where(坑里, 900, c), np.where(bn(X, 0 * Y, 71, 9, 7430) > -.25, 19, 8), .292, .052, .036, 远 * .8, 7421)
    灰层(np.where(X > 3650, 516 + .10 * (X - 3700), 900), 24, .340, .040, .026, np.clip((X - 3694) / 66., 0, 1.08), 7471)      # 坑壁上头那层灰土也接过来，到砖拱跟前收尖
    c = 766 + 3 * wave(X, 61, 7440); q = m & (X > 3380) & (X < 3560) & (Y > 750); v = .255 + .022 * (Y > c) - .020 * (np.abs(Y - c) < 1.6) + .012 * (bn(X, Y, 23, 4, 7441) > .25); 涂色(B, q, v, .050, .032)
    # 旧坑：一个斜着口的坑，填回去的土颜色杂，碎砖碎陶顺着坡滑成一溜一溜
    k = (X - 3222) / 44.; 底 = 716 - 44 * np.clip(np.abs(k + .10 * np.sin(Y / 9.)), 0, 2) ** 2.2 + 1.6 * wave(X, 9, 7451); q = m & (np.abs(k) < 1.06) & (Y < 底) & (Y > 656 + 3 * wave(X, 31, 7452)); 坡 = Y - .42 * np.abs(X - 3216) + 2 * wave(X, 17, 7453); 行 = np.floor(坡 / 9.); v = .290 + .044 * (cellrand(行, 0 * 行, 7454) - .5) + .012 * (bn(X, Y, 9, 4, 7455) > .3); 涂色(B, q, v, .046, .032); 沿 = m & ~q & np.roll(q, 2, 0); 崖石.调(B, 沿, .028); 崖石.调(B, q & ~np.roll(q, 3, 0), -.030)
    r = np.random.default_rng(7460)
    for i in range(15):
        x, y = r.uniform(3192, 3254), r.uniform(664, 708); w, h, a = r.uniform(5, 13), r.uniform(3, 5.5), (.4 if x < 3216 else -.4) + r.uniform(-.25, .25); px, py = X - x, Y - y; p, t = px * math.cos(a) + py * math.sin(a), -px * math.sin(a) + py * math.cos(a); z = q & (np.abs(p) < w / 2) & (np.abs(t) < h / 2) & ~((np.abs(p) > w / 2 - 1.2) & (np.abs(t) > h / 2 - 1.2)); 砖 = r.random() < .55; 涂色(B, z, (.350 if 砖 else .400) + .035 * (t < -h / 2 + 1.3) - .025 * (p > w / 2 - 2), .062 if 砖 else .034, .046 if 砖 else .036); 崖石.调(B, q & ~z & np.roll(z, 1, 0), -.03)
    assert (B.a[..., 3] == 原[..., 3]).all(); A[s] = B.a; Image.fromarray(A).save(F); print('坑边', int((B.a != 原).any(-1).sum()))
if __name__ == '__main__': 画()
