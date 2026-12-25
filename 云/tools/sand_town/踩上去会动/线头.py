"""把全星球画上去的细长东西（绳、扶手、晾衣绳、藤、杆）的两头找出来，看 3 像素里有没有能拴的实物。
往下垂的那头不算；只查横着、斜着的两头，和竖着那种的上头。背后只有崖壁的记成「贴着崖」，要人看一眼。
跑（在 cloud_steam 里）：python3 -B ../云/tools/sand_town/踩上去会动/线头.py [放大图存哪]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as N
ROOT = Path.cwd(); assert (ROOT / 'project.godot').exists()
J = lambda p: json.loads((ROOT / p).read_text()); at = lambda r: ROOT / r.replace('res://', '')
不查 = ('水', '光', '波光', '影', '灯火', '落叶', '草', '鸽子', '烟', '飞絮', '热气', '亮缝', '沙')
def 线头(M, 小=16):
    厚 = N.binary_opening(np.pad(M, 6, mode='edge'), np.ones((5, 5)))[6:-6, 6:-6]; 细 = M & ~厚
    L, n = N.label(细, np.ones((3, 3)))
    for k, s in enumerate(N.find_objects(L), 1):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if max(h, w) < 小: continue
        y, x = np.nonzero(L[s] == k)
        if len(y) > 3.2 * np.hypot(h, w) or len(y) < .6 * max(h, w): continue
        y += s[0].start; x += s[1].start
        if w >= .4 * h: 头 = [(x.min(), '左'), (x.max(), '右')]; 头 = [(int(v), int(np.median(y[x == v])), d) for v, d in 头]
        else: v = y.min(); 头 = [(int(np.median(x[y == v])), int(v), '上')]
        for hx, hy, d in 头:
            if hx < 2 or hy < 2 or hx > M.shape[1] - 3 or hy > M.shape[0] - 3: continue      # 在图边上：接着下一块
            自 = L == k; q = np.s_[max(hy - 3, 0):hy + 4, max(hx - 3, 0):hx + 4]
            yield hx, hy, d, w, h, bool((M[q] & ~自[q]).any())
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
