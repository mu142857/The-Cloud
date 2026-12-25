"""远处谁在动.py 夹 [从 到]      每一屏远处有几样会动的、各露几格。会动的件在内存里涂成各自一种纯色，照平常那样拍，再数。只拍中午。
街面每 240 格一屏，后面跟着几处高的。沿路走的（牛车、赶路的）只算第 0 秒站的地方。"""
import sys, json; sys.dont_write_bytecode = True; from pathlib import Path; A = sys.argv[1:]; sys.argv = ['x']
import 横着走 as W, 上下走; import numpy as np; from PIL import Image; L, M = W.L, W.M; C = L.R
夹 = Path(A[0]).resolve(); 夹.mkdir(parents=True, exist_ok=True); V, P, G = M.book(); J = json.loads(Path.read_text(C / 'data/maps/sand_jing.json')); 名 = sorted({q['pic'].split('/')[-1] for q in J['far_new']['things']}); 色 = {n: (255, (i * 7) % 250, 255 - i) for i, n in enumerate(名)}; _开 = Image.open
def 开(p, *a, **k):
    im = _开(p, *a, **k); n = str(p).split('/')[-1]
    if n in 色 and '远新' in str(p): b = np.array(im.convert('RGBA')); b[b[..., 3] > 60] = (*色[n], 255); return Image.fromarray(b)
    return im
点 = [(x, None) for x, _ in W.路] + [(1013, 10), (1697, 10), (2432, 104), (3930, 328), (5880, 274), (6132, 242), (7958, -88), (8528, 150), (9102, 54), (9532, 286), (10240, 304), (7840, 608), (8270, 608)]
if __name__ == '__main__':
    Image.open = 开; a, b = map(int, A[1:3]) if len(A) > 2 else (0, len(点))
    for i, (x, y) in list(enumerate(点))[a:b]:
        if y is None:
            try: y = M.snap(P, x, W.路[i][1])
            except AssertionError: continue
        c = L.镜(V, G, x, y); f = 夹 / f'动_{i}.png'; L.拍(dict(脚=[x, y], 镜头=c, 时段='noon'), str(f), P); p = np.array(_开(f).convert('RGB')); r = {n: int((p == v).all(-1).sum()) for n, v in 色.items()}; f.unlink()
        print(i, x, y, {k[:-4]: v for k, v in r.items() if v > 2}, flush=True)
