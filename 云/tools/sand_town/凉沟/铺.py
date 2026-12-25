"""铺整条凉沟用的底层。样张是一屏一张画布；这里每样东西都开一小块自己的画布，直接用沟坐标画，再贴到大层上。
K=布(x0,y0,宽,高)：一份画布大小不同的 叶.py，里头的 XX/YY、Q、Ye、line、P 全是沟坐标（远处几层是那一层自己的坐标）。
层坐标：屏幕 x = 层x - 速×(镜头x-1000)，屏幕 y = 层y - 竖速×镜头y。主层（速 1）直接用沟坐标。"""
import sys, types, json, functools; from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import 叶 as Y0; from 叶 import *
_S = (HERE / '叶.py').read_text(); _H = 'MX, MY, CW, CH = 60, 35, 600, 340'; assert _S.count(_H) == 1
def 布(x0, y0, w, h):
    m = types.ModuleType('叶_布'); m.__file__ = str(HERE / '叶.py'); exec(compile(_S.replace(_H, f'MX, MY, CW, CH = {-int(x0)}, {-int(y0)}, {int(w)}, {int(h)}'), '叶_布', 'exec'), m.__dict__); m.x0, m.y0 = int(x0), int(y0); return m
class 层:
    """一张大图。x0,y0 是左上角在这一层里的坐标。"""
    def __init__(s, n, v, vy, x0, y0, w, h, add=False): s.n, s.v, s.vy, s.x0, s.y0, s.w, s.h, s.add = n, v, vy, int(x0), int(y0), int(w), int(h), add; s.a = np.zeros((s.h, s.w, 4), np.uint8)
    def 窗(s, x0, y0, x1, y1):
        """开一扇窗：把那一块原样搬进小画布，画完 贴回。"""
        K = 布(x0, y0, x1 - x0, y1 - y0); q = K.Q('窗'); a, b = s._cut(K, q); q.a[b] = s.a[a]; return K, q
    def _cut(s, K, q):
        h, w = q.a.shape[:2]; x, y = K.x0 - s.x0, K.y0 - s.y0; X0, Y0_, X1, Y1 = max(x, 0), max(y, 0), min(x + w, s.w), min(y + h, s.h); X1, Y1 = max(X1, X0), max(Y1, Y0_); return (slice(Y0_, Y1), slice(X0, X1)), (slice(Y0_ - y, Y1 - y), slice(X0 - x, X1 - x))
    def 贴(s, K, q): a, b = s._cut(K, q); c = q.a[b]; m = c[..., 3] > 127; s.a[a][m] = c[m]
    def 挖(s, K, m): a, b = s._cut(K, types.SimpleNamespace(a=np.zeros(m.shape + (1,)))); s.a[a][m[b]] = 0
    def 屏(s, cx, cy):
        x = int(round(s.v * (cx - 1000) + (1000 if s.v == 1 else 0))) - s.x0; y = int(round(s.vy * cy)) - s.y0; o = np.zeros((270, 480, 4), np.uint8); X0, Y0_, X1, Y1 = max(x, 0), max(y, 0), min(x + 480, s.w), min(y + 270, s.h)
        if X1 > X0 and Y1 > Y0_: o[Y0_ - y:Y1 - y, X0 - x:X1 - x] = s.a[Y0_:Y1, X0:X1]
        return o
段 = dict(沟底=(1990, 2078), 坎一=(2200, 2236), 坎二=(2330, 2366), 坎三=(2472, 2502), 瀑布底=(2606, 2660), 石头缝=(2100, 2560, 1000, 1070))      # 脚边的前景按楼层分组：镜头 y 在这一段才放，离开就往下滑出画面
def 不放(l, cy, cx=None): r = 段.get(l.n.split('_')[-1]); return bool(r) and not (r[0] <= cy <= r[1] and (len(r) < 4 or cx is None or r[2] <= cx <= r[3]))
def 拼(L, cx, cy, miss=False):
    im = np.zeros((270, 480, 3), np.uint8); ok = np.zeros((270, 480), bool)
    for l in L:
        if 不放(l, cy, cx): continue
        if getattr(l, '只', None) and not l.只[0] <= cx <= l.只[1]: continue            # 倒影几层只在泉眼那一段放
        c = l.屏(cx, cy); m = c[..., 3] > 0
        if getattr(l, '罩', None): m = m & l.罩(*np.meshgrid(np.arange(480) + cx, np.arange(270) + cy))      # 水里的东西只在水面的形状里露
        if l.add: im = np.where(m[..., None], np.minimum(255, im.astype(int) + c[..., :3]), im).astype(np.uint8)
        else: im = np.where(m[..., None], c[..., :3], im); ok |= m
    return (im, ~ok) if miss else im
def 表(L, xs, ys, gap=4, fn=None):
    """一格一屏拼成一张。"""
    o = np.zeros((len(ys) * (270 + gap) - gap, len(xs) * (480 + gap) - gap, 3), np.uint8) + np.array(lch(.24, .035, 24), np.uint8)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs): a = 拼(L, x, y); a = fn(a, x, y) if fn else a; o[i * (270 + gap):i * (270 + gap) + 270, j * (480 + gap):j * (480 + gap) + 480] = a
    return o
def 插(y, *t):
    """t=[(y,值或(L,C,h))…]，中间慢慢过渡。"""
    ys = [a for a, _ in t]; v = np.array([np.atleast_1d(b) for _, b in t], float); return np.stack([np.interp(y, ys, v[:, i]) for i in range(v.shape[1])], -1).squeeze()
色相 = lambda y: 插(y, (0, 84), (500, 92), (800, 104), (1100, 113), (1300, 119), (1700, 124), (1850, 127), (2262, 136), (3200, 136))      # 越往下越绿
主光 = lambda x, y: np.clip(np.exp(-(np.clip(np.maximum(1318 - x, x - 2330), 0, 999) / 175)**.95) * 插(y, (0, 1.10), (1040, 1.04), (1700, 1.0), (2000, .92), (2300, .78)), 0, 1)      # 主层上每个地方背后有多亮：亮缝跟着镜头走，中间一大段总在它前头
日 = 1750                                                                              # 主层上这一列往左的东西右边亮，往右的左边亮
def 亮(K): return 主光(K.XX, K.YY)
