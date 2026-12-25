"""前景摆在哪儿、出件图、出样张。
  python3 -B 摆.py 件            件图和 件.json → art/sand_town/前景/样张/件/
  python3 -B 摆.py 看 [屏…]      快速看：静图和每隔几格的联排，存草稿区
  python3 -B 摆.py 出            五屏并排 4 倍、动图、180～184 号
  python3 -B 摆.py 查            挡不挡主角、门、人、东西；切口露没露
摆的写法：(件, 章鱼在哪个 x 时, 图的左边在屏幕 x, 图里 y=0 在屏幕 y[, 翻])。越靠后画得越靠前，1.6 的总在 1.25 前头。"""
import json, os; from 件 import *; from concurrent.futures import ProcessPoolExecutor
CLOUD = TT.parents[1]; ART = CLOUD / 'art/sand_town/前景/样张'; DOC = CLOUD / 'docs/一百遍'; BASE = Path(os.environ.get('前景底片', '/private/tmp/claude-501/s/328603083960/scratchpad/底片')); TMP = BASE.parent
Q = (-2, -1, -.5, 0, .5, 1, 2)                           # 七格：歪到最左 … 不动 … 歪到最右
SWAY = [3, 3, 4, 4, 5, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1, 2, 2]; KICK = [4, 5, 6, 6, 5, 4, 3, 2, 1, 1, 2, 3, 4, 4]      # 平时轻轻晃一圈 1.8 秒；被往右带一下，再荡回来
PUT = dict(
    镇西=[('矮草', -1860, 300, 208), ('枯枝', -1860, 130, -6), ('船壳圈', -1597, -8, 2), ('高草', -1400, 420, 176), ('喷口', -1190, 330, 201), ('吊线', -1130, 330, -8), ('近草', -1010, 250, 170), ('撑脚', -930, 196, -20), ('食槽', -760, 130, 222), ('挽具', -700, 150, -20)],
    下街=[('晾绳', -270, 84, -6), ('破缸', -90, 112, 212), ('吊筐', 40, 128, -46), ('席檐', 330, -92, -12), ('罐堆', 330, -14, 214), ('木柱', 330, -34, -20), ('坯架', 600, 416, -14), ('封口缸', 660, 300, 206), ('竹匾', 1000, 250, 178), ('陶铃', 1160, 120, -30), ('柴垛', 1760, 300, 196), ('吊筐', 1790, 300, -40, 1)],      # 大槐树那屏（章鱼在 480～560）整屏空着
    老窑=[('土根', 1790, 210, -20), ('撑木', 2150, 212, -36), ('断砖', 2150, -34, 194), ('窑口', 2620, 8, 0), ('吊钩', 2880, 300, -30), ('地窖缸', 3230, 250, 200, 1)],
    上街=[('大叶', 120, 330, -14), ('花栏', 330, 230, 166), ('招牌', 700, 250, -34), ('鸟笼', 1240, 330, -30), ('罐堆', 1230, 120, 212, 1)],      # 850～940 空着，给粮水铺
    晒场=[('染布', 1060, 40, -52), ('竹匾', 1460, 200, 194, 1), ('枯枝', 2190, 240, -30, 1), ('高草', 2250, 300, 216, 1)],        # 1810～1850 空着
    窑坡=[('瓦垛', 1980, 260, 226), ('坯架', 2130, 200, -30, 1, 110)],
    土坑=[('泥桶担', 2800, 240, -20, 0, 130), ('矮草', 3360, 330, 214, 1), ('独轮车', 3620, 230, 184)],
    地下=[('破缸', -60, 250, 212, 1), ('地窖缸', 420, 40, 198), ('封口缸', 830, 200, 208, 1), ('断砖', 1180, 60, 194, 1)],      # 头顶是街面，不吊东西
    暗渠=[('水草', 150, 60, 150), ('悬石', 210, 330, -26), ('石拱', 520, 200, -34), ('挂绳', 800, 240, -50, 1), ('破盆', 990, 220, 186), ('渔网', 1260, 180, -4),       # 1520～1650 空着
        ('陶管', 1850, 260, -30), ('铁栅', 2061, 330, -10), ('水车', 2480, 300, 152), ('吊灯', 2790, 260, -36), ('破盆', 4330, 200, 186, 1), ('悬石', 4400, 330, -26, 1), ('渔网', 4600, 230, -4, 1), ('水草', 4640, 330, 150, 1),
        ('挂绳', 3090, 330, -50), ('湿石', 3190, 380, 186), ('根帘', 3420, -120, -10), ('粗根', 3420, 366, -30), ('近蕨', 3420, -80, 130), ('根帘', 3800, 220, -26, 1), ('近蕨', 3900, 330, 146, 1), ('湿石', 3990, 330, 196, 1)],
    赶集=[('瓜藤', 4250, 40, 196), ('车轮', 4500, -22, 200), ('篷布', 4500, 236, -6), ('货堆', 4820, 225, 202), ('车辕', 5060, 356, 112), ('瓜藤', 5170, 200, 200, 1)])
