"""把 沟口、半腰、沟底 的 8b_小东西 拆成一样一张，跟 凉沟.json 的 props 对上号。python3 -B 拆件.py。
每个像素归给离它最近的那样东西；离谁都超过 12 格的留在 8b_剩下.png。拆完拼回去要跟原图一个像素不差。"""
from 件 import *
def 暖(a, 筐身):
    """筐身那几行往下，色相收到 38～74 的暖褐，跟码头的木头、大筐一套。"""
    a = a.copy(); m = a[..., 3] > 0; m[:筐身] = False; u = rgb2lab(a[m][:, :3]); L = u[:, 0]; h = np.radians(np.interp(L, [.2, .5, .9], [38, 54, 82])); C = np.interp(L, [.2, .5, .9], [.044, .070, .062]); a[m, :3] = lab2rgb(np.stack([L, C * np.cos(h), C * np.sin(h)], -1)); return a
def 菜筐(p):
    """码头上等着装的一筐菜：深筐，顶上冒出一堆叶子。码头朝外，光是黄的，从右边来。"""
    from 半腰 import 筐
    l = 层('x', 1, 1, 0, 0, 60, 60); 筐(l, 30, 50, 26, 18, 9, 1); K, q = 窗画(l, 0, 0, 60, 60); r = np.random.RandomState(9); C = [lch(*c) for c in ((.27, .050, 124), (.38, .072, 122), (.50, .092, 116), (.66, .106, 108), (.88, .090, 98))]
    q.a[K.YY[:q.a.shape[0], :q.a.shape[1]] < 32] = 0
    for i, (x, y, R) in enumerate(((21, 31, 5), (38, 31, 5), (30, 29, 6), (25, 28, 5), (35, 28, 5))): m = np.hypot(K.XX - x, (K.YY - y) * 1.15) < R + (K.NZ(3, 3, 20 + i) - .5) * 2; u = ((K.XX - x) - (K.YY - y)) / R; q.put(m, C[1]); q.put(m & (u > .1), C[2]); q.put(m & (u > .8), C[3]); q.put(m & (u < -.8), C[0]); q.put(m & ~shift(m, -1, 0, False) & (u > .3) & (K.NZ(3, 3, 30 + i) > .4), C[4])
    l.a[:] = 0; l.贴(K, q); return 暖(l.a[24:50, 16:44], 筐身=17)
def 绳堆(p):
    """绞盘边盘着的一堆粗绳，三圈摞着，绳头搭在地上。"""
    l = 层('x', 1, 1, 0, 0, 34, 18); K, q = 窗画(l, 0, 0, 34, 18); X, Y = K.XX, K.YY; C = [lch(*c) for c in ((.22, .036, 58), (.36, .054, 64), (.50, .066, 70), (.66, .074, 78), (.90, .064, 90))]
    for y, w in ((14.5, 15), (10, 13), (5.5, 11)): m = (np.abs(X - 16) / w)**3 + (np.abs(Y - y) / 3.2)**3 < 1; q.put(m, C[1]); t = (X + Y * 1.4) % 4.5; q.put(m & (t < 2.6) & (Y < y + 1.5), C[2]); q.put(m & (t < 2.6) & (Y < y + .5) & (X > 18), C[3]); q.put(m & (t < 1), C[0]); q.put(m & ~shift(m, 0, 1, False) & (X > 14) & (t > 1), C[4]); q.put(m & (Y > y + 2), C[0])
    e = ((X - 16) / 7.)**2 + ((Y - 3.6) / 1.5)**2 < 1; q.put(e, C[0]); z = K.line([(28, 13), (31, 16), (33, 16.5)], 2) & (Y < 18); q.put(z, C[2]); l.贴(K, q); return 暖(l.a, 0)
