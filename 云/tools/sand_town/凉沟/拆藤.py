"""凉沟最靠前、最大的那些藤，从画好的几层里拆出来，由 cloud_steam/scripts/vines.gd 画：她碰到会荡开，没碰到只在风里微微动，根不动。
  python3 -B 拆藤.py      出 踩上去会动/前藤.png（零件）、前藤.json（在哪、拴在哪一行、多长），和不带它们的几层（踩上去会动/抠好的/，lianggou_make.py 读它）
只拆不画，放回去和原来一个像素不差（跑完自己核）。远一点的、贴在崖上的、缠在粗根上的不拆。要加一根：在 藤们 里写一条。"""
import sys; sys.dont_write_bytecode = True
import json, numpy as np; from PIL import Image
from pathlib import Path
O = Path(__file__).resolve().parents[3] / 'art/sand_town/凉沟'; 重 = O.parent / '前景/重画/凉沟'; 出 = O / '踩上去会动'; 节 = 24
块 = dict(沟口=0, 半腰=1040, 沟底=2080)
层们 = dict(后=dict(图='7b_叶', at=[1000, 0], speed=[1, 1], 宽=1760, 块=('沟口', '半腰')), 远=dict(图='10_前景远', at=[-60, 0], speed=[1.25, 1], 宽=2200, 块=('沟口', '半腰', '沟底')), 近=dict(图='12_前景近', at=[-60, 0], speed=[1.6, 1], 宽=2648, 块=('沟口', '半腰')))
# 名字, 层, 框（那一层图里的 x0 y0 x1 y1）, 从哪行拴住（None = 框顶；'绳' = 挂在横绳上，绳下头才算）, 碰着最多荡几格, 风里几格
藤们 = [('桥下一', '后', (470, 815, 545, 1140), 838, 9, 1.2), ('桥下二', '后', (598, 815, 650, 1140), 842, 9, 1.2), ('桥下三', '后', (968, 815, 1042, 1160), 844, 9, 1.2), ('桥下四', '后', (1076, 815, 1116, 1125), 840, 9, 1.2),
        ('左边两根带瓜的', '远', (0, 676, 156, 1594), 720, 12, 1.4), ('架子前两根', '远', (838, 553, 962, 1192), 553, 13, 1.5), ('右边两根', '远', (1455, 553, 1570, 962), 553, 12, 1.4), ('罐子里垂的', '远', (978, 1350, 1124, 1595), 1350, 10, 1.3),
        ('横绳上一丛', '远', (900, 1577, 1078, 2120), '绳', 11, 1.3), ('左边一拱', '远', (0, 1668, 136, 1772), 1668, 5, 1.), ('左下一棵', '远', (500, 1884, 660, 2176), 1884, 7, 1.), ('粗根上一根', '远', (1728, 1800, 1790, 1943), 1800, 8, 1.2),
        ('近处一根', '近', (838, 552, 920, 1152), 552, 14, 1.5), ('近处二根', '近', (628, 552, 700, 1190), 552, 14, 1.5), ('近处右边两根', '近', (1616, 552, 1750, 1110), 552, 13, 1.4), ('大叶子一丛', '近', (524, 1260, 796, 1560), '绳', 6, .9), ('鸟窝', '近', (890, 1260, 1046, 1730), '绳', 8, 1.)]
def 读(夹, n):
    p = 重 / 夹 / f'{n}.png'; return np.array(Image.open(p if p.exists() else O / 夹 / f'{n}.png').convert('RGBA'))
def 整(q):
    a = np.zeros((3153, q['宽'], 4), np.uint8)
    for b in q['块']: t = 读(b, q['图']); a[块[b]:块[b] + len(t)] = t
    return a
def 绳底(a, x0, x1, y0, y1):
    """那根横绳每一列的下沿：从框外两边没挂东西的地方量，中间照弧线补"""
    xs, ys = [], []
    for x in [*range(x0 - 90, x0 - 4, 3), *range(x1 + 4, x1 + 130, 3)]:
        if not 0 <= x < a.shape[1]: continue
        r = np.nonzero(a[y0 - 90:y1, x, 3])[0]
        if len(r) and r[-1] - r[0] < 12: xs.append(x); ys.append(r[-1] + y0 - 90)
    assert len(xs) > 8, (x0, len(xs)); return np.polyval(np.polyfit(xs, ys, 2), np.arange(a.shape[1]))
