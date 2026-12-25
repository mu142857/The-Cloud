"""上街那道石阶底下（槐树下/cliff，x 1236～1445、y 16～198）。原来是一整块近黑的直边三角，外面再套一层半透明的斜边，栅栏门带一个方框。
现在石阶是砌在一堵毛石墙上的：石头一层层，靠台阶底下最暗，往外、往下亮一点；右边一截一截往下收，石头和崖上的土咬着；影子落在崖上顺着土层拐。门是砖拱。台阶、路沿、门里的木条不动。从 地面_新/打磨前/石阶下/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石, 土层, 桥石; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/逆光/槐树下/cliff.png'; O = CL / '云/art/sand_town/地面_新/打磨前/石阶下/槐树下/cliff.png'
def 画():
    if not O.exists(): O.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(F, O)
    a = np.array(Image.open(O).convert('RGBA')); x0, y0, x1, y1 = 1200, 0, 1440, 200; B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = a[y0:y1, x0:x1]; X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; lab = KG.rgb2lab(B.a[..., :3]); l0 = lab[..., 0]
    线 = np.interp(X, [1243, 1425, 1445], [180, 26, 9]); 下 = ok & (Y > 线) & (Y < 179.5)
    门x, 门底, hw = 1336.5, 180, 14.; dy = Y - 159; ρ = np.where(dy < 0, np.hypot(X - 门x, dy), np.abs(X - 门x)); 门里 = ρ < hw
    # 旧的黑三角和半透明斜边先照崖补回去
    旧 = 下 & ~门里; T_, H_ = 土层.层(X, Y); o_, w_, d_ = 土层.错(X, Y); base = .392 - .02 * np.clip((Y - 30) / 170, 0, 1) + 桥石.大面(X, Y, o_, w_, d_, 1) * .9
    内 = 旧 & (X < np.minimum(np.interp(Y, [20, 65, 100, 164, 180], [1442, 1431, 1414, 1396, 1396]) + 9 * (cellrand(np.floor((Y + 2 * wave(X, 9, 6702)) / 6), 0 * Y, 6701) - .3), 1441)); 崖石.rocks(B, 内, base, (), .9, .040, 土='上'); ref = KG.rgb2lab(a[60:190, 1400:1440, :3].reshape(-1, 3)); q = KG.rgb2lab(B.a[内][:, :3]); q[:, 1:] += (np.array([.050, .040]) - q[:, 1:]) * .7; B.a[内, :3] = KG.lab2rgb(q)
    # 毛石墙
    M = 桥石.层砌(6711, -4, [9, 11, 12, 14, 16], (1.1, 2.6), x0=1180, x1=1460, n=22)(X, Y + 1.4 * wave(X, 47, 6712), gap=(.4, 1.4), rad=(1.6, 4.5), rough=.9); 右 = np.interp(M.cy, [10, 50, 90, 130, 180], [1424, 1402, 1390, 1384, 1378]) + 16 * (M.R(71) - .5); 墙 = 旧 & (M.cx < 右) & ~((M.R(72) > .86) & (M.cx > 右 - 26)); 石 = 墙 & (M.d > 0)
    近 = np.clip((Y - 线) / 46, 0, 1); A = .22 + .5 * np.clip((M.cx - 1330) / 60, 0, 1) * np.clip((M.cy - 80) / 60, 0, 1); 底 = .262 + .060 * np.floor(近 * 5 + .5 * bn(X, Y, 23, 11, 6713)) / 5 + .018 * np.clip((X - 1330) / 60, 0, 1)
    l = np.where(石, 底 + 桥石.石光(M, X, Y, A, .85), 底 - .030); l = np.maximum(np.round(l / .0125) * .0125, .205); B.a[墙, :3] = KG.lab2rgb(np.stack([l, .042 + .010 * (M.R(73) > .75), .032 + 0 * X], -1)[墙])
    崖石.调(B, 旧 & (Y - 线 < 4 + 1.5 * bn(X, Y, 9, 5, 6714)), -.030)
    # 墙的影子落在崖上，往右下一小截，跟着土层拐
    影 = np.zeros(X.shape, bool)
    for n in range(1, 13): 影 |= np.roll(np.roll(墙, n, 1), n // 3, 0)
    凹 = 土层.凹(X, Y); 影 &= 内 & ~墙 & (np.roll(墙, 5, 1) | (bn(X, Y, 11, 7, 6715) + .1 * 凹 > -.05)); 崖石.调(B, 影, -.040)
    # 门：一圈砖拱，门脚两块石头
    i = np.where(dy < 0, np.floor((np.arctan2(-dy, X - 门x)) * 3.5 + 50), np.floor(dy / 6.5) + 80 + 9 * (X > 门x)); f = np.where(dy < 0, np.mod(np.arctan2(-dy, X - 门x) * 3.5 + 50, 1) * 5, np.mod(dy, 6.5)); 圈 = ok & (Y < 179.5) & (ρ >= hw) & (ρ < hw + 5.4 + 1.4 * cellrand(i, 0 * i, 6716)); l = .36 + .055 * (cellrand(i, 0 * i, 6717) - .5) + .030 * ((ρ > hw + 3.8) & (dy < 0)) - .035 * (ρ < hw + 1.2) - .055 * (f < .9) - .02 * (X > 门x + 4); B.a[圈, :3] = KG.lab2rgb(np.stack([l, .058 + 0 * l, .046 + 0 * l], -1)[圈]); 崖石.调(B, 旧 & ~圈 & (np.roll(圈, 2, 0) | np.roll(圈, 1, 1)), -.025)
    # 门里：木条后头的黑，上头留一点；原来方框的浅角抹掉
    角 = ok & 门里 & (l0 > .33) & (Y < 162) & (dy < 0) & (ρ > hw - 4); 崖石.调(B, 角, .215 - l0)
    土层.草根(B, 旧 & ~墙, ((1398, 104, 5, 6721),), lambda x, y: y)
    assert (B.a[..., 3] == a[y0:y1, x0:x1, 3]).all(); a[y0:y1, x0:x1] = B.a; Image.fromarray(a).save(F); print('石阶下', int(旧.sum()))
if __name__ == '__main__': 画()
