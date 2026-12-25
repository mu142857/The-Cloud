"""暗渠里踩上去会动的：井里的梯子、大缸茶铺边上的架子、晾泥架。画好的几张里拆掉它们，另外画成零件，由 cloud_steam/scripts/hang.gd 画。
  python3 -B 拆暗渠.py      出 art/sand_town/踩上去会动/暗渠/：图.png、件.json、抠好的/
井底水里的梯子倒影原来画死在 水_0～7 里，这里把水照 渠铺.py 重算一遍不带梯子的，倒影由 sun.gd 照那架梯子当下的样子画（件.json 里的 dip）。
坐标 = 暗渠.json 的世界坐标（镇坐标减 640、加 1960）。渠铺.py、细_茶铺.py 一个字不改。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
H_ = Path(__file__).resolve().parent; sys.path[:0] = [str(H_)]
from 件具 import *
块 = {b['id']: b['rect'] for b in json.loads((CLOUD_ / 'docs/砂岩星球/暗渠.json').read_text())['blocks']}; 件, 抠, T = [], {}, 图集()
def 图(b, n):
    p = f'逆光/暗渠/{b}/{n}.png'
    if p not in 抠: 抠[p] = 读(ART_ / p)
    return 抠[p]
# ---- 井里的：名、x、走线上下、原来画到多高、种子、样子、上头高出多少。短井在 733 那儿断开，下半截堵着时收着，写进 locked
锁着 = []
for 名, x, y0, y1, 顶, sd, 样, 高 in (('短井上半截', 900, 400.7, 733, 390, 3, '', 5), ('短井下半截', 900, 733, 834, 733, 4, '', -1), ('深井上半截', 2300, 384.5, 640, 374, 5, '竹', 5), ('深井下半截', 2300, 640, 820, 640, 6, '', -1), ('歇脚井上半截', 2800, 390.7, 632, 380, 9, '齐', 5), ('歇脚井下半截', 2800, 632, 794, 632, 10, '竹', -1), ('岔渠梯', 3100, 788, 950, 784, 12, '', -1)):
    色 = []
    for b, (bx, by, w, h) in 块.items():
        if not (bx <= x < bx + w and by < y1 and by + h > 顶): continue
        a = 图(b, 'lower'); u, t, d = x - bx, max(顶 - by, 0), min(int(y1) + 1 - by, h); q = a[t:d, u - 8:u + 8]; 色.append(q[q[..., 3] > 0][:, :3].copy()); q[:] = 0 if 名 != '短井下半截' else q
    W, R = 木色(np.concatenate(色), -.01); 件.append(N.做梯(名, x, round(y0), round(y1), '木', sd, W, R, T, -1, 高=高, 宽=6, 样=样)); 件[-1]['layer'] = 'lower' if '短井' in 名 else 'main'      # 短井那两截留在原来那层：绑着的绳扣（opens.gd）要盖在上半截前面
锁着 = [d for d in 件 if d['name'] == '短井下半截']; 件 = [d for d in 件 if d['name'] != '短井下半截']
# ---- 水里的倒影：那一窄条的水照 渠铺.py 重算两遍（带梯子、不带），不一样的像素换成不带的；倒影另给一张整架的（最底下 110 行够了）
sys.path.insert(0, str(H_.parent / 'land')); import 渠铺 as 渠
def 清水(x):
    b, (bx, by, w, h) = next((b, r) for b, r in 块.items() if r[0] <= x < r[0] + r[2] and r[1] <= 850 < r[1] + r[3]); x0, y0, w0, h0 = x - 40, 740, 80, 200; a = json.loads((ART_ / f'逆光/暗渠/{b}/位置.json').read_text())['动画']['水']; n = 错 = 0
    s = 渠.Cell(x0 - 渠.PADW, y0 - 渠.PADH, w0 + 2 * 渠.PADW, h0 + 渠.PADH + 20); s.earth(); s.big(); s.wall(); s.floors(); s.things(); 无 = s.comp(); s.ladders(); 有 = s.comp(); k = (slice(渠.PADH, 渠.PADH + h0), slice(渠.PADW, 渠.PADW + w0))
    for i in range(8):
        新, 旧 = s.water(i, 无)[k], s.water(i, 有)[k]; o = 图(b, f'水_{i}'); X0, Y0 = x0 - bx - a['x'], y0 - by - a['y']; t = max(-Y0, 0); d = min(h0, o.shape[0] - Y0); q = o[Y0 + t:Y0 + d, X0:X0 + w0]; m = (新 != 旧).any(-1)[t:d]; 错 += int((q != 旧[t:d]).any(-1).sum()); n += int(m.sum()); q[m] = 新[t:d][m]
    print('水里的梯子', x, b, '抠掉', n, '个像素（八帧）；重算的和现成的差', 错)
def 倒影(d):                                                                                 # 杆子和横档叠成一整张，脚在最底下那行
    X, Y, w, h = d['side_at'][0], d['side_at'][1], *next(a for r, a in T.q if r is d['side']).shape[1::-1]; 小 = {id(r): a for r, a in T.q}; o = np.zeros((d['y1'] - Y, w, 4), np.uint8); a = 小[id(d['side'])][:len(o)]; o[:len(a)] = a
    for g in d['rungs']: a = 小[id(g['cell'])]; u, v = g['at'][0] - X, g['at'][1] - Y; a = a[:len(o) - v]; q = o[v:v + len(a), u:u + a.shape[1]]; m = a[..., 3] > 0; q[m] = a[m]
    o = o[-110:]; m = o[..., 3] > 0; q = 渠.KG.rgb2lab(o[m][:, :3]); 青 = np.array([-.0391, .0083])                                # 渠铺.py 的水把暗的东西往青绿里压得比人的倒影（sun_dip.gdshader）狠，先在图里补上那一截
    q[:, 1:] = (q[:, 1:] * .25 + 青 * .74 - np.array([-.039, .008]) * .28) / .72; q[:, 0] = (q[:, 0] - .05) / .92; o[m, :3] = 渠.KG.lab2rgb(q); d['dip'] = dict(cell=T.放(o), foot=d['x'] - X)
for d in 件 + 锁着:
    if d['name'] in ('短井下半截', '深井下半截', '歇脚井下半截'): 倒影(d)
for x in (900, 2300, 2800): 清水(x)
# 歇脚井里垂着的那根绳（不会动）：下头原来是平着切断的，打一个结，底下散开两股
a = 图('sand_qu_x3', 'lower'); u = 2811 - 2400; v = int(np.nonzero(a[:300, u - 2:u + 3, 3].any(1))[0].max()); c = np.nonzero(a[v - 12, u - 2:u + 3, 3])[0] + u - 2; _, R = 木色(a[v - 40:v, u - 2:u + 3][a[v - 40:v, u - 2:u + 3, 3] > 0][:, :3], .01); u = int(c.min())
for x, y, k in ((-1, -9, 1), (0, -9, 3), (1, -9, 2), (-1, -8, 2), (0, -8, 3), (1, -8, 2), (2, -8, 1), (-1, -7, 1), (0, -7, 2), (1, -7, 1), (2, -7, 0), (0, -6, 0), (1, -6, 0), (-1, -1, 1), (-1, 0, 1), (2, 0, 1)): a[v + y, u + x] = N.A(R[k])
# ---- 大缸茶铺：梯子不画，重画一遍屋身；腰板、缸沿那块板各抄一份；吊着的水桶跟着腰板沉，自己也会晃
sys.path.insert(0, str(H_.parent / '沙漠房子')); 夹 = ART_ / '沙漠房子/成品/茶铺_gang'; ax, ay = json.loads((夹 / '说明.json').read_text())['at']; 原 = 读(夹 / '屋身.png')
import 细_茶铺 as 茶; 真梯, 真杆, 真形 = 茶.梯, 茶.厚.杆, 茶.厚.poly
def 重画(梯, 桶):                                                                           # 不要的那几笔换成空的，别的一笔不动
    空 = lambda h: np.zeros_like(h.M); 茶.梯 = 真梯 if 梯 else lambda *a, **k: None
    茶.厚.杆 = lambda h, P, *a, **k: None if not 桶 and P in ([(1682, 304), (1682, 334)], [(1677, 336), (1682, 331), (1688, 336)]) else 真杆(h, P, *a, **k); 茶.厚.poly = lambda h, P, *a, **k: 空(h) if not 桶 and P[0] == (1676, 336) else 真形(h, P, *a, **k)
    a = 茶.茶()[1]['屋身']; 茶.梯, 茶.厚.杆, 茶.厚.poly = 真梯, 真杆, 真形; return a
有 = 重画(1, 1); 无 = 重画(0, 0); 无梯 = 重画(0, 1); print('重画的和成品差', int((有 != 原).any(-1).sum()), '个像素'); m = (有 != 无).any(-1); 新 = 原.copy(); 新[m] = 无[m]
桶, 桶在 = 剪(无梯, (无梯 != 无).any(-1) & (无梯[..., 3] > 0), ax, ay); print('桶', 桶.shape, 桶在)
for 名, x, y0, y1, 顶, sd, 样 in (('缸沿梯', 1614, 128, 300, 122, 21, '齐'), ('腰板梯', 1660, 300, 424, 293, 22, '')):
    q = (有 != 无梯).any(-1) & (有[..., 3] > 0); q[:, :x - 7 - ax] = 0; q[:, x + 8 - ax:] = 0; q[:顶 - ay] = 0; q[y1 - ay:] = 0; W, R = 木色(原[q][:, :3], -.01); 件.append(N.做梯(名, x, y0, y1, '木', sd, W, R, T, -1, 高=9, 宽=6, 样=样)); 件[-1]['layer'] = 'front'
板 = 抄台('缸腰板', 新, ax, ay, [(1597, 300), (1702, 300)], 4, T, .9, 板=[[1597, 1626], [1626, 1651], [1651, 1682], [1682, 1702]]); 板['hang'] = [dict(cell=T.放(桶), at=桶在, x=1682, y=304, long=26)]; 板['layer'] = 'front'
沿 = 抄台('缸沿板', 新, ax, ay, [(1562, 128), (1633, 128)], 4, T, .7); 沿['layer'] = 'front'; 件 += [板, 沿]; 抠['沙漠房子/成品/茶铺_gang/屋身.png'] = 新
# ---- 晾泥架：在崖那层
a = 图('sand_qu_s3', 'cliff'); 架 = 抄台('晾泥架', a, 块['sand_qu_s3'][0], 0, [(2570, 386), (2651, 386)], 4, T, 1.); 架['layer'] = 'cliff'; 件.append(架)
交('暗渠', T, 件, 抠, [-640, 1960], ['cliff', 'lower', 'main', 'front'], '拆暗渠.py', '暗渠.json 的世界坐标', 锁着)
# ---- 短井两截换成正式图（12-25 sand-land 画的）
import 换短井; 换短井.换()