暗件 = dict(土根=25)                                     # 要比同一档更暗的
def draw(n):
    it = ITEMS[n]; f = globals()[n]; 档次['现'] = ('地下' if it[0] in ('老窑', '地下', '暗渠') else '') + ('近' if it[1] > 1.5 else '远')
    档次['自己'] = 暗件.get(n)
    if not it[2]: return n, [f(0)]
    if it[2] == '自': return n, [f(q) for q in Q]
    a = f(0); return n, [bend(a, q / 2 * it[3], it[2]) for q in Q]
_C = {}
DT = lambda J: (J[1][3] - J[0][3]) / 150                  # 一格多少秒
TI = lambda f, J: int(f * DT(J) * 10 + 1e-6)               # 第几个 100 毫秒
def cells(n, flip=0, 上=0, 下=0, 名=0):                          # 上、下：照最外一行再接多长（上下坡时镜头竖着走，绳和柱子要够长）
    if not _C.get('全'):
        P = TMP / '件缓存.npz'; stamp = str(max((TT / '前景' / f).stat().st_mtime for f in ('笔.py', '件.py')))
        if P.exists() and str((Z := np.load(P))['stamp']) == stamp: _C.update({k: list(Z[k]) for k in Z.files if k != 'stamp'})
        else:
            with ProcessPoolExecutor(8) as ex: _C.update(dict(ex.map(draw, ITEMS)))
            np.savez(P, stamp=stamp, **{k: np.stack(v) for k, v in _C.items()})
        _C['全'] = 1
    k = (n, int(flip), 上, 下)
    if k not in _C: _C[k] = [np.vstack([np.repeat(a[:1], 上, 0), a, np.repeat(a[-1:], 下, 0)]) for a in ([a[:, ::-1] for a in _C[n]][::-1] if flip else _C[n])]
    return _C[k]
def cam(s, px, J): j = min(J[:-1], key=lambda j: abs(j[3] - px)); return j[0], j[1]
LEGS = '撑木 木柱 粗根 撑脚 篷布 铁栅'.split()          # 从上头一直通到底下的
接着 = dict(镇西=('下街',), 下街=('镇西', '窑坡'), 窑坡=('下街', '土坑', '晒场'), 土坑=('窑坡', '赶集', '晒场'), 晒场=('土坑', '窑坡'), 赶集=('土坑',), 地下=('老窑',), 老窑=('地下',))                # 走到头能看见隔壁那段的前景
def where(s, J, 邻=True):
    o = []
    for z in (s, *(接着.get(s, ()) if 邻 else ())):
        if z != s: J = json.loads((BASE / f'{z}.json').read_text())
        for n, px, x, y, *fl in PUT[z]: 名 = len(fl) > 1; fl = tuple(fl) + (0,) * (3 - len(fl)); cx, cy = cam(z, px, J); lo = y - (UP if n in HANG else 0) + cells(n)[0].shape[0] - 270; fl = (fl[0], fl[1], 60 - lo, 名) if (n not in HANG or n in LEGS) and -1 < lo < 60 and not fl[2] else (*fl, 名); o.append((n, px - 200 if z != '镇西' else max(-2060, px - 200), cy, x, y - (UP if n in HANG else 0) - fl[1], ITEMS[n][1], fl))
    return sorted(o, key=lambda q: q[5])
