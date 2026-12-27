"""补几处会飞会跑的（sand-touch，12-25）：麻雀、小虫，图和动法都是碎瓦坡那套现成的（touch.gd 的 鸟、小虫），这里只写摆在哪。坐标 = 镇坐标。
python3 -B 小动物.py          写 云/art/sand_town/走着都会动/小动物/touch_动物_<块>.json，拷进 云/planets/data/maps/，再把路径加进 sand_new.json 的 touch
别的脚本 import 它：群(从x, 到x, y) = 看动图用的照抄（touch_things.gd 的 Bird、Bug，数在 data/touch.json）；改那边要改这边"""
import json, math, sys; sys.dont_write_bytecode = True; from pathlib import Path
import numpy as np; from PIL import Image
C = Path(__file__).resolve().parents[4]; S = C / '云/planets'; O = C / '云/art/sand_town/走着都会动/小动物'; sys.path.insert(0, str(S / 'tools')); import fresh
#        哪种    x     大概多高  往哪躲(小虫) 或 1 = 脸朝西(鸟)
放 = [('鸟', 7233, 961, 1), ('鸟', 7249, 961, 0),             # 牲口市口：水桶边上捡草籽
      ('鸟', 3771, 406, 0), ('鸟', 3787, 406, 1),             # 洞口台东：长板尽头，大瓜跟前
      ('鸟', 8411, 958, 0), ('鸟', 8427, 958, 1),             # 驴坡脚：驴吃剩的草籽
      ('鸟', 6506, None, 0),                                  # 上洞口：湿石头上站着一只
      ('小虫', 3872, -1008, 3834),                            # 岔渠口：钻到烂筐底下
      ('小虫', 806, -1119, 760),                              # 下西口：钻进草堆
      ('小虫', 5004, -1548, 4974),                            # 塌井东沿：钻到木箱底下
      # 第二批：轻重第 2 轮反查出来太静的屏。最后写了块的，就停在那一格高，不落到路上
      ('鸟', 5178, -1640, 0, 'sand_qu_s4'), ('鸟', 5241, -1669, 1, 'sand_qu_s4'),     # 塌井东沿：枯树的两根枝上，一低一高
      ('鸟', 4575, -1479, 1, 'sand_qu_s4'),                   # 塌井底：木头堆上
      ('鸟', 6704, -2721, 1, 'sand_lg_kou'),                  # 西崖一台口：栏杆柱头
      ('鸟', 6633, -2895, 0),                                 # 西崖二台：草捆边上捡草籽
      ('鸟', 7738, -2142, 0, 'sand_lg_yao'),                  # 姐妹家梯脚：晾叶架的柱头
      ('鸟', 8107, -3051, 1, 'sand_lg_kou'),                  # 东崖二台：小筐的沿上
      ('鸟', 9132, 36, 1, 'sand_ji_s4'),                      # 灯笼棚右：高架子右头那根柱子顶上
      ('鸟', 8807, 808, 1, 'sand_ji_x4'), ('鸟', 9084, 781, 0, 'sand_ji_x4'),      # 早上东坡底下没人：墩台四那块木台的左沿，船架的横梁
      ('小虫', 10506, 571, 10459)]                            # 菜窖：钻到菜筐底下
新 = json.loads((S / 'data/maps/touch_suiwapo_new.json').read_text()); L = json.loads((S / 'data/maps/sand_lg.json').read_text())['blocks']; 块们 = fresh.blocks(True); 块们 += [b for b in L if b['id'] not in {q['id'] for q in 块们}]
def 落(x, y):
    """离 y 最近的那条能走的路：哪一块、地面多高"""
    best = None
    for b in 块们:
        for p in fresh.walk(b['id'], True)['paths']:
            q = sorted(p['points']); u = x - b['at'][0]
            if p['kind'] in ('ladder', 'lift') or not q[0][0] <= u <= q[-1][0]: continue
            v = float(np.interp(u, *zip(*q))) + b['at'][1]
            if best is None or abs(v - y) < abs(best[2] - y): best = (b['id'], b['at'], v)
    return best
def 摆():
    o = {}
    for k, x, y, z, *架 in 放:
        if 架: id_ = 架[0]; at = next(b['at'] for b in 块们 if b['id'] == id_); v = y
        elif y is None:                                        # 站在 洞口的湿石头 顶上
            b = next(b for b in 块们 if b['id'] == 'sand_lg_yao'); p = next(p for p in fresh.walk('sand_lg_yao', True)['props'] if p['id'] == '洞口的湿石头'); a = np.array(Image.open(S / f"art/newlook/areas/sand_lg_yao/props/{p.get('file', p['id'])}.png").convert('RGBA'))[..., 3] > 0
            c = x - b['at'][0] - p['at'][0]; id_, at, v = b['id'], b['at'], b['at'][1] + p['at'][1] + int(np.flatnonzero(a[:, c])[0]); print('石头', a.shape, '第', c, '列')
        else: id_, at, v = 落(x, y)
        d = dict(kind=k, pic=k, x=x - at[0], y=round(v) - at[1], key=f'{k}@{x}'); d.update({'flip': True} if k == '鸟' and z else {'hole': z - at[0], 'front': True} if k == '小虫' else {}); o.setdefault(id_, (at, []))[1].append(d)
    return o
