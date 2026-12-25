"""屋里最近那层前景里会动的拆成零件图（sand-touch，12-25）。拆法全在 镇上会晃.py，这里只写哪几笔、怎么动（照 sand-key 的单子）。图不重画。
  python3 -W ignore -B 屋里会晃.py [件名…]          → art/sand_town/前景/屋里新/会动/{名}_动.png、位置.json（一件换掉 ../位置.json 里同名的那条）
  python3 -W ignore -B 屋里会晃.py 动图 出.gif noon|evening 件名…      贴在自家屋里，滑进来、停稳、晃完
屋里没有风，她走过去也不动：只有滑进来停稳那一下带一下，自己慢慢停。算法和 room_sway.gd 一样，改一边要改另一边。
第几笔是数出来的：屋里新.py 改了笔数就要重数；和原图对不上会停。"""
import sys, json, math; from pathlib import Path; 令 = sys.argv[1:]; sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.argv = ['x']
import numpy as np; from PIL import Image; import 镇上会晃 as 拆法, 屋里新 as 屋
拆法.新 = 屋; 拆法.出处 = 屋.夹 / '会动'; R = lambda a, b: list(range(a, b + 1))
# 件 = 叫什么, 画法, 第几笔, 拴（根）在第几行, 梢最多几格, 一个来回几秒, 停稳以后晚几秒才动。前头的写在前；最多 0 格 = 不动，只是挡在前头
单 = {
    '笼头': [('穗二', '布', R(64, 82), 132, 1.6, .95, .04), ('穗四', '布', R(102, 120), 166, 2, 1.1, .0), ('穗一', '布', R(45, 63), 128, 2, 1.05, .08), ('穗三', '布', R(83, 101), 162, 1.8, 1.0, .14), ('绳头', '布', R(21, 27), 160, 1.2, .8, .06)],
    '谷穗': [('整把', '摆', R(0, 9999), 0, 2, 2.2, .0)],
    '笔杆': [(f'笔{i}', '摆', R(21 + 7 * i, 27 + 7 * i), t, m, p, l) for i, (t, m, p, l) in enumerate(((70, 1.6, 1.1, .0), (68, 1.3, 1.5, .06), (66, 1.8, .9, .03), (63, 1.4, 1.35, .10), (62, 1.7, 1.0, .05), (59, 1.4, 1.55, .12)))] + [('布前', '布', R(71, 78), 66, 1.1, .9, .04), ('布后', '布', R(63, 70), 66, 1.1, 1.0, .12)],
    '羽毛罐': [(f'羽{i}', '草', [2 * i, 2 * i + 1], 134, m, p, l) for i, m, p, l in ((7, .8, .42, .02), (6, .8, .45, .05), (5, .8, .46, .0), (4, 1.2, .56, .04), (3, 1.4, .62, .0), (2, 1.0, .5, .06), (1, 1.3, .58, .02), (0, .9, .48, .08))],
    '叫人铃': [(f'铃{i}', '摆', R(11 + 7 * i, 13 + 7 * i), 77 + 4 * (i % 2), m, p, l) for i, (m, p, l) in enumerate(((2, .8, .0), (2, 1.05, .05), (2, .88, .02), (2.2, 1.25, .08)))] + [('卷簧', '摆', [10, 17, 24, 31], 50, 0, 1, 0)] + [(f'布{i}', '布', [15 + 7 * i, 16 + 7 * i], 64, 1.2, p, l) for i, (p, l) in enumerate(((.7, .10), (.8, .06), (.68, .12), (.76, .03)))],
    '案板': [('压着的', '摆', R(17, 20) + [22], 70, 0, 1, 0)] + [(f'面{i}', '布', [5 + i], 96, 1.1, .7 + .1 * (h / 40), .02 + .045 * (i * 5 % 4)) for i, h in sorted(enumerate((44, 65, 53, 39, 56, 59, 33, 46, 62, 45, 31, 58)), key=lambda q: -(q[0] % 3))],
    '瓦刀柱': [('腰带', '摆', R(17, 25), 108, 1.2, 1.6, .05), ('线坠', '摆', [7, 9], 47, 1.4, 2.4, .0)],
    '钱架': [('链和锁', '摆', R(162, 186), 47, 0, 1, 0), ('断绳', '布', [187], 24, 1.2, .9, .05)] + [(f'串{i}', '摆', R(a, b), 24, 1, p, l) for i, (a, b, p, l) in enumerate(((6, 44, 1.35, .0), (45, 91, 1.55, .07), (92, 122, 1.2, .03), (123, 161, 1.4, .1)))],
    '拉糖': [('糖', '布', R(6, 21), 52, 1.3, 2.4, .0)],
    '拄杖': [('水囊', '摆', R(44, 57), 88, 1.3, 1.5, .0), ('带子', '摆', [42, 43], 60, 0, 1, 0), ('红布', '布', [59, 60], 30, 1.2, .8, .06)],
    '坯轮': [('割坯的线', '布', [16, 17], 124, 1.3, .9, .0)],
    '工牌': [('铁管', '摆', [96, 97], 177, 1.4, 1.2, .0)],
    '信架': [('笔筒', '摆', R(156, 163), 197, 1.3, 1.1, .0)],
    '捶布石': [('绳圈左', '布', [13], 39, 1.1, .6, .0), ('绳圈右', '布', [17], 31, 1.1, .65, .05)],
}
停, 再来, 糙 = .9, .5, .15                                 # 滑到几成算停稳、退到几成算又出去了、不到几格就算停了
def 晃(hang, 边, 秒, fps=60, 停在=0.):
    """每件此刻被带歪几格（梢上）。一格格算过去，和 room_sway.gd 的 _feel() 一样"""
    p = [[0., 0.] for _ in hang['bits']]; 过 = [False] * len(p); dt = 1 / fps
    for k in range(int(round((秒 - 停在) * fps))):
        for n, b in enumerate(hang['bits']):
            if not b.get('kick'): continue
            w = math.tau / b['period']; z = .12 if b['kind'] == '摆' else .18
            if not 过[n] and (k + 1) * dt >= b['late']: 过[n] = True; p[n][1] += 边 * b['kick'] * w * math.exp(z * math.pi / 2)
            p[n][1] -= (w * w * p[n][0] + 2 * z * w * p[n][1]) * dt; p[n][0] += p[n][1] * dt
            if abs(p[n][0]) < 糙 and abs(p[n][1]) < 糙 * w: p[n] = [0., 0.]
    return [q[0] for q in p]
