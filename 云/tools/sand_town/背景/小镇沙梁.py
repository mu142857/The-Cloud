"""鼓楼顶往下爬、往两边走开时，身后那片小镇（凉沟 way 里的 望远、望中、望近）原来是一层层变半透明化掉。
改成近处的地升上来把它盖住：一道沙梁从屏幕底下往上走，梁线以下不画小镇，露出来的就是平时街上看见的那片沙地。
  小镇沙梁.py 图          出 art/sand_town/上下走一遍/小镇沙梁/沙梁.png
  小镇沙梁.py 拼 出.png [时段] [横]   爬梯子（或者走绳桥）十二步。不改凉沟的脚本，只在内存里换掉那几行。
沙梁已经装进 cloud_steam：现在作数的是 cloud_steam/tools/lianggou_make.py 的 way["dune"]，拼 直接照那份画，这里的 几成、落、收住 只留着对照。要改数告诉 sand-build。"""
import sys, types, json, math; from pathlib import Path; import numpy as np; from PIL import Image
H = Path(__file__).resolve().parent; CLOUD = H.parents[2]; 出 = CLOUD / 'art/sand_town/上下走一遍/小镇沙梁'
宽, 高, 速 = 960, 60, (.62, 0)                                          # 图一圈 960 宽，左右接得上；横着比望近(.32)快、比大布(.7)慢
def 圈噪(n, k, seed):
    r = np.random.default_rng(seed); p = r.uniform(-1, 1, k); x = np.arange(n) * k / n; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f); return p[i % k] * (1 - f) + p[(i + 1) % k] * f
