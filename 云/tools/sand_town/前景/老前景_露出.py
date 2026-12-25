"""老前景按「平 × 走在路上真看得见」排队（sand-key，12-25）。只读 cloud_steam，不开 Godot。
nice -n 15 python3 -W ignore -B 老前景_露出.py 量 [二]    → 写 前景/老前景近看/第2轮/露出.json：她沿全星球的路每走 12 格看一眼，这一眼里连成一片的平色露出多少格（按淡进淡出打折），一眼一眼加起来
nice -n 15 python3 -W ignore -B 老前景_露出.py 露 出.png 名 …  → 放大三倍，画面里从来露不出来的地方压暗，平的圈青边
挪过位置的（主次再看/样子/挪位置.json）按挪完的算；第 1 轮重画过的按新图算。"""
import sys, json; 命露 = sys.argv[1:]; sys.argv = ['x']; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / '把关')]
import 老前景_平色 as P, numpy as np, scipy.ndimage as ND; from PIL import Image, ImageDraw, ImageFont
根, 游, 夹 = P.根老, P.游老, P.夹老; 夹二 = 夹 / '第2轮'; 步 = 12
画过 = {'封口缸.png': '封口缸.png', '地窖缸_翻.png': '地窖缸_翻.png', '前景_旧鼓.png': '前景_旧鼓.png', '倒罐.png': '倒罐.png', '泥燕窝.png': '新件/泥燕窝.png', '吊筐_动.png': '会晃/吊筐_动.png', '前景_花盆.png': '前景_花盆.png', '沟底_10_前景远_坎三.png': '凉沟/沟底/10_前景远_坎三.png', '沟底_12_前景近_坎一.png': '凉沟/沟底/12_前景近_坎一.png', '沟底_12_前景近_沟底.png': '凉沟/沟底/12_前景近_沟底.png'}
画过二 = {'篷布_动.png': '篷布_动.png', '半腰_10_前景远.png': '凉沟/半腰/10_前景远.png', '船壳圈.png': '船壳圈.png', '晾绳_动.png': '会晃/晾绳_动.png', '沟口_10_前景远.png': '凉沟/沟口/10_前景远.png', '染线_动.png': '新件/会动/染线_动.png', '撑木_动.png': '会晃/撑木_动.png', '翻倒的车_动.png': '翻倒的车_动.png', '花栏.png': '花栏.png', '仙人掌.png': '仙人掌.png', '封口缸.png': '封口缸.png'}
def 路():
    import 连着走 as W, 打磨 as M; V, _, G = M.book(); o = []
    for b in M.fresh.blocks(True):
        for p in M.fresh.walk(b['id'], True)['paths']:
            Q = [(a + b['at'][0], c + b['at'][1]) for a, c in p['points']]
            for a, c in zip(Q, Q[1:]): n = max(1, round(max(abs(c[0] - a[0]), abs(c[1] - a[1])) / 步)); o += [(a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n) for k in range(n)]
    o = sorted({(round(x / 4) * 4, round(y / 4) * 4) for x, y in o}); return np.array([(*W.镜(V, G, *p), *p) for p in o], float), G
def 拼(q, a):                                            # 会动的那种是拆开的零件，照位置拼回一整张；回 拼好的图、每格是零件图上的哪一格
    b = q.get('hang', {}).get('bits') if 'sheet' in q else None; hh, ww = a.shape[:2]; 号 = np.arange(hh * ww).reshape(hh, ww)
    if not b and q.get('cells', 1) > 1: c = q['cells']; f = ww // c; assert abs(f - q['size'][0]) < 2, (q['pic'], ww, c, q['size']); return a[:, :f], 号[:, :f]      # 一格一格横排的，只看第一格
    if not b: return a, 号
    x0 = min(z['at'][0] for z in b); y0 = min(z['at'][1] for z in b); x1 = max(z['at'][0] + z['cell'][2] for z in b); y1 = max(z['at'][1] + z['cell'][3] for z in b); o = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); n = np.full((y1 - y0, x1 - x0), -1)
    for z in b:
        cx, cy, w, h = z['cell']; t = a[cy:cy + h, cx:cx + w]; s = 号[cy:cy + h, cx:cx + w]; X, Y = z['at'][0] - x0, z['at'][1] - y0; m = t[..., 3] > 0; o[Y:Y + t.shape[0], X:X + t.shape[1]][m] = t[m]; n[Y:Y + t.shape[0], X:X + t.shape[1]][m] = s[m]
    q['_偏'] = (x0, y0); return o, n
