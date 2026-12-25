"""看整屏：用 把关/拼屏.py 拼，地面用草稿区里还没交的，别家还没换光的房子、小东西临时换成逆光（只为了看，不存进它们的文件夹）。
看.py x,y[,地下] 名字 …    → 草稿区 k/<名字>.png；几张拼一起 k/拼.png（2 倍）"""
import sys, os; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / '把关')); sys.dont_write_bytecode = True
import 拼屏 as K; import numpy as np; from PIL import Image
SC = Path('/private/tmp/claude-501/s/078176767025/scratchpad'); N = SC / 'new'; REAL = K.NEW
def link():
    N.mkdir(exist_ok=True); (N / '陶瓦镇').mkdir(exist_ok=True); (N / '槐树下').mkdir(exist_ok=True)
    for p in REAL.iterdir():
        if p.is_dir() and p.name not in ('陶瓦镇', '槐树下') and not (N / p.name).exists(): os.symlink(p, N / p.name)
link(); K.NEW = N; _p = K.pic; _c = {}
def pic(p):
    t = _p(p)
    if t is None or id(t) not in K.KEY: return t
    k = K.KEY[id(t)]
    if k[1] or k[0] not in ('房子', '小东西', '地面') or k[0] == '地面' and not str(p).endswith(('lower.png', 'upper.png', 'front.png')): return t
    if any(s in Path(p).stem for s in ('影', '_沉')): return Image.new('RGBA', t.size)
    if str(p) not in _c:
        a = np.array(t.convert('RGBA')); a[a[..., 3] < 128] = 0; big = '/houses/' in str(p) or '前墙' in str(p) or '屋身' in str(p); _c[str(p)] = Image.fromarray(K.D.backlit(a, a.shape[0], bounce=2.3, base=.095, reach=150) if big else K.D.backlit(a, a.shape[0], bounce=1.15, soft='front' in str(p)))
    u = _c[str(p)]; K.KEY[id(u)] = (k[0], True, k[2]); return u
K.P.pic = K.pic = pic
if __name__ == '__main__':
    A = sys.argv[1:]; (SC / 'k').mkdir(exist_ok=True); L = []
    for q, n in zip(A[::2], A[1::2]):
        v = q.split(','); a, m, o = K.shot(float(v[0]), float(v[1]), '地下' if '地下' in v else '露天', 14); Image.fromarray(a).save(SC / f'k/{n}.png'); L.append(a); print(n, m['按哪套数量'], *(f'{k}{m[k]}' for k in ('暗5', '中', '亮5', '暗占', '亮占', '彩中', '彩95', '冷')), '不合', m['不合'], '漏底', m['漏底像素'])
    c = 2 if len(L) > 1 else 1; W = Image.new('RGB', (c * 964, -(-len(L) // c) * 544)); [W.paste(Image.fromarray(a).resize((960, 540), 0), (i % c * 964, i // c * 544)) for i, a in enumerate(L)]; W.save(SC / 'k/拼.png')
