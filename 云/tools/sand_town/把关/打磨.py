"""打磨用：同一批镜头每一轮重拍一次（作者 12-24：「要打磨啊……再查很多遍吧」）。镜头在 docs/砂岩星球/打磨/镜头.json，定死了别改，只许往后加。
  python3 -B 打磨.py 输出文件夹             全拍（白天 195 屏加傍晚 20 屏，约五分钟）；后面写编号只拍那几屏，或写 镇/赶/渠/沟/屋/集/晚 拍一片
  python3 -B 打磨.py --定                   按下面的 站 重算镜头.json（只在加镜头时用，已有的编号不许动；屋里和开闸那些不在 站 里，照原样留着）
读的是 cloud_steam 里真接进去的图（town_map.py 屏 --newlook、lianggou_look.py），镜头照 scripts/area.gd 的 cam_at 算，章鱼站在 x=200。居民是旧的，不用看。
屋 = 她进的那一栋（拍法在 打磨_屋里.py；进了屋前景会收，所以不画）；多 = 多给 lianggou_look.py 的参数（--屋 进哪间，--开 闸开了）。
集 = 集市，照下午拍（摊子最全），不画人（人和路人都是旧的，会挡住画）；晚 = 傍晚，和「同」那一屏同一个镜头，镇上没有灯，凉沟有。"""
import json, subprocess, sys, types; from pathlib import Path
sys.dont_write_bytecode = True
R = Path(__file__).resolve().parents[4] / 'cloud_steam'; J = R.parent / '云/docs/砂岩星球/打磨/镜头.json'
MOUTH = json.loads((R / 'data/maps/lg_mouth.json').read_text()); sys.path[:0] = [str(R / 'tools')]; import fresh; from PIL import Image, ImageChops
# 编号前缀 层 [章鱼脚底 x…] 大概的 y（或每个 x 一个）
站 = [('镇', '街面', [-1820, -1460, -1100, -740, -380, -20, 340, 700, 1060, 1420, 1720], 400), ('镇', '窑坡到土坑', [(2080, 288), (2440, 160), (2760, 220), (3040, 398), (3400, 398), (3760, 404)], 0),
      ('镇', '下街屋顶', [(330, 311), (740, 263), (1200, 280), (1600, 304)], 0), ('镇', '上街', [(-100, 180), 260, 620, 980, 1300, (1560, 180)], 180), ('镇', '崖顶晒场', [(1000, 10), 1360, 1720, (2080, 21), (2400, 108)], 10),
      ('镇', '沟底', [(-250, 552)], 0), ('镇', '地窖和土洞', [(180, 514), (540, 507), (900, 507), (1260, 509), (1620, 568), (1980, 606), (2340, 622), (2700, 629), (3060, 631), (3460, 742)], 0),
      ('赶', '赶集路', [(4120, 411), (4480, 402), (4720, 446), (5060, 392)], 0),
      ('渠', '上层', [880, 1240, 1600, 1960, 2320, 2680, 3040, 3400, 3760, 4120, (4540, -1454), 4840, 5200], -1540), ('渠', '上层高处', [(2300, -1660), (2100, -1832)], 0),
      ('渠', '中层', [(2400, -1308), (2800, -1320), (3240, -1331)], 0), ('渠', '水边', [880, 1240, 1600, 1960, 2320, 2680, 3040, 3400, 3760, 4120, 4480, (4840, -1192), (5200, -1201)], -1150), ('渠', '最底下', [(1740, -974), (2220, -993), (3820, -1009), (4260, -1082)], 0),
      ('沟', '黑道', [(5700, -1518), (6100, -1520)], 0), ('沟', '沟口', [(6620, -3011), (7270, -2963), (7900, -3006), (6560, -2765), (8000, -2765), (6700, -2645), (7270, -2609), (7820, -2645), (6700, -2515), (7760, -2429)], 0),
      ('沟', '半腰', [(6700, -2365), (6760, -2205), (7030, -2183), (7300, -2195), (7760, -2265), (6700, -2045), (7760, -2075), (6750, -1885), (7600, -1885), (6950, -1685), (7300, -1785), (6620, -1545), (7500, -1655), (6660, -1415), (7530, -1435)], 0),
      ('沟', '水道', [(5640, -1210), (6000, -1207), (6340, -1213)], 0), ('沟', '沟底', [(6740, -1210), (7100, -1200), (7460, -1192), (7820, -1184), (8040, -1183)], 0), ('沟', '石头缝和干瀑布', [(6560, -1075), (6620, -945), (6690, -785), (6880, -617), (7240, -615), (7400, -615), (7140, -755), (7400, -895), (7720, -1025)], 0),
      ('集', '街上', [(5420, 409), (5860, 400), (6300, 375), (6760, 315), (7220, 297), (7600, 284), (8040, 272), (8480, 283), (8920, 300), (9400, 330), (9860, 390), (10320, 402), (10720, 408)], 0), ('集', '筐落地的绳桥', [(8160, -84)], 0),
      ('集', '桥洞', [(6900, 638), (7360, 638), (7980, 608), (8600, 650), (9160, 670), (10560, 570)], 0), ('集', '河床', [(6900, 952), (7380, 966), (7900, 951), (9060, 958)], 0), ('集', '桥底下', [(7660, 1188), (8200, 1189)], 0)]