def 主():
    出们, 图们, 原 = [], [], {k: 整(q) for k, q in 层们.items()}; 剩 = {k: a.copy() for k, a in 原.items()}
    for 名, 层, (x0, y0, x1, y1), 拴, 多, 风 in 藤们:
        a = 剩[层]; m = np.zeros(a.shape[:2], bool); m[y0:y1, x0:x1] = a[y0:y1, x0:x1, 3] > 0
        if 拴 == '绳': 底 = 绳底(a, x0, x1, y0, y1); m &= np.arange(a.shape[0])[:, None] > 底 + 3; 拴 = int(底[x0:x1].mean()) + 6
        Y, X = np.nonzero(m); t, b, l, r = Y.min(), Y.max() + 1, X.min(), X.max() + 1; g = np.where(m[t:b, l:r, None], a[t:b, l:r], 0).astype(np.uint8); a[m] = 0
        边 = m[max(t - 1, 0):b + 1, max(l - 1, 0):r + 1]; 漏 = [int((a[t:b, max(l - 1, 0), 3] > 0).sum()), int((a[t:b, min(r, a.shape[1] - 1), 3] > 0).sum()), int((a[min(b, len(a) - 1), l:r, 3] > 0).sum())]
        中, 半 = [], []
        for y in range(max(拴, t), b + 节, 节):
            c = np.nonzero(m[max(y - 节, t):min(y + 节, b)].any(0))[0]; 中.append(int((c.min() + c.max()) // 2) if len(c) else 中[-1]); 半.append(int((c.max() - c.min()) // 2 + 1) if len(c) else 半[-1])
        出们.append(dict(name=名, layer=层, cell=[0, 0, int(r - l), int(b - t)], at=[int(l), int(t)], hold=int(拴), mid=中, half=半, most=多, blow=风)); 图们.append(g); print(f'{名} {r - l}×{b - t} 拴在 {拴} 旁边还连着 {漏}')
    x = y = h = 0; W = 1100
    for i in sorted(range(len(图们)), key=lambda i: -图们[i].shape[0]):
        g = 图们[i]
        if x + g.shape[1] > W: x, y, h = 0, y + h + 1, 0
        出们[i]['cell'][:2] = [x, y]; x += g.shape[1] + 1; h = max(h, g.shape[0])
    T = np.zeros((y + h, W, 4), np.uint8)
    for d, g in zip(出们, 图们): u, v, w, k = d['cell']; T[v:v + k, u:u + w] = g
    回 = {k: a.copy() for k, a in 剩.items()}
    for d in 出们: u, v, w, k = d['cell']; g = T[v:v + k, u:u + w]; z = g[..., 3] > 0; 回[d['layer']][d['at'][1]:d['at'][1] + k, d['at'][0]:d['at'][0] + w][z] = g[z]
    assert all((回[k] == 原[k]).all() for k in 原), '放回去对不上'
    for k, q in 层们.items():
        for b in q['块']: Image.fromarray(剩[k][块[b]:块[b] + len(读(b, q['图']))]).save(出 / '抠好的' / f"{b}_{q['图']}.png", optimize=True)
    Image.fromarray(T).save(出 / '前藤.png', optimize=True)
    (出 / '前藤.json').write_text(json.dumps(dict(_说明='云/tools/sand_town/凉沟/拆藤.py 出的，别手改。at、hold、mid 是那一层图里的像素；mid、half = 从 hold 起每 24 行一个，藤的正中和半宽', node=节, layers={k: dict(at=q['at'], speed=q['speed']) for k, q in 层们.items()}, vines=出们), ensure_ascii=False, separators=(',', ':'))); print('图', T.shape[1::-1], len(出们), '根，放回去差 0')
if __name__ == '__main__': 主()
