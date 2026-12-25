"""五间屋的光柱从画里拿掉，改由 sun_room.gdshader 照天的早晚画。在 沙漠房子/ 下跑：python3 -B ../街影/屋里的光柱.py
  → 云/art/sand_town/屋里早中晚/无光/<块_栋>.png：没有光柱、没有落地光斑的「室内」。A：255 墙，250 东西（光打上去比墙亮），245 窗洞（光柱不盖）。
办法：原来的画图脚本跑两遍，一遍照旧、一遍不画光柱，只把变了的格子换到游戏里现在那张上。"""
import sys, os; sys.dont_write_bytecode = True; sys.path[:0] = [os.getcwd()]
import numpy as np; from PIL import Image; from pathlib import Path
import 厚, 出细, 屋里走一遍 as 走; import 集市_尾 as 尾
云 = Path(os.getcwd()).parents[2]; 出 = 云 / 'art/sand_town/屋里早中晚/无光'; 游 = 云.parent / 'cloud_steam/art/newlook/areas'; 里 = 厚.里; ID = 厚.ID
真光, 真横, 真put, 真出 = 里.光, 尾.横光, 里.put, 里.出里; 关 = False; 落 = []; 东西 = [None]
def 光(s, p, y1, w, k=.52, dim=1., **q):
    落.append((y1, p[0] + (y1 - p[1]) * k)); 记.append((p, y1, w, k, dim, q))
    if not 关: 真光(s, p, y1, w, k=k, dim=dim, **q)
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
def 一(f):
    global 关, 落_全; o = []
    for 关 in (False, True): 落.clear(); 记.clear(); o.append(f().copy()); 落_全 = list(落); 物 = 东西[0]
    return o[0], o[1], 物, list(记)
import 磨_街 as 磨
def 坯(): a = 磨.压里('pi', A['pi']()[0]['室内']); return a if 关 else 磨.斜光(a)
屋 = {'sand_huaishu/gang': lambda: A['gang']()[0]['室内'], 'sand_huaishu/shu': lambda: A['shu']()[0]['室内'], 'sand_huaishu/pi': 坯, 'sand_ji_s4/liang2': 走.屋四['liang2'][0], 'sand_ji_x4/cha': 走.屋一['cha'][0]}
if __name__ == '__main__':
    import json; 出.mkdir(parents=True, exist_ok=True)
    for n, f in 屋.items():
        块, h = n.split('/'); a, b, 物, 条 = 一(f); q = np.array(Image.open(游 / 块 / 'houses' / h / '室内.png').convert('RGBA')); ox = oy = 0
        if h in ('liang2', 'cha'):
            角 = {'liang2': (10934, 594), 'cha': (10812, 964)}[h]; J = json.loads((云 / f'art/sand_town/沙漠房子/成品/{h}/说明.json').read_text()); ox, oy = J['at'][0] - 角[0], J['at'][1] - 角[1]
        H, W = q.shape[:2]; a, b, 物 = (v[oy:oy + H, ox:ox + W] for v in (a, b, 物)); 变 = (a != b).any(-1) & (q[..., 3] > 0); o = q.astype(int)
        if h == 'cha': 布 = np.s_[:57, 26:78]; 物 = 物.copy(); 物[布] = np.where(物[布] == 245, 250, 物[布])      # 说书的布挡在拱窗前面，光打得到
        o[变, :3] = np.clip(q[变, :3].astype(int) + b[变, :3].astype(int) - a[变, :3].astype(int), 0, 255); 同 = (a[..., :3] == q[..., :3]).all(-1); o[变 & 同, :3] = b[变 & 同, :3]
        for y, x in np.argwhere(变 & ~同):                                      # 脚本里还画着、游戏里早拆出去的（梯子）：拿旁边的墙补
            好 = np.nonzero(同[y] & (q[y, :, 3] > 0))[0]; o[y, x, :3] = b[y, 好[np.abs(好 - x).argmin()], :3]
        o[..., 3] = np.where(q[..., 3] > 127, 物, 0); Image.fromarray(o.astype(np.uint8)).save(出 / (n.replace('/', '_') + '.png'))
        print(n, '变了', int(变.sum()), '里头和游戏一样的', int((变 & 同).sum()), 条, 'off', ox, oy)
