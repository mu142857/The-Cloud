"""前景让不让路（12-25 第三轮起）：照游戏里的镜头，把镇上、赶集路、暗渠每条能走的路每隔 2 像素走一遍，量前景盖住章鱼几成。摆.py 查 只走一条线，这个全走。
  python3 -B 让.py [接入_wide.json [图.png]]  列出盖过一半的每一段；要求：一段都没有，或者走过去不到半秒而且露出一半以上。给了图名就把每件盖得最多的那一刻画出来（浅的是露出来的）
  python3 -B 让.py 看 <接入_wide.json> 输出文件夹 [屏号…]   拿这份 json（件图在它旁边的 件/）拍打磨的那几屏，不动 云/planets。报占屏和平均"""
import json, sys; from pathlib import Path
sys.dont_write_bytecode = True; TT = Path(__file__).resolve().parents[1]; CLOUD = TT.parents[1]; sys.path[:0] = [str(TT / '把关')]
import numpy as np; from PIL import Image
WAY = CLOUD / 'art/sand_town/前景/样张/接入_wide.json'
def 读(f):
    f = Path(f).resolve(); o = []; n = 0
    for part, L in json.loads(f.read_text()).items():
        if part == '_说明': continue
        for q in L:
            p = f.parent / '件' / (q.get('strip') or q['pic']).split('/')[-1]; o.append(q | {'part': part, 'look': 'new', 'pic': 'res://planets/' + str(p)} | ({'start': n * 5 % len(q['sway'])} if 'cells' in q else {})); n += 1
    return o
def 走(f, 限=.5):
    import 打磨 as D
    V, P, G = D.book(); o = json.loads((D.R / 'art/octo/octo.json').read_text()); w, h = o['frame']; me = np.asarray(Image.open(D.R / 'art/octo/octo.png').convert('RGBA').crop((0, 0, w, h)))[..., 3] > 127; ax, ay = o['anchor']; W = []
    for q in 读(f): a = np.asarray(Image.open(q['pic'].removeprefix('res://planets/')).convert('RGBA'))[..., 3] > 0; k = q['sway'][q['start']] * q['size'][0] if 'cells' in q else 0; W.append((q, a[:, k:k + q['size'][0]]))
    坏 = 0; 顶 = {}; 图 = {}
    for p in P:
        段 = None; L = []
        for (xa, ya), (xb, yb) in zip(p, p[1:]):
            n = max(1, int(abs(xb - xa) / 2)); L += [(xa + (xb - xa) * t / n, ya + (yb - ya) * t / n) for t in range(n)]
        for x, y in L:
            if y < -2000 or x > 5440 and y < -500: continue
            cx, cy = D.cam(V, G, x, y); M = np.zeros(me.shape, bool); who = {}; X0, Y0 = round(x) - ax - cx, round(y) - ay - cy
            for q, a in W:
                fy = q['fade_y']
                if not (fy[0] + fy[1]) / 2 < cy < (fy[2] + fy[3]) / 2: continue
                d = cx - q['ref']; u = X0 - (q['at'][0] + d - int(d * q['speed'] // 1) - cx); v = Y0 - (q['at'][1] - cy); i0, j0, i1, j1 = max(0, u), max(0, v), min(a.shape[1], u + w), min(a.shape[0], v + h)
                if i1 <= i0 or j1 <= j0: continue
                t = a[j0:j1, i0:i1]; M[j0 - v:j1 - v, i0 - u:i1 - u] |= t; c = (t & me[j0 - v:j1 - v, i0 - u:i1 - u]).sum() / me.sum(); n = Path(q['pic']).stem.replace('_动', ''); who[n] = c
                if c > 顶.get(n, 0):
                    顶[n] = c; z = np.full((130, 160, 3), 235, np.uint8); b0, r0 = max(0, v - 50), max(0, u - 50); b = a[b0:v + 80, r0:u + 110]; z[b0 - v + 50:, r0 - u + 50:][:b.shape[0], :b.shape[1]][b] = (90, 60, 50); q_ = z[50:50 + h, 50:50 + w]; q_[me] = q_[me] // 2 + np.array((110, 20, 0), np.uint8); 图[n] = z
            c = (M & me).sum() / me.sum()
            if c > 限:
                n = max(who, key=who.get)
                if 段 and 段[0] == n and abs(x - 段[2]) < 6: 段[2] = x; 段[3] = max(段[3], c)
                else: 段 = [n, x, x, c, y, round(y) - cy]; 坏 += 1; 让段.append(段)
    if 图存: Image.fromarray(np.vstack([np.hstack((L_ + [np.zeros((130, 160, 3), np.uint8)] * 8)[:8]) for L_ in [[图[n] for n in sorted(图, key=lambda n: -顶[n])][i:i + 8] for i in range(0, 24, 8)]])).save(图存)
    return 坏, 顶
让段 = []; 图存 = None
def 看(f, out, want):
    import types; s = (TT / '把关/打磨.py'); m = types.ModuleType('打磨'); m.__file__ = str(s); t = s.read_text().replace('m.wides = 前;', '换(m); m.wides = 前;'); assert '换(m)' in t; exec(compile(t, str(s), 'exec'), m.__dict__); 新 = 读(f)
    def 换(z): z.J['wide'] = [q for q in z.J['wide'] if 'part' not in q] + 新
    m.换 = 换; out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=True); 占 = []; old = m.镇上
    def 镇上(q, g): r = old(q, g); 占.append((q['号'], *r)); return r
    m.镇上 = 镇上
    for q in json.loads(m.J.read_text())['镜头']:
        if q['号'] in want or not want and q['号'][0] in '镇赶渠': m.shoot(q, out)
    for a in ('镇', '赶', '渠', '镇赶渠'): z = [v[2] for v in 占 if v[0][0] in a]; z and print(a, len(z), f'屏，平均占屏 {np.mean(z):.2f}%')
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[:1] == ['看']: 看(A[1], A[2], A[3:])
    else:
        if len(A) > 1: 图存 = A[1]
        n, 顶 = 走(A[0] if A else WAY); [print(f'{s[0]}  x {s[1]:.0f}～{s[2]:.0f}（{(s[2] - s[1]) / 150:.2f} 秒）y {s[4]:.0f}（脚在屏幕 {s[5]}），最多盖 {s[3]:.0%}') for s in 让段]; print('每件最多盖住：', {k: f'{v:.0%}' for k, v in sorted(顶.items(), key=lambda k: -k[1]) if v > .2}); print('PASS' if not n else f'{n} 段盖过一半')