def 淡(y, h, d):                                           # 镜头比摆的时候高了低了 d：游戏里的 fade_y，露几成
    up, lo = -y, y + h - 270; a = np.clip((d + up) / 16, 0, 1) if up > 0 else np.clip((d + 90) / 30, 0, 1); b = np.clip((lo - d) / 20, 0, 1) if lo > 0 else np.clip((90 - d) / 30, 0, 1); return min(a, b)
def comp(im, W, cx, cy, t=0, me=None, only=None):       # t：第几个 100 毫秒；me：章鱼屏幕 x，贴近的会被带一下
    M = np.zeros((270, 480), int); im = im.copy()
    for k, (n, c0, c1, x, y, v, fl) in enumerate(W):
        C = cells(n, *fl); X, Y = x - round((cx - c0) * v), y - round(cy - c1); h, w = C[0].shape[:2]
        if 淡(y, h, cy - c1) < .5: continue
        if X >= 480 or X + w <= 0 or Y >= 270 or Y + h <= 0: continue
        i = SWAY[(t + k * 5) % len(SWAY)] if len(C) > 1 else 0
        if len(C) > 1 and me is not None and me.get(k) is not None and 0 <= t - me[k] < len(KICK): i = KICK[t - me[k]]
        a = C[i]; j0, j1, i0, i1 = max(0, Y), min(270, Y + h), max(0, X), min(480, X + w); q = a[j0 - Y:j1 - Y, i0 - X:i1 - X]; m = q[..., 3] > 0; im[j0:j1, i0:i1][m] = q[m][:, :3]; M[j0:j1, i0:i1][m] = k + 1
    return im, M
TOUCH = '高草 矮草 近草 近蕨 木柱 罐堆'.split()         # 长在底下、章鱼够得着的草和布
def kicks(W, J):                                         # 每件什么时候被带到：草和矮布的中间走到章鱼身上那一刻
    o = {}
    for k, (n, c0, c1, x, y, v, fl) in enumerate(W):
        if n not in TOUCH: continue
        w = cells(n)[0].shape[1]
        for i, j in enumerate(J[:-1]):
            if x - (j[0] - c0) * v + w / 2 < 215 + 30: o[k] = TI(i, J); break
    return {k: v for k, v in o.items() if v > 0}
