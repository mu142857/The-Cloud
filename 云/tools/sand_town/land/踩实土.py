"""崖顶晒场脚下的土（世界 x 930～2230，槐树下 和 sand_yaopo 的 cliff）：原来从地面一刀就到平的崖面。
四样大东西：两段往外伸的厚硬檐（底下压深影）、楼梯右边塌掉的豁口（露新土、脚下堆土块）、被崖面切开的旧灰坑（填着灰和破罐）。大土崖别处不动。
在 大崖.py、崖砌.py 后面跑。从 地面_新/打磨前/踩实土/ 的原样重画。"""
from 埋物 import *; import shutil; from 地底 import 涂色, lab_; from 渠土 import 糊; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/逆光'; O = CL / '云/art/sand_town/地面_新/打磨前/踩实土'; 块_ = {'槐树下': (0, 0), '陶瓦镇/sand_yaopo': (1440, -270)}
x0, y0, x1, y1 = 900, 0, 2260, 130
def main():
    B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = 0; 存 = []
    for k, (px, py) in 块_.items():
        f, o = F / k / 'cliff.png', O / k.split('/')[-1] / 'cliff.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(o).convert('RGBA')); X0, X1, Y0, Y1 = max(px, x0), min(px + a.shape[1], x1), max(py, y0), min(py + a.shape[0], y1); g = (np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], np.s_[Y0 - py:Y1 - py, X0 - px:X1 - px]); v = a[g[1]]; z = (v[..., 3] > 0) & (B.a[g[0]][..., 3] == 0); B.a[g[0]][z] = v[z]; 存.append((f, a, g, z))
    X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; al = B.a[..., 3].copy(); lab = lab_(B); 顶 = np.where(ok.any(0), np.argmax(ok, 0) + y0, 999)[None].astype(float); d = Y - 顶
    坡 = np.abs(np.gradient(np.convolve(np.pad(顶[0], 6, 'edge'), np.ones(13) / 13, 'valid')))[None]
    # 只动土：跟周围土色差得远的（窗洞、草、木头）不碰
    皮 = ok & (d >= 4) & (d < 60); 中 = np.stack([糊(lab[..., i], 皮, 30) for i in range(3)], -1); 土 = 皮 & (np.abs(lab - 中) < (.055, .016, .020)).all(-1); 土 &= ~grow(ok & (d >= 4) & (np.abs(lab - 中) > (.11, .030, .034)).any(-1), 2)
    l0, a0, b0 = 中[..., 0], 中[..., 1], 中[..., 2]; 毛 = 2.2 * bn(X, Y, 9, 5, 9903) + 1.2 * bn(X, Y, 4, 3, 9908)
    # 一、厚硬檐：正面一块块断开，下沿参差，底下的影子越往下越浅
    def 檐(xa, xb, T, sd):
        k = np.clip((X - xa) / 16, 0, 1) * np.clip((xb - X) / 11, 0, 1); 界 = np.cumsum(np.random.default_rng(sd).choice([13, 19, 26, 38, 52], 14)) + xa - 6; 斜X = X + 3 * wave(Y, 17, sd) + .25 * (d - 8) * wave(X, 90, sd + 9); 块 = np.searchsorted(界, 斜X.ravel()).reshape(X.shape).astype(float); 低 = T * (.72 + .55 * cellrand(块, 0 * 块, sd + 1)) * k ** .6 + 2 * wave(X, 21, sd + 2) * k + 毛 * .8; e = d - 4
        深 = (9 + 5 * cellrand(np.floor(X / 41.), 0 * X, sd + 3)) * k; f = (e - 低) / np.maximum(深, 1); 影 = 土 & (e >= 低) & (f < 1 + .25 * bn(X, Y, 7, 4, sd + 4)) & (k > .05); 涂色(B, 影, l0 - np.where(f < .38, .095, np.where(f < .72, .062, .032)), a0 + .002, b0)
        面 = 土 & (e >= 0) & (e < 低); v = e / np.maximum(低, 1); 缝 = np.min([np.abs(斜X - q) for q in 界], 0) < .4 + .9 * v
        涂色(B, 面, l0 + .050 + .026 * (cellrand(块, 0 * 块, sd + 11) - .4) - .040 * (v > .58 + .12 * wave(X, 13, sd + 5)) + .016 * (bn(X, Y, 13, 4, sd + 6) > .2) - .052 * (缝 & (v > .15 + .5 * cellrand(块, 0 * 块, sd + 10))) - .026 * ((np.abs(v - .36 - .06 * wave(X, 33, sd + 7)) < .05) & (bn(X, 0 * Y, 19, 5, sd + 8) > -.15)), a0 - .008, b0 + .006)
    檐(1164, 1338, 17, 9950); 檐(1796, 1992, 19, 9970); 檐(936, 1078, 13, 9990)
    # 二、塌掉的豁口：左壁背光，右壁迎光，里头新土亮，底下一堆滑下来的土块
    cx = 1478; w = 40 - .34 * (d - 4) + 毛 * 1.6 + 4.5 * wave(Y, 17, 10010) * np.sign(X - cx) + 5 * (cellrand(np.floor((Y + .1 * X) / 8), np.sign(X - cx), 10019) - .5); u = (X - cx - 2 * wave(Y, 31, 10011)) / w; 洞 = 皮 & (np.abs(u) < 1) & (d >= 5) & (d < 50 + 毛); 基 = 糊(l0, 皮 & (np.abs(X - cx) < 60), 30); 纹 = np.mod(d + 6 * u ** 2 + 1.5 * wave(X, 19, 10012), 17)
    涂色(B, 洞, 基 - .070 + .062 * (u > -.52 + .10 * bn(X, Y, 9, 8, 10016)) + .052 * (u > .34 + .12 * bn(X, Y, 9, 8, 10017)) - .024 * (纹 < 2.2 + 1.5 * bn(X, Y, 13, 5, 10018)), a0 + .003, b0 + .006); 涂色(B, 洞 & (d < 10 + 毛 + 4 * np.clip(-u, 0, 1)), 基 - .125, a0, b0)
    涂色(B, 皮 & ~洞 & grow(洞, 1) & (u > 0) & (d > 6), 基 + .075, a0, b0 + .006)
    堆顶 = 46 - 15 * np.exp(-((X - cx - 4) / 24) ** 2) + 毛; 堆 = 皮 & (d >= 堆顶) & (d < 59) & (np.abs(X - cx - 2) < 47 + 毛); 涂色(B, 皮 & np.roll(堆, -2, 0) & ~堆 & (bn(X, 0 * Y, 13, 5, 10026) > .02), 基 - .060, a0, b0); 涂色(B, 堆, 基 + .050 - .034 * ((X - cx) * .5 + 6 * bn(X, Y, 11, 7, 10013) < -6) - .030 * (d > 堆顶 + 13), a0 - .002, b0 + .006)
    rng = np.random.default_rng(10014)
    for _ in range(17):
        x = cx + rng.normal(0, 20); y = 堆顶[0 if 堆顶.shape[0] == 1 else 40, int(np.clip(x - x0, 0, B.w - 1))] + 顶[0, int(np.clip(x - x0, 0, B.w - 1))] + rng.uniform(1, 13); r = rng.uniform(2, 5.4); q = 皮 & (np.abs(X - x) / (r * 1.25) + np.abs(Y - y) / r + .25 * bn(X, Y, 3, 3, 10015) < 1); 涂色(B, q, l0 + .085 - .080 * ((X - x) * .4 + (Y - y) > r * .1), a0, b0 + .004); 涂色(B, 土 & np.roll(q, 1, 0) & ~q, l0 - .055, a0, b0)
    # 三、旧灰坑：口小肚大，填着一层层凹下去的灰和土，扔着破罐
    cx = 1748; e = d - 5; 半 = 19 + 15 * np.clip(e / 34, 0, 1) ** .8 + 毛 * .8 + 1.5 * wave(Y, 15, 10020); u = (X - cx) / 半; 底 = 47 - 13 * np.abs(u) ** 2.6; 坑 = 皮 & (d >= 5) & (np.abs(u) < 1) & (e < 底 + 毛 * .5);
    g = e + 6 * u ** 2 + 3.5 * u + 2.2 * wave(X, 23, 10021) + 1.6 * bn(X, Y, 11, 4, 10022); 层_ = np.searchsorted([9, 12, 27, 31], g.ravel()).reshape(X.shape); 色 = np.array([(-.036, -.006, -.002), (-.090, -.012, -.010), (-.052, -.008, -.002), (-.016, -.010, .004), (-.082, -.010, -.006)])[层_]
    涂色(B, 坑, l0 + 色[..., 0] - .040 * (u < -.60 + .15 * bn(X, Y, 7, 9, 10024)) - .040 * (e < 4 + 毛 * .5) + .016 * (bn(X, Y, 9, 4, 10023) > .22) - .014 * (bn(X, Y, 7, 4, 10025) > .3), a0 + 色[..., 1], b0 + 色[..., 2]); 涂色(B, 土 & ~坑 & np.roll(坑, 1, 0) & (np.abs(u) < .8), l0 + .036, a0, b0 + .004)
    # 破罐：一只歪着的半个罐，几片弯的大陶片
    def 片(x, y, r, 厚_, 起, 止, c): q_ = np.hypot(X - x, (Y - y) * 1.12); t = np.arctan2(Y - y, X - x); q = 坑 & (np.abs(q_ - r) < 厚_) & (np.mod(t - 起, 2 * np.pi) < 止); 涂色(B, 坑 & np.roll(q, 1, 0) & ~q, l0 - .13, a0 - .01, b0 - .01); 涂色(B, q, c - .07 * (q_ < r - .3) + .03 * (q_ > r + 厚_ - 1), .078, .066)
    罐 = 坑 & (((X - 1762) / 10.5) ** 2 + ((Y - 45) / 8.5) ** 2 < 1) & (X + .8 * (Y - 45) > 1755); 涂色(B, 坑 & np.roll(罐, 2, 0) & ~罐, l0 - .13, a0 - .01, b0 - .01); 涂色(B, 罐, .42 + .050 * (Y - .4 * (X - 1762) < 41) - .060 * (Y + .3 * (X - 1762) > 49), .080, .068); 涂色(B, 罐 & (np.abs(X + .8 * (Y - 45) - 1756.4) < 1.5), .24, .040, .030)
    片(1738, 37, 8, 1.6, 3.7, 1.5, .44); 片(1752, 29, 5, 1.3, 2.6, 1.7, .39); 片(1741, 54, 6, 1.4, 4.0, 1.5, .41)
    assert (B.a[..., 3] == al).all()
    for f, a, g, z in 存: v = a[g[1]]; n = B.a[g[0]]; e = z & (v != n).any(-1); v[e] = n[e]; print(f.parent.name, int(e.sum())); Image.fromarray(a).save(f)
if __name__ == '__main__': main()
