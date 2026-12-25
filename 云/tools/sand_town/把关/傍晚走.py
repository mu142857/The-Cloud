"""傍晚整颗星球走一遍：每隔大半屏（320 像素）拍一屏，主角站进去，拼成长条。镜头、主角、路人都借 连着走.py。
  python3 -B 傍晚走.py 单 夹               写 夹/单.json，印出每条路第几屏到第几屏
  python3 -B 傍晚走.py 拍 夹 从 到 [中午]   一次别超过 20 屏（一分钟以内）。中午 = 同一批位置拍中午的，存成 号_午.png。没装的先看样子：环境变量 HUAN 换图、WANSE 换傍晚颜色，都是 json；GUANG=70 是沙里的日头落到地平线；CHEN 日头再往下沉几格；JIA 换位置、加新件：{"改": {图名: {at, size, …}}, "加": [[跟在哪张图名后面, {整条}], …]}
  python3 -B 傍晚走.py 拼 夹 从 到 出.png [列] [中午]"""
import sys, json; sys.dont_write_bytecode = True; from pathlib import Path; from PIL import Image, ImageDraw
A = sys.argv[1:]; sys.argv = sys.argv[:1]; import 连着走 as L; M = L.M; np = L.np; 步 = 320
路 = [('街', [(-1820, 400), (1720, 400), (2080, 288), (2440, 160), (2760, 220), (3040, 398), (3760, 404), (4120, 411), (4480, 402), (4720, 446), (5060, 392), (5420, 409), (5860, 400), (6300, 375), (6760, 315), (7220, 297), (7600, 284), (8040, 272), (8480, 283), (8920, 300), (9400, 330), (9860, 390), (10720, 408)]),
      ('顶', [(-100, 180), (1300, 180)]), ('崖', [(1000, 10), (1720, 10), (2080, 21), (2400, 108)]),
      ('洞', [(180, 514), (1260, 509), (1620, 568), (1980, 606), (2700, 629), (3060, 631), (3460, 742)]), ('河', [(6900, 952), (7380, 966), (7900, 951), (9060, 958)]), ('桥', [(6900, 638), (7360, 638), (7980, 608), (8600, 650), (9160, 670)]),
      ('渠上', [(880, -1540), (4120, -1540), (4540, -1454), (5200, -1540)]), ('渠下', [(880, -1150), (4480, -1150), (4840, -1192), (5200, -1201)])]
沟 = [(6620, -3011), (7270, -2963), (7900, -3006), (8000, -2765), (7270, -2609), (6700, -2515), (7760, -2429), (7030, -2183), (7760, -2265), (6700, -2045), (7760, -2075), (6950, -1685), (7500, -1655), (6660, -1415), (7530, -1435), (6740, -1210), (7100, -1200), (7460, -1192), (7820, -1184)]
晚色 = {}          # 试傍晚的颜色：{远景层名、wide 图路径里的一截: [r, g, b]}，不写的照旧。环境变量 WANSE = json 也行
日几成 = 1.0; 光降 = 0             # 沙里那团大光傍晚往下掉几格（最紧那团也跟着走）。环境变量 GUANG，定的是 70；sky.gd、town_map.py 接好以后就不用了
_码 = L.码; _存 = {}
日沉 = {}         # 傍晚日头再往下沉几格，按镜头 x 的折线：{走法: [[x, 格], …]}。环境变量 CHEN = json。sky.gd、town_map.py 接好以后就不用了
加件 = {}; 摆过 = set()
def 摆(W):
    if id(W) in 摆过: return W
    摆过.add(id(W)); o = []
    for w in W:
        n = Path(w['pic']).stem; 新 = w.get('look') != 'old'; o.append({**w, **加件.get('改', {}).get(n, {})} if 新 else w); o += [q for k, q in 加件.get('加', []) if k == n and 新]
    W[:] = o; return W
def 码(t):
    if t.name != 'town_map.py' or not (晚色 or 光降 or 加件 or 日沉): return _码(t)
    if t not in _存:
        s = t.read_text(); g = '84 - r0((y - 181) * .06)'
        if 光降: assert s.count(g) == 1; s = s.replace(g, f'84 + {光降} * LOW - r0((y - 181) * .06)')
        g = '(dx, dy); on(load(q["另"][f"glow{i + 1}"])'
        if 光降: assert s.count(g) == 1; s = s.replace(g, f'(dx, dy); u_ = at(W_["大光"]) * K if i == 0 and "大光" in W_ else 0; k = max(k, u_ * {日几成}); cx, cy = (cx + (at(W_["光三位"]) - cx) * u_, cy + (84 + {光降} * LOW - r0((y - 181) * .06) - cy) * u_) if u_ else (cx, cy); on(load(q["另"][f"glow{{i + 1}}"])')
        for g, h in (('q["下移"] * LOW', f'(q["下移"] + at({日沉!r}.get(how, [[0, 0]]))) * LOW'), ('S["傍晚下移"] * LOW', f'r0((S["傍晚下移"] + at({日沉!r}.get(how, [[0, 0]]))) * LOW)')) if 日沉 else ():
            assert s.count(g) == 1, g; s = s.replace(g, h)
        if 晚色: a = 'def far_tone(l):\n'; assert s.count(a) == 1; s = s.replace(a, a + f'    if l["name"] in {晚色!r}: return {晚色!r}[l["name"]]\n')
        b = 'for w in J["wide"] if J else []:'; assert s.count(b) == 1, b; s = s.replace(b, b.replace('J["wide"]', 'JIA(J["wide"])') + f'\n        w = {{**w, "dusk": next(v for k, v in {晚色!r}.items() if k in w["pic"])}} if "eve" not in w and any(k in w["pic"] for k in {晚色!r}) else w'); _存[t] = compile(s, str(t), 'exec')
    return _存[t]
