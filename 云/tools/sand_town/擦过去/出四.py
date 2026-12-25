"""身子擦过去会动的第四批（sand-touch，12-25）：补「走过去什么都不应」的屏。凉沟黑道洞口垂下来的两条细树根，暗渠窖水路上挂着的干草捆、靠墙的铁锹
  python3 -B 出四.py       出 云/art/sand_town/擦过去四/
  python3 -B 出四.py 装    再拷进游戏。排在 出三.py 装 后头；area.gd 的 _build_hang 那一行要加上「擦过去四」
怎么抠、怎么收都在 出.py、出二.py。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
_四 = Path(__file__).resolve().parent; exec(compile((_四 / '出二.py').read_text().split('# ---- 沟底：')[0].replace("__file__", "str(_四 / '出二.py')"), str(_四 / '出二.py'), 'exec'))
O = C / '云/art/sand_town/擦过去四'
根色 = [int(c, 16) for c in '624426 503421 462a17 331e12 331e10 77522e 75522e 3d281a 583a1e 5d3f23 4b2f1c 6b4823'.split()]
def 抠根(b, l, 线):
    """线 = [(x, y, 半宽)…]（镇坐标），圈出这一条大概在哪。每一行从最左到最右那格根的颜色都算根（墙不用这几种），露出来的地方拿两旁的墙各翻过来半条补上，石头缝接得上"""
    新, 原, (ax, ay) = 图(b, l); xs, ys, rs = map(np.array, zip(*线)); x0 = int(min(xs - rs)) - 3; g = np.zeros((ys[-1] + 1 - ys[0], int(max(xs + rs)) + 4 - x0, 4), np.uint8); 前 = None
    for j, y in enumerate(range(ys[0], ys[-1] + 1)):
        c, r = np.interp(y, ys, xs), np.interp(y, ys, rs); u = np.arange(round(c - r), round(c + r) + 1); v = y - ay; p = 原[v, u - ax].astype(int); 中 = u[np.isin(p[:, 0] * 65536 + p[:, 1] * 256 + p[:, 2], 根色)]
        if not len(中): continue
        a, e = 中[0], 中[-1] + 1; g[j, a - x0:e - x0] = 原[v, a - ax:e - ax]; 缝 = a + (e - a) * (.5 + .28 * np.sin(y * .7))
        for q in range(a, e): 新[v, q - ax] = 原[v, (a - 1 - (q - a) if q < 缝 else e + (e - 1 - q)) - ax]
    return g, x0, int(ys[0])
# ---- 黑道进洞那一段：两条根垂到她头顶，走过去蹭得到
P = lambda *q: [(5600 + x, -1690 + y, r) for x, y, r in q]
细 = [(抠根('sand_lg_an', 'cliff', P((68, 33, 8), (62, 44, 9), (57, 62, 9), (54, 72, 5), (56, 84, 5), (55, 96, 5), (54, 110, 5), (49, 124, 4), (50, 134, 4))), 1.7, 4., .5, 0.),
      (抠根('sand_lg_an', 'cliff', P((154, 83, 3), (156, 90, 5), (159, 104, 6), (154, 118, 6), (155, 132, 4), (160, 150, 4))), 1.35, 3.6, .5, .1)]
加('dangle', '黑道洞口的细根', 'cliff', 'cliff', 'sand_lg_an', [挂('布', g, x, y, y, 秒, 多, 风, 晚) for (g, x, y), 秒, 多, 风, 晚 in 细])
# ---- 窖水路：干草捆挂在墙上，铁锹靠着墙立着（脚不动，上头磕一下）
x2 = ('sand_qu_x2', 'lower')
加('dangle', '窖水路的干草捆', 'lower', 'lower', 'sand_qu_x2', [挂('布', 抠(*x2, (1958, -1042, 1984, -1000), 都), 1958, -1042, -1036, 1.0, 3., .7)])
_g = 抠(*x2, (2100, -1042, 2122, -988), 都); 加('rooted', '窖水路的铁锹', 'lower', 'lower', 'sand_qu_x2', [扎(_g, 2100, -1042, .45, 2., .16, 0.)], foot=int(-1042 + np.flatnonzero(_g[..., 3].any(1))[-1] + 1))
if __name__ == '__main__': 收('擦过去四')
