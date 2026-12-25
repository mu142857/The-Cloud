"""远山、沙尘、远坡、近坡再往东接，一直接到集市最东头（镜头 cx 10360）。python3 -B 接集市.py
赶集路那次接到 cx 5000（land/赶集.py 的 far()），再往东是空的，集市的样张拿第 180 行往下抹平，地平线就成了一条尺子线。
出图在 art/sand_town/背景/天/接集市/，坐标和 逆光/层.json 一样：屏幕 = (x - round((cx+2060)*横), y - round((cy-181)*竖))。
每张画在「接在」那一层的后头一位。原来的图一张没动。集市坐标：cx = 集市.json 的 x - 1960，cy = y - 377。"""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image
import 逆光 as N; from 逆光 import *
D = ROOT / 'art/sand_town/背景/天/接集市'; 赶 = ROOT / 'art/sand_town/逆光/陶瓦镇/sand_ganji/背景'; 东 = 10360; 旧东 = 5000
宽 = lambda v, cx: int(np.ceil(480 + (cx - CX0) * v)) + 1
S = lambda v, cx: 312 + v * (cx - CX0)                 # 集市里太阳在屏幕 331→156，慢慢往西去；取中间
def 咬(w, h, x0, 深, seed):
    """左头不是一刀切：一缕一缕（2～4 行）各自错开，返回哪些格留下。"""
    r = np.random.RandomState(seed); m = np.ones((h, w), bool); y = 0
    while y < h: k = r.randint(2, 5); m[y:y + k, :x0 + int(r.uniform(0, 深))] = False; y += k
    return m
def 远山():
    """盐滩接着铺，换三座平顶山：一座宽的、一座瘦高的、远处一小截。"""
    N.CX1 = 4140; 山 = N.MESA; N.MESA = []; 平 = yuanshan()[0].a; W0 = 平.shape[1]; 起 = 宽(.08, 旧东) + 1; need = 宽(.08, 东) + 4; 底 = np.concatenate([平, 平[:, ::-1], 平], 1)[:, :need].copy()
    N.CX1 = 东; N.MESA = []; a = yuanshan()[0].a; N.MESA = [(1098, 1196, 137, 63), (1262, 1300, 122, 71), (1392, 1428, 152, 77)]; b = yuanshan()[0].a; N.MESA = 山; w = min(a.shape[1], need); d = (a[:, :w] != b[:, :w]).any(-1); 底[:, :w][d] = b[:, :w][d]
    return 底[:, 起 - 2:], 起 - 2
HOU2 = [(-20, 193), (1900, 176), (1980, 172), (2060, 170), (2150, 180), (2260, 188), (2400, 178), (2520, 170), (2610, 174), (2740, 187), (2880, 190), (3000, 180), (3100, 172), (3260, 178)]
def 沙尘():
    """贴地的热沙接着走，薄的多厚的少；这儿没有窑和桥。"""
    q, y, h, N.CX1 = N.qiao, N.yao, N.HOU, 东; N.qiao = N.yao = lambda *a, **k: None; N.HOU = HOU2; curve_ = N.curve; N.curve = lambda xs, pts: curve_(xs, pts if pts[-1][0] != 2300 else pts[:-1] + [(4200, 188)]); a = shachen()[0].a; N.qiao, N.yao, N.HOU, N.curve = q, y, h, curve_
    x0 = 宽(.22, 旧东) - 90; a = a[:, x0:].copy(); a[~咬(a.shape[1], a.shape[0], 0, 84, 5)] = 0; return a, x0
def 东桥头(l):
    """近处那座小集市，赶集路那次右边画到层边就断了（桥拱切掉一半）。补上它往东下来的那头：桥墩接桥墩，拱一个比一个小，坡道落地。"""
    import 集市 as J; a = J.近(); w = 253 + 98; o = np.zeros((a.shape[0], w, 4), np.uint8); o[:, 240:253] = a[:, 240:253]; o[:, 253:] = a[:, 1:99][:, ::-1]
    for x in range(253, 262): o[:, x] = np.where((a[:, min(x, 257)][:, 3:] > 0) & (np.arange(a.shape[0])[:, None] < 138), a[:, min(x, 257)], o[:, x])      # 右边那座塔楼把自己的边收完
    N.tie(l, o, N.NX + J.U0, N.NY + J.V0)
