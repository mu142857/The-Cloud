"""远处石山上半截的格子纹：岩层是笔直的横条，影子是笔直的竖条，一叉就成了格子布。这里只重画那几块的里头，外形和颜色一格不动。
python3 -B 远山修.py [出到哪个文件夹]。原样留在 旧版/*_有格子.png，每次都从原样改起。逆光.py、接集市.py 重跑过要接着跑这个。"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from 新天 import fbm, line1, despeck
B = Path(__file__).resolve().parents[3] / 'art/sand_town/背景'
块 = {'逆光/远山.png': [(404, 489, 5, 32, 11), (602, 647, 8, 34, 12)], '天/接集市/远山_集.png': [(66, 137, 14, 41, 13), (222, 252, 0, 41, 14), (350, 380, 27, 45, 15)]}          # x0, x1, y0, y1, 种子
def 亮(c): return .3 * c[..., 0] + .59 * c[..., 1] + .11 * c[..., 2]
def 修(a, x0, x1, y0, y1, seed):
    q = a[y0:y1, x0:x1].copy(); m = q[..., 3] > 0; h, w = m.shape; L, K = np.zeros((h, 3), int), np.zeros((h, 3), int); last = None
    for y in range(h):                                        # 每一行本来的亮色和影子色
        if m[y].any():
            u, n = np.unique(q[y][m[y]][:, :3], axis=0, return_counts=True); u = u[np.argsort(-n)][:2]; u = u[np.argsort(-亮(u.astype(float)))]; last = (u[0], u[-1])
        if last: L[y], K[y] = last
    first = int(m.any(1).argmax()); L[:first], K[:first] = L[first], K[first]; X, Y = np.meshgrid(np.arange(w), np.arange(h))
    错 = (line1(w, 7, seed, 2) - .5) * 5 + (line1(w, 19, seed + 1) - .5) * 5 + .035 * (X[0] - w / 2); ry = np.clip(np.round(Y + 错[None]), first, h - 1).astype(int)      # 岩层跟着一根根石柱错开、略斜
    沟 = fbm(w, h, 9, 26, seed * 7, 2) + .5 * (fbm(w, h, 4, 9, seed * 7 + 1, 2) - .5); 影 = 沟 + .10 * (Y / h - .5) > np.quantile(沟[m], .56); 影 = despeck(影, 7); 影 = ~despeck(~影, 7)      # 竖沟：宽窄不一，有的半路收住
    顶 = m.argmax(0); 影 &= Y > 顶[None] + (line1(w, 5, seed + 3) * 5).astype(int); o = np.where(影[..., None], K[ry], L[ry]); q[m, :3] = o[m]; a[y0:y1, x0:x1] = q
if __name__ == '__main__':
    for f, 列 in 块.items():
        p = B / f; 存 = p.parent / '旧版' / f'{p.stem}_有格子.png'; 存.parent.mkdir(exist_ok=True)
        if not 存.exists(): 存.write_bytes(p.read_bytes())
        a = np.array(Image.open(存).convert('RGBA')); b = a.copy(); [修(a, *k) for k in 列]; assert (a[..., 3] == b[..., 3]).all()
        out = Path(sys.argv[1]) / p.name if len(sys.argv) > 1 else p; Image.fromarray(a).save(out, optimize=True)
