"""屋里的光从画里拿掉，改由 sun_room.gdshader 照天的早晚画。九间光柱、七间地上的光斑。
  python3 -B 云/tools/sand_town/街影/屋里的光柱.py        → 云/art/sand_town/屋里早中晚/无光/<块_栋>.png，照「新室内装好以后」的样子出，看图用
  python3 -B 云/tools/sand_town/街影/屋里的光柱.py 装     → cloud_steam/art/newlook/shafts/，照游戏里现在那张 室内.png 出。谁换了这十六间的室内，装完图都要跑一遍
出来的图：没有光柱、没有光斑的「室内」。A：255 墙，250 东西（光打上去比墙亮），245 窗洞（光柱不盖），240 本来有光斑的格子（着色器从 室内.png 那儿取光斑，挪着画）。
光柱：原来的画图脚本跑两遍，一遍照旧、一遍不画光，变了的格子才动。光斑：在框里找亮的格子，拿上头的墙翻下来补。"""
import sys, os, json, types; sys.dont_write_bytecode = True
from pathlib import Path
房 = Path(__file__).resolve().parents[1] / '沙漠房子'; os.chdir(房); sys.path[:0] = [str(房)]
import numpy as np; from PIL import Image
import 厚, 出细, 屋里走一遍 as 走, 集市_尾 as 尾, 磨_街 as 磨, 细_上街, 细_车马, 细_茶铺
云 = 房.parents[2]; 出 = 云 / 'art/sand_town/屋里早中晚/无光'; 工程 = 云.parent / 'cloud_steam'; 游 = 工程 / 'art/newlook/areas'; 成 = 云 / 'art/sand_town/沙漠房子/成品'; 里 = 厚.里; ID = 厚.ID
真光, 真横, 真put, 真出 = 里.光, 尾.横光, 里.put, 里.出里; 关 = False; 落 = []; 东西 = [None]
def 光(s, p, y1, w, k=.52, dim=1., **q):
    落.append((y1, p[0] + (y1 - p[1]) * k)); 记.append((p, y1, w, k, dim, q)); 留 = list(getattr(s, '束', []))
    if not 关: return 真光(s, p, y1, w, k=k, dim=dim, **q)
    真光(s, p, y1, w, k=k, dim=0., **(q | dict(land=False))); s.束 = 留      # 不画光，可是随机数照样用掉，后头的纹理才一样
    if q.get('land', True): s.ns(7, 2)
def 横(r, a, b, w0, w1, dim=1., 出=True):
    落.append((1066, b[0])); 记.append((a, b, w0, w1, dim)); z = 真横(r, a, b, w0, w1, 0. if 关 else dim, 出)
    if 关: r.束 = []
    return z
def put(s, m, k, *a, **q):
    if 关 and k in ('布黄', '布白') and m.any():
        ys, xs = np.nonzero(m); y0, y1 = s.Y[ys.min(), 0], s.Y[ys.max(), 0]
        if y1 - y0 <= 8 and any(abs(y1 - f) <= 7 and abs(s.X[0, xs].mean() - x) < 60 for f, x in 落_全 + [(706, 11043), (766, 11040)]): return
    return 真put(s, m, k, *a, **q)
def 出里(s, *a, **q): 东西[0] = np.where(getattr(s, '洞们', s.M & False), 245, np.where(s.C & (s.K != ID['木']) & s.M, 250, 255)); o = 真出(s, *a, **q); return o
里.光, 尾.横光, 里.put, 里.出里 = 光, 横, put, 出里; 记 = []; 落_全 = []
A = 出细.全(); 存 = {}
走.存屋 = lambda i, a: 存.__setitem__(i, a)
def 改源(m, 换):
    """光是直接写在画法里的：抄一份源码，把那几笔的力道改成 0"""
    t = open(m.__file__).read()
    for a, b in 换: assert t.count(a) == 1, (m.__name__, a, t.count(a)); t = t.replace(a, b)
    n = types.ModuleType(m.__name__); n.__file__ = m.__file__; exec(compile(t, m.__file__, 'exec'), n.__dict__); return n
