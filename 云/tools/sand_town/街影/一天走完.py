"""从早到天黑，一屏连拍十二格做成动图，专看换的过程。颜色、影子、灯的快慢照游戏里现在的（借 换段.py、换段_凉沟.py、屋里三段.py），摊子和人照「走远了才换」的规矩，一屏里从头到尾不换。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/街影/一天走完.py 拍 夹 号…     每屏出 号.gif、号.png（十二格 4 列）
                   python3 -B …/一天走完.py 量 夹 号…      每趟再拍 8 步，报哪一块不跟着天光走：差 = 比天光快几成（负的 = 慢）
八屏在 屏 里。"""
import sys, json, re; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = [str(H), str(H.parent / '把关')]
import numpy as np; from PIL import Image; import 换段 as Z
屏 = {'镇_瓦匠家': (1000, 400), '镇_通铺': (1600, 400), '镇_银行': (620, 180), '集_敲鼓家': (7900, 276), '集_菜铺灯笼棚': (8800, 295), '桥_药铺边': (7980, 608), '沟_葱家外': ('沟', 7760, -2429), '屋_瓦匠家': ('屋', 'sand_huaishu/yan')}
段 = ('morning', 'noon', 'afternoon', 'evening'); 格 = [(0, 0), (0, .33), (0, .67), (1, 0), (1, .33), (1, .67), (2, 0), (2, .2), (2, .4), (2, .6), (2, .8), (2, 1.)]      # 第几趟、走了几成时间
def 光行(甲, 乙, t):
    K = Z.缓(t); a, b = Z.行(甲), Z.行(乙); return {k: Z.混(a[k], b[k], K) for k in a}, K
_R = None
def 屋里(n, 甲, 乙, t):
    global _R
    if _R is None: import 屋里三段 as _R_; _R = _R_
    给, K = 光行(甲, 乙, t); _R.光['混'] = 给
    for 物 in ('束', '斑'):                      # 光柱、光斑的起落：两段各自的样子照 K 混
        v = _R.T[n].get(物)
        if v: p, q = (_R.混({k: w for k, w in v.items() if k != '混'}, s) for s in (甲, 乙)); v['混'] = Z.混(p, q, K)
    return _R.屋(n, '混')