def 远坡():
    """平地上慢慢鼓起两道条纹矮梁，中间让出一片空；一排井口的土堆一路排到远处，底下就是暗渠。"""
    N.CX1 = 东; l = B('远坡'); P = lambda *a, **k: liang(l, *shan(l, *a, **k)); 东桥头(l)
    P([(3380, 216), (3440, 208), (3540, 206), (3650, 200), (3730, 190), (3800, 178), (3850, 172), (3896, 175), (3960, 186), (4050, 197), (4170, 205), (4300, 210)], 311, S(.42, 5900), v0=.50, air=.22, th=(4, 9), s=26, cap=5, dip=.06)
    P([(4560, 214), (4640, 205), (4720, 192), (4776, 172), (4800, 160), (4880, 157), (4930, 162), (4960, 178), (5040, 190), (5130, 199), (5260, 206), (5380, 212)], 337, S(.42, 8200), v0=.50, air=.24, th=(4, 11), s=30, cap=7, step=7)
    P([(3390, 216), (3440, 208), (3560, 209), (3900, 211), (4300, 209), (4620, 211), (5000, 210), (5400, 209), (l.w + 60, 210)], 353, S(.42, 7600), v0=.47, th=(3, 7), s=24, step=4, jag=4)
    for i, x in enumerate((4120, 4192, 4256, 4312, 4360, 4400)): k = 1 - i * .13; P([(x - 30 * k, 214), (x - 17 * k, 209 - 2 * k), (x - 6 * k, 209 - 9 * k), (x + 6 * k, 209 - 9 * k), (x + 18 * k, 209 - 2 * k), (x + 32 * k, 214)], 371 + i, S(.42, 7800), v0=.56 - .02 * i, air=.16 + .03 * i, th=(2, 4), s=12, jag=2)
    return l.a[:, 3384:], 3384
def 近坡():
    """桥外头近处的坡：低低的，沿着地平线起伏，给桥栏和摊子让地方。"""
    N.CX1 = 东; l = B('近坡'); r = np.random.RandomState(17)
    M = [([(5340, 220), (5420, 213), (5560, 209), (5720, 203), (5840, 206), (6000, 214), (6200, 217)], 401, 6100, dict(dip=.14, s=30)),
         ([(5930, 219), (6120, 214), (6300, 213), (6480, 212), (6640, 205), (6760, 201), (6850, 206), (7000, 212), (7240, 216)], 419, 7300, dict(s=22)),
         ([(6950, 219), (7140, 214), (7340, 213), (7560, 210), (7700, 203), (7830, 207), (8010, 213), (8200, 216)], 433, 8600, dict(dip=-.14, s=26)),
         ([(7900, 219), (8100, 214), (8300, 212), (8460, 206), (8600, 209), (8800, 213), (8960, 207), (l.w + 60, 210)], 449, 9700, dict(s=34))]
    for pts, sd, cx, k in M:
        xs = np.arange(pts[0][0] + 60, min(pts[-1][0] - 30, l.w - 10), 130.); xs = xs + r.uniform(-50, 50, len(xs))
        for x in xs:
            if x < l.w - 12: q = B('近坡', x - 40, x + 40); t = Tone(q.w, q.h); tuft(t, 40, np.interp(x, *zip(*pts)) + 2, 5, r.uniform(6, 12), 4, int(x) + 500, w0=1.8); q.put(t.M, G[3]); l.lay(q)
        liang(l, *shan(l, pts, sd, S(.70, cx), **{**dict(v0=.22, near=.30, air=.05, th=(3, 7), s=22, fold=4., jag=7, R=120, side=.13), **k}))
    return l.a[:, 5350:], 5350
层们 = dict(远山=(远山, '远山_东'), 沙尘=(沙尘, '沙尘_东'), 远坡=(远坡, '远坡_东'), 近坡=(近坡, '近坡_东'))
if __name__ == '__main__':
    D.mkdir(parents=True, exist_ok=True); J = []
    for n, (f, 接) in 层们.items():
        a, x = f(); t = int(np.nonzero(a[..., 3].any(1))[0][0]); a = a[t:]; assert set(np.unique(a[..., 3])) <= {0, 255}; Image.fromarray(a).save(D / f'{n}_集.png', optimize=True); J.append(dict(名=f'{n}_集', 接在=接, 速=list(SPD[n]), x=int(x), y=t, 宽=a.shape[1], 高=a.shape[0])); print(J[-1])
    (D / '层.json').write_text(json.dumps(dict(说明='远山往东接到集市最东头（镜头 cx 10360）。屏幕 = (x - round((cx+2060)*横), y - round((cy-181)*竖))，每张画在「接在」那一层的后头一位。集市坐标换算：cx = 集市.json 的 x - 1960，cy = y - 377。', 层=J), ensure_ascii=False, indent=1))