def 平块(a, 几=5, K=17):
    m = a[..., 3] > 127; c = (a[..., 0].astype(int) << 16) + (a[..., 1].astype(int) << 8) + a[..., 2]; u, idx = np.unique(c[m], return_inverse=True); I = np.full(m.shape, -1); I[m] = idx; f = lambda x: ND.uniform_filter(x.astype(np.float32), K, mode='constant'); 满 = f(m); 数 = np.zeros(m.shape, int)
    for k in range(len(u)): 数 += f(I == k) > .04 * np.maximum(满, .01)
    l = a[..., :3] @ np.array([.299, .587, .114]); 平_ = m & (满 > .8) & (数 <= 3) & (ND.percentile_filter(np.where(m, l, 0), 92, K) - ND.percentile_filter(np.where(m, l, 255), 8, K) < 26); 块, n = ND.label(平_)
    if not n: return []
    s = ND.sum(平_, 块, range(1, n + 1)); return [ND.binary_dilation(块 == 1 + i, np.ones((K, K))) & m for i in np.argsort(-s)[:几] if s[i] > 60]
def 件们(G, 新=True, 二='二' in 命露):
    J = json.loads((游 / 'data/maps/sand_jing.json').read_text())['wide']; 挪 = json.loads((根 / '云/art/sand_town/主次再看/样子/挪位置.json').read_text()); L = P.单子(); o = {}
    for z in J:
        n = Path(z['pic']).name
        if n in L and n not in o and z.get('over', [''])[0] == '最前' and z.get('look') != 'old' and '/晚/' not in z['pic'] and 'with' not in z: o.setdefault(n, []).append(dict(z, **{k: v for k, v in 挪.get(Path(n).stem, {}).items() if k == 'at'}, 沟=False, 挪=Path(n).stem in 挪))
    for q in G['front']:
        n = Path(q['pic']).name
        if n in L: o.setdefault(n, []).append(dict(q, 沟=True, 挪=False))
    for n, qs in o.items():
        p = 夹二 / 画过二[n] if 二 and n in 画过二 else 夹 / 画过[n] if 新 and n in 画过 else 游 / L[n]['路']; yield n, L[n], qs, np.array(Image.open(p).convert('RGBA'))
def 露(q, 镜, G):                                        # 每一眼：图的左上角在屏幕哪儿、显几成
    if q['沟']:
        cx, cy = 镜[:, 0] - G['at'][0], 镜[:, 1] - G['at'][1]; x = q['at'][0] - (cx - q['ref']) * q['speed'][0]; y = q['at'][1] - cy; k = np.ones(len(镜)); k[(cx < -480) | (cx > 2760) | (cy < -270) | (cy > 3190)] = 0
        for j, v in (('cam_x', cx), ('cam_y', cy)):
            if j in q: k[(v < q[j][0]) | (v > q[j][1])] = 0
        if 'edge' in q: t = np.clip((cx - q['edge'][0]) / (q['edge'][1] - q['edge'][0]), 0, 1); k *= t * t * (3 - 2 * t)
    else:
        cx, cy = 镜[:, 0], 镜[:, 1]; dx, dy = q.get('_偏', (0, 0)); x = q['at'][0] + dx - cx - (cx - q.get('ref', 0)) * (q.get('speed', 1) - 1); y = q['at'][1] + dy - cy - (cy - q.get('ref_y', 0)) * (q.get('speed_y', 1) - 1); k = np.ones(len(镜)); f = q.get('fade_y')
        if f: s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / max(b - a, 1e-6), 0, 1)); k = s(f[0], f[1], cy) * (1 - s(f[2], f[3], cy))
    return np.round(x).astype(int), np.round(y).astype(int), k