def load_(s): return np.load(BASE / f'{s}.npy', mmap_mode='r'), np.load(BASE / f'{s}_章.npy', mmap_mode='r'), json.loads((BASE / f'{s}.json').read_text())
def look(S, step=170, wide_=6):                         # 整条街每隔 step 像素一格，从左到右、从上到下
    for s in S:
        A, O, J = load_(s); W = where(s, J); K = kicks(W, J); F_ = list(range(0, len(J) - 1, max(1, round(step / (J[1][3] - J[0][3]))))); T = Image.new('RGB', (wide_ * 482, -(-len(F_) // wide_) * 272), (20, 16, 18))
        for i, f in enumerate(F_): T.paste(Image.fromarray(comp(A[f], W, J[f][0], J[f][1], TI(f, J), K)[0]), (i % wide_ * 482, i // wide_ * 272))
        T.save(TMP / f'看_{s}.png'); print(s, len(F_), T.size, [round(J[f][3]) for f in F_])
def check(S=None):
    AR = CLOUD.parent / 'cloud_steam/art/areas'; bad = 0
    for s in S or PUT:
        A, O, J = load_(s); W = where(s, J); H = []; cut = {}
        for f, j in enumerate(J[:-1]):
            _, M = comp(A[f], W, j[0], j[1], TI(f, J)); o = O[f]; H.append((M[o] > 0).mean())
            for k, (n, c0, c1, x, y, v, fl) in enumerate(W):      # 图边上被切平的地方露出来没有
                a = cells(n, *fl)[0][..., 3] > 0; X, Y = x - round((j[0] - c0) * v), y - round(j[1] - c1); h, w = a.shape
                if X >= 480 or X + w <= 0 or 淡(y, h, j[1] - c1) < .02: continue
                ya, yb = max(0, -Y), min(h, 270 - Y); X > 0 and a[ya:yb, 0].sum() > 3 and cut.update({n + ' 左沿': 1}); X + w < 480 and a[ya:yb, -1].sum() > 3 and cut.update({n + ' 右沿': 1})
                if 淡(y, h, j[1] - c1) < .98 and Y < 270 and Y + h > 0: cut['半路就淡 ' + n] = cut.get('半路就淡 ' + n, 0) + 1
                if Y > 0 and n in HANG and a[0, max(0, -X):min(w, 480 - X)].any(): cut[n + ' 上沿'] = max(cut.get(n + ' 上沿', 0), Y)
                if Y + h < 270 and a[-1, max(0, -X):min(w, 480 - X)].any() and (n not in HANG or n in ('木柱', '撑木', '粗根', '撑脚', '篷布')): cut[n + ' 下沿'] = max(cut.get(n + ' 下沿', 0), 270 - Y - h)
        H = np.array(H); run = best = 0
        for h in H: run = run + 1 if h > .5 else 0; best = max(best, run)
        kM = comp(A[-1], W, J[-1][0], J[-1][1])[1]; full = [round(float((comp(A[f], W, J[f][0], J[f][1])[1] > 0).mean() * 100)) for f in range(0, len(J) - 1, 16)]; b = best * DT(J) > .5 or any('半路' not in c for c in cut); bad += bool(b)
        print(f"{s}  主角挡住过半最久 {best * DT(J):.2f} 秒，最多挡 {H.max() * 100:.0f}%，定格那屏挡主角 {(kM[O[-1]] > 0).mean() * 100:.0f}%；一路上前景占画面 % {full}；露切口 {cut or '无'}", '  <<<' if b else '')
    print('PASS' if not bad else f'{bad} 屏不合格')
def targets(s):                                          # 不许挡的：门、梯子两头、东西、人。(名, 左, 上, 右, 下)
    AR = CLOUD.parent / 'cloud_steam'; T = []
    if s not in ('暗渠', '赶集'):
        sys.path[:0] = [str(TT / d) for d in ('小东西',)]; import 屏 as P
        for b in P.B.values():
            for q in b['w'].get('paths', []):
                for e in (q['points'][0], q['points'][-1]) if q['kind'] in ('ladder', 'stairs') else (): T.append(('梯口', b['x'] + e[0] - 9, b['y'] + e[1] - 34, b['x'] + e[0] + 9, b['y'] + e[1]))
            for h in b['w'].get('houses', []):
                if 'enter' in h: x, y = b['x'] + h['enter'], b['y'] + max(r[3] for r in h['rooms']); T.append(('门 ' + h.get('name', h['id']), x - 11, y - 38, x + 11, y))
        for q in [dict(q, 名=q['id'], 图=q['f']) for q in P.oldprops() if not q.get('house')] + [dict(q, bx=P.B[q['块']]['x'], by=P.B[q['块']]['y'], 图=P.OUT / f"{q['名']}") for q in P.newlist() if not q.get('house')]:
            t = P.pic(Path(str(q['图']) + '.png'))
            if t: x, y = q['bx'] + q['at'][0], q['by'] + q['at'][1]; T.append((str(q['名']), x, y, x + t.width, y + t.height))
        for q in P.PL['residents'] + P.PL['patrols']:
            if q['area'] in P.B and not q.get('house'): b = P.B[q['area']]; x = b['x'] + q['at']; y = P.floor(x, b['y'] + q['y']); T.append(('人 ' + str(q.get('id', q['who'])), x - 11, y - 40, x + 11, y))
    elif s == '暗渠':
        d = json.loads((CLOUD / 'docs/砂岩星球/暗渠.json').read_text()); T += [(p['id'], p['left'], p['top'], p['left'] + p.get('w', 30), p['foot']) for p in d['props'] if 'left' in p]; T += [('人 ' + p['name'], q['at'] - 11, q['y'] - 40, q['at'] + 11, q['y']) for p in d['people'] for q in p['day'] if 'at' in q and 'house' not in q]; T.append(('堵着的近路 岔渠', 3249, 746, 3279, 786))
        for p in d['paths']:
            if p['kind'] in ('ladder', 'stairs'): T += [('梯口', e[0] - 9, e[1] - 34, e[0] + 9, e[1]) for e in (p['points'][0], p['points'][-1])]
    else:
        D = CLOUD / 'art/sand_town/逆光/陶瓦镇/sand_ganji/props'
        for n, (x, y) in json.loads((D / '位置.json').read_text()).items(): t = Image.open(D / f'{n}.png'); T.append((n, x, y, x + t.width, y + t.height))
    M = {b['id'][5:]: b['at'] for b in json.loads((AR / 'data/maps/sand.json').read_text())['blocks']}       # 跳上去、跳下来落脚的地方
    for b in () if s == '暗渠' else ('ganji',) if s == '赶集' else ('huaishu', 'zhenxi', 'yaopo', 'shaichang', 'tukeng'):
        j = json.loads((AR / f'art/areas/sand_{b}/walk.json').read_text()); bx, by = M[b]; N = j['nodes']
        for m in j['moves']:
            if m['how'] in ('jump', 'drop') and m['b'] in N: x = bx + (m.get('tx') or m['fx']); y = by + N[m['b']][1]; T.append((f"落脚 {m['b']}", x - 14, y - 14, x + 14, y + 2))
    if s == '镇西': T.append(('堵着的近路 红土地', -1960, 366, -1930, 406))
    return T
def near(S=None):                                        # 章鱼站在它跟前（左右 30 以内）时，它露出来的最多有几成；人站着不动也看不见的才算挡
    bad = 0
    for s in S or PUT:
        A, O, J = load_(s); W = where(s, J); T = targets(s); D = []
        MM = [comp(A[f], W, j[0], j[1], TI(f, J))[1] for f, j in enumerate(J[:-1])]; names = [q[0] for q in W]
        for n, x0, y0, x1, y1 in T:
            F_ = [f for f, j in enumerate(J[:-1]) if abs(j[3] - (x0 + x1) / 2) <= 30 and abs(j[2] - y1) < 60]
            if not F_: continue
            r = []
            for f in F_:
                j = J[f]; a, b, c, d = (int(round(v)) for v in (x0 - j[0], y0 - j[1], x1 - j[0], y1 - j[1])); z = MM[f][max(0, b):max(0, min(270, d)), max(0, a):max(0, min(480, c))]; r.append(((z > 0).mean() if z.size else 0, names[np.bincount(z[z > 0]).argmax() - 1] if (z > 0).any() else ''))
            v = np.mean([q[0] for q in r])
            if v > .30: D.append((round(v * 100), n, max(r)[1], round((x0 + x1) / 2)))
        print(s, f'看了 {sum(any(abs(j[3] - (q[1] + q[3]) / 2) <= 30 and abs(j[2] - q[4]) < 60 for j in J[:-1]) for q in T)} 样，站在跟前还被挡三成以上的：', sorted(D, reverse=True) or '无'); bad += bool(D)
    print('PASS' if not bad else 'BAD')
def cops():                                              # 警察要站、要走的地方（镇子坐标）：(名, 从, 到, 脚底)
    w = json.loads((CLOUD.parent / 'cloud_steam/data/world.json').read_text())['planets']['sand']['police']['officers']; M = {b['id']: b['at'] for b in json.loads((CLOUD.parent / 'cloud_steam/data/maps/sand.json').read_text())['blocks']}
    return [(f"{o['id']} {'/'.join(p['when'])}", M[p['area']][0] + p.get('from', p['at']), M[p['area']][0] + p.get('to', p['at']), M[p['area']][1] + p['y']) for o in w for p in o['posts'] if 'house' not in p]
def guard(S=None):                                       # 警察走的整段路：章鱼在哪儿都算一遍，他只要在画面里，眼睛（头那一块）和手电（身前两边）都不许被挡掉三成
    bad = 0
    for s in S or PUT:
        if s == '暗渠': continue
        J = json.loads((BASE / f'{s}.json').read_text())[:-1]; W = where(s, J); names = [q[0] for q in W]
        for n, a, b, y in cops():
            D = {}; seen = 0; Z = np.zeros((270, 480, 3), np.uint8); X = np.arange(a, b + 1, 10)
            for j in J:
                if not any(-10 < x - j[0] < 490 for x in X) or abs(y - j[2]) > 150: continue
                M = comp(Z, W, j[0], j[1], 0)[1]; seen += 1
                for x in X:
                    u, v = int(x - j[0]), int(y - j[1])
                    if not 0 <= u < 480: continue
                    for what, x0, x1, y0, y1 in (('眼睛', -8, 9, -40, -26), ('手电', -26, -8, -30, -16), ('手电', 9, 27, -30, -16)):
                        q = M[max(0, v + y0):max(0, v + y1), max(0, u + x0):max(0, u + x1)]
                        if q.size and (q > 0).mean() > .30: k = names[np.bincount(q[q > 0]).argmax() - 1]; D.setdefault((k, what), {}).setdefault(int(x), []).append(j[3])
            if seen: bad += bool(D); print(s, n, f'{a:.0f}～{b:.0f}', '挡到（章鱼整段走过去，加起来）：' + '；'.join(f'{k}挡{w} 最多 {max(len(v) for v in d.values()) * DT(J):.1f} 秒' for (k, w), d in D.items()) if D else '一直看得见')
    c = {}
    for s in PUT:
        for n, *_ in PUT[s]: c[n] = c.get(n, 0) + 1
    print('用了三次以上的：', {k: v for k, v in c.items() if v > 2} or '无', '；挤满和空着：'); print('PASS' if not bad else 'BAD')
NO = dict(镇西=(180, '镇西飞船'), 下街=(181, '下街面铺'), 老窑=(182, '老窑'), 暗渠=(183, '暗渠大洞'), 赶集=(184, '赶集路石头洞'))
WIDE = {}
def wide(s, f, q):                                       # 换成 stream.gd 的 wide 写法：镜头左边在 ref 时图正好在 at；fade_y 让它在镜头太高太低（下地窖、上屋顶）时淡掉，不露平切口
    (cx, cy), (x, y), (w, h) = q['镜头'], q['屏'], q['大']; ox, oy = (640, -1960) if s == '暗渠' else (0, 0); up, lo = -y, y + h - 270; cx += ox; cy += oy
    fy = [cy - up, cy - up + 16] if up > 0 else [cy - 90, cy - 60]; fy += [cy + lo - 20, cy + lo] if lo > 0 else [cy + 60, cy + 90]
    o = dict(layer='近前' if q['横'] > 1.5 else '最前', pic=f'res://art/front/{f}.png', at=[cx + x, cy + y], size=[w, h], over=['最前', 1 if q['横'] > 1.5 else 0], ref=cx, speed=q['横'], fade_y=fy)
    if '动' in q: o.update(cells=7, sway=q['平时'], strip=f'res://art/front/{f}_动.png'); o.update({'kick': q['碰到']} if '碰到' in q else {})
    for c in range(cx - 500, cx + 500, 7): assert abs((o['at'][0] - c + (c - cx) - int(np.floor((c - cx) * o['speed'] + .5))) - (x - round((c - cx) * q['横']))) <= 1
    WIDE.setdefault(s, []).append(o)
def pieces():                                            # 件图和摆放表。图 = 不动的那一格；动 = 七格横排，从歪到最左到歪到最右
    D = ART / '件'; D.mkdir(parents=True, exist_ok=True); J = {}; use = set()
    for s in PUT:
        W = where(s, load_(s)[2], False); Q_ = []
        for n, c0, c1, x, y, v, fl in W:
            f = n + ('_翻' if fl[0] else '') + ('_长' if fl[3] else ''); C = cells(n, *fl); use |= {f + '.png'}; Image.fromarray(C[3 if len(C) > 1 else 0]).save(D / f'{f}.png'); q = dict(图=f'件/{f}.png', 横=v, 竖=1, 镜头=[int(c0), int(c1)], 屏=[int(x), int(y)], 大=[C[0].shape[1], C[0].shape[0]])
            if len(C) > 1: use |= {f + '_动.png'}; Image.fromarray(np.hstack(C)).save(D / f'{f}_动.png'); q.update(动=f'件/{f}_动.png', 格=7, 平时=SWAY, **({'碰到': KICK} if n in TOUCH else {}))
            Q_.append(q); wide(s, f, q)
        J[s] = Q_
    [p.unlink() for p in D.glob('*.png') if p.name not in use]
    save = lambda n, q, z: (ART / n).write_text(json.dumps(dict(_说明=z, 件=q), ensure_ascii=False, indent=1))
    (ART / '接入_wide.json').write_text(json.dumps({'_说明': '能直接并进 data/maps/sand_jing.json 的 wide；cells/strip/sway/kick 是会动的那几件，stream.gd 现在不认识，见 接入说明.md', **WIDE}, ensure_ascii=False, indent=1))
    T = '镜头左上角在「镜头」时，图的左上角在屏幕「屏」；镜头每走 1，图往回走「横」「竖」。写在前面的画在后头。平时、碰到：每 100 毫秒放哪一格。坐标：'
    save('件.json', [q for z in PUT if z not in ('暗渠', '赶集') for q in J[z]], T + '镇子（槐树下左上角是 0,0）'); save('件_暗渠.json', J['暗渠'], T + '暗渠.json 自己那套'); save('件_赶集.json', J['赶集'], T + '镇子')
RNG = dict(镇西=(-1860, -900), 下街=(-300, 660), 老窑=(1760, 2720), 暗渠=(3060, 4020), 赶集=(4250, 5210))      # 五屏样张各走哪一段
QU = ART.parent / '全镇'
def walkgif(s, a, b, out):                               # 从 a 走到 b 的动图，2 倍
    A, O, J = load_(s); W = where(s, J); K = kicks(W, J); F0 = [f for f, j in enumerate(J[:-1]) if a <= j[3] < b]; R = [comp(A[f], W, J[f][0], J[f][1], TI(f, J), K)[0] for f in F0]; pal = Image.fromarray(np.vstack(R[::max(1, len(R) // 14)])).quantize(256, method=Image.MEDIANCUT, dither=0)
    F_ = [Image.fromarray(r).quantize(palette=pal, dither=0).resize((960, 540), 0) for r in R]; F_[0].save(out, save_all=True, append_images=F_[1:], duration=round(DT(J) * 1000), loop=0, optimize=False)
def gif(s):
    A, O, J = load_(s); W = where(s, J); no, n = NO[s]; walkgif(s, *RNG[s], ART / f'{n}_走三屏.gif'); k = J[-1]; b = A[-1]; a = comp(b, W, k[0], k[1])[0]; P = Image.new('RGB', (3856, 1080), (24, 18, 20)); [P.paste(Image.fromarray(np.asarray(q)).resize((1920, 1080), 0), (x, 0)) for q, x in ((b, 0), (a, 1936))]; P.save(ART / f'{n}_并排_4倍.png'); Image.fromarray(a).save(ART / f'{n}.png'); Image.fromarray(a).save(DOC / f'{no}_前景_{n}.png'); return s
def long(name, S, step=300, col=6):                      # 长缩略图：几段接着排，每隔 step 像素一屏
    T = []
    for s in S: A, O, J = load_(s); W = where(s, J); K = kicks(W, J); d = max(1, round(step / (J[1][3] - J[0][3]))); T += [Image.fromarray(comp(A[f], W, J[f][0], J[f][1], TI(f, J), K)[0]) for f in range(0, len(J) - 1, d)]
    P = Image.new('RGB', (col * 484 - 4, -(-len(T) // col) * 274 - 4), (20, 16, 18)); [P.paste(t, (i % col * 484, i // col * 274)) for i, t in enumerate(T)]; QU.mkdir(exist_ok=True); P.save(QU / f'长图_{name}.png'); return P.size
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == '看': cells('矮草'); look(A[1:] or PUT)
    if A[0] in ('件', '出'): cells('矮草'); pieces()
    if A[0] == '段': print(long(A[1], A[2].split(','))); [walkgif(q.split(':')[0], *map(float, q.split(':')[1:3]), QU / f"走_{q.split(':')[3]}.gif") for q in A[3:]]
    if A[0] == '出':
        with ProcessPoolExecutor(5) as ex: print(list(ex.map(gif, A[1:] or PUT)))
    if A[0] == '查': check(A[1:]); near(A[1:]); guard(A[1:])
