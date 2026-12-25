"""scripts/grit.gd 的照抄（加上 wet.gd 里渠沿那两粒渣和水圈），给 擦过去/看.py 用。坐标 = 镇坐标。改一边要改另一边"""
import json, math; from pathlib import Path
import numpy as np; from PIL import Image
C = Path(__file__).resolve().parents[4]; S = C / 'cloud_steam'; G = 420.; 色 = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)); sgn = lambda v: (v > 0) - (v < 0)
class 渣:
    def __init__(s, 种=7):
        j = json.loads((C / '云/art/sand_town/走着都会动/grit.json').read_text()); s.q = j['spots']; s.沿 = j['edge']; s.r = np.random.RandomState(种); s.b = []; s.左 = 90.; s.在 = {}; s.圈 = []; s.数 = {}
        s.面 = [w for w in json.loads((S / 'data/wet.json').read_text())['水面']]; s.环 = np.array(Image.open(S / 'art/newlook/lianggou/水圈.png').convert('RGBA'))
    def u(s, a, b): return s.r.uniform(a, b)
    def 顶(s, q, x): t = q['tops']; return t[min(max(int(math.floor(x - q['x0'])), 0), len(t) - 1)]
    def 面高(s, x, y):
        for w in s.面:
            l = w['线']
            if l[0][0] <= x <= l[-1][0]:
                v = float(np.interp(x, *zip(*l)))
                if -4 < v - y < 18: return v
    def 加(s, q, how, x, y, vx, vy, t, late=0., big=0):
        if len(s.b) < 60: s.b.append([x, y, vx, vy, t, how, q, 色(q['ink'][s.r.randint(len(q['ink']))]), late, False, big, s.r.randint(6) if how == '滑' else 0]); s.数[q['name']] = s.数.get(q['name'], 0) + 1
    def 步(s, x, y, vx, f, 落):
        """落 = 这一帧触手尖落在哪几处"""
        if abs(vx) > 60:
            v = s.面高(x, y)
            if v is not None and v > y:
                s.左 -= abs(vx) * f
                if s.左 <= 0:
                    s.左 = s.u(90, 180); d = sgn(vx)
                    for i in range(2 + int(s.r.rand() < .5)): s.加(dict(name='渠沿', ink=s.沿, foot=v + s.u(4, 10)), '水', x - d * s.u(4, 16), y + 1, d * s.u(4, 20), -s.u(6, 26), 2., i * .07, 2 if i == 0 else 0)
        for tx, ty in 落:
            for q in s.q:
                if q['kind'] not in ('台阶', '漏', '滴') or not q['x0'] <= tx < q['x0'] + len(q['tops']) or abs(s.顶(q, tx) - ty) > 7: continue
                if s.r.rand() < (.26 + .16 * min(abs(vx) / 225, 1)) * (2 if q['kind'] == '滴' else 1): s.撒(q, tx, 2 + int(s.r.rand() < .5))
                break
        for i, q in enumerate(s.q):
            if q['kind'] == '漏水':
                q['等'] = q.get('等', 1.) - f
                if q['等'] <= 0: q['等'] = s.u(6, 9.5); s.加(q, '挂', q['x0'], q['y'], 0, 0, 3.)
                continue
            if q['kind'] == '沙堆': 到 = q['x0'] - 14 < x < q['x0'] + len(q['tops']) + 6 and abs(y - q['foot']) < 8
            elif q['kind'] in ('蹭土', '抖'): 到 = q['x0'] < x < q['x1'] and y - 34 < q['y'] < y
            else: continue
            if 到 == (q['kind'] in ('蹭土', '抖')) and 到 != s.在.get(i, False) and abs(vx) > 15:
                if q['kind'] == '沙堆':
                    a = q['x0'] + len(q['tops']) * s.u(.5, .62)
                    for k in range(20): s.加(q, '滑', a + s.u(-3, 3), 0, -s.u(9, 17), 0, 2.2, k * .035, 2 if k % 4 == 1 else 0)
                elif q['kind'] == '抖':
                    for k in range(12): s.加(q, '滴', s.u(q['x0'], q['x1']), q['y'] - s.u(0, 6), s.u(-46, 46) + sgn(vx) * 12, -s.u(50, 105), .75, k * .02)
                else:
                    for k in range(6): s.加(q, '落', (q['x0'] + q['x1']) / 2 + s.u(-4, 4), q['y'] - s.u(0, 12), sgn(vx) * s.u(2, 14), s.u(0, 8), 1.4, k * .06)
            s.在[i] = 到
        s.走(f)
    def 撒(s, q, x, n):
        d = 1 if s.顶(q, x + 24) > s.顶(q, x - 24) else -1
        for i_ in range(n):
            if q['kind'] == '漏':
                l = next((x + d * (i + 1) for i in range(30) if s.顶(q, x + d * (i + 1)) > s.顶(q, x) + 3), x)
                for k in range(5): s.加(q, '漏', l + d * s.u(0, 1.5), s.顶(q, x) + 3, d * s.u(0, 5), s.u(0, 10), .7, k * .045)
            elif q['kind'] == '滴':
                s.加(q, '滴', x + s.u(-7, 7), s.顶(q, x) + s.u(3, 6), s.u(-3, 3), 0, .62, i_ * .13)
            else: s.加(q, '滚', x + s.u(-3, 3), s.顶(q, x) - 1, d * s.u(42, 78), -s.u(26, 54), 2.4, i_ * .05, (3, 2, 0)[i_ % 3])
    def 走(s, f):
        for b in s.b:
            if b[8] > 0: b[8] -= f; continue
            b[4] -= f; q = b[6]
            if b[9]: continue
            if b[5] == '滚':
                b[3] += G * f; b[0] += b[2] * f; b[1] += b[3] * f; y = s.顶(q, b[0]) - 1
                if b[1] >= y:
                    if b[1] > y + 5 and b[3] < 60: b[2] *= -.4; b[0] += sgn(b[2]); continue
                    b[1] = y
                    if b[3] < 34 and abs(b[2]) < 14: b[9] = True; b[4] = min(b[4], .8)
                    b[2] *= .87; b[3] *= -.42
            elif b[5] == '滑':
                坡 = s.顶(q, b[0] - 2) - s.顶(q, b[0] + 1); b[2] = min(max(b[2] - (坡 * 26 - 12) * f, -34), -4); b[0] += b[2] * f; b[1] = s.顶(q, b[0]) + b[11]
                if b[0] <= q['x0'] - 2: b[1] = q['foot'] - 1; b[9] = True; b[4] = min(b[4], .6)
            elif b[5] == '水':
                b[3] += G * f; b[0] += b[2] * f; b[1] += b[3] * f
                if b[1] >= q['foot']: b[4] = 0; s.圈.append([b[0], q['foot'], 0., 9 if b[10] else 5])
            elif b[5] == '挂':                                              # 先在管口上胀一秒多，再往下掉，着地溅起两三粒
                if b[4] < 1.8: b[3] += G * f; b[1] += b[3] * f
                if b[1] >= q['foot'] - 1:
                    b[4] = 0
                    for k in range(3): s.加(q, '溅', b[0], q['foot'] - 2, (k - 1) * s.u(14, 26), -s.u(30, 48), .5)
            elif b[5] == '溅': b[3] += G * f; b[1] = min(b[1] + b[3] * f, q['foot'] - 1); b[0] += b[2] * f
            elif b[5] == '滴': b[3] += G * .8 * f; b[1] += b[3] * f; b[0] += b[2] * f
            else:
                b[3] += G * (.55 if b[5] == '落' else .4) * f; b[0] += b[2] * f; b[1] += b[3] * f; y = (s.顶(q, b[0]) if b[5] == '漏' else q['foot']) - 1
                if b[1] >= y: b[1] = y; b[9] = True; b[4] = min(b[4], .35)
        s.b = [b for b in s.b if b[4] > 0]
        for c in s.圈: c[2] += f
        s.圈 = [c for c in s.圈 if c[2] < (c[3] + 1) * .09]
    def 画(s, im, X, Y, 后=False):
        h, w = im.shape[:2]
        if 后:
            for x, y, t, 到 in s.圈:
                k = min(int(t / .09), 11); g = s.环[k * 16:k * 16 + 16]; 淡 = min((1 - t / ((到 + 1) * .09)) * 2.5, 1)
                for j, i in zip(*np.nonzero(g[..., 3])):
                    v, u = int(y) - 7 + j - Y, int(x) - 26 + i - X
                    if 0 <= v < h and 0 <= u < w: a = g[j, i, 3] / 255 * 淡; im[v, u] = im[v, u] * (1 - a) + g[j, i, :3] * (.58, .66, .6) * a
            return
        for b in s.b:
            v, u = math.floor(b[1]) - Y, math.floor(b[0]) - X; a = min(b[4] / .25, 1)
            if b[5] == '挂': b[10] = 0; 长 = 1 if b[4] > 2.5 else 2 if b[4] > 1.8 else 3
            if b[5] in ('滴', '挂'):                                              # 水珠：三格高的一道，上头暗下头亮
                for dv in range(长 if b[5] == '挂' else 3):
                    if b[8] <= 0 and 0 <= v - dv < h and 0 <= u < w: im[v - dv, u] = im[v - dv, u] * (1 - a) + np.array(色(b[6]['ink'][dv])) * a
                continue
            for dv, du, c in [(d_, i, 色(b[6]['ink'][d_])) for i in range(b[10]) for d_ in (0, -1)] if b[10] else ((0, 0, b[7]),):
                if b[8] <= 0 and 1 <= v < h and 0 <= u + du < w: im[v - 1 - dv if b[10] else v, u + du] = im[v - 1 - dv if b[10] else v, u + du] * (1 - a) + np.array(c) * a