晚 = '镇01 镇06 镇09 镇11 镇17 镇24 镇30 镇37 赶02 赶04 渠04 渠12 渠28 沟03 沟24 沟33 沟45 集03 集07 集10'.split()


def book():
    M = json.loads((R / 'data/maps/sand.json').read_text()); L = json.loads((R / 'data/maps/sand_lg.json').read_text()); V = [dict(v) for v in M['views']] + L['views']
    for v in V: v.update(L['view_patch'].get(v['name'], {}))
    P = [[(a + b['at'][0], c + b['at'][1]) for a, c in p['points']] for b in fresh.blocks(True) for p in fresh.walk(b['id'], True)['paths'] if p['kind'] != 'ladder']
    return V, P, L['gou']


def snap(P, x, y):
    Y = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for q in P for a, b in zip(q, q[1:]) if a[0] != b[0] and min(a[0], b[0]) <= x <= max(a[0], b[0])]
    v = min(Y, key=lambda v: abs(v - y), default=None); assert v is not None and abs(v - y) < 45, (x, y, v); return round(v)


def cam(V, G, x, y):
    s = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
    def k(r): dx = max(r[0] - x, 0, x - r[0] - r[2]); dy = max(r[1] - y, 0, y - r[1] - r[3]); return s(1 - dx / 240) * s(1 - dy / 90)
    F = [(k(v['rect']), v['foot']) for v in V if 'foot' in v]; m = max([f[0] for f in F] + [0]); foot = (sum(a * b for a, b in F) + 203 * (1 - m)) / (sum(a for a, _ in F) + 1 - m)
    Q = [(k(v['rect']), v['frame']) for v in V if 'frame' in v and k(v['rect']) > 0]; n = sum(a for a, _ in Q); cx = cy = 0
    for a, f in Q: cx += a / n * min(max(x - 200, f[0]), f[0] + f[2] - 480); cy += a / n * min(max(y - foot, f[1]), f[1] + f[3] - 270)
    m, qx, qy = MOUTH, x - G['at'][0], y - G['at'][1]                             # 凉沟洞口那一截，照 lianggou.gd 的 cam()，数读 lg_mouth.json（12-25 改：原来读的 veil 已经没有了）
    if -60 <= qx <= 1760 and m['view'][1] <= qy <= m['free'][1]:
        r = lambda a, b, v: s((v - a) / (b - a)); mix = lambda a, b, k: a + (b - a) * k; u = round(cx) - G['at'][0]
        here = mix(max(u, m['open']), u, r(*m['free'], qy)) if qx >= m['open'] else u; w = r(*m['band'][:2], qy) * (1 - r(*m['band'][2:], qy))
        if w > 0: d = min(u, m['stop']); d = mix(min(d, m['hold']), max(d, m['ahead']), r(*m['pull'], qx)); here = mix(here, mix(d, max(u, m['open']), r(*m['slide'], qx)), w)
        cx = here + G['at'][0]
    return [round(cx), round(cy)]


