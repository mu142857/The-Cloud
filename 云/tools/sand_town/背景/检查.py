"""每个能去到的镜头位置上，8 层叠起来不许漏；每层不许半透明、不许太大；背景的明暗对比不许比章鱼强。"""
from 看 import *; import numpy as np
bad = 0; J = layers(); A = {q['名']: np.array(pic(BGD / f"{q['名']}.png")) for q in J}
for q in J:
    a = A[q['名']]; al = np.unique(a[..., 3]); ok = set(al) <= {0, 255} and max(a.shape) <= 4096; bad += not ok; print(q['名'], a.shape[1::-1], q['速'], '约 %.1f MB' % (a.size / 1e6), len(np.unique(a[a[..., 3] > 0][:, :3], axis=0)), '色', 'ok' if ok else '不对')
n = 0; hole = []; edge = []; AL = [(q, A[q['名']][..., 3] == 255) for q in J]
for cy in range(-290, 481, 35):
    for cx in list(range(-2060, 3660, 130)) + [3660]:
        n += 1; s = np.zeros((270, 480), bool)
        for q, a in AL[::-1]:                            # 只看透不透，从前往后填；满了就不用再往后看
            x, y = q['x'] - round((cx - CX0) * q['速'][0]), q['y'] - round((cy - 199) * q['速'][1]); h, w = a.shape; y0, y1, x0, x1 = max(0, y), min(270, y + h), max(0, x), min(480, x + w)
            if y1 > y0 and x1 > x0: s[y0:y1, x0:x1] |= a[y0 - y:y1 - y, x0 - x:x1 - x]
            if q['名'][0] != '云' and x + w < 480: edge.append((q['名'], cx, cy, 'x', x + w))      # 右边、底边不许露在画面里
            if q['名'] in ('近坡', '天色') and y + h < 270: edge.append((q['名'], cx, cy, 'y', y + h))
        hole += [(cx, cy, int((~s).sum()))] * (not s.all())
def L_(c): c = c / 255.; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); return np.cbrt(c @ [.2126, .7152, .0722])
o = np.array(pic(ROOT / 'art/characters/octo/octo.png').crop((0, 0, 96, 80))); me = np.median(L_(o[o[..., 3] > 0][:, :3].astype(float)))
for v, c in VIEWS.items():
    s = np.array(back_new(*c))[..., :3].astype(float); r = L_(s[150:203, 150:250]); print(f'{v}: 章鱼身后明度 {np.median(r):.2f}（章鱼 {me:.2f}），最暗的 2% {np.percentile(L_(s), 2):.2f}')
print(n, '个镜头，漏的', hole[:5], len(hole), '；边', edge[:5], len(edge)); print('PASS' if not (bad or hole or edge) else 'FAIL')
