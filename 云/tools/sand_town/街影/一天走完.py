"""从早到天黑，一屏连拍十二格做成动图，专看换的过程。颜色、影子、灯的快慢照游戏里现在的（借 换段.py、换段_凉沟.py、屋里三段.py），摊子和人照「走远了才换」的规矩，一屏里从头到尾不换。
在 cloud_steam 下：python3 -B ../云/tools/sand_town/街影/一天走完.py 拍 夹 号…     每屏出 号.gif、号.png（十二格 4 列）
                   python3 -B …/一天走完.py 量 夹 号…      每趟再拍 8 步，报哪一块不跟着天光走：差 = 比天光快几成（负的 = 慢）
八屏在 屏 里。"""
import sys, json; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = [str(H), str(H.parent / '把关')]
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
class 台:
    def __init__(s, 名):
        v = 屏[名]; s.v = v
        if v[0] == '屋': return
        import 打磨 as M, 连着走 as L; V, P, G = M.book(); x, y = v[-2:]; y = M.snap(P, x, y); s.镜 = L.镜(V, G, x, y); s.脚 = (x, y)
        if v[0] == '沟': import 换段_凉沟 as C; s.C = C
        else: s.源 = Z.开(*s.镜)
    def 格(s, 趟, t):
        甲, 乙 = 段[趟], 段[趟 + 1]
        if s.v[0] == '屋': return 屋里(s.v[1], 甲, 乙, t)
        if s.v[0] == '沟': return s.C.一格(s.镜[0] - 5440, s.镜[1] + 3445, 甲, 乙, t, [s.脚[0] - 5440, s.脚[1] + 3445])
        return Z.一格(s.源, *s.镜, 甲, 乙, t, True, s.脚[0])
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