暗车 = 改源(细_车马, [('r.dv(斑,.22)', 'r.dv(斑,0.)'), ("r.put(心,'布黄',.82,True,True)", '0'), ('np.floor(.13*np.exp(-d/24)*26)/26', '0.')])
暗街 = 改源(细_上街, [('晕(r,528,150,22,.13,1.', '晕(r,528,150,22,0.,1.')])
暗茶 = 改源(细_茶铺, [("r.束=getattr(r,'束',[])+[(幕,", "_=[(幕,"), ('r.dv(q,.15); r.dv(幕&~q,.055)', '0'), ('晕(r,1492,410,34,.12,', '晕(r,1492,410,34,0.,'), ("r.put(q,'布黄',.80,True,True); r.put(q&(((x_-1493)/12)**2+((y_-F-.5)/2)**2<1),'布白',.90,True,True)", '0')])
def 一(f):
    global 关, 落_全; o = []
    for 关 in (False, True): 落.clear(); 记.clear(); o.append(f().copy()); 落_全 = list(落); 物 = 东西[0]
    return o[0], o[1], 物, list(记)
def 坯(): a = 磨.压里('pi', A['pi']()[0]['室内']); return a if 关 else 磨.斜光(a)
屋 = {'sand_huaishu/gang': lambda: A['gang']()[0]['室内'], 'sand_huaishu/shu': lambda: A['shu']()[0]['室内'], 'sand_huaishu/pi': 坯, 'sand_ji_s4/liang2': 走.屋四['liang2'][0], 'sand_ji_x4/cha': 走.屋一['cha'][0],
     'sand_qu_s2/gang': lambda: (暗茶.铺 if 关 else A['茶铺_gang'])()[0]['室内'], 'sand_huaishu/tuo': lambda: A['tuo']()[0]['室内'], 'sand_huaishu/bank': lambda: (暗街.ALL if 关 else A)['bank']()[0]['室内'], 'sand_zhenxi/che': lambda: (暗车.ALL if 关 else A)['che']()[0]['室内']}
# 地上的光斑：框（屋子自己图里的坐标，左 上 右 下）、多亮才算
斑 = {'sand_ji_x3/bie': ((40, 107, 84, 118), 120), 'sand_ji_x2/xin': ((30, 110, 90, 124), 110), 'sand_yaopo/pu': ((34, 146, 175, 150), 100), 'sand_ji_s4/cai': ((60, 102, 114, 109), 95), 'sand_qu_s3/xie': ((80, 118, 130, 132), 95), 'sand_huaishu/liang': ((108, 216, 178, 228), 150), 'sand_huaishu/yan': ((94, 137, 126, 140), 150)}
夹 = {'sand_qu_s2/gang': '茶铺_gang'}
洞 = {'sand_ji_s3/zhan': ((79, 88, 98, 116), (60, 92, 73, 109))}      # 画里本来就没有光柱的，底图就是原图，只记下窗洞在哪（光柱不盖）；光从哪儿来写在 错开.py 的「束」
裂 = [(1394, 196), (1390, 210), (1396, 226), (1389, 244), (1393, 262), (1387, 276)]      # 茶铺后墙那条裂缝，照 细_茶铺.py
def 现在(n, 预):
    """游戏里现在那张。预 = 成品里换过、还没装的室内先叠上去（只叠变了的格子，拆出去会晃的那些不动）"""
    块, h = n.split('/'); q = np.array(Image.open(游 / 块 / 'houses' / h / '室内.png').convert('RGBA')); d = 成 / 夹.get(n, h)
    for 旧 in ('室内_对前.png', '室内_对二前.png') if 预 else ():
        if (d / 旧).exists():
            a, b = (np.array(Image.open(d / f).convert('RGBA')) for f in (旧, '室内.png'))
            if a.shape == b.shape == q.shape: m = (a != b).any(-1); q[m] = b[m]
    return q
