"""第 5 轮的看法（sand-key，12-25）：一屏她站三个地方（屏幕 x 80、240、400，每三分之一的当中），一遍渲完三张，顺带量三样。只读，不改工程。
  python3 -B 站三处.py 夹 从 到 晚|早      夹里要有 单.json（傍晚走.py 单 写的那种）。存 号_左.png、号_中.png、号_右.png、号_空.png（没有她），量的数写进 量_从.json
量：脸盖 = 脸让前头的东西盖住几成；身盖 = 全身盖住几成；融 = 轮廓上有几成和背后一个颜色、分不开；人叠 = 她身上有几成正好叠在别人身上，脸叠 = 脸那块
她画在路人前头、main 8 后头，和游戏里一样（傍晚走.py 画在 main 11 前头，切脸查不出来）"""
import sys, json; sys.dont_write_bytecode = True; from pathlib import Path
A = sys.argv[1:]; 夹 = Path(A[0]).resolve(); 从, 到 = int(A[1]), int(A[2]); 早 = A[3] == '早'; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '把关'))
sys.argv = ['x', '无', str(夹), '0', '0']
import 傍晚走 as D
if 早: sys.argv = ['x', '无', str(夹), '0', '0']; import 早上走      # 傍晚走 读完会把 argv 清掉，再给一次
sys.argv = ['x']; L, M = D.L, D.M
import types, numpy as np; from PIL import Image; from scipy import ndimage as ND
def lab(a):
    c = a[..., :3].astype(float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / [.9505, 1, 1.089]; f = np.where(c > .008856, np.cbrt(c), 7.787 * c + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def 贴(a, x, y):
    o = np.zeros((270, 480, 4), np.uint8); h, w = a.shape[:2]; x, y = int(x), int(y); x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, 480), min(y + h, 270)
    if x0 < x1 and y0 < y1: o[y0:y1, x0:x1] = a[y0 - y:y1 - y, x0 - x:x1 - x]
    return o
def 量(她, 后, 成, 看见, 人群):
    m = 她[..., 3] > 127
    if not m.any(): return None
    ys = np.where(m.any(1))[0]; t, b = ys[0], ys[-1]; Y = np.arange(270)[:, None]; 脸 = m & (Y >= t + 13) & (Y <= t + 29); 全 = m.sum()
    边 = 看见 & ~ND.binary_erosion(看见, iterations=1); 外 = ~m; La = lab(成); w = lambda g, n: ND.uniform_filter(g.astype(float), n); 近 = np.stack([w(La[..., k] * 看见, 3) for k in range(3)], -1) / np.maximum(w(看见, 3), 1e-6)[..., None]; 远 = np.stack([w(La[..., k] * 外, 5) for k in range(3)], -1) / np.maximum(w(外, 5), 1e-6)[..., None]
    差 = np.sqrt((((近 - 远) * [1, .8, .8]) ** 2).sum(-1)); 有 = 边 & (w(外, 5) > .15); 上 = 有 & (Y < t + (b - t) * .72)
    return dict(脸盖=round(float((脸 & ~看见).sum() / max(脸.sum(), 1)), 2), 身盖=round(float((m & ~看见).sum() / 全), 2), 融=round(float((差[上] < 14).mean()) if 上.any() else 1, 2), 差=round(float(np.median(差[上])) if 上.any() else 0, 1), 人叠=round(float((m & 人群).sum() / 全), 2), 脸叠=round(float((脸 & 人群).sum() / max(脸.sum(), 1)), 2))
def 三脚(q, P):
    (cx, cy), (fx, fy) = q['镜头'], q['脚']; r = {}
    for 名, d in (('左', 80), ('中', 240), ('右', 400)):
        y, x, 步 = fy, int(fx), 1 if cx + d > fx else -1; 好 = True; 缺 = 0
        while x != cx + d:
            x += 步
            try: y = M.snap(P, x, y); 缺 = 0
            except AssertionError: 缺 += 1
            if 缺 > 24: 好 = False; break
        if 好 and 缺 == 0 and 20 < y - cy < 268: r[名] = [x, y]
    return r
def 镇(q, P):
    (x, y) = q['镜头']; old = sys.argv; sys.argv = ['town_map.py', '屏', str(x), str(y), 'x.png', '--newlook', '--时段', q['时段'], *q.get('多', [])]; 存 = {}
    try:
        t = L.R / 'tools/town_map.py'; m = types.ModuleType('镇图'); m.__file__ = str(t); L.exec(L.码(t), m.__dict__); wides = m.wides; dx, dy = x - m.X0, y - m.Y0; box = (dx, dy, dx + 480, dy + 270); 取 = lambda im: np.array(im.crop(box).convert('RGB'))
        def 前(im, slots, open_):
            if slots == [['main', 7]]: wides(im, slots, open_); 存['无人'] = 取(im); return
            if slots == [['main', 8]]: 存['后'] = 取(im)
            wides(im, slots, open_)
        m.wides = 前; 成 = 取(m.whole(False)); 后 = 存['后'].astype(int); 变 = 成.astype(int) - 后; 挡 = np.abs(变).sum(-1) > 40; 人群 = np.abs(后 - 存['无人']).sum(-1) > 24; Image.fromarray(成).save(夹 / f"{q['号']}_空.png"); r = {}
        for 名, 脚 in 三脚(q, P).items():
            a, u, v = L.人(m, {**q, '脚': 脚}, P); c = np.array(m.dim(Image.fromarray(a), m.WORLD)) if q['时段'] == 'evening' else a; 她 = 贴(c, u - x, v - y); g = 她[..., 3] > 127; 看见 = g & ~挡; o = 成.copy(); o[看见] = np.clip(她[..., :3].astype(int) + 变, 0, 255)[看见]; Image.fromarray(o.astype(np.uint8)).save(夹 / f"{q['号']}_{名}.png"); r[名] = {**(量(她, 后, o, 看见, 人群) or {}), '脚': 脚}
        return r
    finally: sys.argv = old
def 沟(q, P):
    (x, y) = q['镜头']; t = L.R / 'tools/lianggou_look.py'; r = {}; old = sys.argv
    def 渲(脚, 画):
        fx, fy = 脚; dark = fx < 6428 and -1645 < fy < -1485; sys.argv = [str(t), 'x.png', *map(str, (x - 5440, y + 3445, '--脚', fx - 5440, fy + 3445, *(['--掀', 0] if dark else []), *(['--崖', 1] if fx < 5426 else []), *(['--镇'] if x < 5460 or fy > -900 else []), *q.get('多', [])))]
        m = types.ModuleType('沟图'); m.__file__ = str(t); L.exec(L.码(t), m.__dict__); a, u, v = 人0(m, q | {'脚': 脚}, P); c = m.dye(Image.fromarray(a), '近') if m.night else Image.fromarray(a); m.person = lambda: (c if 画 else Image.new('RGBA', c.size), fx - u, fy - v); im = m.shot().convert('RGB')
        if 早: im = Image.merge('RGB', [w.point(lambda e, k=k: round(e * k)) for w, k in zip(im.split(), 早上走.破晓)])
        return np.array(im), 贴(np.array(c), u - x, v - y)
    人0 = L.人
    try:
        for 名, 脚 in 三脚(q, P).items():
            空, 她 = 渲(脚, False); 成, _ = 渲(脚, True); 看见 = (她[..., 3] > 127) & (np.abs(成.astype(int) - 空).sum(-1) > 6); Image.fromarray(成).save(夹 / f"{q['号']}_{名}.png"); r[名] = {**(量(她, 空, 成, 看见, np.zeros((270, 480), bool)) or {}), '脚': 脚}
        return r
    finally: sys.argv = old
if __name__ == '__main__':
    V, P, G = M.book(); 数 = {}
    for q in json.loads((夹 / '单.json').read_text())[从:到]:
        q['时段'] = 'morning' if 早 else 'evening'; 是沟 = q['镜头'][1] < -500 and q['镜头'][0] + 480 > 5440 or q['镜头'][1] < -2000
        if 是沟: q['多'] = ['--晚', .12] if 早 else ['--晚', 1]
        try: 数[q['号']] = (沟 if 是沟 else 镇)(q, P)
        except (OSError, KeyError) as e: print('没拍成', q['号'], repr(e)[:200])
    (夹 / f'量_{从:03d}.json').write_text(json.dumps(数, ensure_ascii=False)); [print(k, {a: {x: y for x, y in b.items() if x != '脚'} for a, b in v.items()}) for k, v in 数.items()]
