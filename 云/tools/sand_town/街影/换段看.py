"""换段.py 出的八格：每一块走到几成，和天光该走的几成差多少。python3 -B 换段看.py 夹 → 打印每屏每段差得最多的地方；夹/差_*.png 里红 = 比天光快，紫 = 比天光慢"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
def 算(F):
    F = F.astype(float); D = F[7] - F[0]; 长 = (D ** 2).sum(-1); 动 = 长 > 18 ** 2; K = [(i / 7) ** 2 * (3 - 2 * i / 7) for i in range(8)]
    P = np.stack([((f - F[0]) * D).sum(-1) / np.maximum(长, 1) for f in F]); return P, 动, K
if __name__ == '__main__':
    for f in sorted(Path(sys.argv[1]).glob('*.npz')):
        F = np.load(f)['F']; P, 动, K = 算(F); 差 = np.stack([P[i] - K[i] for i in range(8)]); 坏 = 动 & (np.abs(差).max(0) * np.sqrt((((F[7].astype(float) - F[0]) ** 2).sum(-1))) > 14); 跳 = np.abs(np.diff(F.astype(int), axis=0)).max(-1); 该 = np.abs(F[7].astype(int) - F[0]).max(-1)
        print(f"{f.stem}：会变的 {动.mean() * 100:.0f}%，其中不跟天光走的 {坏.sum()} 格；中间几格平均走到 " + ' '.join(f'{np.median(P[i][动]):.2f}/{K[i]:.2f}' for i in (1, 2, 3, 4, 5, 6)))
        ys, xs = np.nonzero(坏)
        if len(ys):
            H = {}
            for a, b in zip(ys // 30, xs // 40): H[(a, b)] = H.get((a, b), 0) + 1
            print('    ', [(b * 40, a * 30, n, [round(float(np.median(差[i][a * 30:a * 30 + 30, b * 40:b * 40 + 40][坏[a * 30:a * 30 + 30, b * 40:b * 40 + 40]])), 2) for i in (2, 3, 4, 5)]) for (a, b), n in sorted(H.items(), key=lambda q: -q[1])[:6]])
        快 = 差[np.abs(差).argmax(0), np.arange(270)[:, None], np.arange(480)[None]]; g = (F[3].mean(-1, keepdims=True) * .6).repeat(3, -1); g[坏 & (快 > 0)] = (255, 70, 40); g[坏 & (快 < 0)] = (170, 60, 255); Image.fromarray(g.astype(np.uint8)).save(f.with_name('差_' + f.stem + '.png'))