class 只:
    图 = np.array(Image.open(S / 新['pic'].replace('res://planets/', '')).convert('RGBA'))
    def __init__(s, d, at, 数): s.d = d; s.x = s.X = d['x'] + at[0]; s.y = s.Y = float(d['y'] + at[1]); s.p = 新['pics'][d['pic']]; s.r = 数[d['kind']]; s.t = 0.; s.做 = '在'; s.i = 0; s.脸 = -1 if d.get('flip') else 1; s.v = [0., 0.]; s.啄 = 1.; s.等 = 0.; s.ran = np.random.RandomState(int(s.x)); s.惊 = []
    def 怕(s, x, y, vx, 静): return 静 < 4 and abs(x - (s.X if s.d['kind'] == '小虫' else s.x)) < (s.r.get('fast', 30) if abs(vx) > 170 else s.r['near']) and abs(y - s.y) < 80 and abs(vx) > 20
    def 步(s, f, x, y, vx, 静, 框):
        s.t += f; p = s.p
        if s.d['kind'] == '小虫':
            洞 = s.d['hole'] + s.x - s.d['x']
            if s.做 == '在':
                s.i = int(s.t / .6) % p['idle']
                if s.怕(x, y, vx, 静): s.做 = '跑'; s.t = 0; s.惊.append(round(abs(x - s.X)))
            elif s.做 in ('跑', '回'):
                to = 洞 if s.做 == '跑' else s.x; s.脸 = 1 if to > s.X else -1; k = s.r['speed'] * (1 if s.做 == '跑' else .5) * f; s.X = to if abs(to - s.X) <= k else s.X + s.脸 * k; s.i = p['idle'] + int(s.t / .1) % p['run']
                if s.X == to: s.做 = '洞' if s.做 == '跑' else '在'; s.t = 0; s.等 = s.ran.uniform(*s.r['back'])
            elif s.t > s.等 and abs(x - s.x) > s.r['near'] * 1.6: s.做 = '回'; s.t = 0
            return
        if s.做 == '在':
            s.i = p['idle'] + int((s.t - s.啄) / .1) % p['peck'] if s.t > s.啄 else int(s.t / .8) % p['idle']
            if s.t > s.啄 + .6: s.t = 0; s.啄 = s.ran.uniform(1.5, 6)
            if s.怕(x, y, vx, 静): s.做 = '飞'; s.t = 0; s.脸 = 1 if s.x > x else -1; s.v = [s.脸 * 40., -70.]; s.惊.append(round(abs(x - s.x)))
        elif s.做 == '飞':
            for k, 到 in ((0, s.脸 * 120.), (1, -62 - 14 * math.sin(s.t * 9))): pass
            dx, dy = s.脸 * 120. - s.v[0], -62 - 14 * math.sin(s.t * 9) - s.v[1]; m = math.hypot(dx, dy); k = min(260 * f / max(m, 1e-6), 1); s.v = [s.v[0] + dx * k, s.v[1] + dy * k]; s.X += s.v[0] * f; s.Y += s.v[1] * f; s.i = p['idle'] + p['peck'] + int(s.t / .1) % p['fly']
            if not (框[0] - 14 < s.X < 框[0] + 494 and 框[1] - 14 < s.Y < 框[1] + 284): s.做 = '走了'
    def 画(s, im, X, Y):
        if s.做 in ('洞', '走了'): return
        a, b, w, h, cx, cy = s.p['cells'][s.i]; g = s.图[b:b + h, a:a + w]; u, v = round(s.X) - (cx if s.脸 > 0 else w - 1 - cx) - X, round(s.Y) - cy - Y; g = g if s.脸 > 0 else g[:, ::-1]
        for j, i in zip(*np.nonzero(g[..., 3] > 127)):
            if 0 <= v + j < im.shape[0] and 0 <= u + i < im.shape[1]: im[v + j, u + i] = g[j, i, :3]
def 群(x0, x1, y0, y1): 数 = json.loads((S / 'data/touch.json').read_text()); return [只(d, at, 数) for at, q in 摆().values() for d in q if x0 < d['x'] + at[0] < x1 and y0 < d['y'] + at[1] < y1]
if __name__ == '__main__':
    O.mkdir(parents=True, exist_ok=True)
    for id_, (at, q) in 摆().items():
        xs = [d['x'] for d in q] + [d['hole'] for d in q if 'hole' in d]; ys = [d['y'] for d in q]; r = [min(xs) - 120, min(ys) - 160, max(xs) - min(xs) + 240, max(ys) - min(ys) + 260]
        o = {'_comment': '云/tools/sand_town/走着都会动/小动物.py 生成，不要手改', 'id': '动物_' + id_, 'block': id_, 'pic': 新['pic'], 'props': '', 'dust': False, 'rect': r, 'soil': [[0, '#a97f66', '#8a5f49', '#6b4438']], 'pics': {k: 新['pics'][k] for k in {d['pic'] for d in q}}, 'things': q}
        (O / f'touch_动物_{id_}.json').write_text(json.dumps(o, ensure_ascii=False, indent=1)); print(id_, [(d['kind'], d['x'] + at[0], d['y'] + at[1]) for d in q])
