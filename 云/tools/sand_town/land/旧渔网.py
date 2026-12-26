"""河06、07 的前景：从头上架子垂下来的一挂旧渔网，收成一兜，里头沉着一只小鱼篓；一条破网边滑出来，拖着几只葫芦浮子。
换掉底下那只大鱼篓。和暗渠那张横着挂开的网不是一路。两格：左边一兜（吊着的），右边网边和浮子（软的），各晃各的。
/opt/homebrew/opt/python@3.14/bin/python3.14 -W ignore -B 旧渔网.py  → 云/art/sand_town/整条街/旧渔网/。在项目根跑"""
import sys, math; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / '前景')]
import numpy as np; from PIL import Image; import 笔, 重画 as 重; from 笔 import F, ramp, 木, 绳
出 = H.parents[2] / 'art/sand_town/整条街/旧渔网'
网线 = ramp(.034, .058, 34, 54, .15, .46); 篾 = ramp(.050, .084, 40, 60, .20, .62); 葫芦 = ramp(.052, .092, 42, 60, .22, .70); 暗里 = ramp(.026, .032, 20, 26, .10, .14)
笔.MATS += [网线, 篾, 葫芦, 暗里]
W, Hh, 上 = 138, 214, 90; 颈 = (62, 106); 底 = 192                       # 上：屏顶以上多画的；颈：收口的地方
def 宽(t): return np.interp(t, [0, .10, .28, .52, .74, .90, 1.0], [3.5, 7, 17, 26, 30, 24, 9])      # 从收口到兜底，半宽
def 歪(t): return 5 * t + 2.5 * np.sin(t * 4.2)                           # 兜底往右坠一点
def 点(th, t): return 颈[0] + 歪(t) + 宽(t) * math.sin(th) * (1 + .05 * math.sin(3 * th + 5 * t)), 颈[1] + (底 - 颈[1]) * t + 5 * math.cos(th) * t
def 篓(s):
    """沉在兜底的小鱼篓，斜躺着，口朝左上"""
    cx, cy, a = 70, 169, math.radians(-28); X, Y = s.X - cx, s.Y - cy; u = X * math.cos(a) + Y * math.sin(a); v = -X * math.sin(a) + Y * math.cos(a); 半 = np.interp(u, [-19, -16, -11, 0, 11, 17, 20], [10.5, 9, 7.6, 12, 11, 7, 2]); m = (u > -19) & (u < 20) & (np.abs(v) < 半)
    q = np.clip(v / np.maximum(半, 1), -1, 1); s.put(m, 4 + 半 * np.sqrt(1 - q * q) * .8, 篾, .04 * s.nz(9, 9, 3)); 格 = np.floor((u + 40 + .8 * q * q) / 3.2) + np.floor((np.arcsin(q) + 2) * 3.4)
    s.tint(m & (np.mod(格, 2) < 1), -.10); s.tint(m & (np.mod(u + 40 + .8 * q * q, 3.2) < .9), -.07); s.tint(m & (np.abs(u - 9) < 1.2) | m & (np.abs(u + 9) < 1.1), .13)
    口 = ((u + 18) / 3.4) ** 2 + (v / 9.4) ** 2 < 1; s.put(口, 16, 篾, .14); s.put(((u + 18.4) / 2.1) ** 2 + (v / 7.4) ** 2 < 1, 17, 暗里, 0, 0)
def 网层(后):
    """两个方向斜着绕，交成菱形网眼。后=背面那一层，稀、暗"""
    s = F(W, Hh, 8403 + 后); r = np.random.default_rng(6 + 后); 隔 = 2 * math.pi / 13
    for d in (1, -1):
        for k in range(13):
            段 = []
            for t in np.linspace(.02, 1, 60):
                th = (k * 隔 + d * 2.3 * t + math.pi) % (2 * math.pi) - math.pi; 前 = abs(th) < 1.56
                if 前 != 后: 段.append(点(th, t))
                else:
                    if len(段) > 2: s.tube(段, 1.5, 1.5, 网线, 4, (-.10 if 后 else .10) + r.uniform(-.04, .06))
                    段 = []
            if len(段) > 2: s.tube(段, 1.5, 1.5, 网线, 4, (-.10 if 后 else .10) + r.uniform(-.04, .06))
    if not 后:
        s.cut((np.hypot((s.X - 45) / 8, (s.Y - 150) / 10) + .5 * s.nz(5, 5, 9) < 1) & (s.Z > 0))      # 破了一处
        for d in (-1, 1): s.tube([点(d * 1.5, t) for t in np.linspace(.02, 1, 18)], 1.9 if d < 0 else 1.5, 1.7 if d < 0 else 1.4, 网线, 6, .10, .25)      # 两边的轮廓，右边细一点
    return s
def 绳扣():
    s = F(W, Hh, 8401); s.tube([(60, 0), (62, 40), (61.5, 78), (62, 104)], 4.6, 4.2, 绳, 20, .05, twist=4.2)      # 吊绳
    for i, y in enumerate((99, 102, 105.4, 108)): s.tube([(56.5, y + 1), (62, y + 2.4), (68, y - .4)], 2.7, 2.5, 绳, 42, .06, twist=3.2)      # 扎口的绳
    结 = 点(0, 1); s.stone(结[0], 结[1] - 1, 5.2, 3.4, 4, 绳, 40, .02, 3, .2); [s.tube([(结[0] + i * 1.5, 结[1]), (结[0] + i * 2.6, 结[1] + 7 - abs(i) * 2)], 1.7, 1.1, 绳, 39, .04 * i) for i in (-1, 0, 1)]      # 兜底扎成一个结，散着几根线头
    s.tube([(66, 106), (73, 111), (72, 121)], 2.3, 1.5, 绳, 43, .03, twist=3.2); s.tube([(58, 108), (53, 113), (54, 119)], 2.0, 1.3, 绳, 43, .03, twist=3.2); return s
