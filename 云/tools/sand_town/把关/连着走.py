"""整体看用：照走路的顺序，每 120 像素拼一屏（作者：一屏一屏看静止的，切换、视差、悬空都查不出来）。镜头算法借 打磨.py，主角是穿大衣的新主角（主角/_design/hero_sim.py，触手自己踩地）。
  python3 -B 连着走.py 单 输出夹              写 输出夹/单.json：每一屏的号、层、脚、镜头
  python3 -B 连着走.py 拍 输出夹 从 到        拍第几屏到第几屏（一次别超过 45 屏，一分钟以内）
  python3 -B 连着走.py 点 输出夹 名字 脚x 脚y [时段]   只拍一处
地上的画居民和路人（和游戏里同一份数据），凉沟的走 lianggou_look.py（带它自己的章鱼）。"""
import json, sys, types; from pathlib import Path
sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[2] / 'art/sand_town/主角/_design')]
import 打磨 as M; from hero_sim import Hero, CO; from PIL import Image; import numpy as np
R = M.R
MOUTH = json.loads((R / 'data/maps/lg_mouth.json').read_text())
def 镜(V, G, x, y):
    """镜头左上角。打磨.py 的 cam 加上凉沟洞口现在的走法（lianggou.gd 的 cam()，2026-12-25 的）"""
    X, Y = M.cam(V, {'veil': {'rect': [0, 0]}, 'at': [1e9, 0]}, x, y); m = MOUTH; (ax, ay), qx, qy = G['at'], x - G['at'][0], y - G['at'][1]
    if qx < -60 or qx > 1760 or qy < m['view'][1] or qy > m['free'][1]: return [X, Y]
    s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a)))); mix = lambda a, b, k: a + (b - a) * k; u = X - ax
    here = mix(max(u, m['open']), u, s(*m['free'], qy)) if qx >= m['open'] else u; w = s(*m['band'][:2], qy) * (1 - s(*m['band'][2:], qy))
    if w > 0: d = min(u, m['stop']); d = mix(min(d, m['hold']), max(d, m['ahead']), s(*m['pull'], qx)); here = mix(here, mix(d, max(u, m['open']), s(*m['slide'], qx)), w)
    return [round(here + ax), Y]
def 单():
    V, P, G = M.book(); o = []
    for a, 层, xs, y in M.站:
        p = [q if isinstance(q, tuple) else (q, y) for q in xs]; 顺 = a != '沟' and all(u[0] < v[0] for u, v in zip(p, p[1:])) and len(p) > 1
        if 顺: X = range(p[0][0], p[-1][0] + 1, 120); p = [(x, float(np.interp(x, *zip(*p)))) for x in X]
        elif a == '沟' and 层 in ('黑道', '水道', '沟底'): p = [(x, float(np.interp(x, *zip(*p)))) for x in range(p[0][0], p[-1][0] + 1, 200)]
        for n, (x, y_) in enumerate(p):
            try: py = M.snap(P, x, y_)
            except AssertionError: continue
            o.append(dict(号=f'{a}_{层}_{n:02d}', 层=层, 脚=[x, py], 镜头=镜(V, G, x, py), 时段='afternoon' if a == '集' else 'noon'))
    return o
def 人(m, q, P):
    x, y = q['脚']; 地 = lambda a: next((v for v in [我地.get(int(a))] if v is not None), y + 500); 我地 = {}
    for a in range(int(x) - 90, int(x) + 91):
        try: 我地[a] = M.snap(P, a, 我地.get(a - 1, y) if a > x else y)
        except AssertionError: pass
    for 实 in (lambda a, b: b >= 地(a), lambda a, b: b >= y):                       # 站在窄边上会掉下去，就改站平地
        h = Hero(实, x, y - 1, 1); [h.step(1 / 60) for _ in range(100)]
        if abs(h.px - x) < 30 and abs(h.py - y) < 30 and all(n == n for l in h.legs for n in l.nodes): break
    return np.array(h.paint(1 / 60)), h.px - CO[0], h.py - CO[1]
def 拍(q, f, P, 主角=True):
    (x, y), (fx, fy) = q['镜头'], q['脚']
    if y < -500 and x + 480 > 5440 or y < -2000:                                    # 凉沟：lianggou_look.py，只把画章鱼那个函数换成新主角
        dark = fx < 6428 and -1645 < fy < -1485; t = R / 'tools/lianggou_look.py'
        A = [f, x - 5440, y + 3445, '--脚', fx - 5440, fy + 3445, *(['--掀', 0] if dark else []), *(['--崖', 1] if fx < 5426 else []), *(['--镇'] if x < 5460 or fy > -900 else []), *q.get('多', [])]
        old = sys.argv; sys.argv = [str(t), *map(str, A)]
        try:
            m = types.ModuleType('沟图'); m.__file__ = str(t); exec(码(t), m.__dict__); a, u, v = 人(m, q, P)
            m.person = lambda: (m.dye(Image.fromarray(a), '近') if m.night else Image.fromarray(a), fx - u, fy - v)
            m.shot().save(f)
        finally: sys.argv = old
        return
    old = sys.argv; sys.argv = ['town_map.py', '屏', str(x), str(y), f, '--newlook', '--时段', q.get('时段', 'noon'), *q.get('多', [])]
    try:
        t = R / 'tools/town_map.py'; m = types.ModuleType('镇图'); m.__file__ = str(t); exec(码(t), m.__dict__); wides = m.wides
        def 前(im, slots, open_):
            if slots == [['最前', 0]] and 主角:
                a, u, v = 人(m, q, P); c = Image.fromarray(a); c = m.dim(c, m.WORLD) if q.get('时段') == 'evening' else c; im.alpha_composite(c, (int(u - m.X0), int(v - m.Y0)))
            wides(im, slots, open_)
        m.wides = 前; dx, dy = x - m.X0, y - m.Y0; m.whole('--进屋' in sys.argv).crop((dx, dy, dx + 480, dy + 270)).convert('RGB').save(f)
    finally: sys.argv = old
_码 = {}
def 码(t): return _码.setdefault(t, compile(t.read_text(), str(t), 'exec'))
if __name__ == '__main__':
    做, 夹, *A = sys.argv[1:]; 夹 = Path(夹).resolve(); 夹.mkdir(parents=True, exist_ok=True)
    if 做 == '单': L = 单(); (夹 / '单.json').write_text(json.dumps(L, ensure_ascii=False)); print(len(L)); import collections; print(collections.Counter(q['号'].rsplit('_', 1)[0] for q in L))
    if 做 == '拍':
        V, P, G = M.book()
        for q in json.loads((夹 / '单.json').read_text())[int(A[0]):int(A[1])]:
            try: 拍(q, str(夹 / (q['号'] + '.png')), P)
            except OSError as e: print('没拍成', q['号'], e)                       # 别的会话正在写那张图
    if 做 == '点':
        V, P, G = M.book(); x, y = int(A[1]), int(A[2]); 拍(dict(脚=[x, M.snap(P, x, y)], 镜头=镜(V, G, x, M.snap(P, x, y)), 时段=A[3] if len(A) > 3 else 'noon'), str(夹 / (A[0] + '.png')), P); print(镜(V, G, x, M.snap(P, x, y)))