def 摆出(sheet, q, 歪):
    a = np.array(sheet); W, H = q['size']; o = np.zeros((H, W, 4), np.uint8)
    for b, 推 in zip(q['hang']['bits'], 歪):
        cx, cy, w, h = b['cell']; X, Y = b['at']; 长 = max(b['long'], 1)
        for j in range(h):
            u = min(max((b['hold'] - j if b['kind'] == '草' else j - b['hold']) / 长, 0), 1); d = math.floor(推 * (u ** 1.3 if b['kind'] == '布' else u ** 1.7 if b['kind'] == '草' else u) + .5); r = a[cy + j, cx:cx + w]; k = r[:, 3] > 0; o[Y + j, X + d:X + d + w][k] = r[k]
    return o
响 = {('叫人铃', '铃3'): ['cup_clink', -30, 1.35, 1.6]}                  # 快停稳的时候轻轻碰响一声：声音、分贝、音高、停稳几秒以后。别用 clay_bell，那是飞碟和铜铃的，别的声音都会让它
def 拆(n, 位):
    件 = 单[n]; 拆法.单 = {n: (10, [(名, 法, 笔, [], 顶, 0, 0, 0, 多) for 名, 法, 笔, 顶, 多, _, _ in 件], None)}; q = 拆法.拆(n, 位); q.pop('kick'); b = q['hang']['bits']; pad = (q['size'][0] - next(k for k in 位['件'] if k['图'] == f'{n}.png')['size'][0]) // 2
    for (*_, 多, 秒, 晚), k in zip(件, b[::-1]): k.update(period=秒, late=晚); k.setdefault('kick', 0)
    for 谁, k in zip(件, b[::-1]):
        if (n, 谁[0]) in 响: k['ring'] = 响[n, 谁[0]]
    if len(b) > len(件): b[0].update(period=1., late=0., kick=0)
    q['框'] = [q['框'][0] + pad, q['框'][1], q['框'][2] + pad, q['框'][3]]; return q
if __name__ == '__main__':
    f = 拆法.出处 / '位置.json'; 有 = {q['图']: q for q in json.loads(f.read_text())['件']} if f.exists() else {}
    if 令[:1] != ['动图']:
        位 = json.loads((屋.夹 / '位置.json').read_text())
        for n in 令 or 单: q = 拆(n, 位); 有[q['图']] = q
        f.write_text(json.dumps({'_说明': 'tools/sand_town/前景/屋里会晃.py 出的，别手改。一件换掉 ../位置.json 里同名的那条。kick = 停稳那一下梢上带几格，period = 一个来回几秒，late = 晚几秒', '件': list(有.values())}, ensure_ascii=False, indent=1))
    else:
        import 看屋里 as K; 出, 段, *ns = 令[1:]; S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a)))); 景 = []
        for n in ns:
            q = 有[f'会动/{n}_动.png']; r = K.屏(q['屋'], 段, False); 正 = K.站位(q['屋'])[5]; cx, cy = r['镜']; 景.append((np.array(r['全']).astype(float), q, Image.open(屋.夹 / q['图']).convert('RGBA'), round(正 + q['at'][0] - q['ref'] - cx - (cx - 正) * .25), round(q['at'][1] - cy)))
        停在 = next(k / 100 for k in range(200) if S(.5, .95, k / 100 / .78) >= 停); 帧 = []; 列 = min(3, len(景)); 行 = -(-len(景) // 列)
        for t in range(48):
            大 = Image.new('RGB', (列 * 484, 行 * 274), (24, 20, 18)); T = t / 10; 黑 = min(1, T / .78); 来, 亮 = S(.5, .95, 黑), S(.8, 1, 黑)
            for i, (底, q, sheet, X, Y) in enumerate(景):
                边 = -1 if q['从'] == '右' else 1; g = 摆出(sheet, q, 晃(q['hang'], 边, T, 停在=停在) if T > 停在 else [0] * 99); k = q['框']; 走 = [0, min(-(Y + k[3]), 0)] if q['从'] == '上' else [min(-(X + k[2]), 0), 0] if q['从'] == '左' else [max(480 - X - k[0], 0), 0]
                层 = Image.new('RGBA', (480, 270)); 层.paste(Image.fromarray(g), (X + round(走[0] * (1 - 来)), Y + round(走[1] * (1 - 来)))); b = np.array(层); m = b[..., 3] > 0; a = 底.copy(); 夜 = np.array(q['晚色']) if 段 == 'evening' else 1.; a[m] = b[m][:, :3] * (np.array(K.暗[段]) * (1 - 亮) + 亮) * 夜; 大.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (i % 列 * 484, i // 列 * 274))
            帧.append(大)
        帧[0].save(出, save_all=True, append_images=帧[1:], duration=100, loop=0); 帧[-1].save(出.replace('.gif', '_停.png'))
