"""把全星球画上去的细长东西（绳、扶手、晾衣绳、藤、杆）的两头找出来，看 3 像素里有没有能拴的实物。
往下垂的那头不算；只查横着、斜着的两头，和竖着那种的上头。背后只有崖壁的记成「贴着崖」，要人看一眼。
跑（在 云/planets 里）：python3 -B ../tools/sand_town/踩上去会动/线头.py [放大图存哪]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as N
ROOT = Path.cwd(); assert (ROOT / 'data/maps/sand.json').exists()
J = lambda p: json.loads((ROOT / p).read_text()); at = lambda r: ROOT / r.replace('res://planets/', '')
不查 = ('水', '光', '波光', '影', '灯火', '落叶', '草', '鸽子', '烟', '飞絮', '热气', '亮缝', '沙')
def 圈(r):
    q = [(dx, -r) for dx in range(-r, r + 1)] + [(r, dy) for dy in range(-r + 1, r + 1)] + [(dx, r) for dx in range(r - 1, -r - 1, -1)] + [(-r, dy) for dy in range(r - 1, -r, -1)]
    return np.array(q)
def 线头(M):
    """就地看：围着一点画方圈，圈上碰到的都细、都在同一侧，这点就是线头。半径 5 看单根绳，半径 10 看两根一起走的（桥的扶手和板）。
    绳要朝上走才算垂下来的那头，不要；朝下走的是桩、杆的顶，也不要。只留横着、斜着的"""
    P = np.pad(M, 24); 厚 = N.binary_opening(P, np.ones((5, 5))); 细 = P & ~厚; 点 = []
    for r in (5, 10):
        C = 圈(r); Z = np.array([(0, 0)])
        for a, b in zip(*np.nonzero(细)):
            箱 = P[a - r:a + r + 1, b - r:b + r + 1]; L, _ = N.label(箱, np.ones((3, 3))) if 箱.sum() < 60 else (None, 0)
            if L is None: continue
            我 = L == L[r, r]; v = 我[C[:, 1] + r, C[:, 0] + r]; n = v.sum()                        # 圈上只数和它连着的
            if not 0 < n <= (4 if r == 5 else 8): continue
            u = C[v] / np.hypot(*C[v].T)[:, None]; d = u.mean(0)
            if np.hypot(*d) < (.93 if r == 5 else .80) or abs(d[0]) < .45: continue
            t = 箱 & ~我
            if t[r - 3:r + 4, r - 3:r + 4].any() or not 细[a - r:a + r + 1, b - r:b + r + 1][我].mean() > .9: continue      # 3 像素里有别的东西，或者本身是一块不是一根
            f = 2.6 * r; q = [P[round(a + d[1] / np.hypot(*d) * t) - 4:round(a + d[1] / np.hypot(*d) * t) + 5, round(b + d[0] / np.hypot(*d) * t) - 4:round(b + d[0] / np.hypot(*d) * t) + 5].any() for t in np.linspace(r, min(f, 19), 5)]
            if all(q): 点.append((b - 24, a - 24, '左' if d[0] > 0 else '右', r, float(np.hypot(*(np.argwhere(我) - r).T).min())))
    出 = []                                                                # 挨着的一堆点只留最靠外的一个
    for q in sorted(点, key=lambda q: q[0] if q[2] == '左' else -q[0]):
        if all(abs(q[0] - o[0]) > 14 or abs(q[1] - o[1]) > 14 or q[2] != o[2] for o in 出): 出.append(q)
    for x, y, d, r, _ in 出:
        if 2 < x < M.shape[1] - 3 and 2 < y < M.shape[0] - 3: yield int(x), int(y), d, r, 0, False
块 = {b['id']: b['at'] for b in J('data/maps/sand.json')['blocks']}
层 = []                                                                    # (名字, 遮罩, 世界左上, 跟地走, 是崖)
def 加(名, p, 左上, 跟地=True, 崖=False, 格=1, 竖=False):
    im = Image.open(p).convert('RGBA'); a = np.array(im)[..., 3] > 0
    if 格 > 1: a = a[:a.shape[0] // 格] if 竖 else a[:, :a.shape[1] // 格]
    层.append((名, a, tuple(map(round, 左上)), 跟地, 崖))
for b, o in 块.items():
    d = ROOT / f'art/newlook/areas/{b}'
    for f in ('cliff', 'lower', 'main', 'upper'):
        if (d / f'{f}.png').exists(): 加(f'{b}/{f}', d / f'{f}.png', o, 崖=f == 'cliff')
    w = ROOT / f'art/areas/{b}/walk.json'
    for q in json.loads(w.read_text()).get('props', []) if w.exists() else []:
        f = d / f"props/{q['id']}.png"
        if f.exists() and q.get('zone') != 'indoor': 加(f"{b}/{q['id']}", f, (o[0] + q['at'][0], o[1] + q['at'][1]))
for q in J('data/maps/sand_jing.json')['wide']:
    if q.get('look') == 'old' or q.get('eve') or any(k in q['layer'] for k in 不查) or not at(q['pic']).exists(): continue
    im = Image.open(at(q['pic'])); g = q.get('cells') or (q.get('sheet') or [0, 1])[1]
    if 'hang' in q or 'sheet' in q: continue                              # 零件散着放，由 swing.py 接，线头在那边
    加(q['layer'], at(q['pic']), q['at'], 'speed' not in q, 格=g if im.width > q['size'][0] or im.height > q['size'][1] else 1, 竖=im.height > q['size'][1])
G = J('data/maps/sand_lg.json')['gou']
for k in ('far', 'front', 'still'):
    for q in G[k]:
        if any(z in q['n'] for z in 不查): continue
        加(f"沟/{q['n']}", at(q['pic']), (q['at'][0] + G['at'][0], q['at'][1] + G['at'][1]), k == 'still', 格=q.get('cells', 1), 竖=True)

出 = []; 几 = 0
for i, (n, M, o, 地, 崖) in enumerate(层):
    for x, y, d, w, h, ok in 线头(M):
        几 += 1
        if ok: continue
        X, Y = x + o[0], y + o[1]; 有 = False; 靠 = False
        for j, (m, A, p, 地2, 崖2) in enumerate(层):
            if j == i or not (地 and 地2): continue
            u, v = X - p[0], Y - p[1]
            if -3 <= u < A.shape[1] + 3 and -3 <= v < A.shape[0] + 3 and A[max(v - 3, 0):v + 4, max(u - 3, 0):u + 4].any():
                if 崖2: 靠 = True
                else: 有 = True; break
        if not 有: 出.append(dict(层=n, 图里=[x, y], 世界=[X, Y], 头=d, 宽高=[w, h], 背后='崖' if 靠 else '空', 地=地))
print(len(层), '层，查了', 几, '个头，没着落的', len(出))
Path(sys.argv[1] if len(sys.argv) > 1 else '线头.json').write_text(json.dumps(出, ensure_ascii=False, indent=0))
