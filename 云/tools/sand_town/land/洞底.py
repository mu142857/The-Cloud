"""旧土洞地面底下、土坑西边那条阶梯背后的土（镇 2700～3400, 625～780）。原来是一大片平的深褐，右边让一条笔直的斜线切开。
换成和赶集路同一把尺的土层，压得更暗；和阶梯背后那块旧土一层层错着咬。洞里地面那层偏紫的暗土调暖。走的线、阶梯、地上的光斑不动。从 地面_新/打磨前/洞底/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石, 土层, 桥石; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; T = CL / '云/art/sand_town/逆光/陶瓦镇'; OLD = CL / '云/art/sand_town/地面_新/打磨前/洞底'; P = {'sand_yaopo': (1440, -270), 'sand_tukeng': (3100, 220)}; x0, y0, x1, y1 = 2540, 600, 3420, 780
def 画():
    C = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); im = {}
    for k, (px, py) in P.items():
        o = OLD / k / 'main.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(T / k / 'main.png', o)
        a = np.array(Image.open(o).convert('RGBA')); h, w = a.shape[:2]; X0, X1, Y0, Y1 = max(px, x0), min(px + w, x1), max(py, y0), min(py + h, y1); im[k] = (a, X0, X1, Y0, Y1, px, py); s = a[Y0 - py:Y1 - py, X0 - px:X1 - px]; d = C[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; z = s[..., 3] > 0; d[z] = s[z]
    B = Board(x0 + 1960, y0 + 460, x1 - x0, y1 - y0); B.a[...] = C; X, Y = B.X, B.Y; xt, yt = X - 1960, Y - 460; ok = C[..., 3] > 0; lab = KG.rgb2lab(C[..., :3])
    砖 = ok & (lab[..., 0] > .325) & (xt > 3280); 近 = grow(砖, 5); 行 = np.floor((yt + .06 * xt + 3 * wave(xt, 37, 7501) + 1.2 * wave(xt, 9, 7502)) / 8.5); 斜 = 3297 + .43 * (yt - 640); 边 = 斜 + 4 + 44 * cellrand(行, 0 * 行, 7503) + 4 * wave(yt, 5, 7504); 边 = np.where(yt < 676, 斜 + 1 + 17 * cellrand(np.floor((yt + 2 * wave(xt, 7, 7507)) / 5), 0 * 行, 7508) + 2 * wave(yt, 3, 7509), 边)
    上 = 661 + 2.5 * wave(xt, 43, 7505) - 14 * np.clip((xt - 3286) / 12, 0, 1) + 1.2 * wave(xt, 11, 7506); m = ok & (yt > 上) & (xt < 边) & ~近 & (xt > 2712 + 34 * (cellrand(行, 0 * 行, 7511) - .5))
    d = yt - 上; o, w, dd = 土层.错(X - 7900, Y - 780, 6150); base = .252 - .02 * np.exp(-np.maximum(d, 0) / 6.) + 桥石.大面(X, Y, o, w, dd, 1) * .8 + (lambda t: np.where(t < 0, .55 * t, -.35 * t))(土层.层(X - 7900, Y - 780, 6150)[0]); 崖石.rocks(B, m, base, (), .9, .040, 土='桥')
    q = KG.rgb2lab(B.a[m][:, :3]); q[:, 1] += (.052 - q[:, 1]) * .77; q[:, 2] += (.029 - q[:, 2]) * .77; q[:, 0] = np.maximum(桥石.P_(q[:, 0] - .012), .205); B.a[m, :3] = KG.lab2rgb(q)
    # 顺着那条斜线原来还有一道黑缝，露在咬口外头的抹掉
    缝 = ok & ~m & ~近 & (np.abs(xt - 斜) < 60) & (yt > 上) & (xt > 边 - 2); L_ = KG.rgb2lab(B.a[..., :3])[..., 0]; med = np.median(np.stack([np.roll(L_, s, 1) for s in (-9, -6, 6, 9)]), 0); z = 缝 & (L_ < med - .035); 崖石.调(B, z, (med - L_) * .8)
    # 洞里的地面：偏紫的暗土往暖里拉
    紫 = ok & ~m & (xt > 2706) & (xt < 3302) & (yt < 上 + 2) & (yt > 618) & (lab[..., 2] < .016); g = KG.rgb2lab(B.a[紫][:, :3]); g[:, 2] = np.maximum(g[:, 2], .022); g[:, 1] = np.clip(g[:, 1], .034, .052); g[:, 0] = np.maximum(g[:, 0], .19); B.a[紫, :3] = KG.lab2rgb(g)
    assert (B.a[..., 3] == C[..., 3]).all()
    for k, (a, X0, X1, Y0, Y1, px, py) in im.items(): a = a.copy(); s = a[Y0 - py:Y1 - py, X0 - px:X1 - px]; n = B.a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; z = s[..., 3] > 0; s[z] = n[z]; Image.fromarray(a).save(T / k / 'main.png')
    print('洞底', int(m.sum()), int(紫.sum()))
if __name__ == '__main__': 画()
