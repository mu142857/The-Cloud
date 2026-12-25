"""前景挡不挡人：沿能走的路每 6 格算一次镜头，量她身上（18×60）被每件前景挡住几成。八成以上算看不见，连着多长就是走过去多久看不见（一秒走 150 格）。
python3 -B 看得见人.py [最短几格，默认 40] [挡几成算，默认 .8]      没装进游戏的（会动.json）也算。几十秒"""
import json, sys; import numpy as np; from pathlib import Path; from collections import defaultdict; from PIL import Image
根 = Path(__file__).resolve().parents[4]; C = 根 / 'cloud_steam'; 短 = int(sys.argv[1]) if len(sys.argv) > 1 else 40; 线 = float(sys.argv[2]) if len(sys.argv) > 2 else .8; sys.argv = ['x']
sys.path[:0] = [str(C / 'tools'), str(根 / '云/tools/sand_town/把关'), str(Path(__file__).parent)]
import 连着走 as L, fresh, swing, 放回看 as F
V, _, G = L.M.book()
def 件们():
    for q in json.loads((C / 'data/maps/sand_jing.json').read_text())['wide']:
        if 'fade_y' not in q or q.get('look') == 'old' or 'with' in q or q.get('eve') or q['speed'] <= 1: continue
        p = C / q['pic'][6:]
        if p.stem in F.A: q = {**q, **{k: F.A[p.stem][k] for k in ('at', 'fade_y')}}      # 会动.json 改过、还没重跑装图的，按新位置
        if p.exists(): yield p.stem, q, p
    for q in json.loads((C / 'data/maps/sand_lg.json').read_text())['gou']['front']:      # 凉沟的，坐标是沟坐标，换成镇上的
        if q['speed'][0] > 1: yield '凉沟·' + q['n'], {**q, '沟': True, 'speed': q['speed'][0], 'fade_y': [-1e9, -1e9, 1e9, 1e9]}, C / q['pic'][6:]
    有 = {Path(q['pic']).stem for q in json.loads((C / 'data/maps/sand_jing.json').read_text())['wide']}
    for n, q in F.A.items():
        if n not in 有: yield n + '（没装）', q, F.件夹 / f'{"会动/" if n.endswith("_动") else ""}{n}.png'
def 罩(q, p):
    im = Image.open(p).convert('RGBA'); w, h = q['size']
    return np.asarray(swing.pose(im, (w, h), q['hang'], flat=0) if 'hang' in q else im.crop((0, 0, w, h)))[..., 3] > 0
def 路():
    for b in fresh.blocks(True):
        for l in fresh.walk(b['id'], True)['paths']:
            q = [(x + b['at'][0], y + b['at'][1]) for x, y in l['points']]; o = []
            for a, c in zip(q, q[1:]): k = max(1, int(max(abs(a[0] - c[0]), abs(a[1] - c[1])) // 6)); o += [(a[0] + (c[0] - a[0]) * i / k, a[1] + (c[1] - a[1]) * i / k) for i in range(k)]
            o.append(q[-1]); yield l['kind'], o
def 量(件, 点们):      # {名: [每一点挡住几成]}
    R = {}; 镜 = [L.镜(V, G, x, y) for x, y in 点们]
    for n, q, m in 件:
        o = np.zeros(len(点们)); f = q['fade_y']; f_ = {**q, 'flat': q.get('flat', [False, False])}
        for i, ((x, y), (X, Y)) in enumerate(zip(点们, 镜)):
            if not f[1] <= Y <= f[2]: continue
            if '沟' in q:
                gx, gy = X - G['at'][0], Y - G['at'][1]
                if not (0 <= x - G['at'][0] < 2760 and 0 <= y - G['at'][1] < 3190) or any(k in q and not q[k][0] <= v <= q[k][1] for k, v in (('cam_x', gx), ('cam_y', gy))) or gx < q.get('edge', [-1e9])[-1]: continue
                s = round(q['at'][0] - np.floor((gx - q['ref']) * q['speed'] + .5)), round(q['at'][1] - gy)
            else: s = F.哪(f_, X, Y)
            if s is None: continue
            x0, y0 = round(x - X - 9 - s[0]), round(y - Y - 60 - s[1]); o[i] = m[max(y0, 0):max(y0 + 60, 0), max(x0, 0):max(x0 + 18, 0)].sum() / 1080
        if o.max() > .3: R[n] = o
    return R
if __name__ == '__main__':
    件 = [(n, q, 罩(q, p)) for n, q, p in 件们()]; 表 = defaultdict(list)
    for 种, 点们 in 路():
        步 = np.r_[0, np.cumsum([max(abs(a[0] - b[0]), abs(a[1] - b[1])) for a, b in zip(点们, 点们[1:])])]
        for n, o in 量(件, 点们).items():
            看 = o > 线; d = np.diff(np.r_[0, 看.astype(int), 0])
            for a, b in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]):
                长 = 步[b - 1] - 步[a] + 6
                if 长 >= 短: 表[n].append((round(长), 种, tuple(map(round, 点们[a])), tuple(map(round, 点们[b - 1]))))
    print(len(件), '件')
    for n, v in sorted(表.items(), key=lambda t: -max(t[1])[0]): v = sorted(set(v), reverse=True); print(f'{n}  {v[0][0]} 格 {v[0][0] / 150:.1f} 秒', next(q['at'] for m, q, _ in 件 if m == n), v[:3], f'共 {len(v)} 段')