L.码 = 码
换 = {}            # 没装的图先换上看：{游戏里图路径的结尾: 拿来换的图}。环境变量 HUAN = json
_开 = Image.open
def 开(p, *a, **k): return _开(next((v for q, v in 换.items() if str(p).endswith(q)), p), *a, **k)
Image.open = 开
def 快(m):
    """镇图只染镜头里那一块，画面外的跳过。画出来和原来一格不差（对过），只有傍晚的路人多补了一步变色，一屏从十秒变成几秒"""
    w0, p0 = m['world'], m['put']; x0, y0 = m['CAM'][0], m['CAM'][1]; u0, v0 = int(x0 - m['X0']), int(y0 - m['Y0'])
    def world(t, x, y):
        w = sys._getframe(1).f_locals.get('w')
        if isinstance(w, dict) and ('hang' in w or 'cells' in w): return w0(t, x, y)          # 一整条零件图，不能按屏裁
        a, b, c, d = max(x0 - x, 0), max(y0 - y, 0), min(x0 + 480 - x, t.width), min(y0 + 270 - y, t.height)
        if a >= c or b >= d: return t
        a, b, c, d = int(a), int(b), int(-(-c // 1)), int(-(-d // 1)); o = t.convert('RGBA'); o.paste(w0(o.crop((a, b, c, d)), x + a, y + b), (a, b)); return o
    def put(im, t, x, y, add=False):
        x, y = int(x), int(y)
        if m['TINT'] and sys._getframe(1).f_code.co_name == 'crowd': t = m['dim'](t, m['WORLD'])          # 看图工具没给路人变色，游戏里是变的（sun.wear_pool）
        if im.size != (m['W'], m['H']): return p0(im, t, x, y, add)
        a, b, c, d = max(u0 - x, 0), max(v0 - y, 0), min(u0 + 480 - x, t.width), min(v0 + 270 - y, t.height)
        if a < c and b < d: p0(im, t.crop((a, b, c, d)), x + a, y + b, add)
    灯 = m['morning']
    def morning(im, 层):
        c = im.crop((u0, v0, u0 + 480, v0 + 270)); 留 = m['X0'], m['Y0']; m['X0'], m['Y0'] = x0, y0; 灯(c, 层); m['X0'], m['Y0'] = 留; im.paste(c, (u0, v0))
    m['world'] = world; m['put'] = put; m['morning'] = morning
def 单():
    V, P, G = M.book(); o = []
    for 名, p in 路 + [('沟', None)]:
        点 = 沟 if p is None else [(x, float(np.interp(x, *zip(*p)))) for x in range(p[0][0], p[-1][0] + 1, 步)]; k = len(o)
        for x, y in 点:
            try: y = M.snap(P, x, y)
            except AssertionError: print('踩不着', 名, x, round(y)); continue
            o.append(dict(号=f'{名}{len(o) - k + 1:02d}', 脚=[x, y], 镜头=[int(v) for v in L.镜(V, G, x, y)]))
        print(名, k, len(o))
    return o
_exec = exec
def 执行(c, d): d['JIA'] = 摆; _exec(c, d); 'whole' in d and 'CAM' in d and 快(d)
L.exec = 执行
if __name__ == '__main__':
    import os; 晚色.update(json.loads(os.environ.get('WANSE', '{}'))); 换.update(json.loads(os.environ.get('HUAN', '{}'))); 光降 = int(os.environ.get('GUANG', 0)); 加件.update(json.loads(os.environ.get('JIA', '{}'))); 日沉.update(json.loads(os.environ.get('CHEN', '{}'))); 做, 夹 = A[0], Path(A[1]).resolve(); 夹.mkdir(parents=True, exist_ok=True); 午 = '中午' in A; 尾 = '_午' if 午 else ''
    if 做 == '单': (夹 / '单.json').write_text(json.dumps(单(), ensure_ascii=False))
    else: 批 = json.loads((夹 / '单.json').read_text())[int(A[2]):int(A[3])]
    if 做 == '拍':
        V, P, G = M.book()
        for q in 批:
            if q['号'][0] == '沟': q['多'] = [] if 午 else ['--晚', 1]
            try: L.拍({**q, '时段': 'noon' if 午 else 'evening'}, str(夹 / f"{q['号']}{尾}.png"), P)
            except (OSError, KeyError) as e: print('没拍成', q['号'], repr(e)[:200])
    if 做 == '拼':
        列 = int(A[5]) if len(A) > 5 and A[5].isdigit() else 4; W = Image.new('RGB', (列 * 484, -(-len(批) // 列) * 274)); D = ImageDraw.Draw(W)
        for k, q in enumerate(批):
            f = 夹 / f"{q['号']}{尾}.png"; x, y = k % 列 * 484, k // 列 * 274
            if f.exists(): W.paste(Image.open(f).convert('RGB'), (x, y))
            D.text((x + 4, y + 2), f"{k + int(A[2])} cam {q['镜头'][0]},{q['镜头'][1]}", fill=(0, 255, 0))
        W.save(A[4])
