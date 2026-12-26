"""每间屋她站左、中、右三个地方（有楼上的，楼上也站中间一次），整屏 480×270，顺带量四样。外头压暗、屋里前景、那个时辰的光都算上。只读，不开 Godot。跟着前墙没了的挂件（件.json 里 front@哪栋 的，像布庄的白布）进了屋就不画。
  GT_R=哪份工程 python3 -W ignore -B 屋里三处.py 出夹 早|中|晚 从 到      存 屋NN_左/中/右/上.png、屋NN_空.png（没有她），数写进 量_段_从.json
站的地方：屋里那条地面从左到右的 1/6、1/2、5/6。融、脸盖和 站三处.py 是一套量法"""
import sys, json, copy, os; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent
出 = Path(sys.argv[1]).resolve(); 出.mkdir(parents=True, exist_ok=True); 段 = sys.argv[2]; 从, 到 = int(sys.argv[3]), int(sys.argv[4])
sys.path[:0] = [str(H.parent / '沙漠房子')]; sys.argv = ['x', str(出)] + {'早': ['--早上'], '中': [], '晚': ['--傍晚']}[段]
import 推门走一遍 as T; L, D, M = T.L, T.D, T.M; import numpy as np; from PIL import Image; from scipy import ndimage as ND
import hang_rest as HR; _停 = HR.still; 墙挂 = set()
def 停着(name, x0, y0, w, h_, off=(), layer='main', also=()): return _停(name, x0, y0, w, h_, (*off, *墙挂), layer, also)
HR.still = 停着
def 挂件(key): return {d['name'] for f in HR.FOLDERS.values() if (f / '件.json').exists() for d in json.loads((f / '件.json').read_text())['things'] if d.get('layer', '') == 'front@' + key}
def lab(a):
    c = a[..., :3].astype(float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / [.9505, 1, 1.089]; f = np.where(c > .008856, np.cbrt(c), 7.787 * c + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def 量(m, 空, 成):
    看见 = m & (np.abs(成.astype(int) - 空).sum(-1) > 6); ys = np.where(m.any(1))[0]
    if not len(ys): return {}
    t, b = ys[0], ys[-1]; Y = np.arange(270)[:, None]; 脸 = m & (Y >= t + 13) & (Y <= t + 29); La, Lb = lab(成), lab(空); w = lambda g, n: ND.uniform_filter(g.astype(float), n); 边 = 看见 & ~ND.binary_erosion(看见); 外 = ~m
    近 = np.stack([w(La[..., k] * 看见, 3) for k in range(3)], -1) / np.maximum(w(看见, 3), 1e-6)[..., None]; 远 = np.stack([w(La[..., k] * 外, 5) for k in range(3)], -1) / np.maximum(w(外, 5), 1e-6)[..., None]
    差 = np.sqrt((((近 - 远) * [1, .8, .8]) ** 2).sum(-1)); 上 = 边 & (w(外, 5) > .15) & (Y < t + (b - t) * .72)
    return dict(脸盖=round(float((脸 & ~看见).sum() / max(脸.sum(), 1)), 2), 身盖=round(float((m & ~看见).sum() / m.sum()), 2), 融=round(float((差[上] < 14).mean()) if 上.any() else 1, 2), 差=round(float(np.median(差[上])) if 上.any() else 0, 1), 脸背后差=round(float(abs(La[..., 0][脸].mean() - Lb[..., 0][脸].mean())), 1))
def 地(h):
    """屋里每一层地面：[(左, 右, 高)]，从下往上"""
    o, r = h['o'], h['rooms']; 层 = []
    for p in h['w']['paths']:
        if p['kind'] in ('ladder', 'rope', 'climb'): continue
        q = np.array(p['points'], float) + o
        for a in r:
            for i in range(len(q) - 1):
                x0, x1 = sorted((q[i, 0], q[i + 1, 0])); x0, x1 = max(x0, a[0]), min(x1, a[2]); y = float(np.interp((x0 + x1) / 2, *zip(*sorted(map(tuple, q[i:i + 2])))))
                if x1 - x0 > 6 and a[1] + 20 < y <= a[3] + 6: 层.append((x0, x1, y))
    出_ = []
    for x0, x1, y in sorted(层, key=lambda v: -v[2]):
        for e in 出_:
            if abs(e[2] - y) < 26: e[0] = min(e[0], x0); e[1] = max(e[1], x1); break
        else: 出_.append([x0, x1, y])
    底 = max(a[3] for a in r); x0, x1 = min(a[0] for a in r), max(a[2] for a in r)
    if not 出_ or abs(出_[0][2] - 底) > 30: 出_.insert(0, [x0, x1, h['y']])      # 走线没写进屋里那几格的，就用门口那个高
    return 出_
def 站(h, x, y, 脸):
    h2 = dict(h, x=float(round(x)), y=float(y)); go = L.Go(h2, 脸, wait=1.6, out=.02); return h2, L.at(go, 1.58)
def 拍(h, x, y, 脸):
    h2, s = 站(h, x, y, 脸); im, cam = D.格(h2, s); 成 = np.array(im.convert('RGB')); a = L.draw_her(s); b = s['body']; X, Y = int(b.px) - 92 - cam[0], int(b.py) - 100 - cam[1]
    old = L.draw_her; L.draw_her = lambda q: np.zeros_like(old(q)); im0, _ = D.格(h2, s); L.draw_her = old; 空 = np.array(im0.convert('RGB')); m = np.zeros((270, 480), bool); ys, xs = np.nonzero(a[..., 3] > 127); ys, xs = ys + Y, xs + X; ok = (ys >= 0) & (ys < 270) & (xs >= 0) & (xs < 480); m[ys[ok], xs[ok]] = True
    return 成, 空, cam, m
if __name__ == '__main__':
    K = list(L.BOOK['houses']); 数_ = {}
    for i in range(从, min(到, len(K))):
        h = L.house(K[i], 0); 墙挂.clear(); 墙挂.update(挂件(K[i])); M.备(h); 号 = f'屋{i + 1:02d}'; 层 = 地(h); r = {'屋': K[i], '名': h['name'], '层': 层, 'box': h['box'], 'rooms': h['rooms']}
        if not 层: print(号, h['name'], '没找到地面'); continue
        a, b, y = 层[0]; 点 = [('左', a + (b - a) / 6, y, 1), ('中', (a + b) / 2, y, 1), ('右', b - (b - a) / 6, y, -1)] + [('上' + str(n) * (n > 1), (q[0] + q[1]) / 2, q[2], 1) for n, q in enumerate(层[1:], 1)]
        for 名, x, y, 脸 in 点:
            try: 成, 空, cam, m = 拍(h, x, y, 脸)
            except Exception as e: print(号, 名, repr(e)[:200]); continue
            Image.fromarray(成).save(出 / f'{号}_{名}.png'); r[名] = 量(m, 空, 成) | {'镜': cam, '脚': [round(x), round(y)]}
            if 名 == '中': Image.fromarray(空).save(出 / f'{号}_空.png')
        数_[号] = r; print(号, h['name'], [(k, v.get('融'), v.get('脸盖'), v.get('脸背后差')) for k, v in r.items() if isinstance(v, dict)], flush=True)
    (出 / f'量_{从:02d}.json').write_text(json.dumps(数_, ensure_ascii=False, default=float))