def 单篓(): s = F(W, Hh, 8405); 篓(s); return s
光 = dict(光=(.34, -.80, .46), 底=.30, 亮=.56, 沉=.05)
def 兜():
    """背后的网、鱼篓、前头的网、绳扣，各自打光再叠：一起打的话网线的影子会把鱼篓盖黑"""
    图 = 晚 = None
    for s, k in ((网层(True), dict(边=0.)), (单篓(), dict(边=1.1, 底=.40)), (网层(False), dict(边=.45)), (绳扣(), dict(边=1.2))):
        a = 重.lit(s, **{**光, **k}); e = 重.末[0]
        if 图 is None: 图, 晚 = a.copy(), e.copy(); continue
        m = a[..., 3] > 0; 图[m] = a[m]; 晚[m] = e[m]
    return 图, 晚
边线 = [(64, 104), (76, 112), (88, 128), (97, 148), (101, 168), (104, 186), (102, 203)]
def 网边(线=False):
    """滑出来的一条破网边：外沿一根粗绳，绳上拴着浮子；里头只剩半幅网眼，越往下越破"""
    s = F(W, Hh, 8402); L = 笔.spline(边线, 1.); n = len(L); f = lambda t: L[int(np.clip(t, 0, 1) * (n - 1))]
    里 = 笔.spline([(63, 105), (70, 118), (80, 136), (86, 154), (91, 168)], 1.); g = lambda t: 里[int(np.clip(t, 0, 1) * (len(里) - 1))]
    格 = lambda a, t: tuple(np.array(f(t)) * a + np.array(g(t)) * (1 - a) + np.array([0, 3.5 * math.sin(math.pi * a) * t]))
    for i in (1, 3, 5, 7, 9, 11, 13, 14):      # 隔一根抽一根：和网兜叠着的地方原来糊成一条
        t = i / 15.
        for d in (1, -1):
            P = [格(a if d > 0 else 1 - a, t + .10 * a - .05) for a in np.linspace(0, 1, 7)]
            if i in (9, 12) and d > 0 or i in (11, 14) and d < 0: P = P[:4]      # 断了的
            线 and s.tube(P, 1.5, 1.3, 网线, 6 + i * .1, .05 * (d > 0))
    if 线: return s
    s.tube(边线, 2.8, 2.2, 绳, 10, .08, twist=3.4)
    for (x, y), R, 转 in (((90, 131), 5.2, -18), ((100, 156), 6.4, 9), ((104, 177), 4.4, -12), ((101, 201), 7.0, 14)):      # 葫芦浮子：上小下大，大小不一，疏密不匀
        a = math.radians(转); c, q = math.cos(a), math.sin(a); s.stone(x - q * R * .95, y - c * R * .95, R * .60, R * .60, R * .7, 葫芦, 20, .04, 2, .10); s.stone(x, y + R * .15, R, R * .98, R, 葫芦, 21, .02, 2, .10); s.tube([(x - R * .62, y - R * .55), (x, y - R * .34), (x + R * .62, y - R * .60)], 1.9, 1.7, 绳, 32, .02)
        s.tint(((s.X - x + R * .2) / R) ** 2 + ((s.Y - y - R * .35) / (R * .8)) ** 2 < .30, -.08)
    return s
def main():
    出.mkdir(parents=True, exist_ok=True); 图, 晚 = [], []; 笔.档次['倍'] = 1.32      # 近处的东西，整件放大三成
    a, e = 兜(); 图.append(a); 晚.append(e); b = 重.lit(网边(True), 边=0., **光); f = 重.末[0].copy(); a = 重.lit(网边(), 边=1.1, **光); e = 重.末[0]; m = a[..., 3] > 0; b[m] = a[m]; f[m] = e[m]; 图.append(b); 晚.append(f)      # 网线不要亮边：太细，会断成点
    ys, xs = np.nonzero(图[1][..., 3]); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; ys, xs = np.nonzero(图[0][..., 3]); X0, X1, Y1 = xs.min(), xs.max() + 1, ys.max() + 1
    for L, 名 in ((图, '前景_旧渔网_动.png'), (晚, '前景_旧渔网_动_晚.png')):
        S = np.zeros((L[0].shape[0], int(X1 - X0 + x1 - x0), 4), np.uint8); S[:, :X1 - X0] = L[0][:, X0:X1]; S[:y1 - y0, X1 - X0:] = L[1][y0:y1, x0:x1]; Image.fromarray(S).save(出 / 名)
        合 = L[1].copy(); m = L[0][..., 3] > 0; 合[m] = L[0][m]; 名 == '前景_旧渔网_动.png' and Image.fromarray(合).save('/private/tmp/claude-501/s/078176767025/scratchpad/台/网合.png')
    print('size', [图[0].shape[1], 图[0].shape[0]], 'sheet', [int(X1 - X0 + x1 - x0), 图[0].shape[0]], '兜 at', [int(X0), 0], 'cell', [0, 0, int(X1 - X0), 图[0].shape[0]], '边 at', [int(x0), int(y0)], 'cell', [int(X1 - X0), 0, int(x1 - x0), int(y1 - y0)])
if __name__ == '__main__': main()
