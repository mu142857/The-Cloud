"""爬高和往下落的时候，远处各层对不对。
  竖看.py 边 夹 高|低      每 240 格一处，站到那儿最高（再跳一下）或最低的地方拍。背景各层被切平的边先在内存里涂成品红，画面里冒出品红就是切口露了；冒了的才存图
  竖看.py 动               从每个高处一格一格落到街上，看各层每一步在屏上挪几格：有没有哪层比前头的快、有没有哪一下忽然跳
只看中午（几何四个时段一样；天傍晚往下移，另算在「动」里）。天边平顶山、沙墙用 云/ 里最新的（借 横着走.py）。"""
import sys, json, re; sys.dont_write_bytecode = True; from pathlib import Path; A = sys.argv[1:]; sys.argv = ['x']
import 横着走 as W, 上下走 as U; import numpy as np; from PIL import Image; L, M = W.L, W.M; C = L.R; PINK = (255, 0, 255)
J = json.loads((C / 'data/maps/sand_jing.json').read_text()); F = J['far_new']; Z, 界 = F['zero'], F['reach']
远 = {l['pic'].removeprefix('res://planets/'): l['name'] for l in F['layers']} | {w['pic'].removeprefix('res://planets/'): w['pic'].split('/')[-1] for w in J['wide'] if w.get('look') == 'new' and w['over'][0] in ('后一', '后二') and 'hang' not in w}
def 涂边(im, 天):
    a = np.array(im.convert('RGBA')); s = a[..., 3] > 128; b = np.zeros_like(s); b[-2:] = s[-2:]; t = np.zeros_like(s); t[:2] = s[:2]
    if not 天: b[:, :2] |= s[:, :2]; b[:, -2:] |= s[:, -2:]
    连 = lambda v: np.convolve(v, np.ones(12), 'same') >= 12                       # 上边：连着十二格都顶到头才算切平的，山尖、旗杆尖碰着上沿是轮廓
    b |= t & np.convolve(连(t[0]), np.ones(12), 'same').astype(bool)                      # 天的左右边 查视差.py 和一整趟横着走看过
    a[b] = (*PINK, 255); return Image.fromarray(a)
def 高低(P, 要高):
    o = {}
    for q in P:
        for (ax, ay), (bx, by) in zip(q, q[1:]):
            for x in range(int(min(ax, bx)), int(max(ax, bx)) + 1, 20):
                y = ay + (by - ay) * (x - ax) / (bx - ax) if bx != ax else ay; k = (x + 2060) // 240
                if -460 < y < 460 and (k not in o or (y < o[k][1]) == 要高 and y != o[k][1]): o[k] = (x, round(y))
    return [o[k] for k in sorted(o)]
if A and A[0] == '边':
    夹 = Path(A[1]).resolve(); 夹.mkdir(parents=True, exist_ok=True); V, P, G = M.book(); _开 = Image.open; 露 = 0
    def 开(p, *a, **k):
        im = _开(p, *a, **k); s = str(p); i = s.find('art/')
        return 涂边(im, '/天/' in s) if i >= 0 and s[i:] in 远 else im
    Image.open = 开
    for x, y in 高低(P, A[2] == '高'):
        y -= 49 * (A[2] == '高'); c = L.镜(V, G, x, y); f = 夹 / f'边_{A[2]}_{x}.png'
        if c[1] < -500: continue
        L.拍(dict(脚=[x, y], 镜头=c, 时段='noon'), str(f), P); a = np.array(_开(f).convert('RGB')).astype(int); m = (a[..., 0] > 200) & (a[..., 1] < 70) & (a[..., 2] > 200); n = int(m.sum())
        if n: 露 += 1; ys, xs = np.nonzero(m); print(f'露 脚 {x},{y} 镜头 {c} {n} 格 屏 x {xs.min()}~{xs.max()} y {ys.min()}~{ys.max()}', flush=True)
        else: f.unlink()
    print(A[2], '看了', len(高低(P, A[2] == '高')), '处，露的', 露)
if A and A[0] == '动':
    S = json.loads(Path.read_text(C / 'data/sky.json')); r0 = lambda v: int(np.sign(v) * np.floor(abs(v) + .5)); V, P, G = M.book(); 抬 = lambda x: float(np.interp(x, *zip(*S['走法']['地上']['抬']))); 沉线 = S['走法']['地上']['傍晚沉']
    for 号, (名, 点, *_) in U.处.items():
        if 点[0][1] > 200 or 点[0][1] < -200 or 点[0][0] > 7700 and 点[-1][1] < -900: continue
        路 = [(ax + (bx - ax) * t / n, ay + (by - ay) * t / n) for (ax, ay), (bx, by) in zip(点, 点[1:]) for n in [int(max(abs(bx - ax), abs(by - ay)))] for t in range(n)]; 前 = {}; 最大 = {}; 顶 = [99, 99]; 总 = {}
        for x, y in 路:
            cx, cy = L.镜(V, G, x, y); v = min(max(cy + 抬(cx), 界[2]), 界[3]); 沉 = min(float(np.interp(cx, *zip(*沉线))), 50 + r0((v - 181) * .06))
            for l in F['layers']:
                if 'until' in l and cx >= l['until'] or 'from' in l and cx < l['from']: continue
                q = r0((v - Z[1]) * l['speed'][1]); k = l['name']
                if k in 前: d = q - 前[k]; 最大[k] = max(最大.get(k, 0), abs(d)); 总[k] = 总.get(k, 0) + d
                前[k] = q
                if k in ('天', '天_东') and S['图'][k].get('从', -9e9) <= cx < S['图'][k].get('地上到', 9e9): t = l['at'][1] - q; 顶 = [min(顶[0], -t), min(顶[1], -(t + 54 + 沉))]
            if '地' in 前: 最大['地'] = max(最大.get('地', 0), abs(cy - 前['地'])); 总['地'] = 总.get('地', 0) + cy - 前['地']
            前['地'] = cy
        print(号, 名, '| 天在屏幕上头还剩：中午', 顶[0], '傍晚', round(顶[1]), '| 一格一格走，各层一步最多挪', {k: round(v) for k, v in 最大.items() if v > 1} or '都不超过 1', '| 一共挪', {k: round(v) for k, v in 总.items() if k in ('天', '天_东', '远山', '沙尘', '远坡', '近坡', '河谷', '远镇', '地')})
