"""街面这一条从镇西走到集市东头，每半屏（240）一格。
  横着走.py 拍 夹 时段 [从 到]     第几格到第几格
  横着走.py 拼 夹 出.png 时段 从 到 [灰]     六格一行；灰 = 去色缩小
  横着走.py 连 夹 出.png 时段 从x 到x 步      小步连着拍，四张一行
时段 = morning noon afternoon evening。天边平顶山（高台）、沙影、沙墙用 云/ 里最新的，不等装进游戏。"""
import sys, json, os; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); sys.dont_write_bytecode = True
做, *A = sys.argv[1:] or ['']; sys.argv = ['x']
import numpy as np, 打磨 as M, 连着走 as L; from PIL import Image, ImageDraw
点 = [q if isinstance(q, tuple) else (q, y) for a, 层, xs, y in M.站 if 层 in ('街面', '窑坡到土坑', '赶集路', '街上') for q in xs]
路 = [(x, float(np.interp(x, *zip(*点)))) for x in range(-1820, 10721, 240)]
天 = H.parents[2] / 'art/sand_town/背景/天'; _读, _开, _人 = Path.read_text, Image.open, L.人; 换 = {'高台_高台.png': '高台_高台.png', '傍晚_高台_高台.png': '傍晚/高台_高台.png', '沙影.png': '沙影.png', '沙墙.png': '沙墙.png', '傍晚_沙墙.png': '傍晚/沙墙.png'}
def 读(self, *a, **k):
    s = _读(self, *a, **k)
    if self.name == 'sky.json': J = json.loads(s); J['图']['高台']['速'] = next(l['速'] for l in json.loads(_读(天 / '天.json'))['层'] if l['名'] == '高台_高台'); s = json.dumps(J, ensure_ascii=False)
    return s
def 开(p, *a, **k): n = os.path.basename(str(p)) if isinstance(p, (str, Path)) else ''; return _开(天 / 换[n] if n in 换 and 'art/jing/天/' in str(p) else p, *a, **k)
def 人(m, q, P):
    a, u, v = _人(m, q, P)
    if q.get('时段') in ('morning', 'afternoon') and 'dim' in m.__dict__: a = np.array(m.dim(Image.fromarray(a), m.WORLD))      # 连着走.py 只管了傍晚
    return a, u, v
Path.read_text, Image.open, L.人 = 读, 开, 人
if __name__ == '__main__' and 做 == '连':
    夹, 出, 段 = Path(A[0]).resolve(), A[1], A[2]; V, P, G = M.book(); X = range(*map(int, A[3:6])); W = Image.new('RGB', (4 * 484, -(-len(X) // 4) * 274))
    for i, x in enumerate(X):
        y = M.snap(P, x, float(np.interp(x, *zip(*点)))); f = 夹 / f'{段}_x{x}.png'; L.拍(dict(脚=[x, y], 镜头=L.镜(V, G, x, y), 时段=段), str(f), P); W.paste(Image.open(f).convert('RGB'), (i % 4 * 484, i // 4 * 274))
    W.save(出)
if __name__ == '__main__' and 做 == '拍':
    夹, 段 = Path(A[0]).resolve(), A[1]; V, P, G = M.book(); a, b = (int(v) for v in A[2:4]) if len(A) > 3 else (0, len(路))
    for i, (x, y) in list(enumerate(路))[a:b]:
        try: y = M.snap(P, x, y)
        except AssertionError as e: print('这儿没有路', i, x, e); y = round(y)
        L.拍(dict(脚=[x, y], 镜头=L.镜(V, G, x, y), 时段=段), str(夹 / f'{段}_{i:02}.png'), P)
if __name__ == '__main__' and 做 == '拼':
    夹, 出, 段, a, b = Path(A[0]), A[1], A[2], int(A[3]), int(A[4]); 灰 = '灰' in A; n = [i for i in range(a, b) if (夹 / f'{段}_{i:02}.png').exists()]; w, h = (240, 135) if 灰 else (480, 270); c = 9 if 灰 else 5
    W = Image.new('RGB', (c * (w + 4), (len(n) + c - 1) // c * (h + 14)))
    for k, i in enumerate(n):
        im = Image.open(夹 / f'{段}_{i:02}.png').convert('RGB'); im = im.convert('L').convert('RGB').resize((w, h), Image.BOX) if 灰 else im; at = (k % c * (w + 4), k // c * (h + 14)); W.paste(im, (at[0], at[1] + 11)); ImageDraw.Draw(W).text(at, f'{i}  x{路[i][0]}', fill=(255, 255, 255))
    W.save(出)