def 数(m, x, y): I = np.pad(m.cumsum(0).cumsum(1), ((1, 0), (1, 0))); h, w = m.shape; c = lambda v, t: np.clip(v, 0, t); a, b, e, g = c(-y, h), c(270 - y, h), c(-x, w), c(480 - x, w); return np.where((b > a) & (g > e), I[b, g] - I[a, g] - I[b, e] + I[a, e], 0)
if __name__ == '__main__':
    夹二.mkdir(parents=True, exist_ok=True); 镜, G = 路(); print('看了', len(镜), '眼')
    if 命露[0] == '量':
        R = []
        for n, L, qs, a in 件们(G):
            if (a[..., 3] > 127).sum() < 400: continue
            分 = 眼 = 总露 = 0; 最 = (0, None); im, _ = 拼(qs[0], a); 块 = 平块(im); 实 = im[..., 3] > 127
            for q in qs:
                q['_偏'] = qs[0].get('_偏', (0, 0)); x, y, k = 露(q, 镜, G); s = 数(实, x, y) * k; 平露 = np.max([数(b, x, y) for b in 块], 0) * k if 块 else s * 0; 分 += 平露.sum(); 眼 += int((s > 200).sum()); 总露 += s[s > 200].sum(); i = int(平露.argmax())
                if 平露[i] > 最[0]: 最 = (float(平露[i]), [round(v) for v in 镜[i, 2:]])
            R.append(dict(名=n, 在=L['在'], 会动=L['会动'], 最大平块=int(块[0].sum()) if 块 else 0, 分=round(分 / 1000), 看得见的路=眼 * 步, 平均露=round(总露 / max(眼, 1)), 平均露平=round(分 / max(眼, 1)), 最平一眼=round(最[0]), 站=最[1], 画过=n in 画过, 挪=qs[0]['挪'], 几处=len(qs)))
        R.sort(key=lambda q: -q['分']); (夹二 / ('露出_画完.json' if '二' in 命露 else '露出.json')).write_text(json.dumps(R, ensure_ascii=False, indent=0))
        for i, q in enumerate(R[:48]): print(i + 1, q['名'][:-4], q['在'], '分', q['分'], '路', q['看得见的路'], '露', q['平均露'], '平', q['平均露平'], '最平', q['最平一眼'], q['站'], '画过' if q['画过'] else '', '挪' if q['挪'] else '')
    else:
        W = Image.new('RGB', (1900, 8000), (150, 104, 84)); d = ImageDraw.Draw(W); 字 = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 16); x = y = g = 0
        for n, L, qs, a in 件们(G):
            if n[:-4] not in 命露[2:]: continue
            im, _ = 拼(qs[0], a); 见 = np.zeros(im.shape[:2])
            for q in qs:
                q['_偏'] = qs[0].get('_偏', (0, 0)); X, Y, k = 露(q, 镜, G)
                for u, v, t in zip(X, Y, k):
                    if t > .3: 见[max(0, -v):max(0, 270 - v), max(0, -u):max(0, 480 - u)] += t
            b = Image.fromarray(im).getbbox(); b = (b[0], b[1], min(b[2], b[0] + 620), b[3]); o = im.copy(); 少 = 见 < max(见.max() * .12, 1); o[少, :3] = o[少, :3] // 3 + np.array([20, 20, 70], np.uint8); k = 3
            for c in 平块(im): o[c & ~ND.binary_erosion(c)] = (60, 230, 220, 255)
            t = Image.fromarray(o).crop(b); t = t.resize((t.width * k, t.height * k), 0)
            if x + t.width > 1900: x = 0; y += g + 24; g = 0
            W.paste(t, (x, y + 20), t); d.text((x + 2, y + 1), f"{n[:-4]} {L['在']}", font=字, fill='white'); x += t.width + 12; g = max(g, t.height)
        W.crop((0, 0, 1900, y + g + 24)).save(命露[1])