顶线 = np.round(9 + 6 * 圈噪(宽, 7, 3) + 2.4 * 圈噪(宽, 23, 4) + .9 * 圈噪(宽, 90, 5)).astype(int)      # 梁顶在图里哪一行
切 = 20                                                                  # 小镇从图里这一行往下不画（一条平的）；梁顶都在它上面，梁身都盖过它
色 = [(243, 205, 172), (229, 181, 152), (221, 170, 143), (225, 175, 147)]     # 朝光的边、梁身、背阴的几片、往下散
晚色 = [(234, 160, 126), (219, 131, 98), (211, 126, 93), (215, 129, 96)]    # 傍晚那片沙地上取的
def 图(色=色, 名='沙梁'):
    a = np.zeros((高, 宽, 4), np.uint8); y = np.arange(高)[:, None]; d = y - 顶线[None]
    def 片(ky, kx, seed): return np.array([圈噪(宽, kx, seed + i // ky) for i in range(高)])
    底 = np.maximum(24 + 11 * 圈噪(宽, 9, 11) + 5 * 圈噪(宽, 31, 12), 切 + 2 - 顶线 + 2 * 圈噪(宽, 41, 13))                    # 梁身往下厚薄不一，底下散成几条长条
    身 = (d >= 0) & (d < 底[None]); 散 = (d >= 0) & (d < 底[None] + 20) & (片(4, 17, 40) > .34)
    a[散] = (*色[3], 255); a[身] = (*色[1], 255); a[身 & (d > 3) & (片(3, 21, 80) > .30)] = (*色[2], 255)
    边厚 = np.clip(np.round(1.5 + 1.3 * 圈噪(宽, 29, 21)), 1, 3); a[(d >= 0) & (d < 边厚[None])] = (*色[0], 255)
    出.mkdir(parents=True, exist_ok=True); Image.fromarray(a).save(出 / f'{名}.png', optimize=True)
杆列 = (261, 699)                                                        # 望檐.png 里，左边两根木杆的右沿、右边两根的左沿
滑 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
沉 = {'望远': 58, '望中': 66, '望近': 40}
def 几成(cx, cy, V, 头=3176):
    """0 = 全在，1 = 全盖住了。竖着往下、横着走开，取大的那个"""
    s = cx - V['ref'][0]; s = 0 if s < 0 and cy < V['leave']['望远']['low'] else abs(s); 直 = lambda a, b, x: min(1, max(0, (x - a) / (b - a)))
    return max(直(头, 3340, cy), 直(380, 620, s))                       # 走绳桥只跟着高度升，横着这一条是给别处那几个高屋顶的
def 装(src):
    """把 lianggou_look.py 里 left 和 halfway 的那几句换成新算法"""
    a = 'for q in V["layers"]:\n                if left(q) <= 0: continue\n                dx, dy = slide(q);'
    assert a in src; src = src.replace(a, a.replace('left(q) <= 0', '梁.露(q, CX, CY, V) <= 0').replace('dx, dy = slide(q);', 'dx, dy = slide(q); dx = 梁.收住(q, dx); dy -= 梁.落(q, CX, CY, V);'))
    d_ = 's = load(q["pic"], int(T * 1000 / q.get("ms", 1000)) % q["cells"], q["cells"]);'; assert d_ in src; src = src.replace(d_, d_ + ' s = 梁.杆(s, q, CX, CY, V);')
    b = 'put(t, s, q["at"][0] - dx, q["at"][1] - dy, left(q))'; assert b in src
    src = src.replace(b, 'put(t, s, q["at"][0] - dx, q["at"][1] - dy, 梁.露(q, CX, CY, V)); t = 梁.盖(t, q, CX, CY, V, night, _L.get("亮", [1, 1, 1]) if night < 1 else [1, 1, 1])')
    c = 'any(left(q) > 0 for q in V["layers"])'; assert c in src; return src.replace(c, '(any(left(q) > 0 for q in V["layers"]) or 梁.几成(CX, CY, V) < 1)')
def 露(q, cx, cy, V):
    k = 几成(cx, cy, V); l = V['leave'][q['with_']]; s_ = cx - V['ref'][0]
    if q['with_'] == '望檐' and cy >= 3105: return 0
    if q['with_'] == '望檐' or s_ < 0 and cy < V['leave']['望远']['low']: return 1 - 滑(*l['x'], 0 if s_ < 0 and cy < l.get('low', -1) else abs(s_))       # 站在沟底、坐在吊篮上：和原来一样
    return (0 if k >= 1 else 1) if '烟' not in q['n'] else 1 - 滑(.1, .55, k)       # 烟本来就是淡的，跟着先散
def 杆(s, q, cx, cy, V):
    """挂大布的四根木杆：不变淡。吊篮快到楼顶那一截（布已经出了画面），左边两根往左、右边两根往右让出去，到楼顶就都在画面外头了"""
    if q['n'] != '望檐' or cy <= 3015: return s
    a = np.array(s); w = a.shape[1]; 左x = q['at'][0] - math.floor((cx - V['ref'][0]) * q['speed'][0] + .5); kv = 滑(3015, 3105, cy); out = np.zeros_like(a)
    dl, dr = round(min(0, -8 - 左x - 杆列[0]) * kv), round(max(0, 486 - 左x - 杆列[1]) * kv)
    if dl > -w // 2: out[:, :w // 2 + dl] = a[:, -dl:w // 2]
    if dr < w // 2: out[:, w // 2 + dr:] = a[:, w // 2:w - dr]
    return Image.fromarray(out)
def 收住(q, dx):
    """望近那张走远了右边不够宽，慢慢收住"""
    return dx if q['n'] != '望近' or dx <= 83 else round(83 + 27 * (1 - math.exp(-(dx - 83) / 27)))
def 落(q, cx, cy, V):          # 从楼顶第一步起匀着沉：屋顶在屏幕上一秒只往下 12 格；原来挤在后半段，一秒 40 格，看得出在掉
    return round(沉[q['with_']] * 几成(cx, cy, V, 3154)) if q['with_'] in 沉 else 0
def 梁顶(cx, cy, V): k = 几成(cx, cy, V); return round(272 + (154 - 272) * (1 - (1 - k) ** 1.35))
def 盖(t, q, cx, cy, V, night, 亮):
    if q['n'] != '望近': return t
    k = 几成(cx, cy, V); y0 = 梁顶(cx, cy, V)
    if k <= 0 or k >= 1: return t
    p_ = [np.array(Image.open(出 / f'{n}.png')).astype(float) for n in ('沙梁', '沙梁_傍晚')]; s = np.roll(p_[0] * (1 - night) + p_[1] * night, -(math.floor((cx - V['ref'][0]) * 速[0] + .5) % 宽), 1)[:, :480]; a = np.array(t)
    扁 = 1 - .75 * 滑(.6, 1, k); 行 = np.minimum((np.arange(高) / 扁).astype(int), 高 + 1); a[max(0, y0 + round(切 * 扁)):] = 0   # 到了远处就压扁，贴上地平线
    for r in range(高):
        if 行[r] < 高 and 0 <= y0 + r < 270:
            c = s[行[r]].astype(float); z = c[:, 3] > 0
            c[:, :3] *= 亮
            a[y0 + r][z] = c[z].round().astype(np.uint8)
    return Image.fromarray(a)
if __name__ == '__main__':
    if sys.argv[1] == '图': 图(); 图(晚色, '沙梁_傍晚'); sys.exit()
    出图, *余 = sys.argv[2:]; 出图 = str(Path(出图).resolve()); 段 = next((x for x in 余 if x in ('noon', 'evening', 'morning')), 'noon'); 横 = '横' in 余; 筐 = '筐' in 余; 原 = '原' in 余 or 'V["dune"]' in (H.parents[2].parent / 'cloud_steam/tools/lianggou_look.py').read_text()      # 沙梁已经装进游戏那份，直接用它的
    sys.path.insert(0, str(H.parent / '把关')); sys.argv = ['x']; import 上下走 as U; L, M = U.L, U.M; V, P, G = M.book(); 自 = sys.modules['__main__']; 文 = M.R / 'tools/lianggou_look.py'; 码 = compile(文.read_text() if 原 else 装(文.read_text()), str(文), 'exec')
    路 = [(8099, -262 + 16 * i) for i in range(12)] if 筐 else [(5440 + 2170 + 26 * i, 2262 - 3445) for i in range(12)] if '沟底' in 余 else [(8080, -88), (8130, -88)] + [(8154 + 34 * i, round(-88 + 34 * i * 238 / 374)) for i in range(10)] if 横 else [(7958, -88 + 17 * i) for i in range(12)]
    if '半' in 余: 路 = 路[::2]
    W = Image.new('RGB', (4 * 484, (len(路) + 3) // 4 * 274))
    for i, (fx, fy) in enumerate(路):
        x, y = L.镜(V, G, fx, fy); sys.argv = [str(文), 出图, str(x - 5440), str(y + 3445), '--脚', str(fx - 5440), str(fy + 3445), '--镇', '--开', '--筐', str(fy + 1183 if 筐 else 0), *(['--时段', 段] if 段 != 'noon' else [])]
        m = types.ModuleType('沟图'); m.__file__ = str(文); m.梁 = 自; exec(码, m.__dict__); a, u, v = L.人(m, {'脚': [fx, fy]}, P); m.person = lambda: (m.dye(Image.fromarray(a), '近') if m.night else Image.fromarray(a), fx - u, fy - v)
        W.paste(m.shot().convert('RGB'), (i % 4 * 484, i // 4 * 274))
    W.save(出图)