_窗 = {}; 屋们 = json.loads(Path('data/sun/taowa.json').read_text())['屋']; 屋色 = json.loads(Path('data/sun.json').read_text())['屋']
档 = float(re.search(r'k = floor\(k \* ([\d.]+)', Path('scripts/sun_window.gdshader').read_text())[1])      # 玻璃分几档亮
外 = float(re.search(r'floor\(spill\(p - pad\) \* ([\d.]+)', Path('scripts/sun_window.gdshader').read_text())[1])      # 窗外那圈光分几档
def 窗光(o, x, y, 夜):
    """街上看见的窗：玻璃和窗外那圈光，和 sun_window.gdshader 一样（town_map.py 没画）。没写「亮窗」就是改之前的样子"""
    if 夜 <= 0: return o
    o = o.astype(float)
    for 名, h in 屋们.items():
        if 名 not in _窗:
            a = np.array(Image.open(f"art/sun/taowa_屋_{名.replace('/', '_')}.png").convert('RGB')) / 255.; p = Path('art/newlook/areas') / 名.split('/')[0] / 'houses' / 名.split('/')[1] / '前墙.png'; a = a[:len(a) // 2]; w = np.zeros(a.shape)
            if p.exists(): i = np.array(Image.open(p).convert('RGBA')) / 255.; w[30:30 + i.shape[0], 30:30 + i.shape[1]] = i[..., :3]
            _窗[名] = a, w.mean(-1, keepdims=True)
        a, w = _窗[名]; H, W = a.shape[:2]; u, v = h['在'][0] - 30 - x, h['在'][1] - 30 - y
        if u >= 480 or v >= 270 or u + W <= 0 or v + H <= 0: continue
        Y, X = np.mgrid[:H, :W].astype(float); 开 = lambda f: np.clip((夜 - f) * 9, 0, 1); k = 开(.25 + .6 * a[..., 0]); g = np.full((H, W), np.clip((夜 - .45) * 2.5, 0, 1))
        if h.get('亮窗'):
            d = np.stack([(X - 30 - q[0]) ** 2 + (Y - 30 - q[1]) ** 2 for q in h['亮窗']]); z = np.array([0. if q[3] else 开(q[2]) for q in h['亮窗']]); k = z[d.argmin(0)]; m = 1 / ((d / 576) ** 2 + .001); g = (m * np.array([开(q[2]) for q in h['亮窗']])[:, None, None]).sum(0) / m.sum(0)
        玻 = a[..., :1] > 0; k = np.floor(k * 档 + .5)[..., None] / 档 * 玻; c = np.array(屋色['玻璃']) * np.clip(.84 + w * .6, 0, 1.12) * (1 + (np.array([.74, .55, .42]) - 1) * a[..., 1:2]) * k + np.array(屋色['窗外']) * a[..., 1:2] * np.floor(g * 外 + .5)[..., None] / 外 * ~玻
        s = np.s_[max(-v, 0):min(270 - v, H), max(-u, 0):min(480 - u, W)]; t = np.s_[max(v, 0):min(v + H, 270), max(u, 0):min(u + W, 480)]; o[t] = np.minimum(c[s] + o[t] * (1 - k[s]), 255)
    return o.astype(np.uint8)
余 = .4 if 'const EMBER' in Path('scripts/morning.gd').read_text() else 0.      # 早上过了火还没收，光留几成
class 台:
    def __init__(s, 名):
        v = 屏[名]; s.v = v
        if v[0] == '屋': return
        import 打磨 as M, 连着走 as L; V, P, G = M.book(); x, y = v[-2:]; y = M.snap(P, x, y); s.镜 = L.镜(V, G, x, y); s.脚 = (x, y)
        if v[0] == '沟': import 换段_凉沟 as C; s.C = C
        else:
            s.源 = Z.开(*s.镜); 原 = 'if NEW and SHOT and PART == "morning" and not open_: morning(im, "墙")'      # town_map.py 只在早上画墙上亮着的窗，傍晚那七扇漏了；游戏里是有的
            assert s.源.count(原) == 1; e = 'c = Image.blend(Image.new("RGBA", c.size), c, 早亮)'; assert s.源.count(e) == 1; s.源 = s.源.replace(e, f'c = Image.blend(Image.new("RGBA", c.size), c, max(早亮, {余}))'); s.源 = s.源.replace(原, 'if NEW and SHOT and not open_: morning(im, "墙")')
    def 格(s, 趟, t):
        甲, 乙 = 段[趟], 段[趟 + 1]
        if s.v[0] == '屋': return 屋里(s.v[1], 甲, 乙, t)
        if s.v[0] == '沟': return s.C.一格(s.镜[0] - 5440, s.镜[1] + 3445, 甲, 乙, t, [s.脚[0] - 5440, s.脚[1] + 3445])
        return 窗光(Z.一格(s.源, *s.镜, 甲, 乙, t, True, s.脚[0]), *s.镜, 光行(甲, 乙, t)[0]['夜'])
if __name__ == '__main__':
    做, 夹, *名们 = A; 夹 = Path(夹); 夹.mkdir(parents=True, exist_ok=True)
    for 名 in 名们 or 屏:
        T = 台(名)
        if 做 == '拍':
            F = [Image.fromarray(np.asarray(T.格(*g))[..., :3]) for g in 格]; k = 2 if F[0].width < 300 else 1; F = [f.resize((f.width * k, f.height * k), 0) for f in F]; w, h = F[0].size
            F[0].save(夹 / f'{名}.gif', save_all=True, append_images=F[1:] + [F[-1]] * 3, duration=350, loop=0); W = Image.new('RGB', (4 * (w + 4), 3 * (h + 4))); [W.paste(f, (i % 4 * (w + 4), i // 4 * (h + 4))) for i, f in enumerate(F)]; W.save(夹 / f'{名}.png'); print(名, '好了', flush=True)
        else:
            import 换段看 as 看
            for 趟 in range(3):
                F = np.stack([np.asarray(T.格(趟, i / 7))[..., :3] for i in range(8)]); P, 动, K = 看.算(F); 差 = np.stack([P[i] - K[i] for i in range(8)]); 量 = np.sqrt(((F[7].astype(float) - F[0]) ** 2).sum(-1)); 坏 = 动 & (np.abs(差).max(0) * 量 > 22)
                回 = np.abs(F.astype(int) - F[0]).max(-1).max(0) > np.abs(F[7].astype(int) - F[0]).max(-1) + 14      # 走过头又回来的：先亮后暗、先暗后亮
                print(f'{名} {段[趟]}→{段[趟 + 1]}  不跟天光走 {坏.sum()} 格，走过头又回来 {回.sum()} 格', flush=True); H_ = {}
                for m, 标 in ((坏, '不跟'), (回, '过头')):
                    ys, xs = np.nonzero(m); C = {}
                    for a, b in zip(ys // 30, xs // 40): C[a, b] = C.get((a, b), 0) + 1
                    for (a, b), n in sorted(C.items(), key=lambda q: -q[1])[:4]:
                        s = np.s_[a * 30:a * 30 + 30, b * 40:b * 40 + 40]; z = [int(np.median(f[s][m[s]].mean(-1))) for f in F]
                        if n > 12: print(f'     {标} 屏上({b * 40},{a * 30}) {n} 格  亮度 {z}')