补画 = {'等着装的菜': 菜筐, '绞盘边的绳堆': 绳堆}
O = ROOT / 'art/sand_town/凉沟'; Dj = json.load(open(ROOT / 'docs/砂岩星球/凉沟.json')); bad = 0
for 夹, 块 in (('沟口', 'sand_lg_kou'), ('半腰', 'sand_lg_yao'), ('沟底', 'sand_lg_di'), ('黑道', 'sand_lg_an')):
    J = json.load(open(O / 夹 / '层.json')); 层们 = J.get('从后往前') or J.get('静'); t = [q for q in 层们 if '8b_小东西' in str(q.get('图'))][0]; a = np.array(Image.open(O / 夹 / Path(t['图']).name).convert('RGBA')); X0, Y0 = t['左上']; Y, X = np.nonzero(a[..., 3]); P_ = [p for p in Dj['props'] if p['at'] == 'street' and p['block'] == 块 and (夹 != '黑道' or p['foot'] < 2000)]; d = np.stack([np.maximum(np.maximum(p['left'] - (X + X0), (X + X0) - (p['left'] + p['w'] - 1)), 0) + np.maximum(np.maximum(p['top'] - (Y + Y0), (Y + Y0) - (p['foot'] - 1)), 0) for p in P_]); 谁 = d.argmin(0); 谁[d.min(0) > 12] = -1; F = O / 夹 / '件'; F.mkdir(exist_ok=True); [f.unlink() for f in F.glob('*')]; 表_ = []; 回 = np.zeros_like(a); 空 = []
    for i, p in enumerate(P_):
        m = 谁 == i
        if m.sum() < 12: 空.append(p['id']); 谁[m] = -1; continue
        y0, y1, x0, x1 = Y[m].min(), Y[m].max() + 1, X[m].min(), X[m].max() + 1; q = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); q[Y[m] - y0, X[m] - x0] = a[Y[m], X[m]]; Image.fromarray(q).save(F / f"{p['id']}.png", optimize=True); k = q[..., 3] > 0; 回[y0:y1, x0:x1][k] = q[k]; 表_.append(dict(名=p['id'], 图=f"件/{p['id']}.png", 左上=[int(x0 + X0), int(y0 + Y0)], 宽高=[int(x1 - x0), int(y1 - y0)], 比数据里宽高=[int(x1 - x0 - p['w']), int(y1 - y0 - p['h'])]))
    补 = []
    for n in list(空):                                                                     # 沟底那张里漏画的两样，补成单张
        p = next(q for q in P_ if q['id'] == n)
        if n not in 补画: continue
        q = 补画[n](p); Image.fromarray(q).save(F / f'{n}.png', optimize=True); 表_.append(dict(名=n, 图=f'件/{n}.png', 左上=[int(p['left']), int(p['top'])], 宽高=[q.shape[1], q.shape[0]], 备注='8b_小东西 那张里没有，只有这一张')); 空.remove(n); 补.append(n)
    m = 谁 == -1; 剩 = np.zeros_like(a); 剩[Y[m], X[m]] = a[Y[m], X[m]]; m.any() and Image.fromarray(剩).save(F / '_剩下.png', optimize=True); k = 剩[..., 3] > 0; 回[k] = 剩[k]; 同 = (回 == a).all() or ((回[..., 3] == a[..., 3]).all() and (回[a[..., 3] > 0] == a[a[..., 3] > 0]).all()); bad += not 同
    (F / '件.json').write_text(json.dumps(dict(_说明='左上是沟坐标。_剩下.png 跟 8b_小东西 一样大、同一个左上角，里头是不能碰的零碎。用了这些单张就不要再画 8b_小东西', 件=表_, 没画的=空), ensure_ascii=False, indent=1)); 大 = [(q['名'], q['比数据里宽高']) for q in 表_ if max(map(abs, q.get('比数据里宽高', [0]))) > 10]; print(夹, len(P_), '样，拆出', len(表_), '没画', 空, '补画', 补, '剩下像素', int(m.sum()), '拼回去一样' if 同 else '!! 不一样', '跟数据差得多的', 大)
print('PASS' if not bad else 'FAIL')
