"""她站在跟前会把动的地方挡住：算每件往左、往右各挪到哪儿就看得见，写进 aside: [左, 右]（从那件左上角算）。碰一下.py 里 import。
她站着的样子 = 她站着.png，脚底中点 (92, 101)，从 lianggou_look.py 的 person() 出的。只在原来够得着的那一段里挑，不往外走。"""
from pathlib import Path; import numpy as np; from PIL import Image
她 = np.asarray(Image.open(Path(__file__).with_name('她站着.png')).convert('RGBA'))[..., 3] > 0; X, Y = 92, 101
def 挡(m, q, s):
    r = 0
    for g, x0 in ((她, X), (她[:, ::-1], 她.shape[1] - 1 - X)):
        ys, xs = np.nonzero(m); y = ys - (int(q['floor'] + q['off'][1]) - Y); x = xs - (int(s + q['off'][0]) - x0)
        ok = (y >= 0) & (y < g.shape[0]) & (x >= 0) & (x < g.shape[1]); r = max(r, g[y[ok], x[ok]].sum() / max(1, len(ys)))
    return r
def 算(q, png, steps):
    """steps = 这一回放哪几格，只看这几格里动的地方"""
    w, _ = q['cell']; a = np.asarray(Image.open(png).convert('RGBA')).astype(int); C = [a[:, i * w:i * w + w] for i in range(a.shape[1] // w)]; 用 = sorted({i for i, _ in steps})
    重 = sum((np.abs(c - C[0]).sum(-1) > 30).astype(int) for c in (C[i] for i in 用)); m = 重 >= (1 if (重 > 0).sum() < 60 else 2); a, b = (int(v) for v in q['stand'])
    if not m.any(): m = 重 >= 1
    if not m.any(): return None, None
    中 = np.nonzero(m)[1].mean() - q['off'][0]; out = []; r = {s: 挡(m, q, s) for s in range(a, b + 1)}
    for 边 in ([s for s in r if s <= 中], [s for s in r if s > 中]):
        if not 边: out.append(None); continue
        少 = min(r[s] for s in 边); out.append(min((s for s in 边 if r[s] <= max(.1, 少 + .03)), key=lambda s: abs(s - 中)))
    if None not in out and abs(r[out[0]] - r[out[1]]) > .22: out[0 if r[out[0]] > r[out[1]] else 1] = None      # 有一边怎么站都挡，就只去另一边
    return out, [round(float(r[s]), 2) if s is not None else None for s in out]