def 镇上(q, f):
    """town_map.py 照原样跑，只在画最前面那层以前把章鱼放进去（12-25 改对：以前章鱼贴在前景上面，挡住了也看不出来）。写了时段的不画居民、巡逻和路人。顺便量前景盖住章鱼几成、占屏几成"""
    old = sys.argv; sys.argv = ['town_map.py', '屏', *map(str, q['镜头']), f, '--newlook', *(['--时段', q['时段']] if '时段' in q else [])]
    try:
        t = R / 'tools/town_map.py'; m = types.ModuleType('镇图'); m.__file__ = str(t); exec(compile(t.read_text(), str(t), 'exec'), m.__dict__)
        if '时段' in q: m.crowd = lambda *a: None; m.person = lambda s: (Image.new('RGBA', (1, 1)), 0, 0)
        o = json.loads((R / 'art/octo/octo.json').read_text()); w, h = o['frame']; c = Image.open(R / 'art/octo/octo.png').convert('RGBA').crop((0, 0, w, h)); dx, dy = q['镜头'][0] - m.X0, q['镜头'][1] - m.Y0
        if q.get('时段') == 'evening': c = m.dim(c, m.WORLD)
        at = q['脚'][0] - m.X0 - o['anchor'][0], q['脚'][1] - m.Y0 - o['anchor'][1]; box = (dx, dy, dx + 480, dy + 270); wides = m.wides; before = []
        def 前(im, slots, open_):
            if slots == [['最前', 0]]: im.alpha_composite(c, at); before.append(im.crop(box).convert('RGB'))
            wides(im, slots, open_)
        m.wides = 前; im = m.whole(False).crop(box).convert('RGB'); im.save(f); assert before, 'town_map.py 改过了：找不到画最前面那层的地方'
        d = ImageChops.difference(im, before[0]).convert('L').point(lambda v: 255 * (v > 0)); me = Image.new('L', (480, 270)); me.paste(c.getchannel('A').point(lambda v: 255 * (v > 127)), (at[0] - dx, at[1] - dy)); n = lambda t: t.histogram()[255]
        return round(100 * n(ImageChops.multiply(d, me)) / n(me)), round(100 * n(d) / 129600, 1)
    finally: sys.argv = old


def shoot(q, out):
    if '屋' in q: import 打磨_屋里; 打磨_屋里.J = J; return 打磨_屋里.拍(q['号'], lambda p, a: None if '/jing/前/' in p else 0)[0].save(Path(out) / (q['号'] + '.png'))
    (x, y), (fx, fy) = q['镜头'], q['脚']; f = str(Path(out) / (q['号'] + '.png')); gx, gy = x - 5440, y + 3445
    run = lambda *a: subprocess.run([sys.executable, '-B', *map(str, a)], check=True, stdout=subprocess.DEVNULL, cwd=R)
    if y < -500 and x + 480 > 5440 or y < -2000:
        dark = fx < 6428 and -1645 < fy < -1485; run('tools/lianggou_look.py', f, gx, gy, '--脚', fx - 5440, fy + 3445, *(['--掀', 0] if dark else []), *(['--崖', 1] if fx < 5426 else []), *(['--镇'] if x < 5460 or fy > -900 else []), *q.get('多', []))
        return
    print(q['号'], '前景盖住章鱼 %d%%，占屏 %.1f%%' % 镇上(q, f), flush=True)


if __name__ == '__main__':
    if '--定' in sys.argv:
        V, P, G = book(); N = {}; S = []
        for a, lay, xs, y in 站:
            for p in xs: N[a] = N.get(a, 0) + 1; px, py = p if isinstance(p, tuple) else (p, y); py = snap(P, px, py); S.append({'号': f'{a}{N[a]:02d}', '层': lay, '脚': [px, py], '镜头': cam(V, G, px, py)} | ({'时段': 'afternoon'} if a == '集' else {}))
        S += [q for q in json.loads(J.read_text())['镜头'] if q['号'] not in {s['号'] for s in S}]
        head = J.read_text().split('"镜头": [')[0]; J.write_text(head + '"镜头": [\n' + ',\n'.join(json.dumps(s, ensure_ascii=False) for s in S) + '\n]}\n'); sys.exit(print(len(S), N))
    out, *want = sys.argv[1:]; out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    for q in json.loads(J.read_text())['镜头']:
        if not want or q['号'] in want or q['号'][0] in want: shoot(q, out)
