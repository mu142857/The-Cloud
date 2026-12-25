"""只重出放风筝的那几样：远坡.png（石头顶上多了三个居民和一根木桩，别处一格不动）、四只风筝、件.json 里它们的位置。python3 -B 风筝修.py"""
import 逆光 as N; from 定稿 import *
f = N.OUT_ / '远坡.png'; o = np.array(Image.open(f).convert('RGBA')); a = N.yuanpo()[0].a; a = a[np.nonzero(a[..., 3].any(1))[0][0]:]; assert a.shape == o.shape; d = np.nonzero((a != o).any(-1)); print('远坡换了', len(d[0]), '格', *([d[1].min(), d[1].max(), d[0].min(), d[0].max()] if len(d[0]) else [])); Image.fromarray(a).save(f)
Z = {q['名']: q for q in N.zheng()}; g = N.OUT_ / '件.json'; s = g.read_text(); J = N.json.loads(s); J['件'] = [Z.get(q['名'], q) for q in J['件']]; g.write_text(N.json.dumps(J, ensure_ascii=False, **({'indent': 1} if '\n' in s.strip() else {}))); print(N.FY, *Z.values(), sep='\n')