def 无柱(n, q):
    块, h = n.split('/'); a, b, 物, 条 = 一(屋[n]); ox = oy = 0
    if h in ('liang2', 'cha'):
        角 = {'liang2': (10934, 594), 'cha': (10812, 964)}[h]; J = json.loads((成 / h / '说明.json').read_text()); ox, oy = J['at'][0] - 角[0], J['at'][1] - 角[1]
    H, W = q.shape[:2]; a, b, 物 = (v[oy:oy + H, ox:ox + W].copy() for v in (a, b, 物)); 变 = (a != b).any(-1) & (q[..., 3] > 0); o = q.astype(int)
    if h == 'cha': 布 = np.s_[:57, 26:78]; 物[布] = np.where(物[布] == 245, 250, 物[布])      # 说书的布挡在拱窗前面，光打得到
    if n == 'sand_qu_s2/gang':                                                  # 光从后墙那条裂缝进来，裂缝左边没有光
        y = np.arange(H) + 70; x = np.arange(W)[None] + 1236; 物[(x <= np.interp(y, [p[1] for p in 裂], [p[0] for p in 裂])[:, None] + 1.5) & (y < 300)[:, None]] = 245
    同 = (np.abs(a[..., :3].astype(int) - q[..., :3]).max(-1) <= 2); o[变 & 同, :3] = b[变 & 同, :3]
    比 = (b[..., :3].astype(float) + 1) / (a[..., :3].astype(float) + 1); 好 = 变 & 同
    for y, x in np.argwhere(变 & ~同):                                          # 游戏里和脚本画的不一样（拆走了梯子、后来新开的窗）：照旁边红绿蓝各暗了几成跟着暗
        for r in (2, 5, 12, 40):
            z = np.s_[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1]
            if 好[z].any(): o[y, x, :3] = q[y, x, :3] * np.minimum(np.median(比[z][好[z]], 0), 1.); break
    o[..., 3] = np.where(q[..., 3] > 127, 物, 0); return o.astype(np.uint8), 条, int(变.sum()), int((变 & 同).sum())
def 无斑(n, q):
    (x0, y0, x1, y1), 亮 = 斑[n]; o = q.copy(); L = q[..., :3].astype(float) @ [.299, .587, .114]; m = np.zeros(L.shape, bool); m[y0:y1, x0:x1] = (L > 亮)[y0:y1, x0:x1] & (q[y0:y1, x0:x1, 3] > 127); o[q[..., 3] > 127, 3] = 255
    m2 = m.copy(); m2[1:] |= m[:-1]; m2[:-1] |= m[1:]; m2[:, 1:] |= m[:, :-1]; m2[:, :-1] |= m[:, 1:]; box = np.zeros_like(m); box[y0:y1, x0:x1] = True; m = m2 & box & (L > 亮 * .62) & (q[..., 3] > 127)
    暗 = np.median(q[y0:y1, x0:x1][(~m & (q[..., 3] > 127))[y0:y1, x0:x1]][:, :3], 0) if n.endswith('/liang') else None
    for x in np.nonzero(m.any(0))[0]:
        ys = np.nonzero(m[:, x])[0]; t = ys[0]
        for y in ys: o[y, x, :3] = 暗 if 暗 is not None else q[max(2 * t - 1 - y - 1, 0), x, :3]
        o[ys, x, 3] = 240
    return o, int(m.sum())
def 出图(n, 预):
    q = 现在(n, 预)
    if n in 洞:
        q[..., 3] = np.where(q[..., 3] > 127, 255, 0)
        for x0, y0, x1, y1 in 洞[n]: v = q[y0:y1, x0:x1, 3]; v[v > 0] = 245
        return q, '原图'
    if n in 屋: o, 条, 变, 同 = 无柱(n, q); return o, f'光柱：变了 {变} 格，{同} 格和游戏里一样'
    o, k = 无斑(n, q); return o, f'光斑：{k} 格'
if __name__ == '__main__':
    装 = '装' in sys.argv; 去 = 工程 / 'art/newlook/shafts' if 装 else 出; 去.mkdir(parents=True, exist_ok=True)
    for n in [*屋, *斑, *洞]: o, 话 = 出图(n, not 装); Image.fromarray(o).save(去 / (n.replace('/', '_') + '.png')); print(n, 话)
